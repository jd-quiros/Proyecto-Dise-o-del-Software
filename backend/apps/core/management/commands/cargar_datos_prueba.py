import os
from datetime import datetime, time, timedelta

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.administracion.horario_dsl.programa import ZONA, analizar
from apps.administracion.services import aplicar, vigente
from apps.catalogo.models import CategoriaProducto, CategoriaServicio, EspecialistaServicio, Producto, Servicio
from apps.citas.models import Cita
from apps.identidad.models import Rol, Usuario
from apps.inventario.models import Inventario
from apps.pedidos.models import Direccion, Pedido


class Command(BaseCommand):
    help = "Carga un conjunto de demostración reutilizable con más de 50 registros."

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
        direccion, _ = Direccion.objects.get_or_create(
            usuario=cliente, detalle="Dirección de demostración",
            defaults={"provincia": "San José", "canton": "San José", "distrito": "Carmen",
                      "estado": "activo", "es_principal": False},
        )
        Pedido.objects.get_or_create(
            clave_idempotencia="silkroad-pedido-demo-01",
            defaults={
                "usuario": cliente, "direccion": direccion, "fecha_pedido": ahora, "estado": "pagado",
                "subtotal": 8000, "impuestos": 1040, "costo_envio": 0, "total": 9040,
                "metodo_pago": "tarjeta", "direccion_snapshot": '{"detalle":"Dirección de demostración"}',
                "fecha_actualizacion": ahora,
            },
        )
        self.stdout.write(self.style.SUCCESS("Datos de demostración cargados."))
