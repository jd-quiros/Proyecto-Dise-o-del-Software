# Contrato de la API - SilkRoad Estética (Etapa 3)

**Versión documental:** 2.0 — 01/12/2026. Revisión técnica propuesta para el cierre de Etapa 3.

**Base de revisión:** ZIP de la rama main, revisión `163c256e9a87acbc394c6280f377546b9f38e244`.

Contrato de la API REST entre la interfaz servida mediante Django Templates, HTML, CSS y JavaScript, y el backend Django + Django REST Framework. El sistema emplea un monolito modular con PostgreSQL. No requiere un frontend React independiente.

La documentación navegable se genera mediante OpenAPI/Swagger en `/api/docs/` y el esquema se publica en `/api/schema/`. El código y las pruebas son la referencia para verificar el comportamiento efectivo. El cambio de versión documental no cambia el prefijo `/api/v1/`.

**[Código]** indica una ruta y operación localizada en la implementación revisada, no una certificación individual de ejecución. Los ejemplos son ilustrativos; las fechas, identificadores y montos dependen de los datos de prueba. Las referencias RF, RNF y ADR se conservan para trazabilidad.

---

## 1. Convenciones generales

### 1.1 Base y formato

- URL base: `/api/v1/`
- Cuerpo de solicitudes y respuestas: JSON (`Content-Type: application/json`), excepto la
  carga de CSV, que usa `multipart/form-data`.
- Nombres de campos en español, `snake_case`, sin tildes, alineados con el Modelo de Datos
  (por ejemplo `duracion_minutos`, `inicio`, `cantidad_disponible`).

### 1.2 Autenticación

- JWT con token de acceso (vida corta, 30 min) y token de refresco (7 días).
- Encabezado en rutas protegidas: `Authorization: Bearer <access>`.
- Cerrar sesión invalida el token de refresco propio (lista negra), conforme a RF-06. El access ya emitido puede seguir vigente hasta su expiración.
- `ROTATE_REFRESH_TOKENS=False` y `BLACKLIST_AFTER_ROTATION=False`: la renovación devuelve un access nuevo sin rotar el refresh. La interfaz comparte solicitudes simultáneas de renovación dentro de la página.
- Access en memoria; refresh y datos del usuario en localStorage. Esta decisión del prototipo requiere protección frente a XSS y revisión antes de producción.
- Roles: `cliente`, `administrador`, `especialista`. El visitante no tiene token.
- La autorización se valida siempre en el servidor (RNF-03).

### 1.3 Fechas y horas

- Formato ISO 8601 **con desfase**: `2026-11-20T14:00:00-06:00`.
- Se almacenan fechas en UTC. Citas y disponibilidad se representan en hora de Costa Rica (`-06:00`); otros campos temporales pueden serializarse en UTC (`Z`). El consumidor debe interpretar el desfase, no asumir una zona fija (RNF-16).
- Fechas sin hora (por ejemplo para consultar disponibilidad): `YYYY-MM-DD`.

### 1.4 Dinero

- Montos en colones como **texto decimal** con dos decimales: `"15000.00"`.
  Se usa texto para no perder precisión en JavaScript.

### 1.5 Paginación

Los listados que usan `paginar` aceptan `?page=1&page_size=20` (máximo 100; alias `pagina`). Los listados de categorías y direcciones devuelven arreglos sin esta envoltura. Si no hay registros, `paginas` es 0. Respuesta ilustrativa:

```jsonc
{
  "total": 57,
  "pagina": 1,
  "paginas": 3,
  "resultados": [ ... ]
}
```

### 1.6 Formato habitual de error

```json
{
  "error": {
    "codigo": "horario_ocupado",
    "mensaje": "El horario seleccionado ya no está disponible.",
    "detalles": {}
  }
}
```

Para errores de validación, `detalles` trae los campos con problema:

```json
{
  "error": {
    "codigo": "validacion",
    "mensaje": "Hay datos inválidos en el formulario.",
    "detalles": {
      "correo": ["Ya existe una cuenta con este correo."],
      "telefono": ["Debe tener 8 dígitos."]
    }
  }
}
```

