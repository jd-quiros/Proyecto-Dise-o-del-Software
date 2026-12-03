
# Registro de cambios arquitectónicos - Etapa 3

**Proyecto:** SilkRoad Estética  
**Institución:** Tecnológico de Costa Rica  
**Versión documental:** 2.0  
**Fecha de actualización:** 01/12/2026  
**Estado:** Actualizado para revisión final del equipo.

## 1. Propósito

Este registro documenta las diferencias entre la arquitectura y las especificaciones de la Etapa 1, el prototipo desarrollado durante la Etapa 2 y el producto integrado de la Etapa 3.

Cada cambio incluye su motivación, impacto sobre el sistema y documentación relacionada.

El propósito es mantener la trazabilidad de las decisiones arquitectónicas, justificar las modificaciones realizadas durante el desarrollo y garantizar la consistencia entre las especificaciones y el código fuente.

Se conservan los identificadores y fechas originales de las decisiones registradas en etapas anteriores.

## 2. Resumen de cambios arquitectónicos

| ID | Fecha original | Cambio | Componente | Documentación relacionada |
|---|---|---|---|---|
| RCA-01 | 12/11/2026 | Adopción de Django, DRF, Django Templates y PostgreSQL | Sistema completo | Requerimientos, Visión, Arquitectura |
| RCA-02 | 12/11/2026, actualizado 21/11/2026 | Frontend integrado mediante plantillas y consumo de API REST con JWT | Core, Identidad | Arquitectura C4, Contrato API |
| RCA-03 | 12/11/2026 | Pasarela de pagos simulada detrás de un adaptador | Pagos, Pedidos | ADR-003, RF-14, RF-15 |
| RCA-04 | 12/11/2026 | DSL de horarios dentro del módulo de Administración | Administración, Citas | RF-22, CU-13, Modelo de datos |
| RCA-05 | 12/11/2026 | Correo mediante adaptador de consola para desarrollo | Identidad, Notificaciones | Arquitectura, RF-24 |
| RCA-06 | 12/11/2026 | Migraciones de Django como fuente de verdad del esquema | Persistencia | Modelo de datos |
| RCA-07 | 12/11/2026 | Reserva temporal de inventario durante 15 minutos | Inventario, Pagos | ADR-003, RF-16 |
| RCA-08 | 20/11/2026 | Restricciones de citas, identidad e importación transaccional | Citas, Identidad, Importación | Modelo de datos, Contrato API |
| RCA-09 | Etapa 3 | Integración de BeautyAdvisor con Google Gemini | Agente, Citas | RF-27, HU-04, CU-21 |
| RCA-10 | Etapa 3 | Desactivación de la rotación automática del token de refresco | Identidad, Core | RF-06, RNF de seguridad |
| RCA-11 | Etapa 3 | Incorporación de la agenda del especialista | Core, Citas | RF-12, HU-15, CU-10, CU-11 |
| RCA-12 | Etapa 3 | Integración de interfaces con datos reales y corrección de defectos | Core, Identidad, Pedidos | Requerimientos, Casos de uso, Evidencias |

---

## RCA-01 - Stack tecnológico

**Fecha original:** 12/11/2026.

### Situación inicial

El RNF-17 de la Etapa 1 contemplaba un stack tecnológico basado en Next.js, TypeScript, Node.js, PostgreSQL y un ORM, sujeto a una decisión técnica posterior.

La arquitectura también identificaba Django como una alternativa viable.

### Decisión inicial de Etapa 2

Se seleccionó Django y Django REST Framework para el backend, PostgreSQL para persistencia y React como alternativa inicial para el frontend.

### Decisión vigente

El producto utiliza las siguientes tecnologías:

- Python.
- Django 5.2 LTS.
- Django REST Framework.
- Django Templates.
- HTML5.
- CSS3.
- JavaScript.
- PostgreSQL 16.
- Django ORM.
- Simple JWT.
- Google Gen AI SDK.

React no forma parte de la implementación final.

El frontend se encuentra dentro de la aplicación Django `core` y consume las operaciones del backend mediante solicitudes a la API REST.

### Justificación

El equipo cuenta con experiencia en Python.

Django proporciona componentes integrados de autenticación, administración, persistencia y migraciones, reduciendo el esfuerzo necesario para desarrollar el producto.

La utilización de plantillas Django permite entregar la interfaz sin depender de una segunda aplicación web ni de una herramienta adicional de compilación.

PostgreSQL se mantiene debido a sus capacidades de integridad, transacciones y restricciones de exclusión utilizadas en las citas.

### Impacto

- Se mantiene la arquitectura monolítica modular.
- Se elimina la necesidad de desplegar un frontend React independiente.
- Se conserva la separación lógica entre presentación y negocio.
- Se simplifica la instalación del producto.
- Se actualiza el RNF-17.
- Se actualizan los diagramas C4 y la visión tecnológica.

### Evidencia en el repositorio

- `backend/requirements.txt`
- `backend/config/settings.py`
- `backend/apps/core/`
- `docker-compose.yml`

---

## RCA-02 - Frontend integrado y consumo de la API REST

**Fecha original:** 12/11/2026.

**Actualización anterior:** 21/11/2026.

### Situación inicial

La arquitectura de la Etapa 1 contemplaba una separación lógica entre la interfaz web y los servicios del backend.

Inicialmente se consideró implementar el frontend como una aplicación React independiente.

### Decisión vigente

La interfaz se implementa mediante plantillas Django, HTML, CSS y JavaScript.

