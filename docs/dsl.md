# DSL de horarios - SilkRoad Estética

Versión: borrador 0.1 (12/11/2026) - responsable: David.
Requerimientos relacionados: RF-08, RF-22, RF-27, reglas R4. Endpoints: sección 5 del
contrato de la API (`/admin/horario`).

## 1. Propósito

El administrador de la estética define **cuándo se atiende** escribiendo reglas en un
lenguaje pequeño, cercano a como lo diría en voz alta, en lugar de llenar formularios
de horario, feriados y bloqueos uno por uno:

```
# Horario normal
lunes a viernes 09:00-12:00, 13:00-18:00
sabado 09:00-14:00
domingo cerrado

# Feriados
feriado 2026-12-25 "Navidad"
feriado 2026-12-31 a 2027-01-01 "Fin de año"

# Bloqueos puntuales
bloqueo 2026-11-20 13:00-15:00 "Capacitación del personal"
bloqueo 2026-11-28 "Inventario anual"

intervalo 15
```

El texto se valida, se traduce a registros de `HORARIO_ATENCION` y `BLOQUEO_AGENDA`, y desde
ese momento lo usan el cálculo de disponibilidad (RF-08), la reserva (RF-09) y el agente
BeautyAdvisor (RF-27). Por eso el DSL está **conectado al sistema**: cambiar una línea cambia
qué horarios puede reservar un cliente.

### Por qué un DSL y no solo formularios

- Un horario partido (almuerzo), un rango de feriados o varios días con la misma regla se
  escriben en una línea, en vez de repetir el mismo formulario muchas veces.
- El texto completo se ve de un vistazo y funciona como documentación del horario vigente.
- Se puede validar antes de guardar, con errores que señalan línea y columna.

## 2. Reglas léxicas

- Una instrucción por línea. Las líneas vacías se ignoran.
- `#` inicia un comentario hasta el final de la línea.
- No distingue mayúsculas de minúsculas, y las tildes son opcionales: `Sábado`, `sabado`
  y `SABADO` son lo mismo.
- Horas en formato 24 h `HH:MM` (`09:00`, `18:30`). `24:00` no es válido.
- Fechas en formato `AAAA-MM-DD`.
- Los motivos van entre comillas dobles y son opcionales.
- Todas las horas y fechas se interpretan en hora de Costa Rica.

Tokens:

| Token | Ejemplos |
|---|---|
| DIA | `lunes`, `martes`, `miercoles`, `jueves`, `viernes`, `sabado`, `domingo` |
| HORA | `09:00`, `18:30` |
| FECHA | `2026-12-25` |
| NUMERO | `15`, `30` |
| TEXTO | `"Navidad"` |
| Palabras clave | `a`, `y`, `cerrado`, `feriado`, `bloqueo`, `intervalo` |
| Símbolos | `-`, `,` |

## 3. Gramática (EBNF)

```ebnf
programa      = { linea } ;
linea         = [ instruccion ] [ comentario ] FIN_LINEA ;

instruccion   = horario | feriado | bloqueo | intervalo ;

(* Horario semanal *)
horario       = dias ( franjas | "cerrado" ) ;
dias          = rango_dias | lista_dias ;
rango_dias    = DIA "a" DIA ;
lista_dias    = DIA { "," DIA } [ "y" DIA ] ;
franjas       = franja { "," franja } ;
franja        = HORA "-" HORA ;

(* Feriados: día completo, uno o un rango *)
feriado       = "feriado" FECHA [ "a" FECHA ] [ TEXTO ] ;

(* Bloqueos: día completo o una franja de un día *)
bloqueo       = "bloqueo" FECHA [ franja ] [ TEXTO ] ;

(* Separación en minutos entre inicios de bloques ofrecidos *)
intervalo     = "intervalo" NUMERO ;

comentario    = "#" { cualquier_caracter } ;
```

Notas sobre la gramática:

- La gramática se puede leer **línea por línea** y la primera palabra decide qué tipo de
  instrucción es (`feriado`, `bloqueo`, `intervalo` o un día). Eso permite un parser
  descendente recursivo sencillo, sin herramientas externas.
- En `lunes, miercoles y viernes 09:00-12:00, 14:00-18:00` las comas de los días y las de
  las franjas no se confunden: los días terminan en cuanto aparece una HORA.
- `lunes a viernes` incluye los extremos. Un rango "al revés" (`viernes a lunes`) es error
  en esta versión, para evitar ambigüedad.

## 4. Reglas semánticas (validación)

Se revisan después de parsear. Cada error indica línea, columna y mensaje.

| Código | Regla | Ejemplo inválido |
|---|---|---|
| S1 | En una franja, el inicio es anterior al fin. | `lunes 18:00-09:00` |
| S2 | Las franjas de un mismo día no se traslapan. | `lunes 09:00-13:00, 12:00-18:00` |
| S3 | Un día se define una sola vez en todo el programa. | `lunes 09:00-12:00` y luego `lunes a viernes ...` |
| S4 | Fechas reales del calendario. | `feriado 2026-02-30` |
| S5 | En un rango de feriado, la primera fecha no es posterior a la segunda. | `feriado 2026-12-31 a 2026-12-01` |
| S6 | `intervalo` aparece como máximo una vez; valores permitidos: 5, 10, 15, 20, 30 o 60. | `intervalo 7` |
| S7 | Debe haber al menos un día con atención. | todo `cerrado` |

**Advertencias** (no impiden guardar):

| Código | Situación |
|---|---|
| A1 | Feriado o bloqueo en el pasado (se ignora al aplicar). |
| A2 | Bloqueo en un día que ya es feriado o está cerrado (no tiene efecto). |

**Valores por defecto:** un día que no aparece en el programa está **cerrado**.
Si no hay `intervalo`, se usa 15 minutos.

## 5. Semántica: qué significa cada instrucción

| Instrucción | Efecto en la disponibilidad | Se guarda en |
|---|---|---|
| `lunes a viernes 09:00-12:00, 13:00-18:00` | Esos días se ofrecen bloques solo dentro de esas franjas. Un servicio de 45 min se ofrece si **cabe completo** en la franja: el último inicio posible es 17:15. | `HORARIO_ATENCION`: una fila por día y franja (10 filas en el ejemplo). |
| `domingo cerrado` | No se ofrece nada ese día. Equivale a no escribirlo; sirve para dejarlo explícito. | Nada. |
| `feriado F1 a F2 "m"` | No se ofrece nada en esos días completos. | `BLOQUEO_AGENDA` con `tipo = feriado`, `inicio_utc` = F1 00:00 CR, `fin_utc` = día siguiente a F2 00:00 CR. |
| `bloqueo F 13:00-15:00 "m"` | Ningún bloque ofrecido puede traslaparse con esa franja. | `BLOQUEO_AGENDA` con `tipo = bloqueo`. Si no tiene franja, abarca el día completo. |
| `intervalo 15` | Los bloques candidatos empiezan cada 15 min desde el inicio de cada franja (09:00, 09:15, 09:30...). | Configuración del horario (ver sección 7). |

Cómo se combinan en el cálculo de disponibilidad para un servicio y una fecha:

1. Tomar las franjas del día de la semana. Si no hay, no hay disponibilidad (`motivo: cerrado`).
2. Si la fecha cae en un feriado, no hay disponibilidad (`motivo: feriado`).
3. Generar inicios candidatos cada `intervalo` minutos donde el servicio quepa completo.
4. Descartar los que se traslapen con un bloqueo, con una cita activa del mismo servicio
   (R1, R2) o que ya hayan pasado según la hora de Costa Rica (R4).

## 6. Aplicación del programa

