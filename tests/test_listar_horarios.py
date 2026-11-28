"""RF05 – Como cliente, quero ver os horários disponíveis de um barbeiro, respeitando o horário de
funcionamento da barbearia (issue #5)."""

from datetime import date, datetime, time, timedelta

import pytest
from django.db import IntegrityError, transaction
from django.urls import reverse
from django.utils import timezone

from agendamentos.models import Agendamento, BloqueioHorario, HorarioFuncionamento
from agendamentos.services import horarios_livres
from contas.models import Barbeiro, Usuario
from servicos.models import Servico

SEGUNDA = date(2030, 12, 2)  # uma segunda-feira no futuro
DOMINGO = date(2030, 12, 8)
ANTES = timezone.make_aware(datetime(2030, 12, 1, 12, 0))  # "agora" fixo, véspera da segunda

pytestmark = pytest.mark.django_db


def em(data, hora, minuto=0):
    return timezone.make_aware(datetime.combine(data, time(hora, minuto)))


def horas(livres):
    return [timezone.localtime(h).strftime("%H:%M") for h in livres]


@pytest.fixture
def semana():
    """Segunda a sábado das 09:00 às 11:00 (janela curta para os testes ficarem legíveis); domingo fechado."""
    for dia in range(6):
        HorarioFuncionamento.objects.create(dia_semana=dia, aberto=True, abertura=time(9), fechamento=time(11))
    HorarioFuncionamento.objects.create(dia_semana=6, aberto=False)


@pytest.fixture
def barbeiro():
    usuario = Usuario.objects.create_user(email="bruno@exemplo.com", password="x", nome="Bruno", papel="barbeiro")
    return Barbeiro.objects.create(usuario=usuario, especialidade="Cortes")


@pytest.fixture
def corte(barbeiro):
    return Servico.objects.create(barbeiro=barbeiro, nome="Corte", preco=40, duracao_min=30)


@pytest.fixture
def cliente():
    return Usuario.objects.create_user(email="ana@exemplo.com", password="x", nome="Ana")


def agendar(cliente, servico, inicio, status=Agendamento.Status.PENDENTE):
    return Agendamento.objects.create(
        cliente=cliente,
        barbeiro=servico.barbeiro,
        servico=servico,
        inicio=inicio,
        fim=inicio + timedelta(minutes=servico.duracao_min),
        preco=servico.preco,
        status=status,
    )


def test_listar_horarios(semana, barbeiro, corte):
    """Critério 1: só aparecem inícios em que o serviço inteiro cabe no funcionamento do dia."""
    livres = horarios_livres(barbeiro, corte, SEGUNDA, agora=ANTES)
    # 09:00–11:00 com serviço de 30 min: o último início possível é 10:30, de 15 em 15 minutos.
    assert horas(livres) == ["09:00", "09:15", "09:30", "09:45", "10:00", "10:15", "10:30"]


def test_servico_longo_nao_passa_do_fechamento(semana, barbeiro):
    longo = Servico.objects.create(barbeiro=barbeiro, nome="Pacote", preco=90, duracao_min=100)
    assert horas(horarios_livres(barbeiro, longo, SEGUNDA, agora=ANTES)) == ["09:00", "09:15"]


def test_servico_maior_que_o_dia_nao_tem_horario(semana, barbeiro):
    enorme = Servico.objects.create(barbeiro=barbeiro, nome="Dia inteiro", preco=300, duracao_min=180)
    assert horarios_livres(barbeiro, enorme, SEGUNDA, agora=ANTES) == []


def test_barbearia_fechada(semana, barbeiro, corte):
    """Critério 2: dia fechado devolve None (a tela mostra "Barbearia fechada neste dia")."""
    assert horarios_livres(barbeiro, corte, DOMINGO, agora=ANTES) is None


def test_dia_nao_configurado_conta_como_fechado(barbeiro, corte):
    assert horarios_livres(barbeiro, corte, SEGUNDA, agora=ANTES) is None


@pytest.mark.parametrize("status", [Agendamento.Status.PENDENTE, Agendamento.Status.CONFIRMADO])
def test_agendamento_ativo_ocupa_horario(semana, barbeiro, corte, cliente, status):
    """Critério 3: horários que se sobrepõem a agendamento pendente ou confirmado não aparecem."""
    agendar(cliente, corte, em(SEGUNDA, 9, 30), status)  # ocupa 09:30–10:00

    livres = horas(horarios_livres(barbeiro, corte, SEGUNDA, agora=ANTES))

    # 09:15 terminaria 09:45 (bate), 09:30 e 09:45 batem; 09:00 termina exatamente 09:30 (encosta, não bate).
    assert livres == ["09:00", "10:00", "10:15", "10:30"]


@pytest.mark.parametrize(
    "status", [Agendamento.Status.CANCELADO, Agendamento.Status.RECUSADO, Agendamento.Status.CONCLUIDO]
)
def test_agendamento_inativo_libera_horario(semana, barbeiro, corte, cliente, status):
    agendar(cliente, corte, em(SEGUNDA, 9, 30), status)
    assert len(horarios_livres(barbeiro, corte, SEGUNDA, agora=ANTES)) == 7


