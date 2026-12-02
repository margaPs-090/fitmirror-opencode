from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class Tienda(Base):
    """Tienda online cliente de FitMirror AI que integra el motor de tallaje."""

    __tablename__ = "tiendas"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(100), unique=True)
    sitio_web: Mapped[str] = mapped_column(String(200))
    sector: Mapped[str] = mapped_column(String(60))
    plan: Mapped[str] = mapped_column(String(20), default="basico")
    contacto_email: Mapped[str] = mapped_column(String(120))
    activa: Mapped[bool] = mapped_column(Boolean, default=True)
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    tablas_tallas: Mapped[list[TablaTalla]] = relationship(
        back_populates="tienda",
        cascade="all, delete-orphan",
        order_by="TablaTalla.orden",
    )
    recomendaciones: Mapped[list[Recomendacion]] = relationship(
        back_populates="tienda", cascade="all, delete-orphan"
    )


class Usuario(Base):
    """Usuario de la demo. Se identifica por email, sin contraseña."""

    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(primary_key=True)
    nombre: Mapped[str] = mapped_column(String(80))
    email: Mapped[str] = mapped_column(String(120), unique=True)
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    perfil: Mapped[Perfil | None] = relationship(
        back_populates="usuario", cascade="all, delete-orphan", uselist=False
    )
    recomendaciones: Mapped[list[Recomendacion]] = relationship(
        back_populates="usuario", cascade="all, delete-orphan"
    )


class Perfil(Base):
    """Medidas corporales actuales del usuario."""

    __tablename__ = "perfiles"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(
        ForeignKey("usuarios.id", ondelete="CASCADE"), unique=True
    )
    altura_cm: Mapped[Decimal] = mapped_column(Numeric(5, 1))
    pecho_cm: Mapped[Decimal] = mapped_column(Numeric(5, 1))
    cintura_cm: Mapped[Decimal] = mapped_column(Numeric(5, 1))
    cadera_cm: Mapped[Decimal] = mapped_column(Numeric(5, 1))
    ajuste_preferido: Mapped[str] = mapped_column(String(10), default="regular")
    actualizado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), onupdate=func.now()
    )

    usuario: Mapped[Usuario] = relationship(back_populates="perfil")


class TablaTalla(Base):
    """Rango de medidas que corresponde a una talla de una tienda/marca."""

    __tablename__ = "tablas_tallas"
    __table_args__ = (
        UniqueConstraint("tienda_id", "nombre_talla", name="uq_tabla_talla_tienda_nombre"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    tienda_id: Mapped[int] = mapped_column(ForeignKey("tiendas.id", ondelete="CASCADE"))
    nombre_talla: Mapped[str] = mapped_column(String(10))
    orden: Mapped[int] = mapped_column(Integer, default=0)
    pecho_min: Mapped[Decimal] = mapped_column(Numeric(5, 1))
    pecho_max: Mapped[Decimal] = mapped_column(Numeric(5, 1))
    cintura_min: Mapped[Decimal] = mapped_column(Numeric(5, 1))
    cintura_max: Mapped[Decimal] = mapped_column(Numeric(5, 1))
    cadera_min: Mapped[Decimal] = mapped_column(Numeric(5, 1))
    cadera_max: Mapped[Decimal] = mapped_column(Numeric(5, 1))

    tienda: Mapped[Tienda] = relationship(back_populates="tablas_tallas")
    recomendaciones: Mapped[list[Recomendacion]] = relationship(
        back_populates="tabla_talla"
    )


class Recomendacion(Base):
    """Recomendación guardada con un snapshot de las medidas del usuario."""

    __tablename__ = "recomendaciones"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id", ondelete="CASCADE"))
    tienda_id: Mapped[int] = mapped_column(ForeignKey("tiendas.id", ondelete="CASCADE"))
    tabla_talla_id: Mapped[int | None] = mapped_column(
        ForeignKey("tablas_tallas.id", ondelete="SET NULL"), nullable=True
    )
    talla: Mapped[str] = mapped_column(String(10))
    ajuste: Mapped[str] = mapped_column(String(10))
    altura_cm: Mapped[Decimal] = mapped_column(Numeric(5, 1))
    pecho_cm: Mapped[Decimal] = mapped_column(Numeric(5, 1))
    cintura_cm: Mapped[Decimal] = mapped_column(Numeric(5, 1))
    cadera_cm: Mapped[Decimal] = mapped_column(Numeric(5, 1))
    confianza: Mapped[Decimal] = mapped_column(Numeric(3, 2))
    creado_en: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )

    usuario: Mapped[Usuario] = relationship(back_populates="recomendaciones")
    tienda: Mapped[Tienda] = relationship(back_populates="recomendaciones")
    tabla_talla: Mapped[TablaTalla | None] = relationship(back_populates="recomendaciones")


class Faq(Base):
    """Pregunta frecuente mostrada en la web."""

    __tablename__ = "faq"

    id: Mapped[int] = mapped_column(primary_key=True)
    pregunta: Mapped[str] = mapped_column(String(200), unique=True)
    respuesta: Mapped[str] = mapped_column(Text)
    orden: Mapped[int] = mapped_column(Integer, default=0)
