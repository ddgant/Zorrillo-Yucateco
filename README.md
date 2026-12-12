# ¿Ya conoces al zorrillo manchado yucateco?

Panel interactivo en Plotly Dash que cuenta, para niñas y niños de primaria y secundaria, la historia de un mamífero que sólo vive en la península de Yucatán y cuyo municipio con más registros es Mérida, justo donde la ciudad está creciendo.

**Panel en línea:** https://zorrillo-yucateco.onrender.com

## Qué muestra

Un interruptor arriba cambia entre dos vistas con los mismos datos y los mismos filtros (`dcc.Store`):

**Niñas y niños** (gráficas grandes y simples)

1. Elige un animal: 8 cartas con su estado (en peligro, nadie lo ha evaluado, por ahora está bien).
2. Su ficha: veces visto en Yucatán y en Mérida, si sólo vive en la península y su estado.
3. ¿Dónde lo han visto?: mapa de Yucatán con un punto por lugar (coordenadas redondeadas a ~2 km).
4. ¿En qué lugar y cuándo?: gráfica de pastel por tipo de lugar y barras "antes de 2010 / desde 2010".
5. ¿Y los demás animales?: barras de los 8 animales, de color según su estado.
6. Mérida crece: mancha urbana antes y hoy, y la Reserva Cuxtal.
7. ¿Qué puedes hacer tú?

**Maestros:** la misma historia en seis capítulos con más detalle técnico: mapa de árbol, cartograma de Dorling, gráfico de líneas, diagrama aluvial, diagrama de Sankey, un "dato técnico" por capítulo, la conclusión y preguntas para platicar en clase.

Tocar un animal, un punto del mapa, un color del pastel, una barra, un municipio del mapa de árbol o un círculo del cartograma filtra el panel; cada gráfica ignora su propio filtro. En el Sankey y el aluvial, tocar un flujo abre una ventana que explica qué significa. Las dos vistas terminan con una conclusión y la imagen satelital de Mérida en 1990 y 2020.

## Datos

- **SNIB-CONABIO**, base de ejemplares de mamíferos (corte 2026-03-01): registros del estado de Yucatán a nivel municipio, con `municipiomapa`, `anp`, `usvserieVII`, `latitud` y `longitud`.
- **Mancha urbana de Mérida:** 21,103 ha → 42,186 ha (UNAM, 2025).
- **Contorno de los estados de la península:** Natural Earth, a través del paquete Datamaps (licencia MIT).
- **Taxonomía del zorrillo:** Mammal Diversity Database.
- **Mérida desde satélite, 1990 y 2020:** imágenes de Google Earth.

Limpieza (`etl/etl_yucatan.py`): sólo México, sin fósiles, sólo registros identificados hasta especie, sin especies exóticas. El ETL comprueba que no se pierda ningún registro al agrupar.

## Colores

Basados en la guía de colores para el aprendizaje infantil de CarlosAudaz.com: amarillo y naranja para lo que hay que tocar (energía), azul y verde suaves en los fondos (calma), rojo sólo para alertas y nada de negro. Los colores de datos se validaron para daltonismo y siempre llevan etiqueta.

## Fotos reales de los animales

Debajo de las cartas aparece una foto real del animal elegido. Para ponerla:

1. Busca al animal en [NaturaLista](https://www.naturalista.mx) y abre una observación con buena foto.
2. Revisa que la licencia sea Creative Commons (CC BY o CC BY-NC); no uses fotos con "todos los derechos reservados".
3. Guárdala como `assets/fotos/<clave>.jpg` (claves: zorrillo, conejo, raton_tlacuache, jaguar, mono_arana, tigrillo, venado, ardilla).
4. Llena su autor, licencia y enlace en `assets/fotos/creditos.json`.

Si falta una foto, el panel muestra el dibujo y un botón para ver fotos reales en NaturaLista.

## Correr en local

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows  (en Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python app.py                   # http://localhost:8050
```

Para regenerar los datos: descarga `mamiferos.sqlite` del SNIB y corre `python etl/etl_yucatan.py ruta/a/mamiferos.sqlite`.

Pruebas: `pip install -r requirements-dev.txt` y luego `pytest -q`.

## Publicar en Render

1. Sube este repositorio a GitHub.
2. En Render: **New → Blueprint**, elige el repositorio y acepta. `render.yaml` ya trae la configuración.
3. Copia el enlace que te da Render y pégalo arriba.

## Créditos

Fuentes tipográficas Fredoka y Atkinson Hyperlegible (SIL Open Font License). Ilustraciones de los animales hechas para este proyecto.

Proyecto escolar de visualización de datos · Diego De Gante Pérez
