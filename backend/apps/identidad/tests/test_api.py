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


class PerfilTests(TestCase):
    def setUp(self):
        from apps.identidad.models import Usuario

        self.usuario = Usuario.objects.create_user(
            "perfil@example.org", "Clave-Perfil-519", nombre="Ana", apellido="Mora", telefono="88887777",
        )
        Usuario.objects.create_user("otra@example.org", "Clave-Otra-519", nombre="Eva", apellido="Ruiz", telefono="88886666")
        self.api = APIClient()
        self.api.force_authenticate(self.usuario)

    def test_yo_devuelve_los_datos_de_quien_inicio_sesion(self):
        respuesta = self.api.get("/api/v1/auth/yo")
        self.assertEqual(respuesta.status_code, 200)
        self.assertEqual(respuesta.data["correo"], "perfil@example.org")
        self.assertEqual(respuesta.data["nombre"], "Ana")
        self.assertIn("fecha_registro", respuesta.data)

    def test_actualizar_perfil_guarda_en_la_base(self):
        respuesta = self.api.patch("/api/v1/auth/yo", {"nombre": "Ana Lucía", "telefono": "84441122"})
        self.assertEqual(respuesta.status_code, 200, respuesta.data)
        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.nombre, "Ana Lucía")
        self.assertEqual(self.usuario.telefono, "84441122")
        self.assertEqual(self.usuario.apellido, "Mora")

    def test_telefono_invalido_no_modifica_nada(self):
        respuesta = self.api.patch("/api/v1/auth/yo", {"nombre": "Otro", "telefono": "123"})
        self.assertEqual(respuesta.status_code, 400)
        self.assertEqual(respuesta.data["error"]["codigo"], "validacion")
        self.assertIn("telefono", respuesta.data["error"]["detalles"])
        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.nombre, "Ana")

    def test_el_correo_no_se_cambia_por_esta_ruta(self):
        self.api.patch("/api/v1/auth/yo", {"correo": "otra@example.org"})
        self.usuario.refresh_from_db()
        self.assertEqual(self.usuario.correo, "perfil@example.org")

    def test_sin_sesion_responde_401(self):
        anonimo = APIClient()
        self.assertEqual(anonimo.get("/api/v1/auth/yo").status_code, 401)
        self.assertEqual(anonimo.patch("/api/v1/auth/yo", {"nombre": "X"}).status_code, 401)
