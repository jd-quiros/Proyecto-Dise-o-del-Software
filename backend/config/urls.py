"""
Rutas principales. Cada módulo expone sus endpoints bajo /api/v1/ (docs/api-contract.md).
La documentación OpenAPI se genera en /api/schema/ y se navega en /api/docs/.
"""

from django.contrib import admin
from django.urls import include, path
from drf_spectacular.views import SpectacularAPIView, SpectacularSwaggerView
from django.views.generic import TemplateView
from django.shortcuts import render

api_v1 = [
    path("", include("apps.identidad.urls")),
    path("", include("apps.catalogo.urls")),
    path("", include("apps.citas.urls")),
    path("", include("apps.agente.urls")),
    path("", include("apps.pedidos.urls")),
    path("", include("apps.inventario.urls")),
    path("", include("apps.pagos.urls")),
    path("", include("apps.administracion.urls")),
    path("", include("apps.auditoria.urls")),
    path("", include("apps.importacion.urls")),
]

urlpatterns = [
    path("", include("apps.core.urls")),
    path("django-admin/", admin.site.urls),
    path("api/v1/", include(api_v1)),
    path("api/schema/", SpectacularAPIView.as_view(), name="schema"),
    path("api/docs/", SpectacularSwaggerView.as_view(url_name="schema"), name="docs"),
    
    #Servicios
    path("servicios/",TemplateView.as_view(template_name="core/servicios.html"),name="servicios",),
    # Página principal de Tienda
    path("tienda/",TemplateView.as_view(template_name="core/tienda.html"),name="tienda",),
    # Detalle de un producto
    path("tienda/producto/",TemplateView.as_view(template_name="core/producto.html"),name="producto",),
    path("carrito/", TemplateView.as_view(template_name="core/carrito.html"), name="carrito"),
    path("checkout/", TemplateView.as_view(template_name="core/checkout.html"), name="checkout"),
    path("mis-pedidos/detalle/", TemplateView.as_view(template_name="core/pedido.html"), name="pedido"),
    # Reservas  
    path("reservar/",TemplateView.as_view(template_name="core/reserva.html"),name="reservar",),
    # Iniciar sesion
    path("iniciar-sesion/",TemplateView.as_view(template_name="core/iniciar_sesion.html"),name="iniciar_sesion",),
    # Registro
    path("registro/",TemplateView.as_view(template_name="core/registro.html"),name="registro"),
    # Recuperar contra
    path("recuperar-contrasena/",TemplateView.as_view(template_name="core/recuperar_contrasena.html"),name="recuperar_contrasena",),
    #mis citas
    path("mis-citas/",TemplateView.as_view(template_name="core/mis_citas.html"),name="mis_citas"),
    # Agenda del especialista
path(
    "agenda/",
    TemplateView.as_view(
        template_name="core/agenda.html"
    ),
    name="agenda",
),
    #mis pedidos
    path("mis-pedidos/",TemplateView.as_view(template_name="core/mis_pedidos.html"),name="mis_pedidos"),
    #perfil
    path("perfil/",TemplateView.as_view(template_name="core/perfil.html"),name="perfil"),
    #direcciones
    path("direcciones/",TemplateView.as_view(template_name="core/direcciones.html"),name="direcciones"),
    # Carrito, checkout y pago simulado
    path("carrito/", TemplateView.as_view(template_name="core/carrito.html"), name="carrito"),
    # Panel del administrador: horario (DSL) e importación CSV (ETL)
    path("panel/", TemplateView.as_view(template_name="core/panel.html"), name="panel"),
    # Privacidad, términos y política de cancelación (enlaces del pie de página)
    path("legal/", TemplateView.as_view(template_name="core/legal.html"), name="legal"),
]
