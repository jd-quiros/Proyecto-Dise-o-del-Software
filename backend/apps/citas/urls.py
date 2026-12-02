from django.urls import path

from . import views

urlpatterns = [
    path("citas/<int:cita_id>/reprogramar", views.reprogramar),
    path("admin/citas", views.citas_admin),
    path("admin/citas/<int:cita_id>", views.asignar),
    path("admin/citas/<int:cita_id>/cancelar", views.cancelar_admin),
    path("admin/citas/<int:cita_id>/completar", views.completar_admin),
    path("especialista/citas", views.agenda_especialista),
    path("especialista/citas/<int:cita_id>/atender", views.atender),
    path("servicios/<int:servicio_id>/disponibilidad", views.consultar_disponibilidad),
    path("citas", views.reservar),
    path("citas/mias", views.citas_propias),
    path("citas/<int:cita_id>/cancelar", views.cancelar),
]
