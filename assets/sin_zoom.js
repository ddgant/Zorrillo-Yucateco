// En el treemap y el sunburst, Plotly hace zoom al tocar un rectángulo o una rebanada.
// Aquí el clic sólo debe filtrar el panel: se cancela el zoom y el clic se manda a Dash
// a mano como clickData (con la hora, para que tocar dos veces lo mismo también cuente).
(function () {
  function mandarClic(gd, ev) {
    var contenedor = gd.closest("[id^='g-']");
    var p = ev && ev.points && ev.points[0];
    if (!contenedor || !p || !window.dash_clientside || !window.dash_clientside.set_props) return;
    window.dash_clientside.set_props(contenedor.id, {
      clickData: { points: [{ label: p.label, id: p.id, value: p.value }], t: Date.now() }
    });
  }
  function enganchar() {
    document.querySelectorAll("#g-m-treemap .js-plotly-plot").forEach(function (gd) {
      if (gd.__sinZoom || typeof gd.on !== "function") return;
      gd.__sinZoom = true;
      gd.on("plotly_treemapclick", function (ev) { mandarClic(gd, ev); return false; });
      gd.on("plotly_sunburstclick", function (ev) { mandarClic(gd, ev); return false; });
    });
  }
  setInterval(enganchar, 400);
})();
