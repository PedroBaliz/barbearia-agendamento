"""RF06 – Como cliente, quero agendar um horário escolhendo serviço, barbeiro e data (issue #6)."""

import threading
import time as relogio
from datetime import date, datetime, time, timedelta
from decimal import Decimal

import pytest
from django.contrib.messages import get_messages
from django.db import connection
from django.urls import reverse
from django.utils import timezone

from agendamentos import services
from agendamentos.models import Agendamento, HorarioFuncionamento
from agendamentos.services import HorarioIndisponivel, criar_agendamento
from contas.models import Barbeiro, Usuario
from servicos.models import Servico

SEGUNDA = date(2030, 12, 2)
AGENDAR = reverse("agendar")


def em(hora, minuto=0, data=SEGUNDA):
    return timezone.make_aware(datetime.combine(data, time(hora, minuto)))


def campo_inicio(dt):
    return timezone.localtime(dt).strftime("%Y-%m-%dT%H:%M")


def mensagens(resposta):
    return [str(m) for m in get_messages(resposta.wsgi_request)]


@pytest.fixture
def semana(db):
    for dia in range(7):
        HorarioFuncionamento.objects.create(dia_semana=dia, aberto=True, abertura=time(9), fechamento=time(11))


@pytest.fixture
def barbeiro(db):
    usuario = Usuario.objects.create_user(email="bruno@exemplo.com", password="x", nome="Bruno", papel="barbeiro")
    return Barbeiro.objects.create(usuario=usuario, especialidade="Cortes")


@pytest.fixture
def corte(barbeiro):
    return Servico.objects.create(barbeiro=barbeiro, nome="Corte", preco=Decimal("40.00"), duracao_min=30)


@pytest.fixture
def ana(db):
    return Usuario.objects.create_user(email="ana@exemplo.com", password="x", nome="Ana")


@pytest.fixture
def logado(cliente_https, ana):
    cliente_https.force_login(ana)
    return cliente_https


def reservar(cliente_web, servico, inicio, **extra):
    return cliente_web.post(AGENDAR, {"servico": servico.pk, "inicio": campo_inicio(inicio), **extra})


@pytest.mark.django_db
def test_criar_agendamento(logado, semana, corte, ana):
    """Critério 1: cria confirmado (RF11 saiu do escopo), com fim = início + duração e o preço atual do serviço."""
    resposta = reservar(logado, corte, em(9, 30))

    assert resposta.status_code == 302
    assert resposta.url == reverse("meus_agendamentos")
    agendamento = Agendamento.objects.get()
    assert agendamento.cliente == ana
    assert agendamento.barbeiro == corte.barbeiro
    assert agendamento.status == Agendamento.Status.CONFIRMADO
    assert agendamento.inicio == em(9, 30)
    assert agendamento.fim == em(10)
    assert agendamento.preco == Decimal("40.00")
    assert "Agendado: Corte com Bruno em 02/12 às 09:30." in mensagens(resposta)[0]

    html = logado.get(reverse("meus_agendamentos")).content.decode()
    assert "Corte" in html
    assert "Confirmado" in html


@pytest.mark.django_db
def test_preco_fica_congelado_no_agendamento(logado, semana, corte):
    reservar(logado, corte, em(9, 30))
    Servico.objects.filter(pk=corte.pk).update(preco=Decimal("55.00"))
    assert Agendamento.objects.get().preco == Decimal("40.00")


@pytest.mark.django_db
def test_horario_reservado_some_da_grade(logado, semana, corte):
    reservar(logado, corte, em(9, 30))
    grade = logado.get(AGENDAR, {"servico": corte.pk, "data": SEGUNDA.isoformat()})
    assert "09:30" not in [h.strftime("%H:%M") for h in grade.context["horarios"]]


@pytest.mark.django_db
def test_horario_ja_reservado(logado, semana, corte):
    """Critério 2: se outro cliente reservou antes, vejo a mensagem e nada é gravado."""
    outro = Usuario.objects.create_user(email="caio@exemplo.com", password="x", nome="Caio")
    criar_agendamento(outro, corte.pk, em(9, 30))

    resposta = reservar(logado, corte, em(9, 45))  # 09:45–10:15 bate com 09:30–10:00

    assert resposta.status_code == 302
    assert resposta.url == f"{AGENDAR}?servico={corte.pk}&data=2030-12-02"
    assert mensagens(resposta) == ["Horário não está mais disponível. Escolha outro."]
    assert Agendamento.objects.count() == 1


@pytest.mark.django_db(transaction=True)
def test_duas_reservas_simultaneas_do_mesmo_horario(semana, corte, monkeypatch):
    """Critério 2, com concorrência de verdade: dois clientes confirmam o mesmo horário ao mesmo tempo.

    Um atraso artificial depois de conferir a agenda abre a janela da corrida: sem a trava de linha
    (SELECT ... FOR UPDATE no barbeiro), os dois passariam pela conferência e os dois seriam gravados.
    Com a trava, o segundo espera o primeiro e encontra o horário ocupado.
    """
    if connection.vendor != "postgresql":
        pytest.skip("Trava de linha só existe no PostgreSQL (o SQLite trava o banco inteiro). Ver ADR 0003.")

    original = services.horarios_livres

    def conferir_devagar(*args, **kwargs):
        livres = original(*args, **kwargs)
        relogio.sleep(0.3)
        return livres

    monkeypatch.setattr(services, "horarios_livres", conferir_devagar)
    clientes = [
        Usuario.objects.create_user(email=f"c{i}@exemplo.com", password="x", nome=f"Cliente {i}") for i in range(2)
    ]
    largada = threading.Barrier(2)
    resultados = []

    def tentar(cliente):
        try:
            largada.wait()
            criar_agendamento(cliente, corte.pk, em(10))
            resultados.append("gravado")
        except HorarioIndisponivel:
            resultados.append("recusado")
        finally:
            connection.close()

    threads = [threading.Thread(target=tentar, args=(c,)) for c in clientes]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=20)

    assert sorted(resultados) == ["gravado", "recusado"]
    assert Agendamento.objects.filter(inicio=em(10)).count() == 1


