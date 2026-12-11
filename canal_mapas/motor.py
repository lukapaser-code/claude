"""
Shapeography Shorts engine: a script (list of scenes) -> vertical MP4 with real
maps, animated camera, voice, music, captions and a cover frame.

Scene keys:
  voz, sub, titulo, cam=(lon, lat, width_km)
  prota=[region keys]            protagonist(s), Signal orange + glow
  colores={region key: color}    secondary fills
  etiquetas=[dict(t, ll, c, d, big)]       pill labels (or big map text if big=True)
  lineas=[dict(pts, c, d, dur, w, dash)]   lines drawn progressively
  flechas=[dict(a, b, c, d)]
  medidas=[dict(a, b, t, d)]               gold ruler with a label
  pines=[dict(t, ll, d)]
  puntos=[dict(ll, d)]                     glowing dots (places too small for the map)
  rio=dict(region, c, d)                   midline of an elongated country (e.g. The Gambia)
  rios=[dict(n, caja, c, d, dur, w)]       real rivers from Natural Earth 10m, by name ("Nile")
  lagos=[dict(n, c, d)]                    real lakes, filled ("Lake Victoria")
  relieve=False                            turn off the shaded relief for this scene
  caras=[dict(ll, s, mira)]                cartoon eyes on a country (blink; mira = look direction in px (dx, dy))
  dice=[dict(t, ll, d, o)]                 speech bubble pointing at ll, offset o=(dx, dy) px; pop sound
  fotos=[dict(src, d, t, pos, ancho, rot)]  framed photo card (polaroid) with slow zoom; src in data/fotos/
                                           pos: "centro" (default), "izq", "der"; t = caption under the photo
  retratos=[dict(src, ll, t, d, r)]        round portrait pinned to a map point, with a name tag
Photos come from Wikimedia Commons via fotos.py, which records author and license in data/fotos/creditos.json;
creditos(video) gives the lines for the YouTube description.
  curvas=[dict(ll, d, desde)]               big white curved arrow with shadow pointing at ll (desde: "der"/"izq")
  carteles=[dict(t, ll, d)]                boxed label high on screen with a leader line down to ll
  anillos=[dict(ll, d, c)]                 pulsing ring on a place
  arcos=[dict(a, b, d, c)]                 curved path between two places, drawn progressively
  foto_completa=dict(src, d, t)            full-screen photo with slow zoom (instead of the map)
  iconos=[dict(e, ll, c, d, r)]            glowing hexagon badge with a Twemoji icon (white), e.g. e="👑", c="gold"
  marcas=[dict(t, ll, d, c, caja)]         dot + leader line + name above it (c="gold"/"white"); caja=True adds a
                                           dashed square around the place
  retratos=[..., silueta=True]             mystery silhouette instead of a photo (no src needed)
Video key estilo="satelite": natural-color satellite-style basemap (data/satelite/, from Natural Earth NE1 or
NASA Blue Marble, both public domain) with thin white borders instead of the flat vector map.
Video key subs="karaoke" (default): one line, big italic white captions, the word being spoken in gold.
Video key banderas=True: protagonist and secondary countries are filled with their flag
(except colors "grey" / "red", which carry meaning). Flags: lipis/flag-icons (MIT), data/banderas/.
  cta=True                                 subscribe button
  pantalla=dict(l1, l2)                    opening line: the oddity in big type, like the cover (no captions, no title);
                                           use as the first scene, with no country name and no "today we'll see"
  foco=[region keys]                       contrast: everything but these regions goes dark (also on the cover)
Infographic kit (studied on GeoGlobeTales):
  relleno="rayado" (video or scene)        translucent color + diagonal hatching + glowing white edge; terrain shows
  rotulos=[dict(t, ll|xy, d, size, c, t2, signo)]  big 3D word ON the region (pop); signo="?" puts a giant glyph behind
  paneles=[dict(cam, colores, prota, t, ll, d, relleno)]  split screen, 2 or 3 views cut by slanted white lines;
                                           apilados=True (scene key) puts 2 views one above the other
  tablero=dict(ancho_km, piezas=[dict(key, xy, t, t2, n, d, esc, txy, centrar, centro)])  blueprint board with
                                           satellite cut-outs at the SAME km scale (true-size comparisons, rankings)
  poblar=[dict(key, e, n, d, dur, r, barrido)]  icons (default 🧍) fill a region one by one
Region key: "ISO3" or "ISO3@lon0,lat0,lon1,lat1" (only rings inside that box).
Map detail: 50m data for wide shots, 10m when the camera is narrower than B.DETALLE_KM (3000 km),
so tiny places (Ceuta, Vatican, Gambia's coast) are real shapes in close-ups.
Places: ciudad("Ceuta") -> (lon, lat) from Natural Earth populated places.
Colors: names in COLORES or "#rrggbb".
"""
import math
import os
import subprocess
from multiprocessing import Pool

import cairo
import numpy as np

import piloto_chile as B  # base drawing helpers, geo data, audio

W, H, FPS, SR = B.W, B.H, B.FPS, B.SR
SALIDA = B.SALIDA
COLORES = {
    "signal": B.CHILE, "gold": B.GOLD, "blue": B.ARG, "green": B.PERU, "violet": B.BOLIVIA,
    "cream": B.hx("#F2D9B3"), "red": B.hx("#FF4D5E"), "white": B.WHITE, "grey": B.hx("#55697d"),
}
PORTADA_S = 0.5


# Screen layout. Vertical numbers were measured on the user's iPhone (Shorts safe zone, see CLAUDE.md);
# horizontal ones keep text off the edges and the bottom progress bar.
if B.FORMATO == "horizontal":
    L = dict(titulo_y=118, titulo_max=1500, titulo_tam=110, sub_x=960, sub_y=995, sub_max=1500, sub_tam=72,
             x0=80, x1=1840, y0=210, y1=900, cartel_y=290, cartel_max=900, cx=960, foto_ancho=760, foto_alto=600,
             port_rect=(330, 420), port_y=(445, 625), port_max=1600)
else:
    L = dict(titulo_y=450, titulo_max=780, titulo_tam=140, sub_x=470, sub_y=1420, sub_max=720, sub_tam=88,
             x0=110, x1=840, y0=560, y1=1260, cartel_y=640, cartel_max=720, cx=470, foto_ancho=640, foto_alto=560,
             port_rect=(350, 420), port_y=(460, 640), port_max=860)


def col(c, a=None):
    v = COLORES.get(c) if isinstance(c, str) and not c.startswith("#") else (B.hx(c) if isinstance(c, str) else c)
    return v if a is None else (*v[:3], a)


_cache_regiones = {}


def region(key, cam=None):
    """Rings of a region key; detailed (10m) rings if the camera is close enough."""
    paises = B.paises_para(cam)
    a3, _, caja = key.partition("@")
    if a3 not in paises:
        paises = B.PAISES
    ck = (key, paises is B.PAISES)
    if ck in _cache_regiones:
        return _cache_regiones[ck]
    rings = paises[a3]["rings"]
    if caja:
        x0, y0, x1, y1 = map(float, caja.split(","))
        rings = [r for r in rings if x0 <= r[:, 0].mean() <= x1 and y0 <= r[:, 1].mean() <= y1]
        if not rings and B.paises10() and a3 in B.paises10():  # tiny places only exist in the 10m data
            rings = [r for r in B.paises10()[a3]["rings"] if x0 <= r[:, 0].mean() <= x1 and y0 <= r[:, 1].mean() <= y1]
    _cache_regiones[ck] = rings
    return rings


# ------------------------------------------------------------------ rivers, lakes, cities (Natural Earth 10m)
_capas = {}


def _capa(nombre):
    if nombre not in _capas:
        import json
        with open(os.path.join(B.AQUI, "data", f"{nombre}10.geojson")) as fh:
            _capas[nombre] = json.load(fh)["features"]
    return _capas[nombre]


def _lineas_geom(g):
    if g["type"] in ("LineString",):
        return [g["coordinates"]]
    if g["type"] in ("MultiLineString", "Polygon"):
        return g["coordinates"]
    if g["type"] == "MultiPolygon":
        return [r for p in g["coordinates"] for r in p]
    return []


def _en_caja(pts, caja):
    if not caja:
        return True
    x0, y0, x1, y1 = caja
    return any(x0 <= p[0] <= x1 and y0 <= p[1] <= y1 for p in pts)


def rio(nombre, caja=None):
    """Polylines [(lon, lat), ...] of a river by name (exact match on name or name_en)."""
    out = []
    for f in _capa("rivers"):
        p = f["properties"]
        if nombre in (p.get("name"), p.get("name_en")):
            out += [[tuple(c) for c in ln] for ln in _lineas_geom(f["geometry"]) if _en_caja(ln, caja)]
    if not out:
        raise KeyError(f"river not found: {nombre}")
    return out


def lago(nombre):
    out = [np.array(r, dtype=np.float64) for f in _capa("lakes") if f["properties"].get("name") == nombre
           for r in _lineas_geom(f["geometry"])]
    if not out:
        raise KeyError(f"lake not found: {nombre}")
    return out


def ciudad(nombre, pais=None):
    """(lon, lat) of the most populous place with that name (optionally in country ISO3)."""
    cands = [f for f in _capa("places") if nombre in (f["properties"]["name"], f["properties"]["nameascii"])
             and (pais is None or f["properties"]["adm0_a3"] == pais)]
    if not cands:
        raise KeyError(f"place not found: {nombre}")
    f = max(cands, key=lambda f: f["properties"]["pop_max"] or 0)
    return tuple(f["geometry"]["coordinates"])


# ------------------------------------------------------------------ shaded relief (optional, data/relieve/)
_relieve = {}


def relieve_img():
    if "img" not in _relieve:
        from PIL import Image
        Image.MAX_IMAGE_PIXELS = None
        carpeta = os.path.join(B.AQUI, "data", "relieve")
        tifs = sorted(f for f in os.listdir(carpeta) if f.lower().endswith(".tif")) if os.path.isdir(carpeta) else []
        _relieve["img"] = Image.open(os.path.join(carpeta, tifs[0])).convert("L") if tifs else None
        if _relieve["img"] is not None:  # flat terrain = most common value (oceans and plains)
            _relieve["plano"] = float(np.argmax(_relieve["img"].histogram()))
    return _relieve["img"]


def capa_relieve(ctx, cam, fuerza=0.55):
    """Hillshade over the land: shadows darken, sunlit slopes brighten. Same projection as the camera."""
    img = relieve_img()
    if img is None or fuerza <= 0:
        return
    from PIL import Image
    wi, hi = img.size
    a = (wi / 360) / (cam.k * 111.32 * cam.px_km)
    e = (hi / 180) / (110.57 * cam.px_km)
    c = (cam.lon + 180) * wi / 360 - a * W / 2
    f = (90 - cam.lat) * hi / 180 - e * H * B.CY
    v = np.asarray(img.transform((W, H), Image.AFFINE, (a, 0, c, 0, e, f), Image.BILINEAR), dtype=np.float32)
    plano = _relieve.get("plano", 202.0)
    d = (v - plano) / 255.0
    sombra = np.clip(-d * 2.2, 0, 1) * fuerza
    luz = np.clip(d * 2.2, 0, 1) * fuerza * 0.6
    bgra = np.zeros((H, W, 4), np.uint8)
    lum = np.where(luz > sombra, 255, 0).astype(np.uint8)
    alfa = np.maximum(luz, sombra)
    pre = (lum * alfa).astype(np.uint8)  # premultiplied
    bgra[..., 0] = bgra[..., 1] = bgra[..., 2] = pre
    bgra[..., 3] = (alfa * 255).astype(np.uint8)
    sup = cairo.ImageSurface.create_for_data(memoryview(bgra), cairo.FORMAT_ARGB32, W, H)
    ctx.save()
    ctx.new_path()
    for p in B.paises_para(cam).values():
        B.ruta_anillos(ctx, cam, p["rings"], p["bbox"])
    ctx.clip()
    ctx.set_source_surface(sup, 0, 0)
    ctx.paint()
    ctx.restore()


def eje(key, paso=0.04):
    """Midline of an elongated country, west to east (its river, for The Gambia)."""
    pts = np.concatenate(region(key))
    x0, x1 = pts[:, 0].min() + 0.03, pts[:, 0].max() - 0.03
    out = []
    x = x0
    while x <= x1:
        m = np.abs(pts[:, 0] - x) < paso
        if m.sum() >= 2:
            out.append((x, (pts[m][:, 1].min() + pts[m][:, 1].max()) / 2))
        x += paso
    ys = np.array([p[1] for p in out])
    ys = np.convolve(np.pad(ys, 3, mode="edge"), np.ones(7) / 7, mode="valid")
    return [(p[0], y) for p, y in zip(out, ys)]


