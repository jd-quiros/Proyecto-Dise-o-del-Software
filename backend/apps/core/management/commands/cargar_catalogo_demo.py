"""
Carga el catálogo que muestra el frontend (servicios y productos de la estética) como
datos reales en la base, para que las pantallas lean todo desde la API.

Uso: python manage.py cargar_catalogo_demo
Se puede ejecutar varias veces: no duplica registros.
"""

from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.catalogo.models import CategoriaProducto, CategoriaServicio, EspecialistaServicio, Producto, Servicio
from apps.identidad.models import Usuario
from apps.inventario.models import Inventario

# (nombre, categoria, descripcion, duracion en minutos, precio)
servicios_demo = [
    ("Microblading", "Cejas", "Diseño pelo a pelo con pigmento semipermanente.", 120, 85000),
    ("Retoque de microblading", "Cejas", "Repaso del pigmento a los 30 días de sesión.", 60, 35000),
    ("Laminado de cejas", "Cejas", "Peinado y fijación para cejas más definidas.", 60, 22000),
    ("Diseño con hilo", "Cejas", "Forma según tu rostro con hilo de algodón.", 60, 15000),
    ("Tinte de cejas", "Cejas", "Color uniforme que dura de 3 a 4 semanas.", 60, 12000),
    ("Microshading", "Cejas", "Efecto polvo para un acabado más definido.", 120, 90000),
    ("Corte y peinado", "Cabello", "Corte personalizado con acabado profesional.", 60, 18000),
    ("Coloración completa", "Cabello", "Color y tratamiento según tu cabello.", 150, 45000),
    ("Alisado", "Cabello", "Tratamiento para un cabello más suave.", 180, 65000),
    ("Hidratación capilar", "Cabello", "Nutrición intensa y brillo.", 60, 25000),
    ("Depilación de piernas", "Depilación", "Sesión de depilación con cuidado de piel.", 60, 28000),
    ("Depilación de axilas", "Depilación", "Sesión rápida y confortable.", 30, 15000),
    ("Depilación facial", "Depilación", "Cuidado delicado de zonas faciales.", 30, 18000),
    ("Depilación láser", "Depilación", "Valoración de la piel, sesión de depilación láser y recomendaciones.", 30, 25000),
    ("Masaje relajante", "Masajes", "Presión media con aceites tibios.", 60, 28000),
    ("Masaje descontracturante", "Masajes", "Ayuda a aliviar la tensión muscular.", 90, 35000),
    ("Masaje con piedras", "Masajes", "Relajación con piedras calientes.", 90, 38000),
    ("Limpieza facial profunda", "Facial", "Exfoliación, extracción y mascarilla.", 75, 32000),
    ("Hidratación facial", "Facial", "Tratamiento hidratante personalizado.", 60, 27000),
    ("Facial revitalizante", "Facial", "Recuperá luminosidad y suavidad.", 90, 40000),
    ("Envoltura de arcilla", "Corporal", "Tratamiento reafirmante para la piel.", 90, 38000),
    ("Exfoliación corporal", "Corporal", "Renovación y suavidad de la piel.", 60, 30000),
]

imagen_serum = "https://images.unsplash.com/photo-1608248543803-ba4f8c70ae0b?auto=format&fit=crop&w=1000&q=85"
imagen_shampoo = "https://images.unsplash.com/photo-1608571423902-eed4a5ad8108?auto=format&fit=crop&w=1000&q=85"
imagen_crema = "https://images.unsplash.com/photo-1556229010-6c3f2c9ca5f8?auto=format&fit=crop&w=1000&q=85"
imagen_aceite = "https://images.unsplash.com/photo-1601049541289-9b1b7bbbfe19?auto=format&fit=crop&w=1000&q=85"

