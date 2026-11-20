"""Modelos del módulo basados en las tablas de schema.sql."""

from django.db import models


class ImportacionProductos(models.Model):
    id_importacion = models.BigAutoField(primary_key=True)
    usuario = models.ForeignKey(
        'identidad.Usuario',
        on_delete=models.RESTRICT,
        db_column="id_usuario",
        related_name="importacion_productos_usuario",
    )
    nombre_archivo = models.CharField(max_length=255)
    archivo_referencia = models.CharField(max_length=255)
    hash_archivo = models.CharField(max_length=255, unique=True)
    total_registros = models.IntegerField()
    registros_validos = models.IntegerField()
    registros_con_error = models.IntegerField()
    registros_duplicados = models.IntegerField()
    estado = models.CharField(max_length=255)
    fecha_inicio = models.DateTimeField()
    fecha_fin = models.DateTimeField()

    class Meta:
        db_table = "IMPORTACION_PRODUCTOS"


class DetalleImportacion(models.Model):
    id_detalle_importacion = models.BigAutoField(primary_key=True)
    importacion = models.ForeignKey(
        'importacion.ImportacionProductos',
        on_delete=models.RESTRICT,
        db_column="id_importacion",
        related_name="detalle_importacion_importacion",
    )
    numero_fila = models.IntegerField()
    datos_originales = models.TextField()
    datos_procesados = models.TextField()
    mensaje_error = models.TextField()
    estado = models.CharField(max_length=255)

    class Meta:
        db_table = "DETALLE_IMPORTACION"


class ErrorImportacion(models.Model):
    detalle = models.ForeignKey(DetalleImportacion, on_delete=models.CASCADE, related_name="errores")
    campo = models.CharField(max_length=255)
    mensaje = models.TextField()

    class Meta:
        db_table = "ERROR_IMPORTACION"
