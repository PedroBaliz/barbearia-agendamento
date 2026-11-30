from django.contrib import admin

from .models import Agendamento, BloqueioHorario, HorarioFuncionamento


@admin.register(HorarioFuncionamento)
class HorarioFuncionamentoAdmin(admin.ModelAdmin):
    list_display = ["dia_semana", "aberto", "abertura", "fechamento"]
    list_editable = ["aberto", "abertura", "fechamento"]


@admin.register(Agendamento)
class AgendamentoAdmin(admin.ModelAdmin):
    """RF16: o admin vê os agendamentos de todos os barbeiros, filtra por data, barbeiro e status e busca pelo cliente.

    Decisão de escopo (ADR 0008): o painel do admin é o Django Admin, sem tela própria.
    """

    list_display = ["inicio", "barbeiro", "servico", "nome_do_cliente", "status", "cancelado_por", "preco"]
    list_filter = ["status", "barbeiro", ("inicio", admin.DateFieldListFilter)]
    date_hierarchy = "inicio"
    search_fields = [
        "cliente__nome",
        "cliente__email",
        "cliente_nome",
        "cliente_telefone",
        "barbeiro__usuario__nome",
        "servico__nome",
    ]
    list_select_related = ["barbeiro__usuario", "servico", "cliente"]
    ordering = ["-inicio"]


@admin.register(BloqueioHorario)
class BloqueioHorarioAdmin(admin.ModelAdmin):
    list_display = ["barbeiro", "inicio", "fim", "motivo"]
    list_filter = ["barbeiro"]
    date_hierarchy = "inicio"
