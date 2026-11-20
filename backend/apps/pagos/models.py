"""Modelos del módulo basados en las tablas de schema.sql."""

from django.db import models


class Pago(models.Model):
    id_pago = models.BigAutoField(primary_key=True)
    pedido = models.ForeignKey(
        'pedidos.Pedido',
        on_delete=models.RESTRICT,
        db_column="id_pedido",
        related_name="pago_pedido",
    )
    metodo = models.CharField(max_length=255)
    proveedor = models.CharField(max_length=255)
    referencia_externa = models.CharField(max_length=255, null=True, blank=True)
    monto = models.DecimalField(max_digits=12, decimal_places=2)
    estado = models.CharField(max_length=255)
    fecha_pago = models.DateTimeField()
    datos_respuesta = models.TextField()

    class Meta:
        db_table = "PAGO"
        constraints = [
            models.CheckConstraint(condition=models.Q(monto__gte=0), name="pago_valores_validos"),
            models.CheckConstraint(
                condition=models.Q(estado__in=["pendiente", "aprobado", "rechazado", "expirado"]),
                name="pago_estado_valido",
            ),
            models.UniqueConstraint(
                fields=['proveedor', 'referencia_externa'],
                name="uq_pago",
            ),
        ]


class EventoPago(models.Model):
    id_evento = models.BigAutoField(primary_key=True)
    pago = models.ForeignKey(
        'pagos.Pago',
        on_delete=models.RESTRICT,
        db_column="id_pago",
        related_name="evento_pago_pago",
        null=True,
        blank=True,
    )
    proveedor = models.CharField(max_length=255)
    id_evento_externo = models.CharField(max_length=255)
    tipo = models.CharField(max_length=255)
    procesado_en = models.DateTimeField(null=True, blank=True)
    resultado = models.TextField()

    class Meta:
        db_table = "EVENTO_PAGO"
        constraints = [
            models.UniqueConstraint(
                fields=['proveedor', 'id_evento_externo'],
                name="uq_evento_pago",
            ),
        ]
