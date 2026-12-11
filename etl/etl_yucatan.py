"""ETL: registros de mamíferos del estado de Yucatán (SNIB-CONABIO) a nivel municipio.

Lee el mismo `mamiferos.sqlite` del proyecto original, pero ahora baja a municipio
y conserva columnas que antes no se usaron: `municipiomapa`, `anp` y el detalle de
`usvserieVII`.

Salidas en data/processed/:
  registros.parquet  especie x municipio x año x origen x paisaje x área protegida (conteo n)
  especies.parquet   una fila por especie registrada en Yucatán
  etl_log.json       conteos de cada paso, para poder comprobarlos

Uso:  python etl/etl_yucatan.py ruta/a/mamiferos.sqlite
"""
import json
import re
import sqlite3
import sys
from pathlib import Path

import pandas as pd

COLUMNAS = [
    "especievalida", "nombrecomun", "endemismo", "nom059", "iucn", "exoticainvasora",
    "ejemplarfosil", "procedenciaejemplar", "fuente", "institucion", "paismapa",
    "estadomapa", "municipiomapa", "aniocolecta", "anp", "usvserieVII", "latitud", "longitud",
]

NOM_ORDEN = {"": 0, "Pr": 1, "A": 2, "P": 3, "E": 4}

# Especies no nativas que el SNIB no marca en `exoticainvasora` (zoológicos, ranchos cinegéticos).
# Misma lista revisada a mano que en el proyecto nacional.
EXOTICAS_NO_MARCADAS = {
    "Homo sapiens", "Antidorcas marsupialis", "Bos frontalis", "Boselaphus tragocamelus",
    "Bubalus bubalis", "Hippotragus equinus", "Litocranius walleri", "Oryx beisa",
    "Oryx gazella", "Dama dama", "Rucervus duvaucelii", "Rhinoceros unicornis",
    "Macaca arctoides", "Felis silvestris", "Melursus ursinus", "Chinchilla lanigera",
    "Mirounga leonina", "Arctocephalus galapagoensis", "Myrmecophaga tridactyla",
    "Nasua nasua", "Mazama gouazoubira", "Proechimys semispinosus",
}

PENINSULA = {"YUCATAN", "CAMPECHE", "QUINTANA ROO"}

# Especies endémicas (según el SNIB) cuyos registros en México están >= 99 % en la península.
# Son las tres protagonistas del panel. El zorrillo no tiene nombre común en el SNIB:
# se usa la traducción de su nombre en inglés ("Yucatan spotted skunk").
PROTAGONISTAS = {
    "Spilogale yucatanensis": "zorrillo manchado yucateco",
    "Sylvilagus yucatanicus": "conejo yucateco",
    "Tlacuatzin gaumeri": "ratón tlacuache yucateco",
}

# Los 8 animales del panel: las 3 endémicas de la península y 5 vecinos conocidos para comparar.
ANIMALES = {
    "Spilogale yucatanensis": ("zorrillo manchado yucateco", "zorrillo"),
    "Sylvilagus yucatanicus": ("conejo yucateco", "conejo"),
    "Tlacuatzin gaumeri": ("ratón tlacuache yucateco", "raton_tlacuache"),
    "Panthera onca": ("jaguar", "jaguar"),
    "Ateles geoffroyi": ("mono araña", "mono_arana"),
    "Leopardus wiedii": ("tigrillo", "tigrillo"),
    "Odocoileus virginianus": ("venado cola blanca", "venado"),
    "Sciurus yucatanensis": ("ardilla yucateca", "ardilla"),
}

# Tres tipos de lugar para niños (a partir de los 5 paisajes)
LUGAR_DE_PAISAJE = {0: 0, 2: 1, 1: 2, 3: 2, 4: 3}   # ciudad, campo, monte y selva, sin dato

ORIGENES = {
    0: "Museos y colecciones",
    1: "Vecinos con celular (NaturaLista)",
    2: "Biólogos en el campo",
    3: "Cámaras trampa",
    4: "Libros y artículos",
}

PAISAJES = {
    0: "Ciudad y pueblos",
    1: "Monte que vuelve a crecer",
    2: "Milpas, cultivos y potreros",
    3: "Selva, manglar y costa",
    4: "Sin dato",
}

INAT_GBIF_UUID = "50c9509d-22c7-4a22-a47d-8c48425ef4a7"

