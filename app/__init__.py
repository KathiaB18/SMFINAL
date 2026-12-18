"""Fábrica de la aplicación PH Reportes."""
from flask import Flask

from .config import cargar_configuracion
from .extensions import csrf, db, limiter, login_manager


def create_app(overrides: dict | None = None) -> Flask:
    app = Flask(__name__)

    # T-04 / H-06: la configuración sale solo de variables de entorno;
    # cargar_configuracion() lanza RuntimeError si falta SECRET_KEY o DATABASE_URL.
    app.config.update(cargar_configuracion())
    if overrides:
        app.config.update(overrides)  # solo lo usan las pruebas

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)  # T-09 / H-04: CSRF global
    limiter.init_app(app)

    from . import models  # noqa: F401  (registra los modelos antes de crear las tablas)
    from .auth import bp as auth_bp
    from .cli import registrar_cli

    app.register_blueprint(auth_bp)
    registrar_cli(app)

    with app.app_context():
        # Crea las tablas si no existen (sin migraciones en esta etapa del proyecto).
        db.create_all()

    return app
