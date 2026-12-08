"""
Pilot Short (EN): "Why is Chile so long and thin?"
Real map data (Natural Earth, public domain), animated camera, Kokoro voice,
generated music, burned-in captions. Output: salida/why_chile.mp4 (1080x1920).

  python piloto_chile.py
"""
import json
import math
import os
import subprocess
import sys

import cairo
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "canal_gta6"))
import producir as P  # noqa: E402  (reuse music, wav and SFX helpers)

# FORMATO=horizontal (set before importing) gives a 1920x1080 long-form video; default is the 1080x1920 Short.
FORMATO = os.environ.get("FORMATO", "vertical")
W, H = (1920, 1080) if FORMATO == "horizontal" else (1080, 1920)
CY = 0.5 if FORMATO == "horizontal" else 0.47  # vertical position of the camera center
FPS, SR = 30, P.SR
SALIDA = os.path.join(AQUI, "salida")
VOZ = os.environ.get("VOZ_EN", "am_michael")
CANAL = "SHAPEOGRAPHY"
FONT_TITLE = "Anton"
FONT_UI = "Barlow"

# ------------------------------------------------------------------ script
# voz: what the narrator says; sub: on-screen captions (digits); titulo: big text
ESCENAS = [
    dict(id="hook", cam=(-67, -36, 3600),
         voz="Chile is about four thousand three hundred kilometers long. But on average, it's only one hundred and seventy-seven kilometers wide. Why?",
         sub="Chile is about 4,300 km long. But on average, it's only 177 km wide. Why?",
         titulo="4,300 KM LONG"),
    dict(id="europe", cam=(16, 49, 5200),
         voz="Lay it across Europe, and it would stretch farther than from Lisbon to Moscow.",
         sub="Lay it across Europe, and it would stretch farther than from Lisbon to Moscow.",
         titulo="LISBON → MOSCOW"),
    dict(id="andes", cam=(-68, -34, 3300),
         voz="The first answer is a wall. To the east rise the Andes, the longest continental mountain range on Earth. To the west, there's nothing but the Pacific.",
         sub="The first answer is a wall. To the east rise the Andes, the longest continental mountain range on Earth. To the west, there's nothing but the Pacific.",
         titulo="THE WALL"),
    dict(id="border", cam=(-68, -36, 3000),
         voz="Spain's colony of Chile was squeezed into that strip from the start. And in eighteen eighty-one, Chile and Argentina agreed to draw their border along the Andes' highest peaks.",
         sub="Spain's colony of Chile was squeezed into that strip from the start. And in 1881, Chile and Argentina agreed to draw their border along the Andes' highest peaks.",
         titulo="1881"),
    dict(id="coast", cam=(-68, -26, 3600),
         voz="So Chile couldn't grow east. It grew along the coast instead.",
         sub="So Chile couldn't grow east. It grew along the coast instead.",
         titulo="NOT EAST"),
    dict(id="war", cam=(-67, -21, 1900),
         voz="In the War of the Pacific, from eighteen seventy-nine to eighteen eighty-four, Chile defeated Peru and Bolivia, and took the Atacama coast, rich in nitrate.",
         sub="In the War of the Pacific, 1879 to 1884, Chile defeated Peru and Bolivia, and took the Atacama coast, rich in nitrate.",
         titulo="1879 – 1884"),
    dict(id="bolivia", cam=(-65, -18, 2300),
         voz="Bolivia lost its only access to the sea, and it has been landlocked ever since.",
         sub="Bolivia lost its only access to the sea, and it has been landlocked ever since.",
         titulo="LANDLOCKED"),
    dict(id="payoff", cam=(-66, -36, 4900),
         voz="Long, because it expanded along the coast. Thin, because the Andes never let it go east.",
         sub="Long, because it expanded along the coast. Thin, because the Andes never let it go east.",
         titulo="LONG + THIN"),
    dict(id="cta", cam=(-66, -36, 5600),
         voz="Follow for more maps that explain the world.",
         sub="Follow for more maps that explain the world.",
         titulo="FOLLOW"),
]

# ------------------------------------------------------------------ colors
def hx(h, a=1.0):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)


OCEAN_TOP, OCEAN_BOT = hx("#0a1a2b"), hx("#06101c")
LAND, LAND_EDGE = hx("#1e2b38"), hx("#3a4b5c")
CHILE = hx("#ff5a36")
PERU, BOLIVIA, ARG = hx("#2bb673"), hx("#8e6cff"), hx("#4aa3df")
GOLD = hx("#ffc845")
WHITE = (1, 1, 1, 1)

