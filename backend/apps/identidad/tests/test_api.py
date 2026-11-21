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

    def test_recuperacion_es_de_un_solo_uso(self):
        from django.core import mail
        from django.test import override_settings

        from apps.identidad.models import Usuario

        api = APIClient()
        correo = "restablecer@example.org"
        Usuario.objects.create_user(correo, "Clave-Inicial-702")
        with override_settings(EMAIL_BACKEND="django.core.mail.backends.locmem.EmailBackend"):
            self.assertEqual(api.post("/api/v1/auth/recuperar", {"correo": correo}).status_code, 202)
            token = mail.outbox[0].body.split(" es ", 1)[1].split(".", 1)[0]
        datos = {"token": token, "contrasena_nueva": "Clave-Renovada-340"}
        ruta = "/api/v1/auth/recuperar/confirmar"
        self.assertEqual(api.post(ruta, datos).status_code, 204)
        self.assertEqual(api.post(ruta, datos).status_code, 400)
        self.assertTrue(Usuario.objects.get(correo=correo).check_password(datos["contrasena_nueva"]))
