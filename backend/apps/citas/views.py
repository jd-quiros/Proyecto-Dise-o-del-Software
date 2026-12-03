from datetime import timedelta

from django.db import IntegrityError, connection, transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from drf_spectacular.utils import OpenApiTypes, extend_schema
from rest_framework import serializers
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.administracion.horario_dsl.programa import ZONA
from apps.catalogo.models import EspecialistaServicio, Servicio
from apps.identidad.models import Usuario
from apps.comun.api import ErrorAPI, EsAdministrador, EsCliente, EsEspecialista, paginar

from .models import Cita, HorarioAtencion
from .services import disponibilidad


class ConsultaFecha(serializers.Serializer):
    fecha = serializers.DateField()


class SolicitudCita(serializers.Serializer):
    servicio_id = serializers.IntegerField(min_value=1)
    inicio = serializers.DateTimeField(default_timezone=ZONA)


def datos_cita(cita):
    return {
        "id": cita.pk,
        "servicio": {"id": cita.servicio_id, "nombre": cita.servicio.nombre},
        "inicio": cita.fecha_inicio.astimezone(ZONA),
        "fin": cita.fecha_fin.astimezone(ZONA),
        "estado": cita.estado, "especialista": cita.especialista_id,
    }


@extend_schema(parameters=[ConsultaFecha], responses={200: OpenApiTypes.OBJECT})
@api_view(["GET"])
@permission_classes([AllowAny])
def consultar_disponibilidad(request, servicio_id):
    consulta = ConsultaFecha(data=request.query_params)
    consulta.is_valid(raise_exception=True)
    servicio = get_object_or_404(Servicio, pk=servicio_id, activo=True)
    return Response(disponibilidad(servicio, consulta.validated_data["fecha"]))


def error_solapamiento(error):
    if getattr(getattr(error.__cause__, "diag", None), "constraint_name", None) not in {
        "cita_servicio_sin_solapamiento", "cita_especialista_sin_solapamiento",
    }:
        raise error
    raise ErrorAPI(409, "horario_ocupado", "El horario seleccionado ya no está disponible.") from error


def registrar_cita(cliente, servicio_id, inicio, cita_id=None):
    try:
        with transaction.atomic():
            with connection.cursor() as cursor:
                cursor.execute('LOCK TABLE "CONFIGURACION_HORARIO" IN SHARE MODE')
            servicio = get_object_or_404(Servicio.objects.select_for_update(), pk=servicio_id, activo=True)
            ahora = timezone.now()
            if cita_id is not None:
                cita = get_object_or_404(Cita.objects.select_for_update(), pk=cita_id)
                verificar_cita_cliente(cita, cliente, ahora)
            else:
                cita = None
            if inicio < ahora:
                raise ErrorAPI(400, "validacion", "El horario solicitado ya pasó.")
            opciones = disponibilidad(servicio, inicio.date(), ahora, excluir_cita=cita_id)
            bloque = next((b for b in opciones["bloques"] if b["inicio"] == inicio), None)
            if bloque is None:
                fin = inicio + timedelta(minutes=servicio.duracion_minutos)
                cabe = inicio.date() == fin.date() and HorarioAtencion.objects.filter(
                    dia_semana=inicio.isoweekday(), activo=True,
                    hora_inicio__lte=inicio.time(), hora_fin__gte=fin.time(),
                ).exists()
                if not cabe:
                    raise ErrorAPI(400, "validacion", "El servicio está fuera de horario.")
                raise ErrorAPI(409, "horario_ocupado", "El horario seleccionado no está disponible.")
            if cita is None:
                cita = Cita.objects.create(
                    cliente=cliente, servicio=servicio, fecha_inicio=inicio, fecha_fin=bloque["fin"],
                    estado="confirmada", fecha_creacion=ahora, fecha_actualizacion=ahora,
                )
            else:
                cita.fecha_inicio = inicio
                cita.fecha_fin = bloque["fin"]
                cita.fecha_actualizacion = ahora
                cita.save(update_fields=["fecha_inicio", "fecha_fin", "fecha_actualizacion"])
            return cita
    except IntegrityError as error:
        error_solapamiento(error)


