from django.urls import path

from . import views

urlpatterns = [
    path("admin/importaciones", views.crear_vista_previa),
    path("admin/importaciones/<int:importacion_id>", views.consultar_importacion),
    path("admin/importaciones/<int:importacion_id>/confirmar", views.confirmar_importacion),
]
