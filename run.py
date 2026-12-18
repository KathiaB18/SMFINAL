"""Punto de entrada.

Local:      flask --app run run        (lee el .env gracias a python-dotenv; el .env no se sube)
Producción: gunicorn --workers 1 --timeout 30 --bind 0.0.0.0:$PORT run:app

T-28: 1 solo worker porque Flask-Limiter guarda los contadores en memoria por proceso.
T-29: en producción nunca se usa "flask run" ni FLASK_DEBUG=1 (depurador de Werkzeug).
"""
from app import create_app

app = create_app()