| HTTP | `codigo` | Cuándo |
|---|---|---|
| 400 | `validacion` | Datos con formato o valores inválidos |
| 401 | `no_autenticado` | Falta el token o expiró |
| 403 | `sin_permiso` | El rol no puede hacer esa operación, o el recurso es de otro usuario |
| 404 | `no_encontrado` | El recurso no existe (o está inactivo para el público) |
| 409 | `horario_ocupado` | Choque de citas (RF-09) |
| 409 | `stock_insuficiente` | No hay existencias suficientes (R5) |
| 409 | `transicion_invalida` | Cambio de estado no permitido |
| 409 | `fuera_de_plazo` | Cancelar o reprogramar con menos de 24 h (R8) |
| 409 | `operacion_repetida` | Clave de idempotencia reutilizada con datos distintos |
| 409 | `conflicto_version` | Versión de inventario desactualizada |
| 429 | `solicitud_invalida` | Límite de consultas al asistente alcanzado |
| 503 | `agente_no_disponible` | Fallo del endpoint de sugerencias por reglas |

El manejador `apps/comun/api.py` normaliza excepciones reconocidas por DRF. Los errores no controlados 500 no tienen un JSON uniforme garantizado. La validación semántica del DSL tiene una respuesta propia (sección 5).

Toda respuesta incluye el encabezado `X-Correlation-Id` para rastrear errores (RNF-22).

### 1.7 Idempotencia

El checkout exige `Idempotency-Key` (texto no vacío de hasta 200 caracteres; se recomienda UUID generado por la interfaz).
Repetir la misma solicitud con la misma clave devuelve el mismo pedido, sin crear otro (RF-14).

---

## 2. Identidad y cuentas

### POST `/auth/registro` [Código] - RF-05
Público. Crea una cuenta con rol `cliente`.

```jsonc
// Solicitud
{
  "nombre": "Ana",
  "apellidos": "Mora Solís",
  "telefono": "88887777",
  "correo": "ana@correo.com",
  "contrasena": "Segura123!"
}
// 201
{ "id": 12, "nombre": "Ana", "apellidos": "Mora Solís", "correo": "ana@correo.com", "rol": "cliente" }
```
Errores: 400 `validacion` (correo duplicado, contraseña débil, teléfono inválido).

### POST `/auth/login` [Código] - RF-06
```jsonc
// Solicitud
{ "correo": "ana@correo.com", "contrasena": "Segura123!" }
// 200
{
  "access": "<jwt>",
  "refresh": "<jwt>",
  "usuario": { "id": 12, "nombre": "Ana", "rol": "cliente" }
}
```
Errores: 401 `no_autenticado` con mensaje genérico ("Correo o contraseña incorrectos").

### POST `/auth/refresh` [Código]
```jsonc
{ "refresh": "<jwt>" }  // -> 200 { "access": "<jwt>" }
```

### POST `/auth/logout` [Código] - RF-06
Autenticado. `{ "refresh": "<jwt>" }` -> 204.

### GET `/auth/yo` [Código]
Autenticado, cualquier rol. Devuelve `id`, `nombre`, `apellidos`, `correo`, `rol`, `telefono` y `fecha_registro`.

### PATCH `/auth/yo` [Código] - RF-06

Autenticado. Actualiza parcialmente `nombre`, `apellidos` y `telefono` de la cuenta propia. No modifica correo ni rol.

```json
{"nombre":"Ana","apellidos":"Mora Solís","telefono":"88887777"}
```

200: perfil actualizado; 400: datos inválidos. Los nombres tienen mínimo 2 caracteres y el teléfono requiere 8 dígitos.

### POST `/auth/recuperar` [Código] - RF-07
`{ "correo": "..." }` -> 202 siempre, exista o no la cuenta. En el prototipo el enlace se
envía un código por el backend de correo configurado (consola por defecto). El token se almacena como hash SHA-256 y vence en 30 minutos.

### POST `/auth/recuperar/confirmar` [Código] - RF-07
`{ "token": "...", "contrasena_nueva": "..." }` -> 204. Error 400 si el token es inválido, venció, ya se usó o la contraseña no cumple validaciones. Al cambiarla se invalidan los tokens de recuperación pendientes y los refresh vigentes de la cuenta.

---

## 3. Catálogo

Lectura pública. Escritura (POST/PATCH) solo `administrador`. Los elementos inactivos no se
devuelven al público; el administrador los ve con `?incluir_inactivos=true`.

### GET `/categorias-servicio` [Código] - RF-01
```json
[ { "id": 1, "nombre": "Cejas", "descripcion": "..." } ]
```

### GET `/servicios` [Código] - RF-01, RF-02
Filtros: `q`, `categoria`, `precio_min`, `precio_max`, `orden` (`precio`, `-precio`, `nombre`). Paginado.
```json
{
  "id": 4,
  "nombre": "Diseño de cejas",
  "descripcion": "...",
  "categoria": { "id": 1, "nombre": "Cejas" },
  "duracion_minutos": 45,
  "precio": "12000.00",
  "imagen": "",
  "activo": true
}
```

