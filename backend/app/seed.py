"""Datos de ejemplo idempotentes para las tablas de tallas."""

from sqlalchemy import select
from sqlalchemy.orm import Session

from . import models

# (nombre_talla, orden, pecho_min, pecho_max, cintura_min, cintura_max, cadera_min, cadera_max)
TABLAS_POR_TIENDA: dict[str, list[tuple]] = {
    "Urbanthread": [
        ("XS", 1, 78, 85, 62, 69, 84, 91),
        ("S", 2, 85, 92, 69, 76, 91, 98),
        ("M", 3, 92, 99, 76, 83, 98, 105),
        ("L", 4, 99, 106, 83, 90, 105, 112),
        ("XL", 5, 106, 114, 90, 98, 112, 120),
        ("XXL", 6, 114, 124, 98, 108, 120, 130),
    ],
    "Sastrería Lume": [
        ("XS", 1, 80, 88, 64, 72, 86, 94),
        ("S", 2, 88, 96, 72, 80, 94, 102),
        ("M", 3, 96, 104, 80, 88, 102, 110),
        ("L", 4, 104, 112, 88, 96, 110, 118),
        ("XL", 5, 112, 120, 96, 104, 118, 126),
        ("XXL", 6, 120, 130, 104, 114, 126, 136),
    ],
    "Peak Active": [
        ("XS", 1, 84, 92, 68, 76, 88, 96),
        ("S", 2, 92, 100, 76, 84, 96, 104),
        ("M", 3, 100, 108, 84, 92, 104, 112),
        ("L", 4, 108, 116, 92, 100, 112, 120),
        ("XL", 5, 116, 124, 100, 108, 120, 128),
        ("XXL", 6, 124, 134, 108, 118, 128, 138),
    ],
    "Nube Kids": [
        ("4", 1, 54, 60, 50, 54, 58, 64),
        ("6", 2, 60, 66, 54, 58, 64, 70),
        ("8", 3, 66, 72, 58, 62, 70, 76),
        ("10", 4, 72, 78, 62, 66, 76, 82),
        ("12", 5, 78, 84, 66, 70, 82, 88),
        ("14", 6, 84, 90, 70, 74, 88, 94),
    ],
}


def sembrar_tablas_tallas(db: Session) -> int:
    """Inserta las tablas de tallas que falten y devuelve cuántas ha creado."""
    insertadas = 0
    for nombre_tienda, filas in TABLAS_POR_TIENDA.items():
        tienda = db.scalar(select(models.Tienda).where(models.Tienda.nombre == nombre_tienda))
        if tienda is None:
            continue
        existentes = set(
            db.scalars(
                select(models.TablaTalla.nombre_talla).where(
                    models.TablaTalla.tienda_id == tienda.id
                )
            ).all()
        )
        for nombre_talla, orden, pm, px, cm, cx, hm, hx in filas:
            if nombre_talla in existentes:
                continue
            db.add(
                models.TablaTalla(
                    tienda_id=tienda.id,
                    nombre_talla=nombre_talla,
                    orden=orden,
                    pecho_min=pm,
                    pecho_max=px,
                    cintura_min=cm,
                    cintura_max=cx,
                    cadera_min=hm,
                    cadera_max=hx,
                )
            )
            insertadas += 1
    if insertadas:
        db.commit()
    return insertadas
