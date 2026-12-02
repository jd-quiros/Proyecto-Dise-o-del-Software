import json
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier

from django.core.management import call_command
from django.db import connections
from django.test import TransactionTestCase
from django.utils import timezone
from rest_framework.test import APIClient

from apps.catalogo.models import CategoriaProducto, Producto
from apps.identidad.models import Usuario
from apps.inventario.models import Inventario, MovimientoInventario
from apps.pagos.adaptadores.simulada import firmar
from apps.pagos.models import EventoPago, Pago
from apps.pedidos.models import DetallePedido


class CompraTests(TransactionTestCase):
    def setUp(self):
        categoria = CategoriaProducto.objects.create(nombre="Demo", estado="activo")
        self.producto = Producto.objects.create(
            categoria_producto=categoria, sku="TEST-1", nombre="Producto", precio=8500, estado="activo",
        )
        self.stock = Inventario.objects.create(
            producto=self.producto, cantidad_disponible=1, cantidad_reservada=0,
            stock_minimo=0, version=1, ultima_actualizacion=timezone.now(),
        )
        self.cliente, self.direccion = self.preparar("cliente@example.org")

    def api(self, usuario=None):
        api = APIClient()
        if usuario:
            api.force_authenticate(usuario)
        return api

    def preparar(self, correo):
        cliente = Usuario.objects.create_user(correo)
        api = self.api(cliente)
        direccion = api.post("/api/v1/direcciones", {
            "provincia": "San José", "canton": "San José", "distrito": "Carmen",
            "detalle": "Casa de prueba", "telefono": "88887777", "predeterminada": True,
        })
        self.assertEqual(direccion.status_code, 201, direccion.data)
        carrito = api.post("/api/v1/carrito/items", {"producto_id": self.producto.pk, "cantidad": 1})
        self.assertEqual(carrito.status_code, 200, carrito.data)
        return cliente, direccion.data["id"]

    def comprar(self, cliente, direccion, clave="compra"):
        return self.api(cliente).post("/api/v1/checkout", {
            "direccion_id": direccion, "metodo_entrega": "envio", "metodo_pago": "tarjeta",
        }, HTTP_IDEMPOTENCY_KEY=clave)

    def webhook(self, pago, evento_id="evt_demo", firma_correcta=True):
        cuerpo = json.dumps({
            "id_evento": evento_id, "tipo": "pago.aprobado",
            "referencia": pago.referencia_externa, "monto": str(pago.monto),
        }).encode()
        return self.api().post("/api/v1/webhooks/pagos/simulada", cuerpo, content_type="application/json",
                               HTTP_X_FIRMA=firmar(cuerpo) if firma_correcta else "incorrecta")

    def test_catalogo_y_webhook_con_reintento(self):
        catalogo = self.api().get("/api/v1/productos", {"precio_min": 8000, "precio_max": 9000})
        self.assertEqual(catalogo.data["resultados"][0]["disponible"], 1)
        inicial = self.comprar(self.cliente, self.direccion)
        self.assertEqual(inicial.status_code, 201, inicial.data)
        self.assertEqual(inicial.data["pedido"]["total"], "11000.00")
        repetido = self.comprar(self.cliente, self.direccion)
        self.assertEqual(repetido.status_code, 200)
        self.assertEqual(inicial.data, repetido.data)
        pago = Pago.objects.get(pk=inicial.data["pago"]["id"])
        self.assertEqual(self.webhook(pago, firma_correcta=False).status_code, 400)
        self.assertEqual(EventoPago.objects.count(), 0)
        self.assertEqual(self.webhook(pago).status_code, 200)
        self.assertEqual(self.webhook(pago).status_code, 200)
        pago.refresh_from_db()
        self.stock.refresh_from_db()
        self.assertEqual((pago.estado, pago.pedido.estado), ("aprobado", "pagado"))
        self.assertEqual((self.stock.cantidad_disponible, self.stock.cantidad_reservada), (0, 0))
        self.assertEqual(MovimientoInventario.objects.count(), 1)
        self.assertEqual(EventoPago.objects.count(), 1)

    def test_simulacion_rechazada_libera_reserva(self):
        compra = self.comprar(self.cliente, self.direccion)
        pago_id = compra.data["pago"]["id"]
        respuesta = self.api(self.cliente).post(f"/api/v1/pasarela-simulada/pagos/{pago_id}", {
            "tarjeta": "4000000000000002",
        })
        self.assertEqual(respuesta.status_code, 202, respuesta.data)
        pago = Pago.objects.get(pk=pago_id)
        self.stock.refresh_from_db()
        self.assertEqual((pago.estado, pago.pedido.estado), ("rechazado", "cancelado"))
        self.assertEqual(json.loads(pago.datos_respuesta), {"ultimos4": "0002"})
        self.assertEqual((self.stock.cantidad_disponible, self.stock.cantidad_reservada), (1, 0))

    def test_expiracion_libera_reserva(self):
        compra = self.comprar(self.cliente, self.direccion)
        DetallePedido.objects.filter(pedido_id=compra.data["pedido"]["id"]).update(
            reserva_vence_en=timezone.now() - timedelta(seconds=1)
        )
        call_command("liberar_reservas_vencidas", verbosity=0)
        call_command("liberar_reservas_vencidas", verbosity=0)
        pago = Pago.objects.get(pk=compra.data["pago"]["id"])
        self.stock.refresh_from_db()
        self.assertEqual((pago.estado, pago.pedido.estado), ("expirado", "cancelado"))
        self.assertEqual((self.stock.cantidad_disponible, self.stock.cantidad_reservada), (1, 0))

    def test_dos_clientes_compiten_por_la_ultima_unidad(self):
        otro, direccion = self.preparar("otro@example.org")
        barrera = Barrier(2, timeout=10)

        def intentar(cuenta):
            try:
                barrera.wait()
                return self.comprar(*cuenta).status_code
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as hilos:
            estados = list(hilos.map(intentar, [(self.cliente, self.direccion), (otro, direccion)]))
        self.assertEqual(sorted(estados), [201, 409])
        self.stock.refresh_from_db()
        self.assertEqual((self.stock.cantidad_disponible, self.stock.cantidad_reservada), (1, 1))

    def test_ajuste_y_cancelacion_administrativa(self):
        admin = Usuario.objects.create_superuser("admin@example.org")
        api = self.api(admin)
        ruta = f"/api/v1/admin/inventario/{self.producto.pk}/ajustes"
        ajuste = {"cantidad_nueva": 3, "motivo": "Conteo", "version": 1}
        self.assertEqual(api.post(ruta, ajuste).status_code, 200)
        self.assertEqual(api.post(ruta, ajuste).status_code, 409)
        compra = self.comprar(self.cliente, self.direccion)
        pago = Pago.objects.get(pk=compra.data["pago"]["id"])
        self.assertEqual(self.webhook(pago).status_code, 200)
        ruta = f"/api/v1/admin/pedidos/{pago.pedido_id}/estado"
        cambio = api.post(ruta, {"estado": "cancelado", "motivo": "Solicitud del cliente"})
        self.assertEqual(cambio.status_code, 200, cambio.data)
        self.stock.refresh_from_db()
        self.assertEqual((self.stock.cantidad_disponible, self.stock.cantidad_reservada), (3, 0))
        self.assertEqual(api.post(ruta, {"estado": "cancelado"}).status_code, 409)