Las páginas se sirven desde el mismo proyecto Django y las operaciones de negocio se consultan mediante la API REST.

El frontend reutiliza un cliente común ubicado en:

`backend/apps/core/static/core/js/api.js`

Este componente centraliza:

- Solicitudes HTTP.
- Incorporación de tokens de acceso.
- Renovación de tokens.
- Manejo de sesiones.
- Tratamiento de errores.
- Actualización de elementos comunes de navegación.

Las pantallas no acceden directamente a las tablas de PostgreSQL.

### Autenticación

El sistema utiliza JWT mediante Simple JWT.

- Token de acceso con vigencia de 30 minutos.
- Token de refresco con vigencia de siete días.
- Token de acceso mantenido en memoria del navegador.
- Token de refresco almacenado en `localStorage`.
- Renovación de acceso al cargar páginas cuando corresponde.
- Invalidación explícita del token de refresco al cerrar sesión.

La política de rotación automática fue modificada durante la Etapa 3, según RCA-10.

### Justificación

La integración mediante plantillas permite reducir la complejidad operativa y reutilizar la infraestructura de Django.

La separación lógica se conserva porque la presentación continúa utilizando interfaces REST para ejecutar las operaciones del sistema.

### Impacto

- Menor complejidad de instalación.
- Despliegue conjunto de frontend y backend.
- Reutilización del cliente HTTP.
- Manejo centralizado de autenticación.
- Actualización de los diagramas C4 de contenedores y componentes.
- Eliminación de referencias a React en la documentación vigente.

### Consideraciones de seguridad

El almacenamiento del token de refresco en `localStorage` constituye una decisión de implementación del entorno académico.

Debe evitarse la ejecución de contenido JavaScript no confiable, debido al riesgo de exposición de tokens ante vulnerabilidades XSS.

La autorización efectiva se mantiene en el backend.

### Evidencia

- `backend/apps/core/templates/core/`
- `backend/apps/core/static/core/js/api.js`
- `backend/apps/core/static/core/js/cuenta.js`
- `backend/config/urls.py`

---

## RCA-03 - Pasarela de pagos simulada

**Fecha original:** 12/11/2026.

### Situación inicial

La arquitectura contempla una pasarela de pagos externa con eventos verificados mediante webhooks.

Los requerimientos originales incluyen:

- Pago con tarjeta.
- SINPE Móvil con comprobante.
- Pago contra entrega.

### Decisión vigente

Se implementa una pasarela de pagos simulada mediante un adaptador interno del módulo de Pagos.

La simulación permite representar los siguientes resultados:

- Pago aprobado.
- Pago rechazado.
- Pago pendiente.

El procesamiento utiliza eventos simulados firmados mediante HMAC-SHA256.

Actualmente, el checkout admite el método `tarjeta`.

Los métodos SINPE Móvil y contra entrega permanecen fuera del alcance implementado de esta versión.

### Alternativas consideradas

Durante el desarrollo se consideraron:

- Integración con una pasarela externa.
- Uso de servicios en modo de pruebas.
- Confirmación manual de SINPE Móvil.
- Pago en el establecimiento.
- Implementación de una pasarela simulada.

Se seleccionó la simulación para reducir dependencias externas y garantizar una demostración controlada del proceso.

### Justificación

La pasarela simulada permite demostrar:

- Creación de pedidos.
- Validación de pagos.
- Verificación de eventos.
- Idempotencia.
- Gestión de estados.
- Integración con inventario.
- Liberación de reservas.
- Registro de operaciones.

No requiere realizar transacciones financieras reales.

### Impacto

- El producto no procesa cobros bancarios reales.
- Se mantiene la separación entre el dominio y el adaptador de pago.
- Una futura integración bancaria requeriría implementar y validar el adaptador correspondiente.
- Los métodos de pago no implementados deben identificarse como limitaciones.
- Se actualiza el alcance de RF-14 y RF-15.

### Evidencia

- `backend/apps/pagos/`
- `backend/apps/pedidos/`
- `backend/apps/inventario/`
- `docs/api-contract.md`
- `docs/evidencias/pruebas.txt`

---

## RCA-04 - DSL de horarios

**Fecha original:** 12/11/2026.

### Situación inicial

La Etapa 1 solicitaba incorporar un lenguaje de dominio específico, pero su gramática y aplicación no se habían definido completamente.

El RF-22 establece la necesidad de administrar horarios, feriados y bloqueos.

### Decisión vigente

Se incorpora un DSL especializado en la configuración de horarios del establecimiento.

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

El procesamiento interpreta las instrucciones y genera los registros utilizados por los servicios de disponibilidad.

### Integración

El DSL se integra con:

- Administración.
- Citas.
- Disponibilidad.
- BeautyAdvisor.
- Persistencia de horarios y bloqueos.

### Reglas de procesamiento

- La validación no modifica los registros persistidos.
- Los programas inválidos no se aplican.
- Las modificaciones válidas se procesan de forma transaccional.
- Se preservan los bloqueos manuales según las reglas del sistema.
- Las citas existentes afectadas se reportan.
- Las citas confirmadas no se cancelan automáticamente.

### Justificación

El DSL se relaciona directamente con el flujo principal del negocio.

Permite expresar reglas operativas de forma comprensible y mantener centralizada la disponibilidad que utilizan las citas y BeautyAdvisor.

Se descartó utilizar un DSL de promociones debido a que los cupones y promociones se encontraban fuera del alcance del MVP.

### Impacto sobre el modelo de datos

