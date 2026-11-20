"""Análisis y compilación del horario, sin dependencias de Django."""

import re
import unicodedata
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

ZONA = ZoneInfo("America/Costa_Rica")
DIAS = ("lunes", "martes", "miercoles", "jueves", "viernes", "sabado", "domingo")
TOKEN = re.compile(
    r'(?P<fecha>[0-9]{4}-[0-9]{2}-[0-9]{2})|(?P<hora>[0-9]{2}:[0-9]{2})'
    r'|(?P<texto>"[^"]*")|(?P<numero>[0-9]+)|(?P<palabra>[^\W\d_]+)'
    r'|(?P<signo>[-,])|(?P<espacio>\s+)|(?P<comentario>\#.*)'
)


@dataclass(frozen=True)
class Token:
    tipo: str
    valor: str
    linea: int
    columna: int


class ErrorHorario(ValueError):
    def __init__(self, token, mensaje):
        super().__init__(mensaje)
        self.detalle = {"linea": token.linea, "columna": token.columna, "mensaje": mensaje}


def lexear(texto, linea):
    posicion = 0
    while posicion < len(texto):
        coincidencia = TOKEN.match(texto, posicion)
        if not coincidencia:
            raise ErrorHorario(Token("", "", linea, posicion + 1), "Carácter inesperado.")
        tipo = coincidencia.lastgroup
        valor = coincidencia.group()
        if tipo == "comentario":
            break
        if tipo == "palabra":
            valor = "".join(
                letra for letra in unicodedata.normalize("NFD", valor.casefold())
                if not unicodedata.combining(letra)
            )
        if tipo != "espacio":
            yield Token(tipo, valor, linea, posicion + 1)
        posicion = coincidencia.end()
    yield Token("fin", "", linea, len(texto) + 1)


@dataclass(frozen=True)
class Horario:
    token: Token
    dias: tuple
    franjas: tuple


@dataclass(frozen=True)
class Feriado:
    token: Token
    inicio: date
    fin: date
    motivo: str


@dataclass(frozen=True)
class Bloqueo:
    token: Token
    fecha: date
    franja: tuple | None
    motivo: str


@dataclass(frozen=True)
class Intervalo:
    token: Token
    minutos: int


class Parser:
    def __init__(self, tokens):
        self.tokens = iter(tokens)
        self.actual = next(self.tokens)

    def tomar(self, valor):
        token = self.actual
        if valor != token.tipo and valor != token.valor:
            raise ErrorHorario(token, f"Se esperaba {valor}.")
        if token.tipo != "fin":
            self.actual = next(self.tokens)
        return token

    def convertir(self, tipo, conversion):
        token = self.tomar(tipo)
        try:
            return conversion(token.valor)
        except ValueError as error:
            raise ErrorHorario(token, f"{'S4: ' if tipo == 'fecha' else ''}{tipo.capitalize()} inválida: {token.valor}.") from error

    def dia(self):
        token = self.tomar("palabra")
        if token.valor not in DIAS:
            raise ErrorHorario(token, f"Día desconocido: {token.valor}.")
        return DIAS.index(token.valor) + 1

    def franja(self):
        inicio = self.convertir("hora", time.fromisoformat)
        self.tomar("-")
        return inicio, self.convertir("hora", time.fromisoformat)

    def motivo(self):
        return self.tomar("texto").valor[1:-1] if self.actual.tipo == "texto" else ""

    def parsear(self):
        token = self.actual
        if token.tipo == "fin":
            return None
        if token.valor == "intervalo":
            self.tomar("intervalo")
            nodo = Intervalo(token, self.convertir("numero", int))
        elif token.valor in ("feriado", "bloqueo"):
            self.tomar(token.valor)
            inicio = self.convertir("fecha", date.fromisoformat)
            if token.valor == "feriado":
                fin = inicio
                if self.actual.valor == "a":
                    self.tomar("a")
                    fin = self.convertir("fecha", date.fromisoformat)
                nodo = Feriado(token, inicio, fin, self.motivo())
            else:
                franja = self.franja() if self.actual.tipo == "hora" else None
                nodo = Bloqueo(token, inicio, franja, self.motivo())
        else:
            dias = [self.dia()]
            if self.actual.valor == "a":
                self.tomar("a")
                ultimo = self.dia()
                if ultimo < dias[0]:
                    raise ErrorHorario(token, "El rango de días está invertido.")
                dias = list(range(dias[0], ultimo + 1))
            else:
                while self.actual.valor == ",":
                    self.tomar(",")
                    dias.append(self.dia())
                if self.actual.valor == "y":
                    self.tomar("y")
                    dias.append(self.dia())
            franjas = []
            if self.actual.valor == "cerrado":
                self.tomar("cerrado")
            else:
                franjas.append(self.franja())
                while self.actual.valor == ",":
                    self.tomar(",")
                    franjas.append(self.franja())
            nodo = Horario(token, tuple(dias), tuple(franjas))
        self.tomar("fin")
        return nodo


