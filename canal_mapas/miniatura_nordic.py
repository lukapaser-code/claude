"""
Custom thumbnail for the "nordic" Short (1080x1920): Scandinavia above, Nordic below, a big "≠" on the cut.
python miniatura_nordic.py  ->  salida/nordic_miniatura.png / .jpg
"""
import math
import os

import cairo

import motor as M
import piloto_chile as B
from semana6 import ESC, NORDIC

W, H = M.W, M.H
sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
ctx = cairo.Context(sup)
e = dict(ini=-1, estilo="satelite", apilados=True,
         paneles=[dict(cam=(14.0, 63.0, 2800), colores={k: "green" for k in ESC}, t="SCANDINAVIA", ll=(14.5, 64.5),
                       size=150, d=0),
                  dict(cam=(6.0, 61.9, 3800), colores={k: "gold" for k in NORDIC}, d=0)])
M.paneles(ctx, e, 10.0)

# "?" on Finland and Iceland in the lower view (the two that are only Nordic)
piezas, _ = M._paneles_layout(2, True)
abajo = piezas[1]
cam = B.Camara(*e["paneles"][1]["cam"])
dx, dy = abajo.centroid.x - W / 2, min(abajo.centroid.y, M.L["y1"] - 60) - H * B.CY
for ll in ((26.5, 64.5), (-18.5, 65.0)):
    x, y = cam.xy(*ll)
    M.texto3d(ctx, "?", x + dx, y + dy, 1.0, 150, M.col("signal"), prof=8)
M.texto3d(ctx, "NORDIC", W / 2, 1490, 1.0, 210, B.WHITE)

# big "≠" badge on the slanted cut
cx, cy = W / 2, H * 0.49
for r, a in ((150, 0.25), (132, 0.4)):
    ctx.arc(cx, cy, r, 0, 2 * math.pi)
    ctx.set_source_rgba(0, 0, 0, a)
    ctx.fill()
ctx.arc(cx, cy, 120, 0, 2 * math.pi)
g = cairo.LinearGradient(0, cy - 120, 0, cy + 120)
g.add_color_stop_rgb(0, 1.0, 0.36, 0.40)
g.add_color_stop_rgb(1, 0.78, 0.10, 0.18)
ctx.set_source(g)
ctx.fill_preserve()
ctx.set_source_rgba(1, 1, 1, 1)
ctx.set_line_width(9)
ctx.stroke()
ctx.set_line_cap(cairo.LINE_CAP_ROUND)
for yy in (-28, 28):  # the two bars of "≠"
    ctx.move_to(cx - 62, cy + yy)
    ctx.line_to(cx + 62, cy + yy)
ctx.move_to(cx + 34, cy - 78)
ctx.line_to(cx - 34, cy + 78)
ctx.set_source_rgba(0, 0, 0, 0.35)
ctx.set_line_width(26)
ctx.stroke_preserve()
ctx.set_source_rgba(1, 1, 1, 1)
ctx.set_line_width(18)
ctx.stroke()

png = os.path.join(M.SALIDA, "nordic_miniatura.png")
sup.write_to_png(png)
from PIL import Image  # noqa: E402
Image.open(png).convert("RGB").save(png.replace(".png", ".jpg"), quality=92)
print(png)
