"""Agendar e meus agendamentos (issue #89): etapas, grade por período, resumo, confirmação e status."""

from datetime import date, datetime, time, timedelta
from decimal import Decimal

import pytest
from django.urls import reverse
from django.utils import timezone

from agendamentos.models import Agendamento, HorarioFuncionamento
from contas.models import Barbeiro, Usuario
from servicos.models import Servico

SEGUNDA = date(2030, 12, 2)
AGENDAR = reverse("agendar")
LISTA = reverse("meus_agendamentos")

pytestmark = pytest.mark.django_db


def em(hora, minuto=0, data=SEGUNDA):
    return timezone.make_aware(datetime.combine(data, time(hora, minuto)))


@pytest.fixture
def dia_inteiro():
    for dia in range(7):
        HorarioFuncionamento.objects.create(dia_semana=dia, aberto=True, abertura=time(9), fechamento=time(20))


@pytest.fixture
def corte():
    usuario = Usuario.objects.create_user(email="bruno@exemplo.com", password="x", nome="Bruno", papel="barbeiro")
    barbeiro = Barbeiro.objects.create(usuario=usuario, especialidade="Cortes")
    return Servico.objects.create(barbeiro=barbeiro, nome="Corte", preco=Decimal("40.00"), duracao_min=30)


@pytest.fixture
def ana():
    return Usuario.objects.create_user(email="ana@exemplo.com", password="x", nome="Ana")


@pytest.fixture
def logado(cliente_https, ana):
    cliente_https.force_login(ana)
    return cliente_https


def grade(cliente, servico, data=SEGUNDA):
    return cliente.get(AGENDAR, {"servico": servico.pk, "data": data.isoformat()})


def agendar(cliente, servico, inicio):
    return cliente.post(
        AGENDAR, {"servico": servico.pk, "inicio": timezone.localtime(inicio).strftime("%Y-%m-%dT%H:%M")}
    )


def test_grade_separa_manha_tarde_e_noite(logado, dia_inteiro, corte):
    resposta = grade(logado, corte)
    nomes = [nome for nome, _ in resposta.context["periodos"]]
    assert nomes == ["Manhã", "Tarde", "Noite"]
    manha = resposta.context["periodos"][0][1]
    assert all(h.hour < 12 for h in manha)
    html = resposta.content.decode()
    assert 'aria-label="Etapas do agendamento"' in html
    assert 'aria-current="step"' in html


def test_proximos_sete_dias_como_atalho(logado, dia_inteiro, corte):
    resposta = grade(logado, corte)
    dias = resposta.context["dias"]
    assert len(dias) == 7 and dias[0] == timezone.localdate()
    assert f"data={dias[3].isoformat()}" in resposta.content.decode()


def test_resumo_e_confirmar_antes_de_gravar(logado, dia_inteiro, corte):
    """Escolher o horário não grava nada: o cliente vê o resumo e confirma."""
    html = grade(logado, corte).content.decode()
    assert 'type="radio" name="inicio"' in html
    assert "Confirmar horário" in html
    assert "Corte com Bruno" in html
    assert not Agendamento.objects.exists()


def test_depois_de_agendar_aparece_horario_confirmado_uma_vez(logado, dia_inteiro, corte):
    resposta = agendar(logado, corte, em(9, 30))
    novo = Agendamento.objects.get()
    html = logado.get(resposta.url).content.decode()
    assert "Horário confirmado" in html
    assert f'data-confirmado="{novo.pk}"' in html
    assert "cl-agendamento-novo" in html
    # a mensagem vira o cartão de confirmação, sem repetir num alerta
    assert 'class="alert alert-confirmacao' not in html and "Agendado: Corte" not in html
    # recarregar a página não repete a confirmação
    assert "Horário confirmado" not in logado.get(LISTA).content.decode()


def test_status_em_cores(logado, corte, ana):
    futuro = timezone.now() + timedelta(days=2)
    passado = timezone.now() - timedelta(days=2)
    base = {"cliente": ana, "barbeiro": corte.barbeiro, "servico": corte, "preco": corte.preco}
    Agendamento.objects.create(**base, inicio=futuro, fim=futuro + timedelta(minutes=30), status="confirmado")
    Agendamento.objects.create(**base, inicio=passado, fim=passado + timedelta(minutes=30), status="concluido")
    Agendamento.objects.create(
        **base,
        inicio=passado - timedelta(days=1),
        fim=passado - timedelta(days=1, minutes=-30),
        status="cancelado",
        cancelado_por="cliente",
    )
    Agendamento.objects.create(
        **base,
        inicio=passado - timedelta(days=3),
        fim=passado - timedelta(days=3, minutes=-30),
        status="cancelado",
        cancelado_por="barbeiro",
    )
    html = logado.get(LISTA).content.decode()
    assert "cl-status-confirmado" in html
    assert "cl-status-concluido" in html
    assert "Cancelado por você" in html
    assert "cl-status-pelo-barbeiro" in html and "Cancelado pelo barbeiro" in html


def test_cancelar_mostra_o_que_sera_cancelado(logado, corte, ana):
    inicio = timezone.now() + timedelta(days=3)
    agendamento = Agendamento.objects.create(
        cliente=ana,
        barbeiro=corte.barbeiro,
        servico=corte,
        preco=corte.preco,
        inicio=inicio,
        fim=inicio + timedelta(minutes=30),
        status="confirmado",
    )
    html = logado.get(reverse("cancelar_agendamento", args=[agendamento.pk])).content.decode()
    local = timezone.localtime(inicio)
    assert "Cancelar este agendamento?" in html
    assert f"às <strong>{local:%H:%M}</strong>" in html
    assert "com Bruno" in html and "R$ 40,00" in html


def test_muitos_agendamentos_e_nome_longo(logado, corte, ana):
    """break-ui: 30 agendamentos e um serviço de nome enorme continuam na página, com contagem."""
    corte.nome = "Corte" + "x" * 80
    corte.save()
    for i in range(30):
        inicio = timezone.now() + timedelta(days=1, hours=i)
        Agendamento.objects.create(
            cliente=ana,
            barbeiro=corte.barbeiro,
            servico=corte,
            preco=corte.preco,
            inicio=inicio,
            fim=inicio + timedelta(minutes=30),
            status="confirmado",
        )
    html = logado.get(LISTA).content.decode()
    assert html.count("data-agendamento=") == 30
    assert '<span class="cl-contagem">30</span>' in html
    assert corte.nome in html
