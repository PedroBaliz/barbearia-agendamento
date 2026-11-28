"""RF19 – Como barbeiro, quero agendar para um cliente que me pediu por mensagem (issue #67)."""

import threading
import time as relogio
from datetime import date, datetime, time, timedelta
from decimal import Decimal

import pytest
from django.contrib.messages import get_messages
from django.db import IntegrityError, connection
from django.urls import reverse
from django.utils import timezone

from agendamentos import services
from agendamentos.models import Agendamento, HorarioFuncionamento
from agendamentos.services import HorarioIndisponivel, agendar_pelo_barbeiro, criar_agendamento
from contas.models import Barbeiro, Usuario
from servicos.models import Servico

SEGUNDA = date(2030, 12, 2)
TELA = reverse("agendar_para_cliente")


def em(hora, minuto=0, data=SEGUNDA):
    return timezone.make_aware(datetime.combine(data, time(hora, minuto)))


def campo_inicio(dt):
    return timezone.localtime(dt).strftime("%Y-%m-%dT%H:%M")


def mensagens(resposta):
    return [str(m) for m in get_messages(resposta.wsgi_request)]


def criar_barbeiro(email, nome):
    usuario = Usuario.objects.create_user(email=email, password="x", nome=nome, papel="barbeiro")
    return Barbeiro.objects.create(usuario=usuario, especialidade="Cortes")


@pytest.fixture
def semana(db):
    for dia in range(7):
        HorarioFuncionamento.objects.create(dia_semana=dia, aberto=True, abertura=time(9), fechamento=time(11))


@pytest.fixture
def bruno(db):
    return criar_barbeiro("bruno@exemplo.com", "Bruno")


@pytest.fixture
def corte(bruno):
    return Servico.objects.create(barbeiro=bruno, nome="Corte", preco=Decimal("40.00"), duracao_min=30)


@pytest.fixture
def ana(db):
    return Usuario.objects.create_user(email="ana@exemplo.com", password="x", nome="Ana")


@pytest.fixture
def logado(cliente_https, bruno):
    cliente_https.force_login(bruno.usuario)
    return cliente_https


def enviar(cliente_web, servico, inicio, **cliente):
    dados = {"servico": servico.pk, "inicio": campo_inicio(inicio), "email": "", "nome": "", "telefone": ""}
    return cliente_web.post(TELA, {**dados, **cliente})


@pytest.mark.django_db
def test_barbeiro_agenda_para_cliente(logado, semana, corte, ana):
    """Critério 1: cliente com conta, pelo e-mail: nasce confirmado, sem aviso no painel, e aparece para ele."""
    resposta = enviar(logado, corte, em(9, 30), email="ANA@exemplo.com")

    assert resposta.status_code == 302
    assert resposta.url == f"{reverse('painel_barbeiro')}?data=2030-12-02"
    agendamento = Agendamento.objects.get()
    assert agendamento.cliente == ana
    assert agendamento.cliente_nome == ""
    assert agendamento.status == Agendamento.Status.CONFIRMADO
    assert agendamento.fim == em(10)
    assert agendamento.preco == Decimal("40.00")
    assert mensagens(resposta) == ["Agendado: Corte para Ana em 02/12 às 09:30."]

    logado.force_login(ana)
    assert list(logado.get(reverse("meus_agendamentos")).context["agendamentos"]) == [agendamento]


@pytest.mark.django_db
def test_cliente_sem_conta(logado, semana, corte):
    """Critério 2: sem conta, só nome e telefone; aparece na agenda do dia do barbeiro."""
    enviar(logado, corte, em(10), nome="  Seu Jorge  ", telefone="(61) 99999-0000")

    agendamento = Agendamento.objects.get()
    assert agendamento.cliente is None
    assert agendamento.nome_do_cliente == "Seu Jorge"
    assert agendamento.status == Agendamento.Status.CONFIRMADO

    html = logado.get(reverse("painel_barbeiro"), {"data": SEGUNDA.isoformat()}).content.decode()
    assert "Seu Jorge · Corte" in html
    assert "(61) 99999-0000" in html
    assert "Confirmado" in html


