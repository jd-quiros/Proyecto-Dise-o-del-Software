
# Backend - SilkRoad Estética

## Etapa 3 — Versión final del proyecto

Backend de SilkRoad Estética, desarrollado mediante Django 5.2 y Django REST Framework sobre PostgreSQL 16.

El sistema utiliza una arquitectura monolítica modular e integra la lógica de negocio, persistencia, autenticación, autorización, gestión de citas, pedidos, inventario, pagos simulados, inteligencia artificial y procesamiento ETL.

La interfaz web se implementa mediante Django Templates, HTML, CSS y JavaScript, sin requerir una aplicación frontend independiente en React.

## 1. Tecnologías y dependencias

| Tecnología | Responsabilidad |
|---|---|
| Python 3.10 o superior | Lenguaje de programación |
| Django 5.2 | Framework web |
| Django REST Framework | API REST |
| PostgreSQL 16 | Persistencia de datos |
| Django ORM | Acceso a la base de datos |
| Simple JWT | Autenticación |
| Argon2 | Protección de contraseñas |
| drf-spectacular | Generación de OpenAPI y Swagger |
| psycopg | Conexión con PostgreSQL |
| python-dotenv | Variables de entorno |
| google-genai | Integración de Google Gemini |
| Django Templates | Renderizado de interfaces |
| Docker Compose | Base de datos para desarrollo |

Las dependencias y sus restricciones de versiones se encuentran en `requirements.txt`.

## 2. Requisitos previos

Para ejecutar el proyecto se requiere:

- Python 3.10 o superior.
- Git.
- Docker y Docker Compose, o PostgreSQL 16 instalado localmente.
- Un navegador web actualizado.
- Conexión a Internet para descargar dependencias.
- Una clave de Google Gemini si se desea utilizar las funcionalidades de inteligencia artificial.

La clave de Gemini es opcional para el funcionamiento general del sistema, ya que BeautyAdvisor dispone de un mecanismo de respaldo basado en reglas.

## 3. Instalación y configuración inicial

### 3.1. Iniciar la base de datos

Desde la raíz del repositorio:

```bash
docker compose up -d
```

Verificar que PostgreSQL esté disponible:

```bash
docker compose ps
```

La configuración de Docker Compose utiliza los siguientes valores de desarrollo:

| Parámetro | Valor |
|---|---|
| Imagen | postgres:16 |
| Contenedor | silkroad-db |
| Base de datos | silkroad |
| Usuario | silkroad |
| Contraseña | silkroad |
| Puerto | 5432 |
| Volumen | silkroad-datos |

Estas credenciales se utilizan exclusivamente para desarrollo local.

### 3.2. Crear el entorno virtual

Ingresar a la carpeta del backend:

```bash
cd backend
```

#### Windows — PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

#### Linux y macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3.3. Instalar las dependencias

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3.4. Configurar las variables de entorno

Crear una copia de `.env.example` con el nombre `.env`.

En Windows:

```powershell
Copy-Item .env.example .env
```

En Linux y macOS:

```bash
cp .env.example .env
```

Editar el archivo `.env` según las necesidades del entorno.

El archivo `.env` contiene información privada y no debe incorporarse al repositorio.

### 3.5. Aplicar las migraciones

```bash
python manage.py migrate
```

Las migraciones de Django constituyen la fuente de verdad de la estructura de la base de datos.

No es necesario crear manualmente las tablas cuando se utiliza este procedimiento.

### 3.6. Cargar los datos de demostración

```bash
python manage.py cargar_datos_prueba
```

Este comando prepara los registros necesarios para realizar las demostraciones del sistema:

- Usuarios y roles.
- Categorías de servicios y productos.
- Servicios y productos.
- Existencias de inventario.
- Horarios de atención.
- Citas de demostración.
- Registros de pedidos y operaciones relacionadas.

También está disponible el comando específico para cargar el catálogo:

```bash
python manage.py cargar_catalogo_demo
```

No es necesario ejecutar ambos comandos para una carga general de datos de demostración.

### 3.7. Ejecutar el servidor

```bash
python manage.py runserver
```

El sistema estará disponible en:

http://localhost:8000/

### 3.8. Ejecuciones posteriores

Desde la raíz del repositorio:

```bash
docker compose up -d
cd backend
```

Activar el entorno virtual y ejecutar:

```bash
python manage.py runserver
```

Cuando existan nuevas migraciones o dependencias, ejecutar:

```bash
pip install -r requirements.txt
python manage.py migrate
```

## 4. Configuración sin Docker

