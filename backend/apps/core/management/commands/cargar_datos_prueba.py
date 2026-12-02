import os
from datetime import datetime, time, timedelta
from decimal import Decimal

from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.administracion.horario_dsl.programa import ZONA, analizar
from apps.administracion.services import aplicar, vigente
from apps.catalogo.models import CategoriaProducto, CategoriaServicio, EspecialistaServicio, Producto, Servicio
from apps.citas.models import Cita
from apps.identidad.models import Rol, Usuario
from apps.inventario.models import Inventario
from apps.pagos.models import Pago
from apps.pedidos.models import DetallePedido, Direccion, HistorialEstadoPedido, Pedido


# Mismo costo de envío que el checkout real (apps/pedidos/services.py). Los precios ya
# incluyen impuestos, por eso impuestos queda en 0, igual que en una compra real.
costo_envio_demo = Decimal("2500.00")

# (clave, estado final, días atrás, [(sku, cantidad)], estados por los que pasó)
pedidos_demo = [
    ("silkroad-pedido-demo-01", "entregado", 12, [("SR-SERUM-30", 1), ("SR-SHAMPOO-300", 1)],
     ["pagado", "en_preparacion", "enviado", "entregado"]),
    ("silkroad-pedido-demo-02", "en_preparacion", 1, [("SR-TONICO-120", 2)],
     ["pagado", "en_preparacion"]),
]


def crear_pedido_demo(cliente, administrador, direccion, clave, estado, dias, lineas, estados, ahora):
    """Crea el pedido con sus líneas, historial y pago. Si ya existía sin líneas, lo repara."""
    fecha = ahora - timedelta(days=dias)
    pedido, _ = Pedido.objects.get_or_create(
        clave_idempotencia=clave,
        defaults={
            "usuario": cliente, "direccion": direccion, "fecha_pedido": fecha, "estado": estado,
            "subtotal": 0, "impuestos": 0, "costo_envio": costo_envio_demo, "total": 0,
            "metodo_pago": "tarjeta", "direccion_snapshot": '{"detalle":"Dirección de demostración"}',
            "fecha_actualizacion": fecha,
        },
    )
    if pedido.detalle_pedido_pedido.exists():
        return pedido

    subtotal = Decimal("0")
    for sku, cantidad in lineas:
        producto = Producto.objects.get(sku=sku)
        linea = producto.precio * cantidad
        subtotal = subtotal + linea
        DetallePedido.objects.create(
            pedido=pedido, producto=producto, cantidad=cantidad, precio_unitario=producto.precio,
            subtotal=linea, cantidad_reservada=0, estado_reserva="confirmada",
        )
    pedido.subtotal = subtotal
    pedido.impuestos = 0
    pedido.costo_envio = costo_envio_demo
    pedido.total = subtotal + costo_envio_demo
    pedido.estado = estado
    pedido.save(update_fields=["subtotal", "impuestos", "costo_envio", "total", "estado"])

    anterior = "pendiente_pago"
    HistorialEstadoPedido.objects.create(
        pedido=pedido, actor=cliente, estado_anterior="", estado_nuevo=anterior, fecha=fecha, motivo="Checkout",
    )
    for indice in range(len(estados)):
        nuevo = estados[indice]
        actor = cliente if nuevo == "pagado" else administrador
        HistorialEstadoPedido.objects.create(
            pedido=pedido, actor=actor, estado_anterior=anterior, estado_nuevo=nuevo,
            fecha=fecha + timedelta(hours=indice + 1), motivo="Datos de demostración",
        )
        anterior = nuevo
    pago = Pago.objects.create(
        pedido=pedido, metodo="tarjeta", proveedor="simulada", monto=pedido.total,
        estado="aprobado", fecha_pago=fecha, datos_respuesta="", referencia_externa="demo-" + clave,
    )
    return pedido


