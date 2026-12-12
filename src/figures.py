"""Gráficas del panel. Modo niños: grandes y simples. Modo maestros: más completas."""
import math

import numpy as np
import pandas as pd
import plotly.graph_objects as go

from src.data import MERIDA
from src.theme import (ESTADOS, FUENTE_TITULOS, LUGAR_COLOR, LUGARES, NARANJA, NIEBLA, PIZARRA, QUIEN,
                       QUIEN_COLOR, SECUENCIAL, SOL, TINTA)

CONFIG = {"displayModeBar": False}
COS_LAT = math.cos(math.radians(20.8))  # corrige la forma del mapa a la latitud de Yucatán


def vacia(texto: str = "No hay registros con estos filtros. Prueba quitar alguno.", alto: int = 300) -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(text=texto, x=0.5, y=0.5, xref="paper", yref="paper", showarrow=False,
                       font=dict(size=18, color=PIZARRA, family=FUENTE_TITULOS))
    fig.update_xaxes(visible=False)
    fig.update_yaxes(visible=False)
    fig.update_layout(height=alto)
    return fig


def _rgba(hex_: str, a: float) -> str:
    h = hex_.lstrip("#")
    return f"rgba({int(h[0:2], 16)},{int(h[2:4], 16)},{int(h[4:6], 16)},{a})"


def _contorno(fig: go.Figure, peninsula: dict, fondo: bool = True) -> None:
    """Dibuja Yucatán (y, apagados, Campeche y Quintana Roo) como fondo del mapa."""
    for feat in peninsula["features"]:
        es_yuc = feat["properties"]["name"].startswith("Yucat")
        for poly in feat["geometry"]["coordinates"]:
            anillo = np.array(poly[0])
            fig.add_trace(go.Scatter(
                x=anillo[:, 0], y=anillo[:, 1], mode="lines", fill="toself", hoverinfo="skip", showlegend=False,
                fillcolor=("#DDF1E3" if fondo else "#F3F8F5") if es_yuc else "#F1F3F5",
                line=dict(color=TINTA if es_yuc else NIEBLA, width=2.5 if es_yuc else 1)))


def _ejes_mapa(fig: go.Figure, alto: int) -> None:
    fig.update_xaxes(visible=False, range=[-90.55, -87.4])
    fig.update_yaxes(visible=False, range=[19.5, 21.75], scaleanchor="x", scaleratio=1 / COS_LAT)
    fig.update_layout(height=alto, margin=dict(l=0, r=0, t=0, b=0))


# ================================================================ MODO NIÑOS
def mapa_ninos(p: pd.DataFrame, peninsula: dict, municipio_sel) -> go.Figure:
    """Mapa de Yucatán: cada punto es un lugar donde lo vieron (coordenadas redondeadas a ~2 km)."""
    fig = go.Figure()
    _contorno(fig, peninsula)
    if not p.empty:
        g = (p.groupby(["lat", "lon", "lugar"], as_index=False)
              .agg(n=("n", "sum"), municipio=("municipio", lambda s: s.mode().iat[0])))
        for lugar, nombre in LUGARES.items():
            s = g[g["lugar"] == lugar]
            if s.empty:
                continue
            sel = s["municipio"].eq(municipio_sel) if municipio_sel else pd.Series(False, index=s.index)
            fig.add_trace(go.Scatter(
                x=s["lon"], y=s["lat"], mode="markers", name=nombre,
                marker=dict(size=(10 + 5 * np.sqrt(s["n"])).clip(upper=40), color=LUGAR_COLOR[lugar], opacity=0.85,
                            line=dict(color=np.where(sel, TINTA, "#FFFFFF"), width=np.where(sel, 3, 1.5))),
                customdata=np.stack([s["municipio"], s["n"]], axis=-1),
                hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]} veces<extra></extra>"))
    fig.add_trace(go.Scatter(x=[MERIDA[1]], y=[MERIDA[0]], mode="markers", showlegend=False, hoverinfo="skip",
                             marker=dict(symbol="star", size=28, color=SOL, line=dict(color=TINTA, width=2))))
    fig.add_annotation(x=MERIDA[1], y=MERIDA[0], ax=-80, ay=-60, text="<b>Mérida</b>", showarrow=True, arrowhead=0,
                       arrowwidth=2, arrowcolor=TINTA, bgcolor=SOL, bordercolor=TINTA, borderwidth=2, borderpad=5,
                       font=dict(family=FUENTE_TITULOS, size=20, color=TINTA))
    fig.add_annotation(x=-89.9, y=19.62, text="Campeche", showarrow=False, font=dict(color=PIZARRA, size=14))
    fig.add_annotation(x=-87.75, y=19.75, text="Quintana Roo", showarrow=False, font=dict(color=PIZARRA, size=14))
    fig.add_annotation(x=-89.0, y=21.62, text="Golfo de México", showarrow=False, font=dict(color="#7B93AD", size=15))
    _ejes_mapa(fig, 520)
    fig.update_layout(legend=dict(orientation="h", x=0.01, y=0.99, bgcolor="rgba(255,255,255,0.85)",
                                  font=dict(size=16, family=FUENTE_TITULOS), itemclick=False, itemdoubleclick=False))
    return fig


