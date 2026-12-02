from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from drf_spectacular.utils import OpenApiTypes, extend_schema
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


@extend_schema(request=Registro, responses={201: OpenApiTypes.OBJECT})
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


@extend_schema(request=Credenciales, responses={200: OpenApiTypes.OBJECT})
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


@extend_schema(request=TokenSolicitud, responses={204: None})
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


class CambioPerfil(serializers.Serializer):
    # El correo no se cambia aquí: es la credencial de inicio de sesión.
    nombre = serializers.CharField(max_length=255, min_length=2)
    apellidos = serializers.CharField(max_length=255, min_length=2)
    telefono = serializers.RegexField(r"^[0-9]{8}$")


def datos_perfil(usuario):
    datos = datos_usuario(usuario)
    datos["telefono"] = usuario.telefono
    datos["fecha_registro"] = usuario.fecha_registro
    return datos


@extend_schema(responses={200: OpenApiTypes.OBJECT}, methods=["GET"])
@extend_schema(request=CambioPerfil, responses={200: OpenApiTypes.OBJECT}, methods=["PATCH"])
@api_view(["GET", "PATCH"])
def perfil(request):
    usuario = request.user
    if request.method == "GET":
        return Response(datos_perfil(usuario))

    solicitud = CambioPerfil(data=request.data, partial=True)
    solicitud.is_valid(raise_exception=True)
    datos = solicitud.validated_data
    campos_cambiados = []
    if "nombre" in datos:
        usuario.nombre = datos["nombre"].strip()
        campos_cambiados.append("nombre")
    if "apellidos" in datos:
        usuario.apellido = datos["apellidos"].strip()
        campos_cambiados.append("apellido")
    if "telefono" in datos:
        usuario.telefono = datos["telefono"]
        campos_cambiados.append("telefono")
    if campos_cambiados:
        usuario.save(update_fields=campos_cambiados)
    return Response(datos_perfil(usuario))


class CorreoRecuperacion(serializers.Serializer):
    correo = serializers.EmailField(max_length=255)


class ConfirmacionRecuperacion(serializers.Serializer):
    token = serializers.CharField(max_length=128, trim_whitespace=False, write_only=True)
    contrasena_nueva = serializers.CharField(max_length=128, trim_whitespace=False, write_only=True)


@extend_schema(request=CorreoRecuperacion, responses={202: None})
@api_view(["POST"])
@permission_classes([AllowAny])
def recuperar(request):
    from datetime import timedelta
    from hashlib import sha256
    from secrets import token_urlsafe

    from django.core.mail import send_mail
    from django.utils import timezone

    from .models import TokenRecuperacion

    solicitud = CorreoRecuperacion(data=request.data)
    solicitud.is_valid(raise_exception=True)
    correo = solicitud.validated_data["correo"].lower()
    usuario = Usuario.objects.filter(correo=correo, activo=True).first()
    if usuario:
        ahora = timezone.now()
        token = token_urlsafe(32)
        TokenRecuperacion.objects.create(
            usuario=usuario, hash_token=sha256(token.encode()).hexdigest(), creado_en=ahora,
            vence_en=ahora + timedelta(minutes=30),
        )
        send_mail(
            "Recuperación de cuenta de SilkRoad",
            f"Tu código para restablecer la contraseña es {token}. Vence en 30 minutos.",
            None, [usuario.correo], fail_silently=True,
        )
    return Response(status=202)


@extend_schema(request=ConfirmacionRecuperacion, responses={204: None})
@api_view(["POST"])
@permission_classes([AllowAny])
@transaction.atomic
def confirmar_recuperacion(request):
    from hashlib import sha256

    from django.utils import timezone
    from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken

    from .models import TokenRecuperacion

    solicitud = ConfirmacionRecuperacion(data=request.data)
    solicitud.is_valid(raise_exception=True)
    datos = solicitud.validated_data
    huella = sha256(datos["token"].encode()).hexdigest()
    usuario_id = TokenRecuperacion.objects.filter(hash_token=huella).values_list("usuario_id", flat=True).first()
    usuario = Usuario.objects.select_for_update().filter(pk=usuario_id, activo=True).first()
    ahora = timezone.now()
    token = TokenRecuperacion.objects.filter(hash_token=huella, usado_en__isnull=True, vence_en__gt=ahora).first()
    if usuario is None or token is None:
        raise ErrorAPI(400, "validacion", "El token de recuperación es inválido o venció.")
    try:
        validate_password(datos["contrasena_nueva"], usuario)
    except ValidationError as error:
        raise serializers.ValidationError({"contrasena_nueva": error.messages}) from error
    usuario.set_password(datos["contrasena_nueva"])
    usuario.save(update_fields=["password"])
    TokenRecuperacion.objects.filter(usuario=usuario, usado_en__isnull=True).update(usado_en=ahora)
    for pendiente in OutstandingToken.objects.filter(user=usuario, expires_at__gt=ahora):
        BlacklistedToken.objects.get_or_create(token=pendiente)
    return Response(status=204)
