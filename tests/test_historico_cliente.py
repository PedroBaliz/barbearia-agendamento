"""RF08 – Como cliente, quero ver meus agendamentos futuros e passados (issue #8)."""

from datetime import timedelta
from decimal import Decimal

import pytest
from django.urls import reverse
from django.utils import timezone

from agendamentos.models import Agendamento
from contas.models import Barbeiro, Usuario
from servicos.models import Servico

LISTA = reverse("meus_agendamentos")

pytestmark = pytest.mark.django_db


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


def agendar(cliente, servico, horas, status=Agendamento.Status.CONFIRMADO, preco=None):
    """Agendamento `horas` a partir de agora (negativo = passado)."""
    inicio = timezone.now().replace(second=0, microsecond=0) + timedelta(hours=horas)
    return Agendamento.objects.create(
        cliente=cliente,
        barbeiro=servico.barbeiro,
        servico=servico,
        inicio=inicio,
        fim=inicio + timedelta(minutes=servico.duracao_min),
        preco=preco or servico.preco,
        status=status,
    )


def test_historico_cliente(logado, corte, ana):
    """Critério 1: duas listas: próximos em ordem crescente e anteriores em ordem decrescente."""
    depois = agendar(ana, corte, 48)
    logo = agendar(ana, corte, 2)
    ontem = agendar(ana, corte, -24, Agendamento.Status.CONCLUIDO)
    mes_passado = agendar(ana, corte, -24 * 30, Agendamento.Status.CANCELADO)

    resposta = logado.get(LISTA)

    assert list(resposta.context["agendamentos"]) == [logo, depois]
    assert list(resposta.context["anteriores"]) == [ontem, mes_passado]
    html = resposta.content.decode()
    assert html.index("Próximos") < html.index("Anteriores")
    assert html.index(f'data-agendamento="{ontem.pk}"') < html.index(f'data-agendamento="{mes_passado.pk}"')


def test_cada_item_mostra_os_dados(logado, corte, ana):
    """Critério 2: data, horário, barbeiro, serviço, preço e status."""
    passado = agendar(ana, corte, -24, Agendamento.Status.CONCLUIDO)
    quando = timezone.localtime(passado.inicio)

    html = logado.get(LISTA).content.decode()
    cartao = html[html.index(f'data-agendamento="{passado.pk}"') :]

    assert quando.strftime("%d/%m/%Y") in cartao
    assert f"às {quando:%H:%M}" in cartao
    assert "com Bruno" in cartao
    assert "Corte" in cartao
    assert "R$ 40,00" in cartao or "R$ 40.00" in cartao
    assert "Concluído" in cartao


def test_preco_gravado_no_agendamento(logado, corte, ana):
    """Critério 3: o preço é o gravado no agendamento, mesmo que o serviço tenha mudado depois."""
    agendar(ana, corte, -24, Agendamento.Status.CONCLUIDO, preco=Decimal("35.00"))
    Servico.objects.filter(pk=corte.pk).update(preco=Decimal("55.00"))

    html = logado.get(LISTA).content.decode()

    assert "R$ 35" in html
    assert "R$ 55" not in html


def test_so_os_meus(logado, corte, ana):
    """Critério 4: nunca aparecem os agendamentos de outros clientes."""
    caio = Usuario.objects.create_user(email="caio@exemplo.com", password="x", nome="Caio")
    do_caio_passado, do_caio_futuro = agendar(caio, corte, -24), agendar(caio, corte, 24)
    meu = agendar(ana, corte, -48)

    resposta = logado.get(LISTA)

    assert list(resposta.context["anteriores"]) == [meu]
    assert list(resposta.context["agendamentos"]) == []
    html = resposta.content.decode()
    for alheio in (do_caio_passado, do_caio_futuro):
        assert f'data-agendamento="{alheio.pk}"' not in html


def test_anterior_nao_tem_botao_cancelar(logado, corte, ana):
    passado = agendar(ana, corte, -24)
    html = logado.get(LISTA).content.decode()
    assert reverse("cancelar_agendamento", args=[passado.pk]) not in html


def test_em_andamento_fica_nos_proximos(logado, corte, ana):
    """Começou há 10 min e termina daqui a 20: ainda é "próximo", mas sem o botão Cancelar."""
    em_andamento = agendar(ana, corte, -1 / 6)
    resposta = logado.get(LISTA)
    assert list(resposta.context["agendamentos"]) == [em_andamento]
    assert reverse("cancelar_agendamento", args=[em_andamento.pk]) not in resposta.content.decode()


def test_sem_historico_nao_mostra_anteriores(logado, corte, ana):
    agendar(ana, corte, 24)
    html = logado.get(LISTA).content.decode()
    assert "Anteriores" not in html


def test_sem_nada(logado):
    html = logado.get(LISTA).content.decode()
    assert "Você não tem agendamentos marcados." in html
    assert "Anteriores" not in html


def test_sem_login_vai_para_o_login(cliente_https):
    resposta = cliente_https.get(LISTA)
    assert resposta.status_code == 302
    assert resposta.url.startswith(reverse("entrar"))