def pastel_lugar(d: pd.DataFrame, lugar_sel) -> go.Figure:
    v = d.groupby("lugar")["n"].sum().reindex(list(LUGARES), fill_value=0)
    v = v[v > 0]
    if v.empty:
        return vacia(alto=380)
    fig = go.Figure(go.Pie(
        labels=[LUGARES[i] for i in v.index], values=v.values, customdata=list(v.index), sort=False, direction="clockwise",
        marker=dict(colors=[LUGAR_COLOR[i] for i in v.index], line=dict(color="#FFFFFF", width=4)),
        pull=[0.08 if lugar_sel is not None and int(lugar_sel) == i else 0 for i in v.index],
        texttemplate="%{percent:.0%}", textposition="inside", insidetextorientation="horizontal",
        textfont=dict(family=FUENTE_TITULOS, size=26, color="#FFFFFF"),
        hovertemplate="<b>%{label}</b><br>%{value} veces<extra></extra>"))
    fig.update_layout(height=400, legend=dict(orientation="h", x=0.5, xanchor="center", y=-0.04,
                      font=dict(size=17, family=FUENTE_TITULOS), itemclick=False, itemdoubleclick=False),
                      margin=dict(l=8, r=8, t=8, b=8), uniformtext=dict(minsize=16, mode="hide"))
    return fig


def antes_ahora(d: pd.DataFrame) -> go.Figure:
    con = d[d["anio"] > 0]
    antes, ahora = int(con.loc[con["anio"] < 2010, "n"].sum()), int(con.loc[con["anio"] >= 2010, "n"].sum())
    fig = go.Figure(go.Bar(
        x=["Antes de 2010", "Desde 2010"], y=[antes, ahora], marker=dict(color=["#8FB8DE", NARANJA], cornerradius=14),
        text=[antes, ahora], textposition="outside", textfont=dict(family=FUENTE_TITULOS, size=34, color=TINTA),
        hovertemplate="%{x}: %{y} veces<extra></extra>", width=0.55, cliponaxis=False))
    fig.update_yaxes(visible=False, range=[0, max(antes, ahora, 1) * 1.3])
    fig.update_xaxes(tickfont=dict(family=FUENTE_TITULOS, size=20, color=TINTA), showline=False)
    fig.update_layout(height=380, margin=dict(l=8, r=8, t=16, b=40))
    return fig


def barras_animales(d: pd.DataFrame, a: pd.DataFrame, animal_sel) -> go.Figure:
    """¿Cuántas veces han visto a cada animal en Yucatán? Color = su estado actual."""
    v = d.groupby("sp_id")["n"].sum().reindex(a["sp_id"], fill_value=0)
    t = a.assign(n=v.values).iloc[::-1]
    nombres = [n[0].upper() + n[1:] for n in t["nombre"]]
    maximo = max(int(t["n"].max()), 1)
    fig = go.Figure()
    for clave, (etiqueta, color) in ESTADOS.items():
        s = t[t["estado"] == clave]
        if s.empty:
            continue
        fig.add_trace(go.Bar(
            y=[nombres[list(t["sp_id"]).index(x)] for x in s["sp_id"]], x=s["n"], orientation="h", name=etiqueta,
            marker=dict(color=color, cornerradius=10,
                        line=dict(color=[TINTA if x == animal_sel else color for x in s["sp_id"]],
                                  width=[4 if x == animal_sel else 0 for x in s["sp_id"]])),
            customdata=s["sp_id"], text=s["n"], textposition="outside", cliponaxis=False,
            textfont=dict(family=FUENTE_TITULOS, size=20, color=TINTA),
            hovertemplate="<b>%{y}</b><br>%{x} veces<extra></extra>"))
    for _, r in t.iterrows():
        nombre = r["nombre"][0].upper() + r["nombre"][1:]
        fig.add_layout_image(source=f"/assets/animales/{r['icono']}.svg", xref="x", yref="y", x=-maximo * 0.075, y=nombre,
                             sizex=maximo * 0.12, sizey=0.9, xanchor="center", yanchor="middle", layer="above")
    fig.update_xaxes(visible=False, range=[-maximo * 0.14, maximo * 1.15])
    fig.update_yaxes(tickfont=dict(family=FUENTE_TITULOS, size=18, color=TINTA), categoryorder="array",
                     categoryarray=nombres, ticks="", showline=False)
    fig.update_layout(height=560, barmode="overlay", bargap=0.3, margin=dict(l=8, r=30, t=8, b=8),
                      legend=dict(orientation="h", x=0, y=1.08, font=dict(size=16, family=FUENTE_TITULOS),
                                  itemclick=False, itemdoubleclick=False))
    return fig


