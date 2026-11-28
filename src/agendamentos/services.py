"""Regras de horário do agendamento (regras 1 a 3 do modelo de dados).

As views só chamam estas funções: a regra fica num lugar só e cada uma tem o seu teste.
"""

from datetime import datetime, timedelta

from django.utils import timezone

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
