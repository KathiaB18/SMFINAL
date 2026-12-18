"""Páginas de error genéricas en español (sin detalles internos).

Sesión C: 400 por CSRF, 413 por cuerpo demasiado grande y 429 por límite excedido.
La sesión D amplía este módulo con 403, 404, 405 y 500.
"""
from flask import Flask, render_template
from flask_wtf.csrf import CSRFError

MENSAJES = {
    # T-09 / H-04: no se dice si el token faltaba, expiró o no coincidía.
    400: ("Solicitud no válida", "La solicitud no se pudo procesar. Recarga la página e inténtalo de nuevo."),
    # T-21: cuerpo por encima de MAX_CONTENT_LENGTH.
    413: ("Solicitud demasiado grande", "Los datos enviados superan el tamaño permitido."),
    # T-01 / T-21: límite de Flask-Limiter excedido; no se revela el límite exacto.
    429: ("Demasiadas solicitudes", "Hiciste demasiadas solicitudes en poco tiempo. Espera un momento e inténtalo de nuevo."),
}


def pagina_error(codigo: int):
    titulo, mensaje = MENSAJES[codigo]
    return render_template("error.html", titulo=titulo, mensaje=mensaje), codigo


def registrar_errores(app: Flask) -> None:
    @app.errorhandler(CSRFError)
    def error_csrf(_error):
        # T-09 / H-04: nunca se muestra error.description ("The CSRF token is missing.").
        return pagina_error(400)

    @app.errorhandler(413)
    def error_413(_error):
        return pagina_error(413)

    @app.errorhandler(429)
    def error_429(_error):
        return pagina_error(429)
