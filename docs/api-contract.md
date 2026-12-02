# Contrato de la API - SilkRoad Estética (Etapa 2)

Versión: 1.0 (12/11/2026) - propuesto por David, revisado y aprobado por JP (sección 13).

Este documento es la especificación de la API REST entre el frontend (React) y el backend
(Django + Django REST Framework). Cuando esté implementada, la documentación navegable se
genera automáticamente con OpenAPI/Swagger en `/api/docs/`; si hay diferencias, se corrige
este documento y se registra el cambio (SDD).

Cada endpoint indica su prioridad para la Etapa 2:

- **[E2E]**: parte de los casos de uso prioritarios que deben funcionar de extremo a extremo.
- **[P2]**: se implementa si hay tiempo en esta etapa; si no, pasa a la Etapa 3.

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
- Cerrar sesión invalida el token de refresco (lista negra), cumpliendo RF-06.
- Roles: `cliente`, `administrador`, `especialista`. El visitante no tiene token.
- La autorización se valida siempre en el servidor (RNF-03).

### 1.3 Fechas y horas

- Formato ISO 8601 **con desfase**: `2026-11-20T14:00:00-06:00`.
- El backend responde siempre en hora de Costa Rica (`-06:00`) y almacena en UTC (RNF-16).
- Fechas sin hora (por ejemplo para consultar disponibilidad): `YYYY-MM-DD`.

### 1.4 Dinero

- Montos en colones como **texto decimal** con dos decimales: `"15000.00"`.
  Se usa texto para no perder precisión en JavaScript.

### 1.5 Paginación

Listados paginados con `?page=1&page_size=20` (máximo 100). Respuesta:

```json
{
  "total": 57,
  "pagina": 1,
  "paginas": 3,
  "resultados": [ ... ]
}
```

### 1.6 Formato de error (único para toda la API)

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
| 500 | `error_interno` | Error no controlado (se registra con id de correlación) |

Toda respuesta incluye el encabezado `X-Correlation-Id` para rastrear errores (RNF-22).

### 1.7 Idempotencia

El checkout exige el encabezado `Idempotency-Key: <uuid generado por el frontend>`.
Repetir la misma solicitud con la misma clave devuelve el mismo pedido, sin crear otro (RF-14).

---

## 2. Identidad y cuentas

### POST `/auth/registro` [E2E] - RF-05
Público. Crea una cuenta con rol `cliente`.

```json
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

### POST `/auth/login` [E2E] - RF-06
```json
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

### POST `/auth/refresh` [E2E]
```json
{ "refresh": "<jwt>" }  // -> 200 { "access": "<jwt>" }
```

### POST `/auth/logout` [E2E] - RF-06
Autenticado. `{ "refresh": "<jwt>" }` -> 204.

### GET `/auth/yo` [E2E]
Autenticado. Devuelve el usuario actual (mismo formato que `usuario` del login, más teléfono).

### POST `/auth/recuperar` [P2] - RF-07
`{ "correo": "..." }` -> 202 siempre, exista o no la cuenta. En el prototipo el enlace se
"envía" por el adaptador de correo de consola.

### POST `/auth/recuperar/confirmar` [P2] - RF-07
`{ "token": "...", "contrasena_nueva": "..." }` -> 204. Error 400 si el token venció o ya se usó.

---

## 3. Catálogo

Lectura pública. Escritura (POST/PATCH) solo `administrador`. Los elementos inactivos no se
devuelven al público; el administrador los ve con `?incluir_inactivos=true`.

### GET `/categorias-servicio` [E2E] - RF-01
```json
[ { "id": 1, "nombre": "Cejas", "descripcion": "..." } ]
```

### GET `/servicios` [E2E] - RF-01, RF-02
Filtros: `?q=texto&categoria=1`. Paginado.
```json
{
  "id": 4,
  "nombre": "Diseño de cejas",
  "descripcion": "...",
  "categoria": { "id": 1, "nombre": "Cejas" },
  "duracion_minutos": 45,
  "precio": "12000.00",
  "imagen": "https://.../cejas.jpg",
  "activo": true
}
```

