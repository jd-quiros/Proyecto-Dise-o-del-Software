from django.test import TestCase
from rest_framework.test import APIClient

from apps.catalogo.models import CategoriaProducto, CategoriaServicio, Producto, Servicio


class CatalogoTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.cabello = CategoriaProducto.objects.create(nombre="Cabello", estado="activo")
        unas = CategoriaProducto.objects.create(nombre="Uñas", estado="activo")
        oculta = CategoriaProducto.objects.create(nombre="Fuera de temporada", estado="inactivo")
        cls.champu = Producto.objects.create(
            categoria_producto=cls.cabello, sku="CH-1", nombre="Champú", precio=3000, estado="activo",
        )
        cls.mascarilla = Producto.objects.create(
            categoria_producto=cls.cabello, sku="MA-1", nombre="Mascarilla",
            descripcion="Complemento para champú", precio=4500, estado="activo",
        )
        cls.aceite = Producto.objects.create(
            categoria_producto=unas, sku="AC-1", nombre="Aceite para champú", precio=4000, estado="activo",
        )
        cls.inactivo = Producto.objects.create(
            categoria_producto=cls.cabello, sku="CH-2", nombre="Champú descontinuado",
            precio=4000, estado="inactivo",
        )
        cls.categoria_oculta = Producto.objects.create(
            categoria_producto=oculta, sku="CH-3", nombre="Champú de temporada", precio=4000, estado="activo",
        )

    def setUp(self):
        self.api = APIClient()
        self.ruta = "/api/v1/productos"

    def test_productos_inactivos_y_de_categorias_inactivas_no_son_publicos(self):
        lista = self.api.get(self.ruta, {"incluir_inactivos": "true"})
        self.assertEqual(lista.status_code, 200, lista.data)
        self.assertCountEqual(
            [producto["id"] for producto in lista.data["resultados"]],
            [self.champu.pk, self.mascarilla.pk, self.aceite.pk],
        )
        for producto in (self.inactivo, self.categoria_oculta):
            with self.subTest(sku=producto.sku):
                self.assertEqual(self.api.get(f"{self.ruta}/{producto.pk}").status_code, 404)
        categorias = self.api.get("/api/v1/categorias-producto")
        self.assertEqual(categorias.status_code, 200, categorias.data)
        self.assertCountEqual([categoria["nombre"] for categoria in categorias.data], ["Cabello", "Uñas"])

    def test_servicio_inactivo_se_oculta_del_listado_y_del_detalle(self):
        categoria = CategoriaServicio.objects.create(nombre="Faciales", estado="activo")
        activo = Servicio.objects.create(
            categoria_servicio=categoria, nombre="Limpieza", precio=15000, duracion_minutos=30, activo=True,
        )
        inactivo = Servicio.objects.create(
            categoria_servicio=categoria, nombre="Masaje", precio=12000, duracion_minutos=30, activo=False,
        )
        lista = self.api.get("/api/v1/servicios")
        self.assertEqual(lista.status_code, 200, lista.data)
        self.assertEqual([servicio["id"] for servicio in lista.data["resultados"]], [activo.pk])
        self.assertEqual(self.api.get(f"/api/v1/servicios/{inactivo.pk}").status_code, 404)

    def test_filtros_combinados_buscan_en_nombre_y_descripcion_y_ordenan_por_precio(self):
        respuesta = self.api.get(self.ruta, {
            "q": "CHAMPÚ", "categoria": self.cabello.pk,
            "precio_min": 3000, "precio_max": 4500, "orden": "-precio",
        })
        self.assertEqual(respuesta.status_code, 200, respuesta.data)
        self.assertEqual([p["id"] for p in respuesta.data["resultados"]], [self.mascarilla.pk, self.champu.pk])
        respuesta = self.api.get(self.ruta, {"precio_min": 3500, "precio_max": 4000})
        self.assertEqual(respuesta.status_code, 200, respuesta.data)
        self.assertEqual([p["id"] for p in respuesta.data["resultados"]], [self.aceite.pk])

    def test_rechaza_rango_de_precios_invertido(self):
        respuesta = self.api.get(self.ruta, {"precio_min": 4500, "precio_max": 3000})
        self.assertEqual(respuesta.status_code, 400, respuesta.data)

    def test_paginacion_mantiene_totales_y_orden(self):
        for pagina, esperados in ((1, [self.champu.pk, self.aceite.pk]), (2, [self.mascarilla.pk]), (3, [])):
            with self.subTest(pagina=pagina):
                respuesta = self.api.get(self.ruta, {"page": pagina, "page_size": 2, "orden": "precio"})
                self.assertEqual(respuesta.status_code, 200, respuesta.data)
                self.assertEqual(set(respuesta.data), {"total", "pagina", "paginas", "resultados"})
                self.assertEqual((respuesta.data["total"], respuesta.data["pagina"], respuesta.data["paginas"]),
                                 (3, pagina, 2))
                self.assertEqual([p["id"] for p in respuesta.data["resultados"]], esperados)
        for filtros in ({"page": 0}, {"page_size": 101}):
            with self.subTest(filtros=filtros):
                self.assertEqual(self.api.get(self.ruta, filtros).status_code, 400)
