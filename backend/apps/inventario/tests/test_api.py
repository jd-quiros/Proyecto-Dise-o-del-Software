from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from apps.catalogo.models import CategoriaProducto, Producto
from apps.identidad.models import Usuario
from apps.inventario.models import Inventario, MovimientoInventario


class InventarioTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.admin = Usuario.objects.create_superuser("admin@example.org")
        categoria = CategoriaProducto.objects.create(nombre="Cabello", estado="activo")
        cls.stock_bajo = cls.crear_inventario(categoria, "BAJO", reservado=4)
        cls.stock_normal = cls.crear_inventario(categoria, "NORMAL", reservado=1)

    @staticmethod
    def crear_inventario(categoria, sku, reservado):
        producto = Producto.objects.create(
            categoria_producto=categoria, sku=sku, nombre=sku, precio=3000, estado="activo",
        )
        return Inventario.objects.create(
            producto=producto, cantidad_disponible=6, cantidad_reservada=reservado,
            stock_minimo=2, version=1, ultima_actualizacion=timezone.now(),
        )

    def setUp(self):
        self.api = APIClient()
        self.api.force_authenticate(self.admin)
        self.ruta = "/api/v1/admin/inventario"
        self.ajustes = f"{self.ruta}/{self.stock_bajo.producto_id}/ajustes"

    def test_filtro_stock_bajo_compara_existencias_libres_con_el_umbral(self):
        lista = self.api.get(self.ruta)
        self.assertEqual(lista.status_code, 200, lista.data)
        self.assertEqual({fila["sku"]: fila["stock_bajo"] for fila in lista.data["resultados"]},
                         {"BAJO": True, "NORMAL": False})
        filtrado = self.api.get(self.ruta, {"stock_bajo": "true"})
        self.assertEqual(filtrado.status_code, 200, filtrado.data)
        self.assertEqual(filtrado.data["total"], 1)
        self.assertEqual([fila["sku"] for fila in filtrado.data["resultados"]], ["BAJO"])

    def test_ajuste_bajo_la_cantidad_reservada_no_cambia_el_inventario(self):
        respuesta = self.api.post(self.ajustes, {"cantidad_nueva": 3, "motivo": "Conteo", "version": 1})
        self.assertEqual(respuesta.status_code, 409, respuesta.data)
        self.stock_bajo.refresh_from_db()
        self.assertEqual((self.stock_bajo.cantidad_disponible, self.stock_bajo.cantidad_reservada,
                          self.stock_bajo.version), (6, 4, 1))
        self.assertFalse(MovimientoInventario.objects.exists())

    def test_ajuste_al_limite_de_reservas_registra_delta_y_version(self):
        ajuste = {"cantidad_nueva": 4, "motivo": "Conteo físico", "version": 1}
        respuesta = self.api.post(self.ajustes, ajuste)
        self.assertEqual(respuesta.status_code, 200, respuesta.data)
        self.assertEqual((respuesta.data["cantidad_disponible"], respuesta.data["cantidad_reservada"],
                          respuesta.data["version"]), (4, 4, 2))
        movimiento = MovimientoInventario.objects.get(inventario=self.stock_bajo)
        self.assertEqual((movimiento.tipo, movimiento.cantidad_delta, movimiento.motivo, movimiento.usuario_id),
                         ("ajuste", -2, "Conteo físico", self.admin.pk))
        sin_cambios = self.api.post(self.ajustes, {**ajuste, "version": 2})
        self.assertEqual(sin_cambios.status_code, 200, sin_cambios.data)
        self.assertEqual(sin_cambios.data["version"], 2)
        self.assertEqual(MovimientoInventario.objects.filter(inventario=self.stock_bajo).count(), 1)
