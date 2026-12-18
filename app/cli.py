"""Comando "flask crear-usuario": única forma de crear cuentas (no hay autorregistro)."""
import re

import click
from flask import Flask

from .extensions import db
from .formularios import PATRON_CORREO
from .models import ROLES, Usuario
from .seguridad import ContrasenaInvalida, LONGITUD_MINIMA, hash_password


@click.command("crear-usuario")
def crear_usuario():
    """Crea un usuario pidiendo los datos de forma interactiva.

    La contraseña se pide oculta y confirmada; NUNCA se acepta como argumento
    de línea de comandos ni se lee de archivos del repositorio.
    """
    correo = click.prompt("Correo").strip().lower()
    if len(correo) > 254 or not re.fullmatch(PATRON_CORREO, correo):  # T-07: mismo formato que la web
        raise click.ClickException("Correo no válido.")
    existe = db.session.scalar(
        db.select(Usuario).filter_by(correo=correo)  # T-07: ORM con parámetro ligado
    )
    if existe is not None:
        raise click.ClickException("Ya existe un usuario con ese correo.")

    nombre = click.prompt("Nombre").strip()
    apartamento = click.prompt("Apartamento").strip()
    telefono = click.prompt("Teléfono (opcional)", default="", show_default=False).strip()
    rol = click.prompt("Rol", type=click.Choice(ROLES), default="residente")

    # T-01: contraseña oculta, confirmada y de al menos 12 caracteres.
    contrasena = click.prompt(
        f"Contraseña (mínimo {LONGITUD_MINIMA} caracteres)",
        hide_input=True,
        confirmation_prompt="Repite la contraseña",
    )
    try:
        password_hash = hash_password(contrasena)
    except ContrasenaInvalida as error:
        raise click.ClickException(str(error)) from None

    usuario = Usuario(
        correo=correo,
        nombre=nombre,
        apartamento=apartamento,
        telefono=telefono or None,
        rol=rol,
        password_hash=password_hash,
    )
    db.session.add(usuario)
    db.session.commit()
    click.echo(f"Usuario creado con id {usuario.id} y rol {usuario.rol}.")


def registrar_cli(app: Flask) -> None:
    app.cli.add_command(crear_usuario)
