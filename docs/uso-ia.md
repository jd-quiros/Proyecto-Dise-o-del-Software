# Registro de uso de inteligencia artificial

Este registro cumple con lo solicitado en el enunciado del proyecto: herramienta, propósito, prompt o especificación relevante, resultado, modificaciones y validación. Cada integrante registra las sesiones en las que utilizó IA en su parte del trabajo.

## Metodología general (David - Backend)

La IA se utilizó como **apoyo para el análisis y la toma de decisiones de diseño**, no como generador autónomo de la solución. En lugar de un único prompt extenso, se trabajó de forma **iterativa y conversacional**:

1. Se cargaron como contexto el enunciado de la Etapa 2 y todas las especificaciones de la Etapa 1 (Visión, Roles y actores, Requerimientos, Historias de usuario, Casos de uso, Modelo de datos, Arquitectura y Prototipo).
2. Ante cada decisión, se pidió a la herramienta identificar las alternativas aplicables, compararlas con sus ventajas y desventajas, y verificar su consistencia con los documentos de la Etapa 1 y la rúbrica.
3. La decisión final la tomó el estudiante, considerando además la opinión del equipo.
4. Con la decisión tomada, la herramienta redactó el borrador del artefacto correspondiente, que luego se revisa y ajusta.

Este enfoque permite que cada decisión quede justificada y que el estudiante pueda explicar y defender el resultado, como exige el curso.

---

## Sesión 1 - 12/11/2026 - Planificación de la Etapa 2, contrato de la API y DSL

**Herramienta:** Claude (Anthropic), modelo Claude Opus 5.5.

**Propósito:**

- Contrastar el enunciado de la Etapa 2 con la arquitectura y el modelo definidos en la Etapa 1 para identificar vacíos y decisiones pendientes.
- Apoyar la toma de decisiones técnicas antes de empezar a programar.
- Redactar los borradores del contrato de la API y de la especificación del DSL.

**Prompt o especificación relevante (resumen de la conversación):**

- "Este es el enunciado de la Etapa 2 y estos son los documentos de la Etapa 1. Identificá qué decisiones hay que tomar antes de empezar el backend."
- "¿Qué otras opciones habría para los pagos? Dame una comparativa."
- "Redactá el contrato de la API (endpoints con JSON de entrada y salida) para que el frontend lo revise."
- "Especificá la gramática del DSL de horarios."

**Resultado obtenido:**

- Se detectó que el DSL, requerido por la rúbrica, no estaba definido en los documentos de la Etapa 1.
- Se detectó que el stack sugerido en la Visión (RNF-17: Next.js, TypeScript, Node.js) no coincide con el elegido, lo que debe quedar en el registro de cambios arquitectónicos.
- Comparativas de alternativas para: tipo de DSL, forma de construir el frontend, propiedad del esquema de la base de datos y estrategia de pagos (cinco opciones: pasarela simulada, ONVO Pay en modo prueba, PayPal sandbox, SINPE Móvil con confirmación manual y pago en el local).
- Borrador del contrato de la API: `docs/api-contract.md`.
- Borrador de la especificación del DSL: `docs/dsl.md`.

**Decisiones tomadas por el estudiante a partir de las comparativas:**

| **Tema**      | **Decisión**                                                                                                    | **Motivo**                                                                                                                                     |
| ------------- | --------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| DSL           | DSL de reglas de horario (horarios, feriados, bloqueos)                                                         | Conecta directamente con citas y con el agente; un DSL de promociones quedaba fuera del alcance del MVP según Requerimientos.                  |
| Frontend      | React separado que consume la API (Django REST Framework)                                                       | Coincide con el C4 nivel 2 y con la preferencia del responsable del frontend.                                                                  |
| Base de datos | El SQL lo diseña Carlos y se traduce a modelos y migraciones de Django; las migraciones son la fuente de verdad | Evita dos versiones del esquema que se desincronicen.                                                                                          |
| Pagos         | Pasarela simulada detrás de un adaptador, con webhook firmado                                                   | Permite demostrar idempotencia y deduplicación (ADR-003) sin depender de un proveedor externo; se puede reemplazar por ONVO Pay en la Etapa 3. |

**Modificaciones realizadas:**

- Revisión del contrato de la API por JP (12/11/2026): se confirmaron los nombres de campos en español, el almacenamiento de tokens (acceso en memoria, refresco en localStorage), que no faltan endpoints para las pantallas del prototipo y el tamaño de página de 20. El contrato pasó de borrador 0.1 a versión 1.0 (sección 13).
- Se corrigió un conteo esperado en el caso de prueba 1 del DSL, detectado al revisar el documento.

**Validación realizada:**

