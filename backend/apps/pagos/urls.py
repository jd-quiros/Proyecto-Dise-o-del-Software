from django.urls import path
from . import views

urlpatterns = [
    path("pasarela-simulada/pagos/<int:pago_id>", views.simular),
    path("webhooks/pagos/simulada", views.webhook),
    path("pagos/<int:pago_id>", views.consultar),
]
