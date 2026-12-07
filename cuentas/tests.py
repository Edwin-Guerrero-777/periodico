from django.contrib.auth import get_user_model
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
