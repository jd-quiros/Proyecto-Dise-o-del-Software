from django.db.models import Q
from django.shortcuts import get_object_or_404
from drf_spectacular.utils import OpenApiTypes, extend_schema
from rest_framework import serializers
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.comun.api import paginar

from .models import CategoriaProducto, CategoriaServicio, Producto, Servicio


class Filtros(serializers.Serializer):
    q = serializers.CharField(required=False, allow_blank=True, max_length=255)
    categoria = serializers.IntegerField(required=False, min_value=1)
    precio_min = serializers.DecimalField(12, 2, required=False, min_value=0)
    precio_max = serializers.DecimalField(12, 2, required=False, min_value=0)
    orden = serializers.ChoiceField(choices=["precio", "-precio", "nombre"], default="nombre")

    def validate(self, datos):
        if "precio_min" in datos and "precio_max" in datos and datos["precio_min"] > datos["precio_max"]:
            raise serializers.ValidationError("El precio mínimo debe ser menor o igual al máximo.")
        return datos


def incluir_inactivos(request):
    return bool(request.user.is_authenticated and request.user.is_staff
                and request.query_params.get("incluir_inactivos") == "true")


def categoria_datos(categoria):
    return {"id": categoria.pk, "nombre": categoria.nombre, "descripcion": categoria.descripcion}


def datos(objeto):
    es_producto = isinstance(objeto, Producto)
    categoria = objeto.categoria_producto if es_producto else objeto.categoria_servicio
    # Servicio no tiene imagen en el modelo de datos; solo los productos la tienen.
    imagen = ""
    if es_producto:
        imagen = objeto.imagen_url
    resultado = {
        "id": objeto.pk, "nombre": objeto.nombre, "descripcion": objeto.descripcion,
        "categoria": {"id": categoria.pk, "nombre": categoria.nombre}, "precio": str(objeto.precio),
        "imagen": imagen,
    }
    if es_producto:
        inventario = getattr(objeto, "inventario_producto", None)
        disponible = max(0, inventario.cantidad_disponible - inventario.cantidad_reservada) if inventario else 0
        resultado.update(sku=objeto.sku, disponible=disponible, activo=objeto.estado.lower() == "activo")
    else:
        resultado.update(duracion_minutos=objeto.duracion_minutos, activo=objeto.activo)
    return resultado


@extend_schema(responses={200: OpenApiTypes.OBJECT})
@api_view(["GET"])
@permission_classes([AllowAny])
def categorias(request, producto=False):
    modelo = CategoriaProducto if producto else CategoriaServicio
    consulta = modelo.objects.order_by("nombre", "pk")
    if not incluir_inactivos(request):
        consulta = consulta.filter(estado__iexact="activo")
    return Response(list(map(categoria_datos, consulta)))


def leer_catalogo(request, producto, objeto_id=None):
    if producto:
        consulta = Producto.objects.select_related("categoria_producto", "inventario_producto")
        condicion = Q(estado__iexact="activo", categoria_producto__estado__iexact="activo")
        grupo = "categoria_producto_id"
    else:
        consulta = Servicio.objects.select_related("categoria_servicio")
        condicion = Q(activo=True, categoria_servicio__estado__iexact="activo")
        grupo = "categoria_servicio_id"
    if not incluir_inactivos(request):
        consulta = consulta.filter(condicion)
    if objeto_id is not None:
        return Response(datos(get_object_or_404(consulta, pk=objeto_id)))
    filtros = Filtros(data=request.query_params)
    filtros.is_valid(raise_exception=True)
    valores = filtros.validated_data
    texto = valores.get("q")
    if texto:
        consulta = consulta.filter(Q(nombre__icontains=texto) | Q(descripcion__icontains=texto))
    for campo, filtro in (("categoria", grupo), ("precio_min", "precio__gte"), ("precio_max", "precio__lte")):
        if campo in valores:
            consulta = consulta.filter(**{filtro: valores[campo]})
    return paginar(request, consulta.order_by(valores["orden"], "pk"), datos)


class CambioCatalogo(serializers.Serializer):
    nombre = serializers.CharField(max_length=255)
    descripcion = serializers.CharField(allow_blank=True, default="", max_length=5000)
    categoria_id = serializers.IntegerField(min_value=1)
    precio = serializers.DecimalField(12, 2, min_value=0)
    imagen = serializers.URLField(allow_blank=True, default="", max_length=255)
    activo = serializers.BooleanField(default=True)


class CambioProducto(CambioCatalogo):
    sku = serializers.CharField(max_length=255)

    def validate_sku(self, valor):
        return valor.upper()


