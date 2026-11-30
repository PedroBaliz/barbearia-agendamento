"""Regras de horário do agendamento (regras 1 a 3 do modelo de dados).

As views só chamam estas funções: a regra fica num lugar só e cada uma tem o seu teste.
"""

from datetime import datetime, timedelta

from django.db import transaction
from django.db.models import Q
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


def _reservar(servicos, servico_id, inicio, **campos):
    """Grava o agendamento se o horário ainda estiver livre; base do RF06 e do RF19.

    Contra duas reservas simultâneas do mesmo horário (regra 1), a transação trava a linha do
    barbeiro com SELECT ... FOR UPDATE antes de conferir a agenda: quem chega depois espera o
    primeiro terminar e, ao conferir, já encontra o horário ocupado. O barbeiro vem sempre do
    serviço, nunca do formulário (regra 4). `servicos` diz quais serviços quem agenda pode usar.
    """
    with transaction.atomic():
        servico = servicos.filter(pk=servico_id).first()
        if servico is None:
            raise HorarioIndisponivel("Serviço indisponível.")
        barbeiro = Barbeiro.objects.select_for_update().get(pk=servico.barbeiro_id)
        data = timezone.localtime(inicio).date()
        if inicio not in (horarios_livres(barbeiro, servico, data) or []):
            raise HorarioIndisponivel(HorarioIndisponivel.mensagem)
        return Agendamento.objects.create(
            barbeiro=barbeiro,
            servico=servico,
            inicio=inicio,
            fim=inicio + timedelta(minutes=servico.duracao_min),
            preco=servico.preco,
            status=Agendamento.Status.CONFIRMADO,
            **campos,
        )


def criar_agendamento(cliente, servico_id, inicio):
    """RF06: o cliente agenda e o horário já fica dele (confirmado); o barbeiro é avisado no painel (RF15)."""
    return _reservar(Servico.objects.disponiveis(), servico_id, inicio, cliente=cliente)


def agendar_pelo_barbeiro(barbeiro, servico_id, inicio, cliente=None, nome="", telefone=""):
    """RF19: o barbeiro agenda para quem pediu por mensagem, com ou sem conta.

    Mesmas regras e mesma trava do RF06, mas só nos serviços do próprio barbeiro. Não gera aviso
    no painel (RF15), porque quem marcou foi ele. Sem conta, o nome é obrigatório.
    """
    if cliente is not None:
        dados = {"cliente": cliente, "visto_pelo_barbeiro": True}
    elif nome.strip():
        dados = {"cliente_nome": nome.strip(), "cliente_telefone": telefone.strip(), "visto_pelo_barbeiro": True}
    else:
        raise ValueError("Informe a conta do cliente ou o nome dele.")
    servicos = Servico.objects.disponiveis().filter(barbeiro=barbeiro)
    return _reservar(servicos, servico_id, inicio, **dados)


class NaoCancelavel(Exception):
    """O agendamento já começou, terminou, foi recusado ou já estava cancelado."""

    mensagem = "Este agendamento não pode mais ser cancelado."


def cancelar_agendamento(cliente, agendamento_id):
    """RF07: o próprio cliente cancela um agendamento ativo que ainda não começou.

    Devolve o agendamento cancelado; o horário volta a ficar livre porque cancelado não ocupa a
    agenda (regra 1). Agendamento de outro cliente não é encontrado (Agendamento.DoesNotExist), sem
    revelar que existe.
    """
    with transaction.atomic():
        agendamento = Agendamento.objects.select_for_update().get(pk=agendamento_id, cliente=cliente)
        return _cancelar(agendamento, Agendamento.CanceladoPor.CLIENTE)


def cancelar_pelo_barbeiro(barbeiro, agendamento_id):
    """RF20: o barbeiro cancela um agendamento seu que ainda não começou (imprevisto, desistência).

    É a saída para o horário que já tem cliente e por isso não pode ser bloqueado (RF10).
    Agendamento de outro barbeiro não é encontrado (Agendamento.DoesNotExist).
    """
    with transaction.atomic():
        agendamento = Agendamento.objects.select_for_update().get(pk=agendamento_id, barbeiro=barbeiro)
        return _cancelar(agendamento, Agendamento.CanceladoPor.BARBEIRO)


def _cancelar(agendamento, por):
    """Cancela e registra quem cancelou. Cancelamento do cliente volta a avisar o barbeiro (RF20)."""
    if not agendamento.pode_cancelar():
        raise NaoCancelavel(NaoCancelavel.mensagem)
    agendamento.status = Agendamento.Status.CANCELADO
    agendamento.cancelado_por = por
    agendamento.visto_pelo_barbeiro = por == Agendamento.CanceladoPor.BARBEIRO
    agendamento.save(update_fields=["status", "cancelado_por", "visto_pelo_barbeiro", "atualizado_em"])
    return agendamento


