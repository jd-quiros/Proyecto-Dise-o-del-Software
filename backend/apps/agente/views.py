import logging

from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiTypes, extend_schema
from rest_framework import serializers
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.administracion.horario_dsl.programa import ZONA
from apps.catalogo.models import Servicio
from apps.comun.api import ErrorAPI

from .services import sugerir

logger = logging.getLogger(__name__)


class ConsultaSugerencias(serializers.Serializer):
    inicio = serializers.DateTimeField(default_timezone=ZONA)


@extend_schema(parameters=[ConsultaSugerencias], responses={200: OpenApiTypes.OBJECT})
@api_view(["GET"])
@permission_classes([AllowAny])
def sugerencias(request, servicio_id):
    consulta = ConsultaSugerencias(data=request.query_params)
    consulta.is_valid(raise_exception=True)
    servicio = get_object_or_404(Servicio, pk=servicio_id, activo=True)
    try:
        return Response(sugerir(servicio, consulta.validated_data["inicio"]))
    except Exception as error:
        logger.exception("BeautyAdvisor no pudo calcular alternativas para %s", servicio_id)
        raise ErrorAPI(503, "agente_no_disponible", "No se pudieron calcular alternativas.") from error
