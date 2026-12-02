from django.urls import path
from . import views

urlpatterns = [
    path("categorias-servicio", views.categorias),
    path("categorias-producto", views.categorias, {"producto": True}),
    path("servicios", views.servicios),
    path("servicios/<int:objeto_id>", views.servicio),
    path("productos", views.productos),
    path("productos/<int:objeto_id>", views.producto),
]
