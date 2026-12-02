import time
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException, Query, Response
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, OperationalError
from sqlalchemy.orm import Session, joinedload

from . import models, schemas
from .database import Base, SessionLocal, engine, get_db
from .recomendador import recomendar_talla
from .seed import sembrar_faq, sembrar_tablas_tallas

TALLAS = ["XS", "S", "M", "L", "XL", "XXL"]


@asynccontextmanager
async def lifespan(_: FastAPI):
    # Crea las tablas si no existen (init.sql ya lo hace; esto es una red de seguridad)
    # y siembra de forma idempotente las tablas de tallas de ejemplo.
    for _intento in range(15):
        try:
            Base.metadata.create_all(engine)
            with SessionLocal() as db:
                sembrar_tablas_tallas(db)
                sembrar_faq(db)
            break
        except OperationalError:
            time.sleep(2)
    yield


app = FastAPI(
    title="FitMirror AI · API",
    description=(
        "API REST de FitMirror AI: gestión de tiendas cliente, perfiles de medidas, "
        "recomendaciones de talla y demo de tallaje."
    ),
    version="2.0.0",
    lifespan=lifespan,
    docs_url="/api/docs",
    openapi_url="/api/openapi.json",
    redoc_url=None,
)


@app.get("/api/salud", tags=["Sistema"])
def salud():
    return {"estado": "ok", "servicio": "fitmirror-backend"}


# ------------------------- Utilidades compartidas -------------------------
def _obtener(db: Session, tienda_id: int) -> models.Tienda:
    tienda = db.get(models.Tienda, tienda_id)
    if tienda is None:
        raise HTTPException(404, "La tienda no existe.")
    return tienda


def _obtener_usuario(db: Session, usuario_id: int) -> models.Usuario:
    usuario = db.get(models.Usuario, usuario_id)
    if usuario is None:
        raise HTTPException(404, "El usuario no existe.")
    return usuario


def _obtener_perfil(db: Session, usuario_id: int) -> models.Perfil:
    perfil = db.scalar(
        select(models.Perfil).where(models.Perfil.usuario_id == usuario_id)
    )
    if perfil is None:
        raise HTTPException(
            409, "Completa tu perfil de medidas antes de pedir una recomendación."
        )
    return perfil


def _buscar_usuario_por_email(db: Session, email: str) -> models.Usuario | None:
    return db.scalar(select(models.Usuario).where(models.Usuario.email == email))


def _guardar(db: Session) -> None:
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "Ya existe una tienda con ese nombre.")


def _salida_recomendacion(
    rec: models.Recomendacion, detalle: str = ""
) -> schemas.RecomendacionOut:
    return schemas.RecomendacionOut(
        id=rec.id,
        tabla_talla_id=rec.tabla_talla_id,
        talla=rec.talla,
        ajuste=rec.ajuste,
        altura_cm=float(rec.altura_cm),
        pecho_cm=float(rec.pecho_cm),
        cintura_cm=float(rec.cintura_cm),
        cadera_cm=float(rec.cadera_cm),
        confianza=float(rec.confianza),
        creado_en=rec.creado_en,
        tienda=schemas.TiendaMiniOut.model_validate(rec.tienda),
        detalle=detalle,
    )


# ------------------------- CRUD de tiendas cliente -------------------------
@app.get("/api/tiendas", response_model=list[schemas.TiendaOut], tags=["Tiendas"])
def listar_tiendas(db: Session = Depends(get_db)):
    return db.scalars(select(models.Tienda).order_by(models.Tienda.id)).all()


@app.get("/api/tiendas/{tienda_id}", response_model=schemas.TiendaOut, tags=["Tiendas"])
def leer_tienda(tienda_id: int, db: Session = Depends(get_db)):
    return _obtener(db, tienda_id)


@app.post("/api/tiendas", response_model=schemas.TiendaOut, status_code=201, tags=["Tiendas"])
def crear_tienda(datos: schemas.TiendaCreate, db: Session = Depends(get_db)):
    tienda = models.Tienda(**datos.model_dump())
    db.add(tienda)
    _guardar(db)
    db.refresh(tienda)
    return tienda


@app.put("/api/tiendas/{tienda_id}", response_model=schemas.TiendaOut, tags=["Tiendas"])
def actualizar_tienda(
    tienda_id: int, datos: schemas.TiendaUpdate, db: Session = Depends(get_db)
):
    tienda = _obtener(db, tienda_id)
    for campo, valor in datos.model_dump(exclude_unset=True).items():
        setattr(tienda, campo, valor)
    _guardar(db)
    db.refresh(tienda)
    return tienda