@extend_schema(request=SolicitudCita, responses={201: OpenApiTypes.OBJECT})
@api_view(["POST"])
@permission_classes([EsCliente])
def reservar(request):
    solicitud = SolicitudCita(data=request.data)
    solicitud.is_valid(raise_exception=True)
    cita = registrar_cita(request.user, **solicitud.validated_data)
    return Response(datos_cita(cita), status=201)


@extend_schema(responses={200: OpenApiTypes.OBJECT})
@api_view(["GET"])
@permission_classes([EsCliente])
def citas_propias(request):
    citas = Cita.objects.filter(cliente=request.user).select_related("servicio").order_by("-fecha_inicio", "-pk")
    estado = request.query_params.get("estado")
    if estado:
        citas = citas.filter(estado=estado)
    return paginar(request, citas, datos_cita)


def verificar_cita_cliente(cita, usuario, ahora):
    if cita.cliente_id != usuario.pk:
        raise ErrorAPI(403, "sin_permiso", "La cita pertenece a otro cliente.")
    if cita.estado != "confirmada":
        raise ErrorAPI(409, "transicion_invalida", "Solo se pueden modificar citas confirmadas.")
    if cita.fecha_inicio - ahora < timedelta(hours=24):
        raise ErrorAPI(409, "fuera_de_plazo", "Debe modificar con al menos 24 horas de anticipación.")


@extend_schema(request=None, responses={200: OpenApiTypes.OBJECT})
@api_view(["POST"])
@permission_classes([EsCliente])
@transaction.atomic
def cancelar(request, cita_id):
    cita = get_object_or_404(Cita.objects.select_for_update(), pk=cita_id)
    ahora = timezone.now()
    verificar_cita_cliente(cita, request.user, ahora)
    cita.estado = "cancelada"
    cita.fecha_actualizacion = ahora
    cita.save(update_fields=["estado", "fecha_actualizacion"])
    return Response(datos_cita(cita))


class Inicio(serializers.Serializer):
    inicio = serializers.DateTimeField(default_timezone=ZONA)


class CitaManual(SolicitudCita):
    cliente_id = serializers.IntegerField(min_value=1)


class Asignacion(serializers.Serializer):
    especialista_id = serializers.IntegerField(min_value=1, allow_null=True)


class Motivo(serializers.Serializer):
    motivo = serializers.CharField(max_length=1000)


def validar(serializer, datos):
    solicitud = serializer(data=datos)
    solicitud.is_valid(raise_exception=True)
    return solicitud.validated_data


@extend_schema(request=Inicio, responses={200: OpenApiTypes.OBJECT})
@api_view(["POST"])
@permission_classes([EsCliente])
def reprogramar(request, cita_id):
    cita = get_object_or_404(Cita, pk=cita_id)
    verificar_cita_cliente(cita, request.user, timezone.now())
    inicio = validar(Inicio, request.data)["inicio"]
    return Response(datos_cita(registrar_cita(request.user, cita.servicio_id, inicio, cita_id)))


def filtrar_agenda(request, citas):
    fecha = request.query_params.get("fecha")
    servicio = request.query_params.get("servicio")
    if fecha:
        citas = citas.filter(fecha_inicio__date=serializers.DateField().run_validation(fecha))
    if servicio:
        citas = citas.filter(servicio_id=serializers.IntegerField(min_value=1).run_validation(servicio))
    return paginar(request, citas.select_related("servicio").order_by("fecha_inicio", "pk"), datos_cita)