### GET `/servicios/{id}` [E2E] - RF-04
Mismo objeto.

### POST `/servicios`, PATCH `/servicios/{id}` [P2] - RF-19
Administrador. Desactivar = `PATCH { "activo": false }` (no hay borrado físico).
Cambios de precio y estado quedan en auditoría.

### GET `/categorias-producto` [E2E] - RF-03

### GET `/productos` [E2E] - RF-03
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

### GET `/productos/{id}` [E2E] - RF-04

### POST `/productos`, PATCH `/productos/{id}` [P2] - RF-19
Administrador.

---

## 4. Disponibilidad, agente y citas

### GET `/servicios/{id}/disponibilidad?fecha=2026-11-20` [E2E] - RF-08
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

### GET `/servicios/{id}/sugerencias?inicio=2026-11-20T14:00:00-06:00` [E2E] - RF-27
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

### POST `/citas` [E2E] - RF-09
Cliente. Revalida dentro de una transacción. PostgreSQL impide solapamientos de citas
confirmadas del mismo servicio o del mismo especialista asignado.
```json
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
400 `validacion` (hora pasada, fuera de horario, servicio inactivo).

### GET `/citas/mias` [E2E] - RF-10
Cliente. Filtro opcional `?estado=confirmada`. Paginado.

### POST `/citas/{id}/cancelar` [E2E] - RF-10
Cliente dueño de la cita. -> 200 con la cita en estado `cancelada`.
Errores: 403 si es ajena, 409 `fuera_de_plazo` si faltan menos de 24 h.

### POST `/citas/{id}/reprogramar` [P2] - RF-10
`{ "inicio": "..." }`. Mismas reglas que cancelar y que crear.

### Estados de cita
`confirmada` -> `cancelada` | `completada`. No hay otras transiciones.

### Administración de citas [P2] - RF-11
- GET `/admin/citas?fecha=2026-11-20&servicio=4` - calendario global.
- POST `/admin/citas` - cita manual `{ "cliente_id", "servicio_id", "inicio" }`.
- PATCH `/admin/citas/{id}` - `{ "especialista_id": 5 }` para asignar.
- POST `/admin/citas/{id}/cancelar` - sin restricción de 24 h; requiere `{ "motivo": "..." }`.
- POST `/admin/citas/{id}/completar`.

### Agenda del especialista [P2] - RF-12
- GET `/especialista/citas?fecha=...` - solo sus citas asignadas.
- POST `/especialista/citas/{id}/atender` - marca `completada`; 403 si no está asignada a él.

---

## 5. Reglas de horario (DSL) - RF-22

El administrador define horario de atención, feriados y bloqueos escribiendo un texto en el
DSL de horarios (la gramática se especifica en `docs/dsl.md`). El backend lo valida, lo
traduce a registros de `HORARIO_ATENCION` y `BLOQUEO_AGENDA`, y desde ese momento la
disponibilidad y el agente lo usan.

### GET `/admin/horario` [E2E]
Administrador. Devuelve el texto vigente y su interpretación.
```json
{
  "fuente": "lunes a viernes 09:00-18:00\nsabado 09:00-13:00\nferiado 2026-12-25 \"Navidad\"",
  "reglas": {
    "horarios": [ { "dia": "lunes", "inicio": "09:00", "fin": "18:00" } ],
    "feriados": [ { "fecha": "2026-12-25", "motivo": "Navidad" } ],
    "bloqueos": []
  },
  "actualizado_en": "2026-11-12T19:50:00-06:00",
  "actualizado_por": "admin@silkroad.cr"
}
```

### POST `/admin/horario/validar` [E2E]
Administrador. Revisa el texto **sin guardarlo** (para mostrar errores mientras escribe).
```json
// Solicitud
{ "fuente": "lunes a viernes 09:00-18:00\nferiado 2026-13-40" }
// 200
{
  "valido": false,
  "errores": [ { "linea": 2, "columna": 9, "mensaje": "Fecha inválida: 2026-13-40" } ],
  "reglas": null
}
```

### PUT `/admin/horario` [E2E]
Administrador. Guarda y aplica. Si el texto es inválido -> 400 con la misma lista de errores.
Si hay citas confirmadas que quedan fuera del nuevo horario, **no se cancelan**: la respuesta
las lista en `citas_afectadas` para que el administrador decida (RF-22).

---

## 6. Carrito

El carrito del visitante vive en el navegador (localStorage), como indica el Modelo de Datos
(sección 4.1). El del cliente vive en la BD.

### POST `/carrito/validar` [E2E] - RF-13
Público. El frontend envía el carrito local; el backend devuelve precios vigentes y stock.
```json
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

