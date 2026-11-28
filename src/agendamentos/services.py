"""Regras de horário do agendamento (regras 1 a 3 do modelo de dados).

As views só chamam estas funções: a regra fica num lugar só e cada uma tem o seu teste.
"""

from datetime import datetime, timedelta

from django.db import transaction
from django.utils import timezone

from contas.models import Barbeiro
from servicos.models import Servico

from .models import Agendamento, BloqueioHorario, HorarioFuncionamento

# Os inícios possíveis vão de 15 em 15 minutos a partir da abertura.
PASSO = timedelta(minutes=15)


def _aware(data, hora):
    return timezone.make_aware(datetime.combine(data, hora), timezone.get_current_timezone())


def _ocupados(barbeiro, inicio, fim):
    """Intervalos que o barbeiro já tem tomados entre `inicio` e `fim`: agendamentos ativos e bloqueios."""
    sobrepoe = {"barbeiro": barbeiro, "inicio__lt": fim, "fim__gt": inicio}
    agendados = Agendamento.objects.filter(status__in=Agendamento.ATIVOS, **sobrepoe).values_list("inicio", "fim")
    bloqueados = BloqueioHorario.objects.filter(**sobrepoe).values_list("inicio", "fim")
    return list(agendados) + list(bloqueados)


def horarios_livres(barbeiro, servico, data, agora=None):
    """RF05: inícios em que o serviço inteiro cabe na agenda do barbeiro na data.

    Devolve `None` se a barbearia não abre nesse dia, ou a lista (talvez vazia) de inícios livres.
    Um início é livre quando:
      1. início + duração cabe no horário de funcionamento do dia (RF18);
      2. não se sobrepõe a agendamento pendente ou confirmado do barbeiro;
      3. não cruza bloqueio do barbeiro;
      4. ainda não passou.
    """
    intervalo = HorarioFuncionamento.intervalo_do_dia(data)
    if intervalo is None:
        return None
    abertura, fechamento = _aware(data, intervalo[0]), _aware(data, intervalo[1])
    duracao = timedelta(minutes=servico.duracao_min)
    agora = agora or timezone.now()
    ocupados = _ocupados(barbeiro, abertura, fechamento)

    livres = []
    inicio = abertura
    while inicio + duracao <= fechamento:
        fim = inicio + duracao
        if inicio > agora and not any(o_inicio < fim and o_fim > inicio for o_inicio, o_fim in ocupados):
            livres.append(inicio)
        inicio += PASSO
    return livres


class HorarioIndisponivel(Exception):
    """O horário escolhido não pode mais ser agendado (ocupado, passou ou fora do funcionamento)."""

    mensagem = "Horário não está mais disponível. Escolha outro."


def criar_agendamento(cliente, servico_id, inicio):
    """RF06: grava o agendamento como pendente, se o horário ainda estiver livre.

    Contra duas reservas simultâneas do mesmo horário (regra 1), a transação trava a linha do
    barbeiro com SELECT ... FOR UPDATE antes de conferir a agenda: o segundo cliente espera o
    primeiro terminar e, ao conferir, já encontra o horário ocupado. O barbeiro vem sempre do
    serviço, nunca do formulário (regra 4).
    """
    with transaction.atomic():
        servico = Servico.objects.disponiveis().filter(pk=servico_id).first()
        if servico is None:
            raise HorarioIndisponivel("Serviço indisponível.")
        barbeiro = Barbeiro.objects.select_for_update().get(pk=servico.barbeiro_id)
        data = timezone.localtime(inicio).date()
        if inicio not in (horarios_livres(barbeiro, servico, data) or []):
            raise HorarioIndisponivel(HorarioIndisponivel.mensagem)
        return Agendamento.objects.create(
            cliente=cliente,
            barbeiro=barbeiro,
            servico=servico,
            inicio=inicio,
            fim=inicio + timedelta(minutes=servico.duracao_min),
            preco=servico.preco,
            status=Agendamento.Status.PENDENTE,
        )
