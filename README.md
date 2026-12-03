
# SilkRoad Estética

## Proyecto de Diseño y Arquitectura de Software — Etapa 3

**Tecnológico de Costa Rica (TEC)**

SilkRoad Estética es una plataforma web desarrollada para digitalizar la operación de un negocio de servicios de estética, integrando la reserva de citas, la comercialización de productos, la gestión de inventario y la administración del establecimiento en un único sistema.

El proyecto se desarrolla con fines académicos y busca aplicar principios de ingeniería de software, diseño arquitectónico, seguridad, integridad de datos, inteligencia artificial y experiencia de usuario.

## 1. Integrantes

| Integrante |
|---|
| José David Quirós |
| José Pablo Barrantes Hernández |
| Carlos Zúñiga |

## 2. Objetivo del proyecto

Diseñar e implementar una plataforma web que permita gestionar los servicios, citas, productos y operaciones administrativas de una estética, ofreciendo una experiencia accesible y centralizada para sus usuarios.

### Objetivos específicos

- Digitalizar el proceso de reserva y administración de citas.
- Prevenir conflictos y solapamientos de reservas.
- Incorporar un canal de comercialización de productos en línea.
- Mantener la integridad del inventario y los pedidos.
- Facilitar la administración del negocio.
- Incorporar inteligencia artificial para recomendar horarios de atención.
- Automatizar la importación de productos mediante un proceso ETL.
- Mantener una arquitectura modular, documentada y mantenible.

## 3. Funcionalidades principales

### Catálogo de servicios y productos

- Consulta de servicios y productos.
- Búsqueda y filtrado por categorías.
- Visualización de precios, características y duración de servicios.
- Consulta de existencias disponibles.

### Gestión de citas

- Consulta de disponibilidad.
- Reserva de citas.
- Consulta de citas propias.
- Cancelación y reprogramación.
- Prevención de solapamientos.
- Asignación de especialistas.
- Registro de servicios atendidos.

### Tienda en línea

- Carrito de compras.
- Gestión de direcciones.
- Procesamiento de pedidos.
- Checkout.
- Pasarela de pagos simulada.
- Consulta del historial de pedidos.
- Control de existencias y reservas temporales de inventario.

### Gestión administrativa

- Administración de servicios y productos.
- Gestión de citas y pedidos.
- Control de inventario.
- Configuración del horario de atención mediante DSL.
- Importación de productos desde archivos CSV.
- Registro de operaciones de auditoría.

### Inteligencia artificial

- BeautyAdvisor Agent integrado con Google Gemini.
- Interpretación de preferencias de horario mediante lenguaje natural.
- Consulta de disponibilidad real del establecimiento.
- Recomendación de horarios alternativos.
- Validación de las recomendaciones.
- Respaldo mediante reglas deterministas cuando el servicio de IA no está disponible.

## 4. Tecnologías utilizadas

| Tecnología | Propósito |
|---|---|
| Python | Lenguaje principal del backend |
| Django 5.2 | Framework de desarrollo web |
| Django REST Framework | Implementación de la API REST |
| Django Templates | Renderizado de las interfaces |
| HTML5 | Estructura de las páginas |
| CSS3 | Diseño visual y responsive |
| JavaScript | Interacción e integración con la API |
| PostgreSQL 16 | Base de datos relacional |
| Django ORM | Gestión de persistencia |
| JWT | Autenticación mediante tokens |
| Argon2 | Protección de contraseñas |
| Google Gemini | Inteligencia artificial |
| Google Gen AI SDK | Integración con los modelos de Gemini |
| OpenAPI / Swagger | Documentación de la API |
| Docker Compose | Entorno local de base de datos |
| Git y GitHub | Control de versiones y colaboración |

## 5. Arquitectura del sistema

El sistema utiliza una arquitectura de **monolito modular**, implementada mediante Django y organizada en aplicaciones con responsabilidades específicas.

El frontend está construido mediante plantillas Django, HTML, CSS y JavaScript. No se utiliza una aplicación React independiente.

