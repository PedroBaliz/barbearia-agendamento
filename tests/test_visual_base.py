"""Base visual Corte Logo (issue #87): arquivos servidos pelo próprio site e navegação por perfil."""

import re

import pytest
from django.urls import reverse

from contas.models import Barbeiro, Usuario

HOME = reverse("home")

pytestmark = pytest.mark.django_db


def _menu(html):
    """Só o trecho da barra de navegação, para não confundir com os botões da página."""
    return html[html.index('id="menu"') : html.index("</nav>")]


def test_sem_dependencia_de_cdn(cliente_https):
    """Plano B (risco R5): CSS, JS e fonte vêm do próprio site, nada de endereço externo."""
    html = cliente_https.get(HOME).content.decode()
    externos = re.findall(r'(?:href|src)="(https?://[^"]+)"', html)
    assert externos == []
    assert "/static/core/vendor/bootstrap/bootstrap.min.css" in html
    assert "/static/core/vendor/bootstrap/bootstrap.bundle.min.js" in html
    assert "/static/core/css/corte-logo.css" in html


@pytest.mark.parametrize(
    "caminho",
    [
        "core/vendor/bootstrap/bootstrap.min.css",
        "core/vendor/bootstrap/bootstrap.bundle.min.js",
        "core/vendor/fontes/montserrat-latin-wght-normal.woff2",
        "core/css/corte-logo.css",
        "core/marca/simbolo.png",
        "core/marca/favicon-32.png",
    ],
)
def test_arquivos_estaticos_existem(caminho):
    from django.contrib.staticfiles import finders

    assert finders.find(caminho), caminho


def test_favicon_e_logo_na_barra(cliente_https):
    html = cliente_https.get(HOME).content.decode()
    assert 'rel="icon"' in html and "core/marca/favicon-32.png" in html
    assert 'class="cl-marca"' in html and "core/marca/simbolo.png" in html


def test_menu_do_visitante(cliente_https):
    menu = _menu(cliente_https.get(HOME).content.decode())
    assert reverse("entrar") in menu
    assert reverse("cadastro") in menu
    assert reverse("lista_servicos") in menu
    assert "Sair" not in menu


def test_menu_do_cliente(cliente_https):
    cliente_https.force_login(Usuario.objects.create_user(email="ana@exemplo.com", password="x", nome="Ana"))
    menu = _menu(cliente_https.get(HOME).content.decode())
    assert reverse("meus_agendamentos") in menu
    assert reverse("minha_conta") in menu
    assert "Sair" in menu
    assert reverse("painel_barbeiro") not in menu
    assert reverse("entrar") not in menu


def test_menu_do_barbeiro(cliente_https):
    usuario = Usuario.objects.create_user(email="bruno@exemplo.com", password="x", nome="Bruno", papel="barbeiro")
    Barbeiro.objects.create(usuario=usuario, especialidade="Cortes")
    cliente_https.force_login(usuario)
    menu = _menu(cliente_https.get(reverse("painel_barbeiro")).content.decode())
    assert reverse("painel_barbeiro") in menu
    assert reverse("meus_servicos") in menu
    assert reverse("bloqueios") in menu
    assert reverse("meus_agendamentos") not in menu
    assert 'aria-current="page"' in menu


def test_menu_do_admin(cliente_https):
    admin = Usuario.objects.create_superuser(email="dono@exemplo.com", password="x", nome="Dono")
    cliente_https.force_login(admin)
    menu = _menu(cliente_https.get(HOME).content.decode())
    assert reverse("horario_funcionamento") in menu
    assert reverse("admin:index") in menu
