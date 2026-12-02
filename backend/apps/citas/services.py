from datetime import datetime, time, timedelta

from django.utils import timezone

from apps.administracion.horario_dsl.programa import ZONA
from apps.administracion.models import ConfiguracionHorario
from apps.citas.models import BloqueoAgenda, Cita, HorarioAtencion


def se_traslapan(inicio, fin, rangos):
    return any(inicio < hasta and desde < fin for desde, hasta in rangos)


def bloques_libres(fecha, franjas, ocupados, duracion, intervalo, ahora):
    bloques = []
    for abre, cierra in franjas:
        inicio = datetime.combine(fecha, abre, ZONA)
        cierre = datetime.combine(fecha, cierra, ZONA)
        while inicio + duracion <= cierre:
            fin = inicio + duracion
            if inicio >= ahora and not se_traslapan(inicio, fin, ocupados):
                bloques.append({"inicio": inicio, "fin": fin})
            inicio += intervalo
    return bloques


def disponibilidad(servicio, fecha, ahora=None, excluir_cita=None):
    ahora = ahora or timezone.now()
    desde = datetime.combine(fecha, time.min, ZONA)
    hasta = desde + timedelta(days=1)
    franjas = list(HorarioAtencion.objects.filter(
        dia_semana=fecha.isoweekday(), activo=True
    ).order_by("hora_inicio").values_list("hora_inicio", "hora_fin"))
    respuesta = {
        "servicio_id": servicio.pk, "fecha": fecha,
        "duracion_minutos": servicio.duracion_minutos, "bloques": [],
    }
    if not franjas:
        return {**respuesta, "motivo": "cerrado"}
    bloqueos = BloqueoAgenda.objects.filter(fecha_inicio__lt=hasta, fecha_fin__gt=desde)
    if bloqueos.filter(tipo__iexact="feriado").exists():
        return {**respuesta, "motivo": "feriado"}
    ocupados = list(bloqueos.values_list("fecha_inicio", "fecha_fin"))
    ocupados.extend(Cita.objects.filter(
        servicio=servicio, estado="confirmada", fecha_inicio__lt=hasta, fecha_fin__gt=desde,
    ).exclude(pk=excluir_cita).values_list("fecha_inicio", "fecha_fin"))
    intervalo = ConfiguracionHorario.objects.order_by("-actualizado_en", "-pk").values_list(
        "intervalo_minutos", flat=True
    ).first() or 15
    respuesta["bloques"] = bloques_libres(
        fecha, franjas, ocupados, timedelta(minutes=servicio.duracion_minutos),
        timedelta(minutes=intervalo), ahora,
    )
    return respuesta
