"""RF17 – Como admin, quero cadastrar e remover barbeiros (issue #17).

O painel do admin é o Django Admin (ADR 0008). "Remover" é desativar: apagar quebraria o histórico.
"""

from datetime import timedelta

import pytest
from django.contrib.messages import get_messages
from django.urls import reverse
from django.utils import timezone

from agendamentos.models import Agendamento
from contas.models import Barbeiro, Usuario
from servicos.models import Servico

LISTA = reverse("admin:contas_barbeiro_changelist")
NOVO = reverse("admin:contas_barbeiro_add")

pytestmark = pytest.mark.django_db


@pytest.fixture
def admin_logado(cliente_https):
    cliente_https.force_login(Usuario.objects.create_superuser(email="admin@exemplo.com", password="x", nome="Admin"))
    return cliente_https


@pytest.fixture
def bruno():
    usuario = Usuario.objects.create_user(email="bruno@exemplo.com", password="x", nome="Bruno", papel="barbeiro")
    return Barbeiro.objects.create(usuario=usuario, especialidade="Cortes")


def mensagens(resposta):
    return [str(m) for m in get_messages(resposta.wsgi_request)]


def cadastrar(cliente_web, **campos):
    dados = {"nome": "Caio", "email": "caio@exemplo.com", "senha": "senha-forte-123", "especialidade": "Barba"}
    return cliente_web.post(NOVO, {**dados, **campos})


def acao(cliente_web, nome, *barbeiros):
    return cliente_web.post(LISTA, {"action": nome, "_selected_action": [b.pk for b in barbeiros]}, follow=True)


def test_admin_barbeiros(admin_logado):
    """Critério 1: cadastro com nome, e-mail e especialidade; passa a aparecer para agendamento."""
    resposta = cadastrar(admin_logado)

    assert resposta.status_code == 302
    caio = Barbeiro.objects.get(usuario__email="caio@exemplo.com")
    assert caio.usuario.nome == "Caio"
    assert caio.usuario.papel == Usuario.Papel.BARBEIRO
    assert caio.usuario.check_password("senha-forte-123")
    assert caio.especialidade == "Barba"
    assert caio in Barbeiro.objects.disponiveis()


@pytest.mark.parametrize(
    ("campos", "erro"),
    [
        ({"email": "bruno@exemplo.com"}, "E-mail já cadastrado."),
        ({"especialidade": ""}, "Este campo é obrigatório."),
        ({"senha": "123"}, "Esta senha é muito curta"),
    ],
)
def test_cadastro_invalido(admin_logado, bruno, campos, erro):
    """As mesmas regras do RF04: e-mail único, especialidade obrigatória e senha válida."""
    resposta = cadastrar(admin_logado, **campos)

    assert resposta.status_code == 200
    assert erro in resposta.content.decode()
    assert not Usuario.objects.filter(email="caio@exemplo.com").exists()


def test_editar_nao_pede_senha(admin_logado, bruno):
    tela = admin_logado.get(reverse("admin:contas_barbeiro_change", args=[bruno.pk])).content.decode()
    assert 'name="senha"' not in tela
    assert 'name="especialidade"' in tela


def test_remover_e_desativar(admin_logado, bruno):
    """Critério 2: remover é desativar: some da lista de agendamento e o histórico continua."""
    corte = Servico.objects.create(barbeiro=bruno, nome="Corte", preco=40, duracao_min=30)
    inicio = timezone.now() - timedelta(days=5)
    antigo = Agendamento.objects.create(
        cliente_nome="Jorge", barbeiro=bruno, servico=corte, inicio=inicio, fim=inicio + timedelta(minutes=30), preco=40
    )

    resposta = acao(admin_logado, "desativar", bruno)

    assert "1 barbeiro(s) desativado(s)." in mensagens(resposta)
    bruno.refresh_from_db()
    assert not bruno.ativo
    assert bruno not in Barbeiro.objects.disponiveis()
    assert not Servico.objects.disponiveis().exists()
    assert Agendamento.objects.filter(pk=antigo.pk).exists()


def test_nao_ha_como_apagar(admin_logado, bruno):
    """Apagar quebraria o histórico: nem a ação nem a tela de exclusão existem."""
    lista = admin_logado.get(LISTA).content.decode()
    assert "delete_selected" not in lista
    assert admin_logado.get(reverse("admin:contas_barbeiro_delete", args=[bruno.pk])).status_code == 403
    assert Barbeiro.objects.filter(pk=bruno.pk).exists()


def test_aviso_ao_desativar_com_agendamentos_futuros(admin_logado, bruno):
    """Critério 3 (ajustado): sou avisado de que há agendamentos futuros, que continuam marcados."""
    corte = Servico.objects.create(barbeiro=bruno, nome="Corte", preco=40, duracao_min=30)
    inicio = timezone.now() + timedelta(days=2)
    Agendamento.objects.create(
        cliente_nome="Jorge", barbeiro=bruno, servico=corte, inicio=inicio, fim=inicio + timedelta(minutes=30), preco=40
    )

    assert ">1<" in admin_logado.get(LISTA).content.decode().replace(" ", "")  # coluna "agendamentos futuros"
    resposta = acao(admin_logado, "desativar", bruno)

    assert mensagens(resposta)[0].startswith("Atenção: Bruno tem 1 agendamento(s) futuro(s)")


def test_reativar(admin_logado, bruno):
    Barbeiro.objects.filter(pk=bruno.pk).update(ativo=False)
    assert "1 barbeiro(s) reativado(s)." in mensagens(acao(admin_logado, "reativar", bruno))
    bruno.refresh_from_db()
    assert bruno.ativo


@pytest.mark.parametrize("papel", ["cliente", "barbeiro"])
def test_quem_nao_e_admin_nao_acessa(cliente_https, bruno, papel):
    usuario = bruno.usuario if papel == "barbeiro" else Usuario.objects.create_user(email="a@e.com", nome="Ana")
    cliente_https.force_login(usuario)
    assert cliente_https.get(NOVO).status_code == 302
    assert cadastrar(cliente_https).status_code == 302
    assert not Usuario.objects.filter(email="caio@exemplo.com").exists()