# ------------------------------------------------------------------ geo data
with open(os.path.join(AQUI, "data", "countries50.geojson")) as fh:
    GEO = json.load(fh)


def anillos(geom):
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    return [np.array(r, dtype=np.float64) for poly in polys for r in poly]


def cargar_paises(geo):
    out = {}
    for feat in geo["features"]:
        a3 = feat["properties"]["ADM0_A3"]
        rings = anillos(feat["geometry"])
        out[a3] = {"rings": rings, "bbox": [(r[:, 0].min(), r[:, 1].min(), r[:, 0].max(), r[:, 1].max()) for r in rings],
                   "name": feat["properties"]["NAME"]}
    return out


PAISES = cargar_paises(GEO)
ISO2 = {f["properties"]["ADM0_A3"]: f["properties"]["ISO_A2_EH"].lower() for f in GEO["features"]
        if f["properties"].get("ISO_A2_EH") not in (None, "-99")}

# Detailed map (Natural Earth 10m) for close-ups: used when the camera is narrower than DETALLE_KM.
DETALLE_KM = float(os.environ.get("DETALLE_KM", 3000))
_PAISES10 = None


def paises10():
    global _PAISES10
    if _PAISES10 is None:
        ruta = os.path.join(AQUI, "data", "countries10.geojson")
        if os.path.exists(ruta):
            with open(ruta) as fh:
                _PAISES10 = cargar_paises(json.load(fh))
        else:
            _PAISES10 = {}
    return _PAISES10


def paises_para(cam):
    """50m data for wide shots (fast), 10m data for close-ups (detailed coasts, tiny territories)."""
    if cam is not None and cam.ancho < DETALLE_KM and paises10():
        return _PAISES10
    return PAISES

# mainland Chile only (drop Easter Island / Juan Fernandez)
CHL = [r for r in PAISES["CHL"]["rings"] if r[:, 0].max() > -76]
LAT_N, LAT_S = max(r[:, 1].max() for r in CHL), min(r[:, 1].min() for r in CHL)


def borde_este_chile(paso=0.5):
    """Easternmost mainland Chile point per latitude band (≈ the Andes border)."""
    pts = np.concatenate(CHL)
    out = []
    lat = LAT_N - 0.3
    while lat > -52.5:
        m = (pts[:, 1] <= lat + paso / 2) & (pts[:, 1] > lat - paso / 2)
        if m.any():
            p = pts[m][np.argmax(pts[m][:, 0])]
            out.append((p[0], p[1]))
        lat -= paso
    return out


ANDES = borde_este_chile()

# ------------------------------------------------------------------ camera
class Camara:
    def __init__(self, lon, lat, ancho_km):
        self.lon, self.lat, self.ancho = lon, lat, ancho_km
        self.k = math.cos(math.radians(lat))
        self.px_km = W / ancho_km

    def xy(self, lon, lat):
        x = (lon - self.lon) * self.k * 111.32 * self.px_km + W / 2
        y = (self.lat - lat) * 110.57 * self.px_km + H * CY
        return x, y

    def xy_arr(self, r):
        x = (r[:, 0] - self.lon) * self.k * 111.32 * self.px_km + W / 2
        y = (self.lat - r[:, 1]) * 110.57 * self.px_km + H * CY
        return x, y

    def visible(self, bbox):
        x0, y1 = self.xy(bbox[0], bbox[1])
        x1, y0 = self.xy(bbox[2], bbox[3])
        return not (x1 < -50 or x0 > W + 50 or y1 < -50 or y0 > H + 50)


def suave(x):
    x = min(max(x, 0), 1)
    return x * x * (3 - 2 * x)


def interp_cam(a, b, t):
    s = suave(t)
    # interpolate width in log space so zooms feel uniform
    w = math.exp(math.log(a[2]) + (math.log(b[2]) - math.log(a[2])) * s)
    return Camara(a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s, w)


# ------------------------------------------------------------------ drawing helpers
def ruta_anillos(ctx, cam, rings, bboxes=None):
    for i, r in enumerate(rings):
        if bboxes and not cam.visible(bboxes[i]):
            continue
        x, y = cam.xy_arr(r)
        ctx.move_to(x[0], y[0])
        for a, b in zip(x[1:], y[1:]):
            ctx.line_to(a, b)
        ctx.close_path()


def pintar_pais(ctx, cam, a3, color, borde=LAND_EDGE, ancho=1.5, rings=None):
    p = paises_para(cam).get(a3) or PAISES[a3]
    ctx.new_path()
    ruta_anillos(ctx, cam, rings or p["rings"], None if rings else p["bbox"])
    ctx.set_source_rgba(*color)
    ctx.fill_preserve()
    ctx.set_source_rgba(*borde)
    ctx.set_line_width(ancho)
    ctx.stroke()