También es posible utilizar una instalación local de PostgreSQL 16.

Se debe crear una base de datos y un usuario con los permisos necesarios para ejecutar las migraciones y las pruebas del proyecto.

### Ejemplo en macOS mediante Homebrew

```bash
brew install postgresql@16
brew services start postgresql@16
```

Crear el usuario y la base de datos de desarrollo:

```bash
createuser -s silkroad
createdb -O silkroad silkroad
psql -d silkroad -c "ALTER USER silkroad PASSWORD 'silkroad';"
```

El permiso de superusuario del ejemplo está destinado únicamente a un entorno local de desarrollo.

Configurar las variables PostgreSQL del archivo `.env` para que coincidan con la instalación local.

## 5. Variables de entorno

El archivo `.env.example` contiene las variables necesarias para configurar el sistema.

| Variable | Descripción |
|---|---|
| `DJANGO_SECRET_KEY` | Clave secreta de Django |
| `DJANGO_DEBUG` | Modo de depuración |
| `DJANGO_ALLOWED_HOSTS` | Hosts permitidos |
| `POSTGRES_DB` | Nombre de la base de datos |
| `POSTGRES_USER` | Usuario de PostgreSQL |
| `POSTGRES_PASSWORD` | Contraseña de PostgreSQL |
| `POSTGRES_HOST` | Servidor de PostgreSQL |
| `POSTGRES_PORT` | Puerto de PostgreSQL |
| `CORS_ALLOWED_ORIGINS` | Orígenes permitidos |
| `SILKROAD_CLAVE_DEMO` | Contraseña de usuarios de demostración |
| `PAGO_SIMULADO_SECRETO` | Secreto para la firma de eventos de pago |
| `GEMINI_API_KEY` | Clave de acceso a Google Gemini |
| `GEMINI_MODELO` | Lista de modelos de IA en orden de preferencia |

### Ejemplo de configuración local

```dotenv
DJANGO_SECRET_KEY=REEMPLAZAR_POR_CLAVE_ALEATORIA
DJANGO_DEBUG=true
DJANGO_ALLOWED_HOSTS=localhost,127.0.0.1

POSTGRES_DB=silkroad
POSTGRES_USER=silkroad
POSTGRES_PASSWORD=silkroad
POSTGRES_HOST=localhost
POSTGRES_PORT=5432

CORS_ALLOWED_ORIGINS=http://localhost:5173

SILKROAD_CLAVE_DEMO=Demo12345!

PAGO_SIMULADO_SECRETO=REEMPLAZAR_POR_OTRA_CLAVE_ALEATORIA

GEMINI_API_KEY=
GEMINI_MODELO=gemini-3.5-flash-lite,gemini-3.8-flash,gemini-3.1-flash-lite
```

Los valores anteriores son ejemplos de desarrollo y deben ajustarse según el entorno.

La configuración CORS se conserva por compatibilidad con las configuraciones anteriores. La interfaz actual se sirve desde Django y no requiere ejecutar un frontend en el puerto 5173.

### Generación de claves secretas

Para generar una clave aleatoria:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Utilizar claves diferentes para `DJANGO_SECRET_KEY` y `PAGO_SIMULADO_SECRETO`.

La clave utilizada para firmar tokens JWT debe tener suficiente longitud y entropía. Para HS256 se recomienda una clave de al menos 32 bytes.

No publicar las claves generadas en GitHub.

## 6. Usuarios de demostración

El comando `cargar_datos_prueba` permite crear los siguientes usuarios:

| Rol | Correo |
|---|---|
| Administrador | administrador@demo.silkroad.example |
| Cliente | cliente@demo.silkroad.example |
| Especialista | especialista@demo.silkroad.example |

La contraseña de demostración se obtiene de la variable `SILKROAD_CLAVE_DEMO`.

El valor de ejemplo es:

```text
Demo12345!
```

La contraseña efectiva depende de la configuración utilizada al crear las cuentas.

El comando conserva los registros existentes, por lo que cambiar la variable de entorno no modifica necesariamente la contraseña de usuarios creados previamente.

Si no se proporciona `SILKROAD_CLAVE_DEMO` al crear las cuentas, estas pueden quedar sin acceso mediante contraseña.

### Crear un administrador manualmente

```bash
python manage.py createsuperuser
```

### Cambiar la contraseña de un usuario existente

```bash
python manage.py changepassword especialista@demo.silkroad.example
```

Los usuarios de demostración no deben utilizarse en ambientes productivos.

## 7. Rutas disponibles

### 7.1. Interfaz web

