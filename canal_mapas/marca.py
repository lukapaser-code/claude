"""
Brand kit for Shapeography: avatar, banner, watermark, thumbnails, end screen.

  python marca.py   -> marca/*.png
"""
import json
import math
import os

import cairo
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(AQUI, "marca")
NOMBRE = "SHAPEOGRAPHY"
TAGLINE = "Why the world looks the way it does"


def hx(h, a=1.0):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)) + (a,)


# --- palette (also in CANAL.md) ---
NAVY, DEEP = hx("#0A1A2B"), hx("#06101C")
LAND, EDGE = hx("#1E2B38"), hx("#3A4B5C")
ORANGE, GOLD = hx("#FF5A36"), hx("#FFC845")
CREAM, BLUE = hx("#F2D9B3"), hx("#4AA3DF")
WHITE = (1, 1, 1, 1)

with open(os.path.join(AQUI, "data", "countries50.geojson")) as fh:
    _geo = json.load(fh)
PAISES = {}
for f in _geo["features"]:
    g = f["geometry"]
    polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    PAISES[f["properties"]["ADM0_A3"]] = [np.array(r) for p in polys for r in p]


class Proy:
    """Equirectangular view: center lon/lat, visible width in km, on a WxH canvas."""

    def __init__(self, lon, lat, ancho_km, w, h, cy=0.5):
        self.lon, self.lat, self.w, self.h, self.cy = lon, lat, w, h, cy
        self.k = math.cos(math.radians(lat))
        self.s = w / ancho_km

    def xy(self, r):
        x = (r[:, 0] - self.lon) * self.k * 111.32 * self.s + self.w / 2
        y = (self.lat - r[:, 1]) * 110.57 * self.s + self.h * self.cy
        return x, y


def trazar(ctx, pr, rings):
    for r in rings:
        x, y = pr.xy(r)
        if x.max() < -20 or x.min() > pr.w + 20 or y.max() < -20 or y.min() > pr.h + 20:
            continue
        ctx.move_to(x[0], y[0])
        for a, b in zip(x[1:], y[1:]):
            ctx.line_to(a, b)
        ctx.close_path()


def mapa(ctx, pr, resaltar=(), alpha_land=1.0, glow=True, excluir_islas=True):
    g = cairo.LinearGradient(0, 0, 0, pr.h)
    g.add_color_stop_rgba(0, *NAVY)
    g.add_color_stop_rgba(1, *DEEP)
    ctx.set_source(g)
    ctx.paint()
    ctx.set_source_rgba(1, 1, 1, 0.05)
    ctx.set_line_width(max(pr.w / 1400, 1))
    for lon in range(-180, 181, 15):
        x, _ = pr.xy(np.array([[lon, 0]]))
        ctx.move_to(x[0], 0)
        ctx.line_to(x[0], pr.h)
    for lat in range(-75, 76, 15):
        _, y = pr.xy(np.array([[0, lat]]))
        ctx.move_to(0, y[0])
        ctx.line_to(pr.w, y[0])
    ctx.stroke()
    ctx.new_path()
    for a3, rings in PAISES.items():
        if a3 not in resaltar:
            trazar(ctx, pr, rings)
    ctx.set_source_rgba(*LAND[:3], alpha_land)
    ctx.fill_preserve()
    ctx.set_source_rgba(*EDGE[:3], alpha_land)
    ctx.set_line_width(max(pr.w / 1500, 1))
    ctx.stroke()
    for a3 in resaltar:
        rings = PAISES[a3]
        if a3 == "CHL" and excluir_islas:
            rings = [r for r in rings if r[:, 0].max() > -76]
        if glow:
            for wdt, a in ((pr.w / 60, 0.10), (pr.w / 120, 0.2), (pr.w / 300, 0.4)):
                ctx.new_path()
                trazar(ctx, pr, rings)
                ctx.set_source_rgba(*ORANGE[:3], a)
                ctx.set_line_width(wdt)
                ctx.set_line_join(cairo.LINE_JOIN_ROUND)
                ctx.stroke()
        ctx.new_path()
        trazar(ctx, pr, rings)
        ctx.set_source_rgba(*ORANGE)
        ctx.fill_preserve()
        ctx.set_source_rgba(1, 1, 1, 0.7)
        ctx.set_line_width(max(pr.w / 1200, 1))
        ctx.stroke()