MANCHA_ANTES, MANCHA_HOY = 21_103, 42_186   # ha, zona metropolitana de Mérida (UNAM, 2025)
CANCHA_HA = 0.105 * 0.068 * 100             # cancha de fútbol de 105 x 68 m = 0.714 ha


def mancha_urbana() -> go.Figure:
    la, lh = math.sqrt(MANCHA_ANTES), math.sqrt(MANCHA_HOY)
    fig = go.Figure()
    fig.add_shape(type="rect", x0=0, x1=lh, y0=0, y1=lh, fillcolor="#FBD3D3", line=dict(color="#EC4647", width=3))
    fig.add_shape(type="rect", x0=0, x1=la, y0=0, y1=la, fillcolor="#EC4647", line=dict(color="#EC4647", width=3))
    fig.add_annotation(x=la / 2, y=la / 2, text="<b>Antes</b>", showarrow=False, font=dict(family=FUENTE_TITULOS, size=24, color="#FFFFFF"))
    fig.add_annotation(x=(la + lh) / 2, y=(la + lh) / 2 + 10, text="<b>Hoy</b>", showarrow=False,
                       font=dict(family=FUENTE_TITULOS, size=24, color=TINTA))
    extra = (MANCHA_HOY - MANCHA_ANTES) / CANCHA_HA
    fig.add_annotation(x=lh + 10, y=lh * 0.55, xanchor="left", showarrow=False, align="left",
                       text=f"<b>¡El doble!</b><br>como <b>{extra / 1000:.0f} mil</b><br>canchas de<br>fútbol más",
                       font=dict(family=FUENTE_TITULOS, size=24, color=TINTA))
    fig.update_xaxes(visible=False, range=[-4, lh + 130])
    fig.update_yaxes(visible=False, range=[-4, lh + 4], scaleanchor="x", scaleratio=1)
    fig.update_layout(height=340, margin=dict(l=4, r=4, t=4, b=4))
    return fig


# ================================================================ MODO MAESTROS
def lineas(d: pd.DataFrame, a: pd.DataFrame) -> go.Figure:
    """Registros acumulados por año de cada animal elegido. Leyenda: punto de color + nombre."""
    con = d[d["anio"] >= 1900]
    if con.empty:
        return vacia(alto=460)
    anios = np.arange(1900, 2025)
    fig = go.Figure()
    maximo = 1
    for _, r in a[a["sp_id"].isin(con["sp_id"].unique())].iterrows():
        nombre = r["nombre"][0].upper() + r["nombre"][1:]
        s = con[con["sp_id"] == r["sp_id"]].groupby("anio")["n"].sum().reindex(anios, fill_value=0).cumsum()
        maximo = max(maximo, int(s.iat[-1]))
        fig.add_trace(go.Scatter(x=anios, y=s.values, mode="lines", name=nombre, legendgroup=nombre, showlegend=False,
                                 line=dict(color=r["color"], width=3),
                                 hovertemplate=f"<b>{nombre}</b><br>%{{x}}: %{{y}} registros acumulados<extra></extra>"))
        fig.add_trace(go.Scatter(x=[None], y=[None], mode="markers", name=f"{nombre} · {int(s.iat[-1])}", legendgroup=nombre,
                                 marker=dict(size=14, color=r["color"]), hoverinfo="skip"))
    fig.add_vline(x=2013, line=dict(color=PIZARRA, width=1.5, dash="dot"))
    fig.add_annotation(x=2013, y=1, yref="paper", text="NaturaLista llega (2013)", xanchor="right", yanchor="top",
                       showarrow=False, font=dict(color=PIZARRA, size=13))
    fig.update_xaxes(range=[1896, 2027], dtick=20, ticks="outside", ticklen=6, tickcolor="#FFFFFF")
    fig.update_yaxes(title=dict(text="registros acumulados", font=dict(size=13, color=PIZARRA)),
                     range=[-maximo * 0.04, maximo * 1.08], ticks="outside", ticklen=8, tickcolor="#FFFFFF")
    fig.update_layout(height=460, showlegend=True, margin=dict(l=8, r=8, t=8, b=8),
                      legend=dict(orientation="v", x=1.01, y=1, xanchor="left", font=dict(size=15, family=FUENTE_TITULOS),
                                  itemsizing="constant", tracegroupgap=6, title=dict(text="Animal · total", font=dict(size=13))))
    return fig