| Ruta | Descripción |
|---|---|
| `/` | Página principal |
| `/servicios/` | Catálogo de servicios |
| `/tienda/` | Catálogo de productos |
| `/tienda/producto/` | Detalle de producto |
| `/reservar/` | Reserva de citas |
| `/iniciar-sesion/` | Inicio de sesión |
| `/registro/` | Registro de clientes |
| `/recuperar-contrasena/` | Recuperación de contraseña |
| `/mis-citas/` | Citas propias |
| `/mis-pedidos/` | Historial de pedidos |
| `/mis-pedidos/detalle/` | Detalle de pedido |
| `/perfil/` | Perfil de usuario |
| `/direcciones/` | Direcciones del cliente |
| `/carrito/` | Carrito de compras |
| `/checkout/` | Confirmación de compra |
| `/agenda/` | Agenda del especialista |
| `/panel/` | Panel administrativo |
| `/legal/` | Información legal |

### 7.2. Interfaces técnicas

| Ruta | Descripción |
|---|---|
| `/api/v1/` | Prefijo de la API REST |
| `/api/docs/` | Documentación Swagger |
| `/api/schema/` | Esquema OpenAPI |
| `/django-admin/` | Administración de Django |

La documentación OpenAPI se genera a partir del código de la aplicación.

La existencia de una ruta de interfaz no sustituye la autorización de las operaciones protegidas en el backend.

## 8. Arquitectura del backend

El sistema utiliza una arquitectura monolítica modular.

Cada aplicación Django agrupa componentes relacionados con un dominio funcional del sistema.

```mermaid
flowchart TD
    U["Usuario"]
    F["Django Templates / HTML / CSS / JavaScript"]
    API["API REST"]
    ID["Identidad y permisos"]
    NEG["Servicios y módulos de negocio"]
    AI["BeautyAdvisor"]
    ETL["Importación ETL"]
    G["Google Gemini"]
    DB["PostgreSQL"]

    U --> F
    F --> API
    API --> ID
    API --> NEG
    API --> AI
    API --> ETL
    NEG --> DB
    AI --> NEG
    AI --> G
    ETL --> DB
```

### Principios arquitectónicos

- Separación de responsabilidades.
- Modularidad por dominio funcional.
- Validación de reglas de negocio en el servidor.
- Autenticación y autorización centralizadas.
- Integridad referencial y transaccional.
- Uso de migraciones para controlar el esquema.
- Reutilización de servicios compartidos.
- Manejo consistente de errores.
- Trazabilidad de operaciones críticas.

## 9. Estructura del backend

```text
backend/
├── apps/
│   ├── core/
│   ├── comun/
│   ├── identidad/
│   ├── catalogo/
│   ├── citas/
│   ├── agente/
│   ├── pedidos/
│   ├── inventario/
│   ├── pagos/
│   ├── notificaciones/
│   ├── administracion/
│   ├── auditoria/
│   └── importacion/
├── config/
│   ├── settings.py
│   └── urls.py
├── .env.example
├── manage.py
├── requirements.txt
└── README.md
```

### Responsabilidades de las aplicaciones

| Aplicación | Responsabilidad |
|---|---|
| `core` | Plantillas Django, estilos, scripts e interfaz web |
| `comun` | Utilidades, paginación, errores y permisos |
| `identidad` | Usuarios, registro, autenticación y roles |
| `catalogo` | Servicios, productos y categorías |
| `citas` | Disponibilidad, reservas y agenda |
| `agente` | BeautyAdvisor y recomendaciones inteligentes |
| `pedidos` | Carrito, direcciones, checkout y pedidos |
| `inventario` | Existencias, movimientos y reservas de stock |
| `pagos` | Pagos simulados y procesamiento de eventos |
| `notificaciones` | Componentes destinados a correos y avisos |
| `administracion` | Configuración de horarios y gestión administrativa |
| `auditoria` | Registro de operaciones críticas |
| `importacion` | Proceso ETL de productos |

### Organización interna de las aplicaciones

| Archivo | Responsabilidad |
|---|---|
| `models.py` | Entidades y persistencia |
| `serializers.py` | Validación y representación de datos |
| `views.py` | Procesamiento de solicitudes HTTP |
| `urls.py` | Definición de endpoints |
| `services.py` | Reglas de negocio y operaciones de aplicación |
| `migrations/` | Evolución del esquema de datos |
| `tests/` | Pruebas automatizadas |

La organización concreta depende de las necesidades de cada módulo.

Como criterio de diseño, se procura acceder a las operaciones de otros módulos mediante servicios definidos, reduciendo el acoplamiento entre componentes.

