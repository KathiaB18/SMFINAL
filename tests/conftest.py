"""Fixtures de pytest: app con SQLite en memoria y usuarios ficticios (@example.com).

Ninguna contraseña ni SECRET_KEY se escribe en el repositorio: se generan al vuelo.
"""
import re
import secrets

import pytest

from app import create_app
from app.extensions import db, limiter
from app.models import Usuario
from app.seguridad import hash_password

CORREO_RESIDENTE = "residente1@example.com"


def _contrasena_aleatoria() -> str:
    return secrets.token_urlsafe(18)  # 24 caracteres, cumple el mínimo de 12


@pytest.fixture
def entorno(monkeypatch):
    """Variables de entorno de prueba (como en desarrollo local: http, sin Secure)."""
    monkeypatch.setenv("SECRET_KEY", secrets.token_hex(32))
    monkeypatch.setenv("DATABASE_URL", "sqlite:///:memory:")
    monkeypatch.setenv("SESSION_COOKIE_SECURE", "false")
    monkeypatch.delenv("FLASK_DEBUG", raising=False)
    return monkeypatch


def _crear_app(overrides=None):
    app = create_app({"TESTING": True, **(overrides or {})})
    with app.app_context():
        limiter.reset()  # el contador en memoria no debe arrastrarse entre pruebas
    return app


@pytest.fixture
def app(entorno):
    app = _crear_app()
    yield app
    with app.app_context():
        db.session.remove()
        db.drop_all()


@pytest.fixture
def app_sin_limite(entorno):
    """Desactiva solo el límite por IP para probar aislado el bloqueo por cuenta (T-01/T-23)."""
    app = _crear_app({"RATELIMIT_ENABLED": False})
    yield app
    with app.app_context():
        db.session.remove()
        db.drop_all()


def crear_usuario(app, correo=CORREO_RESIDENTE, rol="residente", activo=True):
    contrasena = _contrasena_aleatoria()
    with app.app_context():
        usuario = Usuario(
            correo=correo,
            nombre="Ana Prueba",
            apartamento="4B",
            rol=rol,
            activo=activo,
            password_hash=hash_password(contrasena),
        )
        db.session.add(usuario)
        db.session.commit()
    return correo, contrasena


@pytest.fixture
def residente(app):
    return crear_usuario(app)


def token_csrf(html: str) -> str:
    coincidencia = re.search(r'name="csrf_token" type="hidden" value="([^"]+)"', html)
    assert coincidencia, "No se encontró el token CSRF en el formulario"
    return coincidencia.group(1)


def iniciar_sesion(client, correo, contrasena, follow_redirects=False):
    html = client.get("/login").get_data(as_text=True)
    return client.post(
        "/login",
        data={"correo": correo, "contrasena": contrasena, "csrf_token": token_csrf(html)},
        follow_redirects=follow_redirects,
    )
