import hashlib
import hmac
import json
from uuid import uuid4

from django.conf import settings

from apps.comun.api import ErrorAPI


resultados = {
    "4242424242424242": "pago.aprobado",
    "4000000000000002": "pago.rechazado",
    "4000000000009995": "pago.pendiente",
}


def firmar(cuerpo):
    return hmac.new(settings.PAGO_SIMULADO_SECRETO.encode(), cuerpo, hashlib.sha256).hexdigest()


def firma_valida(cuerpo, firma):
    try:
        return hmac.compare_digest(firmar(cuerpo).encode("ascii"), firma.encode("ascii"))
    except UnicodeEncodeError:
        return False


def construir_evento(pago, tarjeta):
    tipo = resultados.get(tarjeta)
    if tipo is None:
        raise ErrorAPI(400, "validacion", "Use una tarjeta de la pasarela de demostración.")
    datos = {"id_evento": f"evt_{uuid4().hex}", "tipo": tipo, "referencia": pago.referencia_externa,
             "monto": str(pago.monto), "ultimos4": tarjeta[-4:]}
    cuerpo = json.dumps(datos, separators=(",", ":")).encode()
    return cuerpo, firmar(cuerpo)
