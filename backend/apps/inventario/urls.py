from django.urls import path
from .views import ajustar, consultar

urlpatterns = [path("admin/inventario", consultar), path("admin/inventario/<int:producto_id>/ajustes", ajustar)]
