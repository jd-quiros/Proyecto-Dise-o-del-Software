"""
Persistencia de identidad basada en las tablas de schema.sql.
Las migraciones son la fuente de verdad del esquema de Django.
"""

from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.db import models
from django.utils import timezone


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


class GestorUsuarios(BaseUserManager):
    use_in_migrations = True

    def create_user(self, correo, password=None, **campos):
        if not correo:
            raise ValueError("El correo es obligatorio.")
        if "rol" not in campos and "rol_id" not in campos:
            campos["rol"] = Rol.objects.get_or_create(nombre="cliente")[0]
        usuario = self.model(correo=self.normalize_email(correo).lower(), **campos)
        usuario.set_password(password)
        usuario.save(using=self._db)
        return usuario

    def create_superuser(self, correo, password=None, **campos):
        campos["rol"] = Rol.objects.get_or_create(nombre="administrador")[0]
        return self.create_user(correo, password, **campos)


class Usuario(AbstractBaseUser):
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
    password = models.CharField(max_length=255, db_column="password_hash")
    telefono = models.CharField(max_length=255)
    activo = models.BooleanField(default=True)
    fecha_registro = models.DateTimeField(default=timezone.now)

    objects = GestorUsuarios()
    USERNAME_FIELD = "correo"
    EMAIL_FIELD = "correo"
    REQUIRED_FIELDS = ["nombre", "apellido", "telefono"]

    @property
    def is_active(self):
        return self.activo

    @property
    def is_staff(self):
        return self.activo and self.rol.nombre == "administrador"

    def has_perm(self, perm, obj=None):
        return self.is_staff

    def has_module_perms(self, app_label):
        return self.is_staff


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
