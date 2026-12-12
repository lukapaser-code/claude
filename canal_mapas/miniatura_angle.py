"""
Custom thumbnail for the "northwest_angle" Short (1080x1920).
python miniatura_angle.py  ->  salida/northwest_angle_miniatura.png / .jpg
"""
import os

import cairo

import motor as M
import piloto_chile as B
from semana7 import LAGO, RUTA, NOROESTE

W, H = M.W, M.H
sup = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
ctx = cairo.Context(sup)
cam = B.Camara(-95.12, 49.36, 150)
M.mapa_base(ctx, cam, [], {"USA": "blue", "CAN": "grey", "XNA": "signal"}, 1.0, False, LAGO, estilo="vector",
            relleno="rayado")
M.neon(ctx, cam, [NOROESTE, (-95.153, 49.0), (-96.2, 49.0)], M.col("gold"), 1.0, 9)
M.movil(ctx, cam, dict(e="🚗", pts=RUTA, r=70), 0.80, 1.0)
x, y = cam.xy(-94.98, 49.27)
M.curva(ctx, x, y, 1.0, "der")
M.texto3d(ctx, "AMERICAN LAND", W / 2, 420, 1.0, 130, B.WHITE, ancho_max=900)
M.texto3d(ctx, "ONLY VIA CANADA", W / 2, 580, 1.0, 130, M.AMARILLO, ancho_max=900)
M.texto3d(ctx, "Minnesota", 330, 1560, 1.0, 80, B.WHITE)
M.texto3d(ctx, "Canada", 280, 860, 1.0, 80, B.WHITE)
png = os.path.join(M.SALIDA, "northwest_angle_miniatura.png")
sup.write_to_png(png)
from PIL import Image  # noqa: E402
Image.open(png).convert("RGB").save(png.replace(".png", ".jpg"), quality=92)
print(png)
