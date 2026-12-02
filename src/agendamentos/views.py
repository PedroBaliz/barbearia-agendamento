from datetime import date, datetime, timedelta

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone

from contas.views import admin_requerido, barbeiro_requerido
from servicos.models import Servico

from .forms import BloqueioForm, ClienteDoBarbeiroForm, DiaFuncionamentoForm
from .models import Agendamento, BloqueioHorario, HorarioFuncionamento
from .services import (
    ConflitoComAgendamento,
    HorarioIndisponivel,
    NaoCancelavel,
    agendar_pelo_barbeiro,
    bloqueios_futuros,
    cancelar_agendamento,
    cancelar_pelo_barbeiro,
    criar_agendamento,
    criar_bloqueio,
    horarios_livres,
    marcar_como_vistos,
    remover_bloqueio,
)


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
    """RF05 e RF06: escolher a data, ver os horários livres e reservar um deles.

    Quem não está logado vai para o login e volta para cá, com serviço e data preservados no `next`.
    Só clientes reservam; os outros perfis veem a grade, mas o POST responde 403.
    """
    if request.method == "POST":
        return _confirmar(request)

    try:
        servico = Servico.objects.disponiveis().select_related("barbeiro__usuario").get(pk=request.GET.get("servico"))
    except (Servico.DoesNotExist, ValueError, TypeError) as erro:
        raise Http404("Serviço indisponível.") from erro

    hoje = timezone.localdate()
    data = _data_escolhida(request.GET.get("data"), hoje)
    contexto = {"servico": servico, "data": data, "hoje": hoje, "dias": [hoje + timedelta(days=i) for i in range(7)]}
    if data < hoje:
        contexto["data_passada"] = True
    else:
        livres = horarios_livres(servico.barbeiro, servico, data)
        contexto["fechado"] = livres is None
        contexto["horarios"] = [timezone.localtime(h) for h in livres or []]
        contexto["periodos"] = _por_periodo(contexto["horarios"])
    return render(request, "agendamentos/agendar.html", contexto)


def _por_periodo(horarios):
    """Agrupa a grade em manhã, tarde e noite, só para facilitar a leitura no celular (issue #89)."""
    periodos = [("Manhã", []), ("Tarde", []), ("Noite", [])]
    for horario in horarios:
        periodos[0 if horario.hour < 12 else 1 if horario.hour < 18 else 2][1].append(horario)
    return [(nome, lista) for nome, lista in periodos if lista]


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
        f"em {quando:%d/%m} às {quando:%H:%M}.",
        extra_tags="confirmacao",
    )
    request.session["agendamento_novo"] = agendamento.pk
    return redirect("meus_agendamentos")


@barbeiro_requerido
def agendar_para_cliente(request):
    """RF19: o barbeiro escolhe um serviço seu, a data e o horário, e diz para quem é.

    GET mostra a grade (mesma do RF05); POST grava e volta para a agenda daquele dia.
    """
    barbeiro = request.user.barbeiro
    servicos = list(Servico.objects.disponiveis().filter(barbeiro=barbeiro).order_by("nome"))
    dados = request.POST if request.method == "POST" else request.GET
    servico = next((s for s in servicos if str(s.pk) == dados.get("servico")), servicos[0] if servicos else None)
    hoje = timezone.localdate()
    inicio = _inicio_escolhido(request.POST.get("inicio")) if request.method == "POST" else None
    data = timezone.localtime(inicio).date() if inicio else _data_escolhida(dados.get("data"), hoje)
    form = ClienteDoBarbeiroForm(request.POST or None)

    if request.method == "POST" and servico is not None:
        if inicio is None:
            messages.error(request, "Escolha um horário.")
        elif form.is_valid():
            try:
                agendamento = agendar_pelo_barbeiro(
                    barbeiro,
                    servico.pk,
                    inicio,
                    cliente=form.cleaned_data["cliente"],
                    nome=form.cleaned_data["nome"],
                    telefone=form.cleaned_data["telefone"],
                )
            except HorarioIndisponivel as erro:
                messages.error(request, str(erro))
            else:
                quando = timezone.localtime(agendamento.inicio)
                messages.success(
                    request,
                    f"Agendado: {agendamento.servico.nome} para {agendamento.nome_do_cliente} "
                    f"em {quando:%d/%m} às {quando:%H:%M}.",
                )
                return redirect(f"{reverse('painel_barbeiro')}?data={quando.date().isoformat()}")

    contexto = {"servicos": servicos, "servico": servico, "data": data, "hoje": hoje, "form": form}
    if servico is not None and data >= hoje:
        livres = horarios_livres(barbeiro, servico, data)
        contexto["fechado"] = livres is None
        contexto["horarios"] = [timezone.localtime(h) for h in livres or []]
        contexto["escolhido"] = timezone.localtime(inicio) if inicio else None
    return render(request, "agendamentos/agendar_para_cliente.html", contexto)


