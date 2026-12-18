"""Extensiones de Flask, creadas sin app y enlazadas en create_app()."""
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_login import LoginManager
from flask_sqlalchemy import SQLAlchemy
from flask_wtf.csrf import CSRFProtect

# T-07: solo ORM (SQLAlchemy), consultas con parámetros ligados.
db = SQLAlchemy()

login_manager = LoginManager()
# T-03: "strong" invalida la sesión si cambian la IP o el agente de usuario del cliente.
login_manager.session_protection = "strong"
login_manager.login_view = "auth.login"
login_manager.login_message = "Inicia sesión para continuar."

# T-09 / H-04: CSRF activado globalmente para todos los formularios POST.
csrf = CSRFProtect()

# T-01 / T-28 / H-03: límite de intentos por IP.
# Se usa almacenamiento en memoria ("memory://"): cada proceso tiene su propio contador, así que
# gunicorn DEBE arrancar con 1 worker (--workers 1) para que el límite real sea 5 por minuto
# y no 5 × número de workers. Si se escala a varios workers, usar Redis como almacenamiento.
# Pendiente para el check 6: detrás del proxy de Render, get_remote_address verá la IP del
# proxy; hará falta ProxyFix (x_for=1) para limitar por la IP real del cliente.
limiter = Limiter(get_remote_address, storage_uri="memory://")
