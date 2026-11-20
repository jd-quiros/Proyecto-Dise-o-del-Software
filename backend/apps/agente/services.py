from datetime import timedelta

from apps.citas.services import disponibilidad

DIAS_SIGUIENTES = 14


def sugerir(servicio, inicio):
    fecha = inicio.date()
    bloques = disponibilidad(servicio, fecha)["bloques"]
    libre = any(bloque["inicio"] == inicio for bloque in bloques)
    if libre:
        return {"solicitado": inicio, "disponible": True, "alternativas": [], "mensaje": "El horario está disponible."}

    alternativas = sorted(bloques, key=lambda bloque: (
        abs(bloque["inicio"] - inicio), bloque["inicio"] < inicio,
    ))[:3]
    for desplazamiento in range(1, DIAS_SIGUIENTES + 1):
        if len(alternativas) == 3:
            break
        dia = fecha + timedelta(days=desplazamiento)
        alternativas.extend(disponibilidad(servicio, dia)["bloques"][:3 - len(alternativas)])
    mensaje = (
        "Ese horario está ocupado. Estas son las opciones más cercanas."
        if alternativas else "No se encontraron horarios alternativos en los próximos 14 días."
    )
    return {"solicitado": inicio, "disponible": False, "alternativas": alternativas, "mensaje": mensaje}
