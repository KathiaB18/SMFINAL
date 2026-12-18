"""Filtros de lista blanca y paginación compartidos por las listas de reportes."""
from flask import request

from .extensions import db
from .models import CATEGORIAS, ESTADOS, Reporte

POR_PAGINA = 20  # T-22: las listas nunca cargan todo de una vez.


def filtros_validos() -> dict:
    """Lee ?estado= y ?categoria= y devuelve solo los valores de la lista blanca.

    T-07: un valor desconocido se ignora (no llega a la consulta).
    """
    filtros = {}
    estado = request.args.get("estado", "")
    categoria = request.args.get("categoria", "")
    if estado in ESTADOS:
        filtros["estado"] = estado
    if categoria in CATEGORIAS:
        filtros["categoria"] = categoria
    return filtros


def paginar_reportes(consulta, filtros: dict):
    """Aplica los filtros con filter_by (parámetros ligados del ORM) y pagina de 20 en 20."""
    consulta = consulta.filter_by(**filtros).order_by(Reporte.creado_en.desc(), Reporte.id.desc())
    pagina = request.args.get("page", 1, type=int)
    return db.paginate(
        consulta, page=max(pagina, 1), per_page=POR_PAGINA, max_per_page=POR_PAGINA, error_out=False
    )
