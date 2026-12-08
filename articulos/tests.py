from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import Articulo, Comentario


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


class PruebasComentarios(TestCase):
    @classmethod
    def setUpTestData(cls):
        Usuario = get_user_model()
        cls.autora = Usuario.objects.create_user(
            username="autora", email="autora@ejemplo.mx", password="Clave-segura-2026"
        )
        cls.lector = Usuario.objects.create_user(
            username="lector", email="lector@ejemplo.mx", password="Clave-segura-2026"
        )
        cls.articulo = Articulo.objects.create(
            titulo="Un buen título", cuerpo="Texto del artículo.", autor=cls.autora
        )
        cls.comentario = Comentario.objects.create(
            articulo=cls.articulo, comentario="Muy interesante.", autor=cls.lector
        )
        cls.url_comentar = reverse("articulo_comentar", args=[cls.articulo.pk])

    def test_modelo(self):
        self.assertEqual(str(self.comentario), "Muy interesante.")
        self.assertEqual(self.articulo.comentarios.count(), 1)

    def test_detalle_muestra_comentarios(self):
        respuesta = self.client.get(self.articulo.get_absolute_url())
        self.assertContains(respuesta, "Comentarios (1)")
        self.assertContains(respuesta, "Muy interesante.")
        self.assertContains(respuesta, "Inicia sesión")

    def test_comentar_requiere_sesion(self):
        respuesta = self.client.post(self.url_comentar, {"comentario": "Hola."})
        self.assertRedirects(respuesta, f"{reverse('login')}?next={self.url_comentar}")
        self.assertEqual(Comentario.objects.count(), 1)

    def test_comentar(self):
        self.client.force_login(self.autora)
        respuesta = self.client.post(self.url_comentar, {"comentario": "¡Gracias!"})
        self.assertRedirects(respuesta, self.articulo.get_absolute_url())
        nuevo = Comentario.objects.get(comentario="¡Gracias!")
        self.assertEqual(nuevo.autor, self.autora)
        self.assertEqual(nuevo.articulo, self.articulo)

    def test_comentario_vacio(self):
        self.client.force_login(self.autora)
        respuesta = self.client.post(self.url_comentar, {"comentario": ""})
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Este campo es obligatorio")
        self.assertEqual(Comentario.objects.count(), 1)

    def test_comentar_solo_por_post(self):
        self.client.force_login(self.autora)
        respuesta = self.client.get(self.url_comentar)
        self.assertEqual(respuesta.status_code, 405)

    def test_comentar_articulo_inexistente(self):
        self.client.force_login(self.autora)
        url = reverse("articulo_comentar", args=[9999])
        respuesta = self.client.post(url, {"comentario": "Hola."})
        self.assertEqual(respuesta.status_code, 404)

    def test_html_en_comentario_se_escapa(self):
        self.client.force_login(self.autora)
        self.client.post(self.url_comentar, {"comentario": "<b>hola</b>"})
        respuesta = self.client.get(self.articulo.get_absolute_url())
        self.assertContains(respuesta, "&lt;b&gt;hola&lt;/b&gt;")
        self.assertNotContains(respuesta, "<b>hola</b>")


class PruebasContadorDeComentarios(TestCase):
    @classmethod
    def setUpTestData(cls):
        Usuario = get_user_model()
        cls.autora = Usuario.objects.create_user(
            username="autora", email="autora@ejemplo.mx", password="Clave-segura-2026"
        )
        cls.con_tres = Articulo.objects.create(
            titulo="Con tres", cuerpo="a", autor=cls.autora
        )
        cls.con_uno = Articulo.objects.create(
            titulo="Con uno", cuerpo="a", autor=cls.autora
        )
        cls.sin_comentarios = Articulo.objects.create(
            titulo="Sin comentarios", cuerpo="a", autor=cls.autora
        )
        for texto in ["Uno", "Dos", "Tres"]:
            Comentario.objects.create(
                articulo=cls.con_tres, comentario=texto, autor=cls.autora
            )
        Comentario.objects.create(
            articulo=cls.con_uno, comentario="Único", autor=cls.autora
        )

    def test_lista_muestra_el_total_de_cada_articulo(self):
        respuesta = self.client.get(reverse("articulo_lista"))
        self.assertContains(respuesta, "3 comentarios")
        self.assertContains(respuesta, "0 comentarios")

    def test_lista_usa_singular_con_un_comentario(self):
        respuesta = self.client.get(reverse("articulo_lista"))
        self.assertRegex(respuesta.content.decode(), r"1 comentario(?!s)")
        self.assertNotContains(respuesta, "1 comentarios")

    def test_lista_cuenta_con_una_sola_consulta(self):
        with self.assertNumQueries(1):
            self.client.get(reverse("articulo_lista"))