@pytest.mark.django_db
def test_sem_conta_nem_nome_e_recusado(logado, semana, corte):
    resposta = enviar(logado, corte, em(10))
    assert resposta.status_code == 200
    assert "Informe o nome do cliente ou o e-mail da conta dele." in resposta.content.decode()
    assert not Agendamento.objects.exists()


@pytest.mark.django_db
@pytest.mark.parametrize("email", ["ninguem@exemplo.com", "bruno@exemplo.com"])
def test_email_que_nao_e_de_cliente(logado, semana, corte, email):
    """Critério 5: e-mail sem conta, ou de um barbeiro, é recusado com mensagem clara."""
    resposta = enviar(logado, corte, em(10), email=email, nome="Alguém")
    assert "Nenhuma conta de cliente com este e-mail." in resposta.content.decode()
    assert not Agendamento.objects.exists()


@pytest.mark.django_db
def test_mantem_o_horario_escolhido_quando_o_formulario_tem_erro(logado, semana, corte):
    html = enviar(logado, corte, em(10)).content.decode()
    assert 'value="2030-12-02T10:00" autocomplete="off"\n             checked' in html


@pytest.mark.django_db
def test_sem_horario_escolhido(logado, semana, corte):
    resposta = logado.post(TELA, {"servico": corte.pk, "nome": "Jorge"})
    assert mensagens(resposta) == ["Escolha um horário."]
    assert not Agendamento.objects.exists()


@pytest.mark.django_db
def test_horario_ocupado(logado, semana, corte, ana):
    """Critério 3: as regras do RF06 valem: sem conflito com outro agendamento."""
    criar_agendamento(ana, corte.pk, em(9, 30))

    resposta = enviar(logado, corte, em(9, 45), nome="Jorge")

    assert resposta.status_code == 200
    assert mensagens(resposta) == ["Horário não está mais disponível. Escolha outro."]
    assert Agendamento.objects.count() == 1


@pytest.mark.django_db
@pytest.mark.parametrize(("hora", "minuto"), [(8, 0), (10, 45), (9, 7)])
def test_fora_da_grade(logado, semana, corte, hora, minuto):
    """Critério 3: antes da abertura, passando do fechamento ou fora do passo de 15 min."""
    enviar(logado, corte, em(hora, minuto), nome="Jorge")
    assert not Agendamento.objects.exists()


@pytest.mark.django_db
def test_nao_agenda_no_passado(logado, semana, corte):
    ontem = timezone.localdate() - timedelta(days=1)
    enviar(logado, corte, em(9, 30, data=ontem), nome="Jorge")
    assert not Agendamento.objects.exists()


@pytest.mark.django_db
def test_so_nos_proprios_servicos(logado, semana, bruno):
    """Critério 4: o serviço de outro barbeiro não pode ser usado."""
    caio = criar_barbeiro("caio@exemplo.com", "Caio")
    barba_do_caio = Servico.objects.create(barbeiro=caio, nome="Barba", preco=30, duracao_min=30)

    with pytest.raises(HorarioIndisponivel):
        agendar_pelo_barbeiro(bruno, barba_do_caio.pk, em(10), nome="Jorge")

    tela = logado.get(TELA, {"servico": barba_do_caio.pk, "data": SEGUNDA.isoformat()})
    assert "Barba" not in tela.content.decode()
    enviar(logado, barba_do_caio, em(10), nome="Jorge")
    assert not Agendamento.objects.exists()


@pytest.mark.django_db
def test_servico_inativo(semana, bruno, corte):
    Servico.objects.filter(pk=corte.pk).update(ativo=False)
    with pytest.raises(HorarioIndisponivel, match="Serviço indisponível."):
        agendar_pelo_barbeiro(bruno, corte.pk, em(10), nome="Jorge")


@pytest.mark.django_db
def test_tela_mostra_a_grade(logado, semana, corte):
    resposta = logado.get(TELA, {"servico": corte.pk, "data": SEGUNDA.isoformat()})
    horarios = [h.strftime("%H:%M") for h in resposta.context["horarios"]]
    assert horarios == ["09:00", "09:15", "09:30", "09:45", "10:00", "10:15", "10:30"]
    assert "Agendar</button>" in resposta.content.decode()


