# Registro de uso de inteligencia artificial

Este registro cumple con lo solicitado en el enunciado del proyecto: herramienta, propósito,
prompt o especificación relevante, resultado, modificaciones y validación. Cada integrante
registra las sesiones en las que utilizó IA en su parte del trabajo.

## Metodología general (David - Backend)

La IA se utilizó como **apoyo para el análisis y la toma de decisiones de diseño**, no como
generador autónomo de la solución. En lugar de un único prompt extenso, se trabajó de forma
**iterativa y conversacional**:

1. Se cargaron como contexto el enunciado de la Etapa 2 y todas las especificaciones de la
   Etapa 1 (Visión, Roles y actores, Requerimientos, Historias de usuario, Casos de uso,
   Modelo de datos, Arquitectura y Prototipo).
2. Ante cada decisión, se pidió a la herramienta identificar las alternativas aplicables,
   compararlas con sus ventajas y desventajas, y verificar su consistencia con los documentos
   de la Etapa 1 y la rúbrica.
3. La decisión final la tomó el estudiante, considerando además la opinión del equipo.
4. Con la decisión tomada, la herramienta redactó el borrador del artefacto correspondiente,
   que luego se revisa y ajusta.

Este enfoque permite que cada decisión quede justificada y que el estudiante pueda explicar
y defender el resultado, como exige el curso.

---

## Sesión 1 - 12/11/2026 - Planificación de la Etapa 2, contrato de la API y DSL

**Herramienta:** Claude (Anthropic), modelo Claude Opus 5.5.

**Propósito:**
- Contrastar el enunciado de la Etapa 2 con la arquitectura y el modelo definidos en la
  Etapa 1 para identificar vacíos y decisiones pendientes.
- Apoyar la toma de decisiones técnicas antes de empezar a programar.
- Redactar los borradores del contrato de la API y de la especificación del DSL.

**Prompt o especificación relevante (resumen de la conversación):**
- "Este es el enunciado de la Etapa 2 y estos son los documentos de la Etapa 1. Identificá
  qué decisiones hay que tomar antes de empezar el backend."
- "¿Qué otras opciones habría para los pagos? Dame una comparativa."
- "Redactá el contrato de la API (endpoints con JSON de entrada y salida) para que el
  frontend lo revise."
- "Especificá la gramática del DSL de horarios."

**Resultado obtenido:**
- Se detectó que el DSL, requerido por la rúbrica, no estaba definido en los documentos de
  la Etapa 1.
- Se detectó que el stack sugerido en la Visión (RNF-17: Next.js, TypeScript, Node.js) no
  coincide con el elegido, lo que debe quedar en el registro de cambios arquitectónicos.
- Comparativas de alternativas para: tipo de DSL, forma de construir el frontend, propiedad
  del esquema de la base de datos y estrategia de pagos (cinco opciones: pasarela simulada,
  ONVO Pay en modo prueba, PayPal sandbox, SINPE Móvil con confirmación manual y pago en el
  local).
- Borrador del contrato de la API: `docs/api-contract.md`.
- Borrador de la especificación del DSL: `docs/dsl.md`.

**Decisiones tomadas por el estudiante a partir de las comparativas:**
| Tema | Decisión | Motivo |
|---|---|---|
| DSL | DSL de reglas de horario (horarios, feriados, bloqueos) | Conecta directamente con citas y con el agente; un DSL de promociones quedaba fuera del alcance del MVP según Requerimientos. |
| Frontend | React separado que consume la API (Django REST Framework) | Coincide con el C4 nivel 2 y con la preferencia del responsable del frontend. |
| Base de datos | El SQL lo diseña Carlos y se traduce a modelos y migraciones de Django; las migraciones son la fuente de verdad | Evita dos versiones del esquema que se desincronicen. |
| Pagos | Pasarela simulada detrás de un adaptador, con webhook firmado | Permite demostrar idempotencia y deduplicación (ADR-003) sin depender de un proveedor externo; se puede reemplazar por ONVO Pay en la Etapa 3. |

**Modificaciones realizadas:** pendientes. Los borradores se suben a revisión mediante un
Pull Request; los cambios que surjan de la revisión del equipo se anotarán aquí.

**Validación realizada:**
- Se verificó que cada endpoint del contrato esté asociado a un requerimiento funcional
  (RF) de la Etapa 1.
- Se verificó la consistencia de los estados, reglas de negocio (R1 a R12) y decisiones de
  arquitectura (ADR-001 a ADR-003) con los documentos de la Etapa 1.
- Revisión cruzada en el Pull Request: JP revisa el contrato de la API y Carlos revisa los
  cambios al modelo que propone el DSL.
