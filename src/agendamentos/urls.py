from django.urls import path

from . import views

urlpatterns = [
    path("agendar/", views.agendar, name="agendar"),
    path("meus-agendamentos/", views.meus_agendamentos, name="meus_agendamentos"),
    path("meus-agendamentos/<int:pk>/cancelar/", views.cancelar, name="cancelar_agendamento"),
    path("barbeiro/agendar/", views.agendar_para_cliente, name="agendar_para_cliente"),
    path("barbeiro/bloqueios/", views.bloqueios, name="bloqueios"),
    path("barbeiro/bloqueios/<int:pk>/remover/", views.excluir_bloqueio, name="excluir_bloqueio"),
    path("barbeiro/agendamentos/<int:pk>/cancelar/", views.cancelar_como_barbeiro, name="cancelar_como_barbeiro"),
    path("barbeiro/avisos/vistos/", views.avisos_vistos, name="avisos_vistos"),
    path("painel/horario/", views.horario_funcionamento, name="horario_funcionamento"),
]