def glow_chile(ctx, cam, alpha):
    for w, a in ((22, 0.10), (12, 0.18), (5, 0.35)):
        ctx.new_path()
        ruta_anillos(ctx, cam, CHL)
        ctx.set_source_rgba(*CHILE[:3], a * alpha)
        ctx.set_line_width(w)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke()


def texto(ctx, s, x, y, tam, color=WHITE, fuente=FONT_TITLE, ancla="c", borde=0, alpha=1.0, negrita=False):
    ctx.select_font_face(fuente, cairo.FONT_SLANT_NORMAL,
                         cairo.FONT_WEIGHT_BOLD if negrita else cairo.FONT_WEIGHT_NORMAL)
    ctx.set_font_size(tam)
    ext = ctx.text_extents(s)
    if ancla == "c":
        x0 = x - ext.width / 2 - ext.x_bearing
    elif ancla == "l":
        x0 = x - ext.x_bearing
    else:
        x0 = x - ext.width - ext.x_bearing
    y0 = y - ext.height / 2 - ext.y_bearing
    ctx.new_path()
    ctx.move_to(x0, y0)
    ctx.text_path(s)
    if borde:
        ctx.set_source_rgba(0, 0, 0, 0.85 * alpha)
        ctx.set_line_width(borde)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke_preserve()
    ctx.set_source_rgba(*color[:3], color[3] * alpha)
    ctx.fill()
    return ext.width


def etiqueta(ctx, s, x, y, color, alpha=1.0, tam=40):
    ctx.select_font_face(FONT_UI, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(tam)
    ext = ctx.text_extents(s)
    pw, ph = ext.width + 36, tam + 26
    ctx.new_path()
    redondeado(ctx, x - pw / 2, y - ph / 2, pw, ph, ph / 2)
    ctx.set_source_rgba(*color[:3], 0.92 * alpha)
    ctx.fill()
    ctx.set_source_rgba(0.04, 0.06, 0.1, alpha)
    ctx.move_to(x - ext.width / 2 - ext.x_bearing, y - ext.height / 2 - ext.y_bearing)
    ctx.show_text(s)


def redondeado(ctx, x, y, w, h, r):
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def ease_back(x):
    return P.ease_out_back(x)


# ------------------------------------------------------------------ scene layers
def fondo(ctx, cam):
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, *OCEAN_TOP)
    g.add_color_stop_rgba(1, *OCEAN_BOT)
    ctx.set_source(g)
    ctx.paint()
    # graticule every 10 degrees
    ctx.set_source_rgba(1, 1, 1, 0.05)
    ctx.set_line_width(1.2)
    for lon in range(-180, 181, 10):
        x, _ = cam.xy(lon, 0)
        if -10 < x < W + 10:
            ctx.move_to(x, 0)
            ctx.line_to(x, H)
    for lat in range(-80, 81, 10):
        _, y = cam.xy(0, lat)
        if -10 < y < H + 10:
            ctx.move_to(0, y)
            ctx.line_to(W, y)
    ctx.stroke()


def mundo(ctx, cam, excepto=()):
    ctx.new_path()
    for a3, p in paises_para(cam).items():
        if a3 in excepto:
            continue
        ruta_anillos(ctx, cam, p["rings"], p["bbox"])
    ctx.set_source_rgba(*LAND)
    ctx.fill_preserve()
    ctx.set_source_rgba(*LAND_EDGE)
    ctx.set_line_width(1.3)
    ctx.stroke()


def dibujar_chile_europa(ctx, cam, prog, alpha):
    lis = cam.xy(-9.14, 38.72)
    mos = cam.xy(37.62, 55.75)
    ang = math.atan2(mos[1] - lis[1], mos[0] - lis[0])
    s = cam.px_km
    largo = (LAT_N - LAT_S) * 110.57 * s
    ctx.save()
    ctx.translate(*lis)
    ctx.rotate(ang - math.pi / 2)
    ctx.rectangle(-500, -30, 1000, prog * largo + 30)  # reveal mask
    ctx.clip()
    ctx.new_path()
    lon_ref = -70.3
    for r in CHL:
        xs = (r[:, 0] - lon_ref) * np.cos(np.radians(r[:, 1])) * 111.32 * s
        ys = (LAT_N - r[:, 1]) * 110.57 * s
        ctx.move_to(xs[0], ys[0])
        for a, b in zip(xs[1:], ys[1:]):
            ctx.line_to(a, b)
        ctx.close_path()
    ctx.set_source_rgba(*CHILE[:3], 0.9 * alpha)
    ctx.fill_preserve()
    ctx.set_source_rgba(1, 1, 1, 0.8 * alpha)
    ctx.set_line_width(2)
    ctx.stroke()
    ctx.restore()
    # Lisbon and Moscow pins
    for (x, y), nombre in ((lis, "LISBON"), (mos, "MOSCOW")):
        ctx.new_path()
        ctx.arc(x, y, 12, 0, 2 * math.pi)
        ctx.set_source_rgba(*GOLD[:3], alpha)
        ctx.fill()
        etiqueta(ctx, nombre, x, y - 48, GOLD, alpha, 34)
    # straight-line distance
    ctx.new_path()
    ctx.set_dash([14, 10])
    ctx.move_to(*lis)
    ctx.line_to(*mos)
    ctx.set_source_rgba(*GOLD[:3], 0.8 * alpha)
    ctx.set_line_width(4)
    ctx.stroke()
    ctx.set_dash([])


