"""RF10 – Como barbeiro, quero bloquear horários em que não estarei disponível (issue #10)."""

import threading
import time as relogio
from datetime import date, datetime, time, timedelta

import pytest
from django.contrib.messages import get_messages
from django.db import connection
from django.urls import reverse
from django.utils import timezone

from agendamentos import services
from agendamentos.models import Agendamento, BloqueioHorario, HorarioFuncionamento
from agendamentos.services import (
    ConflitoComAgendamento,
    HorarioIndisponivel,
    bloqueios_futuros,
    criar_agendamento,
    criar_bloqueio,
    horarios_livres,
    remover_bloqueio,
)
from contas.models import Barbeiro, Usuario
from servicos.models import Servico

SEGUNDA = date(2030, 12, 2)
TELA = reverse("bloqueios")


def em(hora, minuto=0, data=SEGUNDA):
    return timezone.make_aware(datetime.combine(data, time(hora, minuto)))


def campo(dt):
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
def corte(db):
    return Servico.objects.create(
        barbeiro=criar_barbeiro("bruno@exemplo.com", "Bruno"), nome="Corte", preco=40, duracao_min=30
    )


@pytest.fixture
def bruno(corte):
    return corte.barbeiro


@pytest.fixture
def ana(db):
    return Usuario.objects.create_user(email="ana@exemplo.com", password="x", nome="Ana")


@pytest.fixture
def logado(cliente_https, bruno):
    cliente_https.force_login(bruno.usuario)
    return cliente_https


def bloquear(cliente_web, inicio, fim, motivo=""):
    return cliente_web.post(TELA, {"inicio": campo(inicio), "fim": campo(fim), "motivo": motivo})


@pytest.mark.django_db
def test_bloquear_horario(logado, semana, corte, bruno):
    """Critério 1: o bloqueio é salvo e os horários deixam de aparecer para os clientes."""
    resposta = bloquear(logado, em(9, 30), em(10, 30), motivo="  Dentista  ")

    assert resposta.status_code == 302
    assert resposta.url == TELA
    assert mensagens(resposta) == ["Bloqueado: 02/12 09:30 até 02/12 10:30."]
    bloqueio = BloqueioHorario.objects.get()
    assert (bloqueio.barbeiro, bloqueio.inicio, bloqueio.fim, bloqueio.motivo) == (
        bruno,
        em(9, 30),
        em(10, 30),
        "Dentista",
    )

    livres = [timezone.localtime(h).strftime("%H:%M") for h in horarios_livres(bruno, corte, SEGUNDA)]
    assert livres == ["09:00", "10:30"]

    html = logado.get(TELA).content.decode()
    assert "02/12 09:30 até 10:30" in html
    assert "Dentista" in html


@pytest.mark.django_db
def test_cliente_nao_agenda_no_bloqueio(semana, corte, bruno, ana):
    criar_bloqueio(bruno, em(9), em(11))
    with pytest.raises(HorarioIndisponivel):
        criar_agendamento(ana, corte.pk, em(9, 30))


@pytest.mark.django_db
@pytest.mark.parametrize(("inicio", "fim"), [(em(10), em(10)), (em(10), em(9))])
def test_fim_antes_do_inicio(logado, inicio, fim):
    """Critério 2: fim anterior ou igual ao início dá erro e nada é gravado."""
    resposta = bloquear(logado, inicio, fim)

    assert resposta.status_code == 200
    assert "O fim precisa ser depois do início." in resposta.content.decode()
    assert not BloqueioHorario.objects.exists()


@pytest.mark.django_db
def test_periodo_que_ja_passou(logado):
    ontem = timezone.localdate() - timedelta(days=1)
    resposta = bloquear(logado, em(9, data=ontem), em(10, data=ontem))
    assert "Esse período já passou." in resposta.content.decode()
    assert not BloqueioHorario.objects.exists()


@pytest.mark.django_db
@pytest.mark.parametrize("valor", ["", "amanha", "2030-12-02T25:00"])
def test_data_invalida(logado, valor):
    resposta = logado.post(TELA, {"inicio": valor, "fim": campo(em(10))})
    assert resposta.status_code == 200
    assert not BloqueioHorario.objects.exists()


@pytest.mark.django_db
def test_conflito_com_agendamento(logado, semana, corte, ana):
    """Critério 3: com agendamento ativo no intervalo, sou avisado e o bloqueio não é criado."""
    criar_agendamento(ana, corte.pk, em(10))

    resposta = bloquear(logado, em(9), em(10, 15))

    assert resposta.status_code == 200
    html = resposta.content.decode()
    assert "Você tem agendamento neste período. Escolha outro período." in html
    assert "02/12 10:00–10:30 · Ana · Corte" in html
    assert not BloqueioHorario.objects.exists()


@pytest.mark.django_db
def test_encostar_no_agendamento_nao_e_conflito(semana, corte, bruno, ana):
    criar_agendamento(ana, corte.pk, em(10))
    criar_bloqueio(bruno, em(9), em(10))
    criar_bloqueio(bruno, em(10, 30), em(11))
    assert BloqueioHorario.objects.count() == 2


@pytest.mark.django_db
def test_agendamento_cancelado_nao_impede(semana, corte, bruno, ana):
    agendamento = criar_agendamento(ana, corte.pk, em(10))
    Agendamento.objects.filter(pk=agendamento.pk).update(status=Agendamento.Status.CANCELADO)
    criar_bloqueio(bruno, em(9), em(11))
    assert BloqueioHorario.objects.count() == 1


