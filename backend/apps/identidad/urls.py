from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView

from . import views

urlpatterns = [
    path("auth/recuperar", views.recuperar),
    path("auth/recuperar/confirmar", views.confirmar_recuperacion),
    path("auth/registro", views.registrar),
    path("auth/login", views.iniciar_sesion),
    path("auth/refresh", TokenRefreshView.as_view()),
    path("auth/logout", views.cerrar_sesion),
    path("auth/yo", views.perfil),
]
