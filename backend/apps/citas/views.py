from datetime import timedelta

from django.db import IntegrityError, connection, transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import serializers
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.response import Response

from apps.administracion.horario_dsl.programa import ZONA
from apps.catalogo.models import Servicio
from apps.comun.api import ErrorAPI, EsCliente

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


@api_view(["GET"])
@permission_classes([AllowAny])
def consultar_disponibilidad(request, servicio_id):
    consulta = ConsultaFecha(data=request.query_params)
    consulta.is_valid(raise_exception=True)
    servicio = get_object_or_404(Servicio, pk=servicio_id, activo=True)
    return Response(disponibilidad(servicio, consulta.validated_data["fecha"]))


@api_view(["POST"])
@permission_classes([EsCliente])
def reservar(request):
    solicitud = SolicitudCita(data=request.data)
    solicitud.is_valid(raise_exception=True)
    inicio = solicitud.validated_data["inicio"]
    try:
        with transaction.atomic():
            with connection.cursor() as cursor:
                cursor.execute('LOCK TABLE "CONFIGURACION_HORARIO" IN SHARE MODE')
            servicio = get_object_or_404(
                Servicio.objects.select_for_update(),
                pk=solicitud.validated_data["servicio_id"],
                activo=True,
            )
            ahora = timezone.now()
            if inicio < ahora:
                raise ErrorAPI(400, "validacion", "El horario solicitado ya pasó.")
            opciones = disponibilidad(servicio, inicio.date(), ahora)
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
            cita = Cita.objects.create(
                cliente=request.user, servicio=servicio, fecha_inicio=inicio, fecha_fin=bloque["fin"],
                estado="confirmada", fecha_creacion=ahora, fecha_actualizacion=ahora,
            )
    except IntegrityError as error:
        if getattr(getattr(error.__cause__, "diag", None), "constraint_name", None) not in {
            "cita_servicio_sin_solapamiento", "cita_especialista_sin_solapamiento",
        }:
            raise
        raise ErrorAPI(409, "horario_ocupado", "El horario seleccionado ya no está disponible.") from error
    return Response(datos_cita(cita), status=201)


@api_view(["GET"])
@permission_classes([EsCliente])
def citas_propias(request):
    citas = Cita.objects.filter(cliente=request.user).select_related("servicio").order_by("-fecha_inicio", "-pk")
    estado = request.query_params.get("estado")
    if estado:
        citas = citas.filter(estado=estado)
    consulta = serializers.IntegerField(min_value=1, default=1)
    pagina = consulta.run_validation(request.query_params.get("pagina", serializers.empty))
    total = citas.count()
    inicio = (pagina - 1) * 20
    return Response({
        "total": total, "pagina": pagina, "paginas": (total + 19) // 20,
        "resultados": [datos_cita(cita) for cita in citas[inicio:inicio + 20]],
    })


@api_view(["POST"])
@permission_classes([EsCliente])
@transaction.atomic
def cancelar(request, cita_id):
    cita = get_object_or_404(Cita.objects.select_for_update(), pk=cita_id)
    if cita.cliente_id != request.user.pk:
        raise ErrorAPI(403, "sin_permiso", "La cita pertenece a otro cliente.")
    if cita.estado != "confirmada":
        raise ErrorAPI(409, "transicion_invalida", "Solo se pueden cancelar citas confirmadas.")
    ahora = timezone.now()
    if cita.fecha_inicio - ahora < timedelta(hours=24):
        raise ErrorAPI(409, "fuera_de_plazo", "Debe cancelar con al menos 24 horas de anticipación.")
    cita.estado = "cancelada"
    cita.fecha_actualizacion = ahora
    cita.save(update_fields=["estado", "fecha_actualizacion"])
    return Response(datos_cita(cita))