SIGNIFICADO = {
    "Científicos y museos": "Registros de biólogos en el campo y de ejemplares guardados en museos.",
    "Vecinos con celular": "Fotos que cualquier persona subió a la app NaturaLista.",
    "Libros y artículos": "Registros que vienen de publicaciones científicas.",
    "Ciudad y pueblos": "El registro se hizo donde hay casas, calles o pueblos (según INEGI).",
    "Campo y milpas": "El registro se hizo en cultivos, potreros o terrenos abiertos.",
    "Monte y selva": "El registro se hizo en selva, monte que vuelve a crecer, manglar o costa.",
    "Sin dato": "El registro no dice en qué tipo de lugar se hizo.",
    "Dentro de área protegida": "Dentro de una reserva o parque que la ley protege, como la Reserva Cuxtal.",
    "Fuera de áreas protegidas": "Fuera de cualquier reserva o parque protegido.",
}


def sankey(d: pd.DataFrame) -> go.Figure:
    """Quién registró → en qué lugar → ¿dentro de un área protegida?"""
    if d["n"].sum() == 0:
        return vacia(alto=420)
    nodos = [*QUIEN.values(), *LUGARES.values(), "Dentro de área protegida", "Fuera de áreas protegidas"]
    colores = [*QUIEN_COLOR.values(), *LUGAR_COLOR.values(), "#C99A00", NIEBLA]
    nq, nl = len(QUIEN), len(LUGARES)
    a1 = d.groupby(["quien", "lugar"])["n"].sum().reset_index()
    a2 = d.groupby(["lugar", "protegida"])["n"].sum().reset_index()
    src = list(a1["quien"]) + list(nq + a2["lugar"])
    dst = list(nq + a1["lugar"]) + list(nq + nl + (~a2["protegida"]).astype(int))
    val = list(a1["n"]) + list(a2["n"])
    donde = {0: "en ciudad y pueblos", 1: "en campo y milpas", 2: "en monte y selva"}
    frases = [f"{int(v)} registros hechos por {QUIEN[q].lower()} fueron {donde[l]}." if l in donde else
              f"{int(v)} registros hechos por {QUIEN[q].lower()} no dicen en qué tipo de lugar se hicieron."
              for q, l, v in zip(a1["quien"], a1["lugar"], a1["n"])]
    frases += [(f"De los registros {donde[l]}, " if l in donde else "De los registros sin tipo de lugar, ")
               + f"{int(v)} están {'dentro de un área protegida' if p else 'fuera de las áreas protegidas'}."
               for l, p, v in zip(a2["lugar"], a2["protegida"], a2["n"])]
    fig = go.Figure(go.Sankey(
        arrangement="fixed",
        node=dict(label=nodos, color=colores, pad=18, thickness=22, line=dict(color="#FFFFFF", width=1),
                  customdata=[f"{n}: {SIGNIFICADO[n]}" for n in nodos],
                  hovertemplate="<b>%{label}</b> · %{value} registros<br>%{customdata}<extra></extra>"),
        link=dict(source=src, target=dst, value=val, color=[_rgba(colores[s], 0.35) for s in src], customdata=frases,
                  hovertemplate="%{customdata}<extra></extra>")))
    fig.update_layout(height=420, font=dict(size=14), margin=dict(l=8, r=8, t=8, b=8))
    return fig


def datos_aluvial(d: pd.DataFrame, a: pd.DataFrame) -> pd.DataFrame:
    """Filas del diagrama aluvial (una por animal × época × lugar). También se usan para explicar un clic."""
    t = d.copy()
    t["epoca"] = pd.cut(t["anio"], [-10, 0, 1999, 2015, 2100], labels=["Sin año", "Antes de 2000", "2000–2015", "Desde 2016"]).astype(str)
    t["lugar_n"] = t["lugar"].map(LUGARES)
    nombres = a.set_index("sp_id")["nombre"]
    t["animal"] = t["sp_id"].map(nombres)
    return t.groupby(["sp_id", "animal", "epoca", "lugar_n"], observed=True)["n"].sum().reset_index()


