from django.urls import path

from . import views

urlpatterns = [
    path("agendar/", views.agendar, name="agendar"),
    path("meus-agendamentos/", views.meus_agendamentos, name="meus_agendamentos"),
    path("painel/horario/", views.horario_funcionamento, name="horario_funcionamento"),
]