```mermaid
flowchart TD
    U["Visitante / Cliente / Especialista / Administrador"]
    F["Frontend: Django Templates, HTML, CSS y JavaScript"]
    A["API REST: Django REST Framework"]
    M["Módulos de negocio"]
    B["BeautyAdvisor Agent"]
    G["Google Gemini"]
    E["Proceso ETL"]
    D["PostgreSQL 16"]

    U --> F
    F --> A
    A --> M
    M --> D
    A --> B
    B --> M
    B --> G
    A --> E
    E --> D
```

### Decisiones arquitectónicas principales

- Separación de responsabilidades mediante aplicaciones Django.
- Validación de reglas de negocio en el servidor.
- Uso de PostgreSQL para garantizar la integridad de los datos.
- Autenticación mediante JWT.
- Autorización basada en roles y propiedad de recursos.
- Uso de transacciones para operaciones críticas.
- Integración de BeautyAdvisor mediante herramientas controladas.
- Procesamiento ETL con vista previa y confirmación.
- Uso de migraciones Django como fuente de verdad del esquema de base de datos.

## 6. Estructura del repositorio

```text
SilkRoad Estética/
├── backend/
│   ├── apps/
│   │   ├── core/
│   │   ├── comun/
│   │   ├── identidad/
│   │   ├── catalogo/
│   │   ├── citas/
│   │   ├── agente/
│   │   ├── pedidos/
│   │   ├── inventario/
│   │   ├── pagos/
│   │   ├── notificaciones/
│   │   ├── administracion/
│   │   ├── auditoria/
│   │   └── importacion/
│   ├── config/
│   ├── .env.example
│   ├── manage.py
│   ├── requirements.txt
│   └── README.md
├── docs/
│   ├── evidencias/
│   ├── api-contract.md
│   ├── dsl.md
│   ├── importacion-ejemplo.csv
│   ├── pendientes-etapa-2.md
│   ├── plan-etapa-3.md
│   ├── registro-cambios-arquitectonicos.md
│   └── uso-ia.md
├── docker-compose.yml
└── README.md
```

### Responsabilidades de los módulos

| Módulo | Responsabilidad |
|---|---|
| `core` | Plantillas, estilos, JavaScript y presentación web |
| `comun` | Utilidades, permisos, errores y paginación |
| `identidad` | Usuarios, autenticación y roles |
| `catalogo` | Servicios, productos y categorías |
| `citas` | Disponibilidad, reservas y gestión de citas |
| `agente` | BeautyAdvisor y recomendaciones inteligentes |
| `pedidos` | Carrito, direcciones, checkout y pedidos |
| `inventario` | Existencias y reservas de productos |
| `pagos` | Procesamiento de pagos simulados |
| `notificaciones` | Componentes destinados a correos y avisos |
| `administracion` | Configuración y operaciones administrativas |
| `auditoria` | Registro de operaciones críticas |
| `importacion` | Procesamiento ETL de productos |

## 7. Actores y roles

| Rol | Responsabilidades |
|---|---|
| Visitante | Consultar el catálogo, disponibilidad y recomendaciones del agente |
| Cliente | Reservar citas, administrar sus recursos y realizar compras |
| Especialista | Consultar citas asignadas y registrar su atención |
| Administrador | Gestionar las operaciones administrativas del establecimiento |

La autorización se valida en el backend. Las operaciones sobre citas, pedidos y otros recursos privados comprueban el rol y la propiedad o asignación correspondiente.

BeautyAdvisor es un componente interno del sistema que utiliza Google Gemini como servicio externo de inteligencia artificial.

## 8. Requisitos de instalación

Para ejecutar el proyecto localmente se requiere:

- Python 3.10 o superior.
- Git.
- Docker y Docker Compose, o una instalación local de PostgreSQL 16.
- Un navegador web actualizado.
- Conexión a Internet para instalar dependencias.
- Una clave de Google Gemini, únicamente si se desea utilizar el agente con inteligencia artificial.