class CambioServicio(CambioCatalogo):
    duracion_minutos = serializers.IntegerField(min_value=1, max_value=1440)


def guardar_catalogo(request, producto, objeto_id):
    import json

    from django.db import IntegrityError, transaction
    from django.utils import timezone

    from apps.auditoria.models import Auditoria
    from apps.comun.api import ErrorAPI, EsAdministrador

    if not EsAdministrador().has_permission(request, None):
        raise ErrorAPI(403 if request.user.is_authenticated else 401, "sin_permiso" if request.user.is_authenticated
                       else "no_autenticado", "Debe iniciar sesión como administrador.")
    modelo = Producto if producto else Servicio
    categoria_modelo = CategoriaProducto if producto else CategoriaServicio
    clave_categoria = "categoria_producto_id" if producto else "categoria_servicio_id"
    clase = CambioProducto if producto else CambioServicio
    solicitud = clase(data=request.data, partial=objeto_id is not None)
    solicitud.is_valid(raise_exception=True)
    cambios = dict(solicitud.validated_data)
    if "categoria_id" in cambios:
        categoria = get_object_or_404(categoria_modelo, pk=cambios.pop("categoria_id"))
        cambios[clave_categoria] = categoria.pk
    if "imagen" in cambios:
        imagen = cambios.pop("imagen")
        if producto:
            cambios["imagen_url"] = imagen
    if producto and "activo" in cambios:
        cambios["estado"] = "activo" if cambios.pop("activo") else "inactivo"
    try:
        with transaction.atomic():
            anterior = {}
            if objeto_id is None:
                objeto = modelo.objects.create(**cambios)
            else:
                objeto = get_object_or_404(modelo.objects.select_for_update(), pk=objeto_id)
                anterior = datos(objeto)
                for campo, valor in cambios.items():
                    setattr(objeto, campo, valor)
                objeto.save()
            actual = datos(objeto)
            if objeto_id is None or anterior["precio"] != actual["precio"] or anterior["activo"] != actual["activo"]:
                Auditoria.objects.create(
                    usuario=request.user, entidad="producto" if producto else "servicio",
                    accion="crear" if objeto_id is None else "actualizar", identificador_registro=str(objeto.pk),
                    datos_anteriores=json.dumps(anterior), datos_nuevos=json.dumps(actual), fecha=timezone.now(),
                )
    except IntegrityError as error:
        if not producto or "sku" not in cambios or not Producto.objects.filter(sku=cambios["sku"]).exists():
            raise
        raise ErrorAPI(400, "validacion", "El SKU ya está registrado.") from error
    return Response(actual, status=201 if objeto_id is None else 200)


@extend_schema(operation_id="listar_servicios", parameters=[Filtros], responses={200: OpenApiTypes.OBJECT}, methods=["GET"])
@extend_schema(request=CambioServicio, responses={201: OpenApiTypes.OBJECT}, methods=["POST"])
@api_view(["GET", "POST"])
@permission_classes([AllowAny])
def servicios(request):
    if request.method == "POST":
        return guardar_catalogo(request, False, None)
    return leer_catalogo(request, False)


@extend_schema(operation_id="consultar_servicio", responses={200: OpenApiTypes.OBJECT}, methods=["GET"])
@extend_schema(request=CambioServicio, responses={200: OpenApiTypes.OBJECT}, methods=["PATCH"])
@api_view(["GET", "PATCH"])
@permission_classes([AllowAny])
def servicio(request, objeto_id):
    if request.method == "PATCH":
        return guardar_catalogo(request, False, objeto_id)
    return leer_catalogo(request, False, objeto_id)


@extend_schema(operation_id="listar_productos", parameters=[Filtros], responses={200: OpenApiTypes.OBJECT}, methods=["GET"])
@extend_schema(request=CambioProducto, responses={201: OpenApiTypes.OBJECT}, methods=["POST"])
@api_view(["GET", "POST"])
@permission_classes([AllowAny])
def productos(request):
    if request.method == "POST":
        return guardar_catalogo(request, True, None)
    return leer_catalogo(request, True)


@extend_schema(operation_id="consultar_producto", responses={200: OpenApiTypes.OBJECT}, methods=["GET"])
@extend_schema(request=CambioProducto, responses={200: OpenApiTypes.OBJECT}, methods=["PATCH"])
@api_view(["GET", "PATCH"])
@permission_classes([AllowAny])
def producto(request, objeto_id):
    if request.method == "PATCH":
        return guardar_catalogo(request, True, objeto_id)
    return leer_catalogo(request, True, objeto_id)
