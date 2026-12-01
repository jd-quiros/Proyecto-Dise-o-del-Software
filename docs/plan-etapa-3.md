# Plan de ejecución - Etapa 3 (SilkRoad Estética)

Entrega: **miércoles 2 de diciembre de 2026, antes de las 11:45 p.m.**
Fuentes: retroalimentación de la Etapa 2 (61,7/100) y enunciado de la Etapa 3.
Rama de trabajo: `etapa3/correcciones` (sale de `backend/api`).

Cómo se usa este plan:

1. **Parte A** la hace David el 1/12, un punto a la vez y en orden. Cada punto toca una
   sola zona del código y se cierra (probado y con commit) antes de pasar al siguiente.
2. Lo que David no alcance pasa a la **Parte B**, junto con lo que ya era de Carlos y JP.
   Para eso basta mover la fila de una tabla a la otra.

Pesos de la Etapa 3: producto e integración 30%, arquitectura y documentación 20%,
agente de IA y ETL 15%, calidad/pruebas/UI 10%, pitch 10%, exposición 10%, defensa 5%.

---

## Estado real del repositorio (1/12)

La retro marcó como pendientes cosas que **ya están en el código**, porque
`docs/pendientes-etapa-2.md` nunca se actualizó:

- Permisos por rol (`EsCliente`, `EsAdministrador`, `EsEspecialista` en `apps/comun/api.py`),
  aplicados en todas las vistas.
- Paginación común `{total, pagina, paginas, resultados}` (`paginar`).
- Frontend: plantillas de Django + JavaScript que consume la API. RCA-02 ya lo dice; RCA-01
  y `docs/api-contract.md` todavía dicen "React".
- ETL con vista previa y confirmación, DSL de horarios, checkout con pasarela simulada.

---

## Parte A - David (1/12), en orden

| # | Punto | Origen | Estado |
|---|---|---|---|
| A1 | Cuenta de usuario conectada a la API: barra lateral y perfil reales (`GET/PATCH /auth/yo`), direcciones reales, sin textos de prototipo, sin `alert()`, navegación de la cuenta en celular | Bug de David, retro I y P2 | **Hecho** |
| A2 | La sesión se cerraba sola al navegar rápido (rotación del token de refresco) | Encontrado al probar A1 | **Hecho** |
| A3 | Agente BeautyAdvisor con IA (Gemini) sobre las reglas actuales, con validación y respaldo | Etapa 3, 1.2 | **Hecho** (probado con Gemini real: respondió en 1,4 s) |
| A4 | Rechazo claro en `/panel/` para cliente o visitante; pruebas de permisos por rol (anónimo, cliente, admin; recursos ajenos) | Retro D y E | **Hecho** |
| A5 | Datos de prueba: el pedido de demo no tiene productos; verificar `migrate` + cargas desde cero y anotar conteos | Retro F | **Hecho** |
| A6 | Quitar textos de prototipo en el resto de pantallas (registro, carrito, panel) | Retro I | **Hecho** |

Defectos corregidos en la Parte A (para el registro de defectos):

| ID | Defecto | Causa | Arreglo |
|---|---|---|---|
| D-01 | Al entrar con una cuenta nueva, la cuenta mostraba los datos de "María Solano" | Datos escritos en el HTML de las 4 plantillas de la cuenta y perfil guardado en localStorage | Datos desde `GET /auth/yo`; `PATCH /auth/yo` nuevo con 5 pruebas |
| D-02 | Direcciones de demostración que no llegaban al servidor | Pantalla nunca conectada al CRUD existente | Conectada a `/direcciones` |
| D-03 | Contadores fijos ("Próximas (3)") y avisos "pendiente de backend" | Texto del prototipo | Contadores calculados, textos reales |
| D-04 | En celular no había forma de ir a Perfil o Direcciones | La barra lateral se ocultaba bajo 920 px | Barra horizontal desplazable |
| D-05 | La sesión se cerraba sola al cambiar rápido de página | El refresco rotaba y el navegador quedaba con un token invalidado | Una sola renovación a la vez y sin rotación; el logout sigue invalidando |
| D-06 | El panel administrativo marcaba "Tienda" como página actual | La plantilla se copió de la tienda con `aria-current="page"` | Se quitó la marca (también confundía al lector de pantalla) |
| D-07 | Un cliente en `/panel/` veía "La API rechazó el acceso (403)" sin salida | Mensaje técnico | Mensaje claro con "Ir a mi cuenta" y "Entrar con otra cuenta" |
| D-08 | El pedido de demostración aparecía "Sin productos" y con montos inventados | `cargar_datos_prueba` creaba el pedido sin líneas de detalle | Pedidos con líneas, historial y pago coherentes; el comando repara bases ya cargadas |
| D-09 | "Agregar al carrito" del inicio no agregaba nada ("carrito de demostración") | Botones de prototipo con un contador falso | Usan el carrito real (el mismo de la tienda) |
| D-10 | El contador del carrito volvía a 0 en cada página | El código del carrito de demostración, cargado en todas las páginas, lo reiniciaba | El contador lee el carrito real en todas las páginas |
| D-11 | "Recuperar contraseña" no hacía nada al enviar | El formulario nunca se conectó a `/auth/recuperar` | Flujo de dos pasos conectado: código de un solo uso y contraseña nueva |
| D-12 | Enlaces del pie (privacidad, términos, cancelación) y "Cerrar sesión" del producto no llevaban a ningún lado | Anclas inexistentes | Página `/legal/` y enlace de cierre de sesión funcional |
| D-13 | Botones de tratamientos del inicio mostraban "Próximamente..."; textos que prometían WhatsApp y recordatorios no implementados | Textos del prototipo | Llevan al catálogo filtrado; textos ajustados a lo que el sistema hace |