def andes(ctx, cam, prog, alpha=1.0):
    n = len(ANDES)
    for i, (lon, lat) in enumerate(ANDES):
        if i / n > prog:
            break
        x, y = cam.xy(lon + 0.35, lat)
        h = 34 * cam.px_km / (W / 3300)
        h = max(min(h, 46), 16)
        aparece = min(1, (prog - i / n) * 12)
        hh = h * ease_back(aparece)
        ctx.new_path()
        ctx.move_to(x - h * 0.75, y + h * 0.4)
        ctx.line_to(x, y + h * 0.4 - hh)
        ctx.line_to(x + h * 0.75, y + h * 0.4)
        ctx.close_path()
        ctx.set_source_rgba(0.55, 0.42, 0.30, alpha)
        ctx.fill()
        ctx.new_path()
        ctx.move_to(x - h * 0.25, y + h * 0.4 - hh * 0.66)
        ctx.line_to(x, y + h * 0.4 - hh)
        ctx.line_to(x + h * 0.25, y + h * 0.4 - hh * 0.66)
        ctx.close_path()
        ctx.set_source_rgba(1, 1, 1, 0.9 * alpha)
        ctx.fill()


def frontera(ctx, cam, prog, alpha=1.0):
    pts = [cam.xy(lon, lat) for lon, lat in ANDES]
    k = max(2, int(len(pts) * prog))
    for w, a in ((16, 0.15), (6, 0.9)):
        ctx.new_path()
        ctx.move_to(*pts[0])
        for p in pts[1:k]:
            ctx.line_to(*p)
        ctx.set_source_rgba(*GOLD[:3], a * alpha)
        ctx.set_line_width(w)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.stroke()


def olas(ctx, cam, t, alpha=1.0):
    ctx.set_source_rgba(0.6, 0.8, 1, 0.35 * alpha)
    ctx.set_line_width(3)
    for j in range(7):
        x, y = cam.xy(-79.5 - (j % 2) * 1.5, -20 - j * 4.5)
        ctx.new_path()
        for k in range(40):
            xx = x - 60 + k * 3
            yy = y + 8 * math.sin(k / 4 + t * 3 + j)
            (ctx.move_to if k == 0 else ctx.line_to)(xx, yy)
        ctx.stroke()


def chile_banda(ctx, cam, lat_n, lat_s, color):
    ctx.save()
    _, y0 = cam.xy(0, lat_n)
    _, y1 = cam.xy(0, lat_s)
    ctx.rectangle(0, y0, W, y1 - y0)
    ctx.clip()
    ctx.new_path()
    ruta_anillos(ctx, cam, CHL)
    ctx.set_source_rgba(*color)
    ctx.fill()
    ctx.restore()


def flecha(ctx, x0, y0, x1, y1, color, alpha, ancho=10):
    ctx.new_path()
    ctx.move_to(x0, y0)
    ctx.line_to(x1, y1)
    ctx.set_source_rgba(*color[:3], alpha)
    ctx.set_line_width(ancho)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.stroke()
    a = math.atan2(y1 - y0, x1 - x0)
    ctx.new_path()
    ctx.move_to(x1 + math.cos(a) * 18, y1 + math.sin(a) * 18)
    ctx.line_to(x1 + math.cos(a + 2.4) * 34, y1 + math.sin(a + 2.4) * 34)
    ctx.line_to(x1 + math.cos(a - 2.4) * 34, y1 + math.sin(a - 2.4) * 34)
    ctx.close_path()
    ctx.fill()


