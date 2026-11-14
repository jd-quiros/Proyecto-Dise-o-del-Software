"""Modelos del módulo basados en las tablas de schema.sql."""

from django.db import models


class Notificacion(models.Model):
    id_notificacion = models.BigAutoField(primary_key=True)
    usuario = models.ForeignKey(
        'identidad.Usuario',
        on_delete=models.RESTRICT,
        db_column="id_usuario",
        related_name="notificacion_usuario",
        null=True,
        blank=True,
    )
    tipo = models.CharField(max_length=255)
    canal = models.CharField(max_length=255)
    destinatario = models.CharField(max_length=255)
    estado = models.CharField(max_length=255)
    intentos = models.IntegerField()
    fecha_envio = models.DateTimeField()
    referencia_entidad = models.CharField(max_length=255)

    class Meta:
        db_table = "NOTIFICACION"
