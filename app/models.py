"""Modelos de datos. Solo ORM (SQLAlchemy); nada de SQL armado con texto (T-07)."""
from datetime import datetime, timezone

from flask_login import UserMixin

from .extensions import db

ROLES = ("residente", "admin")
ESTADOS = ("abierto", "en_proceso", "cerrado")


def ahora_utc() -> datetime:
    """Fecha y hora UTC del servidor (sin zona, para guardar igual en SQLite y PostgreSQL)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Usuario(UserMixin, db.Model):
    __tablename__ = "usuarios"

    id = db.Column(db.Integer, primary_key=True)
    correo = db.Column(db.String(254), unique=True, nullable=False, index=True)
    nombre = db.Column(db.String(100), nullable=False)
    apartamento = db.Column(db.String(20), nullable=False)
    telefono = db.Column(db.String(30), nullable=True)
    # T-01: solo el hash Argon2id; la contraseña nunca se guarda.
    password_hash = db.Column(db.String(255), nullable=False)
    rol = db.Column(db.String(20), nullable=False, default="residente")
    activo = db.Column(db.Boolean, nullable=False, default=True)
    # T-01 / T-23 / H-03: contador de fallos y bloqueo temporal guardados en la BD
    # (no dependen del almacenamiento en memoria del limitador, T-28).
    intentos_fallidos = db.Column(db.Integer, nullable=False, default=0)
    bloqueado_hasta = db.Column(db.DateTime, nullable=True)
    creado_en = db.Column(db.DateTime, nullable=False, default=ahora_utc)

    __table_args__ = (
        db.CheckConstraint("rol IN ('residente', 'admin')", name="ck_usuarios_rol"),
    )

    reportes = db.relationship("Reporte", back_populates="usuario", lazy="dynamic")

    @property
    def is_active(self) -> bool:  # Flask-Login
        # T-25: una cuenta desactivada no puede iniciar ni mantener sesión.
        return bool(self.activo)

    def esta_bloqueado(self) -> bool:
        return self.bloqueado_hasta is not None and self.bloqueado_hasta > ahora_utc()


class Reporte(db.Model):
    """Solo definido en la sesión A; las rutas se implementan en la sesión B."""

    __tablename__ = "reportes"

    id = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=False, index=True)
    titulo = db.Column(db.String(120), nullable=False)
    categoria = db.Column(db.String(50), nullable=False)
    descripcion = db.Column(db.String(2000), nullable=False)
    estado = db.Column(db.String(20), nullable=False, default="abierto")
    solucion = db.Column(db.String(2000), nullable=True)
    creado_en = db.Column(db.DateTime, nullable=False, default=ahora_utc)
    actualizado_en = db.Column(db.DateTime, nullable=False, default=ahora_utc, onupdate=ahora_utc)

    __table_args__ = (
        db.CheckConstraint(
            "estado IN ('abierto', 'en_proceso', 'cerrado')", name="ck_reportes_estado"
        ),
    )

    usuario = db.relationship("Usuario", back_populates="reportes")
    comentarios = db.relationship("Comentario", back_populates="reporte", lazy="dynamic")


class Comentario(db.Model):
    """Solo definido en la sesión A; las rutas se implementan en la sesión B."""

    __tablename__ = "comentarios"

    id = db.Column(db.Integer, primary_key=True)
    reporte_id = db.Column(db.Integer, db.ForeignKey("reportes.id"), nullable=False, index=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey("usuarios.id"), nullable=False, index=True)
    texto = db.Column(db.String(1000), nullable=False)
    creado_en = db.Column(db.DateTime, nullable=False, default=ahora_utc)

    reporte = db.relationship("Reporte", back_populates="comentarios")
    usuario = db.relationship("Usuario")