# ------------------------------------------------------------------ frame
def dibujar(ctx, t, escenas, total):
    i = max(k for k, e in enumerate(escenas) if e["ini"] <= t or k == 0)
    e = escenas[i]
    ta = t - e["ini"]
    prev = escenas[i - 1]["cam"] if i > 0 else e["cam"]
    cam = interp_cam(prev, e["cam"], ta / 1.3)
    sid = e["id"]
    p = min(max(ta / max(e["dur"], 0.1), 0), 1)

    fondo(ctx, cam)
    mundo(ctx, cam, excepto=("CHL",))
    resaltar_chile = sid not in ("europe",)

    if sid in ("war", "bolivia"):
        pintar_pais(ctx, cam, "PER", (*PERU[:3], 0.55))
        pintar_pais(ctx, cam, "BOL", (*BOLIVIA[:3], 0.55 + (0.3 * abs(math.sin(ta * 4)) if sid == "bolivia" else 0)))
    if sid in ("border", "coast", "payoff", "cta"):
        pintar_pais(ctx, cam, "ARG", (*ARG[:3], 0.25))

    if resaltar_chile:
        pintar_pais(ctx, cam, "CHL", CHILE, borde=(1, 1, 1, 0.6), ancho=1.2, rings=CHL)
        glow_chile(ctx, cam, 0.6 + 0.4 * math.sin(t * 2.2))

    if sid == "war":
        # the coast Chile took: Peruvian part (north of ~21.5S) and Bolivian part (~21.5S to 24S)
        k = min(max((ta - 1.4) / 2.0, 0), 1)  # morph from old owners to Chile
        mix = lambda a, b: tuple(a[j] + (b[j] - a[j]) * k for j in range(4))  # noqa: E731
        chile_banda(ctx, cam, -17.0, -21.5, mix(PERU, CHILE))
        chile_banda(ctx, cam, -21.5, -24.0, mix(BOLIVIA, CHILE))
        x, y = cam.xy(-70.2, -19.3)
        etiqueta(ctx, "FROM PERU", x - 100, y, PERU, suave(ta / 0.6) * (1 - 0.6 * k), 34)
        x, y = cam.xy(-70.2, -22.8)
        etiqueta(ctx, "FROM BOLIVIA", x - 110, y, BOLIVIA, suave((ta - 0.4) / 0.6) * (1 - 0.6 * k), 34)
        if k > 0.3:
            x, y = cam.xy(-69.2, -25.6)
            etiqueta(ctx, "NITRATE COAST", x, y + 40, GOLD, suave((ta - 2.2) / 0.5), 34)
        for a3, (lon, lat) in (("PER", (-74.5, -14.2)), ("BOL", (-64.8, -17.0)), ("ARG", (-64.5, -26.5))):
            x, y = cam.xy(lon, lat)
            texto(ctx, PAISES[a3]["name"].upper(), x, y, 54, WHITE, borde=6, alpha=0.9)

    if sid == "bolivia":
        x, y = cam.xy(-64.8, -16.8)
        texto(ctx, "BOLIVIA", x, y, 70, WHITE, borde=8)
        # old coastline marker, crossed
        x0, y0 = cam.xy(-70.4, -22.0)
        x1, y1 = cam.xy(-70.4, -24.0)
        ctx.new_path()
        ctx.move_to(x0, y0)
        ctx.line_to(x1, y1)
        ctx.set_source_rgba(*BOLIVIA[:3], 0.9)
        ctx.set_line_width(12)
        ctx.stroke()
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        r = 70 * suave((ta - 0.8) / 0.4)
        ctx.set_source_rgba(1, 0.25, 0.25, 1)
        ctx.set_line_width(12)
        ctx.new_path()
        ctx.move_to(cx - r, cy - r)
        ctx.line_to(cx + r, cy + r)
        ctx.move_to(cx + r, cy - r)
        ctx.line_to(cx - r, cy + r)
        ctx.stroke()
        etiqueta(ctx, "LOST ITS COAST", cx - 40, cy + 150, (1, 0.4, 0.4, 1), suave((ta - 1.0) / 0.5), 36)

    if sid == "hook":
        # measuring bar along the length
        xb, _ = cam.xy(-75.0, 0)
        _, yn = cam.xy(0, LAT_N)
        _, ys = cam.xy(0, LAT_S)
        k = suave((ta - 0.3) / 2.6)
        yk = yn + (ys - yn) * k
        ctx.new_path()
        ctx.move_to(xb, yn)
        ctx.line_to(xb, yk)
        ctx.set_source_rgba(*GOLD)
        ctx.set_line_width(6)
        ctx.stroke()
        for yy in (yn, yk):
            ctx.new_path()
            ctx.move_to(xb - 18, yy)
            ctx.line_to(xb + 18, yy)
            ctx.stroke()
        km = int(round(4300 * k / 10) * 10)
        texto(ctx, f"{km:,} km", xb - 20, min(max(yk, 640), H * 0.58), 50, GOLD, ancla="r", borde=6)
        if ta > 3.2:
            # average width bracket at ~30S
            a = suave((ta - 3.2) / 0.6)
            x0, y = cam.xy(-71.6, -30.5)
            x1, _ = cam.xy(-70.0, -30.5)
            ctx.new_path()
            ctx.move_to(x0, y)
            ctx.line_to(x1, y)
            ctx.set_source_rgba(1, 1, 1, a)
            ctx.set_line_width(5)
            ctx.stroke()
            etiqueta(ctx, "177 km avg. width", x1 + 210, y, WHITE, a, 34)

    if sid == "europe":
        dibujar_chile_europa(ctx, cam, suave((ta - 0.9) / 2.2), suave((ta - 0.6) / 0.5))
        if ta > 3.3:
            etiqueta(ctx, "Lisbon–Moscow ≈ 3,900 km", W / 2, H * 0.73, GOLD, suave((ta - 3.3) / 0.5), 36)

    if sid in ("andes", "border", "coast", "payoff", "cta"):
        andes(ctx, cam, 1.0 if sid != "andes" else suave((ta - 0.8) / 2.2))
    if sid == "andes":
        x, y = cam.xy(-66.4, -31)
        texto(ctx, "THE ANDES", x, y, 64, (0.95, 0.85, 0.7, 1), borde=8, alpha=suave((ta - 1.2) / 0.6))
        if ta > e["dur"] * 0.6:
            olas(ctx, cam, t, suave((ta - e["dur"] * 0.6) / 0.6))
            x, y = cam.xy(-80, -36)
            texto(ctx, "PACIFIC", x, y, 60, (0.6, 0.8, 1, 1), borde=6, alpha=suave((ta - e["dur"] * 0.6) / 0.6))

    if sid == "border":
        frontera(ctx, cam, suave((ta - e["dur"] * 0.45) / 2.5))
        x, y = cam.xy(-63.5, -38)
        texto(ctx, "ARGENTINA", x, y, 58, WHITE, borde=6, alpha=0.9)
        if ta > e["dur"] * 0.5:
            x, y = cam.xy(-68.5, -45.5)
            etiqueta(ctx, "Border = highest peaks", x + 120, y, GOLD, suave((ta - e["dur"] * 0.5) / 0.5), 34)

    if sid == "coast":
        frontera(ctx, cam, 1.0, 0.6)
        x, y = cam.xy(-71, -28)
        a = suave((ta - 0.3) / 0.4)
        flecha(ctx, x + 40, y, x + 40 + 170 * a, y, (1, 0.3, 0.3, 1), a)
        if ta > 0.9:
            r = 46
            cx, cy = x + 140, y
            ctx.set_source_rgba(1, 0.3, 0.3, 1)
            ctx.set_line_width(10)
            ctx.new_path()
            ctx.move_to(cx - r, cy - r)
            ctx.line_to(cx + r, cy + r)
            ctx.move_to(cx + r, cy - r)
            ctx.line_to(cx - r, cy + r)
            ctx.stroke()
        if ta > 1.8:
            a2 = suave((ta - 1.8) / 0.6)
            x0, y0 = cam.xy(-72.8, -30)
            x1, y1 = cam.xy(-72.8, -30 + 10 * a2)
            flecha(ctx, x0 - 50, y0, x1 - 50, y1, GOLD, a2)

    if sid in ("payoff", "cta"):
        frontera(ctx, cam, 1.0, 0.5)
        a = suave(ta / 0.5)
        _, yn = cam.xy(0, LAT_N)
        _, ys = cam.xy(0, LAT_S)
        xl, _ = cam.xy(-78.5, 0)
        flecha(ctx, xl, (yn + ys) / 2, xl, yn + 10, GOLD, a, 8)
        flecha(ctx, xl, (yn + ys) / 2, xl, ys - 10, GOLD, a, 8)
        etiqueta(ctx, "LONG: coast", xl - 30, (yn + ys) / 2, GOLD, a, 34)
        if ta > 2.0 or sid == "cta":
            a2 = 1 if sid == "cta" else suave((ta - 2.0) / 0.5)
            x, y = cam.xy(-66.5, -33)
            etiqueta(ctx, "THIN: Andes", x + 60, y, (0.95, 0.85, 0.7, 1), a2, 34)

    # title
    tit_a = suave(ta / 0.35) * (1 - suave((ta - e["dur"] + 0.2) / 0.3) if i + 1 < len(escenas) else 1)
    esc = 0.85 + 0.15 * ease_back(ta / 0.4)
    ctx.save()
    ctx.translate(W / 2, 450)
    ctx.scale(esc, esc)
    ctx.select_font_face(FONT_TITLE)
    ctx.set_font_size(140)
    tam = 140 * min(1.0, 780 / max(ctx.text_extents(e["titulo"]).width, 1))
    texto(ctx, e["titulo"], 0, 0, tam, WHITE if sid != "hook" else GOLD, borde=14, alpha=tit_a)
    ctx.restore()

    if sid == "cta":
        a = suave((ta - 0.3) / 0.4)
        ctx.new_path()
        redondeado(ctx, W / 2 - 340, H * 0.54 - 70, 600, 140, 70)
        ctx.set_source_rgba(0.9, 0.1, 0.15, a)
        ctx.fill()
        texto(ctx, "SUBSCRIBE", W / 2 - 40, H * 0.54, 84, WHITE, alpha=a)

    # channel tag + progress
    ctx.set_source_rgba(0, 0, 0, 0.5)
    ctx.rectangle(0, 0, W, 12)
    ctx.fill()
    ctx.set_source_rgba(*GOLD)
    ctx.rectangle(0, 0, W * t / total, 12)
    ctx.fill()


