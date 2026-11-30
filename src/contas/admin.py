from django import forms
from django.contrib import admin, messages
from django.contrib.auth.admin import UserAdmin
from django.utils import timezone

from .forms import CadastroBarbeiroForm, CadastroForm
from .models import Barbeiro, Usuario


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    ordering = ["email"]
    list_display = ["email", "nome", "papel", "is_active", "is_staff"]
    list_filter = ["papel", "is_active", "is_staff"]
    search_fields = ["email", "nome"]
    fieldsets = [
        (None, {"fields": ["email", "password"]}),
        ("Dados pessoais", {"fields": ["nome", "telefone", "papel"]}),
        ("Permissões", {"fields": ["is_active", "is_staff", "is_superuser", "groups", "user_permissions"]}),
        ("Datas", {"fields": ["last_login", "date_joined"]}),
    ]
    add_fieldsets = [
        (None, {"classes": ["wide"], "fields": ["email", "nome", "papel", "password1", "password2"]}),
    ]


class NovoBarbeiroForm(forms.ModelForm):
    """RF17: o admin cadastra o barbeiro num passo só (conta + perfil), com as mesmas regras do RF04."""

    nome = forms.CharField(max_length=120)
    email = forms.EmailField(label="E-mail")
    senha = forms.CharField(
        strip=False, widget=forms.PasswordInput, help_text="Senha inicial; o barbeiro pode trocá-la depois."
    )

    class Meta:
        model = Barbeiro
        fields = ["nome", "email", "senha", "especialidade"]

    def clean(self):
        dados = super().clean()
        campos = ("nome", "email", "senha", "especialidade")
        self._cadastro = CadastroBarbeiroForm(data={c: self.data.get(c, "") for c in campos})
        if not self._cadastro.is_valid():
            for campo, erros in self._cadastro.errors.items():
                for erro in erros:
                    if erro not in self.errors.get(campo, []):
                        self.add_error(campo if campo in self.fields else None, erro)
        return dados

    def save(self, commit=True):
        # Cria a conta com papel barbeiro (validação e senha do RF04) e liga o perfil a ela.
        self.instance.usuario = CadastroForm.save(self._cadastro, commit=True)
        return super().save(commit=commit)


@admin.register(Barbeiro)
class BarbeiroAdmin(admin.ModelAdmin):
    """RF17: o admin cadastra e desativa barbeiros. Remover é desativar: o histórico fica (ADR 0008)."""

    list_display = ["usuario", "especialidade", "ativo", "agendamentos_futuros"]
    list_filter = ["ativo"]
    search_fields = ["usuario__nome", "usuario__email", "especialidade"]
    list_select_related = ["usuario"]
    readonly_fields = ["usuario"]
    actions = ["desativar", "reativar"]

    def get_form(self, request, obj=None, **kwargs):
        if obj is None:
            kwargs["form"] = NovoBarbeiroForm
        return super().get_form(request, obj, **kwargs)

    def get_fields(self, request, obj=None):
        return ["nome", "email", "senha", "especialidade"] if obj is None else ["usuario", "especialidade", "ativo"]

    def get_readonly_fields(self, request, obj=None):
        return [] if obj is None else ["usuario"]

    def has_delete_permission(self, request, obj=None):
        """Apagar quebraria o histórico de agendamentos (modelo de dados): use "Desativar"."""
        return False

    @admin.display(description="agendamentos futuros")
    def agendamentos_futuros(self, barbeiro):
        return self._futuros(barbeiro).count()

    @staticmethod
    def _futuros(barbeiro):
        from agendamentos.models import Agendamento  # import local: agendamentos depende de contas

        return Agendamento.objects.filter(barbeiro=barbeiro, status__in=Agendamento.ATIVOS, inicio__gt=timezone.now())

    @admin.action(description="Desativar (some da vitrine; o histórico fica)")
    def desativar(self, request, queryset):
        for barbeiro in queryset.select_related("usuario"):
            futuros = self._futuros(barbeiro).count()
            if futuros:
                self.message_user(
                    request,
                    f"Atenção: {barbeiro.usuario.nome} tem {futuros} agendamento(s) futuro(s), que continuam "
                    "marcados. Avise os clientes ou cancele pelo painel dele.",
                    messages.WARNING,
                )
        total = queryset.update(ativo=False)
        self.message_user(request, f"{total} barbeiro(s) desativado(s).", messages.SUCCESS)

    @admin.action(description="Reativar")
    def reativar(self, request, queryset):
        total = queryset.update(ativo=True)
        self.message_user(request, f"{total} barbeiro(s) reativado(s).", messages.SUCCESS)
