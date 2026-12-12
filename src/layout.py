"""Estructura de la página: barra superior con el interruptor Niños / Maestros y los dos modos."""
from dash import dcc, html

from src import figures as fg
from src.data import animales, filtros_iniciales
from src.theme import ESTADOS, LUGARES


def seccion(num: str, titulo: str, *hijos, clase: str = "") -> html.Section:
    return html.Section(className=f"seccion {clase}", children=[
        html.Div(className="sec-cabeza", children=[html.Span(num, className="sec-num"), html.H2(titulo)]),
        *hijos,
    ])


def grafica(gid: str, frase_id: str | None = None, ayuda: str | None = None, figura=None) -> html.Div:
    return html.Div(className="tarjeta", children=[
        html.P(id=frase_id, className="frase") if frase_id else None,
        dcc.Graph(id=gid, config=fg.CONFIG, figure=figura or {}, className="grafica"),
        html.P(ayuda, className="ayuda") if ayuda else None,
    ])


def boton_animal(r) -> html.Button:
    etiqueta, color = ESTADOS[r.estado]
    return html.Button(id={"type": "animal", "sp": int(r.sp_id)}, n_clicks=0, className="carta-animal", children=[
        html.Img(src=f"/assets/animales/{r.icono}.svg", alt="", className="carta-icono"),
        html.Span(r.nombre[0].upper() + r.nombre[1:], className="carta-nombre"),
        html.Span(etiqueta, className="insignia", style={"background": color}),
    ])


def modo_ninos() -> html.Div:
    a = animales()
    return html.Div(className="modo modo-ninos", children=[
        html.Header(className="portada", children=[
            html.Div(className="portada-texto", children=[
                html.H1(["¿Ya conoces al ", html.Span("zorrillo manchado", className="resalta"), " yucateco?"]),
                html.P("Herramienta interactiva para enseñar a todas las niñas y niños yucatecos de primaria y secundaria.",
                       className="portada-entrada"),
                html.A("¡Empecemos! ↓", href="#elige", className="boton-grande"),
            ]),
            html.Div(className="portada-zorrillo", children=[
                html.Img(src="/assets/zorrillo.svg", alt="Un zorrillo manchado parado de manos", className="svg-zorrillo"),
                html.P("¡Así avisa que va a rociar!", className="globo"),
            ]),
        ]),
        seccion("1", "Elige un animal", html.Div(className="cartas", children=[boton_animal(r) for r in a.itertuples()]),
                html.Div(id="foto-real", className="foto-real"), clase="sec-elige"),
        seccion("2", "Su ficha", html.Div(id="ficha", className="ficha")),
        seccion("3", "¿Dónde lo han visto?",
                grafica("g-n-mapa", "frase-mapa", "Cada punto es un lugar donde lo vieron. Toca un punto para ver sólo ese municipio."),
                clase="sec-menta"),
        seccion("4", "¿En qué lugar y cuándo?", html.Div(className="rejilla-2", children=[
            grafica("g-n-pastel", "frase-pastel", "Toca un color para ver sólo ese lugar."),
            grafica("g-n-antes", "frase-antes"),
        ])),
        seccion("5", "¿Y los demás animales?",
                grafica("g-n-barras", "frase-barras", "Toca una barra para cambiar de animal."), clase="sec-menta"),
        seccion("6", "Mérida crece",
            html.Div(className="rejilla-2", children=[
            html.Div(className="tarjeta", children=[
                html.P("En unos 20 años, la ciudad creció al doble. Donde había monte, ahora hay casas.", className="frase frase-fija"),
                dcc.Graph(figure=fg.mancha_urbana(), config=fg.CONFIG, className="grafica"),
                html.P("Fuente: UNAM (2025). Mancha urbana: 21,103 ha antes y 42,186 ha hoy.", className="ayuda fuente"),
            ]),
            html.Div(className="tarjeta tarjeta-cuxtal", children=[
                html.H3("La Reserva Cuxtal"),
                html.P("Es la selva protegida más grande de Mérida, al sur de la ciudad. Ahí viven muchos de estos animales, "
                       "pero también ahí están cortando árboles."),
                html.Div(id="dato-cuxtal", className="dato-grande"),
            ]),
        ])),
        seccion("7", "Démosles voz", html.Div(className="conclusion", children=[
            html.P("Protejamos a los animales que nos heredaron nuestros antepasados mayas. Si los ves, regístralos: "
                   "así les daremos voz a quienes no la tienen ante el crecimiento de fraccionamientos que los desplaza.",
                   className="conclusion-texto"),
            html.Figure(className="satelite", children=[
                html.Img(src="/assets/merida_1990_2020.jpg",
                         alt="Mérida vista desde satélite en 1990 y en 2020: la mancha gris de la ciudad crece sobre el monte verde",
                         className="satelite-img"),
                html.Figcaption("Mérida en 1990 y en 2020. Lo gris es ciudad; lo verde, monte. Imágenes satelitales de Google Earth.",
                                className="ayuda fuente"),
            ]),
        ])),
        seccion("8", "¿Qué puedes hacer tú?", html.Div(className="acciones", children=[
            html.Div(className="accion", children=[html.Span("📷", className="accion-icono", **{"aria-hidden": "true"}),
                                                   html.P("Si lo ves, tómale foto de lejos y súbela a NaturaLista con un adulto.")]),
            html.Div(className="accion", children=[html.Span("✋", className="accion-icono", **{"aria-hidden": "true"}),
                                                   html.P("No lo toques ni lo persigas.")]),
            html.Div(className="accion", children=[html.Span("🐶", className="accion-icono", **{"aria-hidden": "true"}),
                                                   html.P("Perros y gatos en casa y vacunados.")]),
            html.Div(className="accion", children=[html.Span("🌳", className="accion-icono", **{"aria-hidden": "true"}),
                                                   html.P("Cuida el monte: planta árboles de la región.")]),
        ]), html.P("Lo que no conocemos, no lo cuidamos.", className="cierre"), clase="sec-menta"),
    ])