def proxima_cita_demo(cliente, especialista, ahora):
    """Una cita futura confirmada para que 'Mis citas' tenga algo en Próximas."""
    if Cita.objects.filter(cliente=cliente, estado="confirmada", fecha_inicio__gt=ahora).exists():
        return
    servicio = Servicio.objects.filter(nombre="Diseño con hilo", activo=True).first()
    if servicio is None:
        return
    from apps.citas.services import disponibilidad

    dia = ahora.astimezone(ZONA).date() + timedelta(days=3)
    for intento in range(14):
        bloques = disponibilidad(servicio, dia + timedelta(days=intento), ahora=ahora)["bloques"]
        if bloques:
            bloque = bloques[len(bloques) // 2]
            Cita.objects.create(
                cliente=cliente, servicio=servicio, especialista=especialista,
                fecha_inicio=bloque["inicio"], fecha_fin=bloque["fin"], estado="confirmada",
                fecha_creacion=ahora, fecha_actualizacion=ahora,
            )
            return


# Tablas que se cuentan al final como evidencia de la carga (retro Etapa 2, sección F).
def conteos():
    from apps.administracion.models import ConfiguracionHorario as Configuracion
    from apps.citas.models import HorarioAtencion

    return [
        ("Roles", Rol.objects.count()),
        ("Usuarios", Usuario.objects.count()),
        ("Configuraciones de horario", Configuracion.objects.count()),
        ("Franjas de atención", HorarioAtencion.objects.count()),
        ("Categorías de servicio", CategoriaServicio.objects.count()),
        ("Servicios", Servicio.objects.count()),
        ("Especialista por servicio", EspecialistaServicio.objects.count()),
        ("Citas", Cita.objects.count()),
        ("Categorías de producto", CategoriaProducto.objects.count()),
        ("Productos", Producto.objects.count()),
        ("Inventarios", Inventario.objects.count()),
        ("Direcciones", Direccion.objects.count()),
        ("Pedidos", Pedido.objects.count()),
        ("Líneas de pedido", DetallePedido.objects.count()),
        ("Historial de pedidos", HistorialEstadoPedido.objects.count()),
        ("Pagos", Pago.objects.count()),
    ]


class Command(BaseCommand):
    help = "Carga un conjunto de demostración reutilizable con más de 50 registros (incluye el catálogo)."

    @transaction.atomic
    def handle(self, *args, **options):
        ahora = timezone.now()
        fuente = "lunes a viernes 09:00-12:00, 13:00-18:00\nsabado 09:00-14:00\nintervalo 15"
        clave = os.environ.get("SILKROAD_CLAVE_DEMO")
        usuarios = {}
        for rol_nombre in ("administrador", "cliente", "especialista"):
            rol, _ = Rol.objects.get_or_create(nombre=rol_nombre)
            correo = f"{rol_nombre}@demo.silkroad.example"
            usuario = Usuario.objects.filter(correo=correo).first()
            if usuario is None:
                usuario = Usuario.objects.create_user(
                    correo, clave, rol=rol, nombre=rol_nombre.capitalize(), apellido="Demo", telefono="88880000",
                )
            usuarios[rol_nombre] = usuario

        if vigente() is None:
            hoy = ahora.astimezone(ZONA).date()
            programa, _ = analizar(fuente, hoy)
            aplicar(fuente, programa, usuarios["administrador"], ahora)

        categoria_servicios, _ = CategoriaServicio.objects.get_or_create(
            nombre="Servicios demo", defaults={"descripcion": "", "estado": "activo"},
        )
        cliente = usuarios["cliente"]
        especialista = usuarios["especialista"]
        for nombre, minutos in (("Corte demo", 45), ("Manicura demo", 60)):
            servicio, _ = Servicio.objects.get_or_create(
                categoria_servicio=categoria_servicios, nombre=nombre,
                defaults={"descripcion": "", "precio": 8000, "duracion_minutos": minutos, "activo": True},
            )
            EspecialistaServicio.objects.get_or_create(especialista=especialista, servicio=servicio)
            inicio = datetime.combine(datetime(2026, 11, 9).date(), time(9 if minutos == 45 else 10), ZONA)
            Cita.objects.get_or_create(
                cliente=cliente, servicio=servicio, fecha_inicio=inicio,
                defaults={
                    "especialista": especialista, "fecha_fin": inicio + timedelta(minutes=minutos),
                    "estado": "completada", "fecha_creacion": ahora, "fecha_actualizacion": ahora,
                },
            )

        categoria, _ = CategoriaProducto.objects.get_or_create(
            nombre="Productos demo", defaults={"descripcion": "", "estado": "activo"},
        )
        for numero in range(1, 25):
            producto, _ = Producto.objects.get_or_create(
                sku=f"SILKROAD-DEMO-{numero:02d}",
                defaults={
                    "categoria_producto": categoria, "nombre": f"Producto demo {numero}", "descripcion": "",
                    "precio": 2500 + numero * 100, "estado": "activo", "imagen_url": "",
                },
            )
            Inventario.objects.get_or_create(
                producto=producto, defaults={
                    "cantidad_disponible": 20, "cantidad_reservada": 0, "stock_minimo": 5,
                    "version": 1, "ultima_actualizacion": ahora,
                },
            )
        # El catálogo real (servicios y productos que muestra la tienda) se carga aquí también,
        # para que un solo comando deje la base lista para la demostración.
        call_command("cargar_catalogo_demo", stdout=self.stdout)

        # Solo queda como principal si la clienta demo no tiene otra (la base permite una).
        tiene_principal = Direccion.objects.filter(usuario=cliente, es_principal=True, estado__in=["activo", "activa"]).exists()
        direccion, _ = Direccion.objects.get_or_create(
            usuario=cliente, detalle="Dirección de demostración",
            defaults={"provincia": "San José", "canton": "San José", "distrito": "Carmen",
                      "telefono": "88880000", "estado": "activo", "es_principal": not tiene_principal},
        )
        for clave_pedido, estado, dias, lineas, estados in pedidos_demo:
            crear_pedido_demo(cliente, usuarios["administrador"], direccion, clave_pedido, estado, dias, lineas, estados, ahora)
        proxima_cita_demo(cliente, especialista, ahora)

        total = 0
        self.stdout.write("")
        self.stdout.write("Registros en la base después de la carga:")
        for nombre, cantidad in conteos():
            total = total + cantidad
            self.stdout.write("  " + nombre.ljust(28) + str(cantidad).rjust(5))
        self.stdout.write("  " + "Total".ljust(28) + str(total).rjust(5))
        self.stdout.write(self.style.SUCCESS("Datos de demostración cargados."))
