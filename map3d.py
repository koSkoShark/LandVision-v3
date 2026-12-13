"""
3D-карта для LandVision (MapLibre GL JS внутри st.components.v1.html).

- Зелень (трава, лес, парки, сады) тёмно-зелёная.
- Всё остальное (земля, дороги, вода, здания) серое, в тон выбранной темы.
- Здания объёмные: при наклоне карты видны в 3D.
- Рельеф поднимается над землёй (можно отключить: terrain=False).
- Участок можно обвести: parcel=[[lon, lat], ...] или GeoJSON Polygon.

Данные: векторные тайлы OpenFreeMap (OpenStreetMap), рельеф AWS Terrain Tiles.
Ключи и регистрация не нужны, нужен только доступ в интернет.
"""
import json

from styles import embed_html, get_theme

PALETTES = {
    "light": {
        "land": "#E4E6E9", "road_minor": "#F4F5F6", "road_major": "#FFFFFF", "water": "#CBD1D8",
        "grass": "#2F5D3A", "wood": "#254C30",
        "b1": "#D2D5D9", "b2": "#BEC3C9", "b3": "#A8AEB5",
        "shade": "#8E949B", "highlight": "#FFFFFF",
        "accent": "#0B57D0",
        "ui_bg": "rgba(255,255,255,.92)", "ui_text": "#444746", "ui_line": "#D5DCE6",
    },
    "dark": {
        "land": "#232527", "road_minor": "#303337", "road_major": "#3C4045", "water": "#18191B",
        "grass": "#245F38", "wood": "#1B4A2B",
        "b1": "#3B3E42", "b2": "#4A4E53", "b3": "#5B6066",
        "shade": "#0E0F10", "highlight": "#3A3D41",
        "accent": "#A8C7FA",
        "ui_bg": "rgba(30,31,32,.92)", "ui_text": "#C4C7C5", "ui_line": "#323437",
    },
}


def _build_style(p: dict, terrain: bool) -> dict:
    sources = {
        "omt": {"type": "vector", "url": "https://tiles.openfreemap.org/planet"},
    }
    if terrain:
        sources["dem"] = {
            "type": "raster-dem",
            "tiles": ["https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"],
            "encoding": "terrarium",
            "tileSize": 256,
            "maxzoom": 14,
        }

    road_w = ["interpolate", ["exponential", 1.5], ["zoom"], 10, 0.3, 14, 1.4, 18, 7]
    layers = [
        {"id": "bg", "type": "background", "paint": {"background-color": p["land"]}},

        # ----- Зелень: тёмно-зелёная -----
        {"id": "grass", "type": "fill", "source": "omt", "source-layer": "landcover",
         "filter": ["==", "class", "grass"], "paint": {"fill-color": p["grass"]}},
        {"id": "wood", "type": "fill", "source": "omt", "source-layer": "landcover",
         "filter": ["==", "class", "wood"], "paint": {"fill-color": p["wood"]}},
        {"id": "green-landuse", "type": "fill", "source": "omt", "source-layer": "landuse",
         "filter": ["in", "class", "garden", "cemetery"], "paint": {"fill-color": p["grass"]}},
        {"id": "park", "type": "fill", "source": "omt", "source-layer": "park",
         "paint": {"fill-color": p["grass"]}},
    ]

    if terrain:
        layers.append({
            "id": "relief", "type": "hillshade", "source": "dem",
            "paint": {
                "hillshade-exaggeration": 0.3,
                "hillshade-shadow-color": p["shade"],
                "hillshade-highlight-color": p["highlight"],
                "hillshade-accent-color": p["shade"],
            },
        })

    layers += [
        # ----- Всё остальное: серое -----
        {"id": "water", "type": "fill", "source": "omt", "source-layer": "water",
         "paint": {"fill-color": p["water"]}},
        {"id": "waterway", "type": "line", "source": "omt", "source-layer": "waterway",
         "paint": {"line-color": p["water"], "line-width": 1.2}},
        {"id": "roads-minor", "type": "line", "source": "omt", "source-layer": "transportation",
         "filter": ["all", ["==", "$type", "LineString"], ["in", "class", "minor", "service", "track", "path"]],
         "layout": {"line-cap": "round", "line-join": "round"},
         "paint": {"line-color": p["road_minor"], "line-width": road_w}},
        {"id": "roads-major", "type": "line", "source": "omt", "source-layer": "transportation",
         "filter": ["all", ["==", "$type", "LineString"],
                    ["in", "class", "motorway", "trunk", "primary", "secondary", "tertiary"]],
         "layout": {"line-cap": "round", "line-join": "round"},
         "paint": {"line-color": p["road_major"], "line-width": road_w}},

        # ----- Здания в 3D -----
        {"id": "buildings", "type": "fill-extrusion", "source": "omt", "source-layer": "building",
         "minzoom": 13,
         "paint": {
             "fill-extrusion-color": ["interpolate", ["linear"], ["coalesce", ["get", "render_height"], 6],
                                      0, p["b1"], 40, p["b2"], 150, p["b3"]],
             "fill-extrusion-height": ["coalesce", ["get", "render_height"], 6],
             "fill-extrusion-base": ["coalesce", ["get", "render_min_height"], 0],
             "fill-extrusion-opacity": 0.92,
             "fill-extrusion-vertical-gradient": True,
         }},
    ]

    style = {"version": 8, "sources": sources, "layers": layers}
    if terrain:
        style["terrain"] = {"source": "dem", "exaggeration": 1.3}
    return style