Se incorporó la entidad `CONFIGURACION_HORARIO`, que permite conservar información de la configuración aplicada.

También se incorporó el atributo `origen` en `BLOQUEO_AGENDA` para distinguir bloqueos generados mediante DSL y bloqueos manuales.

### Evidencia

- `backend/apps/administracion/horario_dsl/`
- `backend/apps/administracion/`
- `backend/apps/citas/`
- `docs/dsl.md`
- `docs/api-contract.md`

### Trazabilidad

- RF-22.
- HU-11.
- CU-13.
- ADR-004.

---

## RCA-05 - Notificaciones y correo de consola

**Fecha original:** 12/11/2026.

### Situación inicial

La arquitectura contemplaba la utilización de un proveedor externo para el envío de notificaciones.

Entre los canales considerados se encontraban:

- Correo electrónico.
- SMS.
- WhatsApp.

### Decisión vigente

El entorno de desarrollo utiliza el backend de correo de consola de Django.

Esta configuración permite visualizar mensajes de correo en la terminal donde se ejecuta el servidor.

Durante la Etapa 3 se conectó la recuperación de contraseña con las operaciones del backend.

El flujo genera un código de recuperación que puede consultarse mediante el correo de consola en el entorno académico.

El módulo de Notificaciones permanece dentro de la estructura arquitectónica, pero no expone endpoints REST propios en la versión revisada.

### Justificación

El uso de correo de consola permite verificar el flujo de recuperación de contraseña sin depender de credenciales de un proveedor externo.

También reduce la complejidad de instalación y demostración.

### Impacto

- No se requiere un servidor SMTP para la demostración local.
- El envío real de correo requiere configuración adicional.
- No se acredita la integración de WhatsApp o SMS.
- No se acredita un sistema completo de recordatorios automáticos.
- RF-24 debe documentarse según el alcance efectivamente implementado.

La existencia de modelos o componentes de notificaciones no demuestra por sí sola la ejecución completa de todos los casos de uso asociados.

### Evidencia

- `backend/config/settings.py`
- `backend/apps/identidad/`
- `backend/apps/notificaciones/`
- `backend/apps/core/static/core/js/cuenta.js`
- `docs/plan-etapa-3.md`

---

## RCA-06 - Migraciones como fuente de verdad del esquema

**Fecha original:** 12/11/2026.

### Situación inicial

El modelo de datos de la Etapa 1 definió las entidades, relaciones, índices y restricciones propuestas para el sistema.

Posteriormente, estas definiciones debían trasladarse a la implementación.

### Decisión vigente

Las migraciones de Django constituyen la fuente de verdad del esquema físico de PostgreSQL.

Los modelos representan la estructura persistente del sistema.

Las migraciones permiten:

- Crear la base de datos.
- Aplicar cambios de estructura.
- Mantener un historial de modificaciones.
- Reproducir el entorno de pruebas.
- Conservar la consistencia entre instalaciones.

Las restricciones que requieren características específicas de PostgreSQL se implementan mediante mecanismos como:

- `ExclusionConstraint`.
- Restricciones de unicidad.
- Restricciones de comprobación.
- Índices.
- Migraciones específicas.
- Extensión `btree_gist`.

### Archivo SQL

El repositorio incluye `schema.sql` como representación del esquema.

Este archivo debe mantenerse sincronizado con las migraciones vigentes.

No sustituye el procedimiento normal de instalación:

```bash
python manage.py migrate
```

### Justificación

Mantener las migraciones como fuente principal evita que existan dos versiones independientes del esquema que puedan desincronizarse.

### Impacto

- Mayor reproducibilidad.
- Control de versiones de la estructura de datos.
- Integridad consistente entre instalaciones.
- Necesidad de regenerar el archivo SQL cuando cambien las migraciones.
- Actualización del documento de modelo de datos.

### Evidencia

- `schema.sql`
- `backend/apps/*/models.py`
- `backend/apps/*/migrations/`
- `docs/evidencias/carga-datos-demo.txt`

La existencia del archivo SQL no sustituye la comprobación de su correspondencia exacta con las migraciones finales.

---

## RCA-07 - Reserva temporal de inventario

**Fecha original:** 12/11/2026.

### Situación inicial

El ADR-003 contemplaba reservar existencias durante el procesamiento de un pago pendiente.

La duración de esta reserva no se había definido completamente.

### Decisión vigente

Se establece una reserva temporal de inventario de 15 minutos.

Durante el procesamiento del checkout, las existencias requeridas quedan reservadas mientras se determina el resultado del pago.

Se incorpora un comando de Django para procesar reservas vencidas:

```bash
python manage.py liberar_reservas_vencidas
```

El proceso permite liberar las cantidades reservadas y actualizar los estados relacionados cuando corresponde.

### Ejecución programada

El comando puede ejecutarse periódicamente mediante un mecanismo externo de planificación.

Por ejemplo, mediante cron en Linux.

La existencia del comando no implica que exista una tarea programada activa automáticamente.

### Justificación

La reserva temporal reduce la posibilidad de vender las mismas existencias a diferentes clientes durante el procesamiento del pago.

También evita mantener productos reservados indefinidamente por operaciones que no se completaron.

### Impacto

- Incorporación de reglas de expiración.
- Coordinación entre inventario, pedidos y pagos.
- Necesidad de operaciones transaccionales.
- Necesidad de ejecutar periódicamente el mecanismo de liberación.
- Mayor consistencia de las existencias disponibles.

### Evidencia

