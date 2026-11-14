"""
Persistencia de identidad basada en las tablas de schema.sql.
Las migraciones son la fuente de verdad del esquema de Django.
"""

from django.db import models


class Rol(models.Model):
    id_rol = models.BigAutoField(primary_key=True)
    nombre = models.CharField(max_length=255, unique=True)
    descripcion = models.TextField()

    class Meta:
        db_table = "ROL"
        verbose_name = "rol"
        verbose_name_plural = "roles"

    def __str__(self):
        return self.nombre


class Usuario(models.Model):
    id_usuario = models.BigAutoField(primary_key=True)
    rol = models.ForeignKey(
        Rol,
        on_delete=models.RESTRICT,
        db_column="id_rol",
        related_name="usuarios",
    )
    nombre = models.CharField(max_length=255)
    apellido = models.CharField(max_length=255)
    correo = models.EmailField(max_length=255, unique=True)
    password_hash = models.CharField(max_length=255)
    telefono = models.CharField(max_length=255)
    activo = models.BooleanField()
    fecha_registro = models.DateTimeField()

    class Meta:
        db_table = "USUARIO"

    def __str__(self):
        return f"{self.nombre} {self.apellido}"


class TokenRecuperacion(models.Model):
    id_token = models.BigAutoField(primary_key=True)
    usuario = models.ForeignKey(
        Usuario,
        on_delete=models.RESTRICT,
        db_column="id_usuario",
        related_name="tokens_recuperacion",
    )
    hash_token = models.CharField(max_length=255, unique=True)
    vence_en = models.DateTimeField()
    usado_en = models.DateTimeField(null=True, blank=True)
    creado_en = models.DateTimeField()

    class Meta:
        db_table = "TOKEN_RECUPERACION"
        verbose_name = "token de recuperación"
        verbose_name_plural = "tokens de recuperación"

    def __str__(self):
        return f"Token {self.pk} del usuario {self.usuario_id}"
