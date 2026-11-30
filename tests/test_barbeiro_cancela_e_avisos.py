"""RF20 – Barbeiro cancela agendamentos e vê cancelamentos e bloqueios no painel (issue #71)."""

from datetime import date, datetime, time, timedelta

import pytest
from django.contrib.messages import get_messages
from django.urls import reverse
from django.utils import timezone

from agendamentos.models import Agendamento, BloqueioHorario, HorarioFuncionamento
from agendamentos.services import (
    NaoCancelavel,
    agendar_pelo_barbeiro,
    avisos_do_barbeiro,
    bloqueios_do_dia,
    cancelar_agendamento,
    cancelar_pelo_barbeiro,
    criar_agendamento,
    criar_bloqueio,
    horarios_livres,
)
from contas.models import Barbeiro, Usuario
from servicos.models import Servico

SEGUNDA = date(2030, 12, 2)
PAINEL = reverse("painel_barbeiro")

pytestmark = pytest.mark.django_db


def em(hora, minuto=0, data=SEGUNDA):
    return timezone.make_aware(datetime.combine(data, time(hora, minuto)))


def url(agendamento):
    return reverse("cancelar_como_barbeiro", args=[agendamento.pk])


def mensagens(resposta):
    return [str(m) for m in get_messages(resposta.wsgi_request)]


def criar_barbeiro(email, nome):
    usuario = Usuario.objects.create_user(email=email, password="x", nome=nome, papel="barbeiro")
    return Barbeiro.objects.create(usuario=usuario, especialidade="Cortes")


@pytest.fixture(autouse=True)
def semana():
    for dia in range(7):
        HorarioFuncionamento.objects.create(dia_semana=dia, aberto=True, abertura=time(9), fechamento=time(18))


@pytest.fixture
def corte():
    barbeiro = criar_barbeiro("bruno@exemplo.com", "Bruno")
    return Servico.objects.create(barbeiro=barbeiro, nome="Corte", preco=40, duracao_min=30)


@pytest.fixture
def bruno(corte):
    return corte.barbeiro


@pytest.fixture
def ana():
    return Usuario.objects.create_user(email="ana@exemplo.com", password="x", nome="Ana")


@pytest.fixture
def logado(cliente_https, bruno):
    cliente_https.force_login(bruno.usuario)
    return cliente_https


@pytest.fixture
def agendamento(corte, ana):
    return criar_agendamento(ana, corte.pk, em(10))


# Barbeiro cancela


def test_barbeiro_cancela_agendamento(logado, agendamento, corte, bruno):
    """Critério 1: confirmo, vira cancelado pelo barbeiro e o horário fica livre."""
    painel = logado.get(PAINEL, {"data": SEGUNDA.isoformat()}).content.decode()
    assert url(agendamento) in painel

    confirmacao = logado.get(url(agendamento))
    assert confirmacao.status_code == 200
    assert 'O cliente verá "Cancelado pelo barbeiro"' in confirmacao.content.decode()

    resposta = logado.post(url(agendamento))

    assert resposta.url == f"{PAINEL}?data=2030-12-02"
    assert mensagens(resposta) == ["Agendamento de Ana cancelado. O horário ficou livre."]
    agendamento.refresh_from_db()
    assert agendamento.status == Agendamento.Status.CANCELADO
    assert agendamento.cancelado_por == Agendamento.CanceladoPor.BARBEIRO
    assert em(10) in horarios_livres(bruno, corte, SEGUNDA)


def test_cliente_ve_cancelado_pelo_barbeiro(cliente_https, agendamento, bruno, ana):
    """Critério 3: o cliente com conta vê quem cancelou."""
    cancelar_pelo_barbeiro(bruno, agendamento.pk)
    cliente_https.force_login(ana)
    assert "Cancelado pelo barbeiro" in cliente_https.get(reverse("meus_agendamentos")).content.decode()


def test_cliente_que_cancelou_nao_ve_pelo_barbeiro(cliente_https, agendamento, ana):
    cancelar_agendamento(ana, agendamento.pk)
    cliente_https.force_login(ana)
    html = cliente_https.get(reverse("meus_agendamentos")).content.decode()
    assert "Cancelado" in html
    assert "pelo barbeiro" not in html


def test_cliente_sem_conta(logado, corte, bruno):
    sem_conta = agendar_pelo_barbeiro(bruno, corte.pk, em(11), nome="Jorge", telefone="61 9999")
    assert "Este cliente não tem conta: avise-o por mensagem." in logado.get(url(sem_conta)).content.decode()
    logado.post(url(sem_conta))
    sem_conta.refresh_from_db()
    assert sem_conta.status == Agendamento.Status.CANCELADO


def test_nao_cancela_de_outro_barbeiro(cliente_https, agendamento):
    """Critério 2: agendamento de outro barbeiro responde 404."""
    caio = criar_barbeiro("caio@exemplo.com", "Caio")
    cliente_https.force_login(caio.usuario)

    assert cliente_https.get(url(agendamento)).status_code == 404
    assert cliente_https.post(url(agendamento)).status_code == 404
    with pytest.raises(Agendamento.DoesNotExist):
        cancelar_pelo_barbeiro(caio, agendamento.pk)
    agendamento.refresh_from_db()
    assert agendamento.status == Agendamento.Status.CONFIRMADO