Notas de datos (A5) para el README C4 y el modelo de datos C9:

- Un solo comando deja la base lista: `python manage.py cargar_datos_prueba` (ahora también
  carga el catálogo; `cargar_catalogo_demo` sigue funcionando solo). Al final imprime cuántos
  registros hay por tabla: 160 en total desde una base vacía. Salida real guardada en
  `docs/evidencias/carga-datos-demo.txt`.
- Se puede correr varias veces sin duplicar, y repara el pedido de demo sin productos de bases
  cargadas antes.
- Usuarios demo (clave en `SILKROAD_CLAVE_DEMO` del `.env`): `administrador@`, `cliente@` y
  `especialista@demo.silkroad.example`.
- La clienta demo queda con 2 pedidos (uno entregado y uno en preparación, con historial y
  pago aprobado), 2 citas completadas y 1 cita próxima.
- Reiniciar la base de demostración desde cero:
  ```
  docker compose down -v && docker compose up -d
  cd backend && python manage.py migrate && python manage.py cargar_datos_prueba
  ```
- `apps/core/tests/test_carga_demo.py` (5 pruebas) verifica: más de 50 registros, usuarios de
  los tres roles, que el total de cada pedido cuadre con sus líneas, envío y pago, que cada
  producto tenga inventario, y que repetir la carga no duplique.

Notas de permisos (A4) para la matriz rol-acción C6:

- `apps/comun/tests/test_permisos.py` (7 pruebas): cada endpoint restringido se prueba con
  visitante (401), con los roles sin permiso (403) y con el rol autorizado. Cubre panel
  administrativo, auditoría, citas, inventario, pedidos, importación, cuenta del cliente,
  carrito, checkout y agenda del especialista. Además: usuario desactivado, y que una clienta
  no pueda ver ni modificar direcciones, pedidos ni citas de otra.
- La lista `endpoints_restringidos` de esa prueba sirve directo como base para la matriz C6.

Notas del agente (A3) para la documentación C7:

- Archivos: `apps/agente/asistente.py` (agente con IA), `apps/agente/services.py` (reglas de la
  Etapa 2, ahora también herramienta del agente), `apps/agente/views.py`,
  `apps/agente/tests/test_asistente.py` (13 pruebas), pantalla `reserva.html` / `reserva.js`.
- Endpoint: `POST /api/v1/servicios/{id}/asistente` con `{"texto": "..."}` (máx. 300
  caracteres). Público, limitado a 10 consultas por minuto por usuario o IP.
- Respuesta: `{origen: "ia" | "reglas", mensaje, opciones: [{inicio, fin}], descartadas}`.
- Modelo: Gemini con el SDK `google-genai`. `GEMINI_MODELO` es una lista en orden de preferencia (por defecto `gemini-3.5-flash-lite,gemini-3.8-flash,gemini-3.1-flash-lite`; los lite van primero porque son más rápidos). Si uno da 404, 429, 500, 503 o 504 se prueba el siguiente; máximo 12 s por modelo y 30 s en total. La respuesta incluye `modelo` y `segundos`.
  Llave en `backend/.env` como `GEMINI_API_KEY` (plan gratuito de Google AI Studio).
- Herramientas (solo lectura, solo el servicio de la página, hasta 30 días adelante):
  `consultar_disponibilidad(fecha)` y `sugerir_cercanos(fecha, hora)`.
- Controles: (1) cada opción debe haber salido de una herramienta; (2) se revalida contra la
  agenda antes de responder; (3) máximo 3 opciones; (4) nunca reserva: la clienta confirma con
  `POST /citas`; (5) el texto de la clienta va delimitado y el prompt le ordena ignorar
  instrucciones dentro de él; (6) límite de consultas por minuto.
- Respaldo: sin llave, error de red o cuota, tiempo agotado (30 s), respuesta que no es JSON o
  todas las opciones inválidas → próximos horarios libres por reglas (`origen: "reglas"`).
- Datos que salen a Google: nombre y duración del servicio, fechas y horas libres, y el texto
  de la clienta. No se envían datos personales. En el plan gratuito Google puede usar el
  contenido para mejorar sus productos.
- Límites: no conoce especialistas ni precios; solo un servicio a la vez; depende de la
  cuota gratuita; el modelo puede interpretar mal expresiones ambiguas (se mitiga mostrando la
  fecha exacta en cada opción y dejando que la clienta elija).

---

Notas de interfaz (A6):

