"""Tela inicial e vitrine (issue #88): destaques, contagem, estados vazios e dados extremos."""

from decimal import Decimal

import pytest
from django.urls import reverse

from contas.models import Barbeiro, Usuario
from servicos.models import Servico

HOME = reverse("home")
LISTA = reverse("lista_servicos")

pytestmark = pytest.mark.django_db


@pytest.fixture
def barbeiro():
    usuario = Usuario.objects.create_user(email="bruno@exemplo.com", password="x", nome="Bruno", papel="barbeiro")
    return Barbeiro.objects.create(usuario=usuario, especialidade="Cortes")


def servico(barbeiro, nome, preco="40.00"):
    return Servico.objects.create(barbeiro=barbeiro, nome=nome, preco=Decimal(preco), duracao_min=30)


def test_inicio_mostra_ate_tres_destaques(cliente_https, barbeiro):
    for nome in ["A", "B", "C", "D"]:
        servico(barbeiro, f"Serviço {nome}")
    resposta = cliente_https.get(HOME)
    assert [s.nome for s in resposta.context["destaques"]] == ["Serviço A", "Serviço B", "Serviço C"]
    html = resposta.content.decode()
    assert html.count("data-servico-cartao=") == 3
    assert "Como funciona" in html


def test_inicio_sem_servicos_nao_mostra_destaques(cliente_https):
    html = cliente_https.get(HOME).content.decode()
    assert "data-servico-cartao=" not in html
    assert "Ver todos" not in html


def test_inicio_logado_mostra_atalhos_e_nao_a_chamada(cliente_https, barbeiro):
    cliente_https.force_login(barbeiro.usuario)
    html = cliente_https.get(HOME).content.decode()
    assert 'class="cl-atalhos"' in html
    assert reverse("agendar_para_cliente") in html
    assert "Como funciona" not in html


def test_vitrine_conta_os_servicos(cliente_https, barbeiro):
    servico(barbeiro, "Corte")
    assert "1 serviço disponível" in cliente_https.get(LISTA).content.decode()
    servico(barbeiro, "Barba")
    assert "2 serviços disponíveis" in cliente_https.get(LISTA).content.decode()


def test_vitrine_filtrada_vazia_oferece_ver_todos(cliente_https, barbeiro):
    html = cliente_https.get(LISTA, {"barbeiro": barbeiro.pk}).content.decode()
    assert "para este barbeiro" in html
    assert f'href="{LISTA}"' in html


def test_nome_longo_nao_quebra_o_cartao(cliente_https, barbeiro):
    """break-ui: nome enorme sem espaço e preço alto continuam na página, inteiros."""
    nome = "Corte" + "x" * 80
    servico(barbeiro, nome, preco="1250.00")
    html = cliente_https.get(LISTA).content.decode()
    assert nome in html
    assert "R$ 1250,00" in html or "R$ 1.250,00" in html