@pytest.mark.django_db
def test_barbeiro_vem_do_servico_e_nao_do_formulario(logado, semana, corte):
    """Critério 3: não dá para agendar o serviço de um barbeiro com outro barbeiro."""
    outro_usuario = Usuario.objects.create_user(email="o@exemplo.com", password="x", nome="Outro", papel="barbeiro")
    outro = Barbeiro.objects.create(usuario=outro_usuario, especialidade="Barba")

    reservar(logado, corte, em(9, 30), barbeiro=outro.pk)

    assert Agendamento.objects.get().barbeiro == corte.barbeiro


@pytest.mark.django_db
@pytest.mark.parametrize("o_que", ["servico", "perfil", "conta"])
def test_servico_ou_barbeiro_inativo(logado, semana, corte, o_que):
    """Critério 3: serviço inativo ou barbeiro inativo não pode ser agendado."""
    if o_que == "servico":
        Servico.objects.filter(pk=corte.pk).update(ativo=False)
    elif o_que == "perfil":
        Barbeiro.objects.filter(pk=corte.barbeiro_id).update(ativo=False)
    else:
        Usuario.objects.filter(pk=corte.barbeiro.usuario_id).update(is_active=False)

    resposta = reservar(logado, corte, em(9, 30))

    assert mensagens(resposta) == ["Serviço indisponível."]
    assert not Agendamento.objects.exists()


@pytest.mark.django_db
def test_nao_agenda_no_passado(logado, semana, corte):
    """Critério 4: não é possível agendar no passado."""
    ontem = timezone.localdate() - timedelta(days=1)
    reservar(logado, corte, em(9, 30, data=ontem))
    assert not Agendamento.objects.exists()


@pytest.mark.django_db
@pytest.mark.parametrize(("hora", "minuto"), [(8, 0), (10, 45), (9, 7)])
def test_nao_agenda_fora_da_grade(logado, semana, corte, hora, minuto):
    """Antes da abertura, terminando depois do fechamento ou fora do passo de 15 min: recusado."""
    reservar(logado, corte, em(hora, minuto))
    assert not Agendamento.objects.exists()


@pytest.mark.django_db
@pytest.mark.parametrize("valor", ["", "amanha", "2030-12-02T25:00"])
def test_inicio_invalido(logado, semana, corte, valor):
    resposta = logado.post(AGENDAR, {"servico": corte.pk, "inicio": valor})
    assert mensagens(resposta) == ["Horário não está mais disponível. Escolha outro."]
    assert not Agendamento.objects.exists()


@pytest.mark.django_db
def test_sem_login_vai_para_o_login(cliente_https, semana, corte):
    """Critério 5: sem login, vai para o login (e o `next` traz de volta ao agendamento)."""
    resposta = cliente_https.get(AGENDAR, {"servico": corte.pk})
    assert resposta.status_code == 302
    assert resposta.url.startswith(reverse("entrar"))
    assert "next=/agendar/" in resposta.url
    assert reservar(cliente_https, corte, em(9, 30)).status_code == 302
    assert not Agendamento.objects.exists()


@pytest.mark.django_db
def test_barbeiro_nao_agenda(cliente_https, semana, corte):
    cliente_https.force_login(corte.barbeiro.usuario)
    grade = cliente_https.get(AGENDAR, {"servico": corte.pk, "data": SEGUNDA.isoformat()})
    assert "Só contas de cliente podem agendar." in grade.content.decode()
    assert 'name="inicio"' not in grade.content.decode()
    assert reservar(cliente_https, corte, em(9, 30)).status_code == 403
    assert not Agendamento.objects.exists()


@pytest.mark.django_db
def test_grade_do_cliente_tem_botoes(logado, semana, corte):
    html = logado.get(AGENDAR, {"servico": corte.pk, "data": SEGUNDA.isoformat()}).content.decode()
    assert 'name="inicio" value="2030-12-02T09:00"' in html


@pytest.mark.django_db
def test_meus_agendamentos_mostra_so_os_meus(logado, semana, corte):
    outro = Usuario.objects.create_user(email="caio@exemplo.com", password="x", nome="Caio")
    criar_agendamento(outro, corte.pk, em(9))
    reservar(logado, corte, em(10))

    lista = list(logado.get(reverse("meus_agendamentos")).context["agendamentos"])

    assert [a.inicio for a in lista] == [em(10)]


@pytest.mark.django_db
def test_mudar_horario_de_funcionamento_nao_cancela_agendamentos(cliente_https, semana, corte, ana):
    """RF18, critério 4 (teste completo): fechar o dia não cancela o que já estava agendado."""
    agendamento = criar_agendamento(ana, corte.pk, em(9, 30))
    admin = Usuario.objects.create_superuser(email="admin@exemplo.com", password="x", nome="Admin")
    cliente_https.force_login(admin)
    dados = {}
    for dia in range(7):
        dados[f"dia{dia}-abertura"], dados[f"dia{dia}-fechamento"] = "09:00", "11:00"
        if dia != SEGUNDA.weekday():
            dados[f"dia{dia}-aberto"] = "on"

    assert cliente_https.post(reverse("horario_funcionamento"), dados).status_code == 302

    agendamento.refresh_from_db()
    assert agendamento.status == Agendamento.Status.CONFIRMADO
    assert not HorarioFuncionamento.objects.get(dia_semana=SEGUNDA.weekday()).aberto