El sistema puede funcionar sin una clave de Gemini mediante el mecanismo de respaldo por reglas.

## 9. Instalación y ejecución

### 9.1. Obtener el proyecto

Clonar el repositorio desde GitHub utilizando la URL correspondiente o descargarlo como archivo ZIP.

Abrir una terminal desde la carpeta raíz del proyecto.

### 9.2. Iniciar PostgreSQL

Desde la raíz del repositorio:

```bash
docker compose up -d
```

Verificar el estado del contenedor:

```bash
docker compose ps
```

La configuración predeterminada utiliza PostgreSQL 16 y el puerto 5432.

### 9.3. Crear el entorno virtual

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

### 9.4. Instalar las dependencias

Con el entorno virtual activado:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 9.5. Configurar las variables de entorno

Crear un archivo `.env` a partir de `.env.example`.

#### Windows — PowerShell

```powershell
Copy-Item .env.example .env
```

#### Linux y macOS

```bash
cp .env.example .env
```

Editar el archivo `.env` y configurar las variables según el entorno local.

Las credenciales de PostgreSQL deben coincidir con las establecidas en `docker-compose.yml`.

### 9.6. Aplicar las migraciones

```bash
python manage.py migrate
```

Este comando crea o actualiza la estructura de la base de datos utilizando las migraciones del proyecto.

### 9.7. Cargar los datos de demostración

```bash
python manage.py cargar_datos_prueba
```

El comando prepara los datos necesarios para realizar demostraciones y pruebas del sistema, incluyendo usuarios, catálogo y registros operativos.

Para cargar específicamente el catálogo de demostración también está disponible:

```bash
python manage.py cargar_catalogo_demo
```

Los datos generados tienen fines exclusivamente académicos.

### 9.8. Ejecutar el servidor

```bash
python manage.py runserver
```

Abrir el navegador e ingresar a:

http://localhost:8000/

### 9.9. Ejecuciones posteriores

Desde la raíz del repositorio:

```bash
docker compose up -d
cd backend
```

Activar el entorno virtual correspondiente al sistema operativo y ejecutar:

```bash
python manage.py runserver
```

## 10. Variables de entorno

| Variable | Descripción |
|---|---|
| `DJANGO_SECRET_KEY` | Clave secreta de Django |
| `DJANGO_DEBUG` | Activa o desactiva el modo de depuración |
| `DJANGO_ALLOWED_HOSTS` | Hosts autorizados |
| `POSTGRES_DB` | Nombre de la base de datos |
| `POSTGRES_USER` | Usuario de PostgreSQL |
| `POSTGRES_PASSWORD` | Contraseña de PostgreSQL |
| `POSTGRES_HOST` | Dirección del servidor de base de datos |
| `POSTGRES_PORT` | Puerto de PostgreSQL |
| `CORS_ALLOWED_ORIGINS` | Orígenes permitidos para solicitudes CORS |
| `SILKROAD_CLAVE_DEMO` | Contraseña de los usuarios de demostración |
| `PAGO_SIMULADO_SECRETO` | Clave para firmar eventos de pago simulados |
| `GEMINI_API_KEY` | Clave de acceso a Google Gemini |
| `GEMINI_MODELO` | Modelos de Gemini en orden de preferencia |

### Consideraciones de seguridad

- El archivo `.env` no debe subirse al repositorio.
- No deben publicarse claves de Gemini ni credenciales reales.
- La clave secreta de Django debe ser aleatoria, suficientemente larga y de uso exclusivo para el entorno correspondiente.
- Las credenciales de Docker Compose son únicamente para desarrollo local.
- El modo de depuración debe desactivarse en un entorno productivo.
- Los usuarios y contraseñas de demostración no deben utilizarse en producción.

## 11. Usuarios de demostración

El comando `cargar_datos_prueba` permite crear cuentas para los distintos roles del sistema.

| Rol | Correo electrónico |
|---|---|
| Administrador | administrador@demo.silkroad.example |
| Cliente | cliente@demo.silkroad.example |
| Especialista | especialista@demo.silkroad.example |