def agenda_do_dia(barbeiro, data):
    """RF09: agendamentos do barbeiro na data, em ordem de horário, sem cancelados nem recusados."""
    inicio_do_dia = _aware(data, datetime.min.time())
    return (
        Agendamento.objects.filter(
            barbeiro=barbeiro, inicio__gte=inicio_do_dia, inicio__lt=inicio_do_dia + timedelta(days=1)
        )
        .exclude(status__in=[Agendamento.Status.CANCELADO, Agendamento.Status.RECUSADO])
        .select_related("cliente", "servico")
        .order_by("inicio")
    )


def bloqueios_do_dia(barbeiro, data):
    """RF20: bloqueios do barbeiro que cruzam a data (inclusive os de vários dias), para a agenda do dia."""
    inicio_do_dia = _aware(data, datetime.min.time())
    return BloqueioHorario.objects.filter(
        barbeiro=barbeiro, inicio__lt=inicio_do_dia + timedelta(days=1), fim__gt=inicio_do_dia
    ).order_by("inicio")


def avisos_do_barbeiro(barbeiro, agora=None):
    """RF15 e RF20: o que o barbeiro ainda não viu: agendamentos novos e cancelamentos feitos pelo cliente.

    Só de horários que ainda não terminaram; o que já passou não precisa mais de aviso.
    Em ordem de horário do agendamento.
    """
    novo = Q(status__in=Agendamento.ATIVOS)
    cancelado_pelo_cliente = Q(status=Agendamento.Status.CANCELADO, cancelado_por=Agendamento.CanceladoPor.CLIENTE)
    return (
        Agendamento.objects.filter(novo | cancelado_pelo_cliente)
        .filter(barbeiro=barbeiro, visto_pelo_barbeiro=False, fim__gt=agora or timezone.now())
        .select_related("cliente", "servico")
        # Pelo horário do agendamento: o que acontece antes aparece primeiro. Ordenar por
        # atualizado_em empatava quando duas mudanças caíam no mesmo instante do relógio.
        .order_by("inicio", "pk")
    )


def marcar_como_vistos(barbeiro, ids):
    """RF15/RF20: "Entendi" apaga só os avisos que estavam na tela, e só os do próprio barbeiro.

    Um agendamento criado entre abrir o painel e clicar continua avisando.
    """
    return Agendamento.objects.filter(barbeiro=barbeiro, pk__in=ids, visto_pelo_barbeiro=False).update(
        visto_pelo_barbeiro=True
    )


class ConflitoComAgendamento(Exception):
    """O período do bloqueio cruza agendamentos ativos do barbeiro (RF10)."""

    def __init__(self, agendamentos):
        self.agendamentos = agendamentos
        super().__init__("Você tem agendamento neste período. Escolha outro período.")


def criar_bloqueio(barbeiro, inicio, fim, motivo=""):
    """RF10: o barbeiro bloqueia um período; os horários somem da grade dos clientes (RF05).

    Não deixa bloquear por cima de agendamento ativo: o cliente já tem o horário confirmado.
    Trava a mesma linha do barbeiro que `_reservar`, então um cliente não consegue agendar no
    período enquanto o bloqueio está sendo gravado (e vice-versa).
    """
    with transaction.atomic():
        Barbeiro.objects.select_for_update().get(pk=barbeiro.pk)
        conflitos = list(
            Agendamento.objects.filter(
                barbeiro=barbeiro, status__in=Agendamento.ATIVOS, inicio__lt=fim, fim__gt=inicio
            ).select_related("cliente", "servico")
        )
        if conflitos:
            raise ConflitoComAgendamento(conflitos)
        return BloqueioHorario.objects.create(barbeiro=barbeiro, inicio=inicio, fim=fim, motivo=motivo.strip())


def bloqueios_futuros(barbeiro, agora=None):
    """RF10: bloqueios do barbeiro que ainda não terminaram, em ordem."""
    return BloqueioHorario.objects.filter(barbeiro=barbeiro, fim__gt=agora or timezone.now()).order_by("inicio")


def remover_bloqueio(barbeiro, bloqueio_id):
    """RF10: remove um bloqueio futuro do próprio barbeiro; os horários voltam a ficar livres.

    Bloqueio de outro barbeiro, ou que já terminou, não é encontrado (BloqueioHorario.DoesNotExist).
    """
    bloqueios_futuros(barbeiro).get(pk=bloqueio_id).delete()
