from django.contrib import admin

from .models import Agendamento, BloqueioHorario, HorarioFuncionamento


@admin.register(HorarioFuncionamento)
class HorarioFuncionamentoAdmin(admin.ModelAdmin):
    list_display = ["dia_semana", "aberto", "abertura", "fechamento"]
    list_editable = ["aberto", "abertura", "fechamento"]


@admin.register(Agendamento)
class AgendamentoAdmin(admin.ModelAdmin):
    list_display = ["inicio", "barbeiro", "servico", "nome_do_cliente", "status", "preco"]
    list_filter = ["status", "barbeiro"]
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


@admin.register(BloqueioHorario)
class BloqueioHorarioAdmin(admin.ModelAdmin):
    list_display = ["barbeiro", "inicio", "fim", "motivo"]
    list_filter = ["barbeiro"]
    date_hierarchy = "inicio"
