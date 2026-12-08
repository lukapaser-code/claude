"""Thumbnail 1280x720 for the long video largo1.py: map on the left, two big lines on the right."""
import os

os.environ.setdefault("FORMATO", "horizontal")
import cairo  # noqa: E402

import largo1 as V  # noqa: E402
import motor as M  # noqa: E402
import piloto_chile as B  # noqa: E402

surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, M.W, M.H)
ctx = cairo.Context(surf)
cam = B.Camara(25.8, 55.0, 1250)
M.mapa_base(ctx, cam, [V.KALIN], {"POL": "green", "LTU": "blue", "LVA": "blue", "BLR": "green", V.RUS_MAIN: "violet"},
            1.0, banderas=True, estilo="satelite")
x, y = cam.xy(21.0, 54.75)
M.anillo(ctx, x, y, 1.0, 0.6, B.GOLD) if hasattr(M, "anillo") else None
M.cara(ctx, x + 10, y + 4, 0, 1, 0.9, (6, 0))
# dark panel on the right for the text
grad = cairo.LinearGradient(M.W * 0.45, 0, M.W * 0.62, 0)
grad.add_color_stop_rgba(0, 0, 0, 0, 0)
grad.add_color_stop_rgba(1, 0, 0, 0, 0.72)
ctx.set_source(grad)
ctx.rectangle(M.W * 0.45, 0, M.W * 0.55, M.H)
ctx.fill()
for txt, yy, tam, c in (("8 PLACES", 330, 170, B.WHITE), ("CUT OFF", 560, 240, B.CHILE)):
    ctx.select_font_face(B.FONT_TITLE)
    ctx.set_font_size(tam)
    tam = tam * min(1.0, 760 / ctx.text_extents(txt).width)
    B.texto(ctx, txt, M.W * 0.775, yy, tam, c, borde=18)
B.texto(ctx, "FROM THEIR OWN COUNTRY", M.W * 0.775, 720, 64, B.GOLD, borde=10)
salida = os.path.join(M.SALIDA, "cut_off_miniatura.png")
surf.write_to_png(salida)
from PIL import Image  # noqa: E402
Image.open(salida).convert("RGB").resize((1280, 720), Image.LANCZOS).save(salida.replace(".png", ".jpg"), quality=92)
print(salida.replace(".png", ".jpg"))
