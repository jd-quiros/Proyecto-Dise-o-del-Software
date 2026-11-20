from django.db import connection, transaction
from django.utils import timezone

from apps.auditoria.models import Auditoria
from apps.citas.models import BloqueoAgenda, Cita, HorarioAtencion
from apps.citas.services import se_traslapan

from .horario_dsl.programa import DIAS, ZONA, analizar, compilar
from .models import ConfiguracionHorario


def reglas(programa):
    horarios, feriados, bloqueos, intervalo, _ = programa
    return {
        "horarios": [
            {"dia": DIAS[dia - 1], "inicio": inicio.isoformat(timespec="minutes"),
             "fin": fin.isoformat(timespec="minutes")}
            for dia, franjas in sorted(horarios.items()) for inicio, fin in franjas
        ],
        "feriados": [
            {"fecha": f.inicio, "hasta": f.fin, "motivo": f.motivo} for f in feriados
        ],
        "bloqueos": [
            {"fecha": b.fecha, "inicio": b.franja[0] if b.franja else None,
             "fin": b.franja[1] if b.franja else None, "motivo": b.motivo} for b in bloqueos
        ],
        "intervalo": intervalo,
    }


def vigente():
    return ConfiguracionHorario.objects.select_related("actualizado_por").order_by("-actualizado_en", "-pk").first()


def datos_configuracion(configuracion, programa=None):
    if configuracion is None:
        return {"fuente": "", "reglas": None, "actualizado_en": None, "actualizado_por": None}
    if programa is None:
        programa, _ = analizar(configuracion.fuente)
    return {
        "fuente": configuracion.fuente, "reglas": reglas(programa) if programa else None,
        "actualizado_en": configuracion.actualizado_en.astimezone(ZONA),
        "actualizado_por": configuracion.actualizado_por.correo,
    }


@transaction.atomic
def aplicar(fuente, programa, usuario, ahora):
    # La tabla se bloquea incluso para la primera versión, cuando aún no hay filas.
    with connection.cursor() as cursor:
        cursor.execute('LOCK TABLE "CONFIGURACION_HORARIO" IN SHARE ROW EXCLUSIVE MODE')
    anterior = vigente()
    hoy = ahora.astimezone(ZONA).date()
    franjas, cierres, intervalo = compilar(programa, hoy)
    HorarioAtencion.objects.all().delete()
    HorarioAtencion.objects.bulk_create(HorarioAtencion(**franja) for franja in franjas)
    BloqueoAgenda.objects.filter(origen__iexact="dsl", fecha_fin__gt=ahora).delete()
    BloqueoAgenda.objects.bulk_create(
        BloqueoAgenda(**cierre) for cierre in cierres if cierre["fecha_fin"] > ahora
    )
    configuracion = ConfiguracionHorario.objects.create(
        fuente=fuente, intervalo_minutos=intervalo, actualizado_por=usuario, actualizado_en=ahora,
    )
    Auditoria.objects.create(
        usuario=usuario, entidad="configuracion_horario", accion="aplicar",
        identificador_registro=str(configuracion.pk), fecha=ahora,
        datos_anteriores=anterior.fuente if anterior else "", datos_nuevos=fuente,
    )
    ocupados = list(BloqueoAgenda.objects.filter(fecha_fin__gt=ahora).values_list("fecha_inicio", "fecha_fin"))
    afectadas = []
    for cita in Cita.objects.filter(estado="confirmada", fecha_inicio__gte=ahora):
        inicio = cita.fecha_inicio.astimezone(ZONA)
        fin = cita.fecha_fin.astimezone(ZONA)
        cabe = inicio.date() == fin.date() and any(
            abre <= inicio.time() and fin.time() <= cierra
            for abre, cierra in programa[0].get(inicio.isoweekday(), ())
        )
        if not cabe or se_traslapan(inicio, fin, ocupados):
            afectadas.append(cita.pk)
    return {**datos_configuracion(configuracion, programa), "citas_afectadas": afectadas}