### GET `/servicios/{id}` [Código] - RF-04
Mismo objeto.

### POST `/servicios`, PATCH `/servicios/{id}` [Código] - RF-19
Administrador. Desactivar = `PATCH { "activo": false }` (no hay borrado físico).
Cambios de precio y estado, y creaciones, quedan en auditoría.
Solicitud de creación: `nombre`, `categoria_id`, `precio`, `duracion_minutos` (1–1440); opcionales `descripcion`, `activo`, `imagen`. PATCH es parcial. 201 al crear, 200 al actualizar.
**Brecha localizada:** Servicio no tiene campo `imagen_url`, pero el guardado genérico transforma `imagen` en `imagen_url` incluso con su valor por defecto en POST. Debe corregirse y probarse la creación de servicios; no se garantiza que ese flujo funcione. La lectura devuelve `imagen` vacía.

### GET `/categorias-producto` [Código] - RF-03

### GET `/productos` [Código] - RF-03
Filtros: `?q=&categoria=&precio_min=&precio_max=&orden=precio|-precio|nombre`. Paginado.
```json
{
  "id": 30,
  "sku": "SH-001",
  "nombre": "Shampoo reparador",
  "descripcion": "...",
  "categoria": { "id": 2, "nombre": "Cabello" },
  "precio": "8500.00",
  "imagen": "https://.../sh001.jpg",
  "disponible": 14,
  "activo": true
}
```
`disponible` = cantidad disponible menos reservada. Es informativo; se revalida al comprar.

### GET `/productos/{id}` [Código] - RF-04

### POST `/productos`, PATCH `/productos/{id}` [Código] - RF-19
Administrador. Solicitud de creación: `sku`, `nombre`, `categoria_id`, `precio`; opcionales `descripcion`, `imagen` (URL o vacío), `activo`. SKU normalizado a mayúsculas. PATCH parcial. 201/200; 400 para SKU duplicado. La creación no garantiza por sí sola un registro de inventario: verificar existencias o utilizar ETL.

No se localizaron rutas de escritura de categorías ni borrado físico de servicios/productos; desactivación mediante PATCH.

---

## 4. Disponibilidad, agente y citas

### GET `/servicios/{id}/disponibilidad?fecha=2026-11-20` [Código] - RF-08
Público. Bloques libres para ese servicio y día, según horario, feriados, bloqueos (definidos
con el DSL) y citas activas. No incluye horas pasadas.
```json
{
  "servicio_id": 4,
  "fecha": "2026-11-20",
  "duracion_minutos": 45,
  "bloques": [
    { "inicio": "2026-11-20T09:00:00-06:00", "fin": "2026-11-20T09:45:00-06:00" },
    { "inicio": "2026-11-20T09:45:00-06:00", "fin": "2026-11-20T10:30:00-06:00" }
  ]
}
```
Si el día es feriado o está cerrado: `bloques: []` y `motivo: "feriado"` o `"cerrado"`.

### GET `/servicios/{id}/sugerencias?inicio=2026-11-20T14:00:00-06:00` [Código] - RF-27
Público. **BeautyAdvisor Agent**: cuando el horario pedido está ocupado, devuelve hasta 3
alternativas cercanas. Busca primero en la fecha solicitada y luego hasta 14 días hacia
adelante. Solo lectura.
```json
{
  "solicitado": "2026-11-20T14:00:00-06:00",
  "disponible": false,
  "alternativas": [
    { "inicio": "2026-11-20T14:45:00-06:00", "fin": "2026-11-20T15:30:00-06:00" },
    { "inicio": "2026-11-20T13:15:00-06:00", "fin": "2026-11-20T14:00:00-06:00" },
    { "inicio": "2026-11-21T09:00:00-06:00", "fin": "2026-11-21T09:45:00-06:00" }
  ],
  "mensaje": "Ese horario está ocupado. Estas son las opciones más cercanas."
}
```
Sin alternativas: `alternativas: []` y un mensaje explicativo. Si el agente falla, responde
503 `agente_no_disponible` y el frontend sigue mostrando la disponibilidad normal (RNF-25).

### POST `/servicios/{id}/asistente` [Código] - RF-27, RNF-24, RNF-25

Público. BeautyAdvisor interpreta preferencias en lenguaje natural mediante Google Gemini. El servicio debe existir y estar activo. No recibe identificadores de clientes ni realiza reservas.

Solicitud JSON:

```json
{"texto":"Quiero una cita el próximo viernes por la tarde"}
```

`texto` es obligatorio, sin espacios extremos, máximo 300 caracteres. Límite por usuario autenticado o IP anónima: `ASISTENTE_LIMITE` (10/min por defecto).

200 — ejemplo ilustrativo de respuesta de IA:

```json
{
  "origen": "ia",
  "modelo": "gemini-3.5-flash-lite",
  "mensaje": "Estas opciones están disponibles para el servicio.",
  "opciones": [{"inicio":"2026-12-04T14:00:00-06:00","fin":"2026-12-04T14:45:00-06:00"}],
  "descartadas": 0,
  "herramientas_usadas": 2,
  "segundos": 1.8
}
```

200 — respaldo ilustrativo:

```json
{
  "origen": "reglas",
  "mensaje": "El asistente inteligente no está disponible ahora. Estos son los próximos horarios libres.",
  "opciones": [],
  "descartadas": 0,
  "motivo_respaldo": "No hay GEMINI_API_KEY configurada."
}
```

El respaldo devuelve hasta tres próximos bloques libres (puede devolver cero), no garantiza interpretar la preferencia textual. Los campos `modelo`, `herramientas_usadas` y `segundos` corresponden a la respuesta de IA, no al respaldo. 400 para entrada inválida, 404 para servicio inexistente/inactivo, 429 por límite de consultas. La falla habitual del proveedor se maneja con respuesta 200 de reglas, distinta del 503 del endpoint GET de sugerencias.

**Herramientas y controles:**

- `consultar_disponibilidad(fecha)` devuelve horas libres del servicio de la página.
- `sugerir_cercanos(fecha, hora)` consulta el mecanismo determinista de hasta tres alternativas.
- Las fechas solicitadas a las herramientas se limitan a hoy y los siguientes 30 días; `sugerir_cercanos` puede extender la búsqueda 14 días desde la fecha solicitada. No hay un límite absoluto de 30 días para todas las opciones de esa herramienta en el código actual.
- Máximo configurado de 6 llamadas remotas de herramientas y 3 opciones finales. Se descartan duplicados, opciones que no provienen de herramientas y horarios que dejaron de estar libres.
- `GEMINI_MODELO` permite una lista de modelos; ante errores 404, 429, 500, 503 o 504 del proveedor se intenta el siguiente modelo si queda tiempo.
- `GEMINI_TIEMPO_MAXIMO_MS=30000` y `GEMINI_TIEMPO_POR_MODELO_MS=12000` son valores predeterminados del presupuesto de intentos y timeout del cliente, no una garantía de latencia extremo a extremo.
- Sin clave, ante errores de red, JSON inválido o propuestas completamente inválidas se utiliza el respaldo. La confirmación de una cita siempre requiere POST `/citas`.
- La salida textual del modelo no es una fuente de autoridad; la interfaz debe tratarla como texto y usar únicamente los bloques validados. No se certifica inmunidad frente a prompt injection.

Fuentes: `backend/apps/agente/asistente.py`, `views.py`, `services.py`, `backend/config/settings.py`.

### POST `/citas` [Código] - RF-09
Cliente. Revalida dentro de una transacción. PostgreSQL impide solapamientos de citas
confirmadas del mismo servicio o del mismo especialista asignado.
```jsonc
// Solicitud
{ "servicio_id": 4, "inicio": "2026-11-20T09:00:00-06:00" }
// 201
{
  "id": 88,
  "servicio": { "id": 4, "nombre": "Diseño de cejas" },
  "inicio": "2026-11-20T09:00:00-06:00",
  "fin": "2026-11-20T09:45:00-06:00",
  "estado": "confirmada",
  "especialista": null
}
```
Errores: 409 `horario_ocupado` (el frontend puede llamar a `/sugerencias` en ese momento),
400 `validacion` (hora pasada o fuera de horario), 404 para servicio inexistente/inactivo. La reserva crea una cita confirmada sin especialista asignado.

### GET `/citas/mias` [Código] - RF-10
Cliente. Filtro opcional `?estado=confirmada`. Paginado.

### POST `/citas/{id}/cancelar` [Código] - RF-10
Cliente dueño de la cita. -> 200 con la cita en estado `cancelada`.
Errores: 403 si es ajena, 409 `fuera_de_plazo` si faltan menos de 24 h.

### POST `/citas/{id}/reprogramar` [Código] - RF-10
`{ "inicio": "..." }` → 200 con la cita actualizada. Conserva servicio, cliente y especialista asignado; excluye la propia cita al recalcular disponibilidad. Aplica la regla de 24 horas y las restricciones de solapamiento.