- Ya no quedan `alert()`, textos "próximamente", "demo" ni enlaces vacíos en las pantallas.
- Lo simulado está señalado como tal: el pago ("no se cobra dinero real") y el correo de
  recuperación (en desarrollo el código aparece en la terminal del `runserver`).
- Página nueva `/legal/` con privacidad (Ley 8968), términos y política de cancelación,
  marcada como texto de referencia de un proyecto académico.

**Estado al cierre de la Parte A (1/12):** A1 a A6 hechos. 50 pruebas automáticas, todas OK.
Lo que sigue (Parte B) no necesita cambiar la arquitectura ni el backend; la única tarea de
código con algo de lógica es B1, y sus endpoints ya existen y están probados.

Para empezar la Parte B, cada uno:

1. `git pull` en la rama `etapa3/correcciones`.
2. `pip install -r backend/requirements.txt` (hay una librería nueva: `google-genai`).
3. Sacar su propia llave gratis en https://aistudio.google.com y ponerla en `backend/.env`
   como `GEMINI_API_KEY=...` junto con
   `GEMINI_MODELO=gemini-3.5-flash-lite,gemini-3.8-flash,gemini-3.1-flash-lite`.
   Sin llave todo funciona igual, pero el agente usa solo las reglas.
4. `python manage.py migrate` y `python manage.py cargar_datos_prueba`.
5. `python manage.py test`: deberían salir 50 pruebas OK.

## Parte B - Carlos y JP (2/12)

### B.1 Código que se les pasa

| ID | Tarea | Por qué importa | Sugerido |
|---|---|---|---|
| B1 | Pantalla mínima `/agenda/` del especialista: lista sus citas asignadas y botón "Marcar atendida". Los endpoints ya existen en `apps/citas/views.py` (`EsEspecialista`) | Es un rol con caso de uso propio (CU-10, RF-12) y está en la matriz de permisos; sin pantalla no se puede mostrar en el video | JP |
| B2 | Pruebas faltantes: catálogo (inactivos ocultos, filtros), carrito y checkout, inventario, paginación | Etapa 3, 1.5 | Carlos |
| B3 | Correr la suite en base limpia y guardar la salida en `docs/evidencias/pruebas.txt` | Entregable 7 | Carlos |
| B4 | Regenerar `schema.sql` desde las migraciones (`pg_dump --schema-only`) | Entregable 3 | Carlos |
| B5 | Revisar responsive a 320-375 px: tienda, reserva, carrito, panel | Retro P2 | JP |
| + | Lo que quede sin hacer de la Parte A | | |

### B.2 Documentación

| ID | Entregable | Tarea |
|---|---|---|
| C1 | Registro de cambios (9) | Corregir RCA-01 (quitar React); agregar los cambios de la Etapa 3 (defectos D-01 a D-05, agente con IA, sin rotación de token) |
| C2 | Arquitectura (4) | `docs/api-contract.md` línea 5 dice "frontend (React)": cambiar a plantillas Django + JS. C4 nivel 2 y 3 con esa decisión. Diagrama de un flujo: pantalla de reserva → `reserva.js` → `POST /citas` → `citas/services.py` → PostgreSQL |
| C3 | Pendientes | Actualizar `docs/pendientes-etapa-2.md`: permisos y paginación están hechos |
| C4 | Manual de instalación (8) | README de la raíz (hoy tiene 1 línea), partiendo de `backend/README.md`: objetivo, stack real, instalación, usuarios de prueba, comandos, pruebas, limitaciones de la simulación, variable de la llave de Gemini |
| C5 | Trazabilidad | RF/RNF → historia → caso de uso → rol → pantalla/endpoint → modelo → prueba → evidencia |
| C6 | Matriz rol-acción | Visitante, cliente, especialista y administrador, con endpoint y prueba |
| C7 | Agente (5) | Propósito, datos que usa, integración, validaciones, límites, respaldo (David deja notas al terminar A3) |
| C8 | ETL (6) | Origen, extracción, transformación, validaciones, destino, errores, con capturas de `docs/importacion-ejemplo.csv` |
| C9 | Modelo de datos | Diagrama y diccionario contra las migraciones actuales |
| C10 | Defectos (7) | `docs/evidencias/defectos.md` con la tabla D-01 a D-05 y los que aparezcan |
| C11 | Minutas, Git, uso de IA | Minuta por estudiante; evidencia de commits/PR; sesiones en `docs/uso-ia.md` |
| C12 | Presentación (10) | Pitch de 2-3 min + exposición de 8-12 min con los 10 puntos del enunciado |

### B.3 Video y demostración (todos, al final)

1. Cuenta nueva: registro, inicio de sesión, perfil con sus datos reales.
2. Reserva: horario ocupado → sugerencias del agente → reservar una.
3. Carrito → checkout → pago simulado aprobado y rechazado → "Mis pedidos".
4. Cliente intentando entrar a `/panel/` → rechazo. Administrador entrando.
5. Administrador: horario con el DSL (error por línea y versión válida).
6. Administrador: importación CSV con filas válidas, duplicadas e inválidas.
7. Especialista: agenda y marcar atendida (si B1 está hecho).
8. Vista móvil y la suite de pruebas corriendo.