- El programa es **declarativo**: el texto guardado es la única fuente de verdad del horario.
  Al aplicar un programa nuevo, dentro de una sola transacción:
  1. se reemplazan todas las filas de `HORARIO_ATENCION`;
  2. se reemplazan los feriados y bloqueos **futuros** que vinieron del DSL; los pasados se
     conservan como historial;
  3. se guarda el texto fuente con el administrador y la fecha;
  4. se registra en `AUDITORIA`.
- Las citas confirmadas que quedan fuera del nuevo horario **no se cancelan**: se devuelven
  en `citas_afectadas` para que el administrador decida (RF-22).
- Si hay cualquier error (no advertencia), no se aplica nada.

## 7. Cambios necesarios en el modelo de datos

Se necesita guardar el texto fuente y el intervalo. Propuesta para Carlos:

`CONFIGURACION_HORARIO`: `id` (PK), `fuente` (texto), `intervalo_minutos` (entero),
`actualizado_por` (FK a `USUARIO`), `actualizado_en`.

Cada aplicación crea una fila nueva; la vigente es la más reciente. Esto deja historial de
versiones del horario sin una tabla de auditoría aparte. **Este cambio se debe anotar en el
registro de cambios arquitectónicos y en el Modelo de Datos.**

`BLOQUEO_AGENDA` necesita además saber si vino del DSL, para poder reemplazar solo esos al
aplicar: campo `origen` (`dsl` | `manual`).

## 8. Diseño de la implementación

Ubicación: módulo de Administración, en `horarios/dsl/`, como código de **dominio en Python
puro, sin depender de Django**. Así se prueba con pruebas unitarias simples.

Etapas, cada una con una sola responsabilidad:

```
texto --> [lexer] --> tokens --> [parser] --> AST --> [validador] --> AST válido --> [compilador] --> filas para la BD
```

| Etapa | Entrada | Salida | Errores que detecta |
|---|---|---|---|
| Lexer | texto | lista de tokens con línea y columna | caracteres o palabras desconocidas, horas o fechas mal escritas |
| Parser | tokens | AST: lista de `Horario`, `Feriado`, `Bloqueo`, `Intervalo` | estructura incorrecta (falta una hora, sobra una palabra) |
| Validador | AST | el mismo AST, más advertencias | reglas S1 a S7 |
| Compilador | AST válido | objetos listos para guardar | ninguno |

Solo el último paso (guardar) usa Django y la BD, dentro del servicio de aplicación que
llama el endpoint `PUT /admin/horario`.

## 9. Casos de prueba mínimos

| # | Entrada | Resultado esperado |
|---|---|---|
| 1 | El ejemplo de la sección 1 | válido: 11 filas en `HORARIO_ATENCION` (10 de lunes a viernes + 1 de sábado) y 4 en `BLOQUEO_AGENDA` (2 feriados, 2 bloqueos) |
| 2 | `lunes 18:00-09:00` | error S1 en línea 1 |
| 3 | `lunes 09:00-13:00, 12:00-18:00` | error S2 |
| 4 | `lunes 09:00-12:00` + `lunes a viernes 09:00-18:00` | error S3 en línea 2 |
| 5 | `feriado 2026-02-30` | error S4 |
| 6 | `martes 9:00-12:00` | error léxico: hora debe ser `HH:MM` |
| 7 | `Sábado 09:00-14:00` | válido (mayúscula y tilde aceptadas) |
| 8 | Disponibilidad con un servicio de 45 min y franja 09:00-12:00 | último bloque 11:15 |
| 9 | Disponibilidad en un feriado | `bloques: []`, `motivo: feriado` |
| 10 | Bloqueo 13:00-15:00 y servicio de 60 min | no se ofrece 12:30 (se traslapa) ni 13:00-14:00 |

## 10. Posible extensión (no incluida en esta versión)

Reglas por servicio, por ejemplo `servicio "Depilación láser" martes y jueves 14:00-18:00`,
para servicios que dependen de un equipo que solo está ciertos días. Requiere agregar el
servicio a `HORARIO_ATENCION`, así que queda para la Etapa 3 si se decide.
