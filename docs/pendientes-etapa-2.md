# Pendientes de la Etapa 2 - SilkRoad Estética

Actualizado: 12/11/2026. **Entrega: viernes 21 de noviembre de 2026, antes de las 11:45 p.m.**

Este documento reúne todo lo que falta, por componente, en el orden recomendado.

Lo que más pesa en la nota (rúbrica de la Etapa 2):

| Criterio | Peso | Depende de |
|---|---|---|
| Funcionalidad principal (casos de uso de extremo a extremo) | 5% | Todos |
| Implementación de la arquitectura | 4% | Backend |
| Backend y API | 3% | Backend |
| Frontend y UI/UX | 3% | JP |
| Base de datos, Integración, Agente | 2% cada uno | Carlos, todos |
| ETL, DSL | 1.5% cada uno | Carlos |
| SDD y evolución de especificaciones | 1% | Todos |

---

## 1. Estado actual (lo que ya está hecho)

- [x] Contrato de la API v1.0, aprobado por JP: `docs/api-contract.md`
- [x] Especificación del DSL de horarios: `docs/dsl.md`
- [x] Registro de cambios arquitectónicos iniciado: `docs/registro-cambios-arquitectonicos.md`
- [x] Registro de uso de IA (sesiones de David): `docs/uso-ia.md`
- [x] Esqueleto del backend en Django, una app por componente del C4: `backend/`
- [x] Entorno local: `docker-compose.yml` + `backend/README.md` (probado: migra y sirve
      `/api/docs/`)

Para empezar: leer `backend/README.md` (cómo levantarlo y convenciones), luego
`docs/api-contract.md` (qué hay que construir) y `docs/registro-cambios-arquitectonicos.md`
(qué cambió respecto a la Etapa 1 y por qué).

---

## 2. Orden recomendado (camino crítico)

Cada paso desbloquea al siguiente. Si el tiempo se acaba, todo lo marcado **[E2E]** en el
contrato tiene prioridad sobre lo marcado **[P2]**.

1. Modelos y migraciones (base de todo).
2. `comun`: formato de errores, paginación y permisos por rol.
3. Identidad: registro, login, refresh, logout, `yo`.
4. Catálogo: listados y detalle.
5. Horario (DSL) y disponibilidad.
6. Citas: reservar y cancelar, con la restricción de exclusión.
7. Agente BeautyAdvisor.
8. Carrito, checkout, pasarela simulada, webhook y pedidos.
9. Importación CSV (ETL).
10. Datos de prueba (mínimo 50), pruebas y documentación.

Avisarle a JP cada vez que un grupo de endpoints quede listo, para que cambie los datos
simulados por la API real.

---

## 3. Base de datos, ETL y agente (Carlos)

### 3.1 Base de datos
- [ ] Esquema SQL a partir del Modelo de datos de la Etapa 1, **incluyendo los cambios del
      DSL** (RCA-04): tabla `CONFIGURACION_HORARIO` y campo `BLOQUEO_AGENDA.origen`.
- [ ] Traducir el SQL a `models.py` en cada app (nombres en español, `snake_case`). Las
      migraciones quedan como fuente de verdad (RCA-06).
- [ ] Agregar `"django.contrib.postgres"` a `INSTALLED_APPS` y una migración con
      `BtreeGistExtension()` antes de la de citas.
- [ ] Restricción de exclusión de citas (ADR-002): sin traslapes de `[inicio, fin)` para el
      mismo servicio cuando la cita está activa. Pista: `ExclusionConstraint` de
      `django.contrib.postgres.constraints` con `RangeOperators.OVERLAPS` sobre un rango
      de `inicio` y `fin`, `RangeOperators.EQUAL` sobre `servicio`, y
      `condition=Q(estado="confirmada")`.
- [ ] CHECK de no negativos (precio, cantidades, stock), `fin > inicio`, estados permitidos.
- [ ] Índices del Modelo de datos, sección 8 (incluye únicos de `sku`, correo, clave de
      idempotencia e `id_evento_externo`; índices parciales de carrito activo y dirección
      predeterminada).
- [ ] Usuario: usar el `User` de Django con rol, o un modelo propio
      (`AUTH_USER_MODEL`). **Decidirlo antes de la primera migración**: cambiarlo después
      obliga a borrar la base.
- [ ] Mínimo 50 datos de prueba: comando `python manage.py cargar_datos_prueba` o fixtures.
      Incluir usuarios de los tres roles, servicios, productos, citas, pedidos.

