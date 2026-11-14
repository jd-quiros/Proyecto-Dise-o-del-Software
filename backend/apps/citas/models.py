"""Modelos del módulo basados en las tablas de schema.sql."""

from django.db import models


class HorarioAtencion(models.Model):
    id_horario = models.BigAutoField(primary_key=True)
    dia_semana = models.IntegerField()
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()
    activo = models.BooleanField()

    class Meta:
        db_table = "HORARIO_ATENCION"


class BloqueoAgenda(models.Model):
    id_bloqueo = models.BigAutoField(primary_key=True)
    fecha_inicio = models.DateTimeField()
    fecha_fin = models.DateTimeField()
    motivo = models.TextField()
    tipo = models.CharField(max_length=255)
    origen = models.CharField(max_length=255)

    class Meta:
        db_table = "BLOQUEO_AGENDA"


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