def rellenar(ctx, cam, key, color, borde=(1, 1, 1, 0.35)):
    ctx.new_path()
    B.ruta_anillos(ctx, cam, region(key, cam))
    ctx.set_source_rgba(*color)
    ctx.fill_preserve()
    ctx.set_source_rgba(*borde)
    ctx.set_line_width(1.3)
    ctx.stroke()


def brillo(ctx, cam, key, a, color=None):
    color = color or B.CHILE
    for w, k in ((24, 0.10), (12, 0.18), (5, 0.35)):
        ctx.new_path()
        B.ruta_anillos(ctx, cam, region(key, cam))
        ctx.set_source_rgba(*color[:3], k * a)
        ctx.set_line_width(w)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()


def linea(ctx, cam, pts, color, prog, w=6, dash=None):
    xy = [cam.xy(*p) for p in pts]
    # progressive by length
    seg = [math.dist(xy[i], xy[i + 1]) for i in range(len(xy) - 1)]
    total = sum(seg) or 1
    objetivo = total * prog
    ctx.new_path()
    ctx.move_to(*xy[0])
    acum = 0
    for i, s in enumerate(seg):
        if acum + s >= objetivo:
            f = (objetivo - acum) / s if s else 0
            ctx.line_to(xy[i][0] + (xy[i + 1][0] - xy[i][0]) * f, xy[i][1] + (xy[i + 1][1] - xy[i][1]) * f)
            break
        ctx.line_to(*xy[i + 1])
        acum += s
    if dash:
        ctx.set_dash(dash)
    ctx.set_source_rgba(0, 0, 0, 0.55 * color[3])  # dark casing so lines read on light terrain too
    ctx.set_line_width(w + 5)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.stroke_preserve()
    for ww, a in ((w * 3, 0.18), (w, 1.0)):
        ctx.set_source_rgba(*color[:3], color[3] * a)
        ctx.set_line_width(ww)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke_preserve()
    ctx.new_path()
    ctx.set_dash([])


def medida(ctx, cam, a, b, texto, prog, alpha):
    (x0, y0), (x1, y1) = cam.xy(*a), cam.xy(*b)
    xk, yk = x0 + (x1 - x0) * prog, y0 + (y1 - y0) * prog
    ctx.set_source_rgba(*B.GOLD[:3], alpha)
    ctx.set_line_width(6)
    ctx.new_path()
    ctx.move_to(x0, y0)
    ctx.line_to(xk, yk)
    ang = math.atan2(y1 - y0, x1 - x0) + math.pi / 2
    for (x, y) in ((x0, y0), (xk, yk)):
        ctx.move_to(x - 16 * math.cos(ang), y - 16 * math.sin(ang))
        ctx.line_to(x + 16 * math.cos(ang), y + 16 * math.sin(ang))
    ctx.stroke()
    if prog > 0.95:
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        B.etiqueta(ctx, texto, mx + 70 * math.cos(ang), my + 70 * math.sin(ang), B.GOLD, alpha, 34)


def punto(ctx, x, y, t, a):
    for r, k in ((26, 0.15), (16, 0.3)):
        ctx.new_path()
        ctx.arc(x, y, r * (1 + 0.15 * math.sin(t * 5)), 0, 2 * math.pi)
        ctx.set_source_rgba(*B.CHILE[:3], k * a)
        ctx.fill()
    ctx.new_path()
    ctx.arc(x, y, 9, 0, 2 * math.pi)
    ctx.set_source_rgba(*B.CHILE[:3], a)
    ctx.fill_preserve()
    ctx.set_source_rgba(1, 1, 1, a)
    ctx.set_line_width(2.5)
    ctx.stroke()


def pin(ctx, x, y, t, a):
    r = 18
    y -= 40 * (1 - a)
    ctx.new_path()
    ctx.arc(x, y - 2.2 * r, r, math.radians(140), math.radians(40))
    ctx.line_to(x, y)
    ctx.close_path()
    ctx.set_source_rgba(*B.GOLD[:3], a)
    ctx.fill()
    ctx.new_path()
    ctx.arc(x, y - 2.2 * r, r * 0.4, 0, 2 * math.pi)
    ctx.set_source_rgba(0.04, 0.06, 0.1, a)
    ctx.fill()


# ------------------------------------------------------------------ frame
def titulo(ctx, txt, alpha, ta, color=B.WHITE):
    ctx.save()
    esc = 0.85 + 0.15 * B.ease_back(ta / 0.4)
    ctx.translate(W / 2, L["titulo_y"])
    ctx.scale(esc, esc)
    ctx.select_font_face(B.FONT_TITLE)
    ctx.set_font_size(L["titulo_tam"])
    tam = L["titulo_tam"] * min(1.0, L["titulo_max"] / max(ctx.text_extents(txt).width, 1))
    B.texto(ctx, txt, 0, 0, tam, color, borde=14, alpha=alpha)
    ctx.restore()


# ------------------------------------------------------------------ satellite basemap
_sat = {}


def satelite():
    """Natural-color world raster as a memory-mapped (H, W, 3) uint8 array, or None."""
    if "img" not in _sat:
        carpeta = os.path.join(B.AQUI, "data", "satelite")
        npy = os.path.join(carpeta, "mundo.npy")
        if not os.path.exists(npy) and os.path.isdir(carpeta):
            fuentes = sorted((f for f in os.listdir(carpeta) if f.lower().endswith((".tif", ".jpg", ".png"))),
                             key=lambda f: -os.path.getsize(os.path.join(carpeta, f)))
            if fuentes:
                from PIL import Image
                Image.MAX_IMAGE_PIXELS = None
                np.save(npy, np.asarray(Image.open(os.path.join(carpeta, fuentes[0])).convert("RGB")))
        _sat["img"] = np.load(npy, mmap_mode="r") if os.path.exists(npy) else None
    return _sat["img"]


def capa_satelite(ctx, cam, brillo_=0.82, vineta=True, bordes=True, caja=None):
    """Satellite basemap for the camera; caja=(x0, y0, w, h) renders only that screen rectangle."""
    img = satelite()
    hi, wi = img.shape[:2]
    cx0, cy0, cw, ch = caja or (0, 0, W, H)
    xs = np.arange(cx0, cx0 + cw, dtype=np.float32)
    ys = np.arange(cy0, cy0 + ch, dtype=np.float32)
    lon = cam.lon + (xs - W / 2) / (cam.k * 111.32 * cam.px_km)
    lat = cam.lat - (ys - H * B.CY) / (110.57 * cam.px_km)
    u = ((lon + 180) / 360 * wi - 0.5) % wi
    v = np.clip((90 - lat) / 180 * hi - 0.5, 0, hi - 1.001)
    u0 = np.floor(u).astype(np.int64)
    v0 = np.floor(v).astype(np.int64)
    fu = (u - u0)[None, :, None]
    fv = (v - v0)[:, None, None]
    u1 = (u0 + 1) % wi
    filas0, filas1 = img[v0], img[v0 + 1]  # only the rows on screen are read from disk
    p = (filas0[:, u0] * (1 - fu) + filas0[:, u1] * fu) * (1 - fv) + (filas1[:, u0] * (1 - fu) + filas1[:, u1] * fu) * fv
    gris = p.mean(axis=2, keepdims=True)
    p = gris + (p - gris) * 1.35  # more saturation
    p = (p - 110) * 1.2 + 110  # more contrast
    p = np.clip(p * brillo_, 0, 255)
    polo = np.clip((lat - 77) / 9, 0, 1)[:, None, None]  # Arctic ice and past the pole: fade to the ocean's blue
    if polo.any():
        p = p * (1 - polo) + np.array([8, 22, 58], np.float32) * polo
    p = p.astype(np.uint8)
    bgra = np.empty((ch, cw, 4), np.uint8)
    bgra[..., 0], bgra[..., 1], bgra[..., 2], bgra[..., 3] = p[..., 2], p[..., 1], p[..., 0], 255
    sup = cairo.ImageSurface.create_for_data(memoryview(bgra), cairo.FORMAT_ARGB32, cw, ch)
    ctx.set_source_surface(sup, cx0, cy0)
    ctx.paint()
    if vineta:  # soft vignette top and bottom so titles and captions read well
        g = cairo.LinearGradient(0, 0, 0, H)
        g.add_color_stop_rgba(0, 0, 0, 0, 0.45)
        g.add_color_stop_rgba(0.3, 0, 0, 0, 0.0)
        g.add_color_stop_rgba(0.62, 0, 0, 0, 0.0)
        g.add_color_stop_rgba(1, 0, 0, 0, 0.5)
        ctx.set_source(g)
        ctx.paint()
    if bordes:
        ctx.new_path()
        for pp in B.paises_para(cam).values():
            B.ruta_anillos(ctx, cam, pp["rings"], pp["bbox"])
        ctx.set_source_rgba(1, 1, 1, 0.28)
        ctx.set_line_width(1.4)
        ctx.stroke()


# ------------------------------------------------------------------ WorldJike-style annotations
def curva(ctx, x, y, a, desde="der"):
    """Big white curved arrow with a drop shadow, sweeping in and pointing at (x, y)."""
    sgn = 1 if desde == "der" else -1
    x0, y0 = x + sgn * 330, y - 240
    cx, cy = x + sgn * 60, y - 260
    pr = min(a, 1.0)
    for sombra in (True, False):
        dx = 10 if sombra else 0
        ctx.save()
        ctx.translate(dx, dx)
        col_ = (0, 0, 0, 0.45 * a) if sombra else (1, 1, 1, a)
        # bezier from (x0, y0) to the tip, drawn up to pr
        n = 30
        pts = []
        for i in range(n + 1):
            tt = i / n * pr
            bx = (1 - tt) ** 2 * x0 + 2 * (1 - tt) * tt * cx + tt ** 2 * (x + sgn * 40)
            by = (1 - tt) ** 2 * y0 + 2 * (1 - tt) * tt * cy + tt ** 2 * (y - 40)
            pts.append((bx, by))
        ctx.new_path()
        ctx.move_to(*pts[0])
        for q in pts[1:]:
            ctx.line_to(*q)
        ctx.set_source_rgba(*col_)
        ctx.set_line_width(34)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()
        if pr > 0.95:
            (ax, ay), (bx, by) = pts[-2], pts[-1]
            ang = math.atan2(by - ay, bx - ax)
            tipx, tipy = bx + math.cos(ang) * 55, by + math.sin(ang) * 55
            ctx.new_path()
            ctx.move_to(tipx, tipy)
            ctx.line_to(bx + math.cos(ang + 1.9) * 60, by + math.sin(ang + 1.9) * 60)
            ctx.line_to(bx + math.cos(ang - 1.9) * 60, by + math.sin(ang - 1.9) * 60)
            ctx.close_path()
            ctx.fill()
        ctx.restore()


def cartel(ctx, txt, x, y, a, y_caja=None):
    """Boxed label (Anton, white frame) high on screen with a thin leader line down to (x, y)."""
    ctx.select_font_face(B.FONT_TITLE)
    ctx.set_font_size(88)
    ext = ctx.text_extents(txt)
    y_caja = L["cartel_y"] if y_caja is None else y_caja
    w, h = min(ext.width + 60, L["cartel_max"]), 120
    cx = min(max(x, L["x0"] + w / 2), L["x1"] - w / 2)
    lin = B.suave(a * 1.6)
    ctx.set_source_rgba(1, 1, 1, 0.9 * a)
    ctx.set_line_width(4)
    ctx.move_to(cx, y_caja + h / 2)
    ctx.line_to(cx + (x - cx) * lin, y_caja + h / 2 + (y - y_caja - h / 2) * lin)
    ctx.stroke()
    ctx.new_path()
    ctx.rectangle(cx - w / 2, y_caja - h / 2, w, h)
    ctx.set_source_rgba(0, 0, 0, 0.35 * a)
    ctx.fill_preserve()
    ctx.set_source_rgba(1, 1, 1, a)
    ctx.set_line_width(6)
    ctx.stroke()
    B.texto(ctx, txt, cx, y_caja, 88 * min(1.0, 660 / max(ext.width, 1)), (1, 1, 1, 1), alpha=a)


def anillo(ctx, x, y, t, a, color):
    for k in range(2):
        f = ((t * 0.8 + k * 0.5) % 1.0)
        ctx.new_path()
        ctx.arc(x, y, 18 + 70 * f, 0, 2 * math.pi)
        ctx.set_source_rgba(*color[:3], a * (1 - f) * 0.9)
        ctx.set_line_width(10)
        ctx.stroke()
    ctx.new_path()
    ctx.arc(x, y, 18, 0, 2 * math.pi)
    ctx.set_source_rgba(*color[:3], a)
    ctx.fill()


