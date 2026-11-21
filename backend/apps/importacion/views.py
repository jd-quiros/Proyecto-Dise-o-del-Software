from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiTypes, extend_schema
from rest_framework import serializers
from rest_framework.decorators import api_view, parser_classes, permission_classes
from rest_framework.parsers import MultiPartParser
from rest_framework.response import Response

from apps.comun.api import EsAdministrador

from .models import ImportacionProductos
from .services import confirmar, resumen, vista_previa


class ArchivoImportacion(serializers.Serializer):
    archivo = serializers.FileField(max_length=255)


@extend_schema(request=ArchivoImportacion, responses={200: OpenApiTypes.OBJECT, 201: OpenApiTypes.OBJECT})
@api_view(["POST"])
@parser_classes([MultiPartParser])
@permission_classes([EsAdministrador])
def crear_vista_previa(request):
    solicitud = ArchivoImportacion(data=request.data)
    solicitud.is_valid(raise_exception=True)
    resultado, nueva = vista_previa(solicitud.validated_data["archivo"], request.user)
    return Response(resultado, status=201 if nueva else 200)


@extend_schema(request=None, responses={200: OpenApiTypes.OBJECT})
@api_view(["POST"])
@permission_classes([EsAdministrador])
def confirmar_importacion(request, importacion_id):
    return Response(confirmar(importacion_id, request.user))


@extend_schema(responses={200: OpenApiTypes.OBJECT})
@api_view(["GET"])
@permission_classes([EsAdministrador])
def consultar_importacion(request, importacion_id):
    return Response(resumen(get_object_or_404(ImportacionProductos, pk=importacion_id)))