- Se verificó que cada endpoint del contrato esté asociado a un requerimiento funcional (RF) de la Etapa 1.
- Se verificó la consistencia de los estados, reglas de negocio (R1 a R12) y decisiones de arquitectura (ADR-001 a ADR-003) con los documentos de la Etapa 1.
- Revisión cruzada en el Pull Request: JP revisa el contrato de la API y Carlos revisa los cambios al modelo que propone el DSL.

---

## Sesión 2 - 12/11/2026 - Esqueleto del backend, entorno local y pendientes

**Herramienta:** Claude (Anthropic), modelo Claude Opus 5.5.

**Propósito:**

- Generar el esqueleto del proyecto Django siguiendo la estructura de componentes del C4 nivel 3 (trabajo mecánico).
- Preparar el entorno local reproducible (PostgreSQL con Docker) y su documentación.
- Iniciar el registro de cambios arquitectónicos.
- Organizar la lista de pendientes de la Etapa 2 por componente.

**Prompt o especificación relevante (resumen):**

- "Armá el esqueleto de Django con una app por módulo de la arquitectura."
- "Dejá listo el entorno para levantar el backend y el registro de cambios."
- "Dejá el to do list completo de lo que falta de la Etapa 2, por componente."

**Resultado obtenido:**

- `backend/` con una app por componente del C4 nivel 3, capas presentación / aplicación / persistencia, configuración por variables de entorno, JWT, Argon2id y Swagger.
- `docker-compose.yml` y `backend/README.md` con los pasos para levantar el entorno.
- `docs/registro-cambios-arquitectonicos.md` con los cambios respecto a la Etapa 1.
- `docs/pendientes-etapa-2.md` con la lista de trabajo restante por componente.

**Modificaciones realizadas:** el estudiante definió la estructura por módulos, la convención de nombres en español y la decisión de no agregar capas adicionales (repositorios, interfaces genéricas) para evitar sobreingeniería.

**Validación realizada:** `manage.py check` sin errores; migraciones iniciales aplicadas sobre PostgreSQL 16; `/api/docs/` y `/api/schema/` responden correctamente.

## Sesión del 20/11/2026 — Pendientes de base de datos, ETL y BeautyAdvisor

- **Herramienta**. Codex (OpenAI).
- **Solicitud**. Añadir una restricción de solapamiento por especialista y completar los pendientes revisados de Carlos.
- **Resultado**. Migraciones de PostgreSQL, datos de demostración, ETL por API, BeautyAdvisor y las dependencias de horario, citas e identidad necesarias para probarlos.
- **Decisiones de implementación**. Restricciones GiST por servicio y por especialista, usuario propio con roles, confirmación transaccional del CSV con errores persistentes y un horizonte de 14 días para alternativas.
- **Validación**. Migraciones en PostgreSQL temporal, pruebas de dominio y API, prueba de reservas concurrentes y carga repetida de datos.

## Sesión 3 - 21/11/2026 - Integración del frontend con la API (David)

**Herramienta:** Claude (Anthropic), modelo Claude Opus 5.5.

**Propósito:** conectar las pantallas del frontend, que usaban datos simulados, con la API del backend para que los casos de uso principales funcionen de extremo a extremo, y revisar que el sistema completo se pueda levantar desde cero.

**Prompt o especificación relevante (resumen):** "Revisá el repositorio, que todo quede conectado y sirva: hacé solo los cambios necesarios en el código."

**Resultado obtenido:**

- Cliente único de la API en el frontend (`core/static/core/js/api.js`) con el manejo de tokens acordado en el contrato.
- Inicio de sesión y registro, catálogo de servicios, reserva con disponibilidad real y sugerencias de BeautyAdvisor, Mis citas (con cancelación), tienda, Mis pedidos, y una pantalla nueva de carrito con checkout y pasarela simulada.
- Pantalla nueva de panel administrativo: indicadores, edición del horario con el DSL (validación con línea y columna) e importación CSV con vista previa.
- Comando `cargar_catalogo_demo` con los servicios y productos que muestra el frontend.
- Corrección de un error 500 en `GET /servicios` (el serializador pedía una imagen que el modelo de servicio no tiene).

**Modificaciones realizadas:** se mantuvieron el diseño, los estilos y los textos de las pantallas existentes; solo se reemplazaron los datos simulados por llamadas a la API y se ajustaron los textos que decían "demostración".

**Validación realizada:** las 17 pruebas automáticas del backend pasan; prueba de los flujos en el navegador (registro, reserva, conflicto de horario con dos sesiones y sugerencias del agente, compra con pago aprobado y rechazado, panel con un error de DSL y un CSV con filas inválidas); un cliente que entra al panel recibe 403 de la API.