def validar(nodos, hoy):
    horarios = {}
    feriados = []
    bloqueos = []
    intervalo = None
    for nodo in nodos:
        if isinstance(nodo, Horario):
            for dia in nodo.dias:
                if dia in horarios:
                    raise ErrorHorario(nodo.token, "S3: El día ya está definido.")
                franjas = sorted(nodo.franjas)
                for inicio, fin in franjas:
                    if inicio >= fin:
                        raise ErrorHorario(nodo.token, "S1: El fin debe ser posterior al inicio.")
                if any(a[1] > b[0] for a, b in zip(franjas, franjas[1:])):
                    raise ErrorHorario(nodo.token, "S2: Las franjas se traslapan.")
                horarios[dia] = franjas
        elif isinstance(nodo, Intervalo):
            if intervalo is not None or nodo.minutos not in (5, 10, 15, 20, 30, 60):
                raise ErrorHorario(nodo.token, "S6: Declare un solo intervalo de 5, 10, 15, 20, 30 o 60.")
            intervalo = nodo.minutos
        elif isinstance(nodo, Feriado):
            if nodo.inicio > nodo.fin:
                raise ErrorHorario(nodo.token, "S5: El rango de feriado está invertido.")
            if nodo.fin == date.max:
                raise ErrorHorario(nodo.token, "La fecha final debe permitir calcular el día siguiente.")
            feriados.append(nodo)
        else:
            if nodo.franja and nodo.franja[0] >= nodo.franja[1]:
                raise ErrorHorario(nodo.token, "S1: El fin debe ser posterior al inicio.")
            if nodo.fecha == date.max and nodo.franja is None:
                raise ErrorHorario(nodo.token, "La fecha debe permitir calcular el día siguiente.")
            bloqueos.append(nodo)
    if not any(horarios.values()):
        raise ErrorHorario(Token("", "", 1, 1), "S7: Indique al menos un día con atención.")

    advertencias = []
    for nodo in [*feriados, *bloqueos]:
        hasta = nodo.fin if isinstance(nodo, Feriado) else nodo.fecha
        if hasta < hoy:
            advertencias.append(ErrorHorario(nodo.token, "A1: La fecha ya pasó.").detalle)
        elif isinstance(nodo, Bloqueo) and (
            not horarios.get(nodo.fecha.isoweekday())
            or any(f.inicio <= nodo.fecha <= f.fin for f in feriados)
        ):
            advertencias.append(ErrorHorario(nodo.token, "A2: El día ya está cerrado.").detalle)
    return horarios, feriados, bloqueos, intervalo or 15, advertencias


def analizar(fuente, hoy=None):
    hoy = hoy or datetime.now(ZONA).date()
    nodos = []
    errores = []
    for numero, linea in enumerate(fuente.splitlines(), start=1):
        try:
            nodo = Parser(iter(list(lexear(linea, numero)))).parsear()
            if nodo is not None:
                nodos.append(nodo)
        except ErrorHorario as error:
            errores.append(error.detalle)
    if errores:
        return None, errores
    try:
        return validar(nodos, hoy), []
    except ErrorHorario as error:
        return None, [error.detalle]


def compilar(programa, hoy):
    horarios, feriados, bloqueos, intervalo, _ = programa
    franjas = [
        {"dia_semana": dia, "hora_inicio": inicio, "hora_fin": fin, "activo": True}
        for dia, tramos in horarios.items() for inicio, fin in tramos
    ]
    cierres = [
        {
            "fecha_inicio": datetime.combine(max(hoy, f.inicio), time.min, ZONA),
            "fecha_fin": datetime.combine(f.fin + timedelta(days=1), time.min, ZONA),
            "motivo": f.motivo, "tipo": "feriado", "origen": "dsl",
        }
        for f in feriados if f.fin >= hoy
    ]
    for bloqueo in bloqueos:
        fecha = bloqueo.fecha
        if fecha < hoy or not horarios.get(fecha.isoweekday()):
            continue
        if any(f.inicio <= fecha <= f.fin for f in feriados):
            continue
        inicio, fin = bloqueo.franja or (time.min, time.min)
        fecha_fin = fecha if bloqueo.franja else fecha + timedelta(days=1)
        cierres.append({
            "fecha_inicio": datetime.combine(fecha, inicio, ZONA),
            "fecha_fin": datetime.combine(fecha_fin, fin, ZONA),
            "motivo": bloqueo.motivo, "tipo": "bloqueo", "origen": "dsl",
        })
    return franjas, cierres, intervalo