## 10. Convenciones de desarrollo

Se conservan las convenciones acordadas por el equipo:

- Utilizar código explícito y comprensible.
- Evitar list comprehensions y expresiones lambda en el código propio.
- Preferir ciclos `for` y operaciones `append`.
- Evitar constantes propias en mayúsculas, excepto configuraciones y convenciones exigidas por Django.
- Utilizar nombres de campos en español.
- Utilizar `snake_case` para variables, funciones y campos JSON.
- Mantener las reglas de negocio en el backend.
- Evitar duplicar lógica entre frontend y backend.
- Almacenar fechas en UTC.
- Presentar las fechas en la zona horaria de Costa Rica.
- Mantener actualizadas las migraciones.
- Registrar los cambios significativos de arquitectura.

## 11. Autenticación y autorización

La API utiliza JWT mediante Django REST Framework Simple JWT.

### Configuración de tokens

| Característica | Configuración |
|---|---|
| Token de acceso | 30 minutos |
| Token de refresco | 7 días |
| Rotación automática del refresh | Desactivada |
| Lista negra después de rotación | Desactivada |
| Invalidación explícita al cerrar sesión | Habilitada |

La rotación automática del token de refresco se desactivó para evitar conflictos durante solicitudes concurrentes de renovación de sesión.

Esta decisión corresponde a las correcciones realizadas durante la Etapa 3.

Cerrar sesión invalida el token de refresco correspondiente. Los tokens de acceso emitidos anteriormente pueden continuar vigentes hasta su expiración.

### Encabezado de autenticación

```http
Authorization: Bearer TOKEN_DE_ACCESO
```

### Endpoints principales

| Método | Endpoint |
|---|---|
| POST | `/api/v1/auth/registro` |
| POST | `/api/v1/auth/login` |
| POST | `/api/v1/auth/refresh` |
| POST | `/api/v1/auth/logout` |
| GET | `/api/v1/auth/yo` |
| PATCH | `/api/v1/auth/yo` |
| POST | `/api/v1/auth/recuperar` |
| POST | `/api/v1/auth/recuperar/confirmar` |

### Roles

El sistema contempla:

- Visitante: usuario sin autenticación.
- Cliente: usuario registrado.
- Especialista: usuario encargado de atender citas asignadas.
- Administrador: usuario con permisos administrativos.

La autorización se valida en el backend mediante controles de rol, autenticación y propiedad o asignación de los recursos.

Ocultar botones o páginas en el frontend no sustituye estos controles.

## 12. Gestión de citas

El módulo de citas controla la disponibilidad, reservas y estados de las citas.

### Endpoints principales

| Método | Endpoint |
|---|---|
| GET | `/api/v1/servicios/{id}/disponibilidad` |
| POST | `/api/v1/citas` |
| GET | `/api/v1/citas/mias` |
| POST | `/api/v1/citas/{id}/cancelar` |
| POST | `/api/v1/citas/{id}/reprogramar` |

### Reglas de integridad

- No se permiten reservas en horarios pasados.
- Se consideran los horarios de atención, feriados y bloqueos.
- No pueden existir citas confirmadas solapadas para el mismo servicio.
- No pueden existir citas confirmadas solapadas para el mismo especialista asignado.
- Las citas canceladas y completadas no bloquean disponibilidad.
- La disponibilidad se valida nuevamente al confirmar una reserva.
- Las restricciones de PostgreSQL complementan la validación de aplicación.

Las operaciones de reserva y modificación deben respetar las reglas de negocio definidas en la documentación técnica.

## 13. Agenda del especialista

La pantalla de agenda permite al especialista consultar las citas que tiene asignadas y registrar su atención.

Ruta de acceso:

http://localhost:8000/agenda/

### Endpoints

| Método | Endpoint |
|---|---|
| GET | `/api/v1/especialista/citas` |
| POST | `/api/v1/especialista/citas/{id}/atender` |

### Archivos de interfaz

```text
apps/core/
├── templates/core/
│   └── agenda.html
└── static/core/
    ├── css/
    │   └── agenda.css
    └── js/
        └── agenda.js
```

### Flujo de operación

1. El especialista inicia sesión.
2. El sistema redirige al usuario a su agenda.
3. La interfaz verifica la identidad del usuario.
4. Se consultan las citas asignadas.
5. El especialista selecciona una cita confirmada.
6. Solicita marcarla como atendida.
7. El backend valida el rol, asignación y estado de la cita.
8. La cita cambia a completada cuando la operación es válida.
9. La interfaz actualiza la información presentada.

