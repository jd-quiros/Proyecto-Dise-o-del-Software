from django.test import TestCase
from rest_framework.test import APIClient


class IdentidadTests(TestCase):
    def test_registro_login_y_token(self):
        api = APIClient()
        correo = "cliente@example.org"
        clave = "Prueba-SilkRoad-283"
        registro = api.post("/api/v1/auth/registro", {
            "correo": correo, "contrasena": clave, "nombre": "Lucía",
            "apellidos": "Soto", "telefono": "84362244",
        })
        self.assertEqual(registro.status_code, 201, registro.data)
        login = api.post("/api/v1/auth/login", {"correo": correo, "contrasena": clave})
        self.assertEqual(login.status_code, 200, login.data)
        api.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
        perfil = api.get("/api/v1/auth/yo")
        self.assertEqual(perfil.data["telefono"], "84362244")
        self.assertEqual(api.post("/api/v1/auth/logout", {"refresh": login.data["refresh"]}).status_code, 204)
        api.credentials()
        self.assertEqual(api.post("/api/v1/auth/refresh", {"refresh": login.data["refresh"]}).status_code, 401)