class PruebasEliminarComentario(TestCase):
    @classmethod
    def setUpTestData(cls):
        Usuario = get_user_model()
        cls.autora = Usuario.objects.create_user(
            username="autora", email="autora@ejemplo.mx", password="Clave-segura-2026"
        )
        cls.lector = Usuario.objects.create_user(
            username="lector", email="lector@ejemplo.mx", password="Clave-segura-2026"
        )
        cls.otro = Usuario.objects.create_user(
            username="otro", email="otro@ejemplo.mx", password="Clave-segura-2026"
        )
        cls.articulo = Articulo.objects.create(
            titulo="Un buen título", cuerpo="Texto del artículo.", autor=cls.autora
        )
        cls.comentario = Comentario.objects.create(
            articulo=cls.articulo, comentario="Muy interesante.", autor=cls.lector
        )
        cls.url = reverse("comentario_eliminar", args=[cls.comentario.pk])

    def test_autor_del_comentario_puede_eliminarlo(self):
        self.client.force_login(self.lector)
        respuesta = self.client.post(self.url)
        self.assertRedirects(respuesta, self.articulo.get_absolute_url())
        self.assertFalse(Comentario.objects.filter(pk=self.comentario.pk).exists())

    def test_otro_usuario_no_puede_eliminarlo(self):
        self.client.force_login(self.otro)
        respuesta = self.client.post(self.url)
        self.assertEqual(respuesta.status_code, 403)
        self.assertTrue(Comentario.objects.filter(pk=self.comentario.pk).exists())

    def test_autor_del_articulo_tampoco_puede_eliminar_comentarios_ajenos(self):
        self.client.force_login(self.autora)
        respuesta = self.client.post(self.url)
        self.assertEqual(respuesta.status_code, 403)
        self.assertTrue(Comentario.objects.filter(pk=self.comentario.pk).exists())

    def test_eliminar_sin_sesion_redirige_al_login(self):
        respuesta = self.client.post(self.url)
        self.assertRedirects(respuesta, f"{reverse('login')}?next={self.url}")
        self.assertTrue(Comentario.objects.filter(pk=self.comentario.pk).exists())

    def test_pagina_de_confirmacion_para_el_autor(self):
        self.client.force_login(self.lector)
        respuesta = self.client.get(self.url)
        self.assertEqual(respuesta.status_code, 200)
        self.assertTemplateUsed(respuesta, "articulos/comentario_eliminar.html")
        self.assertContains(respuesta, "Muy interesante.")

    def test_pagina_403_propia_para_otro_usuario(self):
        self.client.force_login(self.otro)
        respuesta = self.client.get(self.url)
        self.assertTemplateUsed(respuesta, "403.html")

    def test_enlace_eliminar_solo_para_el_autor_del_comentario(self):
        detalle = self.articulo.get_absolute_url()
        self.client.force_login(self.lector)
        self.assertContains(self.client.get(detalle), self.url)
        self.client.force_login(self.otro)
        self.assertNotContains(self.client.get(detalle), self.url)
        self.client.logout()
        self.assertNotContains(self.client.get(detalle), self.url)

    def test_al_eliminar_el_articulo_se_eliminan_sus_comentarios(self):
        self.articulo.delete()
        self.assertEqual(Comentario.objects.count(), 0)
