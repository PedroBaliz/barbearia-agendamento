"""RF09 – Como barbeiro, quero ver minha agenda do dia (issue #9)."""

from datetime import date, datetime, time, timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from agendamentos.models import Agendamento
from agendamentos.services import agenda_do_dia
from contas.models import Barbeiro, Usuario
from servicos.models import Servico

PAINEL = reverse("painel_barbeiro")
DIA = date(2030, 12, 2)

pytestmark = pytest.mark.django_db


def em(hora, minuto=0, data=DIA):
    return timezone.make_aware(datetime.combine(data, time(hora, minuto)))


def criar_barbeiro(email, nome):
    usuario = Usuario.objects.create_user(email=email, password="x", nome=nome, papel="barbeiro")
    return Barbeiro.objects.create(usuario=usuario, especialidade="Cortes")


@pytest.fixture
def bruno():
    return criar_barbeiro("bruno@exemplo.com", "Bruno")


@pytest.fixture
def corte(bruno):
    return Servico.objects.create(barbeiro=bruno, nome="Corte", preco=40, duracao_min=30)


@pytest.fixture
def logado(cliente_https, bruno):
    cliente_https.force_login(bruno.usuario)
    return cliente_https


def cliente(nome):
    return Usuario.objects.create_user(email=f"{nome.lower()}@exemplo.com", password="x", nome=nome)


def agendar(quem, servico, inicio, status=Agendamento.Status.PENDENTE):
    return Agendamento.objects.create(
        cliente=quem,
        barbeiro=servico.barbeiro,
        servico=servico,
        inicio=inicio,
        fim=inicio + timedelta(minutes=servico.duracao_min),
        preco=servico.preco,
        status=status,
    )


def test_agenda_barbeiro(logado, corte):
    """Critério 1: agendamentos do dia em ordem de horário, com cliente, serviço e status."""
    agendar(cliente("Caio"), corte, em(15), Agendamento.Status.CONFIRMADO)
    agendar(cliente("Ana"), corte, em(9, 30))
    agendar(cliente("Duda"), corte, em(9, 30, data=DIA + timedelta(days=1)))  # outro dia

    resposta = logado.get(PAINEL, {"data": DIA.isoformat()})

    assert resposta.status_code == 200
    lista = list(resposta.context["agendamentos"])
    assert [a.cliente.nome for a in lista] == ["Ana", "Caio"]
    html = resposta.content.decode()
    assert html.index("09:30–10:00") < html.index("15:00–15:30")
    assert "Ana · Corte" in html
    assert "Pendente" in html
    assert "Confirmado" in html
    assert "2 agendamentos" in html


def test_sem_data_mostra_hoje(logado, corte):
    agora = timezone.localtime()
    agendamento = agendar(cliente("Ana"), corte, agora.replace(hour=0, minute=5, second=0, microsecond=0))

    resposta = logado.get(PAINEL)

    assert resposta.context["dia"] == timezone.localdate()
    assert list(resposta.context["agendamentos"]) == [agendamento]
    assert "Hoje," in resposta.content.decode()


def test_cancelados_e_recusados_nao_aparecem(logado, corte):
    """Critério 2: cancelados e recusados ficam fora da agenda do dia."""
    agendar(cliente("Ana"), corte, em(9), Agendamento.Status.CANCELADO)
    agendar(cliente("Bia"), corte, em(10), Agendamento.Status.RECUSADO)
    concluido = agendar(cliente("Caio"), corte, em(11), Agendamento.Status.CONCLUIDO)

    lista = list(logado.get(PAINEL, {"data": DIA.isoformat()}).context["agendamentos"])

    assert lista == [concluido]


def test_navegar_para_o_dia_anterior_e_o_proximo(logado, corte):
    """Critério 3: links para o dia anterior e o próximo."""
    amanha = agendar(cliente("Ana"), corte, em(9, data=DIA + timedelta(days=1)))

    resposta = logado.get(PAINEL, {"data": DIA.isoformat()})
    html = resposta.content.decode()
    assert 'href="?data=2030-12-01"' in html
    assert 'href="?data=2030-12-03"' in html
    assert "Voltar para hoje" in html

    seguinte = logado.get(PAINEL, {"data": "2030-12-03"})
    assert list(seguinte.context["agendamentos"]) == [amanha]


def test_dia_vazio(logado):
    html = logado.get(PAINEL, {"data": DIA.isoformat()}).content.decode()
    assert "Nenhum agendamento neste dia." in html


@pytest.mark.parametrize("valor", ["", "ontem", "2030-02-30"])
def test_data_invalida_vira_hoje(logado, valor):
    assert logado.get(PAINEL, {"data": valor}).context["dia"] == timezone.localdate()


def test_vejo_so_a_minha_agenda(logado, corte):
    """Critério 4: nunca aparece a agenda de outro barbeiro."""
    caio = criar_barbeiro("caio@exemplo.com", "Caio Barbeiro")
    servico_do_caio = Servico.objects.create(barbeiro=caio, nome="Barba", preco=30, duracao_min=20)
    agendar(cliente("Ana"), servico_do_caio, em(9))
    meu = agendar(cliente("Bia"), corte, em(10))

    resposta = logado.get(PAINEL, {"data": DIA.isoformat(), "barbeiro": caio.pk})

    assert list(resposta.context["agendamentos"]) == [meu]
    assert "Barba" not in resposta.content.decode()


def test_cliente_nao_ve_agenda(cliente_https):
    cliente_https.force_login(cliente("Ana"))
    assert cliente_https.get(PAINEL).status_code == 403


def test_agenda_vai_de_meia_noite_a_meia_noite(bruno, corte):
    primeiro = agendar(cliente("Ana"), corte, em(0, 0))
    agendar(cliente("Bia"), corte, em(0, 0, data=DIA + timedelta(days=1)))
    agendar(cliente("Caio"), corte, em(23, 50, data=DIA - timedelta(days=1)))
    assert list(agenda_do_dia(bruno, DIA)) == [primeiro]
