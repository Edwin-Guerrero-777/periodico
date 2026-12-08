from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Articulo


class PruebasArticulos(TestCase):
    @classmethod
    def setUpTestData(cls):
        Usuario = get_user_model()
        cls.autora = Usuario.objects.create_user(
            username="autora", email="autora@ejemplo.mx", password="Clave-segura-2026"
        )
        cls.otro = Usuario.objects.create_user(
            username="otro", email="otro@ejemplo.mx", password="Clave-segura-2026"
        )
        cls.articulo = Articulo.objects.create(
            titulo="Un buen título", cuerpo="Texto del artículo.", autor=cls.autora
        )

    def test_modelo(self):
        self.assertEqual(str(self.articulo), "Un buen título")
        self.assertEqual(
            self.articulo.get_absolute_url(), f"/articulos/{self.articulo.pk}/"
        )

    def test_lista_publica(self):
        respuesta = self.client.get(reverse("articulo_lista"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertTemplateUsed(respuesta, "articulos/lista.html")
        self.assertContains(respuesta, "Un buen título")

    def test_detalle_publico(self):
        respuesta = self.client.get(self.articulo.get_absolute_url())
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Texto del artículo.")
        self.assertNotContains(respuesta, "Editar")

    def test_crear_requiere_sesion(self):
        respuesta = self.client.get(reverse("articulo_nuevo"))
        self.assertRedirects(
            respuesta, f"{reverse('login')}?next={reverse('articulo_nuevo')}"
        )

    def test_crear_asigna_autor(self):
        self.client.force_login(self.otro)
        respuesta = self.client.post(
            reverse("articulo_nuevo"), {"titulo": "Nuevo", "cuerpo": "Hola."}
        )
        nuevo = Articulo.objects.get(titulo="Nuevo")
        self.assertRedirects(respuesta, nuevo.get_absolute_url())
        self.assertEqual(nuevo.autor, self.otro)

    def test_autor_puede_editar(self):
        self.client.force_login(self.autora)
        respuesta = self.client.post(
            reverse("articulo_editar", args=[self.articulo.pk]),
            {"titulo": "Título corregido", "cuerpo": "Texto del artículo."},
        )
        self.assertRedirects(respuesta, self.articulo.get_absolute_url())
        self.articulo.refresh_from_db()
        self.assertEqual(self.articulo.titulo, "Título corregido")

    def test_otro_usuario_no_puede_editar(self):
        self.client.force_login(self.otro)
        respuesta = self.client.get(reverse("articulo_editar", args=[self.articulo.pk]))
        self.assertEqual(respuesta.status_code, 403)

    def test_otro_usuario_no_puede_eliminar(self):
        self.client.force_login(self.otro)
        respuesta = self.client.post(
            reverse("articulo_eliminar", args=[self.articulo.pk])
        )
        self.assertEqual(respuesta.status_code, 403)
        self.assertTrue(Articulo.objects.filter(pk=self.articulo.pk).exists())

    def test_autor_puede_eliminar(self):
        self.client.force_login(self.autora)
        respuesta = self.client.post(
            reverse("articulo_eliminar", args=[self.articulo.pk])
        )
        self.assertRedirects(respuesta, reverse("articulo_lista"))
        self.assertFalse(Articulo.objects.filter(pk=self.articulo.pk).exists())

    def test_pagina_403_propia(self):
        self.client.force_login(self.otro)
        respuesta = self.client.get(reverse("articulo_editar", args=[self.articulo.pk]))
        self.assertTemplateUsed(respuesta, "403.html")
        self.assertContains(respuesta, "Acceso denegado", status_code=403)

    def test_editar_sin_sesion_redirige_al_login(self):
        url = reverse("articulo_editar", args=[self.articulo.pk])
        respuesta = self.client.get(url)
        self.assertRedirects(respuesta, f"{reverse('login')}?next={url}")

    def test_botones_solo_para_el_autor(self):
        self.client.force_login(self.autora)
        respuesta = self.client.get(self.articulo.get_absolute_url())
        self.assertContains(
            respuesta, reverse("articulo_editar", args=[self.articulo.pk])
        )
        self.client.force_login(self.otro)
        respuesta = self.client.get(self.articulo.get_absolute_url())
        self.assertNotContains(
            respuesta, reverse("articulo_editar", args=[self.articulo.pk])
        )


class PruebasMisArticulos(TestCase):
    @classmethod
    def setUpTestData(cls):
        Usuario = get_user_model()
        cls.ana = Usuario.objects.create_user(
            username="ana", email="ana@ejemplo.mx", password="Clave-segura-2026"
        )
        cls.beto = Usuario.objects.create_user(
            username="beto", email="beto@ejemplo.mx", password="Clave-segura-2026"
        )
        Articulo.objects.create(titulo="De Ana uno", cuerpo="a", autor=cls.ana)
        Articulo.objects.create(titulo="De Ana dos", cuerpo="a", autor=cls.ana)
        Articulo.objects.create(titulo="De Beto", cuerpo="b", autor=cls.beto)

    def test_mios_requiere_sesion(self):
        respuesta = self.client.get(reverse("articulo_mios"))
        self.assertRedirects(
            respuesta, f"{reverse('login')}?next={reverse('articulo_mios')}"
        )

    def test_mios_solo_muestra_los_propios(self):
        self.client.force_login(self.ana)
        respuesta = self.client.get(reverse("articulo_mios"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertTemplateUsed(respuesta, "articulos/mios.html")
        self.assertContains(respuesta, "De Ana uno")
        self.assertContains(respuesta, "De Ana dos")
        self.assertNotContains(respuesta, "De Beto")

    def test_mios_sin_articulos(self):
        nuevo = get_user_model().objects.create_user(
            username="nuevo", email="nuevo@ejemplo.mx", password="Clave-segura-2026"
        )
        self.client.force_login(nuevo)
        respuesta = self.client.get(reverse("articulo_mios"))
        self.assertContains(respuesta, "Todavía no has escrito artículos")

    def test_enlace_en_el_menu_solo_con_sesion(self):
        url = reverse("articulo_mios")
        self.assertNotContains(self.client.get(reverse("inicio")), url)
        self.client.force_login(self.ana)
        self.assertContains(self.client.get(reverse("inicio")), url)

    def test_inicio_tiene_boton_para_leer(self):
        respuesta = self.client.get(reverse("inicio"))
        self.assertContains(respuesta, "Leer los artículos")
        self.assertContains(respuesta, reverse("articulo_lista"))
