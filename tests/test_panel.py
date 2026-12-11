"""Pruebas del panel del zorrillo manchado yucateco.  Correr con:  pytest -q"""
import json

import plotly.graph_objects as go
import pytest

from src import figures as fg
from src.callbacks import nuevo_estado
from src.data import DATOS, aplicar_filtros, alternar, animales, cargar, filtros_iniciales, id_de

hechos, especies, puntos, centros, peninsula = cargar()
A = animales()
Z = id_de("Spilogale yucatanensis")


def test_no_se_pierden_registros():
    log = json.loads((DATOS / "etl_log.json").read_text(encoding="utf-8"))
    assert int(hechos["n"].sum()) == log["03_registros_yucatan"]
    # todos los registros de los 8 animales tienen coordenadas para el mapa
    assert int(puntos["n"].sum()) == int(hechos[hechos["sp_id"].isin(A["sp_id"])]["n"].sum())


def test_numeros_de_la_historia():
    z = hechos[hechos["sp_id"] == Z]
    merida = z[z["municipio"] == "Mérida"]
    assert z["n"].sum() == 108 and merida["n"].sum() == 47
    assert merida.loc[merida["anp"] == "Reserva Cuxtal", "n"].sum() == 20
    j = hechos[(hechos["sp_id"] == id_de("Panthera onca")) & (hechos["anio"] > 0)]
    assert j["anio"].max() == 2008


def test_ocho_animales_y_su_estado():
    assert len(A) == 8
    estados = dict(zip(A["especie"], A["estado"]))
    assert estados["Spilogale yucatanensis"] == "sin_evaluar"
    assert estados["Panthera onca"] == "peligro"
    assert estados["Odocoileus virginianus"] == "bien"
    assert A["endemica_peninsula"].sum() == 3


def test_modo_ninos_un_animal_modo_maestros_varios():
    f = filtros_iniciales()
    assert set(aplicar_filtros(hechos, f)["sp_id"]) == {Z}
    fm = {**f, "modo": "maestros"}
    assert set(aplicar_filtros(hechos, fm)["sp_id"]) == set(f["animales"])


def test_cada_grafica_ignora_su_propio_filtro():
    f = {**filtros_iniciales(), "municipio": "Mérida"}
    assert aplicar_filtros(hechos, f)["municipio"].nunique() == 1
    assert aplicar_filtros(hechos, f, {"municipio"})["municipio"].nunique() > 1
    assert aplicar_filtros(hechos, filtros_iniciales(), {"animal"})["sp_id"].nunique() == 8


def test_alternar_elige_y_suelta():
    f = filtros_iniciales()
    f1 = alternar(f, "municipio", "Mérida")
    assert f1["municipio"] == "Mérida" and alternar(f1, "municipio", "Mérida")["municipio"] is None


@pytest.mark.parametrize("origen,valor,clave,esperado", [
    ("g-n-mapa", {"points": [{"customdata": ["Tinum", 3]}]}, "municipio", "Tinum"),
    ("g-n-pastel", {"points": [{"customdata": 0}]}, "lugar", 0),
    ("g-m-treemap", {"points": [{"label": "Mérida", "id": "conejo yucateco/Mérida"}]}, "municipio", "Mérida"),
    ("g-m-carto", {"points": [{"customdata": ["Tizimín", 10, 20]}]}, "municipio", "Tizimín"),
    ("rb-modo", "maestros", "modo", "maestros"),
    ("dd-lugar", 2, "lugar", 2),
])
def test_cada_clic_cambia_su_filtro(origen, valor, clave, esperado):
    assert nuevo_estado(filtros_iniciales(), origen, valor)[clave] == esperado


def test_botones_animal_chips_y_reinicio():
    f = {**filtros_iniciales(), "municipio": "Mérida", "lugar": 0}
    jag = id_de("Panthera onca")
    assert nuevo_estado(f, {"type": "animal", "sp": jag}, None)["animal"] == jag
    assert nuevo_estado(f, {"type": "chip", "clave": "lugar"}, None)["lugar"] is None
    assert nuevo_estado(f, "btn-reiniciar", None)["municipio"] is None
    assert nuevo_estado(f, "g-n-barras", {"points": [{"customdata": jag}]})["animal"] == jag


@pytest.mark.parametrize("sp", list(A["sp_id"]))
def test_graficas_de_ninos_para_cada_animal(sp):
    f = {**filtros_iniciales(), "animal": int(sp)}
    d = aplicar_filtros(hechos, f)
    for fig in (fg.mapa_ninos(aplicar_filtros(puntos, f, {"municipio"}), peninsula, None), fg.pastel_lugar(d, None),
                fg.antes_ahora(d), fg.barras_animales(aplicar_filtros(hechos, f, {"animal"}), A, int(sp)), fg.mancha_urbana()):
        assert isinstance(fig, go.Figure)


def test_graficas_de_maestros():
    f = {**filtros_iniciales(), "modo": "maestros", "animales": list(map(int, A["sp_id"]))}
    d = aplicar_filtros(hechos, f)
    for fig in (fg.lineas(d, A), fg.sankey(d), fg.aluvial(d, A), fg.treemap(d, A, None), fg.cartograma(d, centros, peninsula, None)):
        assert isinstance(fig, go.Figure)


def test_filtros_sin_resultados_no_rompen():
    f = {**filtros_iniciales(), "municipio": "Municipio que no existe"}
    d = aplicar_filtros(hechos, f)
    assert d["n"].sum() == 0
    assert fg.pastel_lugar(d, None).layout.annotations