@app.delete("/api/tiendas/{tienda_id}", status_code=204, tags=["Tiendas"])
def eliminar_tienda(tienda_id: int, db: Session = Depends(get_db)):
    db.delete(_obtener(db, tienda_id))
    db.commit()
    return Response(status_code=204)


@app.get(
    "/api/tiendas/{tienda_id}/tallas",
    response_model=list[schemas.TablaTallaOut],
    tags=["Tiendas"],
)
def listar_tallas(tienda_id: int, db: Session = Depends(get_db)):
    tienda = _obtener(db, tienda_id)
    return tienda.tablas_tallas


# ------------------------- Usuarios y perfiles -------------------------
@app.post("/api/usuarios", response_model=schemas.UsuarioOut, tags=["Usuarios"])
def crear_o_recuperar_usuario(
    datos: schemas.UsuarioCreate, db: Session = Depends(get_db)
):
    """Crea el usuario por email o recupera el existente (sin contraseña)."""
    email = datos.email.strip().lower()
    nombre = datos.nombre.strip()

    usuario = _buscar_usuario_por_email(db, email)
    if usuario is not None:
        if usuario.nombre != nombre:
            usuario.nombre = nombre
            db.commit()
            db.refresh(usuario)
        return usuario

    usuario = models.Usuario(nombre=nombre, email=email)
    db.add(usuario)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        usuario = _buscar_usuario_por_email(db, email)
        if usuario is None:
            raise HTTPException(409, "No se pudo crear el usuario.")
        return usuario
    db.refresh(usuario)
    return usuario


@app.get(
    "/api/usuarios/{usuario_id}", response_model=schemas.UsuarioOut, tags=["Usuarios"]
)
def leer_usuario(usuario_id: int, db: Session = Depends(get_db)):
    return _obtener_usuario(db, usuario_id)


@app.get(
    "/api/usuarios/{usuario_id}/perfil",
    response_model=schemas.PerfilOut,
    tags=["Perfiles"],
)
def leer_perfil(usuario_id: int, db: Session = Depends(get_db)):
    return _obtener_perfil(db, usuario_id)


@app.put(
    "/api/usuarios/{usuario_id}/perfil",
    response_model=schemas.PerfilOut,
    tags=["Perfiles"],
)
def guardar_perfil(
    usuario_id: int, datos: schemas.PerfilIn, db: Session = Depends(get_db)
):
    usuario = _obtener_usuario(db, usuario_id)
    perfil = db.scalar(
        select(models.Perfil).where(models.Perfil.usuario_id == usuario.id)
    )
    if perfil is None:
        perfil = models.Perfil(usuario_id=usuario.id, **datos.model_dump())
        db.add(perfil)
    else:
        for campo, valor in datos.model_dump().items():
            setattr(perfil, campo, valor)
    db.commit()
    db.refresh(perfil)
    return perfil


# ------------------------- Recomendaciones -------------------------
@app.post(
    "/api/usuarios/{usuario_id}/recomendaciones",
    response_model=schemas.RecomendacionesLoteOut,
    status_code=201,
    tags=["Recomendaciones"],
)
def crear_recomendaciones(
    usuario_id: int, datos: schemas.RecomendacionIn, db: Session = Depends(get_db)
):
    """Recomienda talla en una tienda concreta o en todas las tiendas activas."""
    usuario = _obtener_usuario(db, usuario_id)
    perfil = _obtener_perfil(db, usuario.id)
    ajuste = datos.ajuste or perfil.ajuste_preferido

    if datos.tienda_id is not None:
        tiendas = [_obtener(db, datos.tienda_id)]
    else:
        tiendas = list(
            db.scalars(
                select(models.Tienda)
                .where(models.Tienda.activa.is_(True))
                .order_by(models.Tienda.id)
            ).all()
        )
        if not tiendas:
            raise HTTPException(409, "No hay tiendas activas para recomendar.")

    creadas: list[tuple[models.Recomendacion, str]] = []
    omitidas: list[schemas.OmisionOut] = []

    for tienda in tiendas:
        tabla = sorted(tienda.tablas_tallas, key=lambda fila: fila.orden)
        if not tabla:
            if datos.tienda_id is not None:
                raise HTTPException(
                    409, f"La tienda «{tienda.nombre}» no tiene tabla de tallas."
                )
            omitidas.append(
                schemas.OmisionOut(
                    tienda_id=tienda.id,
                    tienda_nombre=tienda.nombre,
                    motivo="Sin tabla de tallas",
                )
            )
            continue

        resultado = recomendar_talla(
            altura_cm=float(perfil.altura_cm),
            pecho_cm=float(perfil.pecho_cm),
            cintura_cm=float(perfil.cintura_cm),
            cadera_cm=float(perfil.cadera_cm),
            tabla=tabla,
            ajuste=ajuste,
        )
        recomendacion = models.Recomendacion(
            usuario_id=usuario.id,
            tienda_id=tienda.id,
            tabla_talla_id=resultado.tabla.id,
            talla=resultado.talla,
            ajuste=ajuste,
            altura_cm=perfil.altura_cm,
            pecho_cm=perfil.pecho_cm,
            cintura_cm=perfil.cintura_cm,
            cadera_cm=perfil.cadera_cm,
            confianza=resultado.confianza,
        )
        db.add(recomendacion)
        creadas.append((recomendacion, resultado.detalle))

    if not creadas:
        raise HTTPException(409, "Ninguna tienda tiene tabla de tallas disponible.")

    db.commit()

    salida = []
    for recomendacion, detalle in creadas:
        db.refresh(recomendacion)
        salida.append(_salida_recomendacion(recomendacion, detalle))

    return schemas.RecomendacionesLoteOut(recomendaciones=salida, omitidas=omitidas)


