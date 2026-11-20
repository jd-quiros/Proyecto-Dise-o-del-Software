from pathlib import Path

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from rest_framework.test import APIClient

from apps.auditoria.models import Auditoria
from apps.catalogo.models import Producto
from apps.identidad.models import Usuario
from apps.inventario.models import Inventario, MovimientoInventario


class ImportacionTests(TestCase):
    def setUp(self):
        self.usuario = Usuario.objects.create_superuser("admin@example.com", "Prueba-SilkRoad-805")
        self.api = APIClient()
        self.api.force_authenticate(self.usuario)
        self.ruta = "/api/v1/admin/importaciones"
        self.contenido = (Path(__file__).resolve().parents[4] / "docs/importacion-ejemplo.csv").read_bytes()

    def subir(self):
        return self.api.post(
            self.ruta, {"archivo": SimpleUploadedFile("productos.csv", self.contenido)}, format="multipart",
        )

    def test_vista_previa_confirmacion_y_repeticion(self):
        previa = self.subir()
        self.assertEqual(previa.status_code, 201, previa.data)
        self.assertEqual((previa.data["validas"], previa.data["rechazadas"]), (2, 2))
        self.assertFalse(Producto.objects.exists())
        ruta = f"{self.ruta}/{previa.data['id']}"
        aplicada = self.api.post(f"{ruta}/confirmar")
        self.assertEqual(aplicada.status_code, 200, aplicada.data)
        self.assertEqual(aplicada.data["estado"], "aplicada")
        self.assertEqual(Producto.objects.count(), 2)
        self.assertEqual(Inventario.objects.get(producto__sku="DEMO-001").cantidad_disponible, 20)
        self.assertEqual(MovimientoInventario.objects.count(), 2)
        self.assertEqual(Auditoria.objects.filter(entidad="importacion_productos").count(), 1)
        self.assertEqual(self.subir().data["id"], previa.data["id"])
        self.assertEqual(self.api.post(f"{ruta}/confirmar").status_code, 409)
        self.assertEqual(MovimientoInventario.objects.count(), 2)
