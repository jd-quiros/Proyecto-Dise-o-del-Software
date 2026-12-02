"""
Pruebas de autorización por rol (RNF-03, matriz de permisos de Roles y actores).

Se verifica que el backend impide cada acción aunque se llame directo al endpoint:
ocultar un botón en la interfaz no cuenta como autorización.

1. Matriz rol-acción: cada endpoint restringido se prueba con visitante (401), con los roles
   que no tienen permiso (403) y con el rol autorizado (no 401/403).
2. Recursos ajenos: una clienta no puede ver ni modificar pedidos, citas ni direcciones de otra.
"""

from datetime import datetime, time, timedelta

from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from apps.administracion.horario_dsl.programa import ZONA
from apps.catalogo.models import CategoriaProducto, CategoriaServicio, Producto, Servicio
from apps.identidad.models import Rol, Usuario
from apps.inventario.models import Inventario


# (método, ruta, cuerpo, rol autorizado). Los cuerpos pueden ser inválidos a propósito:
# para el rol autorizado solo se exige que la respuesta NO sea 401 ni 403.
endpoints_restringidos = [
    ("get", "/api/v1/admin/dashboard", None, "administrador"),
    ("get", "/api/v1/admin/horario", None, "administrador"),
    ("post", "/api/v1/admin/horario/validar", {"fuente": "lunes 09:00-12:00"}, "administrador"),
    ("get", "/api/v1/admin/auditoria", None, "administrador"),
    ("get", "/api/v1/admin/citas", None, "administrador"),
    ("get", "/api/v1/admin/inventario", None, "administrador"),
    ("get", "/api/v1/admin/pedidos", None, "administrador"),
    ("post", "/api/v1/admin/importaciones", {}, "administrador"),
    ("get", "/api/v1/citas/mias", None, "cliente"),
    ("get", "/api/v1/pedidos", None, "cliente"),
    ("get", "/api/v1/direcciones", None, "cliente"),
    ("get", "/api/v1/carrito", None, "cliente"),
    ("post", "/api/v1/checkout", {}, "cliente"),
    ("get", "/api/v1/especialista/citas", None, "especialista"),
]

roles = ["cliente", "administrador", "especialista"]


class PermisosPorRolTests(TestCase):
    def setUp(self):
        self.usuarios = {}
        for nombre in roles:
            rol = Rol.objects.get_or_create(nombre=nombre, defaults={"descripcion": nombre})[0]
            self.usuarios[nombre] = Usuario.objects.create_user(
                nombre + "@example.org", "Clave-Permisos-417", nombre=nombre, apellido="Prueba",
                telefono="88880000", rol=rol,
            )

    def llamar(self, usuario, metodo, ruta, cuerpo):
        api = APIClient()
        if usuario is not None:
            api.force_authenticate(usuario)
        funcion = getattr(api, metodo)
        if cuerpo is None:
            return funcion(ruta)
        return funcion(ruta, cuerpo, format="json")

    def test_visitante_recibe_401_en_todo_lo_restringido(self):
        for metodo, ruta, cuerpo, autorizado in endpoints_restringidos:
            with self.subTest(ruta=ruta):
                respuesta = self.llamar(None, metodo, ruta, cuerpo)
                self.assertEqual(respuesta.status_code, 401, ruta)
                self.assertEqual(respuesta.data["error"]["codigo"], "no_autenticado")

    def test_roles_sin_permiso_reciben_403(self):
        for metodo, ruta, cuerpo, autorizado in endpoints_restringidos:
            for nombre in roles:
                if nombre == autorizado:
                    continue
                with self.subTest(ruta=ruta, rol=nombre):
                    respuesta = self.llamar(self.usuarios[nombre], metodo, ruta, cuerpo)
                    self.assertEqual(respuesta.status_code, 403, ruta + " con " + nombre)
                    self.assertEqual(respuesta.data["error"]["codigo"], "sin_permiso")

    def test_rol_autorizado_pasa_la_autorizacion(self):
        for metodo, ruta, cuerpo, autorizado in endpoints_restringidos:
            with self.subTest(ruta=ruta, rol=autorizado):
                respuesta = self.llamar(self.usuarios[autorizado], metodo, ruta, cuerpo)
                self.assertNotIn(respuesta.status_code, [401, 403], ruta + " con " + autorizado)

    def test_usuario_desactivado_no_entra(self):
        administrador = self.usuarios["administrador"]
        administrador.activo = False
        administrador.save(update_fields=["activo"])
        respuesta = self.llamar(administrador, "get", "/api/v1/admin/dashboard", None)
        self.assertIn(respuesta.status_code, [401, 403])