### Estados de cita
`confirmada` -> `cancelada` | `completada`. No hay otras transiciones.

### Administración de citas [Código] - RF-11
- GET `/admin/citas?fecha=2026-11-20&servicio=4` - calendario global.
- POST `/admin/citas` - cita manual `{ "cliente_id", "servicio_id", "inicio" }`.
- PATCH `/admin/citas/{id}` - `{ "especialista_id": 5 }` para asignar.
- POST `/admin/citas/{id}/cancelar` - sin restricción de 24 h; requiere `{ "motivo": "..." }`.
- POST `/admin/citas/{id}/completar`.

### Agenda del especialista [Código] - RF-12
- GET `/especialista/citas?fecha=2026-12-04&servicio=4` - solo citas asignadas al usuario, paginadas, ordenadas por inicio e ID. Ambos filtros son opcionales. No hay filtro de estado en el backend de esta agenda.
- POST `/especialista/citas/{id}/atender` - sin cuerpo; 200 con cita `completada`, 403 si es ajena, 404 si no existe, 409 si no está confirmada. Registra auditoría.
- La interfaz `/agenda/` consume estas rutas. El objeto de cita no incluye nombre del cliente.

La asignación administrativa acepta `especialista_id` entero o null, solo para citas confirmadas; verifica que el especialista esté activo y habilitado para el servicio. La cancelación administrativa exige motivo y no está sujeta a 24 horas. No se localizó una operación administrativa separada de reprogramación.

---

## 5. Reglas de horario (DSL) - RF-22

El administrador define horario de atención, feriados y bloqueos escribiendo un texto en el
DSL de horarios (la gramática se especifica en `docs/dsl.md`). El backend lo valida, lo
traduce a registros de `HORARIO_ATENCION` y `BLOQUEO_AGENDA`, y desde ese momento la
disponibilidad y el agente lo usan.

### GET `/admin/horario` [Código]
Administrador. Devuelve el texto vigente y su interpretación.
```json
{
  "fuente": "lunes a viernes 09:00-18:00\nsabado 09:00-13:00\nferiado 2026-12-25 \"Navidad\"",
  "reglas": {
    "horarios": [ { "dia": "lunes", "inicio": "09:00", "fin": "18:00" } ],
    "feriados": [ { "fecha": "2026-12-25", "hasta": "2026-12-25", "motivo": "Navidad" } ],
    "bloqueos": [],
    "intervalo": 15
  },
  "actualizado_en": "2026-11-12T19:50:00-06:00",
  "actualizado_por": "admin@silkroad.cr"
}
```

### POST `/admin/horario/validar` [Código]
Administrador. Revisa el texto **sin guardarlo** (para mostrar errores mientras escribe).
```jsonc
// Solicitud
{ "fuente": "lunes a viernes 09:00-18:00\nferiado 2026-13-40" }
// 200
{
  "valido": false,
  "errores": [ { "linea": 2, "columna": 9, "mensaje": "Fecha inválida: 2026-13-40" } ],
  "advertencias": [],
  "reglas": null
}
```

### PUT `/admin/horario` [Código]
Administrador. Guarda y aplica. Si el texto es inválido -> 400 con la misma lista de errores.
El 400 semántico devuelve el objeto `valido`, `errores`, `advertencias`, `reglas`, no la envoltura general. GET sin configuración devuelve fuente vacía y otros campos nulos. PUT válido devuelve configuración y `citas_afectadas` (lista de IDs); conserva bloqueos manuales. Si hay citas confirmadas que quedan fuera del nuevo horario, **no se cancelan**: la respuesta
las lista en `citas_afectadas` para que el administrador decida (RF-22).

---

## 6. Carrito

El carrito del visitante vive en el navegador (localStorage), como indica el Modelo de Datos
(sección 4.1). El del cliente vive en la BD.

### POST `/carrito/validar` [Código] - RF-13
Público para cualquier rol. El frontend envía el carrito local; el backend devuelve precios vigentes y stock. El total suma solo líneas válidas; validar no reserva stock. Se agrupan cantidades por producto (hasta 100 elementos de entrada).
```jsonc
// Solicitud
{ "items": [ { "producto_id": 30, "cantidad": 2 } ] }
// 200
{
  "items": [
    { "producto_id": 30, "nombre": "Shampoo reparador", "precio": "8500.00",
      "cantidad": 2, "subtotal": "17000.00", "disponible": 14, "valido": true }
  ],
  "total": "17000.00"
}
```