def capitulo_m(num: str, titulo: str, entrada: str, *hijos, tecnico: str) -> html.Section:
    """Capítulo de la vista de maestros: la misma historia que la de niños, con más detalle técnico."""
    return html.Section(className="cap-m", children=[
        html.Div(className="sec-cabeza", children=[html.Span(num, className="sec-num"), html.H2(titulo)]),
        html.P(entrada, className="cap-m-entrada"),
        *hijos,
        html.Div(className="tecnico", children=[html.Span("Dato técnico", className="tecnico-etq"), html.P(tecnico)]),
    ])


def tarjeta_m(titulo: str, gid: str, frase_id: str, ayuda: str, figura=None) -> html.Div:
    return html.Div(className="tarjeta", children=[
        html.H3(titulo),
        html.P(id=frase_id, className="frase frase-m") if frase_id else None,
        dcc.Graph(id=gid, config=fg.CONFIG, figure=figura or {}, className="grafica"),
        html.P(ayuda, className="ayuda"),
    ])


def modo_maestros() -> html.Div:
    a = animales()
    opciones = [{"label": n[0].upper() + n[1:], "value": int(s)} for s, n in zip(a["sp_id"], a["nombre"])]
    return html.Div(className="modo modo-maestros", children=[
        html.Div(className="maestros-cabeza", children=[
            html.H1("Vista para maestras y maestros"),
            html.P("La misma historia que ven las niñas y los niños, contada con gráficas más completas y los datos técnicos "
                   "para explicarla en clase. Elige animales y un tipo de lugar; toca un municipio en el mapa de árbol o en el "
                   "cartograma para filtrar todo."),
            html.Div(className="controles", children=[
                html.Div(className="control", children=[html.Label("Animales", htmlFor="dd-animales"),
                    dcc.Dropdown(id="dd-animales", options=opciones, value=filtros_iniciales()["animales"], multi=True,
                                 clearable=False)]),
                html.Div(className="control control-chico", children=[html.Label("Tipo de lugar", htmlFor="dd-lugar"),
                    dcc.Dropdown(id="dd-lugar", options=[{"label": v, "value": k} for k, v in LUGARES.items()],
                                 value=None, placeholder="Todos")]),
            ]),
        ]),
        capitulo_m("1", "¿Quiénes son y dónde viven?",
            "Tres de los ocho animales sólo existen en la península de Yucatán. El mapa de árbol muestra en qué municipios se "
            "registra cada uno.",
            tarjeta_m("Mapa de árbol · animal y municipio", "g-m-treemap", "frase-m-treemap",
                      "El área de cada rectángulo es el número de registros. Toca un municipio para filtrar todo el panel."),
            tecnico="Endémico de la península = especie que el SNIB marca como endémica y que tiene al menos 99 % de sus registros "
                    "nacionales en Yucatán, Campeche y Quintana Roo. El zorrillo manchado yucateco (Spilogale yucatanensis) fue "
                    "descrito en 1938 como subespecie y se reconoció como especie en 2021."),
        capitulo_m("2", "¿Dónde se concentran los registros?",
            "Cada círculo es un municipio, colocado cerca de su lugar real. Entre más grande, más registros; entre más rojo, "
            "más registros en ciudad y pueblos.",
            tarjeta_m("Cartograma · un círculo por municipio", "g-m-carto", "frase-m-carto",
                      "Toca un círculo para filtrar todo el panel."),
            tecnico="Cartograma de Dorling: el centro de cada municipio es el promedio de las coordenadas de sus registros y el "
                    "área del círculo es proporcional al número de registros; los círculos se separan para no encimarse. "
                    "Tipo de lugar: uso de suelo y vegetación de INEGI, Serie VII, agrupado en ciudad y pueblos, campo y milpas, "
                    "y monte y selva."),
        capitulo_m("3", "¿Cuándo y quién los registra?",
            "Durante casi un siglo hubo muy pocos registros. Después de 2013, cuando llegó NaturaLista, se dispararon.",
            tarjeta_m("Gráfico de líneas · registros acumulados por año", "g-m-lineas", "frase-m-lineas",
                      "Cada línea suma los registros de un animal desde 1900."),
            tarjeta_m("Diagrama aluvial · época, lugar y animal", "g-m-aluvial", None,
                      "Cada color es un animal. Sigue una banda de izquierda a derecha: cuándo lo registraron → en qué lugar → qué "
                      "animal es. Toca una banda para ver qué significa."),
            tecnico="Un registro es una observación con fecha y lugar (ejemplar de museo, observación de especialistas, foto en "
                    "NaturaLista o cita en literatura). Más registros no significa más animales: el aumento reciente refleja "
                    "que hay más personas mirando (sesgo de muestreo)."),
        capitulo_m("4", "¿Están protegidos?",
            "La mayoría de los registros están fuera de las áreas protegidas, y los tres endémicos no tienen categoría en la "
            "NOM-059.",
            tarjeta_m("Diagrama de Sankey · quién, dónde y si está protegido", "g-m-sankey", "frase-m-sankey",
                      "Se lee de izquierda a derecha: quién hizo el registro → en qué tipo de lugar → si fue dentro de un área "
                      "protegida. Lo ancho de cada flujo es el número de registros. Toca un flujo o un bloque para ver qué significa."),
            tecnico="Área protegida: columna anp del SNIB; sólo cuentan los registros que caen dentro (no los marcados «a X km»). "
                    "Estado: NOM-059-SEMARNAT-2010 y Lista Roja de la UICN tal como vienen en el SNIB. Los tres endémicos aparecen "
                    "sin categoría en la NOM-059 y como «no evaluada» (NE) en la UICN."),
        capitulo_m("5", "Mérida crece",
            "En unos 20 años la mancha urbana de la zona metropolitana de Mérida se duplicó, con más de 300 desarrollos "
            "inmobiliarios.",
            html.Div(className="tarjeta", children=[
                html.H3("Mancha urbana de la zona metropolitana de Mérida"),
                dcc.Graph(figure=fg.mancha_urbana(), config=fg.CONFIG, className="grafica"),
                html.P("Área de cada cuadrado proporcional a la superficie: 21,103 ha antes y 42,186 ha hoy.", className="ayuda"),
            ]),
            tecnico="Fuente: estudio de la UNAM sobre la expansión urbana de Mérida (UNAM Global, 2025). Una cancha de fútbol de "
                    "105 × 68 m mide 0.71 ha, así que las 21,083 ha nuevas equivalen a unas 30 mil canchas."),
        html.Section(className="cap-m", children=[
            html.Div(className="sec-cabeza", children=[html.Span("6", className="sec-num"), html.H2("Conclusión")]),
            html.Div(className="tarjeta conclusion conclusion-maestros", children=[
                html.P("Protejamos a los animales que nos heredaron nuestros antepasados mayas. Si los ves, regístralos: así les "
                       "daremos voz a quienes no la tienen ante el crecimiento de fraccionamientos que los desplaza.",
                       className="conclusion-texto"),
                html.Img(src="/assets/merida_1990_2020.jpg", alt="Mérida vista desde satélite en 1990 y en 2020",
                         className="satelite-img"),
                html.P("Mérida en 1990 y en 2020. Imágenes satelitales de Google Earth.", className="ayuda"),
            ]),
            html.Div(className="tarjeta preguntas", children=[
                html.H3("Preguntas para platicar en clase"),
                html.Ol([html.Li("¿Por qué hay más registros del zorrillo en Mérida que en el resto del estado?"),
                         html.Li("¿Qué pasaría con estos animales si siguen construyendo sobre el monte?"),
                         html.Li("¿Por qué crees que nadie ha evaluado a los animales que sólo viven aquí?"),
                         html.Li("¿Qué podemos hacer como grupo para registrarlos?")]),
            ]),
        ]),
        html.Div(id="explica", className="explica", style={"display": "none"}, children=[
            html.Div(className="explica-cabeza", children=[html.Span("¿Qué significa?", className="explica-titulo"),
                                                            html.Button("Cerrar ×", id="btn-cerrar-explica", n_clicks=0, className="btn-cerrar")]),
            html.P(id="explica-texto"),
        ]),
        html.Div(className="notas", children=[
            html.H3("Notas para la clase"),
            html.P("Datos: SNIB-CONABIO, base de ejemplares de mamíferos, corte 2026-03-01; registros del estado de Yucatán. "
                   "Mancha urbana: UNAM (2025). Imagen satelital: Google Earth."),
            html.P("En el mapa de la vista de niños, las coordenadas están redondeadas a unos 2 km para no publicar sitios exactos."),
        ]),
    ])


def construir() -> html.Div:
    return html.Div(className="pagina", children=[
        dcc.Store(id="filtros", data=filtros_iniciales()),
        html.Nav(className="barra", **{"aria-label": "Modo y filtros"}, children=[
            html.Span("Zorrillo yucateco", className="marca"),
            dcc.RadioItems(id="rb-modo", value="ninos", inline=True, className="interruptor",
                           options=[{"label": "Niñas y niños", "value": "ninos"}, {"label": "Maestros", "value": "maestros"}]),
            html.Div(id="chips", className="chips"),
            html.Button("Empezar de nuevo", id="btn-reiniciar", n_clicks=0, className="btn-reiniciar"),
        ]),
        html.Div(id="contenedor-ninos", children=modo_ninos()),
        html.Div(id="contenedor-maestros", children=modo_maestros(), style={"display": "none"}),
        html.Footer(className="pie", children=[
            html.P("Datos: SNIB-CONABIO (corte 2026-03-01) · INEGI Serie VII · UNAM (2025) · Mammal Diversity Database."),
            html.P("Proyecto escolar de visualización de datos · Diego De Gante Pérez"),
        ]),
    ])