@app.get(
    "/api/usuarios/{usuario_id}/recomendaciones",
    response_model=list[schemas.RecomendacionOut],
    tags=["Recomendaciones"],
)
def listar_recomendaciones(
    usuario_id: int,
    tienda_id: int | None = Query(None, ge=1),
    limite: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
):
    usuario = _obtener_usuario(db, usuario_id)
    consulta = (
        select(models.Recomendacion)
        .where(models.Recomendacion.usuario_id == usuario.id)
        .options(joinedload(models.Recomendacion.tienda))
        .order_by(
            models.Recomendacion.creado_en.desc(), models.Recomendacion.id.desc()
        )
        .limit(limite)
    )
    if tienda_id is not None:
        consulta = consulta.where(models.Recomendacion.tienda_id == tienda_id)
    return db.scalars(consulta).all()


@app.delete(
    "/api/usuarios/{usuario_id}/recomendaciones/{recomendacion_id}",
    status_code=204,
    tags=["Recomendaciones"],
)
def eliminar_recomendacion(
    usuario_id: int, recomendacion_id: int, db: Session = Depends(get_db)
):
    _obtener_usuario(db, usuario_id)
    recomendacion = db.scalar(
        select(models.Recomendacion).where(
            models.Recomendacion.id == recomendacion_id,
            models.Recomendacion.usuario_id == usuario_id,
        )
    )
    if recomendacion is None:
        raise HTTPException(404, "La recomendación no existe.")
    db.delete(recomendacion)
    db.commit()
    return Response(status_code=204)


# ------------------------- Preguntas frecuentes -------------------------
@app.get("/api/faq", response_model=list[schemas.FaqOut], tags=["FAQ"])
def listar_faq(db: Session = Depends(get_db)):
    return db.scalars(
        select(models.Faq).order_by(models.Faq.orden, models.Faq.id)
    ).all()


# ------------------------- Demo de tallaje (MOCK) -------------------------
@app.post("/api/demo/tallaje", response_model=schemas.TallajeOut, tags=["Demo"])
def demo_tallaje(datos: schemas.TallajeIn):
    """SIMULACIÓN: estima medidas a partir de altura y peso con una fórmula fija.

    El motor real de FitMirror AI calcularía las medidas a partir de fotos del móvil;
    aquí no se usa ningún modelo de IA ni se procesan imágenes.
    """
    imc = datos.peso_kg / (datos.altura_cm / 100) ** 2
    pecho = round(62 + imc * 1.6 + (datos.altura_cm - 170) * 0.1)
    cintura = round(10 + imc * 3.2)
    cadera = round(cintura * 1.2)

    limites = [88, 96, 104, 112, 120]  # pecho máximo para XS, S, M, L, XL
    indice = next((i for i, lim in enumerate(limites) if pecho < lim), len(limites))
    if datos.ajuste == "holgado":
        indice = min(indice + 1, len(TALLAS) - 1)

    return schemas.TallajeOut(
        pecho_cm=pecho,
        cintura_cm=cintura,
        cadera_cm=cadera,
        talla_recomendada=TALLAS[indice],
        confianza=0.9,
        aviso="Resultado simulado con fines de demostración: no procede de un modelo de IA real.",
    )
