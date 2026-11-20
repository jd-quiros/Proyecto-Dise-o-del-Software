from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, time, timedelta
from threading import Barrier

from django.db import IntegrityError, connections, transaction
from django.test import TestCase, TransactionTestCase
from django.utils import timezone
from rest_framework.test import APIClient

from apps.administracion.horario_dsl.programa import ZONA, analizar
from apps.administracion.services import aplicar
from apps.catalogo.models import CategoriaServicio, Servicio
from apps.identidad.models import Usuario

from ..models import Cita


def crear_servicio(categoria, nombre):
    return Servicio.objects.create(
        categoria_servicio=categoria, nombre=nombre, precio=1000, duracion_minutos=45, activo=True,
    )


class RestriccionesTests(TestCase):
    def test_mismo_especialista_en_otro_servicio_y_citas_contiguas(self):
        especialista = Usuario.objects.create_user("especialista@example.com")
        cliente = Usuario.objects.create_user("cliente@example.com")
        categoria = CategoriaServicio.objects.create(nombre="Cabello")
        primero = crear_servicio(categoria, "Corte")
        segundo = crear_servicio(categoria, "Peinado")
        ahora = timezone.now()
        datos = dict(
            especialista=especialista, cliente=cliente, estado="confirmada",
            fecha_creacion=ahora, fecha_actualizacion=ahora,
        )
        Cita.objects.create(servicio=primero, fecha_inicio=ahora, fecha_fin=ahora + timedelta(hours=1), **datos)
        with self.assertRaises(IntegrityError) as conflicto:
            with transaction.atomic():
                Cita.objects.create(
                    servicio=segundo, fecha_inicio=ahora + timedelta(minutes=20),
                    fecha_fin=ahora + timedelta(hours=2), **datos,
                )
        self.assertEqual(conflicto.exception.__cause__.diag.constraint_name, "cita_especialista_sin_solapamiento")
        Cita.objects.create(
            servicio=segundo, fecha_inicio=ahora + timedelta(hours=1), fecha_fin=ahora + timedelta(hours=2), **datos,
        )


class ReservasConcurrentesTests(TransactionTestCase):
    def test_100_solicitudes_producen_una_confirmada(self):
        administrador = Usuario.objects.create_superuser("admin@example.com")
        cliente = Usuario.objects.create_user("cliente@example.com")
        categoria = CategoriaServicio.objects.create(nombre="Cabello")
        servicio = crear_servicio(categoria, "Corte")
        ahora = timezone.now()
        hoy = ahora.astimezone(ZONA).date()
        fuente = "lunes a domingo 09:00-12:00"
        programa, _ = analizar(fuente, hoy)
        aplicar(fuente, programa, administrador, ahora)
        inicio = datetime.combine(hoy + timedelta(days=3), time(9), ZONA)
        datos = {"servicio_id": servicio.pk, "inicio": inicio.isoformat()}

        solicitudes = 100
        inicio_simultaneo = Barrier(solicitudes, timeout=15)
        connections.close_all()

        def solicitar(_):
            try:
                api = APIClient()
                api.force_authenticate(cliente)
                inicio_simultaneo.wait()
                return api.post("/api/v1/citas", datos).status_code
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=solicitudes) as ejecutor:
            estados = list(ejecutor.map(solicitar, range(solicitudes)))
        self.assertEqual(estados.count(201), 1)
        self.assertEqual(estados.count(409), 99)
        self.assertEqual(Cita.objects.filter(estado="confirmada").count(), 1)
