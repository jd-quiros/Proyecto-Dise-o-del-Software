from rest_framework.exceptions import APIException
from rest_framework.permissions import BasePermission
from rest_framework.response import Response
from rest_framework.views import exception_handler


class EsAdministrador(BasePermission):
    def has_permission(self, request, view):
        usuario = request.user
        return usuario.is_authenticated and usuario.is_active and usuario.rol.nombre == "administrador"


class EsCliente(BasePermission):
    def has_permission(self, request, view):
        usuario = request.user
        return usuario.is_authenticated and usuario.is_active and usuario.rol.nombre == "cliente"


class ErrorAPI(APIException):
    def __init__(self, estado, codigo, mensaje, detalles=None):
        self.status_code = estado
        self.respuesta = {"error": {"codigo": codigo, "mensaje": mensaje, "detalles": detalles if detalles is not None else {}}}
        super().__init__(mensaje, codigo)


def manejar_excepcion(exc, context):
    if isinstance(exc, ErrorAPI):
        return Response(exc.respuesta, status=exc.status_code)
    respuesta = exception_handler(exc, context)
    if respuesta is not None:
        codigo, mensaje = {
            400: ("validacion", "La solicitud contiene datos inválidos."),
            401: ("no_autenticado", "Debe iniciar sesión."),
            403: ("sin_permiso", "No tiene permiso para realizar esta acción."),
            404: ("no_encontrado", "No se encontró el recurso."),
        }.get(respuesta.status_code, ("solicitud_invalida", "No se pudo procesar la solicitud."))
        respuesta.data = {"error": {"codigo": codigo, "mensaje": mensaje, "detalles": respuesta.data}}
    return respuesta


class EsEspecialista(BasePermission):
    def has_permission(self, request, view):
        usuario = request.user
        return usuario.is_authenticated and usuario.is_active and usuario.rol.nombre == "especialista"


def paginar(request, consulta, representar):
    from rest_framework import serializers
    pagina = serializers.IntegerField(min_value=1).run_validation(request.query_params.get("page", request.query_params.get("pagina", 1)))
    tamano = serializers.IntegerField(min_value=1, max_value=100).run_validation(
        request.query_params.get("page_size", 20)
    )
    total = consulta.count()
    inicio = (pagina - 1) * tamano
    resultados = []
    for objeto in consulta[inicio:inicio + tamano]:
        resultados.append(representar(objeto))
    return Response({"total": total, "pagina": pagina, "paginas": (total + tamano - 1) // tamano,
                     "resultados": resultados})