class RecursosAjenosTests(TestCase):
    """Una clienta solo opera sobre sus propios datos (precisiones de autorización)."""

    def setUp(self):
        self.ana = Usuario.objects.create_user("ana@example.org", "Clave-Ana-417", nombre="Ana", apellido="Mora", telefono="88881111")
        self.eva = Usuario.objects.create_user("eva@example.org", "Clave-Eva-417", nombre="Eva", apellido="Ruiz", telefono="88882222")
        self.api_ana = APIClient()
        self.api_ana.force_authenticate(self.ana)
        self.api_eva = APIClient()
        self.api_eva.force_authenticate(self.eva)

    def crear_direccion_de_ana(self):
        respuesta = self.api_ana.post("/api/v1/direcciones", {
            "provincia": "Alajuela", "canton": "Alajuela", "distrito": "Carrizal",
            "detalle": "Casa de Ana", "telefono": "88881111", "predeterminada": True,
        }, format="json")
        self.assertEqual(respuesta.status_code, 201, respuesta.data)
        return respuesta.data["id"]

    def test_direccion_ajena_no_se_ve_ni_se_modifica(self):
        direccion = self.crear_direccion_de_ana()
        self.assertEqual(self.api_eva.get("/api/v1/direcciones").data, [])
        ruta = "/api/v1/direcciones/" + str(direccion)
        self.assertEqual(self.api_eva.patch(ruta, {"detalle": "Cambiada"}, format="json").status_code, 404)
        self.assertEqual(self.api_eva.delete(ruta).status_code, 404)
        self.assertEqual(self.api_ana.get("/api/v1/direcciones").data[0]["detalle"], "Casa de Ana")

    def test_pedido_ajeno_no_se_ve(self):
        categoria = CategoriaProducto.objects.create(nombre="Demo", estado="activo")
        producto = Producto.objects.create(
            categoria_producto=categoria, sku="PERM-1", nombre="Sérum", precio=8500, estado="activo",
        )
        Inventario.objects.create(
            producto=producto, cantidad_disponible=5, cantidad_reservada=0,
            stock_minimo=0, version=1, ultima_actualizacion=timezone.now(),
        )
        direccion = self.crear_direccion_de_ana()
        self.api_ana.post("/api/v1/carrito/items", {"producto_id": producto.pk, "cantidad": 1}, format="json")
        compra = self.api_ana.post("/api/v1/checkout", {
            "direccion_id": direccion, "metodo_entrega": "envio", "metodo_pago": "tarjeta",
        }, format="json", HTTP_IDEMPOTENCY_KEY="permisos-1")
        self.assertEqual(compra.status_code, 201, compra.data)
        pedido = compra.data["pedido"]["id"]

        self.assertEqual(self.api_eva.get("/api/v1/pedidos").data["total"], 0)
        respuesta = self.api_eva.get("/api/v1/pedidos/" + str(pedido))
        self.assertIn(respuesta.status_code, [403, 404])
        self.assertEqual(self.api_ana.get("/api/v1/pedidos/" + str(pedido)).status_code, 200)

    def test_cita_ajena_no_se_cancela(self):
        administrador = Usuario.objects.create_superuser("admin@example.org", "Clave-Admin-417")
        api_admin = APIClient()
        api_admin.force_authenticate(administrador)
        horario = api_admin.put("/api/v1/admin/horario", {"fuente": "lunes a domingo 09:00-12:00\nintervalo 30"}, format="json")
        self.assertEqual(horario.status_code, 200, horario.data)
        categoria = CategoriaServicio.objects.create(nombre="Cejas", estado="activo")
        servicio = Servicio.objects.create(
            categoria_servicio=categoria, nombre="Diseño", precio=10000, duracion_minutos=60, activo=True,
        )
        inicio = datetime.combine(timezone.localdate() + timedelta(days=3), time(9), ZONA)
        reserva = self.api_ana.post("/api/v1/citas", {"servicio_id": servicio.pk, "inicio": inicio.isoformat()}, format="json")
        self.assertEqual(reserva.status_code, 201, reserva.data)
        cita = reserva.data["id"]

        self.assertEqual(self.api_eva.get("/api/v1/citas/mias").data["total"], 0)
        respuesta = self.api_eva.post("/api/v1/citas/" + str(cita) + "/cancelar")
        self.assertIn(respuesta.status_code, [403, 404])
        mias = self.api_ana.get("/api/v1/citas/mias").data["resultados"]
        self.assertEqual(mias[0]["estado"], "confirmada")
