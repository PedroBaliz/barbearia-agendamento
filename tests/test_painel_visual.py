"""Painel do barbeiro (issue #90): resumo de hoje, ações, linha do tempo, bloqueios e navegação entre dias."""

import re
from datetime import datetime, time, timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from agendamentos.models import Agendamento, BloqueioHorario
from contas.models import Barbeiro, Usuario
from servicos.models import Servico

PAINEL = reverse("painel_barbeiro")

pytestmark = pytest.mark.django_db


@pytest.fixture
def corte():
    usuario = Usuario.objects.create_user(email="bruno@exemplo.com", password="x", nome="Bruno", papel="barbeiro")
    barbeiro = Barbeiro.objects.create(usuario=usuario, especialidade="Cortes")
    return Servico.objects.create(barbeiro=barbeiro, nome="Corte", preco=40, duracao_min=30)


@pytest.fixture
def logado(cliente_https, corte):
    cliente_https.force_login(corte.barbeiro.usuario)
    return cliente_https


def agendar(servico, inicio, nome="Ana", status=Agendamento.Status.CONFIRMADO):
    return Agendamento.objects.create(
        cliente_nome=nome,
        barbeiro=servico.barbeiro,
        servico=servico,
        inicio=inicio,
        fim=inicio + timedelta(minutes=servico.duracao_min),
        preco=servico.preco,
        status=status,
    )


def test_resumo_de_hoje_com_proximo_horario(logado, corte):
    agora = timezone.now()
    agendar(corte, agora - timedelta(hours=2), nome="Passou")
    proximo = agendar(corte, agora + timedelta(minutes=40), nome="Carla")
    resposta = logado.get(PAINEL)
    if timezone.localtime(proximo.inicio).date() != timezone.localdate():
        pytest.skip("perto da meia-noite o próximo cai amanhã")
    assert resposta.context["proximo_hoje"] == proximo
    html = resposta.content.decode()
    assert 'aria-label="Resumo de hoje"' in html
    assert f"{timezone.localtime(proximo.inicio):%H:%M}" in html
    assert "Carla · Corte" in html


def test_resumo_de_hoje_mesmo_olhando_outro_dia(logado, corte):
    agendar(corte, timezone.now() + timedelta(days=5))
    resposta = logado.get(PAINEL, {"data": (timezone.localdate() + timedelta(days=5)).isoformat()})
    assert resposta.context["atendimentos_hoje"] == 0
    assert "Nenhum atendimento pela frente hoje." in resposta.content.decode()


def test_barra_de_acoes(logado):
    html = logado.get(PAINEL).content.decode()
    acoes = html[html.index('aria-label="Ações rápidas"') : html.index("</nav>", html.index("Ações rápidas"))]
    assert reverse("agendar_para_cliente") in acoes
    assert reverse("bloqueios") in acoes
    assert reverse("meus_servicos") in acoes


def test_seta_de_proximo_dia_navega(logado, corte):
    """Critério da issue: seguir o link da seta leva mesmo ao dia seguinte (e o anterior, ao dia anterior)."""
    hoje = timezone.localdate()
    html = logado.get(PAINEL).content.decode()
    seta = re.search(r'<a class="cl-seta" href="([^"]+)" aria-label="Próximo dia">', html)
    assert seta, "seta de próximo dia não encontrada"
    seguinte = logado.get(PAINEL + seta.group(1))
    assert seguinte.context["dia"] == hoje + timedelta(days=1)
    volta = re.search(r'<a class="cl-seta" href="([^"]+)" aria-label="Dia anterior">', seguinte.content.decode())
    assert logado.get(PAINEL + volta.group(1)).context["dia"] == hoje


def test_bloqueio_destacado_na_linha_do_tempo(logado, corte):
    dia = timezone.localdate() + timedelta(days=2)
    inicio = timezone.make_aware(datetime.combine(dia, time())) + timedelta(hours=12)
    BloqueioHorario.objects.create(
        barbeiro=corte.barbeiro, inicio=inicio, fim=inicio + timedelta(hours=1), motivo="Almoço"
    )
    agendar(corte, inicio - timedelta(hours=2))
    html = logado.get(PAINEL, {"data": dia.isoformat()}).content.decode()
    assert 'class="cl-linha-tempo"' in html
    assert "cl-evento cl-evento-bloqueio" in html
    assert "Bloqueado · Almoço" in html


def test_dia_cheio_e_nome_longo(logado, corte):
    """break-ui: 20 atendimentos no dia e um nome de cliente enorme."""
    dia = timezone.localdate() + timedelta(days=3)
    base = timezone.make_aware(datetime.combine(dia, time())) + timedelta(hours=8)
    nome = "Maria " + "Aparecida" * 10
    for i in range(20):
        agendar(corte, base + timedelta(minutes=30 * i), nome=nome if i == 0 else f"Cliente {i}")
    html = logado.get(PAINEL, {"data": dia.isoformat()}).content.decode()
    assert "20 agendamentos" in html
    assert html.count('<li class="cl-evento') == 20
    assert nome in html
    assert html.count("cl-evento-cancelar") == 20
