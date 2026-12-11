---
name: shapeography
description: Make Shorts for the Shapeography channel (animated map explainers in English, "Why is X shaped like that?") with the repo's own engine canal_mapas/motor.py - topic, fact-checked script, map scenes, render, safe-zone check and the publishing guide. Use for "hacé un short", "hacé 5 para la semana", a new map topic, or fixing a Shapeography video.
---

# Shapeography Shorts

Read `CLAUDE.md` (lessons learned) and `canal_mapas/CANAL.md` (brand, formula, topic bank) first.
If `python3 -c "import kokoro_onnx, cairo"` fails or `canal_gta6/tts/kokoro-v1.0.onnx` is missing, run
`bash canal_mapas/instalar.sh`.

## 1. Pick topics
- From the topic bank in `CANAL.md` §8, or what performed best: check views with the YouTube Data API
  (`videos?part=statistics&id=...`, key injected by the proxy) and compare with the channel median.
- One idea per Short. Mix "shapes" and "strange borders" across the week.

## 2. Research and script
- Verify every fact (date, number, treaty) with a serious source; keep the URLs for the description and the reply.
  Drop popular myths. If a number is approximate, say "about" in the voice.
- Formula: hook with the odd fact + "Why?" in < 3 s → a comparison that shows scale → 2-3 causes → one-line
  answer that loops back into the hook. Target 45-60 s (≈ 130-150 words).
- **No "Follow for more" outro scene** (since 09/12/2026). Studio data for the Kaliningrad Short: about 25% of viewers
  left during the last 4 s, which were the Follow line. End on the payoff instead, written so the last line flows into the
  first. Ask the question in the pinned comment.
- **The picture must never sit still:** give every scene a different `cam` or a `cam_fin` slow push-in. Kaliningrad had
  three scenes with the same camera (0:08-0:25), and that is where the curve fell fastest.
- Countdown lists ("#5 ... #1") work well in the niche (see `semana3.py`).
- Scene titles: 1-3 words, CAPS, ≤ 780 px (auto-fit). Video title ≤ 50 chars, ends in "?".
- Hard names: give `voz_tts` a phonetic spelling and tell the user to check it.

## 3. Write the file
Copy the structure of `canal_mapas/semana1.py` into a new `semanaN.py`. Each video:
```python
dict(id="...", titulo_yt="Why ...?",
     portada=dict(l1="WHY SO", l2="THIN?", cam=(lon, lat, width_km), prota=[...], colores={...}),
     escenas=[dict(titulo="...", cam=(lon, lat, width_km), voz="...", prota=["GMB"],
                   colores={"SEN": "blue"}, etiquetas=[...], lineas=[...], medidas=[...],
                   rios=[dict(n="Gambia")], lagos=[dict(n="Lake Victoria")], puntos=[dict(ll=M.ciudad("Ceuta"))]),
              ...])  # no FOLLOW scene: end on the payoff
```
All scene keys are documented at the top of `motor.py`. Useful helpers:
- Region keys `"ISO3@lon0,lat0,lon1,lat1"` to pick part of a country (mainland, an exclave).
- `M.frontera_comun(a, b)` for borders from the data; `M.rio(name)`, `M.lago(name)`, `M.ciudad(name, iso3)`.
- Close-ups (< 3000 km wide) use Natural Earth 10m automatically, so small places are real shapes.
- Shaded relief draws automatically if `data/relieve/SR_50M.tif` exists; `relieve=False` turns it off per scene.
- One orange protagonist per scene; gold for data; blue/green/violet for secondary countries.
- Country characters (what the best map channels do, see `investigacion/mapas_dic/INFORME.md`): set
  `banderas=True` on the video, add `caras` (eyes) on the protagonist and 1-2 `dice` bubbles per video with a
  short joke that states the country's real position. Add "Speech bubbles are dramatizations" to the description,
  and a pinned-comment question to the publishing guide.
- Default look since 07/12: `estilo="satelite"` (satellite basemap) + karaoke captions (default) + `carteles`,
  `curvas`, `anillos`, `arcos`. Credit "Satellite map texture: Solar System Scope (CC BY 4.0)" in the description.
- GeoGlobeTales kit: `iconos` (glowing hexagon + white Twemoji icon), `marcas` (dot, leader line, name, optional
  dashed box), `retratos` with `silueta=True`; waving flags + sticker shadow come automatically in satellite style.
  Add "Icons: Twemoji (CC BY 4.0)." to the description when icons are used.
