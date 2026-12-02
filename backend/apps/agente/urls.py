from django.urls import path

from .views import asistente, sugerencias

urlpatterns = [
    path("servicios/<int:servicio_id>/sugerencias", sugerencias),
    path("servicios/<int:servicio_id>/asistente", asistente),
]
