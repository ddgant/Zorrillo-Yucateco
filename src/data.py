"""Carga de datos y filtros cruzados (compartidos por el modo niños y el modo maestros)."""
import json
from functools import lru_cache
from pathlib import Path

import pandas as pd

from src.theme import ANIMAL_COLORES, estado_de

DATOS = Path(__file__).resolve().parents[1] / "data" / "processed"

ORIGEN_A_QUIEN = {0: 0, 1: 1, 2: 0, 3: 0, 4: 2}
ORDEN_ANIMALES = ["Spilogale yucatanensis", "Sylvilagus yucatanicus", "Tlacuatzin gaumeri", "Panthera onca",
                  "Ateles geoffroyi", "Leopardus wiedii", "Odocoileus virginianus", "Sciurus yucatanensis"]
ZORRILLO = ORDEN_ANIMALES[0]
MERIDA = (20.967, -89.623)  # centro de la ciudad, para marcarla en el mapa


@lru_cache(maxsize=1)
def cargar():
    hechos = pd.read_parquet(DATOS / "registros.parquet")
    especies = pd.read_parquet(DATOS / "especies.parquet")
    puntos = pd.read_parquet(DATOS / "puntos.parquet")
    centros = pd.read_parquet(DATOS / "centros_municipios.parquet")
    peninsula = json.loads((DATOS / "peninsula.geojson").read_text(encoding="utf-8"))
    hechos["quien"] = hechos["origen"].map(ORIGEN_A_QUIEN).astype("int8")
    hechos["protegida"] = hechos["anp"].ne("")
    return hechos, especies, puntos, centros, peninsula


@lru_cache(maxsize=1)
def animales() -> pd.DataFrame:
    """Los 8 animales del panel, en orden fijo, con su color y su estado."""
    _, especies, *_ = cargar()
    a = especies[especies["en_panel"]].set_index("especie").loc[ORDEN_ANIMALES].reset_index()
    a["color"] = ANIMAL_COLORES
    a["estado"] = [estado_de(n, i) for n, i in zip(a["nom059"], a["iucn"])]
    a["endemica_peninsula"] = a["protagonista"]
    return a


def id_de(especie: str) -> int:
    a = animales()
    return int(a.loc[a["especie"] == especie, "sp_id"].iat[0])


def filtros_iniciales() -> dict:
    a = animales()
    return {"modo": "ninos", "animal": id_de(ZORRILLO),
            "animales": [int(x) for x in a.loc[a["endemica_peninsula"], "sp_id"]],
            "municipio": None, "lugar": None}


def aplicar_filtros(df: pd.DataFrame, f: dict, excluir=frozenset(), modo: str | None = None) -> pd.DataFrame:
    """Aplica todos los filtros menos los de `excluir` (cada gráfica ignora el suyo)."""
    modo = modo or f.get("modo", "ninos")
    m = pd.Series(True, index=df.index)
    if "animal" not in excluir:
        if modo == "ninos":
            m &= df["sp_id"] == int(f["animal"])
        else:
            m &= df["sp_id"].isin([int(x) for x in (f.get("animales") or [])])
    else:  # la gráfica que compara animales ve a los 8
        m &= df["sp_id"].isin(animales()["sp_id"])
    if f.get("municipio") and "municipio" not in excluir:
        m &= df["municipio"] == f["municipio"]
    if f.get("lugar") is not None and "lugar" not in excluir:
        m &= df["lugar"] == int(f["lugar"])
    return df[m]


def alternar(f: dict, clave: str, valor) -> dict:
    """Si el valor ya estaba elegido lo suelta; si no, lo elige. Función pura (se prueba sola)."""
    nuevo = dict(f)
    nuevo[clave] = None if f.get(clave) == valor else valor
    return nuevo
