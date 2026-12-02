"""
Prueba del comando de datos de demostración (retro Etapa 2, sección F): que cargue más de
50 registros, que los datos relacionados sean coherentes y que se pueda repetir sin duplicar.
"""

from decimal import Decimal
from io import StringIO
from unittest import mock

from django.core.management import call_command
from django.test import TestCase

from apps.catalogo.models import Producto
from apps.citas.models import Cita
from apps.identidad.models import Usuario
from apps.inventario.models import Inventario
from apps.pagos.models import Pago
from apps.pedidos.models import Pedido


class CargaDemoTests(TestCase):
    def cargar(self):
        salida = StringIO()
        with mock.patch.dict("os.environ", {"SILKROAD_CLAVE_DEMO": "Clave-Demo-Prueba-90"}):
            call_command("cargar_datos_prueba", stdout=salida)
        return salida.getvalue()

    def total_impreso(self, salida):
        for linea in salida.splitlines():
            if linea.strip().startswith("Total"):
                return int(linea.split()[-1])
        return 0

    def test_carga_mas_de_50_registros_e_imprime_conteos(self):
        salida = self.cargar()
        self.assertGreater(self.total_impreso(salida), 50)
        self.assertIn("Líneas de pedido", salida)

    def test_usuarios_de_los_tres_roles_pueden_entrar(self):
        self.cargar()
        for rol in ["administrador", "cliente", "especialista"]:
            usuario = Usuario.objects.get(correo=rol + "@demo.silkroad.example")
            self.assertEqual(usuario.rol.nombre, rol)
            self.assertTrue(usuario.check_password("Clave-Demo-Prueba-90"))

    def test_pedidos_coherentes_con_sus_lineas_y_pagos(self):
        self.cargar()
        pedidos = Pedido.objects.all()
        self.assertGreaterEqual(pedidos.count(), 2)
        for pedido in pedidos:
            lineas = pedido.detalle_pedido_pedido.all()
            self.assertTrue(lineas.exists(), "Pedido sin productos: " + pedido.clave_idempotencia)
            suma = Decimal("0")
            for linea in lineas:
                self.assertEqual(linea.subtotal, linea.precio_unitario * linea.cantidad)
                suma = suma + linea.subtotal
            self.assertEqual(pedido.subtotal, suma)
            self.assertEqual(pedido.total, pedido.subtotal + pedido.impuestos + pedido.costo_envio)
            self.assertTrue(pedido.historial_estado_pedido_pedido.filter(estado_nuevo=pedido.estado).exists())
            self.assertEqual(Pago.objects.get(pedido=pedido).monto, pedido.total)

    def test_cada_producto_tiene_inventario_y_la_clienta_tiene_cita_proxima(self):
        self.cargar()
        self.assertEqual(Inventario.objects.count(), Producto.objects.count())
        cliente = Usuario.objects.get(correo="cliente@demo.silkroad.example")
        self.assertTrue(Cita.objects.filter(cliente=cliente, estado="confirmada").exists())

    def test_se_puede_repetir_sin_duplicar(self):
        primera = self.total_impreso(self.cargar())
        segunda = self.total_impreso(self.cargar())
        self.assertEqual(primera, segunda)
