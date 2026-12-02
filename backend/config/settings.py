"""
Configuración de Django para SilkRoad Estética.

Los valores sensibles o que cambian entre entornos se leen de variables de entorno
(archivo .env en desarrollo). Ver .env.example. Cumple RNF-20: no hay secretos en el código.

Nota: los nombres en mayúscula de este archivo los exige Django; no son constantes nuestras.
"""

import os
from secrets import token_urlsafe
from datetime import timedelta
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BASE_DIR / ".env")


def leer_booleano(nombre, por_defecto):
    valor = os.environ.get(nombre)
    if valor is None:
        return por_defecto
    return valor.strip().lower() in ("1", "true", "si", "sí", "yes")


def leer_lista(nombre, por_defecto):
    valor = os.environ.get(nombre)
    if valor is None or valor.strip() == "":
        return por_defecto
    resultado = []
    for parte in valor.split(","):
        limpio = parte.strip()
        if limpio != "":
            resultado.append(limpio)
    return resultado


SECRET_KEY = os.environ.get("DJANGO_SECRET_KEY", "solo-para-desarrollo-cambiar")
PAGO_SIMULADO_SECRETO = os.environ.get("PAGO_SIMULADO_SECRETO") or token_urlsafe(48)
DEBUG = leer_booleano("DJANGO_DEBUG", True)
ALLOWED_HOSTS = leer_lista("DJANGO_ALLOWED_HOSTS", ["localhost", "127.0.0.1"])


# Aplicaciones
# Cada app de "apps." corresponde a un componente del C4 nivel 3 (Arquitectura, sección 4).

INSTALLED_APPS = [
    "django.contrib.admin",
    "django.contrib.auth",
    "django.contrib.contenttypes",
    "django.contrib.sessions",
    "django.contrib.messages",
    "django.contrib.staticfiles",
    "django.contrib.postgres",
    # Terceros
    "rest_framework",
    "rest_framework_simplejwt.token_blacklist",
    "drf_spectacular",
    "corsheaders",
    # Módulos del monolito
    "apps.comun",
    "apps.identidad",
    "apps.catalogo",
    "apps.citas",
    "apps.agente",
    "apps.core",
    "apps.pedidos",
    "apps.inventario",
    "apps.pagos",
    "apps.notificaciones",
    "apps.administracion",
    "apps.auditoria",
    "apps.importacion",
]

MIDDLEWARE = [
    "apps.comun.middleware.Correlacion",
    "corsheaders.middleware.CorsMiddleware",
    "django.middleware.security.SecurityMiddleware",
    "django.contrib.sessions.middleware.SessionMiddleware",
    "django.middleware.common.CommonMiddleware",
    "django.middleware.csrf.CsrfViewMiddleware",
    "django.contrib.auth.middleware.AuthenticationMiddleware",
    "django.contrib.messages.middleware.MessageMiddleware",
    "django.middleware.clickjacking.XFrameOptionsMiddleware",
]

ROOT_URLCONF = "config.urls"

TEMPLATES = [
    {
        "BACKEND": "django.template.backends.django.DjangoTemplates",
        "DIRS": [],
        "APP_DIRS": True,
        "OPTIONS": {
            "context_processors": [
                "django.template.context_processors.request",
                "django.contrib.auth.context_processors.auth",
                "django.contrib.messages.context_processors.messages",
            ],
        },
    },
]

WSGI_APPLICATION = "config.wsgi.application"


# Base de datos: PostgreSQL (ADR-002). No se usa SQLite porque la restricción de
# exclusión de citas solo existe en PostgreSQL.

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.postgresql",
        "NAME": os.environ.get("POSTGRES_DB", "silkroad"),
        "USER": os.environ.get("POSTGRES_USER", "silkroad"),
        "PASSWORD": os.environ.get("POSTGRES_PASSWORD", "silkroad"),
        "HOST": os.environ.get("POSTGRES_HOST", "localhost"),
        "PORT": os.environ.get("POSTGRES_PORT", "5432"),
    }
}


# Contraseñas: Argon2id como algoritmo principal (RNF-02).