La contraseña utilizada corresponde al valor de `SILKROAD_CLAVE_DEMO` establecido en el archivo `.env` al momento de crear las cuentas.

El valor de ejemplo proporcionado para desarrollo es `Demo12345!`.

Si las cuentas ya existen, el comando de carga conserva los registros existentes y no necesariamente modifica sus contraseñas.

También es posible crear un administrador manualmente:

```bash
python manage.py createsuperuser
```

## 12. Rutas principales

Con el servidor ejecutándose en `localhost:8000`:

| Ruta | Descripción |
|---|---|
| `/` | Página principal |
| `/servicios/` | Catálogo de servicios |
| `/tienda/` | Catálogo de productos |
| `/reservar/` | Reserva de citas |
| `/iniciar-sesion/` | Inicio de sesión |
| `/registro/` | Registro de clientes |
| `/recuperar-contrasena/` | Recuperación de contraseña |
| `/mis-citas/` | Consulta de citas propias |
| `/mis-pedidos/` | Historial de pedidos |
| `/carrito/` | Carrito de compras |
| `/checkout/` | Confirmación de compra |
| `/perfil/` | Perfil del usuario |
| `/direcciones/` | Gestión de direcciones |
| `/agenda/` | Agenda del especialista |
| `/panel/` | Panel administrativo |
| `/legal/` | Información legal |
| `/api/v1/` | Prefijo de la API REST |
| `/api/docs/` | Documentación Swagger |
| `/api/schema/` | Esquema OpenAPI |
| `/django-admin/` | Administración de Django |

Las operaciones protegidas requieren autenticación y los permisos correspondientes.

## 13. BeautyAdvisor Agent

BeautyAdvisor es el agente de inteligencia artificial integrado en SilkRoad Estética.

Su objetivo es facilitar la selección de horarios de atención mediante la interpretación de preferencias expresadas en lenguaje natural y la consulta de disponibilidad del establecimiento.

Por ejemplo:

> Necesito una cita para un tratamiento facial el próximo viernes por la tarde.

El agente utiliza herramientas controladas para consultar horarios y generar recomendaciones basadas en información del sistema.

### Integración

BeautyAdvisor se encuentra dentro del módulo:

```text
backend/apps/agente/
```

Sus principales interfaces son:

| Método | Endpoint |
|---|---|
| GET | `/api/v1/servicios/{id}/sugerencias` |
| POST | `/api/v1/servicios/{id}/asistente` |

### Configuración de Gemini

1. Obtener una clave de acceso mediante Google AI Studio: https://aistudio.google.com/
2. Abrir el archivo `backend/.env`.
3. Configurar la variable `GEMINI_API_KEY`.
4. Configurar los modelos disponibles mediante `GEMINI_MODELO`.
5. Reiniciar el servidor Django.

Ejemplo de configuración:

```dotenv
GEMINI_API_KEY=tu_clave_de_api
GEMINI_MODELO=gemini-3.5-flash-lite
```

El archivo `.env.example` incluye la configuración de modelos contemplada por el proyecto. Esta puede ajustarse según la disponibilidad del proveedor.

### Controles del agente

- Consulta de disponibilidad mediante herramientas autorizadas.
- Validación de los horarios recomendados.
- Restricciones sobre la entrada del usuario.
- Control de solicitudes.
- Manejo de errores del proveedor.
- Respaldo mediante reglas deterministas.
- Prohibición de crear, cancelar o modificar citas automáticamente.

Si Gemini no está disponible, el sistema utiliza el mecanismo de respaldo por reglas.

Las recomendaciones no garantizan una reserva: la disponibilidad se verifica nuevamente al confirmar la cita.

## 14. Proceso ETL

SilkRoad Estética incorpora un proceso ETL para importar y actualizar productos desde archivos CSV.

El proceso está disponible para administradores.

### Flujo de procesamiento