- Infographic kit (GeoGlobeTales, since 11/12; example `demo_kit.py`): `relleno="rayado"` (translucent color,
  diagonal hatching, glowing white edge), `rotulos=[dict(t, ll|xy, d, size, signo="?", t2)]` (big 3D name ON the
  region; use it instead of a fixed top title when a scene introduces a region), `paneles=[dict(cam, colores, t, d)]`
  (2–3 views cut by slanted white lines, for "X vs Y"), `tablero=dict(ancho_km, piezas=[dict(key, xy, n, t, t2, d)])`
  (blueprint board, satellite cut-outs at one real scale: true-size comparisons and rankings; keep pieces at
  x<850 in the 860–1500 band), `poblar=[dict(key, e="🧍", n, d, dur)]` (icons fill a region, for population).
- Niche look (WorldJike / Que Tiene, since 09/12): `relleno="solido"` on the video (strong flat colors that keep
  the terrain, white glowing outline), `costas=[dict(a3, caja, c, d, w)]` (coastline from the data, lit up as neon),
  `neones=[dict(pts, c, d, w)]`, `textos=[dict(t="20 km", t2="12 mi", ll, ang, size, d)]` (big rotated numbers,
  always km + mi), `mastiles=[dict(a3, ll, d, h)]` (flag on a pole; keep it inside the frame at the end of the
  `cam_fin` push), `cam_fin=(lon, lat, km)`. Example: `semana3.py`.
- **Something new on screen every 2-3.5 s** (WhyMap pattern, vidIQ study `investigacion/vidiq/INFORME.md`).
  `revisar.py` warns when a scene has a gap > 3.5 s. Tools, each with its own sound effect added automatically:
  `sellos=[dict(t="STILL RUSSIAN", xy=(470, 720) or ll, d, ang=-6, size=84)]` (rubber stamp, "impacto"),
  `contadores=[dict(xy or ll, de=0, a=375000, sub="people", d, dur=1.8, size=96)]` (number that counts up, "tic"),
  `moviles=[dict(e="🚢", pts=[ll, ll, ...], d, dur, r=60, espejo=True, girar=False)]` (icon moving along a path with
  a dashed wake, "whoosh"), `cambios=[dict(a3, c, d)]` (a country changes color mid-scene, "corte").
  Put stamps and counters where they do not touch the distance labels or flags (check the frames).
- **Opening (since 11/12/2026, from vidIQ):** the first scene is `pantalla=dict(l1, l2)`: the oddity in ONE short line,
  with no country name and no "today we'll see" ("This country has a tail."). Same two lines as the cover, on a dark
  map where only the protagonist is lit (`foco=[keys]`, also on the `portada`; give `colores` only for the protagonist).
  Frame the shape under the text block (y 780-1480). Then the next scene brings in the full-color map and the "Why?".
  Example: `semana5.py`. `revisar.py` checks it.
- Hook = protagonist + number + "still today" in ≤ 3 s. Hits in the niche end with a question to the viewer
  ("Which one would you visit?") or a line that loops.
- Photos: 1-2 per Short at the key moment (`fotos` polaroid card, `retratos` round portrait on the map).
  Get them with `python fotos.py buscar "..."` / `bajar "File:..." name.jpg` (Wikimedia Commons, free licenses only;
  needs commons.wikimedia.org + upload.wikimedia.org in the environment) and put `motor.creditos(video)` in the description.

## 4. Check before rendering
0. `cd canal_mapas && python revisar.py semanaN.py`: format/opening repeated across the channel, slow hook, still
   pictures, scenes that only highlight a country (aim for 6+ visual tools per video), AI filler phrases, digits or
   accented letters in the voice, Follow outro; plus the proper names to listen to. Every video needs
   `formato=` (pregunta | historia | patron | comparacion | lista): never 3 in a row, at most 1 list per 5 Shorts.
1. `cd canal_mapas && SOLO_FRAMES=0.2,3,12,25,40 python semanaN.py <id>` → PNGs in `salida/tmp/<id>/`
   (0.2 = the cover frame).
2. `python zona_segura.py salida/tmp/<id>/frame_12.png /tmp/z.png` and look at it: nothing important in the
   red zones, labels not touching the title, captions or each other, the cover readable at a glance.
3. Fix and repeat. Then render: `python semanaN.py` (≈ 30 s per Short with 4 processes).

## 5. Deliver
- Write `PUBLICAR_SEMANAN.md` like `PUBLICAR_SEMANA1.md`: day, file, playlist, title, description with sources
  + "Map data: Natural Earth (public domain). Narration: AI voice." + hashtags, tags.
- Commit the script and the guide (not `salida/`), push, and send the MP4s with SendUserFile.
- Tell the user: schedule Mon-Fri 12:00 Argentina, no `.srt`, which names to check by ear, and ask for the
  Studio retention screenshot after a few days (use the `yt-retention` skill on it).