- `backend/apps/inventario/`
- `backend/apps/pedidos/`
- `backend/apps/pagos/`
- `backend/apps/pagos/management/commands/liberar_reservas_vencidas.py`

### Trazabilidad

- RF-14.
- RF-15.
- RF-16.
- ADR-003.

---

## RCA-08 - Integridad de citas, identidad e importaciones

**Fecha original:** 20/11/2026.

### Situación inicial

La arquitectura y el modelo de datos definieron reglas destinadas a evitar inconsistencias durante operaciones críticas.

Durante la implementación fue necesario trasladar estas reglas a mecanismos concretos de persistencia y aplicación.

### Integridad de citas

PostgreSQL aplica restricciones de exclusión para impedir el solapamiento de citas confirmadas.

Las restricciones consideran:

- El servicio reservado.
- El especialista asignado, cuando corresponde.
- El intervalo de tiempo de la cita.
- El estado de la cita.

Los intervalos incluyen el instante de inicio y excluyen el instante final.

Esto permite reservar citas consecutivas sin generar un conflicto entre ellas.

La disponibilidad también se valida desde la lógica de aplicación antes de confirmar una reserva.

### Identidad

La entidad `identidad.Usuario` integra la información del usuario con los mecanismos de autenticación de Django.

Los permisos se controlan mediante:

- Autenticación.
- Rol del usuario.
- Estado activo de la cuenta.
- Propiedad de recursos.
- Asignación de citas.

### Importación de productos

Se establece un proceso ETL dividido en dos operaciones principales:

1. Carga del archivo y generación de una vista previa.
2. Confirmación y aplicación de las filas aceptadas.

La vista previa registra:

- Huella SHA-256.
- Filas del archivo.
- Datos normalizados.
- Registros aceptados.
- Registros rechazados.
- Errores de validación.

La confirmación procesa las filas válidas mediante una transacción.

Las filas rechazadas no modifican el catálogo.

Si el stock entrante resulta incompatible con las cantidades reservadas, se impide la aplicación de la carga.

### Justificación

La separación entre validación y confirmación permite detectar inconsistencias antes de modificar los datos del sistema.

Las restricciones de PostgreSQL complementan las validaciones del backend.

### Impacto

- Prevención de solapamientos de citas.
- Mayor integridad referencial.
- Control de acceso por propiedad.
- Importación reproducible.
- Registro de errores.
- Trazabilidad de movimientos de inventario.
- Auditoría de operaciones relevantes.

### Evidencia

- `backend/apps/citas/`
- `backend/apps/identidad/`
- `backend/apps/importacion/`
- `backend/apps/inventario/`
- `docs/evidencias/etl-vista-previa.png`
- `docs/evidencias/etl-importacion-aplicada.png`

### Trazabilidad

- RF-08.
- RF-09.
- RF-10.
- RF-20.
- RF-25.
- RF-26.
- RF-28.
- CU-20.

---

## RCA-09 - Integración de BeautyAdvisor con inteligencia artificial

**Etapa de incorporación:** Etapa 3.

### Situación anterior

BeautyAdvisor funcionaba mediante reglas deterministas que consultaban la disponibilidad del establecimiento y proponían horarios alternativos.

Este mecanismo permitía realizar recomendaciones, pero no interpretaba preferencias expresadas mediante lenguaje natural.

### Decisión vigente

Se incorpora Google Gemini mediante el SDK `google-genai`.

BeautyAdvisor utiliza el modelo de inteligencia artificial para interpretar las preferencias del usuario y decidir qué herramientas de disponibilidad consultar.

El mecanismo determinista anterior se conserva como respaldo.

### Componentes

- `apps/agente/asistente.py`: integración con Gemini y herramientas.
- `apps/agente/services.py`: servicios deterministas.
- `apps/agente/views.py`: interfaces REST.
- `apps/agente/urls.py`: rutas del agente.
- `apps/agente/tests/test_asistente.py`: pruebas automatizadas.

### Interfaces

| Método | Endpoint | Propósito |
|---|---|---|
| GET | `/api/v1/servicios/{id}/sugerencias` | Recomendaciones mediante reglas |
| POST | `/api/v1/servicios/{id}/asistente` | Recomendaciones mediante lenguaje natural |

### Flujo arquitectónico

```mermaid
flowchart TD
    U["Preferencias del usuario"]
    API["API REST"]
    A["BeautyAdvisor"]
    G["Google Gemini"]
    T["Herramientas controladas"]
    C["Servicios de disponibilidad"]
    DB["PostgreSQL"]
    V["Validación de recomendaciones"]
    R["Respaldo por reglas"]
    S["Respuesta al usuario"]

    U --> API
    API --> A
    A --> G
    G --> T
    T --> C
    C --> DB
    C --> T
    T --> G
    G --> V
    V --> S
    V -->|"Opciones inválidas"| R
    G -->|"Fallo del proveedor"| R
    R --> C
    R --> S
```

### Herramientas disponibles

El agente dispone de dos herramientas controladas:

- `consultar_disponibilidad(fecha)`
- `sugerir_cercanos(fecha, hora)`

Estas herramientas consultan información del servicio seleccionado.

No permiten crear, modificar ni cancelar citas.

### Controles

| Control | Configuración |
|---|---|
| Longitud máxima del texto | 300 caracteres |
| Consultas | 10 por minuto por usuario o IP |
| Opciones máximas | 3 |
| Llamadas remotas de herramientas | Hasta 6 |
| Horizonte de consulta de herramientas | Hasta 30 días |
| Tiempo configurado por modelo | 12 segundos |
| Presupuesto configurado de intentos | 30 segundos |

