from django.db.models import F
from drf_spectacular.utils import OpenApiTypes, extend_schema, OpenApiParameter
from rest_framework import serializers
from rest_framework.decorators import api_view, permission_classes

from apps.comun.api import EsAdministrador, paginar
from .models import Inventario


def datos(inventario):
    libre = inventario.cantidad_disponible - inventario.cantidad_reservada
    return {"producto_id": inventario.producto_id, "sku": inventario.producto.sku,
            "nombre": inventario.producto.nombre, "cantidad_disponible": inventario.cantidad_disponible,
            "cantidad_reservada": inventario.cantidad_reservada, "stock_minimo": inventario.stock_minimo,
            "stock_bajo": libre <= inventario.stock_minimo, "version": inventario.version}


@extend_schema(responses={200: OpenApiTypes.OBJECT}, parameters=[OpenApiParameter('stock_bajo', bool)])
@api_view(["GET"])
@permission_classes([EsAdministrador])
def consultar(request):
    bajo = serializers.BooleanField().run_validation(request.query_params.get("stock_bajo", False))
    consulta = Inventario.objects.select_related("producto").order_by("producto_id")
    if bajo:
        consulta = consulta.filter(cantidad_disponible__lte=F("cantidad_reservada") + F("stock_minimo"))
    return paginar(request, consulta, datos)


class Ajuste(serializers.Serializer):
    cantidad_nueva = serializers.IntegerField(min_value=0, max_value=2**31 - 1)
    motivo = serializers.CharField(max_length=1000)
    version = serializers.IntegerField(min_value=1)


@extend_schema(request=Ajuste, responses={200: OpenApiTypes.OBJECT})
@api_view(["POST"])
@permission_classes([EsAdministrador])
def ajustar(request, producto_id):
    from django.db import transaction
    from django.shortcuts import get_object_or_404
    from django.utils import timezone
    from rest_framework.response import Response

    from apps.comun.api import ErrorAPI
    from .models import MovimientoInventario

    solicitud = Ajuste(data=request.data)
    solicitud.is_valid(raise_exception=True)
    ajuste = solicitud.validated_data
    with transaction.atomic():
        inventario = get_object_or_404(
            Inventario.objects.select_for_update(of=("self",)).select_related("producto"), producto_id=producto_id
        )
        if inventario.version != ajuste["version"]:
            raise ErrorAPI(409, "conflicto_version", "El inventario cambió desde la última consulta.")
        nueva = ajuste["cantidad_nueva"]
        if nueva < inventario.cantidad_reservada:
            raise ErrorAPI(409, "stock_insuficiente", "El ajuste no puede afectar las unidades reservadas.")
        delta = nueva - inventario.cantidad_disponible
        if delta:
            ahora = timezone.now()
            inventario.cantidad_disponible = nueva
            inventario.version += 1
            inventario.ultima_actualizacion = ahora
            inventario.save(update_fields=["cantidad_disponible", "version", "ultima_actualizacion"])
            MovimientoInventario.objects.create(
                inventario=inventario, usuario=request.user, tipo="ajuste", cantidad_delta=delta,
                motivo=ajuste["motivo"], fecha=ahora,
            )
    return Response(datos(inventario))
