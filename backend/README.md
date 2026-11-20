# Backend - SilkRoad Estética

API REST en Django 5.2 + Django REST Framework, sobre PostgreSQL 16.
Especificación de la API: `docs/api-contract.md`. Especificación del DSL: `docs/dsl.md`.

## Requisitos

- Python 3.10 o superior
- Docker (para la base de datos) o PostgreSQL 16 instalado localmente

## Levantar el entorno (primera vez)

Desde la raíz del repositorio:

```bash
# 1. Base de datos
docker compose up -d

# 2. Entorno virtual y dependencias
cd backend
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 3. Variables de entorno
# Configurar variables POSTGRES_* si se difiere de docker-compose.yml.

# 4. Tablas y usuario administrador
python manage.py migrate
python manage.py createsuperuser
# Opcional: cargar servicios, productos, agenda, citas y un pedido de demostración.
python manage.py cargar_datos_prueba

# 5. Servidor
python manage.py runserver
```

Con el servidor corriendo:

| URL | Qué es |
|---|---|
| http://localhost:8000/api/docs/ | Documentación Swagger (se genera desde el código) |
| http://localhost:8000/api/schema/ | Esquema OpenAPI en YAML |
| http://localhost:8000/api/v1/ | Base de la API |
| http://localhost:8000/django-admin/ | Admin de Django (útil para revisar datos) |

Las veces siguientes basta con `docker compose up -d`, activar el entorno y `runserver`.

### Sin Docker (PostgreSQL con Homebrew en macOS)

```bash
brew install postgresql@16
brew services start postgresql@16
createuser -s silkroad
createdb -O silkroad silkroad
psql -d silkroad -c "ALTER USER silkroad PASSWORD 'silkroad';"
```

## Estructura

Una app por componente del C4 nivel 3 (Arquitectura, sección 4):

```
backend/
├── config/            settings.py y urls.py
└── apps/
    ├── comun/         piezas compartidas: errores, paginación, permisos
    ├── identidad/     cuentas, login, roles
    ├── catalogo/      servicios y productos
    ├── citas/         disponibilidad y reservas
    ├── agente/        BeautyAdvisor Agent
    ├── pedidos/       carrito, direcciones, checkout, pedidos
    ├── inventario/    existencias y reservas de stock
    ├── pagos/         pagos y webhooks (adaptadores/)
    ├── notificaciones/ correo y avisos (adaptadores/)
    ├── administracion/ dashboard y horario (horario_dsl/)
    ├── auditoria/     registro de operaciones críticas
    └── importacion/   ETL de productos desde CSV
```

Capas dentro de cada app:

| Archivo | Capa | Responsabilidad |
|---|---|---|
| `views.py`, `serializers.py`, `urls.py` | Presentación (API) | Recibir la solicitud, validar formato, responder. Sin reglas de negocio. |
| `services.py` | Aplicación | Casos de uso, reglas de negocio y transacciones. |
| `models.py` | Persistencia | Modelos de Django; las migraciones son la fuente de verdad del esquema. |

Regla de dependencias: un módulo que necesita datos de otro llama a los `services` de ese
módulo, nunca lee sus tablas directamente.

## Convenciones de código del equipo

- Código explícito: sin list comprehensions ni lambdas; `for` con `append`.
- Sin constantes en mayúscula en nuestro código (las de `settings.py` las exige Django).
- Nombres de campos y JSON en español, como en el Modelo de Datos.
- Fechas: se guardan en UTC y se presentan en hora de Costa Rica.

## Pruebas

```bash
python manage.py test
```

El comando `cargar_datos_prueba` conserva los registros demo existentes. Los usuarios demo se
crean sin acceso por contraseña si no se suministra `SILKROAD_CLAVE_DEMO` al cargar por primera
vez. El administrador se puede crear de forma interactiva con `createsuperuser`.

Para probar el ETL, envíe `docs/importacion-ejemplo.csv` como `archivo` a
`POST /api/v1/admin/importaciones` usando un token de administrador y confirme el identificador
devuelto. El archivo contiene dos filas válidas, un SKU repetido y una fila inválida.
