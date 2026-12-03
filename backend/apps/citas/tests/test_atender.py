"""RF-12: la especialista marca como atendidas solo sus citas y solo cuando ya empezaron."""

from datetime import datetime, time, timedelta

from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from apps.administracion.horario_dsl.programa import ZONA
from apps.catalogo.models import CategoriaServicio, Servicio
from apps.citas.models import Cita
from apps.identidad.models import Rol, Usuario


class AtenderCitaTests(TestCase):
    def setUp(self):
        rol = Rol.objects.get_or_create(nombre="especialista", defaults={"descripcion": "especialista"})[0]
        self.especialista = Usuario.objects.create_user(
            "esp@example.org", "Clave-Esp-417", nombre="Eva", apellido="Ruiz", telefono="88883333", rol=rol,
        )
        self.otra = Usuario.objects.create_user(
            "esp2@example.org", "Clave-Esp-418", nombre="Ana", apellido="Mora", telefono="88884444", rol=rol,
        )
        self.cliente = Usuario.objects.create_user("cli@example.org", "Clave-Cli-417")
        categoria = CategoriaServicio.objects.create(nombre="Cejas", estado="activo")
        self.servicio = Servicio.objects.create(
            categoria_servicio=categoria, nombre="Diseño", precio=10000, duracion_minutos=60, activo=True,
        )
        self.api = APIClient()
        self.api.force_authenticate(self.especialista)

    def cita(self, dias, especialista=None):
        inicio = datetime.combine(timezone.localdate() + timedelta(days=dias), time(10), ZONA)
        ahora = timezone.now()
        return Cita.objects.create(
            cliente=self.cliente, servicio=self.servicio, especialista=especialista or self.especialista,
            fecha_inicio=inicio, fecha_fin=inicio + timedelta(hours=1), estado="confirmada",
            fecha_creacion=ahora, fecha_actualizacion=ahora,
        )

    def atender(self, cita):
        return self.api.post("/api/v1/especialista/citas/" + str(cita.pk) + "/atender")

    def test_marca_atendida_una_cita_que_ya_paso(self):
        cita = self.cita(-1)
        respuesta = self.atender(cita)
        self.assertEqual(respuesta.status_code, 200, respuesta.data)
        cita.refresh_from_db()
        self.assertEqual(cita.estado, "completada")

    def test_no_marca_atendida_una_cita_futura(self):
        cita = self.cita(3)
        respuesta = self.atender(cita)
        self.assertEqual(respuesta.status_code, 409)
        self.assertEqual(respuesta.data["error"]["codigo"], "cita_futura")
        cita.refresh_from_db()
        self.assertEqual(cita.estado, "confirmada")

    def test_no_marca_la_cita_de_otra_especialista(self):
        cita = self.cita(-1, especialista=self.otra)
        self.assertEqual(self.atender(cita).status_code, 403)
        cita.refresh_from_db()
        self.assertEqual(cita.estado, "confirmada")

    def test_no_marca_dos_veces(self):
        cita = self.cita(-1)
        self.atender(cita)
        self.assertEqual(self.atender(cita).status_code, 409)
