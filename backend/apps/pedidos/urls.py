from django.urls import path
from . import views

urlpatterns = [
    path("admin/pedidos", views.pedidos_admin),
    path("admin/pedidos/<int:pedido_id>/estado", views.estado_pedido),
    path("carrito/validar", views.validar_carrito),
    path("carrito", views.carrito),
    path("carrito/items", views.agregar),
    path("carrito/items/<int:producto_id>", views.modificar),
    path("carrito/fusionar", views.fusionar),
    path("direcciones", views.direcciones),
    path("direcciones/<int:direccion_id>", views.editar_direccion),
    path("checkout", views.checkout),
    path("pedidos", views.pedidos),
    path("pedidos/<int:pedido_id>", views.pedido),
]