### 3.2 ETL (RF-28, RNF-26) - app `importacion`
- [ ] `POST /admin/importaciones` (vista previa) y `POST /admin/importaciones/{id}/confirmar`.
- [ ] Extraer: validar extensión, tamaño, UTF-8 y encabezados
      (`sku,nombre,categoria,precio,stock,umbral_minimo,activo`).
- [ ] Transformar: limpiar espacios, decimales con coma o punto, booleanos (`si/no`,
      `true/false`, `1/0`).
- [ ] Validar por fila; guardar errores en `ERROR_IMPORTACION`.
- [ ] Cargar: crear o actualizar por SKU en una transacción, registrar
      `MOVIMIENTO_INVENTARIO` cuando cambie el stock y auditoría.
- [ ] Repetir el mismo archivo no duplica nada.
- [ ] Archivo CSV de prueba con filas válidas, duplicadas e inválidas (sirve para el video).

### 3.3 Agente BeautyAdvisor (RF-27, RNF-24, RNF-25) - app `agente`
- [ ] `GET /servicios/{id}/sugerencias?inicio=...`: hasta 3 alternativas cercanas.
- [ ] Usar **solo** la función de disponibilidad de `citas/services.py` (solo lectura).
- [ ] Ordenar por cercanía al horario pedido (antes y después, y luego días siguientes).
- [ ] Si falla, responder 503 `agente_no_disponible`; la reserva normal sigue funcionando.
- [ ] Pruebas: horario ocupado, feriado, bloqueo, sin alternativas.

---

## 4. Backend: API, servicios y DSL

### 4.1 Base común - app `comun`
- [ ] Manejador de excepciones de DRF que devuelva siempre el formato de error del contrato
      (sección 1.6) y configurarlo en `REST_FRAMEWORK["EXCEPTION_HANDLER"]`.
- [ ] Paginación propia con la forma `{total, pagina, paginas, resultados}`, tamaño 20,
      máximo 100.
- [ ] Permisos por rol: `EsCliente`, `EsAdministrador`, `EsEspecialista`.
- [ ] Middleware que agregue `X-Correlation-Id` a cada respuesta (RNF-22).

### 4.2 Identidad (RF-05, RF-06)
- [ ] `/auth/registro`, `/auth/login`, `/auth/refresh`, `/auth/logout`, `/auth/yo`.
- [ ] El login responde con mensaje genérico ante credenciales inválidas.
- [ ] [P2] Recuperar contraseña con token de un solo uso (RF-07).

### 4.3 Catálogo (RF-01 a RF-04)
- [ ] Listados y detalle públicos de servicios, productos y categorías, con filtros
      (`q`, `categoria`, `precio_min`, `precio_max`, `orden`).
- [ ] No mostrar inactivos al público.
- [ ] [P2] Escritura para administrador (RF-19).

### 4.4 DSL de horarios (RF-22) - `administracion/horario_dsl/`
Especificación completa en `docs/dsl.md` (gramática, reglas S1 a S7, casos de prueba).
- [ ] Lexer: texto a tokens con línea y columna.
- [ ] Parser: tokens a objetos `Horario`, `Feriado`, `Bloqueo`, `Intervalo` (la primera
      palabra de cada línea indica qué instrucción es).
- [ ] Validador: reglas S1 a S7 y advertencias A1 y A2.
- [ ] Compilador: objetos a filas de `HORARIO_ATENCION` y `BLOQUEO_AGENDA`.
- [ ] Pruebas unitarias con los 10 casos de `docs/dsl.md` (sección 9). Es Python puro: se
      prueba sin base de datos.
- [ ] Endpoints `GET /admin/horario`, `POST /admin/horario/validar`, `PUT /admin/horario`
      (aplica todo en una transacción y devuelve `citas_afectadas`).

### 4.5 Disponibilidad y citas (RF-08 a RF-10) - app `citas`
- [ ] Servicio de disponibilidad (algoritmo en `docs/dsl.md`, sección 5): franjas del día,
      feriados, intervalo, bloqueos, citas activas y horas pasadas.
- [ ] `GET /servicios/{id}/disponibilidad?fecha=...`
- [ ] `POST /citas`: revalidar en transacción; si la base rechaza por la restricción de
      exclusión, responder 409 `horario_ocupado`.
- [ ] `GET /citas/mias`, `POST /citas/{id}/cancelar` (regla de 24 horas, solo citas propias).
- [ ] **Prueba de concurrencia obligatoria** (RF-09, RNF-06): 100 solicitudes simultáneas al
      mismo bloque producen una sola cita confirmada. Pista: `TransactionTestCase` con hilos.
- [ ] [P2] Reprogramar, administración de citas, agenda del especialista (RF-11, RF-12).

