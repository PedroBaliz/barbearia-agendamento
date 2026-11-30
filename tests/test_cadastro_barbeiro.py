"""RF04 – Cadastro de barbeiro com nome e especialidade (issue #4).

Desde 30/11 o cadastro de barbeiro é feito só pelo admin, no Django Admin (decisão do Pedro, ADR 0008):
o cadastro público deixava qualquer pessoa aparecer na vitrine como barbeiro. As regras do RF04 continuam
as mesmas, no mesmo formulário (CadastroBarbeiroForm), agora usado pelo admin.
"""

import pytest
from django.urls import reverse

from contas.forms import CadastroBarbeiroForm
from contas.models import Barbeiro, Usuario

URL = reverse("admin:contas_barbeiro_add")
DADOS = {
    "nome": "Bruno Lima",
    "email": "bruno@exemplo.com",
    "especialidade": "Degradê e barba",
    "senha": "navalha-afiada-7",
}

pytestmark = pytest.mark.django_db


@pytest.fixture
def admin_https(cliente_https):
    cliente_https.force_login(Usuario.objects.create_superuser(email="admin@exemplo.com", password="x", nome="Admin"))
    return cliente_https


def test_cadastro_barbeiro(admin_https):
    """Critério 1: cria usuário com papel barbeiro e o perfil de barbeiro ligado a ele."""
    resposta = admin_https.post(URL, DADOS)

    assert resposta.status_code == 302
    usuario = Usuario.objects.get(email="bruno@exemplo.com")
    assert usuario.papel == Usuario.Papel.BARBEIRO
    assert usuario.check_password(DADOS["senha"])
    assert usuario.barbeiro.especialidade == "Degradê e barba"
    assert usuario.barbeiro.ativo


def test_tela_de_cadastro_barbeiro_abre(admin_https):
    resposta = admin_https.get(URL)
    assert resposta.status_code == 200
    assert list(resposta.context["adminform"].form.fields) == ["nome", "email", "senha", "especialidade"]


def test_cadastro_publico_de_barbeiro_nao_existe_mais(cliente_https):
    """Decisão de 30/11: ninguém se cadastra sozinho como barbeiro."""
    assert cliente_https.get("/contas/cadastro/barbeiro/").status_code == 404
    assert cliente_https.post("/contas/cadastro/barbeiro/", DADOS).status_code == 404
    assert "Peça seu acesso à barbearia." in cliente_https.get(reverse("cadastro")).content.decode()
    assert not Usuario.objects.exists()


@pytest.mark.parametrize("especialidade", ["", "   "])
def test_especialidade_em_branco(admin_https, especialidade):
    """Critério 2: sem especialidade o cadastro não conclui e o campo fica destacado."""
    resposta = admin_https.post(URL, {**DADOS, "especialidade": especialidade})

    assert resposta.status_code == 200
    assert "Este campo é obrigatório." in resposta.context["adminform"].form.errors["especialidade"]
    assert 'id="id_especialidade"' in resposta.content.decode()
    assert "errors" in resposta.content.decode()
    assert Usuario.objects.count() == 1  # só o admin
    assert not Barbeiro.objects.exists()


def test_email_ja_cadastrado(admin_https):
    """Critério 3: e-mail existente mostra "E-mail já cadastrado" (vale também para e-mail de cliente)."""
    Usuario.objects.create_user(email="bruno@exemplo.com", password="outra-senha-123", nome="Cliente")

    resposta = admin_https.post(URL, {**DADOS, "email": "Bruno@Exemplo.com"})

    assert "E-mail já cadastrado" in resposta.content.decode()
    assert Usuario.objects.count() == 2  # o cliente e o admin
    assert not Barbeiro.objects.exists()


def test_barbeiro_aparece_entre_os_disponiveis(admin_https):
    """Critério 4: depois do cadastro, o barbeiro está na lista de disponíveis para agendamento."""
    admin_https.post(URL, DADOS)

    disponiveis = Barbeiro.objects.disponiveis()
    assert [b.usuario.email for b in disponiveis] == ["bruno@exemplo.com"]


def test_disponiveis_exclui_inativos():
    for i, (perfil_ativo, conta_ativa) in enumerate([(True, True), (False, True), (True, False)]):
        usuario = Usuario.objects.create_user(
            email=f"b{i}@exemplo.com", password="x", nome=f"B{i}", papel="barbeiro", is_active=conta_ativa
        )
        Barbeiro.objects.create(usuario=usuario, especialidade="Corte", ativo=perfil_ativo)

    assert [b.usuario.email for b in Barbeiro.objects.disponiveis()] == ["b0@exemplo.com"]


def test_falha_no_perfil_nao_deixa_usuario_orfao(monkeypatch):
    """Usuário e perfil são gravados na mesma transação."""
    form = CadastroBarbeiroForm(DADOS)
    assert form.is_valid()

    def falhar(**_):
        raise RuntimeError("banco caiu")

    monkeypatch.setattr(Barbeiro.objects, "create", falhar)
    with pytest.raises(RuntimeError):
        form.save()
    assert not Usuario.objects.exists()


def test_save_sem_commit_recusado():
    form = CadastroBarbeiroForm(DADOS)
    assert form.is_valid()
    with pytest.raises(ValueError):
        form.save(commit=False)


def test_str_do_barbeiro():
    usuario = Usuario.objects.create_user(email="c@exemplo.com", password="x", nome="Caio", papel="barbeiro")
    assert str(Barbeiro.objects.create(usuario=usuario, especialidade="Navalha")) == "Caio (Navalha)"


def test_cadastro_de_cliente_continua_cliente(cliente_https):
    cliente_https.post(reverse("cadastro"), {k: v for k, v in DADOS.items() if k != "especialidade"})
    usuario = Usuario.objects.get()
    assert usuario.papel == Usuario.Papel.CLIENTE
    assert not Barbeiro.objects.exists()