def arco(ctx, p0, p1, prog, color, a):
    (x0, y0), (x1, y1) = p0, p1
    mx, my = (x0 + x1) / 2, (y0 + y1) / 2 - 0.25 * math.dist(p0, p1)
    ctx.new_path()
    ctx.move_to(x0, y0)
    n = 40
    for i in range(1, int(n * prog) + 1):
        tt = i / n
        ctx.line_to((1 - tt) ** 2 * x0 + 2 * (1 - tt) * tt * mx + tt ** 2 * x1,
                    (1 - tt) ** 2 * y0 + 2 * (1 - tt) * tt * my + tt ** 2 * y1)
    ctx.set_source_rgba(*color[:3], 0.9 * a)
    ctx.set_line_width(6)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()


def subtitulos_karaoke(ctx, t, subs):
    """One line, big italic white words with a black outline; the word being spoken turns gold."""
    act = next((s for s in subs if s[0] <= t < s[1]), None)
    if not act:
        return
    ini, fin, txt = act
    palabras = txt.split(" ")
    pesos = [len(p) + 2 for p in palabras]
    tot = sum(pesos)
    k, acum = 0, ini
    for k, pz in enumerate(pesos):
        acum += (fin - ini) * pz / tot
        if t < acum:
            break
    tam = L["sub_tam"]
    ctx.select_font_face(B.FONT_UI, cairo.FONT_SLANT_ITALIC, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(tam)
    esp = ctx.text_extents(" ").x_advance + 6
    anchos = [ctx.text_extents(p).x_advance for p in palabras]
    total = sum(anchos) + esp * (len(palabras) - 1)
    escala = min(1.0, L["sub_max"] / total)
    edad = t - ini
    pop = 0.9 + 0.1 * B.ease_back(min(edad / 0.15, 1))
    ctx.save()
    ctx.translate(L["sub_x"], L["sub_y"])
    ctx.scale(escala * pop, escala * pop)
    x = -total / 2
    for i, (p, w_) in enumerate(zip(palabras, anchos)):
        ctx.move_to(x, 0)
        ctx.text_path(p)
        ctx.set_source_rgba(0, 0, 0, 1)
        ctx.set_line_width(12)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke_preserve()
        ctx.set_source_rgba(*(B.GOLD if i == k else B.WHITE)[:3], 1)
        ctx.fill()
        x += w_ + esp
    ctx.restore()


# ------------------------------------------------------------------ Twemoji icons (CC BY 4.0)
_iconos = {}


def icono(e, tam=200, blanco=True):
    """Twemoji icon as a cairo surface (white silhouette by default). Downloads the SVG once to data/iconos/."""
    clave = (e, tam, blanco)
    if clave not in _iconos:
        import io
        import cairosvg
        codigo = "-".join(f"{ord(c):x}" for c in e if ord(c) != 0xFE0F)
        carpeta = os.path.join(B.AQUI, "data", "iconos")
        ruta = os.path.join(carpeta, f"{codigo}.svg")
        if not os.path.exists(ruta):
            import requests
            os.makedirs(carpeta, exist_ok=True)
            r = requests.get(f"https://raw.githubusercontent.com/jdecked/twemoji/main/assets/svg/{codigo}.svg", timeout=30)
            r.raise_for_status()
            open(ruta, "wb").write(r.content)
        sup = cairo.ImageSurface.create_from_png(io.BytesIO(cairosvg.svg2png(url=ruta, output_width=tam, output_height=tam)))
        if blanco:
            blanca = cairo.ImageSurface(cairo.FORMAT_ARGB32, tam, tam)
            c2 = cairo.Context(blanca)
            c2.set_source_rgba(1, 1, 1, 1)
            c2.mask_surface(sup, 0, 0)
            sup = blanca
        _iconos[clave] = sup
    return _iconos[clave]


def hexagono(ctx, x, y, r):
    ctx.new_path()
    for k in range(6):
        ang = math.radians(60 * k - 90)
        (ctx.move_to if k == 0 else ctx.line_to)(x + r * math.cos(ang), y + r * math.sin(ang))
    ctx.close_path()


def insignia(ctx, x, y, e, color, a, r=130):
    """Glowing hexagon badge with a white icon (GeoGlobeTales style)."""
    esc = B.ease_back(min(a, 1.0))
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(esc, esc)
    for rr, al in ((r + 40, 0.10), (r + 22, 0.18), (r + 8, 0.30)):
        hexagono(ctx, 0, 0, rr)
        ctx.set_source_rgba(*color[:3], al * a)
        ctx.fill()
    hexagono(ctx, 0, 0, r)
    g = cairo.LinearGradient(0, -r, 0, r)
    g.add_color_stop_rgba(0, *[min(1, c * 1.25) for c in color[:3]], 0.92 * a)
    g.add_color_stop_rgba(1, *[c * 0.75 for c in color[:3]], 0.92 * a)
    ctx.set_source(g)
    ctx.fill()
    hexagono(ctx, 0, 0, r * 0.86)
    ctx.set_source_rgba(1, 1, 1, 0.8 * a)
    ctx.set_line_width(4)
    ctx.stroke()
    tam = int(r * 1.0)
    ctx.set_source_surface(icono(e, tam), -tam / 2, -tam / 2)
    ctx.paint_with_alpha(a)
    ctx.restore()


def marca(ctx, txt, x, y, a, color, caja=False, t=0.0):
    """Dot on the place, thin leader line up, name above (yellow or white), optional dashed square."""
    largo = 150 * B.suave(a * 1.5)
    ctx.set_source_rgba(*color[:3], a)
    ctx.set_line_width(4)
    ctx.move_to(x, y)
    ctx.line_to(x, y - largo)
    ctx.stroke()
    ctx.new_path()
    ctx.arc(x, y, 13, 0, 2 * math.pi)
    ctx.set_source_rgba(1, 1, 1, a)
    ctx.fill()
    if caja:
        lado = 120
        ctx.save()
        ctx.set_dash([18, 12], t * 40)
        ctx.rectangle(x - lado / 2, y - lado / 2, lado, lado)
        ctx.set_source_rgba(1, 1, 1, 0.95 * a)
        ctx.set_line_width(5)
        ctx.stroke()
        ctx.restore()
    if a > 0.4:
        ctx.select_font_face(B.FONT_UI, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        tam = 62
        ctx.set_font_size(tam)
        ext = ctx.text_extents(txt)
        tx = min(max(x, L["x0"] + ext.width / 2), L["x1"] - ext.width / 2)
        for dx, dy, cc in ((4, 5, (0, 0, 0, 0.7 * a)), (0, 0, (*color[:3], a))):
            ctx.move_to(tx - ext.width / 2 - ext.x_bearing + dx, y - largo - 22 + dy)
            ctx.set_source_rgba(*cc)
            ctx.show_text(txt)


def silueta(ctx, x, y, r, a):
    ctx.save()
    ctx.new_path()
    ctx.arc(x, y, r, 0, 2 * math.pi)
    ctx.clip()
    g = cairo.LinearGradient(0, y - r, 0, y + r)
    g.add_color_stop_rgba(0, 0.16, 0.36, 0.4, a)
    g.add_color_stop_rgba(1, 0.05, 0.15, 0.18, a)
    ctx.set_source(g)
    ctx.paint()
    ctx.set_source_rgba(0, 0, 0, a)
    ctx.new_path()
    ctx.arc(x, y - r * 0.18, r * 0.34, 0, 2 * math.pi)
    ctx.fill()
    ctx.new_path()
    ctx.arc(x, y + r * 0.95, r * 0.75, math.pi, 2 * math.pi)
    ctx.fill()
    ctx.restore()


_banderas = {}


def bandera(a3):
    """Flag of a country as a cairo surface (None if there is no flag)."""
    if a3 not in _banderas:
        iso2 = B.ISO2.get(a3)
        ruta = os.path.join(B.AQUI, "data", "banderas", f"{iso2}.svg") if iso2 else ""
        if ruta and os.path.exists(ruta):
            import io
            import cairosvg
            png = cairosvg.svg2png(url=ruta, output_width=1200, output_height=900)
            _banderas[a3] = ondear(cairo.ImageSurface.create_from_png(io.BytesIO(png)))
        else:
            _banderas[a3] = None
    return _banderas[a3]


def ondear(sup):
    """Make a flat flag look like waving cloth: sideways ripple plus light and shadow folds."""
    w, h = sup.get_width(), sup.get_height()
    a = np.ndarray((h, w, 4), np.uint8, sup.get_data(), strides=(sup.get_stride(), 4, 1)).astype(np.float32)
    xs = np.arange(w, dtype=np.float32)
    ys = np.arange(h, dtype=np.float32)[:, None]
    fase = xs / w * 2 * math.pi * 2.2 + ys / h * 1.2
    desp = (np.sin(fase) * h * 0.025).astype(np.int64)
    filas = np.clip(ys.astype(np.int64) + desp, 0, h - 1)
    a = a[filas, xs.astype(np.int64)[None, :]]
    luz = 1.0 + 0.22 * np.cos(fase)[..., None]
    a[..., :3] = np.clip(a[..., :3] * luz, 0, 255)
    out = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    dst = np.ndarray((h, w, 4), np.uint8, out.get_data(), strides=(out.get_stride(), 4, 1))
    dst[:] = a.astype(np.uint8)
    out.mark_dirty()
    return out


def sombra_region(ctx, cam, rings, a=1.0):
    """Drop shadow under a region, for the 3D 'sticker' look."""
    ctx.save()
    ctx.translate(8, 12)
    for w, al in ((22, 0.12), (12, 0.2), (0, 0.35)):
        ctx.new_path()
        B.ruta_anillos(ctx, cam, rings)
        ctx.set_source_rgba(0, 0, 0, al * a)
        if w:
            ctx.set_line_width(w)
            ctx.set_line_join(cairo.LINE_JOIN_ROUND)
            ctx.stroke()
        else:
            ctx.fill()
    ctx.restore()


def rellenar_bandera(ctx, cam, key, alpha, borde=(1, 1, 1, 0.5)):
    """Fill a region with its flag, framed on the part of the region that is on screen."""
    sup = bandera(key.partition("@")[0])
    if sup is None:
        return False
    rings = region(key, cam)
    xs = np.concatenate([cam.xy_arr(r)[0] for r in rings])
    ys = np.concatenate([cam.xy_arr(r)[1] for r in rings])
    x0, x1 = max(xs.min(), 0), min(xs.max(), W)
    y0, y1 = max(ys.min(), 0), min(ys.max(), H)
    if x1 <= x0 or y1 <= y0:
        return True
    sw, sh = sup.get_width(), sup.get_height()
    # stretch toward the region's shape (so thin countries show every stripe), at most 4x distortion
    kx, ky = (x1 - x0) / sw, (y1 - y0) / sh
    if kx > ky:
        ky = max(ky, kx / 4)
    else:
        kx = max(kx, ky / 4)
    ctx.save()
    ctx.new_path()
    B.ruta_anillos(ctx, cam, rings)
    ctx.clip_preserve()
    ctx.set_source_rgba(*B.LAND[:3], 1)
    ctx.fill_preserve()
    ctx.translate((x0 + x1) / 2 - sw * kx / 2, (y0 + y1) / 2 - sh * ky / 2)
    ctx.scale(kx, ky)
    ctx.set_source_surface(sup, 0, 0)
    ctx.paint_with_alpha(alpha)
    ctx.restore()
    ctx.new_path()
    B.ruta_anillos(ctx, cam, rings)
    ctx.set_source_rgba(*borde)
    ctx.set_line_width(2)
    ctx.stroke()
    return True


def cara(ctx, x, y, t, a, s=1.0, mira=(0, 0)):
    """Countryball-style eyes; blink every ~3.5 s."""
    fase = (t * 1.0 + x * 0.001) % 3.5
    abre = 0.12 if fase < 0.12 else 1.0
    for dx in (-34 * s, 34 * s):
        ctx.save()
        ctx.translate(x + dx, y)
        ctx.scale(1, abre)
        ctx.new_path()
        ctx.arc(0, 0, 24 * s, 0, 2 * math.pi)
        ctx.set_source_rgba(1, 1, 1, a)
        ctx.fill_preserve()
        ctx.set_source_rgba(0.02, 0.03, 0.05, a)
        ctx.set_line_width(5 * s)
        ctx.stroke()
        if abre > 0.5:
            ctx.new_path()
            ctx.arc(mira[0] * s, mira[1] * s, 10 * s, 0, 2 * math.pi)
            ctx.fill()
        ctx.restore()


def globo(ctx, x, y, txt, a, o=(0, -170)):
    """Speech bubble with a tail pointing at (x, y). Kept inside the Shorts safe zone."""
    if a <= 0:
        return
    esc = B.ease_back(min(a, 1.0))
    ctx.select_font_face(B.FONT_UI, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    tam = 44
    ctx.set_font_size(tam)
    # wrap to 560 px
    lineas, act = [], ""
    for p in txt.split(" "):
        prueba = (act + " " + p).strip()
        if ctx.text_extents(prueba).width > 560 and act:
            lineas.append(act)
            act = p
        else:
            act = prueba
    lineas.append(act)
    ancho = max(ctx.text_extents(l).width for l in lineas) + 64
    alto = len(lineas) * (tam + 12) + 44
    cx, cy = x + o[0], y + o[1]
    bx = min(max(cx - ancho / 2, L["x0"]), L["x1"] - ancho)
    by = min(max(cy - alto / 2, L["y0"]), L["y1"] - alto)
    ctx.save()
    pivx, pivy = bx + ancho / 2, by + alto / 2
    ctx.translate(pivx, pivy)
    ctx.scale(esc, esc)
    ctx.translate(-pivx, -pivy)
    # tail
    base = min(max(x, bx + 50), bx + ancho - 50)
    ty = by + alto if y > by + alto / 2 else by
    ctx.new_path()
    ctx.move_to(base - 22, ty)
    ctx.line_to(x, y - 30 if y > ty else y + 30)
    ctx.line_to(base + 22, ty)
    ctx.close_path()
    B.redondeado(ctx, bx, by, ancho, alto, 30)
    ctx.set_source_rgba(0.02, 0.03, 0.05, 0.9 * a)
    ctx.set_line_width(10)
    ctx.stroke_preserve()
    ctx.set_source_rgba(1, 1, 1, a)
    ctx.fill()
    ctx.set_source_rgba(0.04, 0.06, 0.1, a)
    for i, l in enumerate(lineas):
        ext = ctx.text_extents(l)
        ctx.move_to(bx + ancho / 2 - ext.width / 2 - ext.x_bearing, by + 22 + tam + i * (tam + 12) - 6)
        ctx.show_text(l)
    ctx.restore()


_fotos = {}


def foto(src):
    """Photo as a cairo surface (cached). src: file name in data/fotos/ or a path."""
    if src not in _fotos:
        from PIL import Image
        ruta = src if os.path.isabs(src) else os.path.join(B.AQUI, "data", "fotos", src)
        im = Image.open(ruta).convert("RGB")
        im.thumbnail((1400, 1400))
        a = np.array(im)
        bgra = np.dstack([a[..., 2], a[..., 1], a[..., 0], np.full(a.shape[:2], 255, np.uint8)]).copy()
        _fotos[src] = cairo.ImageSurface.create_for_data(memoryview(bgra), cairo.FORMAT_ARGB32, im.width, im.height)
        _fotos[src + "#datos"] = bgra  # keep the buffer alive
    return _fotos[src]


def _pintar_recorte(ctx, sup, x, y, w, h, zoom):
    """Paint sup covering the box (x, y, w, h), scaled up by zoom around the center (Ken Burns)."""
    sw, sh = sup.get_width(), sup.get_height()
    k = max(w / sw, h / sh) * zoom
    ctx.save()
    ctx.rectangle(x, y, w, h)
    ctx.clip()
    ctx.translate(x + w / 2 - sw * k / 2, y + h / 2 - sh * k / 2)
    ctx.scale(k, k)
    ctx.set_source_surface(sup, 0, 0)
    ctx.get_source().set_filter(cairo.FILTER_GOOD)
    ctx.paint()
    ctx.restore()


def tarjeta_foto(ctx, f, ta, a):
    """Polaroid-style photo card inside the Shorts safe zone, popping in and slowly zooming."""
    sup = foto(f["src"])
    ancho = f.get("ancho", L["foto_ancho"])
    sw, sh = sup.get_width(), sup.get_height()
    alto = min(ancho * sh / sw, L["foto_alto"])
    marco, pie = 18, (70 if f.get("t") else 18)
    cw, ch = ancho + 2 * marco, alto + marco + pie
    cx = {"izq": L["x0"] + cw / 2, "der": L["x1"] - cw / 2}.get(f.get("pos", "centro"), L["cx"])
    cy = (L["y0"] + L["y1"]) / 2
    esc = B.ease_back(min(a, 1.0))
    ctx.save()
    ctx.translate(cx, cy)
    ctx.rotate(math.radians(f.get("rot", -2.5)))
    ctx.scale(esc, esc)
    ctx.translate(-cw / 2, -ch / 2)
    ctx.set_source_rgba(0, 0, 0, 0.45 * a)  # shadow
    B.redondeado(ctx, 10, 14, cw, ch, 10)
    ctx.fill()
    ctx.set_source_rgba(0.96, 0.94, 0.9, a)
    B.redondeado(ctx, 0, 0, cw, ch, 10)
    ctx.fill()
    _pintar_recorte(ctx, sup, marco, marco, ancho, alto, 1.0 + 0.04 * max(ta - f.get("d", 0.5), 0))
    if f.get("t"):
        ctx.select_font_face(B.FONT_UI, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
        ctx.set_font_size(36)
        ext = ctx.text_extents(f["t"])
        ctx.set_source_rgba(0.1, 0.1, 0.12, a)
        ctx.move_to(cw / 2 - ext.width / 2 - ext.x_bearing, marco + alto + pie / 2 + 13)
        ctx.show_text(f["t"])
    ctx.restore()


def retrato(ctx, x, y, r, ta, a, src, nombre=None):
    """Round portrait with a gold ring and an optional name tag."""
    esc = B.ease_back(min(a, 1.0))
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(esc, esc)
    ctx.new_path()
    ctx.arc(0, 0, r + 10, 0, 2 * math.pi)
    ctx.set_source_rgba(*B.GOLD[:3], a)
    ctx.fill()
    ctx.new_path()
    ctx.arc(0, 0, r, 0, 2 * math.pi)
    ctx.clip()
    _pintar_recorte(ctx, foto(src), -r, -r, 2 * r, 2 * r, 1.0 + 0.03 * ta)
    ctx.restore()
    if nombre:
        B.etiqueta(ctx, nombre, x, y + r * esc + 34, B.GOLD, a, 34)


def creditos(v):
    """Credit lines for the photos a video uses (from data/fotos/creditos.json)."""
    import json
    ruta = os.path.join(B.AQUI, "data", "fotos", "creditos.json")
    datos = json.load(open(ruta)) if os.path.exists(ruta) else {}
    usadas = []
    for e in v["escenas"]:
        usadas += [f["src"] for f in e.get("fotos", []) + e.get("retratos", [])]
    out = []
    for src in dict.fromkeys(usadas):
        c = datos.get(src)
        out.append(f'{c["titulo"]}: {c["autor"]}, {c["licencia"]}, via Wikimedia Commons' if c else f"{src}: (sin crédito)")
    return out


def mapa_base(ctx, cam, prota, colores, a_esc, relieve=True, lagos=(), a_lagos=1.0, banderas=False, estilo="vector",
              relleno="suave"):
    sat = estilo == "satelite" and satelite() is not None
    if sat:
        capa_satelite(ctx, cam)
        relieve = False
    else:
        B.fondo(ctx, cam)
        B.mundo(ctx, cam)
    for key, c in colores.items():
        if relleno == "rayado" and c not in ("grey",):  # translucent color + diagonal hatching + white glow edge
            rayado(ctx, cam, key, col(c), 0.35 + 0.65 * a_esc)
            continue
        if relleno == "solido" and c not in ("grey",):  # WorldJike / Que Tiene look: flat color, terrain still visible
            relleno_solido(ctx, cam, key, col(c), 0.35 + 0.65 * a_esc)
            continue
        if sat and c not in ("grey",):  # satellite: strong color with a soft glow (GeoGlobeTales style)
            rellenar(ctx, cam, key, col(c, 0.55 * a_esc + 0.15), (1, 1, 1, 0.55))
            brillo(ctx, cam, key, 0.5 * a_esc, col(c))
            continue
        if banderas and c not in ("grey", "red") and rellenar_bandera(ctx, cam, key, 0.25 * a_esc + 0.15,
                                                                      (1, 1, 1, 0.3)):
            continue
        rellenar(ctx, cam, key, col(c, (0.35 if sat else 0.6) * a_esc + 0.15))
    for key in prota:
        if relleno == "rayado":
            rayado(ctx, cam, key, B.CHILE, 1.0)
            continue
        if sat:
            sombra_region(ctx, cam, region(key, cam))
        if not (banderas and rellenar_bandera(ctx, cam, key, 1.0, (1, 1, 1, 0.9))):
            rellenar(ctx, cam, key, B.CHILE, (1, 1, 1, 0.6))
    if relieve:
        capa_relieve(ctx, cam)
    for lg in lagos:
        ctx.new_path()
        B.ruta_anillos(ctx, cam, lago(lg["n"]))
        ctx.set_source_rgba(*col(lg.get("c", "blue"))[:3], 0.85 * a_lagos)
        ctx.fill()
    for key in prota:
        if relleno != "rayado":
            brillo(ctx, cam, key, 0.6 + 0.4 * a_esc, B.GOLD if sat else B.CHILE)


def dibujar(ctx, t, escenas, total):
    i = max(k for k, e in enumerate(escenas) if e["ini"] <= t or k == 0)
    e = escenas[i]
    ta = t - e["ini"]
    prev = escenas[i - 1].get("cam_fin", escenas[i - 1]["cam"]) if i > 0 else e["cam"]
    cam = B.interp_cam(prev, e["cam"], ta / 1.3)
    if e.get("cam_fin") and ta > 1.3:  # slow push-in during the scene so the picture never sits still
        f = (ta - 1.3) / max(e["dur"] - 1.3, 0.1)
        cam = B.interp_cam(e["cam"], e["cam_fin"], 0.5 * f + 0.5 * f * f * (3 - 2 * f) if f < 1 else 1)
    aparece = lambda d, dur=0.45: B.suave((ta - d) / dur)  # noqa: E731

    ya = 1.0 if i == 0 and e.get("pantalla") else None  # the opening continues the cover: no fade-in
    mapa_base(ctx, cam, e.get("prota", []), e.get("colores", {}), ya or aparece(0.1, 0.5),
              e.get("relieve", True), e.get("lagos", []), ya or aparece(0.3, 0.8), e.get("banderas", False),
              e.get("estilo", "vector"), e.get("relleno", "suave"))
    if e.get("foco"):
        foco(ctx, cam, e["foco"], 1.0)
    if e.get("tablero"):
        tablero(ctx, e["tablero"], ta, t, ya or aparece(0.0, 0.35))
    if e.get("paneles"):
        paneles(ctx, e, ta)
    for ar in e.get("arcos", []):
        p = aparece(ar.get("d", 0.5), 1.2)
        if p > 0:
            arco(ctx, cam.xy(*ar["a"]), cam.xy(*ar["b"]), p, col(ar.get("c", "white")), 1.0)
    for an in e.get("anillos", []):
        a = aparece(an.get("d", 0.4), 0.3)
        if a > 0:
            anillo(ctx, *cam.xy(*an["ll"]), t, a, col(an.get("c", "red")))
    for rv in e.get("rios", []):
        p = aparece(rv.get("d", 0.4), rv.get("dur", 1.8))
        if p > 0:
            for ln in rio(rv["n"], rv.get("caja")):
                linea(ctx, cam, ln, col(rv.get("c", "blue")), p, rv.get("w", 4))
    if e.get("rio"):
        r = e["rio"]
        linea(ctx, cam, eje(r["region"]), col(r.get("c", "blue")), aparece(r.get("d", 0.4), 1.6), w=5)
    for ln in e.get("lineas", []):
        p = aparece(ln.get("d", 0.6), ln.get("dur", 1.5))
        if p > 0:
            linea(ctx, cam, ln["pts"], col(ln.get("c", "gold")), p, ln.get("w", 6), ln.get("dash"))
    for m in e.get("medidas", []):
        p = aparece(m.get("d", 0.6), 1.4)
        if p > 0:
            medida(ctx, cam, m["a"], m["b"], m["t"], p, 1.0)
    for f in e.get("flechas", []):
        a = aparece(f.get("d", 0.8), 0.6)
        if a > 0:
            (x0, y0), (x1, y1) = cam.xy(*f["a"]), cam.xy(*f["b"])
            B.flecha(ctx, x0, y0, x0 + (x1 - x0) * a, y0 + (y1 - y0) * a, col(f.get("c", "gold")), a, 9)
    extras(ctx, cam, e, t, aparece)
    for p in e.get("puntos", []):
        a = aparece(p.get("d", 0.3))
        if a > 0:
            punto(ctx, *cam.xy(*p["ll"]), t, a)
    for p in e.get("pines", []):
        a = aparece(p.get("d", 0.6), 0.4)
        if a > 0:
            x, y = cam.xy(*p["ll"])
            pin(ctx, x, y, t, a)
            if p.get("t"):
                B.etiqueta(ctx, p["t"], x, y - 100, B.GOLD, a, 32)
    for et in e.get("etiquetas", []):
        a = aparece(et.get("d", 0.5))
        if a <= 0:
            continue
        x, y = cam.xy(*et["ll"])
        if et.get("big"):
            B.texto(ctx, et["t"], x, y, et.get("size", 54), col(et.get("c", "white")), borde=7, alpha=a * 0.95)
        else:
            B.etiqueta(ctx, et["t"], x, y, col(et.get("c", "gold")), a, et.get("size", 34))

    for cv in e.get("curvas", []):
        a = aparece(cv.get("d", 0.6), 0.35)
        if a > 0:
            curva(ctx, *cam.xy(*cv["ll"]), a, cv.get("desde", "der"))
    for ct in e.get("carteles", []):
        a = aparece(ct.get("d", 0.4), 0.4)
        if a > 0:
            cartel(ctx, ct["t"], *cam.xy(*ct["ll"]), a)
    if e.get("foto_completa"):
        fc = e["foto_completa"]
        a = aparece(fc.get("d", 0.3), 0.35)
        if a > 0:
            ctx.save()
            ctx.push_group()
            _pintar_recorte(ctx, foto(fc["src"]), 0, 0, W, H, 1.0 + 0.035 * ta)
            ctx.pop_group_to_source()
            ctx.paint_with_alpha(a)
            ctx.restore()
            if fc.get("t"):
                B.etiqueta(ctx, fc["t"], L["cx"], L["y1"] - 10, B.GOLD, a, 38)
    for mk in e.get("marcas", []):
        a = aparece(mk.get("d", 0.4), 0.5)
        if a > 0:
            marca(ctx, mk["t"], *cam.xy(*mk["ll"]), a, col(mk.get("c", "gold")), mk.get("caja", False), t)
    for ic in e.get("iconos", []):
        a = aparece(ic.get("d", 0.5), 0.35)
        if a > 0:
            insignia(ctx, *cam.xy(*ic["ll"]), ic["e"], col(ic.get("c", "gold")), a, ic.get("r", 120))
    for r in e.get("retratos", []):
        a = aparece(r.get("d", 0.5), 0.4)
        if a > 0:
            x_, y_ = cam.xy(*r["ll"])
            rr = r.get("r", 95)
            if r.get("silueta"):
                for gw, ga in ((26, 0.15), (14, 0.3), (6, 0.9)):
                    ctx.new_path()
                    ctx.arc(x_, y_, rr + gw / 2, 0, 2 * math.pi)
                    ctx.set_source_rgba(1, 1, 1, ga * a)
                    ctx.set_line_width(gw)
                    ctx.stroke()
                silueta(ctx, x_, y_, rr, a)
                if r.get("t"):
                    B.etiqueta(ctx, r["t"], x_, y_ + rr + 34, B.WHITE, a, 34)
            else:
                retrato(ctx, x_, y_, rr, ta, a, r["src"], r.get("t"))
    fotos_e = e.get("fotos", [])
    if fotos_e:
        a_osc = max(aparece(f.get("d", 0.5), 0.4) for f in fotos_e)
        ctx.set_source_rgba(0.02, 0.04, 0.07, 0.45 * a_osc)  # dim the map behind the photo
        ctx.paint()
    for f in fotos_e:
        a = aparece(f.get("d", 0.5), 0.4)
        if a > 0:
            tarjeta_foto(ctx, f, ta, a)
    for c in e.get("caras", []):
        a = aparece(c.get("d", 0.2), 0.3)
        if a > 0:
            cara(ctx, *cam.xy(*c["ll"]), t, a, c.get("s", 1.0), c.get("mira", (0, 0)))
    for g in e.get("dice", []):
        a = B.suave((ta - g.get("d", 0.8)) / 0.35)
        if a > 0:
            globo(ctx, *cam.xy(*g["ll"]), g["t"], a, g.get("o", (0, -170)))

    fin = 1 - B.suave((ta - e["dur"] + 0.2) / 0.3) if i + 1 < len(escenas) else 1
    if e.get("pantalla"):  # opening line: the oddity in big type (same block as the cover, so the cut is seamless)
        pa = e["pantalla"]
        pop = 1.0 if i == 0 else 1 + 0.12 * (1 - B.ease_back(min(ta / 0.3, 1)))
        bloque_texto(ctx, pa["l1"], pa["l2"], fin, pop)
    if e.get("titulo"):
        titulo(ctx, e.get("titulo", ""), B.suave(ta / 0.35) * fin, ta, col(e.get("tc", "white")))
    if e.get("cta"):
        a = aparece(0.3, 0.4)
        ctx.new_path()
        B.redondeado(ctx, W / 2 - 340, H * 0.54 - 70, 600, 140, 70)
        ctx.set_source_rgba(0.9, 0.1, 0.15, a)
        ctx.fill()
        B.texto(ctx, "SUBSCRIBE", W / 2 - 40, H * 0.54, 84, B.WHITE, alpha=a)
    ctx.set_source_rgba(0, 0, 0, 0.5)
    ctx.rectangle(0, 0, W, 12)
    ctx.fill()
    ctx.set_source_rgba(*B.GOLD)
    ctx.rectangle(0, 0, W * t / total, 12)
    ctx.fill()


def foco(ctx, cam, keys, a, k=0.66):
    """Contrast like the niche's outliers: everything but the protagonist goes dark, so its shape pops on a phone."""
    if a <= 0:
        return
    ctx.new_path()
    ctx.rectangle(0, 0, W, H)
    for key in keys:
        B.ruta_anillos(ctx, cam, region(key, cam))
    ctx.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
    ctx.set_source_rgba(0.01, 0.02, 0.04, k * a)
    ctx.fill()
    ctx.set_fill_rule(cairo.FILL_RULE_WINDING)


def bloque_texto(ctx, l1, l2, a=1.0, pop=1.0):
    """The cover's two big lines on a dark band (also used by the 'pantalla' opening scene, so the cut is seamless)."""
    ctx.save()
    ctx.translate(W / 2, sum(L["port_y"]) / 2)
    ctx.scale(pop, pop)
    ctx.translate(-W / 2, -sum(L["port_y"]) / 2)
    ctx.set_source_rgba(0, 0, 0, 0.35 * a)
    ctx.rectangle(-W, L["port_rect"][0], 3 * W, L["port_rect"][1])
    ctx.fill()
    for txt, y, tam, c in ((l1, L["port_y"][0], 130, B.WHITE), (l2, L["port_y"][1], 170, B.CHILE)):
        ctx.select_font_face(B.FONT_TITLE)
        ctx.set_font_size(tam)
        tam = tam * min(1.0, L["port_max"] / max(ctx.text_extents(txt).width, 1))
        B.texto(ctx, txt, W / 2, y, tam, c, borde=16, alpha=a)
    ctx.restore()


def portada(ctx, v):
    p = v["portada"]
    cam = B.Camara(*p["cam"])
    mapa_base(ctx, cam, p.get("prota", []), p.get("colores", {}), 1.0, p.get("relieve", True), p.get("lagos", []),
              banderas=v.get("banderas", False), estilo=v.get("estilo", "vector"), relleno=v.get("relleno", "suave"))
    if p.get("foco"):
        foco(ctx, cam, p["foco"], 1.0)
    extras(ctx, cam, p, 3.0, lambda d, dur=0.45: 1.0)
    for c in p.get("caras", []):
        cara(ctx, *cam.xy(*c["ll"]), 0, 1, c.get("s", 1.0), c.get("mira", (0, 0)))
    for pt in p.get("puntos", []):
        punto(ctx, *cam.xy(*pt), 0, 1)
    for m in p.get("medidas", []):
        medida(ctx, cam, m["a"], m["b"], m["t"], 1.0, 1.0)
    for ln in p.get("lineas", []):
        linea(ctx, cam, ln["pts"], col(ln.get("c", "gold")), 1.0, ln.get("w", 6))
    bloque_texto(ctx, p["l1"], p["l2"])


# ------------------------------------------------------------------ build
def ruta_voz(v, i, e):
    """Voice file of scene i; the name carries a hash of the text, so editing a line never reuses a stale take."""
    import hashlib
    txt = e.get("voz_tts", e["voz"])
    h = hashlib.md5(f"{B.VOZ}|{txt}".encode()).hexdigest()[:8]
    return os.path.join(SALIDA, "tmp", v["id"], f"voz_{i:02d}_{h}.wav")


def preparar_voces(v):
    tmp = os.path.join(SALIDA, "tmp", v["id"])
    os.makedirs(tmp, exist_ok=True)
    for i, e in enumerate(v["escenas"]):
        B.tts_en(e.get("voz_tts", e["voz"]), ruta_voz(v, i, e))


def sfx_tic():
    t = np.arange(int(0.03 * SR)) / SR
    return (np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 180) * 0.35).astype(np.float32)


def sfx_impacto():
    """Low thud for stamps."""
    t = np.arange(int(0.45 * SR)) / SR
    golpe = np.sin(2 * np.pi * (110 - 60 * t) * t) * np.exp(-t * 9)
    ruido = np.random.default_rng(7).standard_normal(len(t)) * np.exp(-t * 40) * 0.25
    return ((golpe + ruido) * 0.9).astype(np.float32)


def sfx_corte():
    """Bright noise sweep for a cut / split."""
    t = np.arange(int(0.3 * SR)) / SR
    ruido = np.random.default_rng(3).standard_normal(len(t))
    tono = np.sin(2 * np.pi * (3000 - 6000 * t) * t)
    return ((ruido * 0.25 + tono * 0.3) * np.sin(np.pi * t / 0.3) ** 2 * 0.8).astype(np.float32)


def armar(v):
    """Voice timing, audio mix and scene/caption timeline of a video. Returns (escenas, subs, total, ruta_audio)."""
    tmp = os.path.join(SALIDA, "tmp", v["id"])
    t, pistas = 0.4 + PORTADA_S, []
    for i, e in enumerate(v["escenas"]):
        a = B.tts_en(e.get("voz_tts", e["voz"]), ruta_voz(v, i, e))
        pistas.append((t, len(a) / SR, a))
        t += len(a) / SR + e.get("pausa", 0.35)
    total = t + 0.6
    n = int(total * SR)
    voz, sfx = np.zeros(n, np.float32), np.zeros(n, np.float32)
    rng = np.random.default_rng(len(v["id"]))
    for i, (ini, dur, a) in enumerate(pistas):
        p = int(ini * SR)
        voz[p:p + len(a)] += a[: n - p]
        if i:
            w = B.P.whoosh(rng)
            q = max(p - int(0.2 * SR), 0)
            sfx[q:q + len(w)] += w[: n - q]
    for i, (ini, dur, a) in enumerate(pistas):
        vis = PORTADA_S if i == 0 else ini - 0.2
        e_ = v["escenas"][i]
        for g in e_.get("dice", []) + e_.get("fotos", []) + e_.get("retratos", []) + e_.get("iconos", []):
            pp = B.P.pop()
            q = int((vis + g.get("d", 0.5 if "src" in g else 0.8)) * SR)
            sfx[q:q + len(pp)] += pp[: max(n - q, 0)] * 1.6
    for i, (ini, dur, a) in enumerate(pistas):  # one sound per on-screen action (stamp, counter, cut, mover)
        vis = PORTADA_S if i == 0 else ini - 0.2
        e_ = v["escenas"][i]
        sonidos = [(sl.get("d", 1.0), sfx_impacto()) for sl in e_.get("sellos", [])]
        sonidos += [(c.get("d", 1.0), sfx_corte()) for c in e_.get("cambios", [])]
        sonidos += [(m.get("d", 0.5), B.P.whoosh(rng) * 0.8) for m in e_.get("moviles", [])]
        sonidos += [(r.get("d", 0.4), B.P.pop() * 1.4) for r in e_.get("rotulos", [])]
        sonidos += [(p.get("d", 0.25 + 0.5 * k), sfx_corte()) for k, p in enumerate(e_.get("paneles", []))]
        sonidos += [(p.get("d", 0.3 + 0.4 * k), B.P.pop() * 1.4)
                    for k, p in enumerate(e_.get("tablero", {}).get("piezas", []))]
        for pb in e_.get("poblar", []):
            d0, dd = pb.get("d", 0.6), pb.get("dur", 2.0)
            sonidos += [(d0 + dd * k / 8, B.P.pop() * 0.7) for k in range(8)]
        for c in e_.get("contadores", []):
            d0, dd = c.get("d", 0.8), c.get("dur", 1.6)
            sonidos += [(d0 + dd * (1 - (1 - k / 12) ** (1 / 3)), sfx_tic()) for k in range(12)]
        for d_, snd in sonidos:
            q = int((vis + d_) * SR)
            if 0 <= q < n:
                sfx[q:q + len(snd)] += snd[: n - q]
    voz /= np.max(np.abs(voz)) + 1e-6
    env = np.convolve(np.abs(voz), np.ones(int(0.15 * SR)) / int(0.15 * SR), mode="same")
    mus = B.P.musica(total, sum(map(ord, v["id"])) % 50) * 0.16 * (1 - 0.5 * np.clip(env * 8, 0, 1))
    mezcla = voz * 0.92 + mus + sfx * 0.35
    mezcla /= max(1.0, np.max(np.abs(mezcla)) / 0.98)
    ruta_audio = os.path.join(tmp, "audio.wav")
    B.P.guardar_wav(ruta_audio, mezcla)

    escenas, subs = [], []
    for i, (e, (ini, dur, _)) in enumerate(zip(v["escenas"], pistas)):
        vis_ini = PORTADA_S if i == 0 else ini - 0.2
        vis_fin = pistas[i + 1][0] - 0.2 if i + 1 < len(pistas) else total
        escenas.append({"banderas": v.get("banderas", False), "estilo": v.get("estilo", "vector"),
                        "relleno": v.get("relleno", "suave"),
                        **e, "ini": vis_ini, "dur": vis_fin - vis_ini})
        if e.get("pantalla"):
            continue
        palabras = e.get("sub", e["voz"]).split(" ")
        grupos = [" ".join(palabras[k:k + 3]) for k in range(0, len(palabras), 3)]
        tot = sum(len(g) + 2 for g in grupos)
        tt = ini
        for g in grupos:
            d = dur * (len(g) + 2) / tot
            subs.append((tt, tt + d, g))
            tt += d
    return escenas, subs, total, ruta_audio


def _cuadro(ctx, v, tt, escenas, subs, total):
    if tt < PORTADA_S:
        portada(ctx, v)
    else:
        dibujar(ctx, tt, escenas, total)
        (subtitulos_karaoke if v.get("subs", "karaoke") == "karaoke" else B.subtitulos)(ctx, tt, subs)


def _tramo(args):
    """Render frames [f0, f1) of a video to a video-only file (one process per stretch)."""
    v, escenas, subs, total, f0, f1, ruta = args
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p", ruta]
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for f in range(f0, f1):
        _cuadro(ctx, v, f / FPS, escenas, subs, total)
        surf.flush()
        proc.stdin.write(bytes(surf.get_data()))
    proc.stdin.close()
    if proc.wait():
        raise RuntimeError(f"ffmpeg falló en {ruta}")
    return ruta


def producir(v, procesos=4):
    """Render one video. The frames are split in `procesos` stretches rendered in parallel, then joined."""
    tmp = os.path.join(SALIDA, "tmp", v["id"])
    escenas, subs, total, ruta_audio = armar(v)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    portada(ctx, v)
    surf.write_to_png(os.path.join(SALIDA, f"{v['id']}_portada.png"))
    if os.environ.get("SOLO_FRAMES"):
        for s in os.environ["SOLO_FRAMES"].split(","):
            _cuadro(ctx, v, float(s), escenas, subs, total)
            surf.write_to_png(os.path.join(tmp, f"frame_{s}.png"))
        return v["id"], round(total, 1), [(e.get("titulo", ""), round(e["ini"], 1)) for e in escenas]
    n = int(total * FPS)
    cortes = [round(n * k / procesos) for k in range(procesos + 1)]
    trabajos = [(v, escenas, subs, total, cortes[k], cortes[k + 1], os.path.join(tmp, f"tramo_{k}.mp4"))
                for k in range(procesos)]
    with Pool(procesos) as pool:
        tramos = pool.map(_tramo, trabajos)
    lista = os.path.join(tmp, "tramos.txt")
    with open(lista, "w") as fh:
        fh.writelines(f"file '{os.path.abspath(r)}'\n" for r in tramos)
    out = os.path.join(SALIDA, f"{v['id']}.mp4")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", lista, "-i", ruta_audio,
                    "-c:v", "copy", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac",
                    "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], check=True)
    for r in tramos:
        os.remove(r)
    return v["id"], round(total, 1), None


def producir_todos(videos, procesos=4):
    for v in videos:
        preparar_voces(v)
        print("listo:", *producir(v, procesos), flush=True)


def frontera_comun(a, b, tol=0.03):
    """Shared border between two countries, taken from the map data (list of polylines)."""
    ra = max(region(a), key=len)
    pb = np.concatenate(region(b))
    d = np.min(np.hypot(ra[:, None, 0] - pb[None, :, 0], ra[:, None, 1] - pb[None, :, 1]), axis=1)
    cerca = d < tol
    tramos, actual = [], []
    for p, c in zip(ra, cerca):
        if c:
            actual.append((float(p[0]), float(p[1])))
        elif actual:
            tramos.append(actual)
            actual = []
    if actual:
        tramos.append(actual)
    return [t for t in tramos if len(t) >= 2]


# ------------------------------------------------------------------ coastlines, neon lines, flagpoles, big rotated text
_costas = {}


def costa(a3, caja=None, tol=0.004, minimo=3):
    """Coastline of a country (10m data): the parts of its outline that touch no other country.
    Returns a list of polylines [(lon, lat), ...]. `caja` = (lon0, lat0, lon1, lat1) keeps only that stretch."""
    ck = (a3, caja, tol)
    if ck in _costas:
        return _costas[ck]
    from scipy.spatial import cKDTree
    paises = B.paises10() or B.PAISES
    rings = paises[a3]["rings"]
    bx0 = min(r[:, 0].min() for r in rings) - 1
    bx1 = max(r[:, 0].max() for r in rings) + 1
    by0 = min(r[:, 1].min() for r in rings) - 1
    by1 = max(r[:, 1].max() for r in rings) + 1
    otros = [r for k, p in paises.items() if k != a3 for r, b in zip(p["rings"], p["bbox"])
             if b[0] <= bx1 and b[2] >= bx0 and b[1] <= by1 and b[3] >= by0]
    arbol = cKDTree(np.concatenate(otros)) if otros else None
    tramos = []
    for r in rings:
        libre = arbol.query(r)[0] > tol if arbol is not None else np.ones(len(r), bool)
        if caja:
            libre &= (r[:, 0] >= caja[0]) & (r[:, 0] <= caja[2]) & (r[:, 1] >= caja[1]) & (r[:, 1] <= caja[3])
        if libre.all():
            tramos.append([tuple(map(float, p)) for p in r])
            continue
        k = int(np.argmin(libre))  # start the walk on a land-border point so no stretch is split in two
        rr, ll = np.roll(r, -k, axis=0), np.roll(libre, -k)
        actual = []
        for p, c in zip(rr, ll):
            if c:
                actual.append((float(p[0]), float(p[1])))
            elif actual:
                tramos.append(actual)
                actual = []
        if actual:
            tramos.append(actual)
    _costas[ck] = [t for t in tramos if len(t) >= minimo]
    return _costas[ck]


def largo_km(pts):
    """Length of a polyline in km (equirectangular, fine for short stretches)."""
    a = np.asarray(pts)
    k = np.cos(np.radians(a[:, 1].mean()))
    return float(np.sum(np.hypot(np.diff(a[:, 0]) * k * 111.32, np.diff(a[:, 1]) * 110.57)))


def neon(ctx, cam, pts, color, prog, w=8):
    """Glowing neon stroke (wide soft halo + bright core + white center), drawn progressively."""
    xy = [cam.xy(*p) for p in pts]
    seg = [math.dist(xy[i], xy[i + 1]) for i in range(len(xy) - 1)]
    objetivo = (sum(seg) or 1) * prog
    ctx.new_path()
    ctx.move_to(*xy[0])
    acum = 0
    for i, s in enumerate(seg):
        if acum + s >= objetivo:
            f = (objetivo - acum) / s if s else 0
            ctx.line_to(xy[i][0] + (xy[i + 1][0] - xy[i][0]) * f, xy[i][1] + (xy[i + 1][1] - xy[i][1]) * f)
            break
        ctx.line_to(*xy[i + 1])
        acum += s
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ctx.set_source_rgba(0, 0, 0, 0.45 * color[3])
    ctx.set_line_width(w + 6)
    ctx.stroke_preserve()
    for ww, a in ((w * 6, 0.07), (w * 3.6, 0.14), (w * 2, 0.35), (w, 1.0)):
        ctx.set_source_rgba(*color[:3], color[3] * a)
        ctx.set_line_width(ww)
        ctx.stroke_preserve()
    ctx.set_source_rgba(1, 1, 1, 0.85 * color[3])
    ctx.set_line_width(max(w * 0.35, 1.5))
    ctx.stroke()


def relleno_solido(ctx, cam, key, color, a):
    """Strong flat color that keeps the terrain underneath (HSL color blend), with a white glowing outline."""
    rings = region(key, cam)
    ctx.save()
    ctx.new_path()
    B.ruta_anillos(ctx, cam, rings)
    ctx.set_operator(cairo.OPERATOR_HSL_COLOR)
    ctx.set_source_rgba(*color[:3], a)
    ctx.fill_preserve()
    ctx.set_operator(cairo.OPERATOR_SOFT_LIGHT)
    ctx.set_source_rgba(*color[:3], 0.9 * a)
    ctx.fill_preserve()
    ctx.set_operator(cairo.OPERATOR_OVER)
    ctx.set_source_rgba(*color[:3], 0.32 * a)
    ctx.fill()
    ctx.restore()
    for w, k in ((16, 0.12), (8, 0.25), (3.2, 0.95)):
        ctx.new_path()
        B.ruta_anillos(ctx, cam, rings)
        ctx.set_source_rgba(1, 1, 1, k * a)
        ctx.set_line_width(w)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()


def mastil(ctx, x, y, a3, a, t, h=230):
    """Flag on a wooden pole planted at (x, y); the pole grows up and the flag unrolls."""
    sup = bandera(a3)
    sube = B.suave(a * 1.4)
    top = y - h * sube
    ctx.new_path()  # shadow on the ground
    ctx.save()
    ctx.translate(x + 6, y + 2)
    ctx.scale(1, 0.35)
    ctx.arc(0, 0, 22, 0, 2 * math.pi)
    ctx.restore()
    ctx.set_source_rgba(0, 0, 0, 0.45 * a)
    ctx.fill()
    g = cairo.LinearGradient(x - 6, 0, x + 6, 0)
    g.add_color_stop_rgba(0, 0.38, 0.24, 0.12, a)
    g.add_color_stop_rgba(0.45, 0.72, 0.52, 0.30, a)
    g.add_color_stop_rgba(1, 0.30, 0.18, 0.09, a)
    ctx.set_source_rgba(0, 0, 0, 0.5 * a)
    ctx.rectangle(x - 7.5, top - 2, 15, y - top + 2)
    ctx.fill()
    ctx.set_source(g)
    ctx.rectangle(x - 6, top, 12, y - top)
    ctx.fill()
    ctx.arc(x, top - 4, 9, 0, 2 * math.pi)
    ctx.set_source_rgba(*B.GOLD[:3], a)
    ctx.fill()
    if sup is None:
        return
    abre = B.suave((a - 0.45) / 0.55)
    if abre <= 0:
        return
    fw, fh = h * 0.78, h * 0.52
    sw, sh = sup.get_width(), sup.get_height()
    ctx.save()
    ctx.translate(x + 5, top + 4 + 3 * math.sin(t * 3))
    ctx.scale(fw * abre / sw, fh / sh)
    ctx.set_source_rgba(0, 0, 0, 0.35 * a)
    ctx.rectangle(12, 14, sw, sh)
    ctx.fill()
    ctx.set_source_surface(sup, 0, 0)
    ctx.paint_with_alpha(a)
    ctx.restore()


def texto_girado(ctx, x, y, t1, t2, ang, a, tam=86, color=None):
    """Big measurement text (e.g. '20 km' over '12 mi') rotated to follow a coast or border; pops in."""
    color = color or B.GOLD
    pop = 0.6 + 0.4 * B.ease_back(min(a, 1))
    m = tam * 1.3  # keep it on screen while the camera is still moving
    x = min(max(x, L["x0"] + m), L["x1"] - m)
    y = min(max(y, L["y0"] - 100 + m * 0.5), L["y1"] + 60)
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(math.radians(ang))
    ctx.scale(pop, pop)
    B.texto(ctx, t1, 0, -tam * 0.32 if t2 else 0, tam, color, borde=10, alpha=a)
    if t2:
        B.texto(ctx, t2, 0, tam * 0.55, tam * 0.55, B.WHITE, borde=8, alpha=a)
    ctx.restore()


def contador(ctx, x, y, v0, v1, p, a, fmt="{:,.0f}", tam=110, color=None, sub=None):
    """Number that counts up from v0 to v1 (ease-out), big and gold, with an optional small line under it."""
    color = color or B.GOLD
    q = 1 - (1 - min(max(p, 0), 1)) ** 3
    v = v0 + (v1 - v0) * q
    pop = 1.0 + 0.12 * math.sin(min(p, 1) * math.pi) if p < 1 else 1.0
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(pop, pop)
    B.texto(ctx, fmt.format(v), 0, 0, tam, color, borde=12, alpha=a)
    if sub:
        B.texto(ctx, sub, 0, tam * 0.75, tam * 0.42, B.WHITE, borde=8, alpha=a)
    ctx.restore()


def sello(ctx, x, y, txt, a, ang=-8, tam=96, color=None):
    """Stamp: a big framed word that slams down (starts big, lands with a small bounce)."""
    color = color or col("red")
    k = 2.2 - 1.2 * B.ease_back(min(a * 1.15, 1))
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(math.radians(ang))
    ctx.scale(k, k)
    ctx.select_font_face(B.FONT_TITLE)
    ctx.set_font_size(tam)
    ext = ctx.text_extents(txt)
    w, h = ext.width + 60, tam * 1.25
    al = min(a * 1.6, 1)
    ctx.new_path()
    ctx.rectangle(-w / 2, -h / 2, w, h)
    ctx.set_source_rgba(0, 0, 0, 0.35 * al)
    ctx.fill_preserve()
    ctx.set_source_rgba(*color[:3], al)
    ctx.set_line_width(10)
    ctx.stroke()
    B.texto(ctx, txt, 0, 0, tam, color, borde=8, alpha=al)
    ctx.restore()


def movil(ctx, cam, m, p, a):
    """An icon (ship, tank, plane...) travelling along a path, turned a little toward where it goes."""
    xy = [cam.xy(*q) for q in m["pts"]]
    seg = [math.dist(xy[i], xy[i + 1]) for i in range(len(xy) - 1)]
    obj, acum = (sum(seg) or 1) * min(max(p, 0), 1), 0
    x, y, ang = xy[0][0], xy[0][1], 0.0
    for i, s_ in enumerate(seg):
        if acum + s_ >= obj or i == len(seg) - 1:
            f = min((obj - acum) / s_, 1) if s_ else 0
            x = xy[i][0] + (xy[i + 1][0] - xy[i][0]) * f
            y = xy[i][1] + (xy[i + 1][1] - xy[i][1]) * f
            ang = math.atan2(xy[i + 1][1] - xy[i][1], xy[i + 1][0] - xy[i][0])
            break
        acum += s_
    if m.get("estela", True):  # dashed wake behind it
        ctx.save()
        ctx.new_path()
        ctx.move_to(*xy[0])
        acum = 0
        for i, s_ in enumerate(seg):
            if acum + s_ >= obj:
                ctx.line_to(x, y)
                break
            ctx.line_to(*xy[i + 1])
            acum += s_
        ctx.set_dash([10, 10])
        ctx.set_source_rgba(1, 1, 1, 0.75 * a)
        ctx.set_line_width(4)
        ctx.stroke()
        ctx.restore()
    r = m.get("r", 70)
    sup = icono(m["e"], int(r * 2), blanco=False)
    if sup is None:
        return
    ctx.save()
    ctx.translate(x, y + 2 * math.sin(p * 40))
    if m.get("girar"):
        ctx.rotate(ang)
    elif math.cos(ang) < 0 and m.get("espejo", True):
        ctx.scale(-1, 1)
    ctx.scale(2 * r / sup.get_width(), 2 * r / sup.get_height())
    ctx.set_source_surface(sup, -sup.get_width() / 2, -sup.get_height() / 2)
    ctx.paint_with_alpha(a)
    ctx.restore()


def extras(ctx, cam, e, t, aparece):
    """Drawn after the map: recolors, neon lines, coastlines, measurement text, flagpoles, counters, stamps, movers."""
    for c in e.get("cambios", []):  # a region changes color mid-scene (a split, a handover)
        a = aparece(c.get("d", 1.0), 0.25)
        if a > 0:
            if e.get("relleno") == "rayado":
                rayado(ctx, cam, c.get("key", c.get("a3")), col(c["c"]), a)
            elif e.get("relleno") == "solido":
                relleno_solido(ctx, cam, c.get("key", c.get("a3")), col(c["c"]), a)
            else:
                k = c.get("key", c.get("a3"))
                rellenar(ctx, cam, k, col(c["c"], 0.85 * a), (1, 1, 1, 0.8 * a))
                brillo(ctx, cam, k, a, col(c["c"]))
    for pb in e.get("poblar", []):
        p = aparece(pb.get("d", 0.6), pb.get("dur", 2.0))
        if p > 0:
            poblar(ctx, cam, pb, p, t)
    for ln in e.get("neones", []):
        p = aparece(ln.get("d", 0.5), ln.get("dur", 1.2))
        if p > 0:
            neon(ctx, cam, ln["pts"], col(ln.get("c", "gold")), p, ln.get("w", 7))
    for c in e.get("costas", []):
        p = aparece(c.get("d", 0.5), c.get("dur", 1.0))
        if p > 0:
            for pts in costa(c["a3"], c.get("caja")):
                neon(ctx, cam, pts, col(c.get("c", "gold")), p, c.get("w", 10))
    for tx in e.get("textos", []):
        a = aparece(tx.get("d", 1.2), 0.4)
        if a > 0:
            texto_girado(ctx, *cam.xy(*tx["ll"]), tx["t"], tx.get("t2"), tx.get("ang", 0), a, tx.get("size", 86),
                         col(tx.get("c", "gold")))
    for m in e.get("mastiles", []):
        a = aparece(m.get("d", 0.4), 0.8)
        if a > 0:
            mastil(ctx, *cam.xy(*m["ll"]), m["a3"], a, t, m.get("h", 230))
    for m in e.get("moviles", []):
        p = aparece(m.get("d", 0.5), m.get("dur", 2.0))
        if p > 0:
            movil(ctx, cam, m, p, min(p * 6, 1))
    for c in e.get("contadores", []):
        p = aparece(c.get("d", 0.8), c.get("dur", 1.6))
        if p > 0:
            x, y = cam.xy(*c["ll"]) if "ll" in c else c["xy"]
            contador(ctx, x, y, c.get("de", 0), c["a"], p, min(p * 5, 1), c.get("fmt", "{:,.0f}"),
                     c.get("size", 110), col(c.get("c", "gold")), c.get("sub"))
    for sl in e.get("sellos", []):
        a = aparece(sl.get("d", 1.0), 0.3)
        if a > 0:
            x, y = cam.xy(*sl["ll"]) if "ll" in sl else sl["xy"]
            sello(ctx, x, y, sl["t"], a, sl.get("ang", -8), sl.get("size", 96), col(sl.get("c", "red")))
    for r in e.get("rotulos", []):
        a = aparece(r.get("d", 0.4), 0.45)
        if a > 0:
            x, y = cam.xy(*r["ll"]) if "ll" in r else r["xy"]
            rotulo(ctx, x, y, r, a)


# ------------------------------------------------------------------ infographic kit (studied on GeoGlobeTales, 11/12/2026)
# rayado: translucent fill + diagonal hatching + glowing white edge (relleno="rayado"); rotulos: big 3D region name
# placed ON the region; paneles: split screen with slanted white cuts; tablero: blueprint board with real-scale
# cut-out shapes; poblar: icons that fill a region one by one.
FUENTE_3D = "Inter Display ExtraBold"
AMARILLO = B.hx("#FFE23D")


def rayado(ctx, cam, key, color, a, paso=17, ang=62):
    rings = region(key, cam)
    if not rings or a <= 0:
        return
    sombra_region(ctx, cam, rings, 0.55 * a)
    ctx.save()
    ctx.new_path()
    B.ruta_anillos(ctx, cam, rings)
    ctx.clip_preserve()
    ctx.set_operator(cairo.OPERATOR_HSL_COLOR)  # tint the terrain but keep its texture
    ctx.set_source_rgba(*color[:3], 0.85 * a)
    ctx.fill_preserve()
    ctx.set_operator(cairo.OPERATOR_OVER)
    ctx.set_source_rgba(*color[:3], 0.32 * a)
    ctx.fill()
    x0, y0, x1, y1 = ctx.clip_extents()
    dx = (y1 - y0) / math.tan(math.radians(ang))
    px = paso / math.sin(math.radians(ang))
    fase = cam.xy(*rings[0][0])[0] % px  # the hatching travels with the map, it does not swim
    x = x0 - dx - px + fase
    ctx.new_path()
    while x < x1 + px:
        ctx.move_to(x, y1)
        ctx.line_to(x + dx, y0)
        x += px
    ctx.set_source_rgba(*[c * 0.5 for c in color[:3]], 0.5 * a)
    ctx.set_line_width(2.6)
    ctx.stroke()
    ctx.restore()
    for w, k in ((14, 0.12), (7, 0.25), (3, 0.95)):
        ctx.new_path()
        B.ruta_anillos(ctx, cam, rings)
        ctx.set_source_rgba(1, 1, 1, k * a)
        ctx.set_line_width(w)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()


def _ruta_texto(ctx, txt, tam, fuente=FUENTE_3D, ancho_max=None):
    """Centered text path at (0, 0); returns the font size used (shrunk to fit ancho_max)."""
    ctx.select_font_face(fuente)
    ctx.set_font_size(tam)
    ext = ctx.text_extents(txt)
    if ancho_max and ext.width > ancho_max:
        tam *= ancho_max / ext.width
        ctx.set_font_size(tam)
        ext = ctx.text_extents(txt)
    ctx.new_path()
    ctx.move_to(-ext.width / 2 - ext.x_bearing, -ext.height / 2 - ext.y_bearing)
    ctx.text_path(txt)
    return tam


def texto3d(ctx, txt, x, y, a, tam=150, color=None, ancho_max=None, prof=None, fuente=FUENTE_3D):
    """Thick extruded word with a soft shadow, like a sticker on the map."""
    color = color or B.WHITE
    ctx.save()
    ctx.translate(x, y)
    tam = _ruta_texto(ctx, txt, tam, fuente, ancho_max)
    ruta = ctx.copy_path()
    prof = prof or max(4, int(tam * 0.07))
    for k, al in ((prof * 2.6, 0.16), (prof * 1.8, 0.2)):  # soft shadow
        ctx.save()
        ctx.translate(k * 0.45, k)
        ctx.new_path()
        ctx.append_path(ruta)
        ctx.set_source_rgba(0, 0, 0, al * a)
        ctx.set_line_width(prof * 1.6)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke_preserve()
        ctx.fill()
        ctx.restore()
    oscuro = [c * 0.55 for c in color[:3]]
    for k in range(prof, 0, -1):  # extrusion
        ctx.save()
        ctx.translate(k * 0.35, k * 0.85)
        ctx.new_path()
        ctx.append_path(ruta)
        ctx.set_source_rgba(*oscuro, a)
        ctx.fill()
        ctx.restore()
    ctx.new_path()
    ctx.append_path(ruta)
    g = cairo.LinearGradient(0, -tam * 0.45, 0, tam * 0.4)
    g.add_color_stop_rgba(0, *[min(1, c * 1.05 + 0.05) for c in color[:3]], a)
    g.add_color_stop_rgba(1, *[c * 0.84 for c in color[:3]], a)
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.set_source_rgba(*oscuro, 0.6 * a)
    ctx.set_line_width(1.5)
    ctx.stroke()
    ctx.restore()


def rotulo(ctx, x, y, r, a):
    """Big 3D region name sitting ON the region, popping in; optional giant glyph behind it (signo='?')."""
    pop = 1 + 0.35 * (1 - B.ease_back(min(a * 1.25, 1)))
    ctx.select_font_face(FUENTE_3D)
    ctx.set_font_size(r.get("size", 140))
    mitad = min(ctx.text_extents(r["t"]).width, r.get("ancho", L["titulo_max"])) / 2 + 10
    x = min(max(x, L["x0"] - 10 + mitad), L["x1"] + 10 - mitad) if 2 * mitad < L["x1"] - L["x0"] else L["cx"]
    y = min(max(y, L["y0"] - 180), L["y1"] - (110 if r.get("t2") else 10))  # above the captions
    ctx.save()
    ctx.translate(x, y)
    ctx.scale(pop, pop)
    al = min(a * 1.8, 1)
    if r.get("signo"):
        texto3d(ctx, r["signo"], 0, 0, 0.92 * al, r.get("size", 140) * 2.6, col(r.get("sc", "gold")), prof=8)
    texto3d(ctx, r["t"], 0, 0, al, r.get("size", 140), col(r.get("c", "white")), r.get("ancho", L["titulo_max"]))
    if r.get("t2"):
        texto3d(ctx, r["t2"], 0, r.get("size", 140) * 0.85, al, r.get("size", 140) * 0.45, AMARILLO,
                r.get("ancho", L["titulo_max"]))
    ctx.restore()


# --- poblar: icons scattered inside a region (best-candidate sampling, so they spread evenly)
_puntos_region = {}


def puntos_dentro(key, n, semilla=7):
    ck = (key, n, semilla)
    if ck not in _puntos_region:
        from shapely.geometry import Point, Polygon
        from shapely.ops import unary_union
        from shapely.prepared import prep
        polys = [Polygon(r).buffer(0) for r in region(key) if len(r) >= 4]
        geom = unary_union([p for p in polys if p.area > 0.02 * max(q.area for q in polys)])
        pg = prep(geom)
        x0, y0, x1, y1 = geom.bounds
        k = math.cos(math.radians((y0 + y1) / 2))
        rng = np.random.default_rng(semilla)

        def candidato():
            while True:
                p = (rng.uniform(x0, x1), rng.uniform(y0, y1))
                if pg.contains(Point(p)):
                    return p
        pts = [candidato()]
        while len(pts) < n:
            arr = np.array(pts)
            mejor, dmax = None, -1
            for _ in range(25):
                c = candidato()
                d = np.min(((arr[:, 0] - c[0]) * k) ** 2 + (arr[:, 1] - c[1]) ** 2)
                if d > dmax:
                    mejor, dmax = c, d
            pts.append(mejor)
        _puntos_region[ck] = pts
    return _puntos_region[ck]


def poblar(ctx, cam, pb, p, t):
    pts = puntos_dentro(pb["key"], pb.get("n", 40), pb.get("semilla", 7))
    r = pb.get("r", 42)
    sup = icono(pb.get("e", "🧍"), int(r * 2), blanco=pb.get("blanco", True))
    if sup is None:
        return
    s = sup.get_width()
    orden = sorted(range(len(pts)), key=lambda i: pts[i][0]) if pb.get("barrido") else range(len(pts))
    for j, i in enumerate(orden):
        ai = min(max(p * (len(pts) + 4) - j, 0) / 4, 1)
        if ai <= 0:
            continue
        x, y = cam.xy(*pts[i])
        esc = B.ease_back(ai)
        ctx.save()
        ctx.translate(x, y - r * 0.6 * esc)
        ctx.scale(esc, esc)
        ctx.set_source_rgba(0, 0, 0, 0.45 * ai)
        ctx.mask_surface(sup, -s / 2 + 4, -s / 2 + 7)
        ctx.set_source_surface(sup, -s / 2, -s / 2)
        ctx.paint_with_alpha(min(ai * 2, 1))
        ctx.restore()


# --- paneles: split screen with slanted white cuts (2 or 3 views side by side, for comparisons)
def _paneles_layout(n, apilados=False):
    from shapely.geometry import LineString, box
    from shapely.ops import split
    caja = box(0, 0, W, H)
    if n == 2 and apilados:  # one above the other: better for wide regions in a vertical video
        cortes = [((-10, H * 0.53), (W + 10, H * 0.45))]
    elif n == 2:
        cortes = [((W * 0.62, -10), (W * 0.40, H + 10))] if B.FORMATO != "horizontal" else \
                 [((W * 0.56, -10), (W * 0.44, H + 10))]
    elif n == 3 and B.FORMATO != "horizontal":
        cortes = [((-10, H * 0.53), (W + 10, H * 0.44)), ((W * 0.58, -10), (W * 0.42, H * 0.6))]
    else:
        cortes = [((W * (k + 1) / n + 70, -10), (W * (k + 1) / n - 70, H + 10)) for k in range(n - 1)]
    piezas = [caja]
    for c in cortes:
        nuevas = []
        for pz in piezas:
            nuevas += list(split(pz, LineString(c)).geoms)
        piezas = nuevas
    # reading order: top to bottom, then left to right
    piezas.sort(key=lambda g: (round(g.centroid.y / (H * 0.3)), g.centroid.x))
    segs = []
    for c in cortes:
        sg = LineString(c).intersection(caja)
        if n == 3 and B.FORMATO != "horizontal" and c is cortes[1]:  # the vertical cut stops at the slanted one
            sg = LineString(c).intersection(piezas[0].union(piezas[1]).buffer(-0.5).buffer(1))
        segs.append(list(sg.coords))
    return piezas, segs


_cache_panel = {}


def paneles(ctx, e, ta):
    ps = e["paneles"]
    piezas, segs = _paneles_layout(len(ps), e.get("apilados", False))
    for k, (p, pz) in enumerate(zip(ps, piezas)):
        a = B.suave((ta - p.get("d", 0.25 + 0.5 * k)) / 0.35)
        if a <= 0:
            continue
        cx, cy = pz.centroid.x, min(pz.centroid.y, L["y1"] - 60)  # the panel's center stays above the captions
        ck = (id(p), e.get("ini"))
        if ck not in _cache_panel:  # the panel's map does not move: draw it once
            sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
            c2 = cairo.Context(sup)
            c2.translate(cx - W / 2, cy - H * B.CY)
            cam = B.Camara(*p["cam"])
            mapa_base(c2, cam, p.get("prota", []), p.get("colores", {}), 1.0, False,
                      estilo=p.get("estilo", e.get("estilo", "vector")), relleno=p.get("relleno", "rayado"))
            _cache_panel[ck] = sup
        ctx.save()
        ctx.new_path()
        xs, ys = pz.exterior.coords.xy
        for j, (x, y) in enumerate(zip(xs, ys)):
            (ctx.move_to if j == 0 else ctx.line_to)(x, y)
        ctx.close_path()
        ctx.clip()
        desliza = (1 - a) * 120 * ((1 if cx > W / 2 else -1) if not e.get("apilados") else (1 if k else -1))
        ctx.set_source_surface(_cache_panel[ck], desliza, 0)
        ctx.paint_with_alpha(a)
        if p.get("t"):
            cam = B.Camara(*p["cam"])
            x, y = cam.xy(*p.get("ll", p["cam"][:2]))
            rot = dict(p, size=p.get("size", 100), ancho=p.get("ancho", 0.8 * (pz.bounds[2] - pz.bounds[0])))
            rotulo(ctx, x + cx - W / 2 + desliza, y + cy - H * B.CY, rot,
                   B.suave((ta - p.get("d", 0.25 + 0.5 * k) - 0.2) / 0.35))
        ctx.restore()
    p1 = B.suave((ta - ps[1].get("d", 0.75) + 0.1) / 0.4) if len(ps) > 1 else 0
    for (x0, y0), (x1, y1) in [(s[0], s[-1]) for s in segs]:
        if p1 <= 0:
            continue
        xe, ye = x0 + (x1 - x0) * p1, y0 + (y1 - y0) * p1
        for w, c, al in ((14, (0, 0, 0), 0.35), (7, (1, 1, 1), 1.0)):
            ctx.new_path()
            ctx.move_to(x0, y0)
            ctx.line_to(xe, ye)
            ctx.set_source_rgba(*c, al)
            ctx.set_line_width(w)
            ctx.stroke()


# --- tablero: blueprint board with cut-out shapes at the SAME real scale (honest size comparisons)
_cache_pieza = {}


def _pieza(key, ancho_km, centro=None):
    """A region cut out of the satellite map (or flat color), at a common km scale. Returns (surface, x0, y0)."""
    ck = (key, ancho_km, centro)
    if ck not in _cache_pieza:
        rings = region(key)
        todo = np.vstack(rings)
        lon = centro[0] if centro else (todo[:, 0].min() + todo[:, 0].max()) / 2
        lat = centro[1] if centro else (todo[:, 1].min() + todo[:, 1].max()) / 2
        cam = B.Camara(lon, lat, ancho_km)
        xs, ys = cam.xy_arr(todo)
        x0, y0, x1, y1 = int(xs.min()) - 4, int(ys.min()) - 4, int(xs.max()) + 5, int(ys.max()) + 5
        w, h = max(x1 - x0, 2), max(y1 - y0, 2)
        sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
        c2 = cairo.Context(sup)
        c2.translate(-x0, -y0)
        c2.new_path()
        B.ruta_anillos(c2, cam, rings)
        c2.clip()
        if satelite() is not None:
            capa_satelite(c2, cam, 0.95, vineta=False, bordes=False, caja=(x0, y0, w, h))
        else:
            c2.set_source_rgba(*B.LAND[:3], 1)
            c2.paint()
        c2.reset_clip()
        c2.new_path()
        B.ruta_anillos(c2, cam, rings)
        c2.set_source_rgba(1, 1, 1, 0.55)
        c2.set_line_width(1.6)
        c2.stroke()
        _cache_pieza[ck] = (sup, (lon, lat), (x0 - W / 2, y0 - H * B.CY))
    return _cache_pieza[ck]


def fondo_tablero(ctx, a=1.0):
    g = cairo.RadialGradient(W / 2, H * 0.45, 50, W / 2, H * 0.45, max(W, H) * 0.75)
    g.add_color_stop_rgba(0, 0.13, 0.50, 0.93, a)
    g.add_color_stop_rgba(1, 0.04, 0.20, 0.50, a)
    ctx.set_source(g)
    ctx.paint()
    for paso, al, w in ((60, 0.13, 1.2), (240, 0.26, 2)):
        ctx.new_path()
        for x in range(0, W + 1, paso):
            ctx.move_to(x, 0)
            ctx.line_to(x, H)
        for y in range(0, H + 1, paso):
            ctx.move_to(0, y)
            ctx.line_to(W, y)
        ctx.set_source_rgba(0.8, 0.92, 1, al * a)
        ctx.set_line_width(w)
        ctx.stroke()


def tablero(ctx, tb, ta, t, a_fondo):
    fondo_tablero(ctx, a_fondo)
    for k, pz in enumerate(tb["piezas"]):
        a = B.suave((ta - pz.get("d", 0.3 + 0.4 * k)) / 0.4)
        if a <= 0:
            continue
        sup, _, (ox, oy) = _pieza(pz["key"], tb.get("ancho_km", 9000), pz.get("centro"))
        x, y = pz["xy"]
        esc = pz.get("esc", 1.0) * B.ease_back(a)
        bob = 5 * math.sin(t * 1.8 + k)
        w, h = sup.get_width(), sup.get_height()
        ctx.save()
        ctx.translate(x, y + bob)
        ctx.scale(esc, esc)
        ctx.translate(ox, oy)
        for d_, al in ((26, 0.18), (16, 0.22), (9, 0.3)):  # shadow: the shape floats over the board
            ctx.set_source_rgba(0, 0.05, 0.15, al * a)
            ctx.mask_surface(sup, d_ * 0.5, d_)
        ctx.set_source_surface(sup, 0, 0)
        ctx.paint_with_alpha(min(a * 2, 1))
        ctx.restore()
        if pz.get("t"):
            al = B.suave((ta - pz.get("d", 0.3 + 0.4 * k) - 0.15) / 0.3)
            tx, ty = pz.get("txy", (x + (ox - 30) * pz.get("esc", 1.0), y))
            num = f"{pz['n']}. " if pz.get("n") else ""
            ctx.save()
            ctx.translate(tx, ty)
            ctx.select_font_face(FUENTE_3D)
            tam = pz.get("size", 70)
            ctx.set_font_size(tam)
            ancho = ctx.text_extents(num + pz["t"]).width
            ctx.translate(-ancho / 2 if pz.get("centrar") else -ancho, 0)
            if num:
                texto3d(ctx, num, ctx.text_extents(num).width / 2, 0, al, tam, B.WHITE, prof=4)
            texto3d(ctx, pz["t"], ancho - ctx.text_extents(pz["t"]).width / 2 - (0 if num else 0), 0, al, tam,
                    AMARILLO, prof=5)
            if pz.get("t2"):
                B.texto(ctx, pz["t2"], ancho / 2 + (ctx.text_extents(num).width / 2 if num else 0), tam * 0.85,
                        tam * 0.62, B.WHITE, borde=7, alpha=al)
            ctx.restore()
