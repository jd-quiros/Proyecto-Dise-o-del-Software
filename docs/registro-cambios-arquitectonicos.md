# Registro de cambios arquitectónicos - Etapa 2

Este registro documenta las diferencias entre la arquitectura y las especificaciones de la
Etapa 1 y lo que se implementa en el prototipo, con su motivo e impacto. Cada cambio debe
reflejarse también en el documento de la Etapa 1 que corresponda (columna "Actualizar").

| ID | Fecha | Cambio | Componente | Actualizar |
|---|---|---|---|---|
| RCA-01 | 12/11/2026 | Stack: Django + DRF y React en lugar de Next.js/Node | Todo el sistema | Requerimientos (RNF-17), Visión |
| RCA-02 | 12/11/2026, actualizado 21/11/2026 | Frontend con plantillas de Django y JavaScript que consume la API; autenticación con JWT | Web, Identidad | Arquitectura (C4 nivel 2 y 3) |
| RCA-03 | 12/11/2026 | Pasarela de pagos simulada detrás de un adaptador | Pagos | Arquitectura (sección 5.2, ADR-003), Requerimientos (RF-14, RF-15) |
| RCA-04 | 12/11/2026 | Nuevo DSL de horarios dentro de Administración | Administración, Citas | Arquitectura (C4 nivel 3), Modelo de datos |
| RCA-05 | 12/11/2026 | Notificaciones por adaptador de consola | Notificaciones | Arquitectura (C4 nivel 2) |
| RCA-06 | 12/11/2026 | Las migraciones de Django son la fuente de verdad del esquema | Base de datos | Modelo de datos (sección 8) |
| RCA-07 | 12/11/2026 | Reserva temporal de stock de 15 minutos con liberación por tarea programada | Inventario, Pagos | Arquitectura (ADR-003), Modelo de datos (6.2) |
| RCA-08 | 20/11/2026 | Exclusión de citas por especialista, usuario propio y ETL en dos pasos | Citas, Identidad, Importación | Modelo de datos, contrato de API |

---

## RCA-01 - Stack tecnológico

- **Antes:** el RNF-17 cita el stack sugerido en la Visión (Next.js, TypeScript, Node.js,
  PostgreSQL y un ORM), "sujeto a decisión técnica". La Arquitectura ya proponía Django como
  candidato.
- **Ahora:** backend en Django 5.2 (versión LTS) con Django REST Framework; frontend en React;
  PostgreSQL 16.
- **Motivo:** el equipo domina Python; Django trae ORM, migraciones, administración y
  autenticación integrados, lo que reduce trabajo en un plazo de nueve semanas. PostgreSQL se
  mantiene porque las decisiones de integridad (ADR-002, ADR-003) dependen de él.
- **Impacto:** ninguno sobre los requerimientos funcionales. Se actualiza el texto del RNF-17.

## RCA-02 - Frontend que consume la API y JWT

- **Antes:** el C4 nivel 2 indica que la web consume la API por HTTPS y que la separación
  frontend/backend es lógica; el componente de Identidad menciona una "API de sesiones".
- **Decisión inicial (12/11):** frontend en React como aplicación separada.
- **Ahora (21/11):** el frontend se implementó con **plantillas de Django y JavaScript**
  (app `core`), servidas por el mismo proyecto. Las pantallas no leen la base de datos: todo
  dato pasa por la API REST (`docs/api-contract.md`) mediante `fetch`, a través de un único
  cliente (`core/static/core/js/api.js`). Así se mantiene la separación lógica del C4 nivel 2
  aunque ambos se desplieguen juntos, como ya permitía la Arquitectura.
- **Autenticación:** JWT. Token de acceso de 30 minutos solo en memoria del navegador y token
  de refresco de 7 días en localStorage; al cargar cada página se pide un acceso nuevo con el
  refresco. Al cerrar sesión el refresco se invalida en el servidor (lista negra).
- **Motivo del cambio a plantillas:** el equipo avanzó más rápido con HTML, CSS y JavaScript
  sin una herramienta de compilación adicional; al servirse desde el mismo origen no hace
  falta configurar CORS.
- **Impacto:** el cierre de sesión (RF-06) se cumple invalidando el token de refresco. El
  frontend trabajó primero con datos simulados y luego se conectó a la API sin cambiar el
  contrato.

## RCA-03 - Pasarela de pagos simulada

- **Antes:** la Arquitectura prevé una pasarela de pagos externa con webhooks verificados
  (ADR-003). RF-14 menciona tarjeta, SINPE Móvil con comprobante y pago contra entrega.
