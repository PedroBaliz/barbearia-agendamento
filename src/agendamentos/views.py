from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.db import transaction
from django.http import Http404
from django.shortcuts import redirect, render
from django.utils import timezone

from contas.views import admin_requerido
from servicos.models import Servico

from .forms import DiaFuncionamentoForm
from .models import HorarioFuncionamento
from .services import horarios_livres


def _data_escolhida(texto, hoje):
    """Data do parâmetro `data` (AAAA-MM-DD). Vazia ou inválida vira hoje."""
    try:
        return date.fromisoformat(texto) if texto else hoje
    except ValueError:
        return hoje


@login_required
def agendar(request):
    """RF05: escolha de data e grade de horários livres para o serviço escolhido na vitrine (RF13).

    Quem não está logado vai para o login e volta para cá, com serviço e data preservados no `next`.
    """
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