@pytest.mark.django_db
def test_tela_dia_fechado_e_data_passada(logado, corte):
    assert "Barbearia fechada neste dia." in logado.get(TELA, {"data": SEGUNDA.isoformat()}).content.decode()
    ontem = (timezone.localdate() - timedelta(days=1)).isoformat()
    assert "Escolha uma data a partir de hoje." in logado.get(TELA, {"data": ontem}).content.decode()


@pytest.mark.django_db
def test_tela_dia_lotado(logado, semana, corte):
    HorarioFuncionamento.objects.filter(dia_semana=SEGUNDA.weekday()).update(fechamento=time(9, 30))
    agendar_pelo_barbeiro(corte.barbeiro, corte.pk, em(9), nome="Jorge")
    html = logado.get(TELA, {"data": SEGUNDA.isoformat()}).content.decode()
    assert "Nenhum horário livre nesta data." in html


@pytest.mark.django_db
def test_barbeiro_sem_servico(logado):
    assert "Você ainda não tem serviço ativo." in logado.get(TELA).content.decode()
    assert logado.post(TELA, {"nome": "Jorge"}).status_code == 200


@pytest.mark.django_db
def test_painel_tem_o_atalho(logado):
    hoje = timezone.localdate().isoformat()
    assert f'href="{TELA}?data={hoje}"' in logado.get(reverse("painel_barbeiro")).content.decode()


@pytest.mark.django_db
def test_cliente_nao_acessa(cliente_https, corte, ana):
    cliente_https.force_login(ana)
    assert cliente_https.get(TELA).status_code == 403
    assert enviar(cliente_https, corte, em(10), nome="Jorge").status_code == 403


@pytest.mark.django_db
def test_sem_login_vai_para_o_login(cliente_https):
    resposta = cliente_https.get(TELA)
    assert resposta.status_code == 302
    assert resposta.url.startswith(reverse("entrar"))


@pytest.mark.django_db
def test_servico_exige_cliente_ou_nome(semana, bruno, corte):
    with pytest.raises(ValueError):
        agendar_pelo_barbeiro(bruno, corte.pk, em(10), nome="   ")


@pytest.mark.django_db
def test_banco_exige_cliente_ou_nome(corte):
    """A constraint garante a regra mesmo para quem grava sem passar pelo serviço."""
    with pytest.raises(IntegrityError):
        Agendamento.objects.create(
            barbeiro=corte.barbeiro, servico=corte, inicio=em(9), fim=em(9, 30), preco=corte.preco
        )


@pytest.mark.django_db(transaction=True)
def test_barbeiro_e_cliente_disputam_o_mesmo_horario(semana, corte, ana, monkeypatch):
    """Critério 3, com concorrência de verdade: a mesma trava do RF06 vale entre barbeiro e cliente."""
    if connection.vendor != "postgresql":
        pytest.skip("Trava de linha só existe no PostgreSQL (o SQLite trava o banco inteiro). Ver ADR 0003.")

    original = services.horarios_livres

    def conferir_devagar(*args, **kwargs):
        livres = original(*args, **kwargs)
        relogio.sleep(0.3)
        return livres

    monkeypatch.setattr(services, "horarios_livres", conferir_devagar)
    largada = threading.Barrier(2)
    resultados = []

    def tentar(reservar):
        try:
            largada.wait()
            reservar()
            resultados.append("gravado")
        except HorarioIndisponivel:
            resultados.append("recusado")
        finally:
            connection.close()

    tentativas = [
        lambda: criar_agendamento(ana, corte.pk, em(10)),
        lambda: agendar_pelo_barbeiro(corte.barbeiro, corte.pk, em(10), nome="Jorge"),
    ]
    threads = [threading.Thread(target=tentar, args=(t,)) for t in tentativas]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=20)

    assert sorted(resultados) == ["gravado", "recusado"]
    assert Agendamento.objects.filter(inicio=em(10)).count() == 1