def subtitulos(ctx, t, subs):
    act = next((s for s in subs if s[0] <= t < s[1]), None)
    if not act:
        return
    edad = t - act[0]
    s = act[2].upper()
    ctx.select_font_face(FONT_UI, cairo.FONT_SLANT_NORMAL, cairo.FONT_WEIGHT_BOLD)
    ctx.set_font_size(60)
    # wrap into max 2 lines
    palabras, lineas, cur = s.split(" "), [], ""
    for p in palabras:
        prueba = (cur + " " + p).strip()
        if ctx.text_extents(prueba).width > 680 and cur:
            lineas.append(cur)
            cur = p
        else:
            cur = prueba
    lineas.append(cur)
    esc = 0.92 + 0.08 * ease_back(edad / 0.15)
    # own band just above YouTube's bottom overlay (which starts at y=1500), with a dark backdrop
    alto_l = 74
    y_ult = 1440
    y0 = y_ult - (len(lineas) - 1) * alto_l
    ancho = max(ctx.text_extents(l).width for l in lineas)
    ctx.new_path()
    redondeado(ctx, 470 - ancho / 2 - 28, y0 - 50, ancho + 56, alto_l * (len(lineas) - 1) + 100, 24)
    ctx.set_source_rgba(0.02, 0.05, 0.09, 0.72)
    ctx.fill()
    for k, l in enumerate(lineas):
        ctx.save()
        ctx.translate(470, y0 + k * alto_l)
        ctx.scale(esc, esc)
        texto(ctx, l, 0, 0, 60, WHITE if k == 0 else GOLD, fuente=FONT_UI, borde=6, negrita=True)
        ctx.restore()