Las opciones generadas deben haber sido obtenidas mediante una herramienta autorizada.

Antes de responder, el sistema verifica nuevamente que las opciones continúen disponibles.

El texto del usuario se delimita dentro de las instrucciones del agente para reducir la posibilidad de que instrucciones externas alteren su propósito.

Estos controles mitigan riesgos, pero no garantizan inmunidad absoluta frente a entradas maliciosas.

### Respaldo por reglas

El agente utiliza el mecanismo determinista cuando corresponde, por ejemplo:

- Ausencia de una clave de Gemini.
- Error de conexión.
- Agotamiento de cuota.
- Modelo no disponible.
- Respuesta inválida.
- Opciones no verificables.
- Agotamiento del presupuesto de intentos.

La respuesta identifica si las recomendaciones proceden de IA o de reglas.

### Datos enviados al proveedor externo

La integración utiliza:

- Nombre del servicio.
- Duración del servicio.
- Fechas y horarios disponibles.
- Texto introducido por el usuario.

No se incorporan deliberadamente credenciales, perfiles de usuario, direcciones ni información bancaria en las herramientas del agente.

Sin embargo, el texto libre podría contener información personal introducida por el propio usuario.

Por ello, no se debe introducir información sensible en el asistente.

### Configuración

La integración utiliza variables de entorno:

- `GEMINI_API_KEY`.
- `GEMINI_MODELO`.
- `GEMINI_TIEMPO_MAXIMO_MS`.
- `GEMINI_TIEMPO_POR_MODELO_MS`.

La clave no debe publicarse en el repositorio.

### Justificación

La incorporación de inteligencia artificial permite interpretar solicitudes expresadas de forma natural y seleccionar dinámicamente herramientas de consulta.

La combinación de IA con servicios internos evita depender exclusivamente del conocimiento generado por el modelo.

La validación posterior reduce la posibilidad de recomendar horarios inexistentes.

El respaldo mantiene disponible la funcionalidad básica ante errores del proveedor.

### Impacto

- Incorporación de una dependencia externa.
- Actualización del contexto C4.
- Nuevas interfaces de integración.
- Dependencia de conexión y cuota para las respuestas de IA.
- Nuevos escenarios de pruebas.
- Actualización del contrato API.
- Actualización de la documentación del agente.
- Actualización de requerimientos y trazabilidad.

### Limitaciones

- El agente opera sobre un servicio seleccionado.
- No realiza reservas automáticamente.
- No garantiza interpretar correctamente todas las expresiones ambiguas.
- Depende de la disponibilidad del proveedor.
- No sustituye las validaciones del módulo de citas.
- Una recomendación no constituye una reserva confirmada.

### Evidencia

- `backend/apps/agente/asistente.py`
- `backend/apps/agente/services.py`
- `backend/apps/agente/tests/test_asistente.py`
- `backend/config/settings.py`
- `backend/.env.example`
- `docs/evidencias/pruebas.txt`

El registro de pruebas incluye una consulta al proveedor real con respuesta HTTP 200, origen `ia` y modelo `gemini-3.5-flash-lite`.

### Trazabilidad

- RF-08.
- RF-27.
- HU-04.
- CU-04.
- CU-21.

---

## RCA-10 - Renovación de sesiones sin rotación automática

**Etapa de incorporación:** Etapa 3.

### Situación anterior

La configuración inicial de JWT permitía la rotación automática de tokens de refresco.

Cuando el frontend realizaba varias solicitudes o cambiaba rápidamente de página, podían producirse solicitudes concurrentes de renovación.

El navegador podía conservar un token que ya había sido invalidado por una renovación anterior.

### Problema identificado

El defecto D-05 documenta el cierre inesperado de sesión durante la navegación.

### Decisión vigente

Se desactiva la rotación automática del token de refresco.

Configuración:

```python
SIMPLE_JWT = {
    # Otras opciones de configuración.
    "ROTATE_REFRESH_TOKENS": False,
    "BLACKLIST_AFTER_ROTATION": False,
}
```

Se conserva la invalidación explícita del token de refresco durante el cierre de sesión.

Además, el cliente JavaScript centraliza las renovaciones concurrentes dentro de una misma página para compartir una solicitud de renovación cuando corresponde.

### Vigencia de tokens

| Token | Duración |
|---|---|
| Acceso | 30 minutos |
| Refresco | 7 días |

### Justificación

La modificación reduce los conflictos de renovación observados durante la navegación entre páginas y solicitudes simultáneas.

### Impacto positivo

- Mayor estabilidad de sesiones.
- Menor frecuencia de cierres inesperados.
- Manejo centralizado de renovación.
- Reducción de conflictos entre solicitudes concurrentes.

### Riesgos y compromisos

Un token de refresco válido puede reutilizarse hasta su expiración o invalidación.

Por ello, se mantienen las siguientes consideraciones:

- Evitar la exposición del token.
- Invalidarlo explícitamente durante el cierre de sesión.
- Utilizar una clave de firma suficientemente segura.
- Mantener controles contra vulnerabilidades XSS.
- Considerar mecanismos adicionales de protección para producción.

El cierre de sesión no invalida necesariamente los tokens de acceso previamente emitidos.

Estos pueden continuar vigentes hasta su expiración.

### Evidencia

- `backend/config/settings.py`
- `backend/apps/core/static/core/js/api.js`
- `backend/apps/identidad/`
- `docs/plan-etapa-3.md`, defecto D-05.

### Trazabilidad

