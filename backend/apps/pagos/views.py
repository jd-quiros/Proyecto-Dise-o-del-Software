import json

from drf_spectacular.utils import OpenApiTypes, extend_schema, OpenApiParameter
from rest_framework import serializers
from rest_framework.decorators import api_view, authentication_classes, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.comun.api import ErrorAPI, EsCliente

from .adaptadores.simulada import construir_evento, firma_valida
from .services import pago_del_cliente, procesar_evento


class Evento(serializers.Serializer):
    id_evento = serializers.CharField(max_length=255)
    tipo = serializers.ChoiceField(choices=["pago.aprobado", "pago.rechazado", "pago.pendiente"])
    referencia = serializers.CharField(max_length=255)
    monto = serializers.DecimalField(12, 2, min_value=0)
    ultimos4 = serializers.RegexField(r"^[0-9]{4}$", required=False)


class Tarjeta(serializers.Serializer):
    tarjeta = serializers.RegexField(r"^[0-9]{16}$", write_only=True)


def recibir(cuerpo, firma):
    if not firma_valida(cuerpo, firma):
        raise ErrorAPI(400, "validacion", "La firma del evento no es válida.")
    try:
        datos = json.loads(cuerpo)
    except (UnicodeDecodeError, ValueError) as error:
        raise ErrorAPI(400, "validacion", "El cuerpo debe contener JSON válido.") from error
    evento = Evento(data=datos)
    evento.is_valid(raise_exception=True)
    return procesar_evento(evento.validated_data)


@extend_schema(request=Evento, responses={200: OpenApiTypes.OBJECT},
    parameters=[OpenApiParameter("X-Firma", str, OpenApiParameter.HEADER, required=True)])
@api_view(["POST"])
@authentication_classes([])
@permission_classes([AllowAny])
def webhook(request):
    return Response(recibir(request.body, request.headers.get("X-Firma", "")))


@extend_schema(request=Tarjeta, responses={202: None})
@api_view(["POST"])
@permission_classes([EsCliente])
def simular(request, pago_id):
    pago = pago_del_cliente(request.user, pago_id)
    if pago.proveedor != "simulada" or pago.estado != "pendiente":
        raise ErrorAPI(409, "transicion_invalida", "El pago no está pendiente en la pasarela simulada.")
    tarjeta = Tarjeta(data=request.data)
    tarjeta.is_valid(raise_exception=True)
    cuerpo, firma = construir_evento(pago, tarjeta.validated_data["tarjeta"])
    recibir(cuerpo, firma)
    return Response(status=202)


@extend_schema(responses={200: OpenApiTypes.OBJECT})
@api_view(["GET"])
@permission_classes([EsCliente])
def consultar(request, pago_id):
    pago = pago_del_cliente(request.user, pago_id)
    return Response({"id": pago.pk, "estado": pago.estado, "pedido_id": pago.pedido_id})