def texto(ctx, s, x, y, tam, color=WHITE, fuente="Anton", peso=cairo.FONT_WEIGHT_NORMAL, ancla="c", borde=0):
    ctx.select_font_face(fuente, cairo.FONT_SLANT_NORMAL, peso)
    ctx.set_font_size(tam)
    e = ctx.text_extents(s)
    x0 = {"c": x - e.width / 2, "l": x, "r": x - e.width}[ancla] - e.x_bearing
    y0 = y - e.height / 2 - e.y_bearing
    ctx.new_path()
    ctx.move_to(x0, y0)
    ctx.text_path(s)
    if borde:
        ctx.set_source_rgba(0, 0, 0, 0.9)
        ctx.set_line_width(borde)
        ctx.set_line_join(cairo.LINE_JOIN_ROUND)
        ctx.stroke_preserve()
    ctx.set_source_rgba(*color)
    ctx.fill()
    return e.width


def pin(ctx, cx, cy, r, glow=True):
    """Map pin with a question mark: the logo mark."""
    def forma():
        ctx.new_path()
        ctx.arc(cx, cy, r, math.radians(140), math.radians(40))
        ctx.line_to(cx, cy + r * 2.05)
        ctx.close_path()
    if glow:
        for k, a in ((0.5, 0.08), (0.3, 0.14), (0.14, 0.25)):
            forma()
            ctx.set_source_rgba(*ORANGE[:3], a)
            ctx.set_line_width(r * k)
            ctx.set_line_join(cairo.LINE_JOIN_ROUND)
            ctx.stroke()
    forma()
    g = cairo.LinearGradient(cx, cy - r, cx, cy + 2 * r)
    g.add_color_stop_rgba(0, *hx("#FF7A4F"))
    g.add_color_stop_rgba(1, *hx("#E8401F"))
    ctx.set_source(g)
    ctx.fill()
    texto(ctx, "?", cx + r * 0.02, cy + r * 0.02, r * 1.45, NAVY)


def globo(ctx, cx, cy, r, alpha=1.0):
    ctx.save()
    ctx.new_path()
    ctx.arc(cx, cy, r, 0, 2 * math.pi)
    g = cairo.RadialGradient(cx - r * 0.3, cy - r * 0.3, r * 0.1, cx, cy, r)
    g.add_color_stop_rgba(0, *hx("#17324D", alpha))
    g.add_color_stop_rgba(1, *hx("#0A1A2B", alpha))
    ctx.set_source(g)
    ctx.fill_preserve()
    ctx.clip()
    ctx.set_source_rgba(*EDGE[:3], 0.9 * alpha)
    ctx.set_line_width(max(r / 60, 1))
    for k in range(-2, 3):  # meridians
        ctx.save()
        ctx.translate(cx, cy)
        ctx.scale(abs(math.cos(k * math.pi / 6)) + 0.001, 1)
        ctx.new_path()
        ctx.arc(0, 0, r, 0, 2 * math.pi)
        ctx.restore()
        ctx.stroke()
    for k in (-0.66, -0.33, 0, 0.33, 0.66):  # parallels
        y = cy + k * r
        half = math.sqrt(max(r * r - (k * r) ** 2, 0))
        ctx.move_to(cx - half, y)
        ctx.line_to(cx + half, y)
        ctx.stroke()
    ctx.restore()
    ctx.new_path()
    ctx.arc(cx, cy, r, 0, 2 * math.pi)
    ctx.set_source_rgba(*GOLD[:3], 0.9 * alpha)
    ctx.set_line_width(max(r / 30, 2))
    ctx.stroke()


def superficie(w, h):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, w, h)
    return s, cairo.Context(s)


# ---------------------------------------------------------------- assets
def avatar():
    s, c = superficie(800, 800)
    g = cairo.RadialGradient(400, 400, 50, 400, 400, 560)
    g.add_color_stop_rgba(0, *hx("#12283F"))
    g.add_color_stop_rgba(1, *DEEP)
    c.set_source(g)
    c.paint()
    globo(c, 400, 430, 270)
    pin(c, 400, 330, 135)
    s.write_to_png(os.path.join(OUT, "avatar_800.png"))


def marca_agua():
    s, c = superficie(150, 150)
    pin(c, 75, 52, 34, glow=False)
    s.write_to_png(os.path.join(OUT, "marca_agua_150.png"))