La agenda no permite al especialista administrar horarios generales ni modificar citas asignadas a otros especialistas.

## 14. BeautyAdvisor Agent

BeautyAdvisor es el agente de inteligencia artificial integrado en SilkRoad Estética.

Su propósito es recomendar horarios de atención a partir de las preferencias del usuario y la disponibilidad del establecimiento.

Durante la Etapa 3 se incorporó Google Gemini como mecanismo de interpretación y generación de recomendaciones mediante lenguaje natural.

Se conserva el mecanismo determinista anterior como respaldo.

### 14.1. Componentes principales

```text
apps/agente/
├── asistente.py
├── services.py
├── views.py
├── urls.py
└── tests/
    └── test_asistente.py
```

### 14.2. Configuración de Gemini

Obtener una clave de acceso desde Google AI Studio:

https://aistudio.google.com/

Agregarla al archivo `backend/.env`:

```dotenv
GEMINI_API_KEY=REEMPLAZAR_POR_CLAVE_REAL
GEMINI_MODELO=gemini-3.5-flash-lite,gemini-3.8-flash,gemini-3.1-flash-lite
```

La variable `GEMINI_MODELO` admite varios modelos separados por comas, en orden de preferencia.

La disponibilidad de los modelos depende del proveedor.

Después de modificar las variables de entorno, reiniciar el servidor Django.

### 14.3. Endpoints

| Método | Endpoint | Propósito |
|---|---|---|
| GET | `/api/v1/servicios/{id}/sugerencias` | Alternativas mediante reglas |
| POST | `/api/v1/servicios/{id}/asistente` | Asistente de IA mediante lenguaje natural |

### 14.4. Flujo del agente

```mermaid
flowchart TD
    A["Preferencias del usuario"]
    B["Validación de entrada"]
    C["BeautyAdvisor"]
    D["Google Gemini"]
    E["Herramientas de disponibilidad"]
    F["Validación de recomendaciones"]
    G["Respaldo por reglas"]
    H["Respuesta al usuario"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> D
    D --> F
    F --> H
    D -->|"Fallo del proveedor"| G
    F -->|"Resultado inválido"| G
    G --> H
```

### 14.5. Controles

- Validación de las entradas.
- Límites de solicitudes.
- Restricciones de acceso a herramientas.
- Consulta de disponibilidad real.
- Verificación de las recomendaciones.
- Control de errores del proveedor.
- Selección de modelos alternativos.
- Respaldo mediante reglas deterministas.

BeautyAdvisor no crea, cancela ni reprograma citas automáticamente.

La confirmación de una reserva continúa siendo responsabilidad del cliente y del módulo de citas.

### 14.6. Funcionamiento sin Gemini

Si no existe una clave configurada, el proveedor no responde o la respuesta no cumple las validaciones, el sistema puede utilizar el mecanismo de respaldo basado en reglas.

Este comportamiento permite mantener disponible la funcionalidad de recomendaciones ante fallos del servicio externo.

## 15. DSL de horarios

El DSL permite definir los horarios de atención, feriados, bloqueos e intervalos de disponibilidad.

El administrador introduce un programa de texto, el sistema lo valida y posteriormente aplica su interpretación.

### Ejemplo

```text
lunes a viernes 09:00-12:00, 13:00-18:00
sabado 09:00-14:00
domingo cerrado
feriado 2026-12-25 "Navidad"
bloqueo 2026-12-10 13:00-15:00 "Capacitación"
intervalo 15
```

### Endpoints

| Método | Endpoint |
|---|---|
| GET | `/api/v1/admin/horario` |
| POST | `/api/v1/admin/horario/validar` |
| PUT | `/api/v1/admin/horario` |

### Comportamiento

- La validación no modifica la configuración persistida.
- Los programas inválidos no se aplican.
- La configuración válida se procesa de forma transaccional.
- Los bloqueos manuales existentes se preservan según las reglas del sistema.
- Las citas afectadas se reportan al administrador.
- Las citas existentes no se cancelan automáticamente por modificar los horarios.

La gramática y las instrucciones admitidas se encuentran en:

[Documentación del DSL](../docs/dsl.md)

## 16. Proceso ETL

El módulo `importacion` implementa un proceso ETL para cargar y actualizar productos desde archivos CSV.

El proceso está restringido a administradores.

### 16.1. Extract

La etapa de extracción incluye:

- Recepción del archivo CSV.
- Validación de tamaño.
- Lectura en UTF-8.
- Identificación de encabezados.
- Detección de separadores.
- Generación de una huella SHA-256.

