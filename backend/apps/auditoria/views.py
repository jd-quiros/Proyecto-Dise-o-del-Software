from drf_spectacular.utils import OpenApiTypes, extend_schema
from rest_framework import serializers
from rest_framework.decorators import api_view, permission_classes

from apps.comun.api import EsAdministrador, paginar
from .models import Auditoria


@extend_schema(responses={200: OpenApiTypes.OBJECT})
@api_view(["GET"])
@permission_classes([EsAdministrador])
def consultar(request):
    consulta = Auditoria.objects.order_by("-fecha", "-pk")
    entidad = request.query_params.get("entidad")
    desde = request.query_params.get("desde")
    if entidad:
        consulta = consulta.filter(entidad=entidad)
    if desde:
        consulta = consulta.filter(fecha__date__gte=serializers.DateField().run_validation(desde))
    return paginar(request, consulta.values(
        "pk", "entidad", "accion", "identificador_registro", "datos_anteriores", "datos_nuevos", "fecha", "usuario_id"
    ), dict)
