from datetime import date, timedelta
from functools import wraps

from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, LogoutView
from django.core.exceptions import PermissionDenied
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils import timezone

from .forms import CadastroClienteForm, LoginForm


def _cadastrar(request, form_class, template):
    if request.user.is_authenticated:
        return redirect("home")

    form = form_class(request.POST or None)
    if request.method == "POST" and form.is_valid():
        usuario = form.save()
        login(request, usuario, backend="django.contrib.auth.backends.ModelBackend")
        return redirect(usuario.destino_inicial())
    return render(request, template, {"form": form})


def cadastro_cliente(request):
    """RF01: cria a conta com papel cliente e já entra logado."""
    return _cadastrar(request, CadastroClienteForm, "contas/cadastro.html")


class EntrarView(LoginView):
    """RF02/RF03: login por e-mail e senha. Cliente vai para a home; barbeiro, para o painel."""

    form_class = LoginForm
    template_name = "contas/entrar.html"
    redirect_authenticated_user = True

    def get_default_redirect_url(self):
        return reverse(self.request.user.destino_inicial())


class SairView(LogoutView):
    """RF02: encerra a sessão (só por POST, protegido por CSRF)."""


@login_required
def minha_conta(request):
    """Página restrita: exige login."""
    return render(request, "contas/minha_conta.html")


def barbeiro_requerido(view):
    """Exige login; quem não é barbeiro com perfil ativo recebe 403 (RF03)."""

    @login_required
    @wraps(view)
    def _view(request, *args, **kwargs):
        if not request.user.barbeiro_ativo:
            raise PermissionDenied("Área exclusiva de barbeiros.")
        return view(request, *args, **kwargs)

    return _view


def admin_requerido(view):
    """Exige login; quem não é admin da barbearia recebe 403 (RF16–RF18)."""

    @login_required
    @wraps(view)
    def _view(request, *args, **kwargs):
        if not request.user.eh_admin:
            raise PermissionDenied("Área exclusiva do administrador.")
        return view(request, *args, **kwargs)

    return _view


@barbeiro_requerido
def painel_barbeiro(request):
    """RF03, RF09, RF15 e RF20: painel do barbeiro com os avisos e a agenda do dia (agendamentos e bloqueios).

    Sempre a agenda do próprio barbeiro logado: não há parâmetro para escolher outro.
    """
    # import local: agendamentos depende de contas
    from agendamentos.services import agenda_do_dia, avisos_do_barbeiro, bloqueios_do_dia

    hoje = timezone.localdate()
    try:
        dia = date.fromisoformat(request.GET["data"])
    except (KeyError, ValueError):
        dia = hoje
    barbeiro = request.user.barbeiro
    agora = timezone.now()
    agendamentos = list(agenda_do_dia(barbeiro, dia))
    for agendamento in agendamentos:
        agendamento.cancelavel = agendamento.pode_cancelar(agora)
    bloqueios = list(bloqueios_do_dia(barbeiro, dia))
    # Resumo de hoje no topo (issue #90), mesmo quando o barbeiro olha outro dia.
    de_hoje = agendamentos if dia == hoje else list(agenda_do_dia(barbeiro, hoje))
    ativos_hoje = [a for a in de_hoje if a.status in ("confirmado", "pendente")]
    for item in agendamentos + bloqueios:
        item.passou = item.fim <= agora
    contexto = {
        "atendimentos_hoje": len(de_hoje),
        "proximo_hoje": next((a for a in ativos_hoje if a.fim > agora), None),
        "hoje": hoje,
        "dia": dia,
        "anterior": dia - timedelta(days=1),
        "proximo": dia + timedelta(days=1),
        "agendamentos": agendamentos,
        # Agenda do dia com os bloqueios intercalados por horário (RF20).
        "itens": sorted(agendamentos + bloqueios, key=lambda item: item.inicio),
        "avisos": list(avisos_do_barbeiro(barbeiro, agora)),
    }
    return render(request, "contas/painel_barbeiro.html", contexto)
