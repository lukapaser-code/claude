"""Overlay YouTube Shorts UI zones on a frame to check what gets covered.
   python zona_segura.py in.png out.png"""
import sys
import cairo
W, H = 1080, 1920
# approximate Shorts player overlays (phone, 1080x1920)
# measured on an iPhone screenshot: the player crops ~100 px per side (phone is narrower than 9:16)
ZONAS = [("top bar", 0, 0, W, 340), ("title / channel / subscribe", 0, 1500, W, 420),
         ("like / comment / share", 850, 860, 230, 1060),
         ("cropped", 0, 0, 100, H), ("cropped", W - 100, 0, 100, H)]
src = cairo.ImageSurface.create_from_png(sys.argv[1])
s = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
c = cairo.Context(s)
c.set_source_surface(src)
c.paint()
for n, x, y, w, h in ZONAS:
    c.set_source_rgba(1, 0, 0.3, 0.35)
    c.rectangle(x, y, w, h)
    c.fill()
    c.set_source_rgba(1, 1, 1, 0.9)
    c.select_font_face("Barlow", 0, 1)
    c.set_font_size(30)
    c.move_to(x + 10, y + 40)
    c.show_text(n)
s.write_to_png(sys.argv[2])
