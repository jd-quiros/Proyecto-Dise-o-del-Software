# Plan de ejecución - Etapa 3 (SilkRoad Estética)

Entrega: **miércoles 2 de diciembre de 2026, antes de las 11:45 p.m.**
Fuentes: retroalimentación de la Etapa 2 (61,7/100) y enunciado de la Etapa 3.

Regla del plan: cada tarea toca **una sola zona** del código o de la documentación, para que
nadie pise el trabajo de otro. Se hace en orden; si el tiempo no alcanza, se recorta desde el
final de cada fase, nunca la fase 0 ni la 1.

Pesos de la Etapa 3:

| Componente | Peso |
|---|---:|
| Producto final, funcionalidad e integración | 30% |
| Arquitectura, documentación y trazabilidad | 20% |
| Agente de IA y proceso ETL | 15% |
| Calidad, pruebas y UI/UX | 10% |
| Elevator pitch | 10% |
| Exposición | 10% |
| Preguntas y defensa | 5% |

---

## Estado real del repositorio (rama `backend/api`, 1/12)

Lo que la retro marcó como pendiente pero **ya está en el código** (solo falta documentarlo y
demostrarlo):

- Permisos por rol: `EsCliente`, `EsAdministrador`, `EsEspecialista` en `apps/comun/api.py`,
  aplicados en todas las vistas.
- Paginación común `{total, pagina, paginas, resultados}` (`paginar` en `apps/comun/api.py`).
- Frontend: plantillas de Django + JavaScript que consume la API (`apps/core/static/core/js/api.js`).
  RCA-02 ya lo dice, pero RCA-01 y `docs/api-contract.md` todavía dicen "React".
- ETL con vista previa y confirmación, DSL de horarios, checkout con pasarela simulada y webhook.

Lo que de verdad falta está abajo.

Trabajo en la rama `etapa3/correcciones` (sale de `backend/api`).

---

## Fase 0 - Bugs encontrados (David, código)

| ID | Problema | Dónde | Arreglo |
|---|---|---|---|
| B1 | La barra lateral de la cuenta muestra "María Solano · Demo" para cualquier usuario | `mis_citas.html`, `mis_pedidos.html`, `perfil.html`, `direcciones.html` | Nombre e iniciales desde `GET /auth/yo` |
| B2 | Perfil muestra datos fijos y guarda en localStorage como "demo" | `perfil.html`, `panel_cuenta.js` | Cargar con `GET /auth/yo`, guardar con `PATCH /auth/yo` (endpoint nuevo) |
| B3 | Direcciones son de demostración en localStorage, aunque el backend ya tiene el CRUD | `direcciones.html`, `panel_cuenta.js` | Conectar a `GET/POST /direcciones` y `PATCH/DELETE /direcciones/{id}` |
| B4 | Contador "Próximas (3)" escrito a mano; textos "pendiente de backend" e "integración de Django" | `mis_citas.html`, `perfil.html` | Contador calculado; quitar textos de prototipo |
| B5 | Detalle de pedido y errores usan `alert()`/`confirm()` | `panel_cuenta.js` | Panel de detalle y mensajes en la página (accesibles, con `aria-live`) |
| B6 | Mejora visual del portal de cuenta | `panel_cuenta.css` | Encabezado con datos reales, estados vacíos, carga y error |
| B7 | La sesión se cerraba sola al navegar rápido o con peticiones simultáneas (rotación del token de refresco) | `api.js`, `settings.py` | Una sola renovación a la vez y sin rotación; el logout sigue invalidando el token |
| B8 | En celular la barra lateral de la cuenta desaparecía y no había forma de ir a Perfil/Direcciones | `panel_cuenta.css` | Barra horizontal desplazable |
| B9 | El pedido de demo no tiene productos ("Sin productos") | `cargar_datos_prueba` | Pendiente, se hace en R7 |

Pruebas que acompañan: `PATCH /auth/yo` (éxito, teléfono inválido, correo no editable, sin sesión).

**Estado: B1-B8 hechos (1/12, David).** Suite: 22 pruebas OK. Probado en navegador a 1280 px y 375 px.

---

## Fase 1 - Puntos de la retro que son código (David hoy, lo que alcance)

| ID | Punto de la retro | Tarea | Zona |
|---|---|---|---|
| R1 | Roles y permisos (sección D) | Pantalla `/panel/` muestra rechazo claro si entra un cliente o un visitante; el encabezado solo muestra "Panel" al administrador | `panel.js`, `api.js` |
| R2 | Roles: especialista (CU-10, RF-12) | Pantalla mínima `/agenda/` con los endpoints de especialista que ya existen. Va después del agente | `citas` + plantilla nueva |
| R3 | Pruebas de permisos (D, E) | Pruebas: anónimo, cliente y administrador contra endpoints restringidos; cliente no ve pedidos ni citas ajenas (403/404) | `apps/*/tests` |
| R4 | Contenido de prototipo (I, punto 7 de acciones) | Buscar y quitar "demo", "pendiente", datos fijos en todas las plantillas; datos simulados (pago) etiquetados como simulación | `templates/core/*` |
| R5 | Accesibilidad práctica (P1) | Errores de formulario asociados al campo y anunciados; foco correcto al abrir/cerrar menú móvil; cambios del carrito anunciados | JS y plantillas |
| R6 | Responsive (P2) | Revisar a 320-375 px: tablas, menú, formularios, checkout, panel | CSS |
| R7 | Datos y reproducibilidad (F, J) | Verificar que `migrate` + `cargar_datos_prueba` + `cargar_catalogo_demo` funcionan desde cero y anotar los conteos reales | comandos `core` |
| R8 | Script de base de datos (entregable 3) | Regenerar `schema.sql` desde las migraciones actuales (`pg_dump --schema-only`) para que coincida con el código | raíz |

