"""Modelos del módulo basados en las tablas de schema.sql."""

from django.contrib.postgres.constraints import ExclusionConstraint
from django.contrib.postgres.fields import DateTimeRangeField, RangeOperators
from django.db import models


class HorarioAtencion(models.Model):
    id_horario = models.BigAutoField(primary_key=True)
    dia_semana = models.IntegerField()
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()
    activo = models.BooleanField()

    class Meta:
        db_table = "HORARIO_ATENCION"
        constraints = [
            models.CheckConstraint(condition=models.Q(hora_fin__gt=models.F("hora_inicio"), dia_semana__range=(1, 7)), name="horario_atencion_valores_validos"),
        ]


class BloqueoAgenda(models.Model):
    id_bloqueo = models.BigAutoField(primary_key=True)
    fecha_inicio = models.DateTimeField()
    fecha_fin = models.DateTimeField()
    motivo = models.TextField()
    tipo = models.CharField(max_length=255)
    origen = models.CharField(max_length=255)

    class Meta:
        db_table = "BLOQUEO_AGENDA"
        constraints = [
            models.CheckConstraint(condition=models.Q(fecha_fin__gt=models.F("fecha_inicio")), name="bloqueo_agenda_valores_validos"),
        ]


def rango_cita():
    return models.Func(
        "fecha_inicio",
        "fecha_fin",
        models.Value("[)"),
        function="TSTZRANGE",
        output_field=DateTimeRangeField(),
    )


class Cita(models.Model):
    id_cita = models.BigAutoField(primary_key=True)
    cliente = models.ForeignKey(
        'identidad.Usuario',
        on_delete=models.RESTRICT,
        db_column="id_cliente",
        related_name="cita_cliente",
    )
    especialista = models.ForeignKey(
        'identidad.Usuario',
        on_delete=models.RESTRICT,
        db_column="id_especialista",
        related_name="cita_especialista",
        null=True,
        blank=True,
    )
    servicio = models.ForeignKey(
        'catalogo.Servicio',
        on_delete=models.RESTRICT,
        db_column="id_servicio",
        related_name="cita_servicio",
    )
    fecha_inicio = models.DateTimeField()
    fecha_fin = models.DateTimeField()
    estado = models.CharField(max_length=255)
    fecha_creacion = models.DateTimeField()
    fecha_actualizacion = models.DateTimeField()

    class Meta:
        db_table = "CITA"
        indexes = [
            models.Index(fields=["servicio", "fecha_inicio"], name="cita_servicio_inicio_idx"),
            models.Index(fields=["especialista", "fecha_inicio"], name="cita_especialista_inicio_idx"),
        ]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(fecha_fin__gt=models.F("fecha_inicio")),
                name="cita_fin_posterior",
            ),
            models.CheckConstraint(
                condition=models.Q(estado__in=["confirmada", "cancelada", "completada"]),
                name="cita_estado_valido",
            ),
            ExclusionConstraint(
                name="cita_servicio_sin_solapamiento",
                expressions=[
                    ("servicio", RangeOperators.EQUAL),
                    (rango_cita(), RangeOperators.OVERLAPS),
                ],
                condition=models.Q(estado="confirmada"),
            ),
            ExclusionConstraint(
                name="cita_especialista_sin_solapamiento",
                expressions=[
                    ("especialista", RangeOperators.EQUAL),
                    (rango_cita(), RangeOperators.OVERLAPS),
                ],
                condition=models.Q(estado="confirmada", especialista__isnull=False),
            ),
        ]
