from django.urls import path

from .views import sugerencias

urlpatterns = [path("servicios/<int:servicio_id>/sugerencias", sugerencias)]