def banner():
    W, H = 2560, 1440
    s, c = superficie(W, H)
    pr = Proy(-10, 12, 26000, W, H)
    mapa(c, pr, resaltar=("CHL", "ITA", "NOR", "MDG"), alpha_land=0.9)
    # darken centre safe area (1546x423) for legibility
    g = cairo.LinearGradient(0, 0, 0, H)
    g.add_color_stop_rgba(0, 0, 0, 0, 0.15)
    g.add_color_stop_rgba(0.5, *DEEP[:3], 0.88)
    g.add_color_stop_rgba(1, 0, 0, 0, 0.15)
    c.set_source(g)
    c.rectangle(0, (H - 520) / 2, W, 520)
    c.fill()
    cx, cy = W / 2, H / 2
    pin(c, cx - 610, cy - 38, 95)
    texto(c, NOMBRE, cx - 470, cy - 50, 190, WHITE, ancla="l")
    texto(c, TAGLINE, cx - 466, cy + 95, 64, CREAM, fuente="Barlow", peso=cairo.FONT_WEIGHT_BOLD, ancla="l")
    texto(c, "NEW MAP STORIES EVERY WEEK", cx - 466, cy + 170, 40, GOLD, fuente="Barlow",
          peso=cairo.FONT_WEIGHT_BOLD, ancla="l")
    s.write_to_png(os.path.join(OUT, "banner_2560x1440.png"))
    # safe-area guide for checking
    c.set_source_rgba(1, 1, 1, 0.6)
    c.set_line_width(3)
    c.set_dash([16, 10])
    c.rectangle((W - 1546) / 2, (H - 423) / 2, 1546, 423)
    c.stroke()
    s.write_to_png(os.path.join(OUT, "banner_guia_zona_segura.png"))


def miniatura(nombre, resaltar, vista, linea1, linea2, extra=None):
    """Long-video thumbnail: map left, 2 short lines right. 1280x720."""
    W, H = 1280, 720
    s, c = superficie(W, H)
    pr = Proy(*vista, W, H)
    mapa(c, pr, resaltar=resaltar)
    g = cairo.LinearGradient(W * 0.35, 0, W, 0)
    g.add_color_stop_rgba(0, *DEEP[:3], 0)
    g.add_color_stop_rgba(0.35, *DEEP[:3], 0.85)
    g.add_color_stop_rgba(1, *DEEP[:3], 0.95)
    c.set_source(g)
    c.paint()
    if extra:
        extra(c, pr)
    texto(c, linea1, 900, 280, 150, WHITE, borde=12)
    texto(c, linea2, 900, 450, 170, ORANGE, borde=12)
    pin(c, 1210, 70, 26, glow=False)
    s.write_to_png(os.path.join(OUT, f"mini_{nombre}.png"))


def regla_chile(c, pr):
    x, y0 = pr.xy(np.array([[-75.8, -17.5]]))
    _, y1 = pr.xy(np.array([[-75.8, -55.9]]))
    c.set_source_rgba(*GOLD)
    c.set_line_width(8)
    c.move_to(x[0], y0[0])
    c.line_to(x[0], y1[0])
    for y in (y0[0], y1[0]):
        c.move_to(x[0] - 20, y)
        c.line_to(x[0] + 20, y)
    c.stroke()
    texto(c, "4,300 km", x[0] - 20, (y0[0] + y1[0]) / 2, 54, GOLD, ancla="r", borde=8)


def pantalla_final():
    W, H = 1920, 1080
    s, c = superficie(W, H)
    pr = Proy(10, 25, 30000, W, H)
    mapa(c, pr, alpha_land=0.6)
    c.set_source_rgba(*DEEP[:3], 0.55)
    c.paint()
    texto(c, "KEEP EXPLORING", W / 2, 150, 110, WHITE)
    for x in (120, 1000):  # video slot placeholders (YouTube end-screen elements go on top)
        c.set_source_rgba(1, 1, 1, 0.08)
        c.rectangle(x, 330, 800, 450)
        c.fill()
        c.set_source_rgba(*GOLD[:3], 0.5)
        c.set_line_width(4)
        c.rectangle(x, 330, 800, 450)
        c.stroke()
    pin(c, W / 2, 900, 40, glow=False)
    s.write_to_png(os.path.join(OUT, "pantalla_final_1920x1080.png"))


def paleta():
    cols = [("Ocean", "#0A1A2B"), ("Deep", "#06101C"), ("Land", "#1E2B38"), ("Edge", "#3A4B5C"),
            ("Signal", "#FF5A36"), ("Gold", "#FFC845"), ("Cream", "#F2D9B3"), ("Blue", "#4AA3DF")]
    s, c = superficie(1600, 420)
    c.set_source_rgba(*hx("#0F1620"))
    c.paint()
    for i, (n, h) in enumerate(cols):
        x = 40 + i * 192
        c.set_source_rgba(*hx(h))
        c.rectangle(x, 40, 172, 220)
        c.fill()
        texto(c, n.upper(), x + 86, 300, 34, WHITE, fuente="Barlow", peso=cairo.FONT_WEIGHT_BOLD)
        texto(c, h, x + 86, 350, 28, CREAM, fuente="Barlow")
    s.write_to_png(os.path.join(OUT, "paleta.png"))


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    avatar()
    marca_agua()
    banner()
    pantalla_final()
    paleta()
    miniatura("chile", ("CHL",), (-52, -36, 7400), "WHY SO", "LONG?", regla_chile)
    print("listo:", sorted(os.listdir(OUT)))
