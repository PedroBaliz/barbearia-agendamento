"""RF16 – Como admin, quero ver todos os agendamentos da barbearia (issue #16).

O painel do admin é o Django Admin (ADR 0008). O admin da barbearia é o superusuário
(`createsuperuser`, papel admin).
"""

from datetime import timedelta

import pytest
from django.urls import reverse
from django.utils import timezone

from agendamentos.models import Agendamento
from contas.models import Barbeiro, Usuario
from servicos.models import Servico

LISTA = reverse("admin:agendamentos_agendamento_changelist")

pytestmark = pytest.mark.django_db


def criar_barbeiro(email, nome):
    usuario = Usuario.objects.create_user(email=email, password="x", nome=nome, papel="barbeiro")
    return Barbeiro.objects.create(usuario=usuario, especialidade="Cortes")


def agendar(servico, cliente=None, nome="", dias=1, status=Agendamento.Status.CONFIRMADO):
    inicio = timezone.now().replace(microsecond=0) + timedelta(days=dias)
    return Agendamento.objects.create(
        cliente=cliente,
        cliente_nome=nome,
        barbeiro=servico.barbeiro,
        servico=servico,
        inicio=inicio,
        fim=inicio + timedelta(minutes=servico.duracao_min),
        preco=servico.preco,
        status=status,
    )


@pytest.fixture
def cenario():
    bruno, caio = criar_barbeiro("bruno@exemplo.com", "Bruno"), criar_barbeiro("caio@exemplo.com", "Caio")
    corte = Servico.objects.create(barbeiro=bruno, nome="Corte", preco=40, duracao_min=30)
    barba = Servico.objects.create(barbeiro=caio, nome="Barba", preco=30, duracao_min=20)
    ana = Usuario.objects.create_user(email="ana@exemplo.com", password="x", nome="Ana")
    return {
        "bruno": bruno,
        "caio": caio,
        "do_bruno": agendar(corte, cliente=ana),
        "do_caio": agendar(barba, nome="Jorge Balcão", dias=2),
        "cancelado": agendar(corte, cliente=ana, dias=3, status=Agendamento.Status.CANCELADO),
        "passado": agendar(barba, cliente=ana, dias=-10),
    }


@pytest.fixture
def admin_logado(cliente_https):
    admin = Usuario.objects.create_superuser(email="admin@exemplo.com", password="x", nome="Admin")
    cliente_https.force_login(admin)
    return cliente_https


def ids(resposta):
    return {a.pk for a in resposta.context["cl"].result_list}


def test_admin_agendamentos(admin_logado, cenario):
    """Critério 1: o admin vê os agendamentos de todos os barbeiros."""
    resposta = admin_logado.get(LISTA)

    assert resposta.status_code == 200
    assert ids(resposta) == {a.pk for a in Agendamento.objects.all()}
    html = resposta.content.decode()
    assert "Ana" in html
    assert "Jorge Balcão" in html


def test_filtrar_por_barbeiro_status_e_data(admin_logado, cenario):
    """Critério 2: filtros por barbeiro, status e data."""
    assert ids(admin_logado.get(LISTA, {"barbeiro__id__exact": cenario["caio"].pk})) == {
        cenario["do_caio"].pk,
        cenario["passado"].pk,
    }
    assert ids(admin_logado.get(LISTA, {"status__exact": "cancelado"})) == {cenario["cancelado"].pk}

    dia = timezone.localtime(cenario["do_bruno"].inicio)
    por_data = admin_logado.get(LISTA, {"inicio__year": dia.year, "inicio__month": dia.month, "inicio__day": dia.day})
    assert cenario["do_bruno"].pk in ids(por_data)
    assert cenario["passado"].pk not in ids(por_data)


@pytest.mark.parametrize(("busca", "esperado"), [("Ana", {"do_bruno", "cancelado", "passado"}), ("Jorge", {"do_caio"})])
def test_buscar_pelo_nome_do_cliente(admin_logado, cenario, busca, esperado):
    """Critério 2: busca pelo nome do cliente, com conta ou sem conta (RF19)."""
    assert ids(admin_logado.get(LISTA, {"q": busca})) == {cenario[nome].pk for nome in esperado}


@pytest.mark.parametrize("papel", ["cliente", "barbeiro"])
def test_quem_nao_e_admin_nao_acessa(cliente_https, cenario, papel):
    """Critério 3: cliente e barbeiro não acessam o painel (vão para o login do admin)."""
    usuario = cenario["bruno"].usuario if papel == "barbeiro" else Usuario.objects.get(email="ana@exemplo.com")
    cliente_https.force_login(usuario)

    resposta = cliente_https.get(LISTA)

    assert resposta.status_code == 302
    assert resposta.url.startswith(reverse("admin:login"))


def test_sem_login_nao_acessa(cliente_https):
    resposta = cliente_https.get(LISTA)
    assert resposta.status_code == 302
    assert resposta.url.startswith(reverse("admin:login"))
