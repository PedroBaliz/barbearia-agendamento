"""Tela inicial (issue #82): sem os textos da v0.3.0 ("Em construção", "próximas entregas")."""

import pytest
from django.urls import reverse

from contas.models import Barbeiro, Usuario

HOME = reverse("home")
TEXTOS_ANTIGOS = ["Em construção", "próximas entregas"]

pytestmark = pytest.mark.django_db


def test_home_deslogada_sem_texto_antigo(cliente_https):
    html = cliente_https.get(HOME).content.decode()
    for texto in TEXTOS_ANTIGOS:
        assert texto not in html
    assert "Agende seu horário sem mensagem nem espera" in html
    assert "O horário já fica confirmado." in html


def test_home_do_cliente(cliente_https):
    cliente_https.force_login(Usuario.objects.create_user(email="ana@exemplo.com", password="x", nome="Ana"))
    html = cliente_https.get(HOME).content.decode()
    for texto in TEXTOS_ANTIGOS:
        assert texto not in html
    assert "Olá, Ana!" in html
    assert "veja os horários livres e agende" in html


def test_home_do_barbeiro(cliente_https):
    usuario = Usuario.objects.create_user(email="bruno@exemplo.com", password="x", nome="Bruno", papel="barbeiro")
    Barbeiro.objects.create(usuario=usuario, especialidade="Cortes")
    cliente_https.force_login(usuario)
    html = cliente_https.get(HOME).content.decode()
    for texto in TEXTOS_ANTIGOS:
        assert texto not in html
    assert "Sua agenda do dia e as novidades dos clientes estão no seu painel." in html


def test_home_do_admin(cliente_https):
    cliente_https.force_login(Usuario.objects.create_superuser(email="admin@exemplo.com", password="x", nome="Admin"))
    assert "Bem-vindo ao Corte Logo." in cliente_https.get(HOME).content.decode()