```mermaid
flowchart TD
    A["Archivo CSV"] --> B["Extract: lectura del archivo"]
    B --> C["Transform: normalización y validación"]
    C --> D["Vista previa"]
    D --> E["Filas válidas"]
    D --> F["Filas rechazadas"]
    F --> G["Reporte de errores"]
    E --> H["Confirmación administrativa"]
    H --> I["Load: carga transaccional"]
    I --> J["PostgreSQL"]
    I --> K["Movimientos de inventario y auditoría"]
```

### Formato del archivo

```csv
sku,nombre,categoria,precio,stock,umbral_minimo,activo
DEMO-001,Shampoo reparador,Cabello,8500,20,5,true
DEMO-002,Crema hidratante,Facial,12000,15,3,true
```

### Características

- Archivos CSV con codificación UTF-8.
- Separadores mediante coma o punto y coma.
- Tamaño máximo de 2 MiB.
- Validación de encabezados y campos obligatorios.
- Normalización del SKU.
- Detección de registros duplicados.
- Validación de precios y cantidades.
- Identificación del archivo mediante SHA-256.
- Creación o actualización de productos.
- Vista previa sin modificar el catálogo.
- Confirmación transaccional.
- Reporte de filas rechazadas.
- Registro de movimientos y auditoría.

### Endpoints

| Método | Endpoint |
|---|---|
| POST | `/api/v1/admin/importaciones` |
| GET | `/api/v1/admin/importaciones/{id}` |
| POST | `/api/v1/admin/importaciones/{id}/confirmar` |

El repositorio incluye un archivo para probar la importación:

[Archivo CSV de ejemplo](docs/importacion-ejemplo.csv)

El proceso puede demostrarse desde el panel administrativo.

## 15. DSL de horarios

El sistema incorpora un lenguaje de dominio específico (DSL) para configurar los horarios de atención, feriados, bloqueos e intervalos de disponibilidad.

Ejemplo:

```text
lunes a viernes 09:00-12:00, 13:00-18:00
sabado 09:00-14:00
domingo cerrado
feriado 2026-12-25 "Navidad"
bloqueo 2026-12-10 13:00-15:00 "Capacitación"
intervalo 15
```

El administrador puede validar el programa antes de aplicarlo.

Una configuración inválida no debe modificar los horarios existentes.

Cuando una modificación afecta citas previamente confirmadas, el sistema informa las citas afectadas sin cancelarlas automáticamente.

### Endpoints

| Método | Endpoint |
|---|---|
| GET | `/api/v1/admin/horario` |
| POST | `/api/v1/admin/horario/validar` |
| PUT | `/api/v1/admin/horario` |

La especificación completa está disponible en:

[Documentación del DSL](docs/dsl.md)

## 16. Pagos e inventario

El proyecto utiliza una pasarela de pagos simulada para demostrar el procesamiento de pedidos sin realizar transacciones financieras reales.

El sistema contempla:

- Creación de pedidos.
- Validación de precios y existencias.
- Reserva temporal de inventario.
- Procesamiento de pagos simulados.
- Validación de eventos firmados.
- Prevención de operaciones duplicadas.
- Liberación de reservas vencidas.
- Actualización de estados de pedidos y pagos.

### Tarjetas de prueba

| Número de prueba | Resultado simulado |
|---|---|
| `4242424242424242` | Aprobado |
| `4000000000000002` | Rechazado |
| `4000000000009995` | Pendiente |

No deben utilizarse números de tarjetas bancarias reales.

### Liberar reservas vencidas

La reserva temporal de inventario tiene una duración de 15 minutos.

Para procesar reservas vencidas:

```bash
python manage.py liberar_reservas_vencidas
```

En un entorno de ejecución continua, este comando puede programarse periódicamente.

La ejecución manual no implica que exista una tarea programada activa automáticamente.

## 17. Agenda del especialista

El especialista dispone de una interfaz destinada a consultar las citas que tiene asignadas.

La pantalla se encuentra en:

http://localhost:8000/agenda/

Sus responsabilidades incluyen:

- Consultar citas asignadas.
- Filtrar las citas.
- Consultar fechas, horarios y estados.
- Marcar una cita como atendida.
- Actualizar el estado de las reservas mediante la API.

### Endpoints

| Método | Endpoint |
|---|---|
| GET | `/api/v1/especialista/citas` |
| POST | `/api/v1/especialista/citas/{id}/atender` |

La autorización se controla en el backend, verificando el rol del usuario y la asignación de la cita.

## 18. Seguridad e integridad

El proyecto incorpora mecanismos orientados a proteger los datos y las operaciones:

- Autenticación mediante JWT.
- Tokens de acceso con vigencia de 30 minutos.
- Tokens de refresco con vigencia de siete días.
- Invalidación del token de refresco al cerrar sesión.
- Autorización basada en roles.
- Validación de propiedad y asignación de recursos.
- Protección de contraseñas mediante algoritmos de hash.
- Validación de entradas.
- Restricciones de integridad en PostgreSQL.
- Transacciones para operaciones críticas.
- Prevención de solapamientos de citas.
- Control de inventario.
- Idempotencia de operaciones de pago.
- Registro de auditoría.

La rotación automática de tokens de refresco se encuentra desactivada en la configuración vigente para evitar conflictos durante la renovación concurrente de sesiones.

El cierre de sesión invalida el token de refresco; un token de acceso emitido previamente puede continuar vigente hasta su expiración.

## 19. Pruebas y validación

Para ejecutar las pruebas automatizadas, ingresar a la carpeta `backend` y activar el entorno virtual.

```bash
python manage.py test
```

También pueden ejecutarse pruebas específicas por módulo:

```bash
python manage.py test apps.identidad
python manage.py test apps.citas
python manage.py test apps.agente
python manage.py test apps.catalogo
python manage.py test apps.pedidos
python manage.py test apps.administracion
python manage.py test apps.importacion
```

### Resultados registrados

La evidencia disponible en el repositorio reporta:

| Indicador | Resultado |
|---|---|
| Pruebas automatizadas | 62 |
| Pruebas exitosas | 62 |
| Fallos | 0 |
| Errores | 0 |
| Tiempo de ejecución registrado | 7.110 segundos |

Resultado registrado:

```text
Ran 66 tests in 17.031s

OK
```

También se registra una consulta exitosa al servicio real de Gemini:

```text
HTTP 200
origen: ia
modelo: gemini-3.5-flash-lite
```

Estos resultados corresponden a la ejecución almacenada en el repositorio y pueden variar según el entorno y las modificaciones posteriores.

El registro contiene además una advertencia relacionada con la longitud de la clave JWT de desarrollo. Se recomienda utilizar una clave secreta suficientemente larga y aleatoria.

Las pruebas automatizadas no sustituyen la validación manual de las interfaces, accesibilidad, diseño responsive y recorridos completos de usuario.

### Evidencias disponibles

- [Resultados de pruebas](docs/evidencias/pruebas.txt)
- [Carga de datos de demostración](docs/evidencias/carga-datos-demo.txt)
- [Vista previa del ETL](docs/evidencias/etl-vista-previa.png)
- [Importación ETL aplicada](docs/evidencias/etl-importacion-aplicada.png)

## 20. Documentación técnica

La documentación del proyecto comprende:

- Visión del producto.
- Actores y roles.
- Requerimientos funcionales y no funcionales.
- Historias de usuario.
- Casos de uso.
- Arquitectura C4.
- Modelo de datos.
- Documentación de BeautyAdvisor.
- Documentación del proceso ETL.
- Matriz general de trazabilidad.
- Registro de cambios.
- Manual de instalación y ejecución.
- Evidencias de pruebas.

### Documentos disponibles en el repositorio

