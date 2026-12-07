from django.contrib.auth import get_user_model
from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from django.utils import timezone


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
            **datos,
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


class PruebasBootstrap(SimpleTestCase):
    def test_carga_bootstrap_desde_cdn(self):
        respuesta = self.client.get(reverse("inicio"))
        self.assertContains(respuesta, "bootstrap@5.3.8/dist/css/bootstrap.min.css")
        self.assertContains(
            respuesta, "bootstrap@5.3.8/dist/js/bootstrap.bundle.min.js"
        )
        self.assertContains(respuesta, 'integrity="sha384-', count=2)

    def test_adaptable_a_celulares(self):
        respuesta = self.client.get(reverse("inicio"))
        self.assertContains(
            respuesta,
            '<meta name="viewport" content="width=device-width, initial-scale=1">',
        )
        self.assertContains(respuesta, "navbar-expand-md")
        self.assertContains(respuesta, 'data-bs-toggle="collapse"')

    def test_botones_de_inicio_sin_sesion(self):
        respuesta = self.client.get(reverse("inicio"))
        self.assertContains(respuesta, "Noticias escritas por nuestra comunidad.")
        self.assertContains(respuesta, "btn btn-primary btn-lg")
        self.assertContains(respuesta, "btn btn-outline-secondary btn-lg")

    def test_pie_de_pagina(self):
        respuesta = self.client.get(reverse("inicio"))
        self.assertContains(respuesta, "<footer")
        self.assertContains(respuesta, str(timezone.localdate().year))
        self.assertContains(respuesta, "Edwin Emiliano Guerrero Contreras")


class PruebasMenuConSesion(TestCase):
    def crear(self, **datos):
        usuario = get_user_model().objects.create_user(
            username="maria", password="Clave-segura-2026", **datos
        )
        self.client.force_login(usuario)

    def test_menu_con_sesion(self):
        self.crear(edad=20)
        respuesta = self.client.get(reverse("inicio"))
        self.assertContains(respuesta, "dropdown-toggle")
        self.assertContains(respuesta, "Cerrar sesión")
        self.assertNotContains(respuesta, f'href="{reverse("registro")}"')
        self.assertNotContains(respuesta, "Noticias escritas")

    def test_insignia_con_la_edad(self):
        self.crear(edad=20)
        respuesta = self.client.get(reverse("inicio"))
        self.assertContains(respuesta, 'badge text-bg-secondary">20</span>')

    def test_sin_edad_no_hay_insignia(self):
        self.crear()
        respuesta = self.client.get(reverse("inicio"))
        self.assertNotContains(respuesta, "badge")
