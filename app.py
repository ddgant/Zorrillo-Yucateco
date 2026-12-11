"""Panel: ¿Ya conoces al zorrillo manchado yucateco?

Correr en local:  python app.py   ->  http://localhost:8050
En Render:        gunicorn app:server
"""
import os

from dash import Dash

import src.theme  # noqa: F401  (registra la plantilla de Plotly)
from src.callbacks import registrar
from src.layout import construir

app = Dash(
    __name__,
    title="¿Ya conoces al zorrillo manchado yucateco?",
    update_title=None,
    meta_tags=[{"name": "viewport", "content": "width=device-width, initial-scale=1"},
               {"name": "description", "content": "Un cuento con datos para niñas y niños sobre un mamífero que sólo vive en la península de Yucatán."}],
)
app.layout = construir()
registrar(app)
server = app.server

if __name__ == "__main__":
    app.run(debug=os.environ.get("DEBUG", "0").strip() == "1", host="0.0.0.0",
            port=int(os.environ.get("PORT", "8050").strip()))