PASSWORD_HASHERS = [
    "django.contrib.auth.hashers.Argon2PasswordHasher",
    "django.contrib.auth.hashers.PBKDF2PasswordHasher",
]

AUTH_PASSWORD_VALIDATORS = [
    {
        "NAME": "django.contrib.auth.password_validation.UserAttributeSimilarityValidator",
        "OPTIONS": {"user_attributes": ("nombre", "apellido", "correo")},
    },
    {"NAME": "django.contrib.auth.password_validation.MinimumLengthValidator"},
    {"NAME": "django.contrib.auth.password_validation.CommonPasswordValidator"},
    {"NAME": "django.contrib.auth.password_validation.NumericPasswordValidator"},
]


# Idioma y zona horaria: se guarda en UTC y se presenta en hora de Costa Rica (RNF-16).

LANGUAGE_CODE = "es"
TIME_ZONE = "America/Costa_Rica"
USE_I18N = True
USE_TZ = True


STATIC_URL = "static/"
MEDIA_URL = "media/"
MEDIA_ROOT = BASE_DIR / "media"

AUTH_USER_MODEL = "identidad.Usuario"

DEFAULT_AUTO_FIELD = "django.db.models.BigAutoField"


# Django REST Framework

REST_FRAMEWORK = {
    "DEFAULT_AUTHENTICATION_CLASSES": [
        "rest_framework_simplejwt.authentication.JWTAuthentication",
    ],
    "DEFAULT_PERMISSION_CLASSES": [
        "rest_framework.permissions.IsAuthenticated",
    ],
    "DEFAULT_SCHEMA_CLASS": "drf_spectacular.openapi.AutoSchema",
    "EXCEPTION_HANDLER": "apps.comun.api.manejar_excepcion",
    "DEFAULT_THROTTLE_RATES": {
        "asistente": os.environ.get("ASISTENTE_LIMITE", "10/min"),
    },
}

# Agente BeautyAdvisor con IA (apps/agente/asistente.py). Sin llave se usan las reglas.
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
# Lista separada por comas: si un modelo está saturado o retirado se prueba el siguiente.
GEMINI_MODELO = os.environ.get("GEMINI_MODELO", "gemini-3.5-flash-lite,gemini-3.8-flash,gemini-3.1-flash-lite")
GEMINI_TIEMPO_MAXIMO_MS = int(os.environ.get("GEMINI_TIEMPO_MAXIMO_MS", "30000"))
GEMINI_TIEMPO_POR_MODELO_MS = int(os.environ.get("GEMINI_TIEMPO_POR_MODELO_MS", "12000"))

SIMPLE_JWT = {
    "USER_ID_FIELD": "id_usuario",
    "ACCESS_TOKEN_LIFETIME": timedelta(minutes=30),
    "REFRESH_TOKEN_LIFETIME": timedelta(days=7),
    # Sin rotación: cada página renueva el acceso al cargar, y con rotación una navegación
    # rápida (o dos pestañas) dejaba al navegador con un refresco ya invalidado y cerraba la
    # sesión sola. El cierre de sesión sigue invalidando el refresco (lista negra).
    "ROTATE_REFRESH_TOKENS": False,
    "BLACKLIST_AFTER_ROTATION": False,
}

SPECTACULAR_SETTINGS = {
    "TITLE": "SilkRoad Estética API",
    "DESCRIPTION": (
        "API REST de SilkRoad Estética - Etapa 3. "
        "Incluye gestión de citas, comercio electrónico, "
        "BeautyAdvisor, DSL de horarios y procesamiento ETL. "
        "Especificación fuente: docs/api-contract.md"
    ),
    "VERSION": "1.0.0",
    "SERVE_INCLUDE_SCHEMA": False,
}



# Frontend: plantillas Django renderizadas en servidor.
# No se requiere CORS para las páginas y solicitudes
# realizadas desde el mismo origen.

CORS_ALLOWED_ORIGINS = leer_lista("CORS_ALLOWED_ORIGINS", [])


# Correo: en el prototipo se "envía" a la consola (adaptador de notificaciones).

EMAIL_BACKEND = os.environ.get(
    "EMAIL_BACKEND", "django.core.mail.backends.console.EmailBackend"
)