def test_agendamento_de_outro_barbeiro_nao_ocupa(semana, barbeiro, corte, cliente):
    outro_usuario = Usuario.objects.create_user(email="o@exemplo.com", password="x", nome="O", papel="barbeiro")
    outro = Barbeiro.objects.create(usuario=outro_usuario, especialidade="Barba")
    servico_outro = Servico.objects.create(barbeiro=outro, nome="Barba", preco=30, duracao_min=30)
    agendar(cliente, servico_outro, em(SEGUNDA, 9, 30))
    assert len(horarios_livres(barbeiro, corte, SEGUNDA, agora=ANTES)) == 7


def test_bloqueio_tira_horarios(semana, barbeiro, corte):
    """Critério 4: horários que cruzam um bloqueio do barbeiro não aparecem."""
    BloqueioHorario.objects.create(barbeiro=barbeiro, inicio=em(SEGUNDA, 10), fim=em(SEGUNDA, 10, 30), motivo="Médico")
    assert horas(horarios_livres(barbeiro, corte, SEGUNDA, agora=ANTES)) == ["09:00", "09:15", "09:30", "10:30"]


def test_horarios_que_ja_passaram_nao_aparecem(semana, barbeiro, corte):
    """Critério 5: para hoje, horários que já passaram não aparecem."""
    agora = em(SEGUNDA, 9, 50)
    assert horas(horarios_livres(barbeiro, corte, SEGUNDA, agora=agora)) == ["10:00", "10:15", "10:30"]


def test_horario_exatamente_agora_nao_aparece(semana, barbeiro, corte):
    assert "10:00" not in horas(horarios_livres(barbeiro, corte, SEGUNDA, agora=em(SEGUNDA, 10)))


# --- Tela /agendar/ ---------------------------------------------------------------------------


def url(servico, data=None):
    params = f"?servico={servico.pk}"
    return reverse("agendar") + params + (f"&data={data.isoformat()}" if data else "")


@pytest.fixture
def logado(cliente_https, cliente):
    cliente_https.force_login(cliente)
    return cliente_https


def proxima(dia_semana):
    hoje = timezone.localdate()
    return hoje + timedelta(days=(dia_semana - hoje.weekday()) % 7 or 7)


def test_tela_mostra_horarios_livres(logado, semana, corte):
    data = proxima(0)
    resposta = logado.get(url(corte, data))

    assert resposta.status_code == 200
    assert [h.strftime("%H:%M") for h in resposta.context["horarios"]] == horas(
        horarios_livres(corte.barbeiro, corte, data)
    )
    assert 'data-horario="09:00"' in resposta.content.decode()


def test_tela_dia_fechado(logado, semana, corte):
    resposta = logado.get(url(corte, proxima(6)))
    assert "Barbearia fechada neste dia." in resposta.content.decode()
    assert resposta.context["fechado"]


def test_tela_sem_horario_livre(logado, semana, barbeiro):
    enorme = Servico.objects.create(barbeiro=barbeiro, nome="Dia inteiro", preco=300, duracao_min=180)
    resposta = logado.get(url(enorme, proxima(0)))
    assert "Nenhum horário livre nesta data." in resposta.content.decode()


def test_tela_data_passada(logado, semana, corte):
    ontem = timezone.localdate() - timedelta(days=1)
    resposta = logado.get(url(corte, ontem))
    assert "Escolha uma data a partir de hoje." in resposta.content.decode()
    assert "horarios" not in resposta.context


@pytest.mark.parametrize("valor", ["", "amanha", "2030-13-45"])
def test_data_invalida_vira_hoje(logado, semana, corte, valor):
    resposta = logado.get(reverse("agendar"), {"servico": corte.pk, "data": valor})
    assert resposta.status_code == 200
    assert resposta.context["data"] == timezone.localdate()


def test_campo_de_data_nao_aceita_passado(logado, semana, corte):
    hoje = timezone.localdate().isoformat()
    assert f'min="{hoje}"' in logado.get(url(corte)).content.decode()


def test_banco_recusa_agendamento_com_fim_antes_do_inicio(cliente, corte):
    with pytest.raises(IntegrityError), transaction.atomic():
        Agendamento.objects.create(
            cliente=cliente,
            barbeiro=corte.barbeiro,
            servico=corte,
            inicio=em(SEGUNDA, 10),
            fim=em(SEGUNDA, 9),
            preco=40,
        )


def test_banco_recusa_bloqueio_com_fim_antes_do_inicio(barbeiro):
    with pytest.raises(IntegrityError), transaction.atomic():
        BloqueioHorario.objects.create(barbeiro=barbeiro, inicio=em(SEGUNDA, 10), fim=em(SEGUNDA, 9))


def test_str(cliente, corte, barbeiro):
    agendamento = agendar(cliente, corte, em(SEGUNDA, 9, 30))
    assert str(agendamento) == "Corte com Bruno em 02/12 09:30"
    bloqueio = BloqueioHorario.objects.create(barbeiro=barbeiro, inicio=em(SEGUNDA, 10), fim=em(SEGUNDA, 11))
    assert str(bloqueio) == "Bruno: 02/12 10:00–11:00"
