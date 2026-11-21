import json
from datetime import timedelta
from decimal import Decimal

from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone

from apps.catalogo.models import Producto
from apps.comun.api import ErrorAPI
from apps.identidad.models import Usuario
from apps.inventario.models import Inventario
from apps.pagos.models import Pago

from .models import Carrito, DetalleCarrito, DetallePedido, Direccion, HistorialEstadoPedido, Pedido

maximo_por_producto = 10
costo_envio = Decimal("2500.00")


def bloquear_cliente(usuario):
    Usuario.objects.select_for_update().get(pk=usuario.pk)


def precio(valor):
    return str(valor.quantize(Decimal("0.01")))


def carrito_activo(usuario):
    return Carrito.objects.filter(usuario=usuario, estado="activo").first()


def cantidades_carrito(carrito):
    if carrito is None:
        return {}
    return dict(carrito.detalle_carrito_carrito.values_list("producto_id", "cantidad"))


def validar_items(cantidades):
    productos = Producto.objects.select_related("inventario_producto").filter(
        estado__iexact="activo", categoria_producto__estado__iexact="activo",
    ).in_bulk(cantidades)
    resultado = []
    total = Decimal("0")
    for producto_id, cantidad in cantidades.items():
        producto = productos.get(producto_id)
        inventario = getattr(producto, "inventario_producto", None)
        disponible = 0
        if producto and producto.estado.lower() == "activo" and inventario:
            disponible = max(0, inventario.cantidad_disponible - inventario.cantidad_reservada)
        unitario = producto.precio if producto else Decimal("0")
        subtotal = unitario * cantidad
        valido = 0 < cantidad <= min(disponible, maximo_por_producto)
        if valido:
            total += subtotal
        resultado.append({"producto_id": producto_id, "nombre": producto.nombre if producto else "",
                          "precio": precio(unitario), "cantidad": cantidad, "subtotal": precio(subtotal),
                          "disponible": disponible, "valido": valido})
    return {"items": resultado, "total": precio(total)}


@transaction.atomic
def modificar_carrito(usuario, cambios, sumar=False):
    bloquear_cliente(usuario)
    carrito = carrito_activo(usuario)
    cantidades = cantidades_carrito(carrito)
    propuestas = {}
    for producto_id, cantidad in cambios.items():
        nueva = cantidades.get(producto_id, 0) + cantidad if sumar else cantidad
        if nueva > maximo_por_producto:
            raise ErrorAPI(400, "validacion", f"El máximo es {maximo_por_producto} unidades por producto.")
        if nueva:
            propuestas[producto_id] = nueva
    datos = validar_items(propuestas)
    for linea in datos["items"]:
        if not linea["valido"]:
            raise ErrorAPI(409, "stock_insuficiente", "El producto no tiene existencias suficientes.")
    ahora = timezone.now()
    if carrito is None and propuestas:
        carrito = Carrito.objects.create(usuario=usuario, estado="activo", fecha_creacion=ahora, fecha_actualizacion=ahora)
    if carrito is None:
        return validar_items({})
    eliminados = cambios.keys() - propuestas.keys()
    carrito.detalle_carrito_carrito.filter(producto_id__in=eliminados).delete()
    for linea in datos["items"]:
        DetalleCarrito.objects.update_or_create(
            carrito=carrito, producto_id=linea["producto_id"],
            defaults={"cantidad": linea["cantidad"], "precio_unitario": linea["precio"]},
        )
    carrito.fecha_actualizacion = ahora
    carrito.save(update_fields=["fecha_actualizacion"])
    return validar_items(cantidades_carrito(carrito))


def direccion_datos(direccion):
    return {"id": direccion.pk, "provincia": direccion.provincia, "canton": direccion.canton,
            "distrito": direccion.distrito, "detalle": direccion.detalle,
            "telefono": direccion.telefono or direccion.usuario.telefono, "predeterminada": direccion.es_principal}


def pedido_datos(pedido, historial=False):
    lineas = []
    for detalle in pedido.detalle_pedido_pedido.select_related("producto").order_by("pk"):
        lineas.append({"producto_id": detalle.producto_id, "nombre": detalle.producto.nombre,
                       "cantidad": detalle.cantidad, "precio_unitario": precio(detalle.precio_unitario),
                       "subtotal": precio(detalle.subtotal)})
    datos = {"id": pedido.pk, "estado": pedido.estado, "subtotal": precio(pedido.subtotal),
             "envio": precio(pedido.costo_envio), "total": precio(pedido.total), "lineas": lineas}
    if historial:
        datos["historial"] = list(pedido.historial_estado_pedido_pedido.order_by("fecha", "pk").values(
            "estado_anterior", "estado_nuevo", "fecha", "motivo"
        ))
    return datos


def respuesta_checkout(pedido, pago):
    fin = pedido.detalle_pedido_pedido.values_list("reserva_vence_en", flat=True).first()
    return {"pedido": pedido_datos(pedido), "pago": {"id": pago.pk, "estado": pago.estado,
            "url_pago": f"/pago-simulado/{pago.pk}", "expira_en": fin}}