def explicar_aluvial(g: pd.DataFrame, filas: list[int]) -> str:
    s = g.iloc[[i for i in filas if i < len(g)]]
    if s.empty:
        return ""
    total = int(s["n"].sum())
    partes = []
    epocas = {"Antes de 2000": "registrados antes de 2000", "2000–2015": "registrados entre 2000 y 2015",
              "Desde 2016": "registrados desde 2016", "Sin año": "que no tienen año"}
    for col in ("animal", "epoca", "lugar_n"):
        valores = s[col].unique()
        if len(valores) == 1:
            v = str(valores[0])
            partes.append({"animal": f"del {v}" if not v.startswith("ardilla") else f"de la {v}",
                           "epoca": epocas.get(v, v), "lugar_n": f"en {v.lower()}"}[col])
    return f"Esta banda junta {total} registros " + ", ".join(partes) + "."


def aluvial(d: pd.DataFrame, a: pd.DataFrame) -> go.Figure:
    """Diagrama aluvial: época del registro → tipo de lugar → animal."""
    if d["n"].sum() == 0:
        return vacia(alto=460)
    g = datos_aluvial(d, a)
    nombres = a.set_index("sp_id")["nombre"]
    orden = [s for s in a["sp_id"] if s in set(g["sp_id"])]
    idx = {s: k for k, s in enumerate(orden)}
    colores = a.set_index("sp_id").loc[orden, "color"].tolist()
    escala = [[k / max(len(orden) - 1, 1), c] for k, c in enumerate(colores)] if len(orden) > 1 else [[0, colores[0]], [1, colores[0]]]
    fig = go.Figure(go.Parcats(
        dimensions=[dict(label="Época", values=g["epoca"], categoryorder="array",
                         categoryarray=["Antes de 2000", "2000–2015", "Desde 2016", "Sin año"]),
                    dict(label="Lugar", values=g["lugar_n"], categoryorder="array", categoryarray=list(LUGARES.values())),
                    dict(label="Animal", values=g["animal"], categoryorder="array", categoryarray=[nombres[s] for s in orden])],
        counts=g["n"], line=dict(color=g["sp_id"].map(idx), colorscale=escala, shape="hspline"),
        labelfont=dict(family=FUENTE_TITULOS, size=15, color=TINTA), tickfont=dict(size=13, color=TINTA),
        hoveron="color", hovertemplate="%{count} registros (%{probability:.0%} del total)<br>Toca para ver qué significa<extra></extra>",
        arrangement="freeform"))
    fig.update_layout(height=460, margin=dict(l=130, r=220, t=34, b=10))
    return fig


def treemap(d: pd.DataFrame, a: pd.DataFrame, municipio_sel) -> go.Figure:
    """Mapa de árbol: animal → municipio."""
    g = d.groupby(["sp_id", "municipio"])["n"].sum().reset_index()
    g = g[g["n"] > 0]
    if g.empty:
        return vacia(alto=440)
    info = a.set_index("sp_id")
    ids, labels, parents, values, colors = [], [], [], [], []
    for sp, s in g.groupby("sp_id"):
        nombre = info.loc[sp, "nombre"]
        ids.append(nombre); labels.append(nombre); parents.append(""); values.append(int(s["n"].sum())); colors.append(info.loc[sp, "color"])
        for _, r in s.iterrows():
            ids.append(f"{nombre}/{r['municipio']}"); labels.append(r["municipio"]); parents.append(nombre)
            values.append(int(r["n"])); colors.append(TINTA if r["municipio"] == municipio_sel else _rgba(info.loc[sp, "color"], 0.55))
    fig = go.Figure(go.Treemap(
        ids=ids, labels=labels, parents=parents, values=values, branchvalues="total", level="",
        marker=dict(colors=colors, line=dict(color="#FFFFFF", width=2)), maxdepth=2,
        texttemplate="<b>%{label}</b><br>%{value}",
        textfont=dict(family=FUENTE_TITULOS, size=15, color=["#FFFFFF" if c == TINTA else TINTA for c in colors]),
        hovertemplate="<b>%{label}</b><br>%{value} registros<extra></extra>"))
    fig.update_layout(height=440, margin=dict(l=4, r=4, t=4, b=4), uirevision=f"tm-{municipio_sel}-{len(ids)}")
    return fig