| Documento | Ubicación |
|---|---|
| Guía del backend | [backend/README.md](backend/README.md) |
| Contrato API | [docs/api-contract.md](docs/api-contract.md) |
| DSL de horarios | [docs/dsl.md](docs/dsl.md) |
| Registro arquitectónico | [docs/registro-cambios-arquitectonicos.md](docs/registro-cambios-arquitectonicos.md) |
| Pendientes de Etapa 2 | [docs/pendientes-etapa-2.md](docs/pendientes-etapa-2.md) |
| Plan de Etapa 3 | [docs/plan-etapa-3.md](docs/plan-etapa-3.md) |
| Registro de uso de IA | [docs/uso-ia.md](docs/uso-ia.md) |
| Evidencias | [docs/evidencias/](docs/evidencias/) |

Las especificaciones deben mantenerse sincronizadas con el código y las decisiones arquitectónicas vigentes.

## 21. Solución de problemas frecuentes

### PostgreSQL no está disponible

Verificar el estado del contenedor:

```bash
docker compose ps
```

Consultar los registros:

```bash
docker compose logs db
```

Comprobar que las variables de conexión del archivo `.env` coincidan con la configuración de PostgreSQL.

### Dependencias no encontradas

Activar el entorno virtual y ejecutar:

```bash
pip install -r requirements.txt
```

### Tablas inexistentes o migraciones pendientes

```bash
python manage.py migrate
```

### No aparecen productos o servicios

```bash
python manage.py cargar_datos_prueba
```

También se puede utilizar el comando específico del catálogo:

```bash
python manage.py cargar_catalogo_demo
```

### BeautyAdvisor utiliza reglas en lugar de IA

Comprobar:

- La variable `GEMINI_API_KEY`.
- La disponibilidad de los modelos configurados.
- La conexión a Internet.
- Los registros del backend.
- Los límites del proveedor.

El respaldo por reglas constituye un comportamiento previsto cuando la inteligencia artificial no se encuentra disponible.

### Los usuarios demo no pueden iniciar sesión

Comprobar que `SILKROAD_CLAVE_DEMO` estaba configurada al crear las cuentas.

Si se requiere modificar la contraseña de una cuenta existente:

```bash
python manage.py changepassword especialista@demo.silkroad.example
```

### Cambios en CSS o JavaScript no visibles

Realizar una recarga completa del navegador mediante:

```text
Ctrl + F5
```

### Detener el entorno

Detener el servidor Django con `Ctrl + C`.

Desde la raíz del repositorio:

```bash
docker compose down
```

Este comando conserva el volumen de datos de PostgreSQL.

## 22. Limitaciones y alcance académico

SilkRoad Estética es un producto desarrollado con fines académicos.

Entre sus limitaciones se encuentran:

- Procesamiento de pagos mediante simulación.
- Dependencia de la disponibilidad de Google Gemini para las funciones de IA.
- Uso de datos y credenciales de demostración.
- Ausencia de integración real con facturación electrónica.
- Ausencia de aplicaciones móviles nativas.
- Ausencia de gestión multi-sucursal.
- Necesidad de validaciones adicionales antes de un despliegue productivo.

La configuración de desarrollo no debe utilizarse directamente en un entorno comercial.

## 23. Evolución del proyecto

Durante las diferentes etapas se desarrollaron y actualizaron los siguientes elementos:

- Análisis del problema y definición de requerimientos.
- Diseño arquitectónico y modelo de datos.
- Construcción del prototipo.
- Implementación modular del backend.
- Integración del frontend con la API REST.
- Incorporación del DSL.
- Implementación de reservas y pedidos.
- Procesamiento ETL.
- Integración de BeautyAdvisor con inteligencia artificial.
- Incorporación de la agenda del especialista.
- Corrección de defectos.
- Ampliación de pruebas automatizadas.
- Actualización de la documentación técnica.

Las decisiones significativas y su justificación se mantienen en el registro de cambios arquitectónicos y el plan de Etapa 3.

## 24. Contexto académico

Proyecto desarrollado para el curso de Diseño y Arquitectura de Software del Tecnológico de Costa Rica.

**Etapa 3 — Integración, validación y presentación del producto.**

**Año:** 2026.

---

SilkRoad Estética — Plataforma web para la gestión integral de servicios de estética.