### GET `/carrito` [E2E] - RF-13
Cliente. Mismo formato de respuesta.

### POST `/carrito/items` [E2E]
Cliente. `{ "producto_id": 30, "cantidad": 1 }`. Si el producto ya está, suma la cantidad.
Errores: 409 `stock_insuficiente`, 400 si supera 10 unidades por producto (R6).

### PATCH `/carrito/items/{producto_id}` [E2E]
`{ "cantidad": 3 }`. Cantidad 0 equivale a eliminar.

### DELETE `/carrito/items/{producto_id}` [E2E]

### POST `/carrito/fusionar` [E2E]
Cliente. Al iniciar sesión, el frontend envía el carrito local para unirlo al persistente.
`{ "items": [ ... ] }` -> 200 con el carrito resultante.

---

## 7. Direcciones - RF-18

- GET `/direcciones` [E2E]
- POST `/direcciones` [E2E]
- PATCH `/direcciones/{id}` [P2]
- DELETE `/direcciones/{id}` [P2]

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

### POST `/checkout` [E2E] - RF-14, ADR-003
Cliente. Encabezado obligatorio `Idempotency-Key`. Toma el carrito persistente, revalida
precios y stock, crea el pedido en `pendiente_pago`, **reserva temporalmente el stock**
(15 minutos) y crea el pago en `pendiente`.
```json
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

### Pasarela simulada [E2E] - RF-15
La pasarela real se reemplaza por un adaptador simulado (decisión registrada en el registro
de cambios arquitectónicos). Funciona en dos pasos, igual que una pasarela real:

1. **POST `/pasarela-simulada/pagos/{id}`** - lo llama la pantalla de "pago simulado" del
   frontend, que hace el papel de la página de la pasarela.
   `{ "tarjeta": "4242424242424242" }` -> 202. Tarjetas de prueba:
   - `4242424242424242`: aprobado
   - `4000000000000002`: rechazado
   - `4000000000009995`: queda pendiente (sirve para probar la expiración)

   El sistema **no guarda el número de tarjeta**, solo los últimos 4 dígitos.
2. La pasarela simulada envía un **webhook firmado** a **POST `/webhooks/pagos/simulada`**
   con `X-Firma: <HMAC-SHA256 del cuerpo>`:
   ```json
   { "id_evento": "evt_9f2c", "tipo": "pago.aprobado", "referencia": "pay_77", "monto": "19500.00" }
   ```
   El backend verifica la firma, deduplica por `id_evento` y, si es aprobado, confirma el
   pedido y convierte la reserva de stock en descuento definitivo exactamente una vez.
   Un webhook con firma inválida -> 400 y no cambia nada.

### GET `/pagos/{id}` [E2E]
Cliente dueño. Para que el frontend consulte el resultado después del pago:
`{ "id": 77, "estado": "aprobado", "pedido_id": 501 }`.
Estados de pago: `pendiente` -> `aprobado` | `rechazado` | `expirado`.

### GET `/pedidos` y GET `/pedidos/{id}` [E2E] - RF-17
Cliente. Solo los propios (403 si es ajeno). El detalle incluye `historial` de estados.

### Estados de pedido
`pendiente_pago` -> `pagado` -> `en_preparacion` -> `enviado` -> `entregado`;
`pendiente_pago` -> `cancelado` (pago rechazado o expirado, libera la reserva);
`pagado` -> `cancelado` solo por administrador (devuelve el stock).

### Administración de pedidos [P2] - RF-21
- GET `/admin/pedidos?estado=pagado`
- POST `/admin/pedidos/{id}/estado` - `{ "estado": "en_preparacion", "motivo": "" }`.
  409 `transicion_invalida` si no está permitida.

---

## 9. Inventario - RF-16, RF-20

### GET `/admin/inventario?stock_bajo=true` [E2E]
Administrador.
```json
{ "producto_id": 30, "sku": "SH-001", "nombre": "Shampoo reparador",
  "cantidad_disponible": 14, "cantidad_reservada": 2, "stock_minimo": 5,
  "stock_bajo": false, "version": 7 }