## Sesión 4 - 01/12/2026 - Correcciones de la retroalimentación y agente con IA (David)

**Herramienta:** Claude (Anthropic), modelo Claude Opus 5.5.

**Propósito:** atender la retroalimentación de la Etapa 2 y avanzar el código de la Etapa 3, punto por punto (Parte A de `docs/plan-etapa-3.md`).

**Prompt o especificación relevante (resumen):** "Revisá el repositorio contra la retroalimentación y el enunciado de la Etapa 3, armá un plan por puntos y empecemos por los bugs que encontré (la cuenta muestra datos de otra persona)."

**Resultado obtenido:**

- Plan de ejecución por puntos y reparto entre integrantes (`docs/plan-etapa-3.md`).
- Cuenta de usuario conectada a la API (`GET/PATCH /auth/yo`, direcciones reales) y corrección del cierre de sesión inesperado (rotación del token de refresco).
- BeautyAdvisor con Gemini: herramientas de solo lectura, validación de cada horario contra la agenda, lista de modelos con cambio automático y respaldo por reglas.
- Pruebas de permisos por rol, datos de demostración coherentes y eliminación de controles de prototipo (carrito falso del inicio, recuperación de contraseña sin conectar, enlaces vacíos).
- Defectos D-01 a D-13 registrados en el plan.

**Modificaciones realizadas por David:** decisiones de alcance y orden de los puntos, elección de Gemini y del modelo, pruebas manuales en su computadora con la llave real (los errores 404, 503 y 504 de Gemini que aparecieron llevaron a la lista de modelos y al tope de tiempo por modelo) y revisión visual de cada pantalla antes de cada commit.

**Validación realizada:** 50 pruebas automáticas OK; recorridos en navegador a 1280 px y 375 px; consulta real a Gemini respondida en 1,4 s; comprobación de que las pruebas nuevas fallan con el código anterior.

## Sesión 5 - 02/12/2026 - Revisión final de la entrega (David)

**Herramienta:** Claude (Anthropic), modelo Claude Opus 5.5.

**Propósito:** revisar los últimos commits del equipo contra la retroalimentación y el enunciado antes de entregar.

**Resultado obtenido:**

- Regla de negocio que faltaba: la especialista solo puede marcar como atendida una cita que ya empezó (antes se podía marcar una cita futura); prueba nueva `citas/tests/test_atender.py`.
- El enlace "Agenda" del menú solo se muestra al rol especialista.
- Se quitaron las páginas `/checkout/` y `/mis-pedidos/detalle/`, que no estaban enlazadas y mostraban la tienda por error (el checkout real está en `/carrito/`).
- Evidencias: lista de las 66 pruebas, cobertura de código (91 %) y tiempos de respuesta medidos en local (`docs/evidencias/`).

**Validación realizada:** 66 pruebas automáticas OK en una base limpia; agenda probada con los tres roles en el navegador.

---

## Sesión 6 - Etapa 3 - Revisión del frontend y cumplimiento de las correcciones (JP)

**Responsable:** José Pablo Barrantes Hernández.

**Herramienta:** ChatGPT (OpenAI).

**Propósito:**

- Analizar la retroalimentación del profesor correspondiente a la Etapa 2.
- Identificar funcionalidades pendientes y oportunidades de mejora en el frontend.
- Revisar la consistencia entre la interfaz, el backend y las especificaciones del proyecto.
- Verificar el cumplimiento de los requerimientos de la Etapa 3.

**Prompt o especificación relevante (resumen de la conversación):**

- "Revisa el estado actual del proyecto y compáralo con las correcciones del profesor."
- "Identifica qué funcionalidades faltan por implementar según el enunciado de la Etapa 3."
- "Revisa la integración entre el frontend y el backend."
- "Indica qué aspectos del repositorio deben actualizarse antes de la entrega final."

**Resultado obtenido:**

- Identificación de inconsistencias entre la arquitectura documentada y la implementación real.
- Revisión de los recorridos de reserva, carrito, checkout, perfil, agenda del especialista y panel administrativo.
- Identificación de limitaciones relacionadas con accesibilidad, diseño responsive y evidencias de funcionamiento.
- Identificación de un posible defecto en el tratamiento del atributo de imagen durante la creación administrativa de servicios.
- Lista de actividades necesarias para cerrar la Etapa 3.

**Decisiones tomadas:**

- Mantener Django Templates, HTML, CSS y JavaScript como tecnologías del frontend, en concordancia con la implementación existente.
- Priorizar la integración de los recorridos principales sobre la incorporación de funcionalidades fuera del alcance académico.
- Diferenciar las funcionalidades implementadas de aquellas que todavía requieren validación o presentan cumplimiento parcial.

**Modificaciones realizadas:**

