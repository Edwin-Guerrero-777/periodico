import re

from django.conf import settings
from django.contrib.auth import get_user_model
from django.core import mail
from django.test import TestCase
from django.urls import reverse


class PruebasUsuarioPersonalizado(TestCase):
    def test_crear_usuario(self):
        Usuario = get_user_model()
        usuario = Usuario.objects.create_user(
            username="ana",
            email="ana@ejemplo.mx",
            password="Clave-segura-2026",
            edad=20,
        )
        self.assertEqual(usuario.username, "ana")
        self.assertEqual(usuario.email, "ana@ejemplo.mx")
        self.assertEqual(usuario.edad, 20)
        self.assertTrue(usuario.is_active)
        self.assertFalse(usuario.is_staff)
        self.assertFalse(usuario.is_superuser)

    def test_crear_usuario_sin_edad(self):
        usuario = get_user_model().objects.create_user(
            username="beto", email="beto@ejemplo.mx", password="Clave-segura-2026"
        )
        self.assertIsNone(usuario.edad)

    def test_crear_superusuario(self):
        Usuario = get_user_model()
        admin = Usuario.objects.create_superuser(
            username="jefa", email="jefa@ejemplo.mx", password="Clave-segura-2026"
        )
        self.assertEqual(admin.username, "jefa")
        self.assertEqual(admin.email, "jefa@ejemplo.mx")
        self.assertIsNone(admin.edad)
        self.assertTrue(admin.is_active)
        self.assertTrue(admin.is_staff)
        self.assertTrue(admin.is_superuser)


class PruebasRegistro(TestCase):
    def test_url_existe_en_ubicacion_correcta(self):
        respuesta = self.client.get("/cuentas/registro/")
        self.assertEqual(respuesta.status_code, 200)

    def test_vista_registro(self):
        respuesta = self.client.get(reverse("registro"))
        self.assertEqual(respuesta.status_code, 200)
        self.assertTemplateUsed(respuesta, "registration/registro.html")

    def test_formulario_registro(self):
        respuesta = self.client.post(
            reverse("registro"),
            {
                "username": "lectora",
                "email": "lectora@ejemplo.mx",
                "edad": "19",
                "password1": "Clave-segura-2026",
                "password2": "Clave-segura-2026",
            },
        )
        self.assertRedirects(respuesta, reverse("login"))
        usuario = get_user_model().objects.get(username="lectora")
        self.assertEqual(usuario.email, "lectora@ejemplo.mx")
        self.assertEqual(usuario.edad, 19)

    def test_registro_con_contrasenas_distintas(self):
        respuesta = self.client.post(
            reverse("registro"),
            {
                "username": "lectora",
                "email": "lectora@ejemplo.mx",
                "edad": "19",
                "password1": "Clave-segura-2026",
                "password2": "Otra-clave-2026",
            },
        )
        self.assertEqual(respuesta.status_code, 200)
        self.assertFalse(get_user_model().objects.exists())

    def test_enlaces_entre_registro_y_login(self):
        registro = self.client.get(reverse("registro"))
        self.assertContains(registro, f'href="{reverse("login")}"')
        acceso = self.client.get(reverse("login"))
        self.assertContains(acceso, f'href="{reverse("registro")}"')


