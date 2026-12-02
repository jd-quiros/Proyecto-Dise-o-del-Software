from django.db import transaction
from drf_spectacular.utils import OpenApiTypes, extend_schema, OpenApiParameter, OpenApiExample
from rest_framework import serializers
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.comun.api import ErrorAPI, EsAdministrador, EsCliente, paginar

from . import services
from .models import Direccion, Pedido


class Item(serializers.Serializer):
    producto_id = serializers.IntegerField(min_value=1, max_value=2**63 - 1)
    cantidad = serializers.IntegerField(min_value=1, max_value=2**31 - 1)


class Cantidad(serializers.Serializer):
    cantidad = serializers.IntegerField(min_value=0, max_value=2**31 - 1)


class Items(serializers.Serializer):
    items = Item(many=True, max_length=100)


class DatosDireccion(serializers.Serializer):
    provincia = serializers.CharField(max_length=255)
    canton = serializers.CharField(max_length=255)
    distrito = serializers.CharField(max_length=255)
    detalle = serializers.CharField(max_length=1024)
    telefono = serializers.RegexField(r"^[0-9]{8}$")
    predeterminada = serializers.BooleanField(source="es_principal", default=False)


class Checkout(serializers.Serializer):
    direccion_id = serializers.IntegerField(min_value=1)
    metodo_entrega = serializers.ChoiceField(choices=["envio", "retiro_local"])
    metodo_pago = serializers.ChoiceField(choices=["tarjeta"])


def validar(serializer, request):
    solicitud = serializer(data=request.data)
    solicitud.is_valid(raise_exception=True)
    return solicitud.validated_data


def agrupar(items):
    cantidades = {}
    for item in items:
        clave = item["producto_id"]
        cantidades[clave] = cantidades.get(clave, 0) + item["cantidad"]
    return cantidades


@extend_schema(request=Items, responses={200: OpenApiTypes.OBJECT})
@api_view(["POST"])
@permission_classes([AllowAny])
def validar_carrito(request):
    return Response(services.validar_items(agrupar(validar(Items, request)["items"])))


@extend_schema(responses={200: OpenApiTypes.OBJECT})
@api_view(["GET"])
@permission_classes([EsCliente])
def carrito(request):
    cantidades = services.cantidades_carrito(services.carrito_activo(request.user))
    return Response(services.validar_items(cantidades))


@extend_schema(request=Item, responses={200: OpenApiTypes.OBJECT})
@api_view(["POST"])
@permission_classes([EsCliente])
def agregar(request):
    datos = validar(Item, request)
    return Response(services.modificar_carrito(request.user, {datos["producto_id"]: datos["cantidad"]}, sumar=True))


@extend_schema(request=Cantidad, responses={200: OpenApiTypes.OBJECT}, methods=["PATCH"])
@extend_schema(request=None, responses={204: None}, methods=["DELETE"])
@api_view(["PATCH", "DELETE"])
@permission_classes([EsCliente])
def modificar(request, producto_id):
    cantidad = validar(Cantidad, request)["cantidad"] if request.method == "PATCH" else 0
    datos = services.modificar_carrito(request.user, {producto_id: cantidad})
    if request.method == "DELETE":
        return Response(status=204)
    return Response(datos)


@extend_schema(request=Items, responses={200: OpenApiTypes.OBJECT})
@api_view(["POST"])
@permission_classes([EsCliente])
def fusionar(request):
    return Response(services.modificar_carrito(request.user, agrupar(validar(Items, request)["items"]), sumar=True))


@extend_schema(request=DatosDireccion, responses={201: DatosDireccion}, methods=["POST"])
@extend_schema(responses={200: DatosDireccion(many=True)}, methods=["GET"])
@api_view(["GET", "POST"])
@permission_classes([EsCliente])
def direcciones(request):
    activas = Direccion.objects.filter(usuario=request.user, estado__in=["activo", "activa"])
    if request.method == "GET":
        return Response(list(map(services.direccion_datos, activas.order_by("-es_principal", "pk"))))
    datos = validar(DatosDireccion, request)
    with transaction.atomic():
        services.bloquear_cliente(request.user)
        if datos["es_principal"]:
            activas.filter(es_principal=True).update(es_principal=False)
        creada = Direccion.objects.create(usuario=request.user, estado="activo", **datos)
    return Response(services.direccion_datos(creada), status=201)