def cartograma(d: pd.DataFrame, centros: pd.DataFrame, peninsula: dict, municipio_sel) -> go.Figure:
    """Cartograma de Dorling: un círculo por municipio, en su lugar aproximado, con área = registros."""
    g = d.groupby("municipio").agg(n=("n", "sum")).join(
        d[d["lugar"] == 0].groupby("municipio")["n"].sum().rename("ciudad")).fillna(0).reset_index()
    g = g[g["n"] > 0].merge(centros, on="municipio")
    if g.empty:
        return vacia(alto=460)
    g["pct"] = 100 * g["ciudad"] / g["n"]
    x = g["lon"].to_numpy() * COS_LAT
    y = g["lat"].to_numpy().copy()
    x0, y0 = x.copy(), y.copy()
    r = 0.34 * np.sqrt(g["n"].to_numpy() / g["n"].max())
    r = np.maximum(r, 0.035)
    for _ in range(600):  # separa los círculos que se enciman y los regresa poco a poco a su lugar
        dx = x[:, None] - x[None, :]
        dy = y[:, None] - y[None, :]
        dist = np.hypot(dx, dy) + 1e-9
        traslape = (r[:, None] + r[None, :] + 0.008) - dist
        np.fill_diagonal(traslape, 0)
        traslape = np.clip(traslape, 0, None)
        x += 0.5 * (traslape * dx / dist).sum(axis=1)
        y += 0.5 * (traslape * dy / dist).sum(axis=1)
        x += 0.02 * (x0 - x)
        y += 0.02 * (y0 - y)
    bins = np.clip((g["pct"].to_numpy() / 20).astype(int), 0, 4)
    fig = go.Figure()
    for feat in peninsula["features"]:
        if feat["properties"]["name"].startswith("Yucat"):
            for poly in feat["geometry"]["coordinates"]:
                an = np.array(poly[0])
                fig.add_trace(go.Scatter(x=an[:, 0] * COS_LAT, y=an[:, 1], mode="lines", fill="toself", fillcolor="#F3F6F9",
                                         line=dict(color=NIEBLA, width=1), hoverinfo="skip", showlegend=False))
    for i in range(len(g)):
        sel = g["municipio"].iat[i] == municipio_sel
        fig.add_shape(type="circle", x0=x[i] - r[i], x1=x[i] + r[i], y0=y[i] - r[i], y1=y[i] + r[i],
                      fillcolor=SECUENCIAL[bins[i]], line=dict(color=TINTA if sel else "#FFFFFF", width=3 if sel else 1.5))
    fig.add_trace(go.Scatter(x=x, y=y, mode="markers", marker=dict(size=14, opacity=0), showlegend=False,
                             customdata=np.stack([g["municipio"], g["n"], g["pct"].round()], axis=-1),
                             hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]} registros<br>%{customdata[2]} % en ciudad y pueblos<extra></extra>"))
    top = np.argsort(-g["n"].to_numpy())[:6]
    for i in top:
        fig.add_annotation(x=x[i], y=y[i], text=f"<b>{g['municipio'].iat[i]}</b>", showarrow=False,
                           font=dict(family=FUENTE_TITULOS, size=13, color=TINTA if bins[i] < 3 else "#FFFFFF"))
    for k, c in enumerate(SECUENCIAL):  # leyenda
        fig.add_shape(type="rect", xref="paper", yref="paper", x0=0.02 + k * 0.1, x1=0.11 + k * 0.1, y0=0.03, y1=0.07,
                      fillcolor=c, line=dict(color="#FFFFFF", width=1))
        fig.add_annotation(xref="paper", yref="paper", x=0.065 + k * 0.1, y=0.0, text=f"{k * 20}–{k * 20 + 20}",
                           showarrow=False, font=dict(size=11, color=PIZARRA), yanchor="top")
    fig.add_annotation(xref="paper", yref="paper", x=0.02, y=0.1, xanchor="left", text="% de registros en ciudad y pueblos (0 a 100)",
                       showarrow=False, font=dict(size=12, color=TINTA))
    fig.update_xaxes(visible=False, range=[-90.6 * COS_LAT, -87.4 * COS_LAT])
    fig.update_yaxes(visible=False, range=[19.4, 21.8], scaleanchor="x", scaleratio=1)
    fig.update_layout(height=540, margin=dict(l=0, r=0, t=0, b=24))
    return fig