### GET `/carrito` [Código] - RF-13
Cliente. Mismo formato de respuesta.

### POST `/carrito/items` [Código]
Cliente. `{ "producto_id": 30, "cantidad": 1 }`. Si el producto ya está, suma la cantidad.
Errores: 409 `stock_insuficiente`, 400 si supera 10 unidades por producto (R6).

### PATCH `/carrito/items/{producto_id}` [Código]
`{ "cantidad": 3 }`. Cantidad 0 equivale a eliminar.

### DELETE `/carrito/items/{producto_id}` [Código]
Cliente. 204 sin cuerpo.

### POST `/carrito/fusionar` [Código]
Cliente. Al iniciar sesión, el frontend envía el carrito local para unirlo al persistente.
`{ "items": [ ... ] }` -> 200 con el carrito resultante.

---

## 7. Direcciones - RF-18

Solo cliente. GET devuelve arreglo de direcciones propias activas; POST 201; PATCH parcial 200; DELETE lógico 204. Una dirección ajena o inactiva devuelve 404 en PATCH/DELETE. Marcar una como predeterminada desmarca las demás.

- GET `/direcciones` [Código]
- POST `/direcciones` [Código]
- PATCH `/direcciones/{id}` [Código]
- DELETE `/direcciones/{id}` [Código]

```json
{
  "id": 3,
  "provincia": "Alajuela",
  "canton": "Alajuela",
  "distrito": "San José",
  "detalle": "200 m norte de la iglesia",
  "telefono": "88887777",
  "predeterminada": true
}
```

---

## 8. Checkout, pagos y pedidos

### POST `/checkout` [Código] - RF-14, ADR-003
Cliente. Encabezado obligatorio `Idempotency-Key`. Toma el carrito persistente, revalida
precios y stock, crea el pedido en `pendiente_pago`, **reserva temporalmente el stock**
(15 minutos) y crea el pago en `pendiente`.
```jsonc
// Solicitud
{ "direccion_id": 3, "metodo_entrega": "envio", "metodo_pago": "tarjeta" }
// 201
{
  "pedido": {
    "id": 501,
    "estado": "pendiente_pago",
    "subtotal": "17000.00",
    "envio": "2500.00",
    "total": "19500.00",
    "lineas": [ { "producto_id": 30, "nombre": "Shampoo reparador", "cantidad": 2,
                  "precio_unitario": "8500.00", "subtotal": "17000.00" } ]
  },
  "pago": {
    "id": 77,
    "estado": "pendiente",
    "url_pago": "/pago-simulado/77",
    "expira_en": "2026-11-20T10:15:00-06:00"
  }
}
```
`metodo_entrega`: `envio` | `retiro_local`. `metodo_pago` en el prototipo: `tarjeta`
(pasarela simulada). El demo cobra ₡2 500 por envío y ₡0 por retiro. Una repetición
con la misma clave y solicitud devuelve 200 con el mismo pedido. Errores: 409 `stock_insuficiente`, 400 carrito vacío o dirección ajena,
409 `operacion_repetida`.

### Pasarela simulada [Código] - RF-15
La pasarela real se reemplaza por un adaptador simulado (decisión registrada en el registro de cambios arquitectónicos). SINPE y contra entrega no están admitidos en el serializer Checkout vigente. El flujo implementado consta de dos operaciones lógicas:

1. **POST `/pasarela-simulada/pagos/{id}`** - lo llama la pantalla de "pago simulado" del
   frontend, que hace el papel de la página de la pasarela. Requiere rol cliente y pago propio pendiente.
   `{ "tarjeta": "4242424242424242" }` -> 202. Tarjetas de prueba:
   - `4242424242424242`: aprobado
   - `4000000000000002`: rechazado
   - `4000000000009995`: queda pendiente (sirve para probar la expiración)

   El sistema **no guarda el número de tarjeta**, solo los últimos 4 dígitos.
2. El endpoint de simulación construye un evento firmado y lo procesa internamente mediante `recibir`, sin una llamada HTTP externa. También existe **POST `/webhooks/pagos/simulada`** para recibir eventos firmados, sin JWT, con `X-Firma: <HMAC-SHA256 del cuerpo>`:
   ```json
   { "id_evento": "evt_9f2c", "tipo": "pago.aprobado", "referencia": "pay_77", "monto": "19500.00" }
   ```
   El backend verifica la firma, deduplica por `id_evento` y, si es aprobado, confirma el
   pedido y convierte la reserva de stock en descuento definitivo exactamente una vez.
   Un webhook con firma inválida o monto discordante -> 400 y no cambia nada. 200 con `{"resultado":"aprobado"}` (u otro resultado de procesamiento). Eventos tardíos no reactivan reservas vencidas; pagos no pendientes se ignoran. La liberación periódica requiere ejecutar o programar `python manage.py liberar_reservas_vencidas`.

