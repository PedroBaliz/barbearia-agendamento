"""RF07 – Como cliente, quero cancelar um agendamento meu (issue #7)."""

from datetime import date, datetime, time, timedelta
from decimal import Decimal

import pytest
from django.contrib.messages import get_messages
from django.urls import reverse
from django.utils import timezone

from agendamentos.models import Agendamento, HorarioFuncionamento
from agendamentos.services import NaoCancelavel, cancelar_agendamento, criar_agendamento, horarios_livres
from contas.models import Barbeiro, Usuario
from servicos.models import Servico

SEGUNDA = date(2030, 12, 2)
LISTA = reverse("meus_agendamentos")

pytestmark = pytest.mark.django_db


def em(hora, minuto=0, data=SEGUNDA):
    return timezone.make_aware(datetime.combine(data, time(hora, minuto)))


def url(agendamento):
    return reverse("cancelar_agendamento", args=[agendamento.pk])


def mensagens(resposta):
    return [str(m) for m in get_messages(resposta.wsgi_request)]


@pytest.fixture
def corte():
    for dia in range(7):
        HorarioFuncionamento.objects.create(dia_semana=dia, aberto=True, abertura=time(9), fechamento=time(11))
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


@pytest.fixture
def agendamento(corte, ana):
    return criar_agendamento(ana, corte.pk, em(9, 30))


def criar_direto(cliente, servico, inicio, status=Agendamento.Status.PENDENTE):
    """Grava sem passar pelas regras do RF06, para montar cenários (passado, em andamento etc.)."""
    return Agendamento.objects.create(
        cliente=cliente,
        barbeiro=servico.barbeiro,
        servico=servico,
        inicio=inicio,
        fim=inicio + timedelta(minutes=servico.duracao_min),
        preco=servico.preco,
        status=status,
    )


def test_cancelar_agendamento(logado, agendamento, corte):
    """Critério 1: pendente que ainda não começou: confirmo, vira cancelado e o horário fica livre."""
    assert em(9, 30) not in horarios_livres(corte.barbeiro, corte, SEGUNDA)

    confirmacao = logado.get(url(agendamento))
    assert confirmacao.status_code == 200
    assert "Sim, cancelar" in confirmacao.content.decode()
    agendamento.refresh_from_db()
    assert agendamento.status == Agendamento.Status.CONFIRMADO  # abrir a confirmação não cancela

    resposta = logado.post(url(agendamento))

    assert resposta.status_code == 302
    assert resposta.url == LISTA
    agendamento.refresh_from_db()
    assert agendamento.status == Agendamento.Status.CANCELADO
    assert mensagens(resposta) == ["Agendamento cancelado. O horário ficou livre para outros clientes."]
    assert em(9, 30) in horarios_livres(corte.barbeiro, corte, SEGUNDA)


def test_cancelar_confirmado(logado, agendamento):
    Agendamento.objects.filter(pk=agendamento.pk).update(status=Agendamento.Status.CONFIRMADO)
    logado.post(url(agendamento))
    agendamento.refresh_from_db()
    assert agendamento.status == Agendamento.Status.CANCELADO


def test_horario_cancelado_pode_ser_reservado_de_novo(agendamento, corte, ana):
    cancelar_agendamento(ana, agendamento.pk)
    outro = Usuario.objects.create_user(email="caio@exemplo.com", password="x", nome="Caio")
    assert criar_agendamento(outro, corte.pk, em(9, 30)).status == Agendamento.Status.CONFIRMADO


def test_lista_mostra_botao_so_quando_pode_cancelar(logado, agendamento, corte, ana):
    """Critério 2: em andamento, concluído, recusado ou cancelado não mostram a opção de cancelar."""
    agora = timezone.now()
    em_andamento = criar_direto(ana, corte, agora - timedelta(minutes=10))
    recusado = criar_direto(ana, corte, em(10, 30), Agendamento.Status.RECUSADO)
    cancelado = criar_direto(ana, corte, em(10, 30), Agendamento.Status.CANCELADO)
    concluido = criar_direto(ana, corte, agora - timedelta(minutes=5), Agendamento.Status.CONCLUIDO)

    html = logado.get(LISTA).content.decode()

    assert url(agendamento) in html
    for sem_botao in (em_andamento, recusado, cancelado, concluido):
        assert url(sem_botao) not in html


@pytest.mark.parametrize(
    "status", [Agendamento.Status.RECUSADO, Agendamento.Status.CANCELADO, Agendamento.Status.CONCLUIDO]
)
def test_status_final_nao_cancela(logado, agendamento, status):
    Agendamento.objects.filter(pk=agendamento.pk).update(status=status)

    resposta = logado.post(url(agendamento))

    assert mensagens(resposta) == ["Este agendamento não pode mais ser cancelado."]
    agendamento.refresh_from_db()
    assert agendamento.status == status


def test_agendamento_que_ja_comecou_nao_cancela(logado, corte, ana):
    comecou = criar_direto(ana, corte, timezone.now() - timedelta(minutes=10))

    tela = logado.get(url(comecou))
    assert tela.status_code == 302  # nem abre a confirmação
    assert mensagens(tela) == ["Este agendamento não pode mais ser cancelado."]

    resposta = logado.post(url(comecou))

    assert mensagens(resposta)[-1] == "Este agendamento não pode mais ser cancelado."
    comecou.refresh_from_db()
    assert comecou.status == Agendamento.Status.PENDENTE


def test_nao_cancela_agendamento_de_outro_cliente(cliente_https, agendamento):
    """Critério 3: trocar o ID na URL para o agendamento de outro cliente é negado (404)."""
    intruso = Usuario.objects.create_user(email="intruso@exemplo.com", password="x", nome="Intruso")
    cliente_https.force_login(intruso)

    assert cliente_https.get(url(agendamento)).status_code == 404
    assert cliente_https.post(url(agendamento)).status_code == 404
    agendamento.refresh_from_db()
    assert agendamento.status == Agendamento.Status.CONFIRMADO


def test_servico_tambem_protege_o_dono(agendamento):
    intruso = Usuario.objects.create_user(email="intruso@exemplo.com", password="x", nome="Intruso")
    with pytest.raises(Agendamento.DoesNotExist):
        cancelar_agendamento(intruso, agendamento.pk)


def test_servico_recusa_o_que_nao_pode(agendamento, ana):
    cancelar_agendamento(ana, agendamento.pk)
    with pytest.raises(NaoCancelavel):
        cancelar_agendamento(ana, agendamento.pk)


def test_sem_login_vai_para_o_login(cliente_https, agendamento):
    resposta = cliente_https.post(url(agendamento))
    assert resposta.status_code == 302
    assert resposta.url.startswith(reverse("entrar"))
    agendamento.refresh_from_db()
    assert agendamento.status == Agendamento.Status.CONFIRMADO


def test_pode_cancelar_no_modelo(agendamento):
    assert agendamento.pode_cancelar(agora=em(9, 29))
    assert not agendamento.pode_cancelar(agora=em(9, 30))