```

### POST `/admin/inventario/{producto_id}/ajustes` [P2] - RF-20
`{ "cantidad_nueva": 20, "motivo": "Conteo físico", "version": 7 }`.
Si `version` no coincide (alguien lo cambió antes) -> 409 `conflicto_version`, para no
sobrescribir movimientos concurrentes.

---

## 10. Importación CSV (ETL) - RF-28

Dos pasos: vista previa y confirmación (Arquitectura, sección 7).

### POST `/admin/importaciones` [E2E]
Administrador. `multipart/form-data` con el campo `archivo`. Columnas esperadas:
`sku,nombre,categoria,precio,stock,umbral_minimo,activo`.
```json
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

### POST `/admin/importaciones/{id}/confirmar` [E2E]
Aplica solo las filas válidas. -> 200 con `estado: "aplicada"` y conteos finales.
Confirmar dos veces -> 409 `transicion_invalida`. Si el stock del CSV es inferior a las
unidades reservadas al confirmar, responde 409 `stock_insuficiente` y revierte la carga.

### GET `/admin/importaciones/{id}` [E2E]

---

## 11. Panel administrativo [P2]

- GET `/admin/dashboard` - RF-23
  ```json
  { "citas_hoy": 6, "pedidos_nuevos": 3, "ventas_hoy": "45500.00", "productos_stock_bajo": 2 }
  ```
- GET `/admin/auditoria?entidad=producto&desde=2026-11-01` - RF-25

---

## 12. Resumen de endpoints por rol

| Endpoint | Visitante | Cliente | Especialista | Admin |
|---|---|---|---|---|
| Catálogo (GET) | sí | sí | sí | sí |
| Disponibilidad y sugerencias | sí | sí | sí | sí |
| `/carrito/validar` | sí | sí | - | - |
| Citas propias, carrito, direcciones, checkout, pedidos | - | sí | - | - |
| `/especialista/*` | - | - | sí | - |
| `/admin/*`, escritura de catálogo | - | - | - | sí |

Esta tabla es la base de la matriz de pruebas de permisos (RF-26).

---

## 13. Decisiones de la revisión (JP, 12/11/2026)

| # | Pregunta | Decisión |
|---|---|---|
| 1 | Nombres de campos en español o en inglés | **Español**, siguiendo el Modelo de Datos. |
| 2 | Dónde guarda el frontend los tokens | **Token de acceso en memoria y token de refresco en localStorage.** Al recargar la página, el frontend usa el refresh para pedir un nuevo access (`POST /auth/refresh`). |
| 3 | Endpoints faltantes para las pantallas del prototipo de Figma | **Ninguno.** El contrato cubre todas las pantallas. |
| 4 | Tamaño de página por defecto | **20** (máximo 100). |

Con esto el contrato queda aprobado como versión 1.0 para la Etapa 2. Cualquier cambio
posterior se hace primero aquí y se registra en `docs/registro-cambios-arquitectonicos.md`.