El tamaño máximo permitido es de 2 MiB.

### 16.2. Transform

La etapa de transformación incluye:

- Normalización del SKU.
- Validación de campos obligatorios.
- Validación de precios.
- Validación de cantidades.
- Detección de SKU duplicados.
- Identificación de productos existentes.
- Clasificación de filas aceptadas y rechazadas.
- Generación de errores por fila.

### 16.3. Load

La carga se realiza después de la confirmación administrativa.

El sistema:

- Crea productos nuevos.
- Actualiza productos existentes mediante su SKU.
- Crea categorías cuando corresponde.
- Actualiza existencias.
- Registra movimientos de inventario.
- Conserva información de auditoría.

Las filas inválidas quedan excluidas del proceso.

Si ocurre un error durante la aplicación transaccional de las filas aceptadas, la operación se revierte.

### 16.4. Endpoints

| Método | Endpoint |
|---|---|
| POST | `/api/v1/admin/importaciones` |
| GET | `/api/v1/admin/importaciones/{id}` |
| POST | `/api/v1/admin/importaciones/{id}/confirmar` |

### 16.5. Archivo de prueba

El repositorio incluye:

[importacion-ejemplo.csv](../docs/importacion-ejemplo.csv)

El archivo contiene dos filas válidas, un SKU repetido y una fila inválida.

Para ejecutar la importación:

1. Iniciar sesión como administrador.
2. Abrir `/panel/`.
3. Seleccionar la opción de importación CSV.
4. Cargar el archivo de ejemplo.
5. Revisar la vista previa.
6. Consultar las filas válidas y rechazadas.
7. Confirmar la importación.
8. Verificar los resultados en el catálogo e inventario.

También puede utilizarse Swagger para enviar el archivo mediante `multipart/form-data`, utilizando el campo `archivo`.

## 17. Carrito, checkout y pedidos

El backend administra el carrito persistente, las direcciones, el checkout y los pedidos de los clientes registrados.

El checkout valida nuevamente los datos recibidos, precios y existencias.

Las solicitudes de checkout utilizan el encabezado:

```http
Idempotency-Key: identificador-unico
```

El propósito es evitar que los reintentos de una solicitud creen pedidos duplicados.

### Configuración operativa del prototipo

| Concepto | Valor |
|---|---|
| Máximo de unidades | 10 por producto |
| Costo de envío | ₡2 500 |
| Retiro local | Gratuito |
| Reserva temporal de inventario | 15 minutos |

Los precios, cantidades y estados se validan en el servidor.

## 18. Pasarela de pagos simulada

El proyecto utiliza una pasarela simulada para representar el procesamiento de pagos electrónicos.

No se efectúan cobros reales ni se requiere una integración bancaria.

### Endpoints principales

| Método | Endpoint |
|---|---|
| POST | `/api/v1/checkout` |
| POST | `/api/v1/pasarela-simulada/pagos/{id}` |
| POST | `/api/v1/webhooks/pagos/simulada` |
| GET | `/api/v1/pagos/{id}` |

### Tarjetas de demostración

| Tarjeta de prueba | Resultado |
|---|---|
| `4242424242424242` | Aprobado |
| `4000000000000002` | Rechazado |
| `4000000000009995` | Pendiente |

No utilizar tarjetas bancarias reales.

### Firma de eventos

Los eventos simulados utilizan una firma HMAC-SHA256.

La clave se configura mediante:

```dotenv
PAGO_SIMULADO_SECRETO=CLAVE_SECRETA
```

Si no se configura esta variable, en desarrollo se puede generar una clave diferente por proceso.

Cuando intervengan varios procesos, todos deben compartir una configuración de firma consistente.

### Reserva de inventario

Durante el checkout se establece una reserva temporal de existencias.

El procesamiento del pago debe evitar descuentos duplicados y liberar las reservas cuando corresponda.

Para procesar reservas vencidas:

```bash
python manage.py liberar_reservas_vencidas
```

Este comando puede ejecutarse manualmente o programarse mediante un servicio de tareas del sistema operativo.

### Ejemplo de programación con cron

En Linux o macOS se puede configurar una ejecución periódica:

```cron
* * * * * /ruta/backend/.venv/bin/python /ruta/backend/manage.py liberar_reservas_vencidas
```

Las rutas deben sustituirse por las correspondientes al entorno instalado.

El proceso debe utilizar las mismas variables de conexión a PostgreSQL que el servidor.

La automatización periódica requiere configuración adicional; no se considera activa únicamente por disponer del comando.

