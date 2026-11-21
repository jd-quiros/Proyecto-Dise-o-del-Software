"""Modelos del módulo basados en las tablas de schema.sql."""

from django.db import models


class Carrito(models.Model):
    id_carrito = models.BigAutoField(primary_key=True)
    usuario = models.ForeignKey(
        'identidad.Usuario',
        on_delete=models.RESTRICT,
        db_column="id_usuario",
        related_name="carrito_usuario",
    )
    estado = models.CharField(max_length=255)
    fecha_creacion = models.DateTimeField()
    fecha_actualizacion = models.DateTimeField()

    class Meta:
        db_table = "CARRITO"
        constraints = [
            models.UniqueConstraint(fields=["usuario"], condition=models.Q(estado="activo"), name="uq_carrito_activo_usuario"),
        ]


class Direccion(models.Model):
    id_direccion = models.BigAutoField(primary_key=True)
    usuario = models.ForeignKey(
        'identidad.Usuario',
        on_delete=models.RESTRICT,
        db_column="id_usuario",
        related_name="direccion_usuario",
    )
    provincia = models.CharField(max_length=255)
    canton = models.CharField(max_length=255)
    distrito = models.CharField(max_length=255)
    detalle = models.TextField()
    es_principal = models.BooleanField()
    telefono = models.CharField(max_length=20, blank=True, default="")
    estado = models.CharField(max_length=255)

    class Meta:
        db_table = "DIRECCION"
        constraints = [
            models.UniqueConstraint(fields=["usuario"], condition=models.Q(es_principal=True, estado__in=["activo", "activa"]), name="uq_direccion_principal_usuario"),
        ]


class Pedido(models.Model):
    id_pedido = models.BigAutoField(primary_key=True)
    usuario = models.ForeignKey(
        'identidad.Usuario',
        on_delete=models.RESTRICT,
        db_column="id_usuario",
        related_name="pedido_usuario",
    )
    direccion = models.ForeignKey(
        'pedidos.Direccion',
        on_delete=models.RESTRICT,
        db_column="id_direccion",
        related_name="pedido_direccion",
    )
    fecha_pedido = models.DateTimeField()
    estado = models.CharField(max_length=255)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)
    impuestos = models.DecimalField(max_digits=12, decimal_places=2)
    costo_envio = models.DecimalField(max_digits=12, decimal_places=2)
    total = models.DecimalField(max_digits=12, decimal_places=2)
    metodo_pago = models.CharField(max_length=255)
    direccion_snapshot = models.TextField()
    clave_idempotencia = models.CharField(max_length=255, unique=True)
    fecha_actualizacion = models.DateTimeField()

    class Meta:
        db_table = "PEDIDO"
        indexes = [
            models.Index(fields=["usuario", "fecha_pedido"], name="pedido_usuario_fecha_idx"),
        ]
        constraints = [
            models.CheckConstraint(condition=models.Q(subtotal__gte=0, impuestos__gte=0, costo_envio__gte=0, total__gte=0), name="pedido_valores_validos"),
            models.CheckConstraint(
                condition=models.Q(estado__in=[
                    "pendiente_pago", "pagado", "en_preparacion", "enviado", "entregado", "cancelado",
                ]),
                name="pedido_estado_valido",
            ),
        ]


class DetallePedido(models.Model):
    id_detalle_pedido = models.BigAutoField(primary_key=True)
    pedido = models.ForeignKey(
        'pedidos.Pedido',
        on_delete=models.RESTRICT,
        db_column="id_pedido",
        related_name="detalle_pedido_pedido",
    )
    producto = models.ForeignKey(
        'catalogo.Producto',
        on_delete=models.RESTRICT,
        db_column="id_producto",
        related_name="detalle_pedido_producto",
    )
    cantidad = models.IntegerField()
    precio_unitario = models.DecimalField(max_digits=12, decimal_places=2)
    subtotal = models.DecimalField(max_digits=12, decimal_places=2)
    cantidad_reservada = models.IntegerField()
    estado_reserva = models.CharField(max_length=255)
    reserva_vence_en = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "DETALLE_PEDIDO"
        constraints = [
            models.CheckConstraint(condition=models.Q(cantidad__gt=0, precio_unitario__gte=0, subtotal__gte=0, cantidad_reservada__gte=0), name="detalle_pedido_valores_validos"),
        ]


class HistorialEstadoPedido(models.Model):
    id_historial = models.BigAutoField(primary_key=True)
    pedido = models.ForeignKey(
        'pedidos.Pedido',
        on_delete=models.RESTRICT,
        db_column="id_pedido",
        related_name="historial_estado_pedido_pedido",
    )
    actor = models.ForeignKey(
        'identidad.Usuario',
        on_delete=models.RESTRICT,
        db_column="id_actor",
        related_name="historial_estado_pedido_actor",
        null=True,
        blank=True,
    )
    estado_anterior = models.CharField(max_length=255)
    estado_nuevo = models.CharField(max_length=255)
    fecha = models.DateTimeField()
    motivo = models.TextField()

    class Meta:
        db_table = "HISTORIAL_ESTADO_PEDIDO"


class DetalleCarrito(models.Model):
    id_detalle_carrito = models.BigAutoField(primary_key=True)
    carrito = models.ForeignKey(
        'pedidos.Carrito',
        on_delete=models.RESTRICT,
        db_column="id_carrito",
        related_name="detalle_carrito_carrito",
    )
    producto = models.ForeignKey(
        'catalogo.Producto',
        on_delete=models.RESTRICT,
        db_column="id_producto",
        related_name="detalle_carrito_producto",
    )
    cantidad = models.IntegerField()
    precio_unitario = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        db_table = "DETALLE_CARRITO"
        constraints = [
            models.CheckConstraint(condition=models.Q(cantidad__gt=0, precio_unitario__gte=0), name="detalle_carrito_valores_validos"),
            models.UniqueConstraint(
                fields=['carrito', 'producto'],
                name="uq_detalle_carrito",
            ),
        ]