@barbeiro_requerido
def bloqueios(request):
    """RF10: o barbeiro lista os bloqueios futuros e cadastra um novo período sem atendimento."""
    barbeiro = request.user.barbeiro
    form = BloqueioForm(request.POST or None)
    conflitos = []
    if request.method == "POST" and form.is_valid():
        dados = form.cleaned_data
        try:
            criar_bloqueio(barbeiro, dados["inicio"], dados["fim"], dados["motivo"])
        except ConflitoComAgendamento as erro:
            conflitos = erro.agendamentos
            form.add_error(None, str(erro))
        else:
            inicio, fim = timezone.localtime(dados["inicio"]), timezone.localtime(dados["fim"])
            messages.success(request, f"Bloqueado: {inicio:%d/%m %H:%M} até {fim:%d/%m %H:%M}.")
            return redirect("bloqueios")
    contexto = {"form": form, "conflitos": conflitos, "bloqueios": bloqueios_futuros(barbeiro)}
    return render(request, "agendamentos/bloqueios.html", contexto)


@barbeiro_requerido
def excluir_bloqueio(request, pk):
    """RF10: remove um bloqueio futuro do próprio barbeiro (POST). De outro barbeiro responde 404."""
    if request.method == "POST":
        try:
            remover_bloqueio(request.user.barbeiro, pk)
        except BloqueioHorario.DoesNotExist as erro:
            raise Http404("Bloqueio não encontrado.") from erro
        messages.success(request, "Bloqueio removido. Os horários voltaram a ficar livres.")
    return redirect("bloqueios")


@barbeiro_requerido
def cancelar_como_barbeiro(request, pk):
    """RF20: GET mostra a confirmação; POST cancela. Agendamento de outro barbeiro responde 404."""
    agendamento = get_object_or_404(
        Agendamento.objects.select_related("servico", "cliente"), pk=pk, barbeiro=request.user.barbeiro
    )
    voltar = f"{reverse('painel_barbeiro')}?data={timezone.localtime(agendamento.inicio).date().isoformat()}"
    if request.method == "POST":
        try:
            cancelar_pelo_barbeiro(request.user.barbeiro, agendamento.pk)
        except NaoCancelavel as erro:
            messages.error(request, str(erro))
        else:
            messages.success(request, f"Agendamento de {agendamento.nome_do_cliente} cancelado. O horário ficou livre.")
        return redirect(voltar)
    if not agendamento.pode_cancelar():
        messages.error(request, NaoCancelavel.mensagem)
        return redirect(voltar)
    return render(request, "agendamentos/cancelar_como_barbeiro.html", {"agendamento": agendamento, "voltar": voltar})


@barbeiro_requerido
def avisos_vistos(request):
    """RF15/RF20: o botão "Entendi" do painel apaga os avisos (novos e cancelados) que estavam na tela."""
    if request.method == "POST":
        ids = [int(i) for i in request.POST.getlist("agendamento") if i.isdigit()]
        marcar_como_vistos(request.user.barbeiro, ids)
    return redirect("painel_barbeiro")


@login_required
def meus_agendamentos(request):
    """RF08: duas listas, próximos (do mais perto ao mais longe) e anteriores (do mais recente ao mais antigo).

    "Próximo" é o que ainda não terminou, inclusive o que está em andamento; só ele pode ter o botão
    Cancelar (RF07). O preço mostrado é o gravado no agendamento, não o atual do serviço.
    """
    agora = timezone.now()
    meus = Agendamento.objects.filter(cliente=request.user).select_related("servico", "barbeiro__usuario")
    proximos = list(meus.filter(fim__gt=agora).order_by("inicio"))
    for agendamento in proximos:
        agendamento.cancelavel = agendamento.pode_cancelar(agora)
    anteriores = meus.filter(fim__lte=agora).order_by("-inicio")
    novo_pk = request.session.pop("agendamento_novo", None)
    novo = next((a for a in proximos if a.pk == novo_pk), None)
    contexto = {"agendamentos": proximos, "anteriores": anteriores, "novo": novo}
    return render(request, "agendamentos/meus_agendamentos.html", contexto)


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
