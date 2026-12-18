"""Formularios Flask-WTF de reportes y administración.

Todos heredan de FlaskForm, así que llevan y validan el token CSRF (T-09 / H-04).
Ningún formulario de residente declara usuario_id, estado, solución ni rol (T-06 / T-25):
aunque el navegador los envíe, WTForms los ignora porque no son campos del formulario.
"""
from flask_wtf import FlaskForm
from wtforms import (
    EmailField,
    PasswordField,
    SelectField,
    StringField,
    SubmitField,
    TextAreaField,
)
from wtforms.fields.choices import SelectChoice
from wtforms.validators import DataRequired, EqualTo, Length, Optional, Regexp

from .models import CATEGORIAS, ROLES

ETIQUETAS_CATEGORIA = {
    "plomeria": "Plomería",
    "electricidad": "Electricidad",
    "ruido": "Ruido",
    "areas_comunes": "Áreas comunes",
    "seguridad": "Seguridad",
    "otro": "Otro",
}
ETIQUETAS_ESTADO = {"abierto": "Abierto", "en_proceso": "En proceso", "cerrado": "Cerrado"}


def _recortar(valor):
    return valor.strip() if isinstance(valor, str) else valor


class ReporteForm(FlaskForm):
    # T-08 / T-21: longitudes máximas iguales a las columnas del modelo.
    titulo = StringField("Título", filters=[_recortar], validators=[DataRequired(), Length(5, 120)])
    # T-07: SelectField rechaza cualquier valor fuera de la lista cerrada.
    categoria = SelectField(
        "Categoría",
        choices=[SelectChoice(c, ETIQUETAS_CATEGORIA[c]) for c in CATEGORIAS],
        validators=[DataRequired()],
    )
    descripcion = TextAreaField(
        "Descripción", filters=[_recortar], validators=[DataRequired(), Length(10, 2000)]
    )
    enviar = SubmitField("Crear reporte")


class ComentarioForm(FlaskForm):
    texto = TextAreaField(
        "Comentario", filters=[_recortar], validators=[DataRequired(), Length(1, 1000)]
    )
    enviar = SubmitField("Comentar")


class CambioEstadoForm(FlaskForm):
    # T-05: solo los estados de destino posibles; la transición se valida en el servidor
    # contra TRANSICIONES (models.py). "abierto" no es un destino válido nunca.
    estado = SelectField(
        "Nuevo estado",
        choices=[SelectChoice("en_proceso", "En proceso"), SelectChoice("cerrado", "Cerrado")],
        validators=[DataRequired()],
    )
    # Obligatoria solo al cerrar: se comprueba en la ruta.
    solucion = TextAreaField(
        "Solución (obligatoria al cerrar)",
        filters=[_recortar],
        validators=[Optional(), Length(max=2000)],
    )
    enviar = SubmitField("Cambiar estado")


class UsuarioForm(FlaskForm):
    # Formato básico con Regexp (el validador Email de WTForms exige un paquete extra).
    correo = EmailField(
        "Correo",
        filters=[_recortar],
        validators=[
            DataRequired(),
            Length(max=254),
            Regexp(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", message="Correo no válido."),
        ],
    )
    nombre = StringField("Nombre", filters=[_recortar], validators=[DataRequired(), Length(max=100)])
    apartamento = StringField(
        "Apartamento", filters=[_recortar], validators=[DataRequired(), Length(max=20)]
    )
    telefono = StringField(
        "Teléfono (opcional)", filters=[_recortar], validators=[Optional(), Length(max=30)]
    )
    # T-25: el rol solo se asigna al crear y se valida contra la lista blanca ROLES.
    rol = SelectField("Rol", choices=[SelectChoice(r, r) for r in ROLES], validators=[DataRequired()])
    # T-01: el mínimo de 12 caracteres lo aplica hash_password(); aquí solo el máximo.
    contrasena = PasswordField("Contraseña", validators=[DataRequired(), Length(max=128)])
    confirmacion = PasswordField(
        "Repite la contraseña",
        validators=[DataRequired(), EqualTo("contrasena", message="Las contraseñas no coinciden.")],
    )
    enviar = SubmitField("Crear usuario")


class AccionForm(FlaskForm):
    """Formulario vacío: solo aporta el token CSRF a acciones POST (desactivar usuario)."""

    enviar = SubmitField("Desactivar")