- Se ajustaron las recomendaciones al alcance real del producto.
- Se descartaron propuestas que implicaban cambios arquitectónicos innecesarios.
- Se organizaron los pendientes según su importancia para la entrega final.

**Validación realizada:**

- Inspección del código fuente y de la estructura del repositorio.
- Comparación con los requerimientos funcionales y no funcionales.
- Revisión de las correcciones solicitadas por el profesor.
- Consulta de las evidencias de pruebas disponibles en el repositorio.

---

## Sesión 7 - 02/12/2026 - Revisión final, presentación ejecutiva (JP)

**Responsable:** José Pablo Barrantes Hernández.

**Herramienta:** ChatGPT (OpenAI).

**Propósito:**

- Evaluar el cumplimiento de los entregables oficiales de la Etapa 3.
- Verificar que las correcciones de la Etapa 2 fueran atendidas.
- Revisar el contenido de la presentación ejecutiva.

**Prompt o especificación relevante (resumen de la conversación):**

- "Este es el estado del proyecto, usa el enunciado de la Etapa 3 y las correcciones para ver si está todo implementado."
- "¿Qué cosas me faltarían según el enunciado del proyecto?"

**Resultado obtenido:**

- Matriz de cumplimiento de los diez entregables oficiales.
- Comparación del estado del proyecto con las observaciones del profesor.
- Identificación de pendientes de documentación, validación y evidencias.
- Revisión de la presentación ejecutiva según los tres momentos de evaluación: Elevator Pitch, exposición del análisis y desarrollo, y defensa técnica.
- Recomendaciones para incorporar diagramas, capturas reales y demostraciones del producto.

**Modificaciones realizadas:**

- Se diferenciaron los entregables obligatorios de las recomendaciones adicionales de la retroalimentación anterior.
- Se priorizaron las actividades necesarias para el cierre del proyecto.
- Se mantuvo el formato institucional utilizado en la documentación técnica.
- Se incorporó un anexo fotográfico con tres espacios para evidencias del trabajo realizado.

**Validación realizada:**

- Comparación con el enunciado oficial de la Etapa 3.
- Revisión del contenido de la presentación ejecutiva.
- Inspección de la documentación y las evidencias disponibles en el repositorio.

---

## Metodología de uso de IA (JP - Frontend y documentación)

La inteligencia artificial se utilizó como herramienta de apoyo para la revisión técnica, el análisis de requerimientos, la identificación de inconsistencias y la elaboración de borradores de documentación.

El trabajo se realizó de manera iterativa, proporcionando como contexto el enunciado, las especificaciones originales, la retroalimentación del profesor y las versiones disponibles del repositorio.

Se aplicaron los siguientes principios:

1. Utilizar el código fuente como referencia para documentar la implementación real.
2. Conservar las decisiones y los identificadores establecidos en las especificaciones originales.
3. Revisar las propuestas generadas antes de incorporarlas a los documentos del proyecto.
4. Evitar declarar como implementadas funcionalidades que no cuentan con respaldo en el código.
5. Diferenciar los resultados de pruebas registrados de las validaciones pendientes.
6. Mantener la responsabilidad humana sobre las decisiones técnicas y los artefactos entregados.

La IA facilitó la organización y actualización de la documentación, pero no sustituyó la responsabilidad del estudiante sobre la implementación, revisión, validación y defensa técnica del proyecto.

---

## Sesión 8 - Apoyo en la generación y revisión de código (Carlos)

**Responsable:** Carlos Zúñiga.

**Herramienta:** ChatGPT (OpenAI).

**Propósito:**

- Apoyar la elaboración de fragmentos HTML para las pantallas del proyecto, siguiendo la estructura de las plantillas existentes.
- Revisar código ya escrito para identificar errores, inconsistencias y oportunidades de simplificación.
- Agilizar la generación de código repetitivo a partir de patrones definidos en el proyecto.

**Prompt o especificación relevante (resumen):**

- Generar fragmentos HTML que se ajusten a la estructura y las convenciones de las plantillas del proyecto.
- Revisar el código proporcionado y señalar los cambios puntuales que mejoren su claridad o corrijan errores.
- Generar bloques de código similares a partir de un ejemplo, respetando los nombres y la estructura establecidos.

**Resultado obtenido:**

- Borradores de fragmentos HTML para incorporar a las plantillas.
- Observaciones y propuestas de corrección sobre el código revisado.
- Bloques de código repetitivo preparados a partir de ejemplos del proyecto.

**Modificaciones y validación:** Los fragmentos y las sugerencias se usaron como punto de partida. La revisión se centró en verificar que el código propuesto respetara la estructura, los nombres y las convenciones del proyecto antes de incorporarlo.
