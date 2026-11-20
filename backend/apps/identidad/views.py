from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from rest_framework import serializers
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import RefreshToken

from apps.comun.api import ErrorAPI

from .models import Usuario


class Credenciales(serializers.Serializer):
    correo = serializers.EmailField(max_length=255)
    contrasena = serializers.CharField(trim_whitespace=False, max_length=128, write_only=True)


class Registro(Credenciales):
    nombre = serializers.CharField(max_length=255)
    apellidos = serializers.CharField(max_length=255)
    telefono = serializers.RegexField(r"^[0-9]{8}$")

    def validate(self, attrs):
        try:
            validate_password(
                attrs["contrasena"],
                Usuario(correo=attrs["correo"], nombre=attrs["nombre"], apellido=attrs["apellidos"]),
            )
        except ValidationError as error:
            raise serializers.ValidationError({"contrasena": error.messages}) from error
        return attrs


class TokenSolicitud(serializers.Serializer):
    refresh = serializers.CharField()


def datos_usuario(usuario):
    return {
        "id": usuario.pk, "nombre": usuario.nombre, "apellidos": usuario.apellido,
        "correo": usuario.correo, "rol": usuario.rol.nombre,
    }


@api_view(["POST"])
@permission_classes([AllowAny])
def registrar(request):
    solicitud = Registro(data=request.data)
    solicitud.is_valid(raise_exception=True)
    datos = solicitud.validated_data
    try:
        with transaction.atomic():
            usuario = Usuario.objects.create_user(
                datos["correo"], datos["contrasena"], nombre=datos["nombre"],
                apellido=datos["apellidos"], telefono=datos["telefono"],
            )
    except IntegrityError as error:
        if not Usuario.objects.filter(correo__iexact=datos["correo"]).exists():
            raise
        raise ErrorAPI(400, "validacion", "El correo ya está registrado.", {"correo": ["Ya existe una cuenta con este correo."]}) from error
    return Response(datos_usuario(usuario), status=201)


@api_view(["POST"])
@permission_classes([AllowAny])
def iniciar_sesion(request):
    solicitud = Credenciales(data=request.data)
    solicitud.is_valid(raise_exception=True)
    datos = solicitud.validated_data
    usuario = authenticate(request, correo=datos["correo"].lower(), password=datos["contrasena"])
    if usuario is None:
        raise ErrorAPI(401, "no_autenticado", "Correo o contraseña incorrectos.")
    token = RefreshToken.for_user(usuario)
    return Response({"access": str(token.access_token), "refresh": str(token), "usuario": datos_usuario(usuario)})


@api_view(["POST"])
def cerrar_sesion(request):
    solicitud = TokenSolicitud(data=request.data)
    solicitud.is_valid(raise_exception=True)
    try:
        token = RefreshToken(solicitud.validated_data["refresh"])
        if str(token["user_id"]) != str(request.user.pk):
            raise ErrorAPI(403, "sin_permiso", "El token pertenece a otra cuenta.")
        token.blacklist()
    except TokenError as error:
        raise ErrorAPI(400, "validacion", "Token de actualización inválido.") from error
    return Response(status=204)


@api_view(["GET"])
def perfil(request):
    return Response({**datos_usuario(request.user), "telefono": request.user.telefono})