@extend_schema(request=Checkout,
    parameters=[OpenApiParameter("Idempotency-Key", str, OpenApiParameter.HEADER, required=True)],
    responses={200: OpenApiTypes.OBJECT, 201: OpenApiTypes.OBJECT},
    examples=[OpenApiExample("Envío y tarjeta", request_only=True,
                             value={"direccion_id": 3, "metodo_entrega": "envio", "metodo_pago": "tarjeta"})])
@api_view(["POST"])
@permission_classes([EsCliente])
def checkout(request):
    clave = request.headers.get("Idempotency-Key", "").strip()
    if not clave or len(clave) > 200:
        raise ErrorAPI(400, "validacion", "Envíe Idempotency-Key con hasta 200 caracteres.")
    datos = validar(Checkout, request)
    respuesta, nuevo = services.comprar(request.user, clave, datos)
    return Response(respuesta, status=201 if nuevo else 200)


@extend_schema(operation_id="listar_pedidos", responses={200: OpenApiTypes.OBJECT})
@api_view(["GET"])
@permission_classes([EsCliente])
def pedidos(request):
    consulta = Pedido.objects.filter(usuario=request.user).order_by("-fecha_pedido", "-pk")
    return paginar(request, consulta, services.pedido_datos)


@extend_schema(request=DatosDireccion, responses={200: DatosDireccion}, methods=["PATCH"])
@extend_schema(request=None, responses={204: None}, methods=["DELETE"])
@api_view(["PATCH", "DELETE"])
@permission_classes([EsCliente])
@transaction.atomic
def editar_direccion(request, direccion_id):
    from django.shortcuts import get_object_or_404

    services.bloquear_cliente(request.user)
    activas = Direccion.objects.filter(usuario=request.user, estado__in=["activo", "activa"])
    direccion = get_object_or_404(activas, pk=direccion_id)
    if request.method == "DELETE":
        direccion.estado = "inactivo"
        direccion.es_principal = False
        direccion.save(update_fields=["estado", "es_principal"])
        return Response(status=204)
    serializer = DatosDireccion(data=request.data, partial=True)
    serializer.is_valid(raise_exception=True)
    datos = serializer.validated_data
    if datos.get("es_principal"):
        activas.exclude(pk=direccion.pk).filter(es_principal=True).update(es_principal=False)
    for campo, valor in datos.items():
        setattr(direccion, campo, valor)
    direccion.save()
    return Response(services.direccion_datos(direccion))


class EstadoPedido(serializers.Serializer):
    estado = serializers.ChoiceField(choices=["en_preparacion", "enviado", "entregado", "cancelado"])
    motivo = serializers.CharField(required=False, allow_blank=True, default="", max_length=1000)


@extend_schema(responses={200: OpenApiTypes.OBJECT})
@api_view(["GET"])
@permission_classes([EsAdministrador])
def pedidos_admin(request):
    consulta = Pedido.objects.order_by("-fecha_pedido", "-pk")
    estado = request.query_params.get("estado")
    if estado:
        consulta = consulta.filter(estado=estado)
    return paginar(request, consulta, services.pedido_datos)


@extend_schema(request=EstadoPedido, responses={200: OpenApiTypes.OBJECT})
@api_view(["POST"])
@permission_classes([EsAdministrador])
def estado_pedido(request, pedido_id):
    datos = validar(EstadoPedido, request)
    return Response(services.transicion_pedido(request.user, pedido_id, **datos))


@extend_schema(operation_id="consultar_pedido", responses={200: OpenApiTypes.OBJECT})
@api_view(["GET"])
@permission_classes([EsCliente])
def pedido(request, pedido_id):
    objeto = services.pedido_del_cliente(request.user, pedido_id)
    return Response(services.pedido_datos(objeto, historial=True))