@transaction.atomic
def comprar(usuario, clave, datos):
    bloquear_cliente(usuario)
    clave_interna = f"checkout:{usuario.pk}:{clave}"
    previo = Pedido.objects.filter(clave_idempotencia=clave_interna).first()
    if previo:
        contexto = json.loads(previo.direccion_snapshot)
        if contexto.get("solicitud") != datos:
            raise ErrorAPI(409, "operacion_repetida", "La clave ya se usó con otra solicitud.")
        pago = previo.pago_pedido.get(proveedor="simulada")
        return respuesta_checkout(previo, pago), False
    direccion = Direccion.objects.filter(
        usuario=usuario, pk=datos["direccion_id"], estado__in=["activa", "activo"]
    ).first()
    if direccion is None:
        raise ErrorAPI(400, "validacion", "La dirección no está disponible para el cliente.")
    carrito = carrito_activo(usuario)
    cantidades = cantidades_carrito(carrito)
    if not cantidades:
        raise ErrorAPI(400, "validacion", "El carrito está vacío.")
    inventarios = {}
    for inventario in Inventario.objects.select_for_update(of=("self",)).select_related("producto").filter(
        producto_id__in=cantidades, producto__categoria_producto__estado__iexact="activo",
    ).order_by("producto_id"):
        inventarios[inventario.producto_id] = inventario
    subtotal = Decimal("0")
    for producto_id, cantidad in cantidades.items():
        inventario = inventarios.get(producto_id)
        if (inventario is None or inventario.producto.estado.lower() != "activo"
                or inventario.cantidad_disponible - inventario.cantidad_reservada < cantidad):
            raise ErrorAPI(409, "stock_insuficiente", "El inventario cambió desde la última consulta.")
        if cantidad > maximo_por_producto:
            raise ErrorAPI(400, "validacion", "El carrito supera el máximo por producto.")
        subtotal += inventario.producto.precio * cantidad
    envio = costo_envio if datos["metodo_entrega"] == "envio" else Decimal("0")
    total = subtotal + envio
    if total >= Decimal("10000000000"):
        raise ErrorAPI(400, "validacion", "El total supera el límite permitido.")
    ahora = timezone.now()
    vence = ahora + timedelta(minutes=15)
    pedido = Pedido.objects.create(
        usuario=usuario, direccion=direccion, fecha_pedido=ahora, estado="pendiente_pago",
        subtotal=subtotal, impuestos=0, costo_envio=envio, total=total, metodo_pago="tarjeta",
        direccion_snapshot=json.dumps({"direccion": direccion_datos(direccion), "solicitud": datos}),
        clave_idempotencia=clave_interna, fecha_actualizacion=ahora,
    )
    for producto_id, cantidad in cantidades.items():
        inventario = inventarios[producto_id]
        unitario = inventario.producto.precio
        DetallePedido.objects.create(pedido=pedido, producto_id=producto_id, cantidad=cantidad,
                                     precio_unitario=unitario, subtotal=unitario * cantidad,
                                     cantidad_reservada=cantidad, estado_reserva="activa", reserva_vence_en=vence)
        inventario.cantidad_reservada += cantidad
        inventario.version += 1
        inventario.ultima_actualizacion = ahora
        inventario.save(update_fields=["cantidad_reservada", "version", "ultima_actualizacion"])
    HistorialEstadoPedido.objects.create(pedido=pedido, actor=usuario, estado_anterior="",
                                         estado_nuevo=pedido.estado, fecha=ahora, motivo="Checkout")
    pago = Pago.objects.create(pedido=pedido, metodo="tarjeta", proveedor="simulada", monto=total,
                               estado="pendiente", fecha_pago=ahora, datos_respuesta="")
    pago.referencia_externa = f"pay_{pago.pk}"
    pago.save(update_fields=["referencia_externa"])
    carrito.estado = "convertido"
    carrito.fecha_actualizacion = ahora
    carrito.save(update_fields=["estado", "fecha_actualizacion"])
    return respuesta_checkout(pedido, pago), True


def pedido_del_cliente(usuario, pedido_id):
    pedido = get_object_or_404(Pedido, pk=pedido_id)
    if pedido.usuario_id != usuario.pk:
        raise ErrorAPI(403, "sin_permiso", "El pedido pertenece a otro cliente.")
    return pedido


@transaction.atomic
def transicion_pedido(usuario, pedido_id, estado, motivo):
    from apps.inventario.models import MovimientoInventario

    pedido = get_object_or_404(Pedido.objects.select_for_update(), pk=pedido_id)
    siguientes = {"pagado": {"en_preparacion", "cancelado"}, "en_preparacion": {"enviado"},
                  "enviado": {"entregado"}}
    if estado not in siguientes.get(pedido.estado, set()):
        raise ErrorAPI(409, "transicion_invalida", "El pedido no admite ese cambio de estado.")
    ahora = timezone.now()
    if estado == "cancelado":
        lineas = list(pedido.detalle_pedido_pedido.order_by("producto_id"))
        cantidades = {}
        for linea in lineas:
            cantidades[linea.producto_id] = cantidades.get(linea.producto_id, 0) + linea.cantidad
        for inventario in Inventario.objects.select_for_update().filter(producto_id__in=cantidades).order_by("producto_id"):
            cantidad = cantidades[inventario.producto_id]
            inventario.cantidad_disponible += cantidad
            inventario.version += 1
            inventario.ultima_actualizacion = ahora
            inventario.save(update_fields=["cantidad_disponible", "version", "ultima_actualizacion"])
            MovimientoInventario.objects.create(
                inventario=inventario, pedido=pedido, usuario=usuario, tipo="devolucion", cantidad_delta=cantidad,
                motivo=motivo or "Cancelación administrativa", fecha=ahora,
                clave_operacion=f"devolucion:{pedido.pk}:{inventario.producto_id}",
            )
    HistorialEstadoPedido.objects.create(
        pedido=pedido, actor=usuario, estado_anterior=pedido.estado, estado_nuevo=estado, fecha=ahora, motivo=motivo,
    )
    pedido.estado = estado
    pedido.fecha_actualizacion = ahora
    pedido.save(update_fields=["estado", "fecha_actualizacion"])
    return pedido_datos(pedido, historial=True)