def _parcel_geojson(parcel):
    if not parcel:
        return None
    if isinstance(parcel, dict):
        return parcel
    ring = list(parcel)
    if ring[0] != ring[-1]:
        ring.append(ring[0])
    return {"type": "Feature", "properties": {}, "geometry": {"type": "Polygon", "coordinates": [ring]}}


def _center_of(parcel):
    coords = parcel["geometry"]["coordinates"][0] if parcel.get("type") == "Feature" else parcel["coordinates"][0]
    if len(coords) > 1 and coords[0] == coords[-1]:
        coords = coords[:-1]
    xs = [c[0] for c in coords]
    ys = [c[1] for c in coords]
    return (sum(xs) / len(xs), sum(ys) / len(ys))


TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1" />
<link href="https://cdn.jsdelivr.net/npm/maplibre-gl@4.7.1/dist/maplibre-gl.css" rel="stylesheet" />
<script src="https://cdn.jsdelivr.net/npm/maplibre-gl@4.7.1/dist/maplibre-gl.js"></script>
<style>
  html, body { margin: 0; height: 100%; background: __LAND__; overflow: hidden;
               font-family: 'Nunito', system-ui, -apple-system, 'Segoe UI', sans-serif; }
  #map { position: absolute; inset: 0; }
  .lv-pill {
    position: absolute; z-index: 2; background: __UI_BG__; color: __UI_TEXT__;
    border-radius: 16px; padding: 7px 14px; font-size: 13px; font-weight: 500;
    backdrop-filter: blur(6px); -webkit-backdrop-filter: blur(6px);
  }
  #lv-toggle { top: 12px; left: 12px; border: none; cursor: pointer; transition: transform .2s ease, background .3s ease; }
  #lv-toggle:hover { transform: translateY(-1px); }
  #lv-toggle:active { transform: scale(.95); }
  #lv-legend { left: 12px; bottom: 12px; display: flex; gap: 14px; align-items: center; font-size: 12px; }
  .lv-dot { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 6px; vertical-align: -1px; }
  .maplibregl-ctrl-group { background: __UI_BG__ !important; border-radius: 16px !important; box-shadow: none !important; overflow: hidden; }
  .maplibregl-ctrl-group button { background-color: transparent !important; }
  .maplibregl-ctrl-icon { filter: __ICON_FILTER__; }
  .maplibregl-ctrl-attrib { background: transparent !important; color: __UI_TEXT__ !important; opacity: .6; font-size: 10px; }
  .maplibregl-ctrl-attrib a { color: inherit !important; }
</style>
</head>
<body>
<div id="map"></div>
<button id="lv-toggle" class="lv-pill" aria-label="2D / 3D">2D</button>
<div id="lv-legend" class="lv-pill">
  <span><span class="lv-dot" style="background:__GREEN__"></span>__L_GREEN__</span>
  <span><span class="lv-dot" style="background:__GRAY__"></span>__L_OTHER__</span>
