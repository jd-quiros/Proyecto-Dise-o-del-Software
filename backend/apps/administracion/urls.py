from django.urls import path

from .views import horario, validar_horario

urlpatterns = [
    path("admin/horario", horario),
    path("admin/horario/validar", validar_horario),
]
