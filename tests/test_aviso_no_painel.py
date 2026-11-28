"""RF15 – Como barbeiro, quero ser avisado no painel quando um cliente agendar (issue #15).

Desde 28/11 o agendamento do cliente nasce confirmado (RF11 retirado do escopo); o aviso substitui a
etapa de confirmação.
"""

from datetime import date, datetime, time, timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from agendamentos.models import Agendamento, HorarioFuncionamento
from agendamentos.services import (
    agendar_pelo_barbeiro,
    avisos_do_barbeiro,
    cancelar_pelo_barbeiro,
    criar_agendamento,
)
from contas.models import Barbeiro, Usuario
from servicos.models import Servico

SEGUNDA = date(2030, 12, 2)
PAINEL = reverse("painel_barbeiro")
VISTOS = reverse("avisos_vistos")

pytestmark = pytest.mark.django_db


def em(hora, minuto=0, data=SEGUNDA):
    return timezone.make_aware(datetime.combine(data, time(hora, minuto)))


def criar_barbeiro(email, nome):
    usuario = Usuario.objects.create_user(email=email, password="x", nome=nome, papel="barbeiro")
    return Barbeiro.objects.create(usuario=usuario, especialidade="Cortes")


@pytest.fixture(autouse=True)
def semana():
    for dia in range(7):
        HorarioFuncionamento.objects.create(dia_semana=dia, aberto=True, abertura=time(9), fechamento=time(11))


@pytest.fixture
def corte():
    return Servico.objects.create(
        barbeiro=criar_barbeiro("bruno@exemplo.com", "Bruno"), nome="Corte", preco=40, duracao_min=30
    )


@pytest.fixture
def ana():
    return Usuario.objects.create_user(email="ana@exemplo.com", password="x", nome="Ana")


@pytest.fixture
def logado(cliente_https, corte):
    cliente_https.force_login(corte.barbeiro.usuario)
    return cliente_https


def test_aviso_de_novo_agendamento(logado, corte, ana):
    """Critério 1: o cliente agenda (já confirmado) e o barbeiro vê o aviso no painel."""
    agendamento = criar_agendamento(ana, corte.pk, em(9, 30))
    assert agendamento.status == Agendamento.Status.CONFIRMADO

    resposta = logado.get(PAINEL)

    assert resposta.context["avisos"] == [agendamento]
    html = resposta.content.decode()
    assert "Novidades (1)" in html
    assert "02/12 às 09:30" in html
    assert "Ana · Corte" in html
    assert 'href="?data=2030-12-02"' in html


def test_entendi_apaga_o_aviso_e_mantem_o_agendamento(logado, corte, ana):
    """Critério 2: "Entendi" apaga os avisos mostrados; o agendamento continua na agenda."""
    agendamento = criar_agendamento(ana, corte.pk, em(9, 30))

    resposta = logado.post(VISTOS, {"agendamento": [agendamento.pk]})

    assert resposta.status_code == 302
    assert resposta.url == PAINEL
    assert "Novidades" not in logado.get(PAINEL).content.decode()
    agenda = logado.get(PAINEL, {"data": SEGUNDA.isoformat()})
    assert list(agenda.context["agendamentos"]) == [agendamento]


def test_entendi_so_apaga_o_que_estava_na_tela(logado, corte, ana):
    """Um agendamento que chegou depois de abrir o painel continua avisando."""
    visto = criar_agendamento(ana, corte.pk, em(9))
    chegou_depois = criar_agendamento(ana, corte.pk, em(10))

    logado.post(VISTOS, {"agendamento": [visto.pk, "lixo"]})

    assert list(avisos_do_barbeiro(corte.barbeiro)) == [chegou_depois]


def test_get_nao_apaga(logado, corte, ana):
    criar_agendamento(ana, corte.pk, em(9))
    assert logado.get(VISTOS).status_code == 302
    assert avisos_do_barbeiro(corte.barbeiro).count() == 1


@pytest.mark.parametrize("caso", ["pelo_barbeiro", "cancelado", "passou"])
def test_sem_aviso(logado, corte, ana, caso):
    """Critério 3: marcado ou cancelado pelo próprio barbeiro, ou já passado, não gera aviso.

    (O cancelamento feito pelo cliente passou a avisar no RF20: ver test_barbeiro_cancela_e_avisos.py.)
    """
    if caso == "pelo_barbeiro":
        agendar_pelo_barbeiro(corte.barbeiro, corte.pk, em(9), nome="Jorge")
    elif caso == "cancelado":
        cancelar_pelo_barbeiro(corte.barbeiro, criar_agendamento(ana, corte.pk, em(9)).pk)
    else:
        inicio = timezone.now() - timedelta(hours=2)
        Agendamento.objects.create(
            cliente=ana,
            barbeiro=corte.barbeiro,
            servico=corte,
            inicio=inicio,
            fim=inicio + timedelta(minutes=30),
            preco=40,
        )

    assert logado.get(PAINEL).context["avisos"] == []


def test_so_vejo_e_apago_os_meus_avisos(logado, corte, ana):
    """Critério 4: avisos de outro barbeiro não aparecem nem podem ser apagados por mim."""
    caio = criar_barbeiro("caio@exemplo.com", "Caio")
    barba = Servico.objects.create(barbeiro=caio, nome="Barba", preco=30, duracao_min=30)
    do_caio = criar_agendamento(ana, barba.pk, em(9))

    assert logado.get(PAINEL).context["avisos"] == []
    logado.post(VISTOS, {"agendamento": [do_caio.pk]})
    assert list(avisos_do_barbeiro(caio)) == [do_caio]


def test_cliente_nao_apaga_avisos(cliente_https, corte, ana):
    agendamento = criar_agendamento(ana, corte.pk, em(9))
    cliente_https.force_login(ana)
    assert cliente_https.post(VISTOS, {"agendamento": [agendamento.pk]}).status_code == 403
    assert list(avisos_do_barbeiro(corte.barbeiro)) == [agendamento]