def test_nao_cancela_o_que_ja_comecou(logado, corte, bruno, ana):
    """Critério 2: o que já começou não tem botão nem pode ser cancelado."""
    inicio = timezone.now() - timedelta(minutes=10)
    comecou = Agendamento.objects.create(
        cliente=ana, barbeiro=bruno, servico=corte, inicio=inicio, fim=inicio + timedelta(minutes=30), preco=40
    )

    painel = logado.get(PAINEL, {"data": timezone.localdate(inicio).isoformat()}).content.decode()
    assert url(comecou) not in painel
    tela = logado.get(url(comecou))
    assert tela.status_code == 302
    assert mensagens(tela) == ["Este agendamento não pode mais ser cancelado."]
    assert mensagens(logado.post(url(comecou)))[-1] == "Este agendamento não pode mais ser cancelado."
    with pytest.raises(NaoCancelavel):
        cancelar_pelo_barbeiro(bruno, comecou.pk)


def test_cliente_nao_usa_a_tela_do_barbeiro(cliente_https, agendamento, ana):
    cliente_https.force_login(ana)
    assert cliente_https.post(url(agendamento)).status_code == 403


# Aviso de cancelamento


def test_aviso_de_cancelamento(logado, agendamento, bruno, ana):
    """Critério 4: o cliente cancela e aparece "Cancelou" no painel, junto dos novos."""
    logado.post(reverse("avisos_vistos"), {"agendamento": [agendamento.pk]})  # o barbeiro já tinha visto
    novo = criar_agendamento(ana, agendamento.servico_id, em(15))
    cancelar_agendamento(ana, agendamento.pk)

    resposta = logado.get(PAINEL)

    assert resposta.context["avisos"] == [agendamento, novo]  # em ordem de horário: 10:00, depois 15:00
    html = resposta.content.decode()
    assert "Novidades (2)" in html
    assert "Cancelou" in html
    assert "Novo" in html

    logado.post(reverse("avisos_vistos"), {"agendamento": [novo.pk, agendamento.pk]})
    assert list(avisos_do_barbeiro(bruno)) == []


def test_cancelamento_do_barbeiro_nao_avisa(agendamento, bruno):
    """Critério 5: o que eu mesmo cancelei não vira aviso."""
    cancelar_pelo_barbeiro(bruno, agendamento.pk)
    assert list(avisos_do_barbeiro(bruno)) == []


def test_cancelamento_de_horario_que_passou_nao_avisa(agendamento, bruno, ana):
    cancelar_agendamento(ana, agendamento.pk)
    depois_do_horario = em(10, 31)
    assert list(avisos_do_barbeiro(bruno, agora=depois_do_horario)) == []


# Bloqueio na agenda do dia


def test_bloqueio_na_agenda_do_dia(logado, agendamento, bruno):
    """Critério 6: os bloqueios aparecem na agenda do dia, em ordem, com o motivo."""
    almoco = criar_bloqueio(bruno, em(12), em(13), motivo="Almoço")
    cedo = criar_bloqueio(bruno, em(9), em(9, 30))

    resposta = logado.get(PAINEL, {"data": SEGUNDA.isoformat()})

    assert resposta.context["itens"] == [cedo, agendamento, almoco]
    html = resposta.content.decode()
    assert html.index("09:00–09:30") < html.index("10:00–10:30") < html.index("12:00–13:00")
    assert "Bloqueado · Almoço" in html
    assert "1 agendamento" in html  # bloqueio não conta como agendamento


def test_bloqueio_de_varios_dias_aparece_em_cada_dia(logado, bruno):
    ferias = criar_bloqueio(bruno, em(14), em(12, data=SEGUNDA + timedelta(days=2)), motivo="Férias")

    for dia, faixa in [(SEGUNDA, "14:00–24:00"), (SEGUNDA + timedelta(days=1), "00:00–24:00")]:
        html = logado.get(PAINEL, {"data": dia.isoformat()}).content.decode()
        assert faixa in html
        assert "Bloqueado · Férias" in html
    terceiro = logado.get(PAINEL, {"data": (SEGUNDA + timedelta(days=2)).isoformat()}).content.decode()
    assert "00:00–12:00" in terceiro
    assert list(bloqueios_do_dia(bruno, SEGUNDA + timedelta(days=3))) == []
    assert list(bloqueios_do_dia(bruno, SEGUNDA)) == [ferias]


def test_so_bloqueio_no_dia(logado, bruno):
    criar_bloqueio(bruno, em(9), em(10))
    html = logado.get(PAINEL, {"data": SEGUNDA.isoformat()}).content.decode()
    assert "Bloqueado" in html
    assert "Nenhum agendamento neste dia." not in html
    assert " agendamento" not in html.split("Agenda do dia")[1].split("Bloqueado")[0]


def test_bloqueio_de_outro_barbeiro_nao_aparece(logado):
    caio = criar_barbeiro("caio@exemplo.com", "Caio")
    BloqueioHorario.objects.create(barbeiro=caio, inicio=em(9), fim=em(10), motivo="Folga do Caio")
    assert "Folga do Caio" not in logado.get(PAINEL, {"data": SEGUNDA.isoformat()}).content.decode()
