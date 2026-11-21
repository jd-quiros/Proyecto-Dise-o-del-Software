from django.urls import path

from .views import dashboard, horario, validar_horario

urlpatterns = [
    path("admin/dashboard", dashboard),
    path("admin/horario", horario),
    path("admin/horario/validar", validar_horario),
]