PORTADA_S = 0.5  # first half second = cover frame (YouTube uses it as the Short thumbnail)


def portada(ctx, escenas, total):
    e = escenas[0]
    cam = Camara(*e["cam"])
    fondo(ctx, cam)
    mundo(ctx, cam, excepto=("CHL",))
    pintar_pais(ctx, cam, "CHL", CHILE, borde=(1, 1, 1, 0.6), ancho=1.2, rings=CHL)
    glow_chile(ctx, cam, 1.0)
    xb, _ = cam.xy(-75.0, 0)
    _, yn = cam.xy(0, LAT_N)
    _, ys = cam.xy(0, LAT_S)
    ctx.new_path()
    ctx.move_to(xb, yn)
    ctx.line_to(xb, ys)
    for yy in (yn, ys):
        ctx.move_to(xb - 18, yy)
        ctx.line_to(xb + 18, yy)
    ctx.set_source_rgba(*GOLD)
    ctx.set_line_width(7)
    ctx.stroke()
    texto(ctx, "4,300 km", xb - 20, (yn + ys) / 2, 52, GOLD, ancla="r", borde=8)
    ctx.set_source_rgba(0, 0, 0, 0.35)
    ctx.rectangle(0, 350, W, 420)
    ctx.fill()
    texto(ctx, "WHY IS CHILE", W / 2, 460, 130, WHITE, borde=16)
    texto(ctx, "SO LONG?", W / 2, 640, 170, CHILE, borde=16)


