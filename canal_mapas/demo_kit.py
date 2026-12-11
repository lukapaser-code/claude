"""
Demo of the infographic kit (studied on GeoGlobeTales, 11/12/2026): hatched fills, 3D region names, split screen,
true-size board and icons that fill a region. Not a video to publish: render frames with
SOLO_FRAMES=1.5,4,7 python demo_kit.py   (PNG in salida/tmp/demo_kit/)
"""
import motor as M

NOR = "NOR@4,57,32,72"  # mainland Norway (no Svalbard)
ESC = {NOR: "signal", "SWE": "signal", "DNK": "signal"}
NORDIC = {**ESC, "FIN": "signal", "ISL": "signal"}

demo = dict(
    id="demo_kit", formato="comparacion", estilo="satelite", relleno="rayado",
    portada=dict(l1="NOT ALL NORDIC", l2="IS SCANDINAVIA", cam=(15, 63, 2600), colores=ESC),
    escenas=[
        dict(cam=(15, 63.5, 2700), cam_fin=(15, 63, 2400), colores=ESC,
             rotulos=[dict(t="Scandinavia", xy=(470, 1000), d=0.4, size=150)],
             voz="Scandinavia is just three countries."),
        dict(cam=(26, 64, 2000), cam_fin=(26, 64, 1700), colores={**ESC, "FIN": "red"},
             rotulos=[dict(t="Finland", ll=(26, 64), d=0.3, size=140, signo="?", sc="gold")],
             voz="So where does Finland fit?"),
        dict(cam=(10, 63, 4000), colores={},
             paneles=[dict(cam=(14, 62.5, 2600), colores={k: "green" for k in ESC}, t="Scandinavia", d=0.2),
                      dict(cam=(12, 63, 3000), colores={k: "gold" for k in NORDIC}, t="Nordic", ll=(18, 63), d=1.0)],
             voz="Scandinavia on the left, the Nordic countries on the right."),
        dict(cam=(10, 63, 4000), colores={},
             paneles=[dict(cam=(10, 64, 1900), colores={NOR: "blue"}, t="Norway", d=0.2, size=80),
                      dict(cam=(17, 62.5, 1900), colores={"SWE": "gold"}, t="Sweden", d=0.8, size=80),
                      dict(cam=(26, 64, 2200), colores={"FIN": "green"}, t="Finland", d=1.4, size=110)],
             voz="Norway, Sweden and Finland, side by side."),
        dict(cam=(10, 63, 4000), colores={},
             tablero=dict(ancho_km=7000, piezas=[
                 dict(key="GRL", xy=(640, 640), n=1, t="Greenland", t2="2.17M km²", d=0.3),
                 dict(key="SWE", xy=(660, 1000), n=2, t="Sweden", t2="450k km²", d=0.9),
                 dict(key="FIN", xy=(660, 1250), n=3, t="Finland", t2="338k km²", d=1.4),
                 dict(key="ISL", xy=(660, 1430), n=4, t="Iceland", t2="103k km²", d=1.9)]),
             voz="At true scale, Greenland dwarfs them all."),
        dict(cam=(16, 62.5, 1900), cam_fin=(16, 62.5, 1700), colores={"SWE": "gold"},
             poblar=[dict(key="SWE", n=22, d=0.3, dur=2.2, r=40)],
             contadores=[dict(xy=(330, 1150), a=10.5, fmt="{:.1f} million", d=0.3, dur=2.0, size=100)],
             voz="Ten and a half million people live in Sweden."),
    ],
)

VIDEOS = [demo]

if __name__ == "__main__":
    M.producir_todos(VIDEOS)