# (sku, nombre, categoria, descripcion, precio, stock, imagen)
productos_demo = [
    ("SR-SERUM-30", "Sérum hidratante 30 ml", "Cuidado facial",
     "Hidrata en profundidad y deja la piel suave. Uso diario, mañana y noche.", 18500, 3, imagen_serum),
    ("SR-SHAMPOO-300", "Shampoo reparador 300 ml", "Cabello",
     "Limpieza suave con ingredientes nutritivos para recuperar el brillo.", 12900, 12, imagen_shampoo),
    ("SR-CREMA-NOCHE", "Crema nutritiva de noche", "Cuidado facial",
     "Tratamiento nocturno que mantiene la piel nutrida y suave.", 21000, 8, imagen_crema),
    ("SR-ACEITE-ARGAN", "Aceite capilar de argán", "Cabello",
     "Aceite para aportar brillo y suavidad al cabello.", 15500, 0, imagen_aceite),
    ("SR-MANTECA", "Manteca corporal de karité", "Corporal",
     "Cuidado corporal enriquecido para una piel suave.", 14000, 7, imagen_crema),
    ("SR-TONICO-120", "Tónico de rosas 120 ml", "Cuidado facial",
     "Tónico facial fresco y delicado para completar tu rutina.", 9800, 10, imagen_serum),
    ("SR-ACEITE-MASAJE", "Aceite de masaje relajante", "Corporal",
     "Aceite corporal para acompañar momentos de relajación.", 11500, 6, imagen_aceite),
    ("SR-ACONDICIONADOR", "Acondicionador nutritivo", "Cabello",
     "Cuidado capilar para facilitar el desenredado y la suavidad.", 12900, 10, imagen_shampoo),
]


class Command(BaseCommand):
    help = "Carga los servicios y productos que muestra el frontend."

    @transaction.atomic
    def handle(self, *args, **options):
        ahora = timezone.now()
        especialista = Usuario.objects.filter(correo="especialista@demo.silkroad.example").first()

        servicios_creados = 0
        for nombre, nombre_categoria, descripcion, duracion, precio in servicios_demo:
            categoria, _ = CategoriaServicio.objects.get_or_create(
                nombre=nombre_categoria, defaults={"descripcion": "", "estado": "activo"},
            )
            servicio, creado = Servicio.objects.get_or_create(
                nombre=nombre,
                defaults={
                    "categoria_servicio": categoria, "descripcion": descripcion,
                    "precio": precio, "duracion_minutos": duracion, "activo": True,
                },
            )
            if creado:
                servicios_creados = servicios_creados + 1
            if especialista is not None:
                EspecialistaServicio.objects.get_or_create(especialista=especialista, servicio=servicio)

        productos_creados = 0
        for sku, nombre, nombre_categoria, descripcion, precio, stock, imagen in productos_demo:
            categoria, _ = CategoriaProducto.objects.get_or_create(
                nombre=nombre_categoria, defaults={"descripcion": "", "estado": "activo"},
            )
            producto, creado = Producto.objects.get_or_create(
                sku=sku,
                defaults={
                    "categoria_producto": categoria, "nombre": nombre, "descripcion": descripcion,
                    "precio": precio, "estado": "activo", "imagen_url": imagen,
                },
            )
            if creado:
                productos_creados = productos_creados + 1
            Inventario.objects.get_or_create(
                producto=producto,
                defaults={
                    "cantidad_disponible": stock, "cantidad_reservada": 0, "stock_minimo": 2,
                    "version": 1, "ultima_actualizacion": ahora,
                },
            )

        # Los registros genéricos de la carga de prueba no se muestran en la tienda ni en
        # el catálogo para que la demostración se vea limpia (siguen en la base).
        Servicio.objects.filter(categoria_servicio__nombre="Servicios demo").update(activo=False)
        Producto.objects.filter(sku__startswith="SILKROAD-DEMO-").update(estado="inactivo")

        mensaje = "Catálogo cargado: " + str(servicios_creados) + " servicios y "
        mensaje = mensaje + str(productos_creados) + " productos nuevos."
        self.stdout.write(self.style.SUCCESS(mensaje))
