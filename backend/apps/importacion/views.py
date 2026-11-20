from django.shortcuts import get_object_or_404
from rest_framework import serializers
from rest_framework.decorators import api_view, parser_classes, permission_classes
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response

from apps.comun.api import EsAdministrador

from .models import ImportacionProductos
from .services import confirmar, resumen, vista_previa


class ArchivoImportacion(serializers.Serializer):
    archivo = serializers.FileField(max_length=255)


@api_view(["POST"])
@parser_classes([MultiPartParser])
@permission_classes([EsAdministrador])
def crear_vista_previa(request):
    solicitud = ArchivoImportacion(data=request.data)
    solicitud.is_valid(raise_exception=True)
    resultado, nueva = vista_previa(solicitud.validated_data["archivo"], request.user)
    return Response(resultado, status=201 if nueva else 200)


@api_view(["POST"])
@permission_classes([EsAdministrador])
def confirmar_importacion(request, importacion_id):
    return Response(confirmar(importacion_id, request.user))


@api_view(["GET"])
@permission_classes([EsAdministrador])
def consultar_importacion(request, importacion_id):
    return Response(resumen(get_object_or_404(ImportacionProductos, pk=importacion_id)))