@extend_schema(request=CitaManual, responses={201: OpenApiTypes.OBJECT}, methods=["POST"])
@extend_schema(responses={200: OpenApiTypes.OBJECT}, methods=["GET"])
@api_view(["GET", "POST"])
@permission_classes([EsAdministrador])
def citas_admin(request):
    if request.method == "GET":
        return filtrar_agenda(request, Cita.objects.all())
    datos = validar(CitaManual, request.data)
    cliente = get_object_or_404(Usuario, pk=datos.pop("cliente_id"), activo=True, rol__nombre="cliente")
    return Response(datos_cita(registrar_cita(cliente, **datos)), status=201)


@extend_schema(request=Asignacion, responses={200: OpenApiTypes.OBJECT})
@api_view(["PATCH"])
@permission_classes([EsAdministrador])
def asignar(request, cita_id):
    especialista_id = validar(Asignacion, request.data)["especialista_id"]
    try:
        with transaction.atomic():
            cita = get_object_or_404(Cita.objects.select_for_update(), pk=cita_id)
            if cita.estado != "confirmada":
                raise ErrorAPI(409, "transicion_invalida", "Solo se asignan citas confirmadas.")
            if especialista_id is not None and not EspecialistaServicio.objects.filter(
                especialista_id=especialista_id, servicio_id=cita.servicio_id,
                especialista__rol__nombre="especialista", especialista__activo=True,
            ).exists():
                raise ErrorAPI(400, "validacion", "El especialista no está habilitado para este servicio.")
            cita.especialista_id = especialista_id
            cita.fecha_actualizacion = timezone.now()
            cita.save(update_fields=["especialista", "fecha_actualizacion"])
    except IntegrityError as error:
        error_solapamiento(error)
    return Response(datos_cita(cita))


@transaction.atomic
def cambiar_estado(usuario, cita_id, estado, motivo="", propia=False):
    from apps.auditoria.models import Auditoria

    cita = get_object_or_404(Cita.objects.select_for_update(), pk=cita_id)
    if propia and cita.especialista_id != usuario.pk:
        raise ErrorAPI(403, "sin_permiso", "La cita está asignada a otro especialista.")
    if cita.estado != "confirmada":
        raise ErrorAPI(409, "transicion_invalida", "La cita no admite ese cambio.")
    ahora = timezone.now()
    # Una cita no puede quedar atendida antes de que empiece (RF-12).
    if estado == "completada" and cita.fecha_inicio > ahora:
        raise ErrorAPI(409, "cita_futura", "La cita todavía no empieza; se puede marcar como atendida desde su hora de inicio.")
    Auditoria.objects.create(
        usuario=usuario, entidad="cita", accion=estado, identificador_registro=str(cita.pk),
        datos_anteriores=cita.estado, datos_nuevos=motivo or estado, fecha=ahora,
    )
    cita.estado = estado
    cita.fecha_actualizacion = ahora
    cita.save(update_fields=["estado", "fecha_actualizacion"])
    return Response(datos_cita(cita))


@extend_schema(request=Motivo, responses={200: OpenApiTypes.OBJECT})
@api_view(["POST"])
@permission_classes([EsAdministrador])
def cancelar_admin(request, cita_id):
    return cambiar_estado(request.user, cita_id, "cancelada", validar(Motivo, request.data)["motivo"])


@extend_schema(request=None, responses={200: OpenApiTypes.OBJECT})
@api_view(["POST"])
@permission_classes([EsAdministrador])
def completar_admin(request, cita_id):
    return cambiar_estado(request.user, cita_id, "completada")


@extend_schema(parameters=[ConsultaFecha], responses={200: OpenApiTypes.OBJECT})
@api_view(["GET"])
@permission_classes([EsEspecialista])
def agenda_especialista(request):
    return filtrar_agenda(request, Cita.objects.filter(especialista=request.user))


@extend_schema(request=None, responses={200: OpenApiTypes.OBJECT})
@api_view(["POST"])
@permission_classes([EsEspecialista])
def atender(request, cita_id):
    return cambiar_estado(request.user, cita_id, "completada", propia=True)