### 4.6 Carrito, checkout, pagos y pedidos (RF-13 a RF-17) - apps `pedidos`, `inventario`, `pagos`
- [ ] Carrito: `validar`, `GET`, agregar, cambiar cantidad, quitar, `fusionar`.
- [ ] Direcciones: listar y crear.
- [ ] `POST /checkout` con `Idempotency-Key` (único en base): crea pedido
      `pendiente_pago`, reserva stock 15 minutos y crea el pago `pendiente`.
- [ ] Adaptador de pasarela simulada en `pagos/adaptadores/` con las tarjetas de prueba del
      contrato; nunca guardar el número completo, solo los últimos 4 dígitos.
- [ ] `POST /webhooks/pagos/simulada`: verificar firma HMAC-SHA256
      (`hmac.compare_digest`), deduplicar por `id_evento`, confirmar pedido y descontar
      stock una sola vez.
- [ ] `GET /pagos/{id}`, `GET /pedidos`, `GET /pedidos/{id}` (solo propios, 403 si es ajeno).
- [ ] **Cron job**: comando `python manage.py liberar_reservas_vencidas` que expira pagos
      pendientes con más de 15 minutos y libera su stock (RCA-07). Documentar cómo se
      programa con cron.
- [ ] Pruebas obligatorias: últimas unidades con compras concurrentes, pago rechazado,
      reserva vencida, webhook duplicado, webhook con firma inválida.

### 4.7 Inventario y panel (RF-16, RF-20, RF-23)
- [ ] `GET /admin/inventario?stock_bajo=true`.
- [ ] [P2] Ajustes manuales con control de `version`, dashboard, auditoría consultable.

### 4.8 Documentación del backend
- [ ] Revisar que Swagger (`/api/docs/`) muestre todos los endpoints con ejemplos; usar
      `@extend_schema` donde haga falta.
- [ ] Si algún endpoint se implementa distinto al contrato: **cambiar primero
      `docs/api-contract.md`** y anotarlo en el registro de cambios.

---

## 5. JP - Frontend

- [ ] Navegación, pantallas principales, componentes, formularios y validaciones.
- [ ] Conectar a la API (con datos simulados hasta que cada parte esté lista).
- [ ] Tokens: acceso en memoria, refresco en localStorage (decisión de la revisión del
      contrato).
- [ ] Pantalla de "pago simulado" (`/pago-simulado/{id}`) que llama a la pasarela simulada.
- [ ] Pantalla del administrador para editar el horario con el DSL, mostrando los errores
      de `/admin/horario/validar` por línea.
- [ ] Skills de UI/UX documentadas (nombre, propósito, entrada, salida, integración,
      evidencia).
- [ ] Video de evidencia de los casos de uso de extremo a extremo.
- [ ] README final con lo que pasen Carlos y David.

---

## 6. Todo el equipo

- [ ] Cada quien trabaja en su rama y abre Pull Requests que revisa otro integrante.
- [ ] Commits con mensajes descriptivos.
- [ ] Minuta de trabajo por estudiante (David, Carlos y JP, cada uno la suya).
- [ ] Especificaciones actualizadas según el registro de cambios: Arquitectura (C4 nivel 2
      y 3, ADR-003), Modelo de datos (tablas nuevas, fuente de verdad), Requerimientos
      (RNF-17, RF-14, RF-15).
- [ ] Registro de uso de IA: cada quien agrega sus sesiones en `docs/uso-ia.md`.

---

## 7. Checklist de entregables (enunciado de la Etapa 2)

| Entregable | Responsable | Estado |
|---|---|---|
| Prototipo funcional | Todos | En curso |
| Repositorio actualizado con Pull Requests | Todos | En curso |
| README | JP | Pendiente |
| Especificaciones actualizadas | Todos | Contrato y DSL listos |
| Evidencia de funcionamiento (video) | JP | Pendiente |
| Agente integrado | Carlos | Pendiente |
| ETL funcional | Carlos | Pendiente |
| UI/UX implementado | JP | En curso |
| Registro de cambios arquitectónicos | Backend | Iniciado |
| Minuta de trabajo por estudiante | Cada uno | Pendiente |

## 8. Si el tiempo no alcanza

Recortar en este orden (de lo primero que se sacrifica a lo último):
1. Todo lo marcado [P2] en el contrato.
2. Reprogramar citas y agenda del especialista.
3. Fusión del carrito del visitante (el visitante puede iniciar sesión antes de agregar).

No recortar: login, catálogo, disponibilidad con DSL, reservar con la restricción de
exclusión, agente, checkout con pasarela simulada y webhook, ETL. Son los casos de uso
principales y cubren los criterios con más peso.
