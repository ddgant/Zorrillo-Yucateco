"""Interacción: un solo estado de filtros (dcc.Store) que leen el modo niños y el modo maestros."""
import json
from pathlib import Path
from urllib.parse import quote

from dash import ALL, Input, Output, State, ctx, html, no_update

from src import figures as fg
from src.data import aplicar_filtros, alternar, animales, cargar, filtros_iniciales
from src.theme import ESTADOS, LUGARES


def _mayus(t: str) -> str:
    return t[0].upper() + t[1:]


def _del(nombre: str) -> str:
    return f"de la {nombre}" if nombre.startswith("ardilla") else f"del {nombre}"


def nuevo_estado(f: dict, origen, valor) -> dict:
    """Traduce un clic o un cambio de control en el nuevo estado. Función pura: se prueba sin navegador."""
    if origen == "btn-reiniciar":
        return {**filtros_iniciales(), "modo": f.get("modo", "ninos")}
    if origen == "rb-modo":
        return {**f, "modo": valor, "municipio": None}
    if isinstance(origen, dict) and origen.get("type") == "animal":
        return {**f, "animal": int(origen["sp"]), "municipio": None}
    if isinstance(origen, dict) and origen.get("type") == "chip":
        return {**f, origen["clave"]: None}
    if origen == "dd-animales":
        return {**f, "animales": [int(v) for v in (valor or [])] or f["animales"]}
    if origen == "dd-lugar":
        return {**f, "lugar": valor}
    if valor is None:
        return f
    pt = valor["points"][0]
    if origen == "g-n-mapa":
        return alternar(f, "municipio", pt["customdata"][0]) if pt.get("customdata") else f
    if origen == "g-n-pastel":
        return alternar(f, "lugar", int(pt["customdata"] if not isinstance(pt["customdata"], list) else pt["customdata"][0]))
    if origen == "g-n-barras":
        return {**f, "animal": int(pt["customdata"]), "municipio": None}
    if origen == "g-m-treemap":
        etiqueta, ident = pt.get("label"), pt.get("id") or ""
        return alternar(f, "municipio", etiqueta) if "/" in ident else f
    if origen == "g-m-carto":
        return alternar(f, "municipio", pt["customdata"][0]) if pt.get("customdata") else f
    return f


