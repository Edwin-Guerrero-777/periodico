# Periódico

Proyecto de la unidad de Desarrollo Full Stack 2: un periódico hecho con Django.

Sitio publicado: https://periodico.22131373.fs2.jcarlos19.com

## Qué incluye

- Modelo de usuario personalizado con el campo edad.
- Registro, inicio y cierre de sesión, cambio y reinicio de contraseña por correo.
- Bootstrap y crispy-forms, con diseño para celular.
- Artículos: crear, editar y eliminar solo los propios, con página 403 propia.
- Comentarios en los artículos, contador en la lista y borrado del propio comentario.
- 78 pruebas automáticas.

## Cómo correrlo en local

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.ejemplo .env
python manage.py migrate
python manage.py runserver
```

## Pruebas

```bash
python manage.py collectstatic --noinput
python manage.py test
```

Las variables de entorno (clave secreta y credenciales de correo) van solo en `.env`, que no se sube al repositorio.