- **Ahora:** en el prototipo se usa una **pasarela simulada** implementada como adaptador
  del módulo de Pagos. Simula aprobación, rechazo y pago pendiente con tarjetas de prueba y
  envía un webhook firmado con HMAC-SHA256 al backend. Solo el método `tarjeta` está activo.
- **Alternativas evaluadas:** ONVO Pay en modo prueba, PayPal sandbox, SINPE Móvil con
  confirmación manual, pago en el local. Stripe se descartó porque no admite cuentas de
  comercios en Costa Rica.
- **Motivo:** permite demostrar las reglas del ADR-003 (verificación de webhook,
  deduplicación de eventos, descuento de stock una sola vez) sin depender de un proveedor
  externo a días de la entrega.
- **Impacto:** el dominio depende de una interfaz interna de pasarela, no del proveedor.
  En la Etapa 3 se puede sustituir por ONVO Pay cambiando solo el adaptador. SINPE Móvil y
  contra entrega quedan para la Etapa 3.

## RCA-04 - DSL de horarios

- **Antes:** la rúbrica de la Etapa 1 pedía un DSL, pero los documentos de la Etapa 1 no lo
  definieron. RF-22 pide configurar horarios, feriados y bloqueos.
- **Ahora:** el administrador define el horario con un lenguaje de reglas
  (`docs/dsl.md`), por ejemplo `lunes a viernes 09:00-12:00, 13:00-18:00` o
  `feriado 2026-12-25 "Navidad"`. El texto se valida y se compila a registros de
  `HORARIO_ATENCION` y `BLOQUEO_AGENDA`, que usan la disponibilidad, las reservas y el agente.
- **Motivo:** conecta el DSL con el flujo principal del negocio (citas) y con el agente. Un
  DSL de promociones se descartó porque cupones y promociones están fuera del alcance del MVP.
- **Impacto en el modelo de datos:**
  - Nueva tabla `CONFIGURACION_HORARIO` (`fuente`, `intervalo_minutos`, `actualizado_por`,
    `actualizado_en`); cada aplicación crea una fila y queda historial.
  - Nuevo campo `BLOQUEO_AGENDA.origen` (`dsl` o `manual`).
- **Ubicación:** `backend/apps/administracion/horario_dsl/`, en Python puro, sin depender de
  Django.

## RCA-05 - Notificaciones por consola

- **Antes:** proveedor de notificaciones externo por API (correo, y opcionalmente WhatsApp
  o SMS).
- **Ahora:** en el prototipo, el adaptador de notificaciones usa el backend de correo de
  consola de Django; los envíos se registran igual en `NOTIFICACION`.
- **Motivo e impacto:** igual que RCA-03; se cambia el adaptador (por ejemplo a SMTP) sin
  tocar los casos de uso.

## RCA-06 - Fuente de verdad del esquema

- **Antes:** el Modelo de datos propone restricciones e índices a verificar antes de crear
  las migraciones.
- **Ahora:** el esquema se diseña en SQL y se traduce a modelos y migraciones de Django. A
  partir de ese momento, **las migraciones son la fuente de verdad**; el SQL queda como
  documento de diseño. Lo que el ORM no expresa directamente (restricción de exclusión de
  citas con la extensión `btree_gist`, índices parciales) se define con
  `ExclusionConstraint` o con migraciones `RunSQL`.
- **Motivo:** evitar dos versiones del esquema que se desincronicen.

## RCA-07 - Reserva temporal de stock

- **Antes:** ADR-003 propone reservar stock durante el pago pendiente, pero deja el tiempo de
  expiración por definir (Modelo de datos, 6.2).
- **Ahora:** la reserva dura **15 minutos**. Una tarea programada (comando de Django
  ejecutado periódicamente, por ejemplo cada minuto con cron) libera las reservas vencidas y
  marca el pago como `expirado` y el pedido como `cancelado`.
- **Motivo:** cubre el requisito "Cron Jobs (si aplica)" del enunciado con una necesidad
  real del negocio.

## RCA-08 — Integridad de citas e importaciones

- **Citas**. PostgreSQL aplica dos exclusiones GiST a citas confirmadas, una por
  servicio y otra por especialista asignado. Los rangos incluyen el inicio y excluyen
  el final para permitir citas contiguas.
- **Identidad**. `identidad.Usuario` integra el correo y el rol del modelo de datos con
  la autenticación de Django y JWT.
- **Importación**. La vista previa guarda una huella SHA-256 del archivo, una fila de
  detalle por registro y los errores de cada campo en `ERROR_IMPORTACION`. La confirmación
  aplica las filas válidas en una transacción y registra los movimientos de inventario
  y la auditoría. La carga se cancela si el stock entrante queda por debajo del reservado.