- RF-06.
- RF-26.
- HU-03.
- CU-03.
- Requerimientos no funcionales de seguridad.

---

## RCA-11 - Agenda del especialista

**Etapa de incorporación:** Etapa 3.

### Situación anterior

El sistema contemplaba el rol especialista y los casos de uso asociados a la consulta y atención de citas.

El backend disponía de interfaces para estas operaciones, pero inicialmente no existía una pantalla específica que permitiera demostrar el flujo completo desde el frontend.

### Decisión vigente

Se incorpora la interfaz web:

`/agenda/`

Esta pantalla permite al especialista consultar las citas asignadas y solicitar el registro de su atención.

Se integra utilizando la arquitectura existente de Django Templates, JavaScript y API REST.

### Interfaces utilizadas

| Método | Endpoint |
|---|---|
| GET | `/api/v1/especialista/citas` |
| POST | `/api/v1/especialista/citas/{id}/atender` |

### Archivos incorporados

- `backend/apps/core/templates/core/agenda.html`
- `backend/apps/core/static/core/css/agenda.css`
- `backend/apps/core/static/core/js/agenda.js`

### Archivos modificados

- `backend/config/urls.py`
- `backend/apps/core/static/core/js/api.js`
- `backend/apps/core/static/core/js/cuenta.js`

### Flujo de operación

```mermaid
flowchart TD
    A["Inicio de sesión"]
    B["Validación de identidad y rol"]
    C["Agenda del especialista"]
    D["Consulta de citas asignadas"]
    E["Selección de cita confirmada"]
    F["Confirmación de atención"]
    G["Validación en el backend"]
    H["Actualización del estado"]
    I["Actualización de la interfaz"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
```

### Seguridad

La autorización se mantiene en el backend.

Se verifica:

- Autenticación.
- Rol especialista.
- Estado activo del usuario.
- Asignación de la cita.
- Estado válido de la cita.

La interfaz no sustituye las validaciones del servidor.

### Justificación

La implementación de una pantalla específica permite completar el recorrido funcional del especialista y demostrar la integración entre los componentes de presentación, identidad y citas.

No se requiere crear un nuevo contenedor arquitectónico ni duplicar la lógica de negocio.

### Impacto

- Integración del rol especialista con la interfaz web.
- Redirección de navegación según el rol.
- Reutilización de endpoints existentes.
- Actualización de la documentación de interfaces.
- Actualización de la matriz de trazabilidad.
- Incorporación de escenarios de validación funcional.

### Estado de validación

El código de la agenda se encuentra incorporado en la versión revisada del repositorio.

La validación funcional de la interfaz, incluyendo pruebas manuales y capturas, debe quedar respaldada mediante las evidencias correspondientes.

### Trazabilidad

- RF-12.
- RF-25.
- RF-26.
- HU-15.
- CU-10.
- CU-11.
- Tarea B1 del plan de Etapa 3.

---

## RCA-12 - Integración del frontend y corrección de defectos

**Etapa de incorporación:** Etapa 3.

### Situación anterior

El prototipo contenía interfaces con datos estáticos, contadores fijos y operaciones que todavía no estaban conectadas completamente al backend.

Esta situación generaba diferencias entre las funcionalidades visibles y las operaciones reales del sistema.

### Decisión vigente

Las pantallas deben consumir información real del backend y presentar únicamente funcionalidades correspondientes al alcance implementado.

Se eliminan datos estáticos que puedan confundirse con información persistida.

También se corrigen problemas de navegación, autorización, recuperación de contraseña y carga de datos.

### Principales cambios

| Defecto | Cambio incorporado | Componentes |
|---|---|---|
| D-01 | Perfil conectado a GET y PATCH de identidad | Core, Identidad |
| D-02 | Direcciones conectadas al CRUD existente | Core, Pedidos |
| D-03 | Contadores calculados desde datos reales | Core, Citas |
| D-04 | Navegación de cuenta accesible en celular | Core |
| D-05 | Renovación JWT sin rotación automática | Core, Identidad |
| D-06 | Corrección del indicador de navegación | Core |
| D-07 | Mensajes claros de acceso denegado | Core, Administración |
| D-08 | Pedidos demo con líneas y montos coherentes | Core, Pedidos |
| D-09 | Botones conectados al carrito persistente | Core, Pedidos |
| D-10 | Contador de carrito conectado a la información real | Core, Pedidos |
| D-11 | Recuperación de contraseña conectada al backend | Core, Identidad |
| D-12 | Enlaces legales y cierre de sesión funcionales | Core |
| D-13 | Eliminación de promesas y textos de prototipo | Core |

### Integración de identidad

Se incorpora la actualización de perfil mediante:

`PATCH /api/v1/auth/yo`

La consulta de información de la cuenta utiliza:

`GET /api/v1/auth/yo`

Esto permite obtener y modificar los datos correspondientes al usuario autenticado.

### Integración de direcciones

Las direcciones se gestionan mediante las operaciones del backend, conservando las verificaciones de propiedad.

### Integración del carrito

El contador y las operaciones de carrito utilizan la información persistida del usuario.

Se eliminan los contadores ficticios del prototipo.

### Datos de demostración

El comando:

```bash
python manage.py cargar_datos_prueba
```

permite preparar el entorno de demostración, incluyendo el catálogo y los registros operativos.

Se incorpora la corrección de pedidos demo sin productos y la conservación de totales coherentes.

El registro de carga documenta una ejecución con 160 registros desde una base vacía.

### Justificación

