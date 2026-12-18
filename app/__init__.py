"""Fábrica de la aplicación PH Reportes."""
from flask import Flask, request
from flask_login import current_user

from .config import cargar_configuracion
from .extensions import csrf, db, limiter, login_manager

# Únicos endpoints accesibles sin sesión (añadir "health" cuando exista /health).
ENDPOINTS_PUBLICOS = frozenset({"auth.login", "static"})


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
    from .admin import bp as admin_bp
    from .auth import bp as auth_bp
    from .cli import registrar_cli
    from .errores import registrar_errores
    from .reportes import bp as reportes_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(reportes_bp)
    app.register_blueprint(admin_bp)
    registrar_cli(app)
    registrar_errores(app)  # 400 (CSRF), 413 y 429 con páginas genéricas

    @app.before_request
    def denegar_por_defecto():
        # T-05 / H-02: denegar por defecto. Toda ruta exige sesión salvo la lista explícita
        # de públicas; una ruta nueva queda protegida aunque se olvide @login_required.
        if request.endpoint in ENDPOINTS_PUBLICOS or current_user.is_authenticated:
            return None
        return login_manager.unauthorized()  # redirige a /login

    with app.app_context():
        # Crea las tablas si no existen (sin migraciones en esta etapa del proyecto).
        db.create_all()

    return app
