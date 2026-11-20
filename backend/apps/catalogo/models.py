"""Modelos del módulo basados en las tablas de schema.sql."""

from django.db import models


class CategoriaServicio(models.Model):
    id_categoria_servicio = models.BigAutoField(primary_key=True)
    nombre = models.CharField(max_length=255)
    descripcion = models.TextField()
    estado = models.CharField(max_length=255)

    class Meta:
        db_table = "CATEGORIA_SERVICIO"


class Servicio(models.Model):
    id_servicio = models.BigAutoField(primary_key=True)
    categoria_servicio = models.ForeignKey(
        'catalogo.CategoriaServicio',
        on_delete=models.RESTRICT,
        db_column="id_categoria_servicio",
        related_name="servicio_categoria_servicio",
    )
    nombre = models.CharField(max_length=255)
    descripcion = models.TextField()
    precio = models.DecimalField(max_digits=12, decimal_places=2)
    duracion_minutos = models.IntegerField()
    activo = models.BooleanField()

    class Meta:
        db_table = "SERVICIO"
        constraints = [
            models.CheckConstraint(condition=models.Q(precio__gte=0, duracion_minutos__gt=0), name="servicio_valores_validos"),
        ]


class EspecialistaServicio(models.Model):
    id_especialista_servicio = models.BigAutoField(primary_key=True)
    especialista = models.ForeignKey(
        'identidad.Usuario',
        on_delete=models.RESTRICT,
        db_column="id_especialista",
        related_name="especialista_servicio_especialista",
    )
    servicio = models.ForeignKey(
        'catalogo.Servicio',
        on_delete=models.RESTRICT,
        db_column="id_servicio",
        related_name="especialista_servicio_servicio",
    )

    class Meta:
        db_table = "ESPECIALISTA_SERVICIO"
        constraints = [
            models.UniqueConstraint(
                fields=['especialista', 'servicio'],
                name="uq_especialista_servicio",
            ),
        ]


class CategoriaProducto(models.Model):
    id_categoria_producto = models.BigAutoField(primary_key=True)
    nombre = models.CharField(max_length=255)
    descripcion = models.TextField()
    estado = models.CharField(max_length=255)

    class Meta:
        db_table = "CATEGORIA_PRODUCTO"


class Producto(models.Model):
    id_producto = models.BigAutoField(primary_key=True)
    categoria_producto = models.ForeignKey(
        'catalogo.CategoriaProducto',
        on_delete=models.RESTRICT,
        db_column="id_categoria_producto",
        related_name="producto_categoria_producto",
    )
    nombre = models.CharField(max_length=255)
    descripcion = models.TextField()
    precio = models.DecimalField(max_digits=12, decimal_places=2)
    sku = models.CharField(max_length=255, unique=True)
    estado = models.CharField(max_length=255)
    imagen_url = models.CharField(max_length=255)

    class Meta:
        db_table = "PRODUCTO"
        constraints = [
            models.CheckConstraint(condition=models.Q(precio__gte=0), name="producto_valores_validos"),
        ]
