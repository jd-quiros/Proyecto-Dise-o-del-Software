from django.urls import path
from .views import consultar

urlpatterns = [path("admin/auditoria", consultar)]