Las correcciones permiten reducir la diferencia entre el prototipo visual y el producto funcional.

La información presentada debe corresponder con los datos reales obtenidos mediante las interfaces del sistema.

### Impacto

- Mayor consistencia entre frontend y backend.
- Eliminación de datos ficticios de presentación.
- Mejora de la navegación.
- Mejor tratamiento de errores.
- Integración de operaciones previamente desconectadas.
- Mayor reproducibilidad de los datos de prueba.
- Actualización de documentación y evidencias.

### Consideraciones responsive

Se incorporan correcciones de navegación móvil.

La revisión específica de tienda, reserva, carrito y panel entre 320 y 375 píxeles corresponde a la tarea B5.

Su cumplimiento debe acreditarse mediante pruebas y capturas reales.

### Evidencia

- `backend/apps/core/`
- `backend/apps/identidad/`
- `backend/apps/pedidos/`
- `backend/apps/comun/tests/test_permisos.py`
- `backend/apps/core/tests/test_carga_demo.py`
- `docs/plan-etapa-3.md`
- `docs/evidencias/carga-datos-demo.txt`
- `docs/evidencias/pruebas.txt`

---

## 3. Evolución arquitectónica entre etapas

| Aspecto | Etapa 1 | Etapa 2 | Etapa 3 |
|---|---|---|---|
| Arquitectura | Propuesta modular | Monolito modular | Monolito modular integrado |
| Backend | Alternativas tecnológicas | Django y DRF | Django y DRF |
| Frontend | Aplicación web propuesta | Django Templates y JavaScript | Interfaz integrada con API |
| Base de datos | Modelo relacional | PostgreSQL y migraciones | PostgreSQL con restricciones y datos de prueba |
| Autenticación | API de sesiones propuesta | JWT con rotación | JWT sin rotación automática |
| Citas | Diseño funcional | Reservas y disponibilidad | Gestión ampliada y agenda del especialista |
| Pagos | Pasarela externa propuesta | Pasarela simulada | Pasarela simulada integrada |
| Inventario | Modelo y reglas | Reserva temporal | Integración con checkout y pagos |
| DSL | Requisito inicial | DSL de horarios | Validación e integración operativa |
| BeautyAdvisor | Agente propuesto | Reglas deterministas | Gemini y respaldo mediante reglas |
| ETL | Procesamiento previsto | Importación en dos pasos | Integración y evidencias |
| Notificaciones | Proveedor externo previsto | Adaptador de consola | Correo de consola y recuperación |
| Pruebas | Criterios definidos | Pruebas iniciales | Suite ampliada y evidencias registradas |
| Interfaz | Diseño y prototipo | Integración parcial | Correcciones e integración funcional |

---

## 4. Arquitectura vigente del producto

La arquitectura final conserva la organización monolítica modular.

Los componentes se despliegan conjuntamente dentro de Django, manteniendo responsabilidades diferenciadas.

```mermaid
flowchart TD
    U["Visitante / Cliente / Especialista / Administrador"]

    subgraph SISTEMA["SilkRoad Estética - Django"]
        F["Presentación: Core"]
        API["API REST: DRF"]
        I["Identidad"]
        CA["Catálogo"]
        C["Citas"]
        P["Pedidos"]
        IN["Inventario"]
        PA["Pagos simulados"]
        AD["Administración y DSL"]
        AU["Auditoría"]
        ETL["Importación ETL"]
        BA["BeautyAdvisor"]
        N["Notificaciones y correo"]
    end

    DB["PostgreSQL"]
    G["Google Gemini"]
    CO["Correo de consola"]

    U --> F
    F --> API
    API --> I
    API --> CA
    API --> C
    API --> P
    API --> AD
    API --> ETL
    API --> BA

    P --> IN
    P --> PA
    PA --> IN

    AD --> C
    BA --> C
    BA --> G

    ETL --> CA
    ETL --> IN
    ETL --> AU

    I --> N
    N --> CO

    I --> DB
    CA --> DB
    C --> DB
    P --> DB
    IN --> DB
    PA --> DB
    AD --> DB
    AU --> DB
    ETL --> DB
```

El diagrama representa relaciones funcionales y dependencias principales.

No implica que cada módulo constituya un servicio desplegado independientemente.

### Dependencias externas

| Dependencia | Propósito | Comportamiento ante ausencia |
|---|---|---|
| PostgreSQL | Persistencia principal | El sistema requiere conexión para operar |
| Google Gemini | Recomendaciones mediante IA | Respaldo mediante reglas cuando corresponde |
| Correo externo | Posible configuración futura | Correo de consola en desarrollo |
| Pasarela bancaria | No incorporada | Pagos mediante simulación |

---

## 5. Impacto sobre los documentos técnicos

| Documento | Cambios relacionados |
|---|---|
| Visión del producto | RCA-01, RCA-03, RCA-09, RCA-11, RCA-12 |
| Actores y roles | RCA-05, RCA-08, RCA-09, RCA-11 |
| Requerimientos | RCA-01 a RCA-12 |
| Historias de usuario | RCA-03, RCA-09, RCA-11, RCA-12 |
| Casos de uso | RCA-03, RCA-04, RCA-08, RCA-09, RCA-11, RCA-12 |
| Arquitectura C4 | RCA-01 a RCA-12 |
| Modelo de datos | RCA-04, RCA-06, RCA-07, RCA-08 |
| Contrato API | RCA-02, RCA-03, RCA-08, RCA-09, RCA-10, RCA-11, RCA-12 |
| Documentación BeautyAdvisor | RCA-04, RCA-08, RCA-09 |
| Documentación ETL | RCA-06, RCA-08 |
| Matriz de trazabilidad | RCA-01 a RCA-12 |
| Manual de instalación | RCA-01, RCA-03, RCA-05, RCA-06, RCA-07, RCA-09, RCA-10 |
| Registro de defectos | RCA-10, RCA-11, RCA-12 |

