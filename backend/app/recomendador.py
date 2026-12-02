"""Motor de recomendación de tallas a partir de las medidas del perfil."""

from __future__ import annotations

from dataclasses import dataclass

from . import models

# El ajuste desplaza las medidas antes de compararlas con la tabla.
DESPLAZAMIENTO_AJUSTE = {"ajustado": -4.0, "regular": 0.0, "holgado": 4.0}
PESOS = {"pecho": 0.5, "cintura": 0.25, "cadera": 0.25}
PENALIZACION_CENTRO = 0.05


@dataclass
class ResultadoTallaje:
    tabla: models.TablaTalla
    confianza: float
    detalle: str

    @property
    def talla(self) -> str:
        return self.tabla.nombre_talla


def _puntuar_dimension(valor: float, minimo: float, maximo: float) -> float:
    if valor < minimo:
        exceso = minimo - valor
    elif valor > maximo:
        exceso = valor - maximo
    else:
        exceso = 0.0
    centro = (minimo + maximo) / 2
    return exceso + PENALIZACION_CENTRO * abs(valor - centro)


def _texto_dimension(nombre: str, valor: float, minimo: float, maximo: float) -> str:
    if valor < minimo:
        return f"{nombre} {valor:.0f} cm por debajo del rango {minimo:.0f}-{maximo:.0f} cm"
    if valor > maximo:
        return f"{nombre} {valor:.0f} cm por encima del rango {minimo:.0f}-{maximo:.0f} cm"
    return f"{nombre} {valor:.0f} cm dentro del rango {minimo:.0f}-{maximo:.0f} cm"


def recomendar_talla(
    altura_cm: float,
    pecho_cm: float,
    cintura_cm: float,
    cadera_cm: float,
    tabla: list[models.TablaTalla],
    ajuste: str,
) -> ResultadoTallaje:
    """Elige la talla con menor distancia ponderada a las medidas ajustadas."""
    if not tabla:
        raise ValueError("La tienda no tiene tabla de tallas.")

    desplazamiento = DESPLAZAMIENTO_AJUSTE.get(ajuste, 0.0)
    medidas = {
        "pecho": float(pecho_cm) + desplazamiento,
        "cintura": float(cintura_cm) + desplazamiento,
        "cadera": float(cadera_cm) + desplazamiento,
    }

    mejor: tuple[float, models.TablaTalla] | None = None
    for fila in tabla:
        puntuacion = (
            PESOS["pecho"]
            * _puntuar_dimension(
                medidas["pecho"], float(fila.pecho_min), float(fila.pecho_max)
            )
            + PESOS["cintura"]
            * _puntuar_dimension(
                medidas["cintura"], float(fila.cintura_min), float(fila.cintura_max)
            )
            + PESOS["cadera"]
            * _puntuar_dimension(
                medidas["cadera"], float(fila.cadera_min), float(fila.cadera_max)
            )
        )
        if mejor is None or puntuacion < mejor[0] - 1e-9:
            mejor = (puntuacion, fila)
        elif abs(puntuacion - mejor[0]) < 1e-9:
            # En caso de empate, el ajuste decide: ajustado prefiere la talla
            # inferior y regular/holgado prefieren la superior.
            preferir_menor = ajuste == "ajustado"
            if (preferir_menor and fila.orden < mejor[1].orden) or (
                not preferir_menor and fila.orden > mejor[1].orden
            ):
                mejor = (puntuacion, fila)

    assert mejor is not None
    puntuacion, elegida = mejor
    confianza = max(0.55, min(0.98, 1 - puntuacion / 25))

    detalles = [
        _texto_dimension(
            "Pecho", medidas["pecho"], float(elegida.pecho_min), float(elegida.pecho_max)
        ),
        _texto_dimension(
            "Cintura",
            medidas["cintura"],
            float(elegida.cintura_min),
            float(elegida.cintura_max),
        ),
        _texto_dimension(
            "Cadera", medidas["cadera"], float(elegida.cadera_min), float(elegida.cadera_max)
        ),
    ]
    detalle = (
        f"Talla {elegida.nombre_talla} con ajuste {ajuste} para una altura de "
        f"{float(altura_cm):.0f} cm. " + "; ".join(detalles) + "."
    )

    return ResultadoTallaje(
        tabla=elegida, confianza=round(confianza, 2), detalle=detalle
    )
