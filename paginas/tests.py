from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase
from django.urls import reverse


class PruebasPaginaInicio(SimpleTestCase):
    def test_url_existe_en_ubicacion_correcta(self):
        respuesta = self.client.get("/")
        self.assertEqual(respuesta.status_code, 200)

    def test_vista_inicio(self):
        respuesta = self.client.get(reverse("inicio"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertTemplateUsed(respuesta, "inicio.html")
        self.assertContains(respuesta, "Periódico")

    def test_sin_sesion_muestra_enlaces(self):
        respuesta = self.client.get(reverse("inicio"))
        self.assertContains(respuesta, reverse("login"))
        self.assertContains(respuesta, reverse("registro"))
        self.assertNotContains(respuesta, "Cerrar sesión")


class PruebasSaludo(TestCase):
    def crear(self, **datos):
        return get_user_model().objects.create_user(
            username="maria",
            email="maria@ejemplo.mx",
            password="Clave-segura-2026",
            **datos
        )

    def test_saludo_con_edad(self):
        self.client.force_login(self.crear(edad=20))
        respuesta = self.client.get(reverse("inicio"))
        self.assertContains(respuesta, "Hola, maria (20 años).")
        self.assertContains(respuesta, "Cerrar sesión")

    def test_saludo_con_un_ano(self):
        self.client.force_login(self.crear(edad=1))
        respuesta = self.client.get(reverse("inicio"))
        self.assertContains(respuesta, "Hola, maria (1 año).")

    def test_saludo_sin_edad(self):
        self.client.force_login(self.crear())
        respuesta = self.client.get(reverse("inicio"))
        self.assertContains(respuesta, "Hola, maria.")
        self.assertNotContains(respuesta, "años")