ACENTOS = {
    "MERIDA": "Mérida", "TIZIMIN": "Tizimín", "RIO LAGARTOS": "Río Lagartos", "HOMUN": "Homún",
    "CELESTUN": "Celestún", "KANASIN": "Kanasín", "UMAN": "Umán", "YAXCABA": "Yaxcabá",
    "MAXCANU": "Maxcanú", "HALACHO": "Halachó", "HOCABA": "Hocabá", "HOCTUN": "Hoctún",
    "OPICHEN": "Opichén", "PANABA": "Panabá", "SOTUTA": "Sotuta", "TEMOZON": "Temozón",
    "DZILAM GONZALEZ": "Dzilam González", "CHOCHOLA": "Chocholá", "CUZAMA": "Cuzamá",
    "DZITAS": "Dzitás", "HUHI": "Huhí", "MANI": "Maní", "MAYAPAN": "Mayapán", "MAMA": "Mamá",
    "SUDZAL": "Sudzal", "TAHDZIU": "Tahdziú", "TETIZ": "Tetiz", "TIXPEHUAL": "Tixpéhual",
    "UCU": "Ucú", "YOBAIN": "Yobaín", "TEKAL DE VENEGAS": "Tekal de Venegas",
    "CHICXULUB PUEBLO": "Chicxulub Pueblo", "SAN FELIPE": "San Felipe", "SANTA ELENA": "Santa Elena",
    "TELCHAC PUEBLO": "Telchac Pueblo", "TELCHAC PUERTO": "Telchac Puerto", "DZILAM DE BRAVO": "Dzilam de Bravo",
}


def nombre_municipio(m: str) -> str:
    m = (m or "").strip()
    if not m:
        return "Sin municipio"
    return ACENTOS.get(m, m.title())


def clasificar_origen(proc: pd.Series, fuente: pd.Series, inst: pd.Series) -> pd.Series:
    """Misma regla que el proyecto original."""
    ciudadana = fuente.eq("Naturalista") | fuente.eq(INAT_GBIF_UUID) | inst.str.contains("Happywhale", na=False)
    out = pd.Series(0, index=proc.index, dtype="int8")
    out[proc.eq("HumanObservation")] = 2
    out[proc.eq("HumanObservation") & ciudadana] = 1
    out[proc.eq("MachineObservation")] = 3
    out[proc.eq("MaterialCitation")] = 4
    return out


def clasificar_paisaje(usv: pd.Series) -> pd.Series:
    """Agrupa las categorías de la Serie VII de INEGI en 5 paisajes fáciles de entender."""
    u = usv.fillna("").str.upper()
    out = pd.Series(3, index=u.index, dtype="int8")  # vegetación natural por omisión
    out[u.str.contains("SECUNDARIA")] = 1
    out[u.str.contains(r"AGRICULTURA|PASTIZAL|DESPROVISTO|ACUÍCOLA|INDUCID|CULTIVAD")] = 2
    out[u.str.contains("ASENTAMIENTOS")] = 0
    out[u.eq("") | u.str.contains("CUERPO DE AGUA|SIN VEGETACIÓN")] = 4
    return out


def area_protegida(anp: pd.Series) -> pd.Series:
    """Nombre corto del área protegida si el registro cae DENTRO; vacío si está fuera.

    El SNIB marca los registros cercanos como '... {a 3.18 km}': esos cuentan como fuera.
    """
    a = anp.fillna("")
    dentro = a.ne("") & ~a.str.contains(r"\{a ")
    corto = a.str.split("›").str[-1].str.strip()
    return corto.where(dentro, "")


def nom_codigo(txt: str) -> str:
    m = re.search(r"\((Pr|A|P|E)\)", txt or "")
    return m.group(1) if m else ""


def iucn_codigo(txt: str) -> str:
    m = re.search(r"\((LC|NT|VU|EN|CR|EW|EX|DD)\)", txt or "")
    return m.group(1) if m else "NE"