class PruebasSesion(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.usuario = get_user_model().objects.create_user(
            username="ana", email="ana@ejemplo.mx", password="Clave-segura-2026"
        )

    def test_login_lleva_al_inicio(self):
        respuesta = self.client.post(
            reverse("login"), {"username": "ana", "password": "Clave-segura-2026"}
        )
        self.assertRedirects(respuesta, reverse("inicio"))
        self.assertEqual(self.client.session["_auth_user_id"], str(self.usuario.pk))

    def test_logout_por_post(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.post(reverse("logout"))
        self.assertRedirects(respuesta, reverse("inicio"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_logout_por_get_no_permitido(self):
        self.client.force_login(self.usuario)
        self.assertEqual(self.client.get(reverse("logout")).status_code, 405)


class PruebasFormulariosCrispy(TestCase):
    def test_registro_con_bootstrap(self):
        respuesta = self.client.get(reverse("registro"))
        self.assertContains(respuesta, "bootstrap.min.css")
        self.assertContains(respuesta, "form-control")
        self.assertContains(respuesta, 'name="edad"')

    def test_login_con_bootstrap(self):
        respuesta = self.client.get(reverse("login"))
        self.assertContains(respuesta, "bootstrap.min.css")
        self.assertContains(respuesta, "form-control")

    def test_errores_del_registro_se_muestran(self):
        respuesta = self.client.post(reverse("registro"), {"username": ""})
        self.assertContains(respuesta, "is-invalid")


class PruebasContrasena(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.usuario = get_user_model().objects.create_user(
            username="ana", email="ana@ejemplo.mx", password="Clave-segura-2026"
        )

    def enlace_del_correo(self):
        self.client.post(reverse("password_reset"), {"email": "ana@ejemplo.mx"})
        self.assertEqual(len(mail.outbox), 1)
        return re.search(r"https?://\S+/cuentas/reset/\S+/", mail.outbox[0].body).group(
            0
        )

    def test_cambio_requiere_sesion(self):
        respuesta = self.client.get(reverse("password_change"))
        self.assertRedirects(
            respuesta, f"{reverse('login')}?next={reverse('password_change')}"
        )

    def test_cambio_de_contrasena(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.post(
            reverse("password_change"),
            {
                "old_password": "Clave-segura-2026",
                "new_password1": "Otra-clave-2026",
                "new_password2": "Otra-clave-2026",
            },
        )
        self.assertRedirects(respuesta, reverse("password_change_done"))
        self.usuario.refresh_from_db()
        self.assertTrue(self.usuario.check_password("Otra-clave-2026"))

    def test_cambio_con_contrasena_actual_incorrecta(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.post(
            reverse("password_change"),
            {
                "old_password": "no-es-esta",
                "new_password1": "Otra-clave-2026",
                "new_password2": "Otra-clave-2026",
            },
        )
        self.assertEqual(respuesta.status_code, 200)
        self.usuario.refresh_from_db()
        self.assertTrue(self.usuario.check_password("Clave-segura-2026"))

    def test_pagina_de_cambio_tiene_boton_cancelar(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.get(reverse("password_change"))
        self.assertContains(respuesta, "Cancelar")
        self.assertContains(respuesta, "btn btn-outline-secondary")

    def test_menu_ofrece_cambiar_contrasena(self):
        self.client.force_login(self.usuario)
        respuesta = self.client.get(reverse("inicio"))
        self.assertContains(respuesta, reverse("password_change"))
        self.assertContains(respuesta, "Cambiar contraseña")

    def test_login_ofrece_recuperar_contrasena(self):
        respuesta = self.client.get(reverse("login"))
        self.assertContains(respuesta, reverse("password_reset"))

    def test_reinicio_envia_correo(self):
        respuesta = self.client.post(
            reverse("password_reset"), {"email": "ana@ejemplo.mx"}
        )
        self.assertRedirects(respuesta, reverse("password_reset_done"))
        self.assertEqual(len(mail.outbox), 1)
        self.assertEqual(mail.outbox[0].to, ["ana@ejemplo.mx"])
        self.assertIn("/cuentas/reset/", mail.outbox[0].body)

    def test_reinicio_correo_desconocido(self):
        respuesta = self.client.post(
            reverse("password_reset"), {"email": "nadie@ejemplo.mx"}
        )
        self.assertRedirects(respuesta, reverse("password_reset_done"))
        self.assertEqual(len(mail.outbox), 0)

    def test_enlace_del_correo_abre_el_formulario(self):
        enlace = self.enlace_del_correo()
        respuesta = self.client.get(enlace, follow=True)
        self.assertEqual(respuesta.status_code, 200)
        self.assertContains(respuesta, "Escribe tu nueva contraseña")

    def test_reinicio_completo_con_el_enlace_del_correo(self):
        enlace = self.enlace_del_correo()
        formulario = self.client.get(enlace, follow=True)
        respuesta = self.client.post(
            formulario.request["PATH_INFO"],
            {"new_password1": "Nueva-clave-2026", "new_password2": "Nueva-clave-2026"},
        )
        self.assertRedirects(respuesta, reverse("password_reset_complete"))
        self.usuario.refresh_from_db()
        self.assertTrue(self.usuario.check_password("Nueva-clave-2026"))
        reutilizado = self.client.get(enlace, follow=True)
        self.assertContains(reutilizado, "Enlace no válido")

    def test_enlace_falso(self):
        respuesta = self.client.get("/cuentas/reset/NQ/enlace-falso/")
        self.assertContains(respuesta, "Enlace no válido")

    def test_los_enlaces_caducan_en_una_hora(self):
        self.assertEqual(settings.PASSWORD_RESET_TIMEOUT, 3600)

    def test_correo_personalizado(self):
        self.client.post(reverse("password_reset"), {"email": "ana@ejemplo.mx"})
        correo = mail.outbox[0]
        self.assertEqual(correo.subject, "Recupera tu contraseña del Periódico")
        self.assertIn("Hola, ana:", correo.body)
        self.assertEqual(correo.from_email, settings.DEFAULT_FROM_EMAIL)

    def test_correo_indica_cuando_caduca_el_enlace(self):
        self.client.post(reverse("password_reset"), {"email": "ana@ejemplo.mx"})
        self.assertIn("caduca en una hora", mail.outbox[0].body)

    def test_remitente_por_defecto(self):
        self.assertIn("Periódico", settings.DEFAULT_FROM_EMAIL)
        self.assertEqual(settings.EMAIL_TIMEOUT, 10)