## 19. Base de datos y persistencia

PostgreSQL 16 constituye el sistema principal de persistencia.

El esquema se administra mediante migraciones de Django.

### Consultar migraciones

```bash
python manage.py showmigrations
```

### Verificar cambios pendientes en los modelos

```bash
python manage.py makemigrations --check --dry-run
```

### Aplicar migraciones

```bash
python manage.py migrate
```

### Exportar la estructura de la base de datos

Con PostgreSQL ejecutándose mediante Docker Compose, desde la raíz del repositorio:

```bash
docker compose exec -T db pg_dump -U silkroad --schema-only --no-owner --no-privileges silkroad
```

La salida puede guardarse en el archivo SQL correspondiente a la documentación de la base de datos.

La exportación debe realizarse después de aplicar todas las migraciones vigentes.

El archivo SQL debe mantenerse coherente con las migraciones y no sustituye el proceso normal de instalación mediante Django.

### Consideraciones de integridad

- Claves primarias y foráneas.
- Restricciones de unicidad.
- Restricciones de exclusión de intervalos.
- Transacciones para operaciones críticas.
- Validaciones de inventario.
- Integridad de estados y relaciones.
- Registro de operaciones relevantes.

## 20. Pruebas automatizadas

Las pruebas del backend se ejecutan mediante el sistema de pruebas de Django.

Se requiere una conexión disponible a PostgreSQL y permisos para crear la base temporal de pruebas.

Desde la carpeta `backend`, con el entorno virtual activado:

```bash
python manage.py test
```

### Pruebas por componente

```bash
python manage.py test apps.identidad
python manage.py test apps.catalogo
python manage.py test apps.citas
python manage.py test apps.agente
python manage.py test apps.pedidos
python manage.py test apps.inventario
python manage.py test apps.pagos
python manage.py test apps.administracion
python manage.py test apps.importacion
```

La cantidad de pruebas ejecutadas por cada comando depende de los casos definidos en el módulo correspondiente.

### Validación de configuración

```bash
python manage.py check
```

### Resultados registrados de Etapa 3

Según la evidencia almacenada en el repositorio:

| Indicador | Resultado |
|---|---|
| Pruebas encontradas | 62 |
| Pruebas exitosas | 62 |
| Fallos | 0 |
| Errores | 0 |
| Tiempo registrado | 7.110 segundos |

Salida registrada:

```text
Ran 66 tests in 17.031s

OK
```

Las pruebas incluyen escenarios relacionados con:

- Autenticación y autorización.
- Catálogo.
- Citas y disponibilidad.
- Gestión de citas por especialista.
- Carrito y pedidos.
- Pagos simulados.
- Inventario.
- DSL de horarios.
- Procesamiento ETL.
- Funcionamiento y respaldo de BeautyAdvisor.
- Paginación y validaciones.

### Pruebas de inteligencia artificial

Las pruebas automatizadas contemplan respuestas simuladas de Gemini y escenarios de error.

Entre ellos:

- Respuestas inválidas.
- Errores de conexión.
- Modelos no disponibles.
- Fallos del proveedor.
- Ausencia de una clave de API.
- Utilización del mecanismo de respaldo.

Adicionalmente, la evidencia registra una consulta al servicio real:

```text
HTTP 200 | origen: ia | modelo: gemini-3.5-flash-lite
```

Esta consulta corresponde a una verificación separada de la suite automatizada.

### Observaciones de las pruebas

El registro contiene una advertencia `InsecureKeyLengthWarning` relacionada con la longitud de la clave JWT de desarrollo.

Esta advertencia no produjo fallos en la ejecución registrada, pero debe atenderse mediante una clave suficientemente larga y aleatoria.

Las pruebas automatizadas no sustituyen las validaciones manuales de interfaz, experiencia de usuario, accesibilidad y diseño responsive.

### Evidencias disponibles

- [Resultados de pruebas](../docs/evidencias/pruebas.txt)
- [Carga de datos de demostración](../docs/evidencias/carga-datos-demo.txt)
- [Vista previa del ETL](../docs/evidencias/etl-vista-previa.png)
- [Importación aplicada](../docs/evidencias/etl-importacion-aplicada.png)

Los resultados anteriores corresponden a las ejecuciones registradas y deben actualizarse si se realizan modificaciones posteriores.

## 21. Seguridad

El backend contempla los siguientes controles:

- Autenticación mediante JWT.
- Autorización basada en roles.
- Validación de propiedad de recursos.
- Validación de asignación de especialistas.
- Protección de contraseñas mediante algoritmos de hash.
- Validación de solicitudes y datos.
- Restricciones de integridad en PostgreSQL.
- Idempotencia de operaciones críticas.
- Validación de eventos de pago.
- Restricciones de acceso al agente y sus herramientas.
- Manejo de errores y excepciones.
- Auditoría de operaciones relevantes.

### Recomendaciones de configuración

- No publicar el archivo `.env`.
- No publicar claves de Gemini.
- No utilizar las contraseñas de demostración en producción.
- Utilizar claves secretas diferentes para Django y pagos.
- Desactivar `DJANGO_DEBUG` en producción.
- Configurar correctamente los hosts y orígenes permitidos.
- Utilizar HTTPS en una eventual implementación productiva.
- Evitar el almacenamiento de información bancaria real.
- Mantener actualizadas las dependencias.

El proyecto está configurado para un entorno académico de desarrollo y requiere controles adicionales antes de utilizarse en producción.

## 22. Solución de problemas

### PostgreSQL no está disponible

Desde la raíz del repositorio:

```bash
docker compose ps
docker compose logs db
```

Comprobar que el contenedor esté iniciado y que las variables PostgreSQL coincidan con su configuración.

### Error al importar Django o dependencias

Activar el entorno virtual y ejecutar:

```bash
pip install -r requirements.txt
```

### Error por tablas inexistentes

```bash
python manage.py migrate
```

### Catálogo o usuarios vacíos

```bash
python manage.py cargar_datos_prueba
```

### No es posible iniciar sesión

Comprobar que se hayan creado las cuentas y que la contraseña corresponda a la configuración utilizada durante la carga de datos.

### BeautyAdvisor no utiliza inteligencia artificial

Verificar:

- Existencia de `GEMINI_API_KEY`.
- Disponibilidad de los modelos configurados.
- Conexión a Internet.
- Límites del proveedor.
- Registros del backend.

La respuesta mediante reglas constituye un mecanismo de respaldo previsto.

### No aparecen citas en la agenda

Verificar que:

- El usuario tenga rol especialista.
- Existan citas asignadas a ese especialista.
- Los filtros seleccionados permitan visualizar las citas.
- La sesión continúe vigente.

### Las reservas de inventario no se liberan

Ejecutar:

```bash
python manage.py liberar_reservas_vencidas
```

Comprobar que el comando utilice la misma base de datos que la aplicación.

### Cambios en CSS o JavaScript no visibles

Realizar una recarga completa del navegador:

```text
Ctrl + F5
```

## 23. Detener el entorno

Detener el servidor Django:

```text
Ctrl + C
```

Desde la raíz del repositorio:

```bash
docker compose down
```

Este comando detiene el contenedor y conserva el volumen de datos.

No utilizar la opción `-v` si se desea mantener la información almacenada en PostgreSQL.

## 24. Documentación relacionada

| Documento | Enlace |
|---|---|
| README principal | [README.md](../README.md) |
| Contrato API | [api-contract.md](../docs/api-contract.md) |
| Especificación del DSL | [dsl.md](../docs/dsl.md) |
| Registro arquitectónico | [registro-cambios-arquitectonicos.md](../docs/registro-cambios-arquitectonicos.md) |
| Plan de Etapa 3 | [plan-etapa-3.md](../docs/plan-etapa-3.md) |
| Pendientes de Etapa 2 | [pendientes-etapa-2.md](../docs/pendientes-etapa-2.md) |
| Registro de IA | [uso-ia.md](../docs/uso-ia.md) |
| Evidencias de pruebas | [evidencias](../docs/evidencias/) |

La documentación técnica debe mantenerse sincronizada con los componentes, interfaces, migraciones y decisiones arquitectónicas vigentes.

## 25. Alcance académico

SilkRoad Estética es un proyecto desarrollado para el curso de Diseño y Arquitectura de Software del Tecnológico de Costa Rica.

El backend permite demostrar la integración de los componentes principales del producto, incluyendo:

- Gestión de citas.
- Comercio electrónico.
- Autenticación y autorización.
- Persistencia relacional.
- Gestión administrativa.
- Pagos simulados.
- Inteligencia artificial.
- Procesamiento ETL.
- Configuración de horarios mediante DSL.
- Pruebas automatizadas.

La aplicación no realiza transacciones financieras reales y utiliza datos de demostración.

La configuración incluida está destinada al desarrollo y evaluación académica, no a una operación comercial directa.

---

SilkRoad Estética — Backend

Proyecto de Diseño y Arquitectura de Software

Tecnológico de Costa Rica — Etapa 3, 2026.
