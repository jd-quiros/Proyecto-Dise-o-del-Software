from datetime import datetime, time, timedelta

from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from apps.administracion.horario_dsl.programa import ZONA
from apps.catalogo.models import CategoriaServicio, Servicio
from apps.citas.models import BloqueoAgenda
from apps.identidad.models import Usuario


class AgendaTests(TestCase):
    def setUp(self):
        self.api = APIClient()
        self.admin = Usuario.objects.create_superuser("admin@example.com", "Prueba-SilkRoad-805")
        self.cliente = Usuario.objects.create_user("cliente@example.com", "Prueba-SilkRoad-625")
        categoria = CategoriaServicio.objects.create(nombre="Cabello", estado="activo")
        self.servicio = Servicio.objects.create(
            categoria_servicio=categoria, nombre="Corte", precio=12000, duracion_minutos=45, activo=True,
        )
        self.fecha = timezone.localdate() + timedelta(days=3)
        self.inicio = datetime.combine(self.fecha, time(9), ZONA)
        self.api.force_authenticate(self.admin)
        respuesta = self.api.put(
            "/api/v1/admin/horario", {"fuente": "lunes a domingo 09:00-12:00\nintervalo 15"}, format="json",
        )
        self.assertEqual(respuesta.status_code, 200, respuesta.data)
        self.ruta = f"/api/v1/servicios/{self.servicio.pk}"

    def test_reserva_agente_y_cancelacion(self):
        self.api.force_authenticate(self.cliente)
        datos = {"servicio_id": self.servicio.pk, "inicio": self.inicio.isoformat()}
        reserva = self.api.post("/api/v1/citas", datos)
        self.assertEqual(reserva.status_code, 201, reserva.data)
        self.assertEqual(self.api.post("/api/v1/citas", datos).status_code, 409)
        respuesta = self.api.get(f"{self.ruta}/sugerencias", {"inicio": self.inicio.isoformat()})
        self.assertEqual(respuesta.status_code, 200)
        self.assertFalse(respuesta.data["disponible"])
        self.assertEqual(respuesta.data["alternativas"][0]["inicio"].time(), time(9, 45))
        self.assertEqual(self.api.post(f"/api/v1/citas/{reserva.data['id']}/cancelar").status_code, 200)

    def test_feriado_bloqueo_y_sin_alternativas(self):
        self.api.force_authenticate(None)
        inicio = datetime.combine(self.fecha, time.min, ZONA)
        BloqueoAgenda.objects.create(
            fecha_inicio=inicio, fecha_fin=inicio + timedelta(days=1), tipo="feriado", origen="manual",
        )
        BloqueoAgenda.objects.create(
            fecha_inicio=inicio + timedelta(days=1), fecha_fin=inicio + timedelta(days=15),
            tipo="bloqueo", origen="manual",
        )
        respuesta = self.api.get(f"{self.ruta}/disponibilidad", {"fecha": self.fecha.isoformat()})
        self.assertEqual(respuesta.data["motivo"], "feriado")
        respuesta = self.api.get(f"{self.ruta}/sugerencias", {"inicio": self.inicio.isoformat()})
        self.assertEqual(respuesta.data["alternativas"], [])
