# Datos de mapa

Todos de **Natural Earth** (dominio público), naturalearthdata.com. Bajados del espejo oficial
github.com/nvkelso/natural-earth-vector (carpeta `geojson/`), con propiedades recortadas y coordenadas
redondeadas a 4 decimales (~11 m) para que pesen menos.

| Archivo | Origen | Uso |
|---|---|---|
| `countries50.geojson` | ne_50m_admin_0_countries | Países, vistas amplias (más rápido) |
| `countries10.geojson` | ne_10m_admin_0_countries | Países con detalle, zoom cercano (< `DETALLE_KM`) |
| `rivers10.geojson` | ne_10m_rivers_lake_centerlines | Ríos: `motor.rio("Nile")` |
| `lakes10.geojson` | ne_10m_lakes | Lagos: `motor.lago("Lake Victoria")` |
| `places10.geojson` | ne_10m_populated_places_simple | Ciudades: `motor.ciudad("Ceuta")` → (lon, lat) |
| `relieve/` (no está en git) | 50m SR_W shaded relief (naciscdn.org) | Relieve sombreado; lo baja `datos.py` |
| `banderas/` | lipis/flag-icons (MIT, ver `banderas/LICENSE`) | Banderas SVG por código ISO2, `motor.bandera("CHL")` |
| `provincias_benelux.geojson` | ne_10m_admin_1_states_provinces (recorte: Limburg NL/BE y Luxemburgo BE) | Provincias para `semana5.py` (claves NLI, BLI, BLX) |