def registrar(app) -> None:
    hechos, especies, puntos, centros, peninsula = cargar()
    a = animales()

    @app.callback(
        Output("filtros", "data"), Output("dd-animales", "value"), Output("dd-lugar", "value"),
        Input("rb-modo", "value"),
        Input({"type": "animal", "sp": ALL}, "n_clicks"),
        Input({"type": "chip", "clave": ALL}, "n_clicks"),
        Input("btn-reiniciar", "n_clicks"),
        Input("g-n-mapa", "clickData"), Input("g-n-pastel", "clickData"), Input("g-n-barras", "clickData"),
        Input("g-m-treemap", "clickData"), Input("g-m-carto", "clickData"),
        Input("dd-animales", "value"), Input("dd-lugar", "value"),
        State("filtros", "data"),
        prevent_initial_call=True,
    )
    def actualizar(modo, _an, _ch, _re, c_mapa, c_pastel, c_barras, c_tree, c_carto, dd_an, dd_lu, f):
        origen = ctx.triggered_id
        if isinstance(origen, dict) or origen == "btn-reiniciar":
            if not ctx.triggered or not ctx.triggered[0]["value"]:  # botón recién dibujado, sin clic
                return no_update, no_update, no_update
            nuevo = nuevo_estado(f, origen, None)
        else:
            valores = {"rb-modo": modo, "g-n-mapa": c_mapa, "g-n-pastel": c_pastel, "g-n-barras": c_barras,
                       "g-m-treemap": c_tree, "g-m-carto": c_carto, "dd-animales": dd_an, "dd-lugar": dd_lu}
            nuevo = nuevo_estado(f, origen, valores.get(origen))
        return nuevo, nuevo["animales"], nuevo["lugar"]

    @app.callback(
        Output("explica", "style"), Output("explica-texto", "children"),
        Input("g-m-sankey", "clickData"), Input("g-m-aluvial", "clickData"), Input("btn-cerrar-explica", "n_clicks"),
        State("filtros", "data"),
        prevent_initial_call=True,
    )
    def explicar(c_sankey, c_aluvial, _cerrar, f):
        """Al tocar un flujo o un bloque, abre una ventanita con lo que significa."""
        origen = ctx.triggered_id
        oculto, visible = {"display": "none"}, {"display": "block"}
        texto = ""
        if origen == "g-m-sankey" and c_sankey:
            pt = c_sankey["points"][0]
            texto = pt.get("customdata") or ""
            etiqueta = pt.get("label")
            if not texto and etiqueta in fg.SIGNIFICADO:  # un bloque (nodo)
                texto = f"{etiqueta} ({int(pt.get('value') or 0)} registros): {fg.SIGNIFICADO[etiqueta]}"
        elif origen == "g-m-aluvial" and c_aluvial:
            filas = [p["pointNumber"] for p in c_aluvial["points"] if p.get("pointNumber") is not None]
            sel = a[a["sp_id"].isin(f["animales"])]
            g = fg.datos_aluvial(aplicar_filtros(hechos, {**f, "modo": "maestros"}), sel)
            texto = fg.explicar_aluvial(g, filas)
        return (visible, texto) if texto else (oculto, no_update)

    @app.callback(
        Output("contenedor-ninos", "style"), Output("contenedor-maestros", "style"),
        Output("chips", "children"),
        Output({"type": "animal", "sp": ALL}, "className"),
        Output("ficha", "children"), Output("foto-real", "children"),
        Output("g-n-mapa", "figure"), Output("frase-mapa", "children"),
        Output("g-n-pastel", "figure"), Output("frase-pastel", "children"),
        Output("g-n-antes", "figure"), Output("frase-antes", "children"),
        Output("g-n-barras", "figure"), Output("frase-barras", "children"),
        Output("dato-cuxtal", "children"),
        Output("g-m-lineas", "figure"), Output("g-m-sankey", "figure"), Output("g-m-aluvial", "figure"),
        Output("g-m-treemap", "figure"), Output("g-m-carto", "figure"),
        Output("frase-m-treemap", "children"), Output("frase-m-carto", "children"),
        Output("frase-m-lineas", "children"), Output("frase-m-sankey", "children"),
        Input("filtros", "data"),
    )
    def render(f):
        ninos = f.get("modo", "ninos") == "ninos"
        visible, oculto = {"display": "block"}, {"display": "none"}
        info = a.set_index("sp_id")
        animal = info.loc[int(f["animal"])]

        chips = []
        if ninos:
            chips.append(html.Span(_mayus(animal["nombre"]), className="chip chip-fijo"))
        else:
            chips.append(html.Span(f"{len(f['animales'])} animales", className="chip chip-fijo"))
        for clave, txt in (("municipio", lambda v: f"Municipio: {v}"), ("lugar", lambda v: f"Lugar: {LUGARES[int(v)]}")):
            if f.get(clave) is not None:
                chips.append(html.Button([txt(f[clave]), html.Span(" ×", **{"aria-hidden": "true"})],
                                         id={"type": "chip", "clave": clave}, n_clicks=0, className="chip", title="Quitar"))
        clases = ["carta-animal activa" if int(s) == int(f["animal"]) else "carta-animal" for s in a["sp_id"]]

        sin = no_update
        if ninos:
            fk = {**f, "modo": "ninos"}
            d = aplicar_filtros(hechos, fk)
            d_mapa = aplicar_filtros(puntos, fk, {"municipio"})
            d_pastel = aplicar_filtros(hechos, fk, {"lugar"})
            d_barras = aplicar_filtros(hechos, fk, {"animal"})
            salida_ninos = (
                _ficha(animal, hechos), _foto_real(animal),
                fg.mapa_ninos(d_mapa, peninsula, f.get("municipio")), _frase_mapa(d_mapa, f),
                fg.pastel_lugar(d_pastel, f.get("lugar")), _frase_pastel(d_pastel),
                fg.antes_ahora(d), _frase_antes(d),
                fg.barras_animales(d_barras, a, int(f["animal"])), _frase_barras(a),
                _dato_cuxtal(animal, hechos),
            )
            salida_maestros = (sin,) * 9
        else:
            fm = {**f, "modo": "maestros"}
            sel = a[a["sp_id"].isin(f["animales"])]
            d = aplicar_filtros(hechos, fm)
            salida_ninos = (sin,) * 11
            d_mun = aplicar_filtros(hechos, fm, {"municipio"})
            salida_maestros = (
                fg.lineas(d, sel), fg.sankey(d), fg.aluvial(d, sel),
                fg.treemap(d_mun, sel, f.get("municipio")),
                fg.cartograma(d_mun, centros, peninsula, f.get("municipio")),
                _frase_m_treemap(d_mun), _frase_m_carto(d_mun), _frase_m_lineas(d), _frase_m_sankey(d),
            )
        return (visible if ninos else oculto, oculto if ninos else visible, chips, clases,
                *salida_ninos, *salida_maestros)