# ------------------------------------------------------------------ audio
def tts_en(texto_voz, ruta):
    if os.path.exists(ruta):
        return P.leer_wav_mono(ruta)
    from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(P.TTS_DIR, "kokoro-v1.0.onnx"), os.path.join(P.TTS_DIR, "voices-v1.0.bin"))
    m, sr = k.create(texto_voz, voice=VOZ, speed=1.05, lang="en-us")
    m = np.asarray(m, dtype=np.float32)
    act = np.where(np.abs(m) > 0.01)[0]
    m = m[max(act[0] - int(0.03 * sr), 0): act[-1] + int(0.08 * sr)]
    x = np.linspace(0, len(m) - 1, int(len(m) * SR / sr))
    a = np.interp(x, np.arange(len(m)), m).astype(np.float32)
    P.guardar_wav(ruta, a)
    return a


def main():
    os.makedirs(SALIDA, exist_ok=True)
    tmp = os.path.join(SALIDA, "tmp")
    os.makedirs(tmp, exist_ok=True)
    t, pistas = 0.4 + PORTADA_S, []
    for i, e in enumerate(ESCENAS):
        a = tts_en(e["voz"], os.path.join(tmp, f"voz_{i:02d}.wav"))
        pistas.append((t, len(a) / SR, a))
        t += len(a) / SR + 0.35
    total = t + 0.6
    n = int(total * SR)

    voz = np.zeros(n, np.float32)
    sfx = np.zeros(n, np.float32)
    rng = np.random.default_rng(7)
    for i, (ini, dur, a) in enumerate(pistas):
        p = int(ini * SR)
        voz[p:p + len(a)] += a[: n - p]
        if i:
            w = P.whoosh(rng)
            q = max(p - int(0.2 * SR), 0)
            sfx[q:q + len(w)] += w[: n - q]
    voz /= np.max(np.abs(voz)) + 1e-6
    env = np.convolve(np.abs(voz), np.ones(int(0.15 * SR)) / int(0.15 * SR), mode="same")
    mus = P.musica(total, 11) * 0.16 * (1 - 0.5 * np.clip(env * 8, 0, 1))
    mezcla = voz * 0.92 + mus + sfx * 0.35
    mezcla /= max(1.0, np.max(np.abs(mezcla)) / 0.98)
    ruta_audio = os.path.join(tmp, "audio.wav")
    P.guardar_wav(ruta_audio, mezcla)

    escenas, subs = [], []
    for i, (e, (ini, dur, _)) in enumerate(zip(ESCENAS, pistas)):
        vis_ini = PORTADA_S if i == 0 else ini - 0.2
        vis_fin = pistas[i + 1][0] - 0.2 if i + 1 < len(pistas) else total
        escenas.append({**e, "ini": vis_ini, "dur": vis_fin - vis_ini})
        palabras = e["sub"].split(" ")
        grupos = [" ".join(palabras[k:k + 3]) for k in range(0, len(palabras), 3)]
        tot = sum(len(g) + 2 for g in grupos)
        tt = ini
        for g in grupos:
            d = dur * (len(g) + 2) / tot
            subs.append((tt, tt + d, g))
            tt += d
    with open(os.path.join(SALIDA, "why_chile.srt"), "w", encoding="utf-8") as fh:
        for k, (a, b, g) in enumerate(subs, 1):
            fh.write(f"{k}\n{P.srt_tiempo(a)} --> {P.srt_tiempo(b)}\n{g}\n\n")

    out = os.path.join(SALIDA, "why_chile.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", ruta_audio, "-c:v", "libx264", "-preset", "medium", "-crf", "20",
           "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000",
           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    ctx = cairo.Context(surf)
    solo = os.environ.get("SOLO_FRAMES")  # e.g. "2,8,15" -> PNG previews only
    if solo:
        for s in solo.split(","):
            dibujar(ctx, float(s), escenas, total)
            subtitulos(ctx, float(s), subs)
            surf.write_to_png(os.path.join(tmp, f"frame_{s}.png"))
        proc.stdin.close()
        proc.kill()
        print("previews en", tmp, "duracion", round(total, 1), [(e["id"], round(e["ini"], 1)) for e in escenas])
        return
    portada(ctx, escenas, total)
    surf.write_to_png(os.path.join(SALIDA, "why_chile_portada.png"))
    for f in range(int(total * FPS)):
        tt = f / FPS
        if tt < PORTADA_S:
            portada(ctx, escenas, total)
        else:
            dibujar(ctx, tt, escenas, total)
            subtitulos(ctx, tt, subs)
        surf.flush()
        proc.stdin.write(bytes(surf.get_data()))
    proc.stdin.close()
    proc.wait()
    print("listo:", out, round(total, 1), "s")


if __name__ == "__main__":
    main()
