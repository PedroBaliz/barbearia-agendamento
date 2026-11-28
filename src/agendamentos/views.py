from datetime import date, datetime

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from contas.views import admin_requerido
from servicos.models import Servico

from .forms import DiaFuncionamentoForm
from .models import Agendamento, HorarioFuncionamento
from .services import HorarioIndisponivel, NaoCancelavel, cancelar_agendamento, criar_agendamento, horarios_livres


def _data_escolhida(texto, hoje):
    """Data do parâmetro `data` (AAAA-MM-DD). Vazia ou inválida vira hoje."""
    try:
        return date.fromisoformat(texto) if texto else hoje
    except ValueError:
        return hoje


def _inicio_escolhido(texto):
    """Início enviado pelo botão do horário (AAAA-MM-DDTHH:MM, hora local). Inválido vira None."""
    try:
        return timezone.make_aware(datetime.fromisoformat(texto), timezone.get_current_timezone())
    except (TypeError, ValueError):
        return None


@login_required
def agendar(request):
    """RF05 e RF06: escolher a data, ver os horários livres e confirmar um deles.

    Quem não está logado vai para o login e volta para cá, com serviço e data preservados no `next`.
    Só clientes confirmam; os outros perfis veem a grade, mas o POST responde 403.
    """
    if request.method == "POST":
        return _confirmar(request)

    try:
        servico = Servico.objects.disponiveis().select_related("barbeiro__usuario").get(pk=request.GET.get("servico"))
    except (Servico.DoesNotExist, ValueError, TypeError) as erro:
        raise Http404("Serviço indisponível.") from erro

    hoje = timezone.localdate()
    data = _data_escolhida(request.GET.get("data"), hoje)
    contexto = {"servico": servico, "data": data, "hoje": hoje}
    if data < hoje:
        contexto["data_passada"] = True
    else:
        livres = horarios_livres(servico.barbeiro, servico, data)
        contexto["fechado"] = livres is None
        contexto["horarios"] = [timezone.localtime(h) for h in livres or []]
    return render(request, "agendamentos/agendar.html", contexto)


def _confirmar(request):
    """RF06: grava o agendamento do horário escolhido, ou volta para a grade com o motivo."""
    if not request.user.eh_cliente:
        raise PermissionDenied("Só clientes podem agendar.")
    servico_id = request.POST.get("servico")
    inicio = _inicio_escolhido(request.POST.get("inicio"))
    if inicio is None:
        messages.error(request, HorarioIndisponivel.mensagem)
        return redirect(f"{reverse('agendar')}?servico={servico_id}")
    try:
        agendamento = criar_agendamento(request.user, servico_id, inicio)
    except HorarioIndisponivel as erro:
        messages.error(request, str(erro))
        return redirect(
            f"{reverse('agendar')}?servico={servico_id}&data={timezone.localtime(inicio).date().isoformat()}"
        )
    quando = timezone.localtime(agendamento.inicio)
    messages.success(
        request,
        f"Agendado: {agendamento.servico.nome} com {agendamento.barbeiro.usuario.nome} "
        f"em {quando:%d/%m} às {quando:%H:%M}. Aguarde a confirmação do barbeiro.",
    )
    return redirect("meus_agendamentos")


@login_required
def meus_agendamentos(request):
    """Agendamentos do cliente que ainda não terminaram, com o botão Cancelar (RF07).

    O histórico completo, com os passados, é o RF08.
    """
    agora = timezone.now()
    agendamentos = list(
        Agendamento.objects.filter(cliente=request.user, fim__gt=agora)
        .select_related("servico", "barbeiro__usuario")
        .order_by("inicio")
    )
    for agendamento in agendamentos:
        agendamento.cancelavel = agendamento.pode_cancelar(agora)
    return render(request, "agendamentos/meus_agendamentos.html", {"agendamentos": agendamentos})


@login_required
def cancelar(request, pk):
    """RF07: GET mostra a confirmação; POST cancela. Agendamento de outro cliente responde 404."""
    agendamento = get_object_or_404(
        Agendamento.objects.select_related("servico", "barbeiro__usuario"), pk=pk, cliente=request.user
    )
    if request.method == "POST":
        try:
            cancelar_agendamento(request.user, agendamento.pk)
        except NaoCancelavel as erro:
            messages.error(request, str(erro))
        else:
            messages.success(request, "Agendamento cancelado. O horário ficou livre para outros clientes.")
        return redirect("meus_agendamentos")
    if not agendamento.pode_cancelar():
        messages.error(request, NaoCancelavel.mensagem)
        return redirect("meus_agendamentos")
    return render(request, "agendamentos/cancelar.html", {"agendamento": agendamento})


@admin_requerido
def horario_funcionamento(request):
    """RF18: o admin define, para cada dia da semana, se abre e o horário de abertura e fechamento.

    Os 7 dias são salvos juntos, numa transação: se um dia tiver erro, nenhum é gravado.
    Só a tabela horario_funcionamento é alterada; agendamentos existentes não mudam.
    """
    atuais = {h.dia_semana: h for h in HorarioFuncionamento.objects.all()}
    forms = []
    for dia, nome in HorarioFuncionamento.DiaSemana.choices:
        h = atuais.get(dia)
        inicial = {"aberto": h.aberto, "abertura": h.abertura, "fechamento": h.fechamento} if h else {}
        forms.append(
            DiaFuncionamentoForm(request.POST or None, prefix=f"dia{dia}", initial=inicial, dia=dia, nome_dia=nome)
        )

    if request.method == "POST":
        if all(form.is_valid() for form in forms):
            with transaction.atomic():
                for form in forms:
                    HorarioFuncionamento.objects.update_or_create(dia_semana=form.dia, defaults=form.cleaned_data)
            messages.success(request, "Horário de funcionamento salvo.")
            return redirect("horario_funcionamento")
        return render(request, "agendamentos/horario_funcionamento.html", {"forms": forms, "tem_erro": True})
    return render(request, "agendamentos/horario_funcionamento.html", {"forms": forms})