Las especificaciones deben actualizarse considerando las decisiones vigentes.

Los elementos históricos deben conservarse cuando permitan justificar la evolución del producto.

---

## 6. Evidencias de validación

La evidencia automatizada incluida en el repositorio registra:

| Indicador | Resultado registrado |
|---|---|
| Pruebas ejecutadas | 62 |
| Pruebas exitosas | 62 |
| Fallos | 0 |
| Errores | 0 |
| Tiempo de ejecución | 7.110 segundos |
| Consulta a Gemini real | HTTP 200 |
| Carga inicial de demostración | 160 registros |

Resultado registrado de la suite:

```text
Ran 66 tests in 17.031s

OK
```

Consulta registrada a Gemini:

```text
HTTP 200 | origen: ia | modelo: gemini-3.5-flash-lite
```

### Archivos de evidencia

- [Pruebas automatizadas](evidencias/pruebas.txt)
- [Carga de datos demo](evidencias/carga-datos-demo.txt)
- [Vista previa ETL](evidencias/etl-vista-previa.png)
- [Importación ETL aplicada](evidencias/etl-importacion-aplicada.png)

Los resultados corresponden a ejecuciones documentadas por el equipo.

No acreditan automáticamente la totalidad de los requerimientos no funcionales ni todas las operaciones de la interfaz.

---

## 7. Limitaciones y aspectos pendientes de acreditación

El cierre de la arquitectura debe considerar las siguientes limitaciones:

| Aspecto | Situación |
|---|---|
| Pagos bancarios reales | No implementados; se utiliza simulación |
| SINPE Móvil | No admitido por el checkout vigente |
| Pago contra entrega | No admitido por el checkout vigente |
| WhatsApp y SMS | No acreditados como integraciones operativas |
| Recordatorios automáticos | No acreditados como funcionalidad completa |
| Liberación periódica de stock | Requiere programar externamente el comando |
| Gemini | Depende del proveedor, conexión y cuota |
| Responsive 320-375 px | Requiere evidencia específica de B5 |
| Agenda del especialista | Código incorporado; requiere evidencia manual |
| Rendimiento y carga | Requiere mediciones específicas |
| Accesibilidad WCAG | Requiere evaluación específica |
| Esquema SQL | Verificar correspondencia con migraciones finales |
| Seguridad JWT | Utilizar una clave secreta de longitud y entropía suficientes |
| Despliegue productivo | Fuera de la configuración académica actual |

Estos aspectos no deben presentarse como resultados validados sin evidencia correspondiente.

---

## 8. Documentación relacionada

- [README principal](../README.md)
- [README del backend](../backend/README.md)
- [Contrato API](api-contract.md)
- [Especificación del DSL](dsl.md)
- [Plan de Etapa 3](plan-etapa-3.md)
- [Pendientes de Etapa 2](pendientes-etapa-2.md)
- [Registro de uso de IA](uso-ia.md)
- [Esquema de base de datos](../schema.sql)
- [Evidencias](evidencias/)

---

## 9. Historial de versiones

| Versión | Fecha | Descripción |
|---|---|---|
| 1.0 | 12/11/2026 | Registro inicial de decisiones arquitectónicas de Etapa 2 |
| 1.x | 20/11/2026 | Incorporación de RCA-08 |
| 1.x | 21/11/2026 | Actualización del frontend mediante plantillas Django |
| 2.0 | 01/12/2026 | Actualización para Etapa 3 e incorporación propuesta de RCA-09 a RCA-12 |
| 2.1 | 02/12/2026 | Revisión final: regla de atención solo para citas iniciadas, enlace de agenda por rol, retiro de páginas de compra sin uso y evidencias de cobertura (91 %) y rendimiento |

La numeración de las revisiones intermedias se presenta de forma referencial, debido a que el registro anterior no establecía números de versión para cada modificación.

La versión 2.1 corresponde a la entrega final de la Etapa 3, revisada por el equipo.

## 10. Conclusiones

Durante las tres etapas del proyecto, SilkRoad Estética evolucionó desde una propuesta arquitectónica hasta un producto web integrado mediante una arquitectura monolítica modular.

Las decisiones adoptadas permitieron conservar la separación de responsabilidades, reducir la complejidad tecnológica y desarrollar los componentes principales del sistema.

Los cambios más significativos de la Etapa 3 corresponden a:

- Integración de BeautyAdvisor con Google Gemini.
- Incorporación de herramientas controladas y respaldo determinista.
- Corrección de problemas de renovación de sesión.
- Incorporación de la agenda del especialista.
- Integración de las interfaces con datos persistidos.
- Corrección de defectos.
- Ampliación de pruebas automatizadas.
- Consolidación de la documentación técnica.

La arquitectura mantiene las reglas de negocio y los mecanismos de autorización dentro del backend, utilizando PostgreSQL para garantizar la persistencia y complementar los controles de integridad.

El presente registro permite justificar las decisiones significativas y mantener la trazabilidad entre el diseño, la implementación y la documentación del producto.

---

SilkRoad Estética.

Proyecto de Diseño y Arquitectura de Software.

Tecnológico de Costa Rica - Etapa 3, 2026.
