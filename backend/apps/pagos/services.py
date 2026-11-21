import json

from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone

from apps.comun.api import ErrorAPI
from apps.inventario.models import Inventario, MovimientoInventario
from apps.pedidos.models import HistorialEstadoPedido, Pedido

from .models import EventoPago, Pago


def pago_del_cliente(usuario, pago_id):
    pago = get_object_or_404(Pago.objects.select_related("pedido"), pk=pago_id)
    if pago.pedido.usuario_id != usuario.pk:
        raise ErrorAPI(403, "sin_permiso", "El pago pertenece a otro cliente.")
    return pago


def cerrar_pago(pago, pedido, lineas, estado, ahora, ultimos4=None):
    aprobado = estado == "aprobado"
    inventarios = {}
    for inventario in Inventario.objects.select_for_update().filter(
        producto_id__in=[linea.producto_id for linea in lineas]
    ).order_by("producto_id"):
        inventarios[inventario.producto_id] = inventario
    for linea in lineas:
        cantidad = linea.cantidad_reservada
        if not cantidad:
            continue
        inventario = inventarios[linea.producto_id]
        inventario.cantidad_reservada -= cantidad
        if aprobado:
            inventario.cantidad_disponible -= cantidad
            MovimientoInventario.objects.create(
                inventario=inventario, pedido=pedido, usuario=pedido.usuario, tipo="venta",
                cantidad_delta=-cantidad, motivo="Pago aprobado", fecha=ahora,
                clave_operacion=f"venta:{pedido.pk}:{linea.pk}",
            )
        inventario.version += 1
        inventario.ultima_actualizacion = ahora
        inventario.save(update_fields=["cantidad_reservada", "cantidad_disponible", "version", "ultima_actualizacion"])
        linea.cantidad_reservada = 0
        linea.estado_reserva = "consumida" if aprobado else "liberada"
        linea.save(update_fields=["cantidad_reservada", "estado_reserva"])
    nuevo = "pagado" if aprobado else "cancelado"
    HistorialEstadoPedido.objects.create(pedido=pedido, estado_anterior=pedido.estado,
                                         estado_nuevo=nuevo, fecha=ahora, motivo=f"Pago {estado}")
    pedido.estado = nuevo
    pedido.fecha_actualizacion = ahora
    pedido.save(update_fields=["estado", "fecha_actualizacion"])
    pago.estado = estado
    pago.fecha_pago = ahora
    if ultimos4:
        pago.datos_respuesta = json.dumps({"ultimos4": ultimos4})
    pago.save(update_fields=["estado", "fecha_pago", "datos_respuesta"])


@transaction.atomic
def procesar_evento(datos):
    pago = get_object_or_404(Pago.objects.select_for_update(), proveedor="simulada",
                             referencia_externa=datos["referencia"])
    if datos["monto"] != pago.monto:
        raise ErrorAPI(400, "validacion", "El monto del evento no coincide con el pago.")
    ahora = timezone.now()
    evento, nuevo = EventoPago.objects.get_or_create(
        proveedor="simulada", id_evento_externo=datos["id_evento"],
        defaults={"pago": pago, "tipo": datos["tipo"], "procesado_en": ahora, "resultado": "recibido"},
    )
    if not nuevo:
        if evento.pago_id != pago.pk or evento.tipo != datos["tipo"]:
            raise ErrorAPI(409, "operacion_repetida", "El evento ya tiene otro contenido.")
        return {"resultado": evento.resultado}
    resultado = "ignorado"
    if pago.estado == "pendiente":
        pedido = Pedido.objects.select_for_update().get(pk=pago.pedido_id)
        lineas = list(pedido.detalle_pedido_pedido.order_by("producto_id"))
        vencida = any(linea.reserva_vence_en and linea.reserva_vence_en <= ahora for linea in lineas)
        estado = {"pago.aprobado": "aprobado", "pago.rechazado": "rechazado", "pago.pendiente": "pendiente"}[datos["tipo"]]
        if vencida:
            estado = "expirado"
        if estado != "pendiente":
            cerrar_pago(pago, pedido, lineas, estado, ahora, datos.get("ultimos4"))
        resultado = estado
    evento.resultado = resultado
    evento.save(update_fields=["resultado"])
    return {"resultado": resultado}


@transaction.atomic
def expirar(pago_id, ahora):
    pago = Pago.objects.select_for_update().get(pk=pago_id)
    if pago.estado != "pendiente":
        return False
    pedido = Pedido.objects.select_for_update().get(pk=pago.pedido_id)
    lineas = list(pedido.detalle_pedido_pedido.order_by("producto_id"))
    if not any(linea.reserva_vence_en and linea.reserva_vence_en <= ahora for linea in lineas):
        return False
    cerrar_pago(pago, pedido, lineas, "expirado", ahora)
    return True


def liberar_reservas_vencidas():
    ahora = timezone.now()
    pagos = Pago.objects.filter(
        estado="pendiente", proveedor="simulada",
        pedido__detalle_pedido_pedido__reserva_vence_en__lte=ahora,
    ).order_by("pk").values_list("pk", flat=True).distinct()
    total = 0
    for pago_id in list(pagos):
        total += expirar(pago_id, ahora)
    return total