### GET `/pagos/{id}` [Código]
Cliente dueño. Para que el frontend consulte el resultado después del pago:
`{ "id": 77, "estado": "aprobado", "pedido_id": 501 }`.
Estados de pago: `pendiente` -> `aprobado` | `rechazado` | `expirado`.

### GET `/pedidos` y GET `/pedidos/{id}` [Código] - RF-17
Cliente. Solo los propios (403 si es ajeno). El detalle incluye `historial` de estados.

### Estados de pedido
`pendiente_pago` -> `pagado` -> `en_preparacion` -> `enviado` -> `entregado`;
`pendiente_pago` -> `cancelado` (pago rechazado o expirado, libera la reserva);
`pagado` -> `cancelado` solo por administrador (devuelve el stock).

### Administración de pedidos [Código] - RF-21
- GET `/admin/pedidos?estado=pagado`
- POST `/admin/pedidos/{id}/estado` - `{ "estado": "en_preparacion", "motivo": "" }`.
  409 `transicion_invalida` si no está permitida.

---

## 9. Inventario - RF-16, RF-20

### GET `/admin/inventario?stock_bajo=true` [Código]
Administrador. Paginado. Stock libre = cantidad disponible menos reservada; stock bajo cuando el libre es menor o igual al mínimo.
```json
{ "producto_id": 30, "sku": "SH-001", "nombre": "Shampoo reparador",
  "cantidad_disponible": 14, "cantidad_reservada": 2, "stock_minimo": 5,
  "stock_bajo": false, "version": 7 }
```

### POST `/admin/inventario/{producto_id}/ajustes` [Código] - RF-20
`{ "cantidad_nueva": 20, "motivo": "Conteo físico", "version": 7 }`.
Si `version` no coincide (alguien lo cambió antes) -> 409 `conflicto_version`, para no
sobrescribir movimientos concurrentes. Si la nueva cantidad es inferior a las unidades reservadas, 409 `stock_insuficiente`. Respuesta 200 con inventario actualizado.

---

## 10. Importación CSV (ETL) - RF-28

Dos pasos: vista previa y confirmación (Arquitectura, sección 7).

### POST `/admin/importaciones` [Código]
Administrador. `multipart/form-data` con el campo `archivo`. Columnas esperadas:
`sku,nombre,categoria,precio,stock,umbral_minimo,activo`.
```jsonc
// 201
{
  "id": 9,
  "estado": "vista_previa",
  "filas_totales": 60,
  "validas": 55,
  "rechazadas": 5,
  "crear": 40,
  "actualizar": 15,
  "errores": [ { "fila": 12, "campo": "precio", "mensaje": "El precio no puede ser negativo." } ]
}
```
Errores: 400 si no es CSV UTF-8, los encabezados no coinciden o supera 2 MiB.
Se admite coma o punto y coma como separador. La primera fila válida de un SKU se
conserva y las siguientes del mismo SKU se rechazan. Si el contenido ya se subió,
se devuelve la importación existente con 200.

### POST `/admin/importaciones/{id}/confirmar` [Código]
Aplica solo las filas válidas. -> 200 con `estado: "aplicada"` y conteos finales.
Confirmar dos veces -> 409 `transicion_invalida`. Si el stock del CSV es inferior a las
unidades reservadas al confirmar, responde 409 `stock_insuficiente` y revierte la carga.

### GET `/admin/importaciones/{id}` [Código]
Administrador. 200 con el resumen de la importación; 404 si no existe. Cualquier administrador autorizado puede consultar o confirmar, no solo quien cargó el archivo. Las categorías inexistentes se crean durante la confirmación; la vista previa no cambia catálogo ni inventario.

---

## 11. Panel administrativo [Código]

- GET `/admin/dashboard` - RF-23
  ```json
  { "citas_hoy": 6, "pedidos_nuevos": 3, "ventas_hoy": "45500.00", "productos_stock_bajo": 2 }
  ```
- GET `/admin/auditoria?entidad=producto&desde=2026-11-01` - RF-25

---

## 12. Resumen de endpoints por rol

