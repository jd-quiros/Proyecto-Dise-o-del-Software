"""Modelos del módulo basados en las tablas de schema.sql."""

from django.db import models


class ConfiguracionHorario(models.Model):
    id = models.BigAutoField(primary_key=True)
    fuente = models.TextField()
    intervalo_minutos = models.IntegerField()
    actualizado_por = models.ForeignKey(
        'identidad.Usuario',
        on_delete=models.RESTRICT,
        db_column="actualizado_por",
        related_name="configuracion_horario_actualizado_por",
    )
    actualizado_en = models.DateTimeField()

    class Meta:
        db_table = "CONFIGURACION_HORARIO"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(intervalo_minutos__in=[5, 10, 15, 20, 30, 60]),
                name="configuracion_intervalo_valido",
            ),
        ]
