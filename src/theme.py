"""Sistema visual del panel.

Colores elegidos con la guía de colores para el aprendizaje infantil (CarlosAudaz.com):
- amarillo y naranja dan energía y alegría -> acentos, botones y lo que hay que tocar;
- azul y verde dan calma y ayudan a concentrarse -> fondos suaves y áreas grandes;
- el rojo llama la atención pero cansa -> sólo para alertas ("en peligro", "ciudad");
- colores muy oscuros o muy saturados cansan la vista -> tinta azul gris en vez de negro
  y colores brillantes sólo en detalles.
Los colores de datos se validaron para daltonismo y siempre van con etiqueta.
"""
import plotly.graph_objects as go
import plotly.io as pio

# Interfaz
CIELO = "#EEF6FC"      # fondo de la página (azul muy suave: calma)
MENTA = "#E6F5EC"      # fondo de secciones alternas (verde muy suave)
PAPEL = "#FFFFFF"
TINTA = "#243B53"      # texto y contornos (azul gris, no negro)
PIZARRA = "#52606D"
NIEBLA = "#CBD2D9"
SOL = "#FFC83D"        # acento: selección y portada
NARANJA = "#FF8A3D"    # acento: botones y "ahora"

FUENTE_TITULOS = "Fredoka, system-ui, sans-serif"
FUENTE_TEXTO = "Atkinson Hyperlegible, system-ui, sans-serif"

# Datos · tipo de lugar (3 grupos para niños)
LUGARES = {0: "Ciudad y pueblos", 1: "Campo y milpas", 2: "Monte y selva", 3: "Sin dato"}
LUGAR_COLOR = {0: "#EC4647", 1: "#F2A600", 2: "#008A17", 3: "#A7ADC2"}

# Datos · estado actual del animal
ESTADOS = {
    "peligro": ("En peligro", "#EC4647"),
    "protegido": ("Protegido por la ley", "#F2A600"),
    "sin_evaluar": ("Nadie lo ha evaluado", "#6A4CE2"),
    "bien": ("Por ahora está bien", "#00B894"),
}

# Datos · un color fijo por animal (modo maestros), en orden validado
ANIMAL_COLORES = ["#257DE0", "#F47230", "#00B894", "#F2A600", "#EE7FAC", "#008A17", "#6A4CE2", "#EC4647"]

# Datos · quién hizo el registro
QUIEN = {0: "Científicos y museos", 1: "Vecinos con celular", 2: "Libros y artículos"}
QUIEN_COLOR = {0: "#257DE0", 1: "#6A4CE2", 2: "#F47230"}

# Secuencial (cartograma): un solo tono, de claro a oscuro
SECUENCIAL = ["#FDE8E8", "#F7B3B3", "#F07C7D", "#E04B4D", "#B42B2E"]


def estado_de(nom059: str, iucn: str) -> str:
    if nom059 in ("P", "E"):
        return "peligro"
    if nom059 in ("A", "Pr"):
        return "protegido"
    if iucn in ("NE", "DD", ""):
        return "sin_evaluar"
    return "bien"


def _plantilla() -> go.layout.Template:
    t = go.layout.Template()
    t.layout = go.Layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FUENTE_TEXTO, color=TINTA, size=16),
        margin=dict(l=8, r=8, t=8, b=8),
        hoverlabel=dict(bgcolor=TINTA, bordercolor=TINTA, font=dict(family=FUENTE_TEXTO, color="#FFFFFF", size=16)),
        xaxis=dict(gridcolor="#E4E7EB", zeroline=False, linecolor=NIEBLA, tickfont=dict(size=14, color=PIZARRA), automargin=True),
        yaxis=dict(gridcolor="#E4E7EB", zeroline=False, linecolor=NIEBLA, tickfont=dict(size=14, color=PIZARRA), automargin=True),
        legend=dict(font=dict(color=TINTA, size=15), bgcolor="rgba(0,0,0,0)"),
    )
    return t


pio.templates["libro"] = _plantilla()
pio.templates.default = "libro"