| Operación | Visitante | Cliente | Especialista | Admin |
|---|---|---|---|---|
| Catálogo GET, disponibilidad y sugerencias | Sí | Sí | Sí | Sí |
| Asistente Gemini, carrito/validar | Sí | Sí | Sí | Sí |
| Registro, login, recuperación | Pública | Pública | Pública | Pública |
| Refresh | Token válido | Token válido | Token válido | Token válido |
| Perfil y logout | No | Propio | Propio | Propio |
| Citas propias, carrito persistente, direcciones, checkout, pedidos y pagos | No | Propios | No | No |
| Agenda especialista y atención | No | No | Asignadas | No |
| `/admin/*`, escritura de catálogo | No | No | No | Sí |
| Webhook simulado | Firma válida | Firma válida | Firma válida | Firma válida |

Las rutas públicas con JWT opcional pueden rechazar un token inválido. El webhook no utiliza autenticación JWT y valida la firma. Los permisos se comprueban en el servidor, independientemente de los controles de interfaz. Esta tabla sirve de base para RF-26 y PR-RBAC.

---

## 13. Decisiones históricas de la revisión (JP, 12/11/2026)

| # | Pregunta | Decisión |
|---|---|---|
| 1 | Nombres de campos en español o en inglés | **Español**, siguiendo el Modelo de Datos. |
| 2 | Dónde guarda el frontend los tokens | **Token de acceso en memoria y token de refresco en localStorage.** Al recargar la página, el frontend usa el refresh para pedir un nuevo access (`POST /auth/refresh`). |
| 3 | Endpoints faltantes para las pantallas del prototipo de Figma | **Ninguno.** El contrato cubre todas las pantallas. |
| 4 | Tamaño de página por defecto | **20** (máximo 100). |

Con esto el contrato queda aprobado como versión 1.0 para la Etapa 2. Cualquier cambio
posterior se hace primero aquí y se registra en `docs/registro-cambios-arquitectonicos.md`.


---

## 14. Revisión de Etapa 3

| Cambio | Decisión vigente localizada | Referencia |
|---|---|---|
| Frontend | Django Templates, HTML, CSS y JS | `backend/apps/core/`, `config/urls.py` |
| JWT | Refresh sin rotación; logout con blacklist | `config/settings.py`, `apps/identidad/views.py` |
| Agente | Gemini con herramientas de lectura y respaldo | `apps/agente/asistente.py` |
| Agenda | Consulta y atención por especialista | `apps/citas/views.py`, `core/.../agenda.js` |
| Checkout | Solo tarjeta simulada, clave idempotente, reserva de 15 minutos | `apps/pedidos/services.py`, `apps/pagos/services.py` |
| ETL | Vista previa y confirmación transaccional | `apps/importacion/services.py` |

La aprobación de JP del 12/11/2026 corresponde a la versión 1.0; esta revisión 2.0 requiere ratificación del equipo. Registrar las decisiones en `registro-cambios-arquitectonicos.md`.

## 15. Evidencias, límites y cierre

- El registro [pruebas.txt](evidencias/pruebas.txt) reporta 62 pruebas exitosas (7.110 s) y una consulta real de Gemini HTTP 200. No equivale a verificar cada operación ni a una nueva ejecución de esta revisión.
- [Carga de datos](evidencias/carga-datos-demo.txt), [vista previa ETL](evidencias/etl-vista-previa.png) e [importación aplicada](evidencias/etl-importacion-aplicada.png) son evidencias existentes.
- La aplicación de notificaciones no tiene rutas propias registradas; el correo de recuperación usa el backend configurado. Confirmaciones automáticas de citas/pedidos no se acreditan por este contrato.
- No se localizaron endpoints de gestión de roles, escritura de categorías ni reprogramación administrativa separada. El máximo de 10 unidades por producto es una constante de código, no una configuración administrativa expuesta.
- Revisar la creación de servicios por la discrepancia de `imagen_url` (sección 3), los casos de concurrencia y las validaciones manuales E2E y responsive.
- La configuración Swagger aún declara Etapa 2 y versión 0.1.0 en `SPECTACULAR_SETTINGS`; actualizar su metadata sin cambiar `/api/v1/`.
- Los objetivos de rendimiento, cobertura y seguridad de los RNF requieren evidencias específicas. El timeout de Gemini no acredita el objetivo de latencia.
- No subir claves reales ni archivos `.env`. Revisar la advertencia de longitud de clave JWT reportada en la evidencia.

Este contrato documenta el código localizado en el ZIP indicado; no modifica el repositorio ni certifica una instalación o ejecución nueva.