# ------------------------------------------------------------------ foto real del animal
FOTOS = Path(__file__).resolve().parents[1] / "assets" / "fotos"


def _foto_real(animal):
    """Foto real del animal: en línea (campo url de creditos.json) o local (assets/fotos/<icono>.jpg)."""
    clave, nombre = animal["icono"], animal["nombre"]
    naturalista = f"https://www.naturalista.mx/taxa/search?q={quote(animal['especie'])}"
    try:
        creditos = json.loads((FOTOS / "creditos.json").read_text(encoding="utf-8")).get(clave, {})
    except (OSError, ValueError):
        creditos = {}
    src = creditos.get("url") or (f"/assets/fotos/{clave}.jpg" if (FOTOS / f"{clave}.jpg").exists() else "")
    titulo = html.P(f"Así se ve un {nombre} de verdad" if not nombre.startswith("ardilla") else f"Así se ve una {nombre} de verdad",
                    className="foto-titulo")
    if src:
        credito = " · ".join(x for x in (creditos.get("autor"), creditos.get("licencia")) if x)
        pie = []
        if credito:
            pie = ["Foto: ", html.A(credito, href=creditos["enlace"], target="_blank", rel="noopener") if creditos.get("enlace") else credito]
        nota = html.P(creditos["nota"], className="foto-nota") if creditos.get("nota") else None
        return [html.Img(src=src, alt=f"Foto real de {nombre}", className="foto-img"),
                html.Div(className="foto-texto", children=[titulo, nota, html.P(pie, className="foto-pie") if pie else None,
                    html.A("Ver más fotos en NaturaLista ↗", href=naturalista, target="_blank", rel="noopener", className="foto-mas")])]
    return [html.Div(className="foto-texto", children=[
        html.P(f"Pronto agregaremos una foto del {nombre}. Mientras, mira las que han subido sus vecinos.", className="foto-titulo"),
        html.A("Ver las fotos que hay en NaturaLista ↗", href=naturalista, target="_blank", rel="noopener", className="foto-mas")])]


# ------------------------------------------------------------------ piezas de texto escritas con los datos
def _ficha(animal, hechos):
    etiqueta, color = ESTADOS[animal["estado"]]
    d = hechos[hechos["sp_id"] == animal.name]
    merida = int(d.loc[d["municipio"] == "Mérida", "n"].sum())
    solo = "¡Sí! Sólo en la península" if animal["endemica_peninsula"] else "No, también vive en otros lugares"
    return [
        html.Img(src=f"/assets/animales/{animal['icono']}.svg", alt="", className="ficha-icono"),
        html.Div(className="ficha-datos", children=[
            html.H3(_mayus(animal["nombre"])),
            html.P(html.I(animal["especie"]), className="ficha-cientifico"),
            html.Div(className="ficha-tiles", children=[
                html.Div(className="tile", children=[html.Span(f"{int(d['n'].sum()):,}", className="tile-num"),
                                                     html.Span("veces visto en Yucatán")]),
                html.Div(className="tile", children=[html.Span(str(merida), className="tile-num"), html.Span("en Mérida")]),
                html.Div(className="tile", children=[html.Span(solo, className="tile-texto"), html.Span("¿Sólo vive aquí?")]),
                html.Div(className="tile tile-estado", style={"borderColor": color}, children=[
                    html.Span(etiqueta, className="tile-texto", style={"color": color}), html.Span("Su estado hoy")]),
            ]),
        ]),
    ]


