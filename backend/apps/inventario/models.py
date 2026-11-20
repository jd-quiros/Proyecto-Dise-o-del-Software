"""Modelos del módulo basados en las tablas de schema.sql."""

from django.db import models


class Inventario(models.Model):
    id_inventario = models.BigAutoField(primary_key=True)
    producto = models.OneToOneField(
        'catalogo.Producto',
        on_delete=models.RESTRICT,
        db_column="id_producto",
        related_name="inventario_producto",
    )
    cantidad_disponible = models.IntegerField()
    cantidad_reservada = models.IntegerField()
    stock_minimo = models.IntegerField()
    version = models.IntegerField()
    ultima_actualizacion = models.DateTimeField()

    class Meta:
        db_table = "INVENTARIO"
        constraints = [
            models.CheckConstraint(condition=models.Q(cantidad_disponible__gte=0, cantidad_reservada__gte=0, stock_minimo__gte=0), name="inventario_valores_validos"),
        ]


class MovimientoInventario(models.Model):
    id_movimiento = models.BigAutoField(primary_key=True)
    inventario = models.ForeignKey(
        'inventario.Inventario',
        on_delete=models.RESTRICT,
        db_column="id_inventario",
        related_name="movimiento_inventario_inventario",
    )
    usuario = models.ForeignKey(
        'identidad.Usuario',
        on_delete=models.RESTRICT,
        db_column="id_usuario",
        related_name="movimiento_inventario_usuario",
        null=True,
        blank=True,
    )
    pedido = models.ForeignKey(
        'pedidos.Pedido',
        on_delete=models.RESTRICT,
        db_column="id_pedido",
        related_name="movimiento_inventario_pedido",
        null=True,
        blank=True,
    )
    importacion = models.ForeignKey(
        'importacion.ImportacionProductos',
        on_delete=models.RESTRICT,
        db_column="id_importacion",
        related_name="movimiento_inventario_importacion",
        null=True,
        blank=True,
    )
    tipo = models.CharField(max_length=255)
    cantidad_delta = models.IntegerField()
    motivo = models.TextField()
    fecha = models.DateTimeField()
    clave_operacion = models.CharField(max_length=255, null=True, blank=True, unique=True)

    class Meta:
        db_table = "MOVIMIENTO_INVENTARIO"
        constraints = [
            models.CheckConstraint(
                condition=models.Q(pedido__isnull=True) | models.Q(importacion__isnull=True),
                name="movimiento_un_solo_origen",
            ),
            models.CheckConstraint(
                condition=~models.Q(tipo="importacion") | models.Q(importacion__isnull=False),
                name="movimiento_importacion_con_origen",
            ),
        ]
