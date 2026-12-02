from django.test import TestCase
from django.utils import timezone
from rest_framework.test import APIClient

from apps.catalogo.models import CategoriaProducto, Producto
from apps.identidad.models import Usuario
from apps.inventario.models import Inventario
from apps.pagos.models import Pago
from apps.pedidos.models import Pedido


class CarritoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        categoria = CategoriaProducto.objects.create(nombre="Cabello", estado="activo")
        cls.producto = Producto.objects.create(
            categoria_producto=categoria, sku="CH-1", nombre="Champú", precio=3000, estado="activo",
        )
        cls.stock = Inventario.objects.create(
            producto=cls.producto, cantidad_disponible=5, cantidad_reservada=2,
            stock_minimo=0, version=1, ultima_actualizacion=timezone.now(),
        )
        cls.usuario = Usuario.objects.create_user("cliente@example.org")

    def setUp(self):
        self.api = APIClient()
        self.api.force_authenticate(self.usuario)
        self.ruta = "/api/v1/carrito"
        self.item = {"producto_id": self.producto.pk, "cantidad": 1}

    def test_agrega_acumula_modifica_y_elimina_un_item(self):
        for cantidad in (1, 2):
            respuesta = self.api.post(f"{self.ruta}/items", self.item)
            self.assertEqual(respuesta.status_code, 200, respuesta.data)
            self.assertEqual(len(respuesta.data["items"]), 1)
            self.assertEqual(respuesta.data["items"][0]["cantidad"], cantidad)
        ruta_item = f"{self.ruta}/items/{self.producto.pk}"
        modificado = self.api.patch(ruta_item, {"cantidad": 3})
        self.assertEqual(modificado.status_code, 200, modificado.data)
        self.assertEqual(modificado.data["total"], "9000.00")
        self.assertEqual(self.api.get(self.ruta).data, modificado.data)
        self.assertEqual(self.api.delete(ruta_item).status_code, 204)
        self.assertEqual(self.api.get(self.ruta).data, {"items": [], "total": "0.00"})
        self.stock.refresh_from_db()
        self.assertEqual(self.stock.cantidad_reservada, 2)

    def test_validacion_publica_agrupa_repetidos_y_descuenta_reservas(self):
        api = APIClient()
        respuesta = api.post(f"{self.ruta}/validar", {"items": [self.item, self.item]}, format="json")
        self.assertEqual(respuesta.status_code, 200, respuesta.data)
        self.assertEqual(len(respuesta.data["items"]), 1)
        linea = respuesta.data["items"][0]
        self.assertEqual((linea["cantidad"], linea["disponible"], linea["valido"]), (2, 3, True))
        self.assertEqual(respuesta.data["total"], "6000.00")
        sin_stock = api.post(f"{self.ruta}/validar", {"items": [self.item] * 4}, format="json")
        self.assertEqual(sin_stock.status_code, 200, sin_stock.data)
        self.assertFalse(sin_stock.data["items"][0]["valido"])
        self.assertEqual(sin_stock.data["total"], "0.00")
        self.assertEqual(self.api.get(self.ruta).data["items"], [])

    def test_fusion_con_stock_insuficiente_conserva_el_carrito(self):
        inicial = self.api.post(f"{self.ruta}/items", self.item)
        self.assertEqual(inicial.status_code, 200, inicial.data)
        fusion = self.api.post(f"{self.ruta}/fusionar", {"items": [self.item, self.item]}, format="json")
        self.assertEqual(fusion.status_code, 200, fusion.data)
        self.assertEqual(fusion.data["items"][0]["cantidad"], 3)
        rechazada = self.api.post(f"{self.ruta}/fusionar", {"items": [self.item]}, format="json")
        self.assertEqual(rechazada.status_code, 409, rechazada.data)
        self.assertEqual(self.api.get(self.ruta).data, fusion.data)

    def test_checkout_rechaza_stock_agotado_despues_de_agregar(self):
        direccion = self.api.post("/api/v1/direcciones", {
            "provincia": "San José", "canton": "San José", "distrito": "Carmen",
            "detalle": "Casa de prueba", "telefono": "88887777",
        })
        self.assertEqual(direccion.status_code, 201, direccion.data)
        agregado = self.api.post(f"{self.ruta}/items", self.item)
        self.assertEqual(agregado.status_code, 200, agregado.data)
        Inventario.objects.filter(pk=self.stock.pk).update(cantidad_reservada=5)
        respuesta = self.api.post("/api/v1/checkout", {
            "direccion_id": direccion.data["id"], "metodo_entrega": "envio", "metodo_pago": "tarjeta",
        }, HTTP_IDEMPOTENCY_KEY="stock-agotado")
        self.assertEqual(respuesta.status_code, 409, respuesta.data)
        self.assertFalse(Pedido.objects.exists())
        self.assertFalse(Pago.objects.exists())
        linea = self.api.get(self.ruta).data["items"][0]
        self.assertEqual((linea["cantidad"], linea["disponible"], linea["valido"]), (1, 0, False))
