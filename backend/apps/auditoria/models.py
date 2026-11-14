"""Modelos del módulo basados en las tablas de schema.sql."""

from django.db import models


class Auditoria(models.Model):
    id_auditoria = models.BigAutoField(primary_key=True)
    usuario = models.ForeignKey(
        'identidad.Usuario',
        on_delete=models.RESTRICT,
        db_column="id_usuario",
        related_name="auditoria_usuario",
        null=True,
        blank=True,
    )
    entidad = models.CharField(max_length=255)
    accion = models.CharField(max_length=255)
    identificador_registro = models.CharField(max_length=255)
    datos_anteriores = models.TextField()
    datos_nuevos = models.TextField()
    fecha = models.DateTimeField()

    class Meta:
        db_table = "AUDITORIA"