def _frase_mapa(p, f) -> str:
    total = int(p["n"].sum())
    if total == 0:
        return "No hay registros con estos filtros."
    mer = int(p.loc[p["municipio"] == "Mérida", "n"].sum())
    k = p.loc[p["n"] > 0, "municipio"].nunique()
    if f.get("municipio"):
        n = int(p.loc[p["municipio"] == f["municipio"], "n"].sum())
        return f"En {f['municipio']} lo han visto {n} veces."
    mer_txt = f"En Mérida, {mer} veces." if mer else "En Mérida no lo han registrado."
    return f"Lo han visto en {k} municipios. {mer_txt}"


def _frase_pastel(d) -> str:
    total = d["n"].sum()
    if total == 0:
        return "No hay registros con estos filtros."
    return f"{100 * d.loc[d['lugar'] == 0, 'n'].sum() / total:.0f} % de las veces fue en ciudades y pueblos."


def _frase_antes(d) -> str:
    con = d[d["anio"] > 0]
    if con.empty:
        return "Estos registros no tienen año."
    antes, ahora = int(con.loc[con["anio"] < 2010, "n"].sum()), int(con.loc[con["anio"] >= 2010, "n"].sum())
    if ahora == 0:
        return f"¡No lo han registrado desde {int(con['anio'].max())}!"
    if antes == 0:
        return f"Todos sus registros son desde 2010: {ahora}."
    return f"Desde 2010 lo han visto {ahora} veces. Antes, sólo {antes}."


def _frase_barras(a) -> str:
    sin = a[a["estado"] == "sin_evaluar"]
    return f"Los {len(sin)} que sólo viven en la península (morado): nadie los ha evaluado todavía."


def _dato_cuxtal(animal, hechos):
    d = hechos[(hechos["sp_id"] == animal.name) & (hechos["municipio"] == "Mérida")]
    n = int(d.loc[d["anp"] == "Reserva Cuxtal", "n"].sum())
    if not len(d):
        return [html.Span("0", className="dato-num"), html.Span(f"registros {_del(animal['nombre'])} en Mérida")]
    return [html.Span(f"{n} de {int(d['n'].sum())}", className="dato-num"),
            html.Span(f"registros {_del(animal['nombre'])} en Mérida son en la Reserva Cuxtal")]


# ------------------------------------------------------------------ frases de la vista de maestros
def _frase_m_treemap(d) -> str:
    total = int(d["n"].sum())
    if total == 0:
        return "No hay registros con estos filtros."
    v = d.groupby("municipio")["n"].sum().sort_values(ascending=False)
    return (f"{total:,} registros de {d['sp_id'].nunique()} animales en {int((v > 0).sum())} municipios. "
            f"{v.index[0]} concentra {100 * v.iat[0] / total:.0f} %.")


def _frase_m_carto(d) -> str:
    v = d.groupby("municipio")["n"].sum().sort_values(ascending=False)
    if v.empty or v.iat[0] == 0:
        return "No hay registros con estos filtros."
    top = v.index[0]
    t = d[d["municipio"] == top]
    return (f"{top} tiene más registros ({int(v.iat[0])}); "
            f"{100 * t.loc[t['lugar'] == 0, 'n'].sum() / t['n'].sum():.0f} % de ellos fueron en ciudad y pueblos.")


def _frase_m_lineas(d) -> str:
    con = d[d["anio"] > 0]
    if con.empty:
        return "Estos registros no tienen año."
    return f"{100 * con.loc[con['anio'] >= 2013, 'n'].sum() / con['n'].sum():.0f} % de los registros con año son de 2013 en adelante."


def _frase_m_sankey(d) -> str:
    total = d["n"].sum()
    if total == 0:
        return "No hay registros con estos filtros."
    return (f"{100 * d.loc[d['quien'] == 1, 'n'].sum() / total:.0f} % los hicieron vecinos con celular y sólo "
            f"{100 * d.loc[d['protegida'], 'n'].sum() / total:.0f} % están dentro de un área protegida.")