---

## Fase 2 - Contenido nuevo de la Etapa 3 (código)

| ID | Requisito del enunciado | Tarea | Responsable |
|---|---|---|---|
| E1 | 1.2 Agente de IA: "no basta con una API aislada", debe tener validación y control | **Decidido: opción A** (capa con LLM sobre las reglas). Hoy BeautyAdvisor es una búsqueda por reglas, sin IA | David |
| E2 | 1.5 Pruebas unitarias, integración, funcionales | Completar pruebas faltantes: catálogo (inactivos ocultos, filtros), carrito/checkout, inventario, paginación | Carlos (o David si alcanza) |
| E3 | 1.5 Evidencia de pruebas | Correr todo en base limpia y guardar la salida en `docs/evidencias/pruebas.txt` | Quien corra la suite |
| E4 | 1.5 Defectos corregidos | Registrar B1-B6 y lo que salga en `docs/evidencias/defectos.md` (qué, causa, arreglo, commit) | Equipo |
| E5 | 1.3 ETL | El código está; falta evidencia: correr `docs/importacion-ejemplo.csv` y capturar vista previa, errores y resultado | Carlos |

### Decisión E1 - agente

Opción A (recomendada): mantener BeautyAdvisor por reglas como herramienta y agregar encima un
asistente con un modelo de lenguaje que entiende lo que la clienta pide en texto ("quiero
cejas el sábado en la tarde"), llama a las herramientas del sistema (buscar servicio,
disponibilidad, sugerencias) y **valida** su respuesta contra la base antes de mostrarla
(solo puede proponer horarios que existan). Si el modelo falla, se usa la búsqueda por reglas.
Requiere una llave de API.

Opción B: no tocar el código y defender BeautyAdvisor como agente basado en reglas
(percibe, decide, actúa, con control y fallback). Más barato, pero se arriesga a que el
profesor diga que no es IA.

---

## Fase 3 - Documentación (Carlos y JP)

Estas tareas no tocan código. Se pueden hacer en paralelo con las fases 0-2.

| ID | Entregable | Tarea |
|---|---|---|
| D1 | Registro de cambios (9) | Corregir RCA-01 (quitar React); agregar los cambios de la Etapa 3 (perfil real, direcciones reales, agente, pruebas) |
| D2 | Arquitectura (4) | `docs/api-contract.md` línea 5 dice "frontend (React)": cambiar a plantillas Django + JS. Actualizar C4 nivel 2 y 3 con esa decisión. Diagrama de un flujo: pantalla de reserva → `reserva.js` → `POST /citas` → `citas/services.py` → PostgreSQL |
| D3 | Pendientes | Actualizar `docs/pendientes-etapa-2.md`: permisos y paginación están hechos (la retro los dio por faltantes porque el documento decía eso) |
| D4 | Manual de instalación (8) | README de la raíz (hoy tiene 1 línea): objetivo, stack real, instalación (se puede partir de `backend/README.md`), usuarios de prueba, comandos, pruebas, limitaciones de la simulación |
| D5 | Matriz de trazabilidad | RF/RNF → historia → caso de uso → rol → pantalla/endpoint → modelo → prueba → evidencia |
| D6 | Matriz rol-acción | Qué puede hacer visitante, cliente, especialista y administrador, con el endpoint y la prueba que lo demuestra |
| D7 | Documentación del agente (5) | Propósito, datos que usa, integración, validaciones, límites, fallback |
| D8 | Documentación ETL (6) | Origen, extracción, transformación, validaciones, destino, errores; con capturas |
| D9 | Modelo de datos | Diagrama y diccionario contra las migraciones actuales (la retro de la Etapa 1 ya señalaba diferencias) |
| D10 | Minutas y Git | Minuta por estudiante; evidencia de commits/PR de los tres |
| D11 | Uso de IA | Cada quien agrega sus sesiones a `docs/uso-ia.md` |
| D12 | Presentación (10) | Elevator pitch (2-3 min) + exposición (8-12 min) con los 10 puntos del enunciado |

## Fase 4 - Video y demostración (todos, al final)

Orden sugerido del recorrido (cada paso nombra el requisito que demuestra):

1. Registro e inicio de sesión de una cuenta nueva; el perfil muestra sus datos reales (B1-B2).
2. Catálogo y reserva de cita; horario ocupado → sugerencias del agente → reservar una.
3. Carrito → checkout → pago simulado aprobado y uno rechazado; pedido en "Mis pedidos".
4. Cliente intentando entrar a `/panel/` → rechazo. Administrador entrando.
5. Administrador: horario con el DSL (error por línea y versión válida).
6. Administrador: importación CSV con filas válidas, duplicadas e inválidas.
7. Vista móvil de reserva y checkout.
8. Suite de pruebas corriendo.

---

## Seguimiento

| Fase | Estado |
|---|---|
| 0 Bugs | Hecho B1-B8 (David), B9 en R7 |
| 1 Retro código | Pendiente |
| 2 Etapa 3 código | E1 decidido: opción A |
| 3 Documentación | Carlos y JP |
| 4 Video | Todos, mañana |
