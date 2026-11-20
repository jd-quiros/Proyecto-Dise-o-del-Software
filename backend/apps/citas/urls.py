from django.urls import path

from . import views

urlpatterns = [
    path("servicios/<int:servicio_id>/disponibilidad", views.consultar_disponibilidad),
    path("citas", views.reservar),
    path("citas/mias", views.citas_propias),
    path("citas/<int:cita_id>/cancelar", views.cancelar),
]