def run(sqlite_path: Path, out: Path) -> dict:
    log: dict[str, int] = {}
    con = sqlite3.connect(sqlite_path)
    df = pd.read_sql(f"SELECT {', '.join(COLUMNAS)} FROM mamiferos WHERE paismapa = 'MEXICO'", con)
    con.close()
    log["01_registros_mexico"] = len(df)

    df = df[df["ejemplarfosil"] != "SI"]
    df["especie"] = df["especievalida"].str.split().str[:2].str.join(" ")
    df = df[(df["especie"].str.count(" ") == 1) & ~df["especie"].str.contains(r"\(", regex=True)]
    exoticas = set(df.loc[df["exoticainvasora"].fillna("") != "", "especie"]) | EXOTICAS_NO_MARCADAS
    df = df[~df["especie"].isin(exoticas)]
    log["02_mexico_nativos_con_especie"] = len(df)

    # Conteos nacionales y en la península, para saber qué tan "yucatecas" son
    nac = df.groupby("especie").size().rename("registros_mx")
    pen = df[df["estadomapa"].isin(PENINSULA)].groupby("especie").size().rename("registros_peninsula")

    yuc = df[df["estadomapa"] == "YUCATAN"].copy()
    log["03_registros_yucatan"] = len(yuc)

    yuc["municipio"] = yuc["municipiomapa"].map(nombre_municipio)
    yuc["anio"] = yuc["aniocolecta"].fillna(-1).astype("int16")
    yuc.loc[(yuc["anio"] > 2024) | (yuc["anio"] < 1800), "anio"] = -1
    yuc["origen"] = clasificar_origen(yuc["procedenciaejemplar"], yuc["fuente"], yuc["institucion"])
    yuc["paisaje"] = clasificar_paisaje(yuc["usvserieVII"])
    yuc["anp"] = area_protegida(yuc["anp"])

    # ---------- especies ----------
    g = yuc.groupby("especie")
    esp = pd.DataFrame({
        "registros_yuc": g.size(),
        "endemica": g["endemismo"].agg(lambda s: (s == "Endémica").mean() > 0.5),
        "nom059": g["nom059"].agg(lambda s: max(map(nom_codigo, s), key=NOM_ORDEN.get)),
        "iucn": g["iucn"].agg(lambda s: next((c for c in map(iucn_codigo, s) if c != "NE"), "NE")),
        # primer nombre en español (los nombres en lenguas originarias traen "(Maya)", "(Náhuatl)"...)
        "nombre_snib": g["nombrecomun"].agg(lambda s: next(
            (p.strip() for x in s for p in (x or "").split(",") if p.strip() and "(" not in p), "")),
    }).join(nac).join(pen).fillna({"registros_peninsula": 0}).reset_index()
    esp["registros_peninsula"] = esp["registros_peninsula"].astype(int)
    esp["protagonista"] = esp["especie"].isin(PROTAGONISTAS)
    esp["en_panel"] = esp["especie"].isin(ANIMALES)
    esp["nombre"] = esp["especie"].map({k: v[0] for k, v in ANIMALES.items()}).fillna(esp["nombre_snib"])
    esp["icono"] = esp["especie"].map({k: v[1] for k, v in ANIMALES.items()}).fillna("")
    esp = esp.drop(columns="nombre_snib").sort_values("registros_yuc", ascending=False)
    esp["sp_id"] = range(len(esp))
    log["04_especies_yucatan"] = len(esp)
    log["05_endemicas_snib_en_yucatan"] = int(esp["endemica"].sum())
    log["06_endemicas_de_la_peninsula"] = int(esp["protagonista"].sum())

    # ---------- registros (tabla de hechos) ----------
    yuc = yuc.merge(esp[["especie", "sp_id"]], on="especie")
    yuc["lugar"] = yuc["paisaje"].map(LUGAR_DE_PAISAJE).astype("int8")
    hechos = (yuc.groupby(["sp_id", "municipio", "anio", "origen", "paisaje", "lugar", "anp"], observed=True)
                 .size().rename("n").reset_index())
    assert hechos["n"].sum() == len(yuc), "se perdieron registros al agrupar"
    log["07_filas_hechos"] = len(hechos)
    for sp, nombre in PROTAGONISTAS.items():
        sid = int(esp.loc[esp["especie"] == sp, "sp_id"].iat[0])
        log[f"08_registros_{sp.split()[0].lower()}"] = int(hechos.loc[hechos["sp_id"] == sid, "n"].sum())

    # ---------- puntos para el mapa (coordenadas redondeadas a 0.02° ≈ 2 km: no se publica el sitio exacto)
    pts = yuc[yuc["especie"].isin(ANIMALES)].dropna(subset=["latitud", "longitud"]).copy()
    pts["lat"] = (pts["latitud"].astype(float) * 50).round() / 50
    pts["lon"] = (pts["longitud"].astype(float) * 50).round() / 50
    pts = pts[pts["lat"].between(19.4, 21.8) & pts["lon"].between(-90.6, -87.4)]
    puntos = pts.groupby(["sp_id", "lat", "lon", "municipio", "lugar"]).size().rename("n").reset_index()
    log["09_registros_con_coordenadas_animales_panel"] = int(puntos["n"].sum())

    # centro de cada municipio = promedio de las coordenadas de sus registros (para el cartograma)
    todos = yuc.dropna(subset=["latitud", "longitud"])
    centros = (todos.groupby("municipio")[["latitud", "longitud"]].mean().astype(float)
                    .rename(columns={"latitud": "lat", "longitud": "lon"}).reset_index())

    out.mkdir(parents=True, exist_ok=True)
    puntos.to_parquet(out / "puntos.parquet", index=False)
    centros.to_parquet(out / "centros_municipios.parquet", index=False)
    hechos.to_parquet(out / "registros.parquet", index=False)
    esp.to_parquet(out / "especies.parquet", index=False)
    (out / "etl_log.json").write_text(json.dumps(log, indent=2, ensure_ascii=False), encoding="utf-8")
    return log


if __name__ == "__main__":
    ruta = Path(sys.argv[1] if len(sys.argv) > 1 else "data/raw/mamiferos.sqlite")
    print(json.dumps(run(ruta, Path(__file__).resolve().parents[1] / "data" / "processed"), indent=2, ensure_ascii=False))
