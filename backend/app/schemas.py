from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

Plan = Literal["basico", "pro", "enterprise"]
Ajuste = Literal["ajustado", "regular", "holgado"]
EMAIL = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"


class TiendaCreate(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)
    sitio_web: str = Field(min_length=3, max_length=200)
    sector: str = Field(min_length=2, max_length=60)
    plan: Plan = "basico"
    contacto_email: str = Field(pattern=EMAIL, max_length=120)
    activa: bool = True


class TiendaUpdate(BaseModel):
    nombre: Optional[str] = Field(None, min_length=2, max_length=100)
    sitio_web: Optional[str] = Field(None, min_length=3, max_length=200)
    sector: Optional[str] = Field(None, min_length=2, max_length=60)
    plan: Optional[Plan] = None
    contacto_email: Optional[str] = Field(None, pattern=EMAIL, max_length=120)
    activa: Optional[bool] = None


class TiendaOut(TiendaCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    creado_en: datetime


class TiendaMiniOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    nombre: str
    sector: str


class UsuarioCreate(BaseModel):
    nombre: str = Field(min_length=2, max_length=80)
    email: str = Field(pattern=EMAIL, max_length=120)


class PerfilIn(BaseModel):
    altura_cm: float = Field(ge=140, le=220)
    pecho_cm: float = Field(ge=50, le=200)
    cintura_cm: float = Field(ge=40, le=200)
    cadera_cm: float = Field(ge=50, le=200)
    ajuste_preferido: Ajuste = "regular"


class PerfilOut(PerfilIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    usuario_id: int
    actualizado_en: datetime


class UsuarioOut(UsuarioCreate):
    model_config = ConfigDict(from_attributes=True)
    id: int
    creado_en: datetime
    perfil: Optional[PerfilOut] = None


class TablaTallaOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    tienda_id: int
    nombre_talla: str
    orden: int
    pecho_min: float
    pecho_max: float
    cintura_min: float
    cintura_max: float
    cadera_min: float
    cadera_max: float


class RecomendacionIn(BaseModel):
    tienda_id: Optional[int] = Field(None, ge=1)
    ajuste: Optional[Ajuste] = None


class OmisionOut(BaseModel):
    tienda_id: int
    tienda_nombre: str
    motivo: str


class RecomendacionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    tabla_talla_id: Optional[int] = None
    talla: str
    ajuste: Ajuste
    altura_cm: float
    pecho_cm: float
    cintura_cm: float
    cadera_cm: float
    confianza: float
    creado_en: datetime
    tienda: TiendaMiniOut
    detalle: str = ""


class RecomendacionesLoteOut(BaseModel):
    recomendaciones: list[RecomendacionOut]
    omitidas: list[OmisionOut] = Field(default_factory=list)


class FaqOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    pregunta: str
    respuesta: str
    orden: int


class TallajeIn(BaseModel):
    altura_cm: float = Field(ge=140, le=220)
    peso_kg: float = Field(ge=35, le=200)
    ajuste: Ajuste = "regular"


class TallajeOut(BaseModel):
    pecho_cm: int
    cintura_cm: int
    cadera_cm: int
    talla_recomendada: str
    confianza: float
    aviso: str