@pytest.mark.django_db
def test_agendamento_de_outro_barbeiro_nao_impede(semana, corte, bruno, ana):
    caio = criar_barbeiro("caio@exemplo.com", "Caio")
    barba = Servico.objects.create(barbeiro=caio, nome="Barba", preco=30, duracao_min=30)
    criar_agendamento(ana, barba.pk, em(10))
    criar_bloqueio(bruno, em(9), em(11))
    assert BloqueioHorario.objects.count() == 1


@pytest.mark.django_db
def test_conflito_no_servico_lista_os_agendamentos(semana, corte, bruno, ana):
    agendamento = criar_agendamento(ana, corte.pk, em(10))
    with pytest.raises(ConflitoComAgendamento) as erro:
        criar_bloqueio(bruno, em(9), em(11))
    assert erro.value.agendamentos == [agendamento]


@pytest.mark.django_db
def test_listar_e_remover_bloqueios_futuros(logado, semana, corte, bruno):
    """Critério 4: listo meus bloqueios futuros e removo um; os horários voltam a ficar livres."""
    passado = BloqueioHorario.objects.create(
        barbeiro=bruno, inicio=timezone.now() - timedelta(hours=3), fim=timezone.now() - timedelta(hours=2)
    )
    depois = criar_bloqueio(bruno, em(10), em(11))
    antes = criar_bloqueio(bruno, em(9), em(10))

    assert list(logado.get(TELA).context["bloqueios"]) == [antes, depois]

    resposta = logado.post(reverse("excluir_bloqueio", args=[antes.pk]))

    assert resposta.url == TELA
    assert mensagens(resposta) == ["Bloqueio removido. Os horários voltaram a ficar livres."]
    assert list(BloqueioHorario.objects.order_by("inicio")) == [passado, depois]
    assert em(9) in horarios_livres(bruno, corte, SEGUNDA)


@pytest.mark.django_db
def test_bloqueio_de_varios_dias_mostra_as_datas(logado, bruno):
    criar_bloqueio(bruno, em(9), em(18, data=SEGUNDA + timedelta(days=4)), motivo="Férias")
    assert "02/12 09:00 até 06/12 18:00" in logado.get(TELA).content.decode()


@pytest.mark.django_db
def test_lista_vazia(logado):
    assert "Nenhum bloqueio futuro." in logado.get(TELA).content.decode()


@pytest.mark.django_db
def test_nao_remove_bloqueio_passado(logado, bruno):
    passado = BloqueioHorario.objects.create(
        barbeiro=bruno, inicio=timezone.now() - timedelta(hours=3), fim=timezone.now() - timedelta(hours=2)
    )
    assert logado.post(reverse("excluir_bloqueio", args=[passado.pk])).status_code == 404
    assert BloqueioHorario.objects.filter(pk=passado.pk).exists()


@pytest.mark.django_db
def test_nao_ve_nem_remove_bloqueio_de_outro_barbeiro(logado):
    caio = criar_barbeiro("caio@exemplo.com", "Caio")
    do_caio = criar_bloqueio(caio, em(9), em(10), motivo="Folga do Caio")

    assert "Folga do Caio" not in logado.get(TELA).content.decode()
    assert logado.post(reverse("excluir_bloqueio", args=[do_caio.pk])).status_code == 404
    with pytest.raises(BloqueioHorario.DoesNotExist):
        remover_bloqueio(Barbeiro.objects.get(usuario__email="bruno@exemplo.com"), do_caio.pk)
    assert list(bloqueios_futuros(caio)) == [do_caio]


@pytest.mark.django_db
def test_get_em_remover_nao_remove(logado, bruno):
    bloqueio = criar_bloqueio(bruno, em(9), em(10))
    assert logado.get(reverse("excluir_bloqueio", args=[bloqueio.pk])).status_code == 302
    assert BloqueioHorario.objects.filter(pk=bloqueio.pk).exists()


@pytest.mark.django_db
def test_painel_tem_o_atalho(logado):
    assert f'href="{TELA}"' in logado.get(reverse("painel_barbeiro")).content.decode()


@pytest.mark.django_db
def test_cliente_nao_acessa(cliente_https, ana):
    cliente_https.force_login(ana)
    assert cliente_https.get(TELA).status_code == 403
    assert bloquear(cliente_https, em(9), em(10)).status_code == 403


@pytest.mark.django_db
def test_sem_login_vai_para_o_login(cliente_https):
    resposta = cliente_https.get(TELA)
    assert resposta.status_code == 302
    assert resposta.url.startswith(reverse("entrar"))


@pytest.mark.django_db(transaction=True)
def test_bloqueio_e_agendamento_ao_mesmo_tempo(semana, corte, bruno, ana, monkeypatch):
    """A trava do barbeiro vale entre o bloqueio e o cliente: nunca ficam os dois no mesmo horário."""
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

    def tentar(acao, nome):
        try:
            largada.wait()
            acao()
            resultados.append(nome)
        except (HorarioIndisponivel, ConflitoComAgendamento):
            resultados.append("recusado")
        finally:
            connection.close()

    tentativas = [
        (lambda: criar_agendamento(ana, corte.pk, em(10)), "agendado"),
        (lambda: criar_bloqueio(bruno, em(9), em(11)), "bloqueado"),
    ]
    threads = [threading.Thread(target=tentar, args=t) for t in tentativas]
    for t in threads:
        t.start()
    for t in threads:
        t.join(timeout=20)

    assert "recusado" in resultados
    assert len(resultados) == 2
    assert Agendamento.objects.count() + BloqueioHorario.objects.count() == 1