</div>
<script>
(function () {
  var PITCH = __PITCH__, BEARING = __BEARING__;
  var map = new maplibregl.Map({
    container: 'map',
    style: __STYLE__,
    center: __CENTER__,
    zoom: __ZOOM__ - 1.2,
    pitch: 0,
    bearing: 0,
    maxPitch: 80,
    attributionControl: false
  });
  map.addControl(new maplibregl.AttributionControl({ compact: true }), 'bottom-right');
  map.addControl(new maplibregl.NavigationControl({ visualizePitch: true }), 'top-right');

  var parcel = __PARCEL__;
  var btn = document.getElementById('lv-toggle');

  function ease(t) { return 1 - Math.pow(1 - t, 3); }

  map.on('load', function () {
    if (parcel) {
      map.addSource('parcel', { type: 'geojson', data: parcel });
      map.addLayer({ id: 'parcel-fill', type: 'fill', source: 'parcel',
                     paint: { 'fill-color': '__ACCENT__', 'fill-opacity': 0.14 } });
      map.addLayer({ id: 'parcel-line', type: 'line', source: 'parcel',
                     paint: { 'line-color': '__ACCENT__', 'line-width': 2.2 } });
    }
    // Плавный «вход» в 3D
    map.easeTo({ pitch: PITCH, bearing: BEARING, zoom: __ZOOM__, duration: 2800, easing: ease });
  });

  function sync() { btn.textContent = map.getPitch() > 10 ? '2D' : '3D'; }
  map.on('pitchend', sync);
  map.on('load', sync);

  btn.addEventListener('click', function () {
    if (map.getPitch() > 10) {
      map.easeTo({ pitch: 0, bearing: 0, duration: 1200, easing: ease });
    } else {
      map.easeTo({ pitch: PITCH, bearing: BEARING, duration: 1400, easing: ease });
    }
  });

  map.on('error', function () { /* тайлы могут подгружаться с задержкой, это нормально */ });
  if (window.ResizeObserver) { new ResizeObserver(function () { map.resize(); }).observe(document.getElementById('map')); }
  window.addEventListener('resize', function () { map.resize(); });
})();
</script>
</body>
</html>
"""


def render_map(
    center=(37.6735, 55.7946),   # (долгота, широта); если задан parcel, центр берётся из него
    zoom: float = 15.6,
    height: int = 540,
    theme: str | None = None,    # "light" / "dark"; по умолчанию берётся из кнопки темы
    parcel=None,                 # [[lon, lat], ...] или GeoJSON Polygon
    terrain: bool = True,        # рельеф в 3D
    pitch: int = 62,             # наклон (0 = вид сверху, до 80)
    bearing: int = -24,          # поворот карты
    labels=("Зелень", "Остальное"),  # подписи легенды
):
    p = PALETTES[theme or get_theme()]
    parcel_gj = _parcel_geojson(parcel)
    if parcel_gj and center == (37.6735, 55.7946):
        center = _center_of(parcel_gj)

    html = (
        TEMPLATE
        .replace("__STYLE__", json.dumps(_build_style(p, terrain), ensure_ascii=False))
        .replace("__CENTER__", json.dumps(list(center)))
        .replace("__ZOOM__", str(zoom))
        .replace("__PITCH__", str(pitch))
        .replace("__BEARING__", str(bearing))
        .replace("__PARCEL__", json.dumps(parcel_gj) if parcel_gj else "null")
        .replace("__L_GREEN__", str(labels[0]))
        .replace("__L_OTHER__", str(labels[1]))
        .replace("__LAND__", p["land"])
        .replace("__UI_BG__", p["ui_bg"])
        .replace("__UI_TEXT__", p["ui_text"])
        .replace("__ACCENT__", p["accent"])
        .replace("__GREEN__", p["grass"])
        .replace("__GRAY__", p["b2"])
        .replace("__ICON_FILTER__", "invert(0.85)" if (theme or get_theme()) == "dark" else "none")
    )
    embed_html(html, height=height)
