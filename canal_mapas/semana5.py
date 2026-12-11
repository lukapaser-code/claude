"""
Week 5 Shorts for Shapeography.  python semana5.py [id ...]
Facts checked 10/12/2026 (sources in PUBLICAR_SEMANA5.md).

"Why does the Netherlands have a tail?": Dutch Limburg, the 1839 Treaty of London and the partition of Luxembourg.
Format "pregunta" (after the "lista" of no_coast and the "historia" of lost_land).
Provinces come from Natural Earth admin-1 (data/provincias_benelux.geojson, public domain).
"""
import json
import os
import sys

import numpy as np

import motor as M
import piloto_chile as B

AQUI = os.path.dirname(os.path.abspath(__file__))


def _provincias():
    """Dutch Limburg (NLI), Belgian Limburg (BLI) and Belgian Luxembourg (BLX) as extra map regions."""
    d = json.load(open(os.path.join(AQUI, "data", "provincias_benelux.geojson")))
    claves = {("NLD", "Limburg"): "NLI", ("BEL", "Limburg"): "BLI", ("BEL", "Luxembourg"): "BLX"}
    for f in d["features"]:
        a3 = claves[(f["properties"]["adm0_a3"], f["properties"]["name"])]
        g = f["geometry"]
        polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        rings = [np.array(p[0], dtype=np.float64) for p in polys]
        for paises in (B.PAISES, B.paises10()):
            paises[a3] = {"rings": rings, "name": a3,
                          "bbox": [(r[:, 0].min(), r[:, 1].min(), r[:, 0].max(), r[:, 1].max()) for r in rings]}
    B.ISO2.update(NLI="nl", BLI="be", BLX="be")


_provincias()

COLA = [list(map(tuple, r)) for r in B.paises10()["NLI"]["rings"] if len(r) > 50]  # Dutch Limburg outline
MAASTRICHT = M.ciudad("Maastricht")
LUXEMBURGO = M.ciudad("Luxembourg")
ANGOSTO = [(5.8043, 51.0686), (5.8525, 51.0428)]  # narrowest point (Echt-Susteren), Belgian -> German border
def _linea_1839():
    """The 1839 partition line of Luxembourg: the Grand Duchy's 10m outline where it touches Belgian Luxembourg."""
    from scipy.spatial import cKDTree
    lux = max(B.paises10()["LUX"]["rings"], key=len)
    blx = np.concatenate(B.paises10()["BLX"]["rings"])
    cerca = cKDTree(blx).query(lux)[0] < 0.01
    tramos, act = [], []
    for p, c in zip(lux, cerca):
        if c:
            act.append((float(p[0]), float(p[1])))
        elif act:
            tramos.append(act)
            act = []
    tramos.append(act)
    return [t for t in tramos if len(t) > 5]


LINEA_1839 = _linea_1839()
MAAS = M.rio("Maas")

# 1815-1830: one United Kingdom of the Netherlands (plus Luxembourg under the same king)
# (provinces are only listed when their color differs from their country's, so no area is painted twice)
REINO = {"NLD": "signal", "BEL": "signal", "LUX": "signal", "DEU": "grey", "FRA": "grey"}
HOY = {"NLD": "signal", "BEL": "violet", "LUX": "blue", "DEU": "grey", "FRA": "grey"}

APERTURA = (5.4, 52.68, 450)  # the whole country below the opening line, tail ending above the bottom UI

cola = dict(
    id="dutch_tail",
    formato="pregunta",  # pregunta | historia | patron | comparacion | lista (see revisar.py)
    titulo_yt="Why does the Netherlands have a TAIL? 🇳🇱",
    estilo="satelite",
    relleno="solido",
    banderas=False,
    portada=dict(l1="THIS COUNTRY", l2="HAS A TAIL", cam=APERTURA, colores={"NLD": "signal"}, foco=["NLD"],
                 neones=[dict(pts=r, c="gold", w=9) for r in COLA]),
    escenas=[
        # opening (vidIQ, 11/12): the oddity in one line, no country name, on a dark map with only the shape lit
        dict(pantalla=dict(l1="THIS COUNTRY", l2="HAS A TAIL"), cam=APERTURA, cam_fin=(5.45, 52.6, 420),
             colores={"NLD": "signal"}, foco=["NLD"],
             neones=[dict(pts=r, c="gold", d=0.0, dur=0.01, w=9) for r in COLA],
             voz="This country has a tail."),
        dict(titulo="WHY THE TAIL?", cam=(5.85, 51.35, 300), cam_fin=(5.85, 51.15, 230),
             colores=dict(HOY),
             neones=[dict(pts=r, c="gold", d=0.0, dur=0.6, w=9) for r in COLA],
             curvas=[dict(ll=(6.0, 51.05), d=0.8, desde="der")],
             sellos=[dict(t="HALF OF LUXEMBOURG", xy=(470, 1180), d=3.0, ang=-6, size=70)],
             voz="Why does the Netherlands have it? Because Luxembourg lost half its land."),
        dict(titulo="1830", cam=(5.3, 50.9, 560), cam_fin=(5.5, 50.1, 420),
             colores=dict(REINO),
             cambios=[dict(a3="BEL", c="violet", d=1.4),
                      dict(a3="BLI", c="violet", d=3.6), dict(a3="NLI", c="violet", d=3.6),
                      dict(a3="BLX", c="violet", d=4.0), dict(a3="LUX", c="violet", d=4.0)],
             sellos=[dict(t="ONE KINGDOM", xy=(330, 900), d=0.3, ang=6, size=80, c="gold"),
                     dict(t="REVOLUTION", xy=(420, 1280), d=1.9, ang=-6, size=80)],
             iconos=[dict(e="🏰", ll=MAASTRICHT, c="signal", d=5.6, r=62),
                     dict(e="🏰", ll=LUXEMBURGO, c="signal", d=6.0, r=62)],
             voz="In 1830, Belgium rebelled against the Dutch king. Limburg and Luxembourg joined the rebels, "
                 "except for two fortresses.",
             voz_tts="In eighteen thirty, Belgium rebelled against the Dutch king. Limburg and Luxembourg joined "
                     "the rebels, except for two fortresses."),
        dict(titulo="1839", cam=(5.75, 49.95, 300), cam_fin=(5.9, 49.85, 210),
             colores={**HOY, "LUX": "violet", "NLI": "violet"},
             neones=[dict(pts=ln, c="gold", d=1.0, dur=1.0, w=8) for ln in LINEA_1839],
             cambios=[dict(a3="LUX", c="blue", d=2.2)],
             etiquetas=[dict(t="to Belgium", ll=(5.45, 49.95), c="cream", d=2.8),
                        dict(t="Luxembourg", ll=(6.13, 49.78), c="cream", d=3.2)],
             sellos=[dict(t="MORE THAN HALF", xy=(470, 1180), d=4.0, ang=-6, size=84)],
             voz="In 1839, the great powers split it. Belgium kept more than half of Luxembourg.",
             voz_tts="In eighteen thirty-nine, the great powers split it. Belgium kept more than half of Luxembourg."),
        dict(titulo="THE PAYMENT", cam=(5.6, 50.9, 330), cam_fin=(5.85, 51.05, 230),
             colores={**HOY, "NLI": "violet"},
             rios=[dict(n="Maas", c="cream", d=0.5, dur=1.2, w=5)],
             cambios=[dict(a3="NLI", c="signal", d=3.0)],
             marcas=[dict(t="Maastricht", ll=MAASTRICHT, d=4.6, c="white")],
             sellos=[dict(t="THE TAIL", xy=(470, 1180), d=6.4, ang=-6, size=96, c="gold")],
             voz="In return, the Dutch king got the east bank of the Meuse River, plus the fortress of "
                 "Maastricht. That's the tail.",
             voz_tts="In return, the Dutch king got the east bank of the Muse River, plus the fortress of "
                     "Maastricht. That's the tail."),
        dict(titulo="4.8 KM", cam=(5.83, 51.06, 30), cam_fin=(5.828, 51.056, 15), estilo="vector",
             colores=dict(HOY),
             neones=[dict(pts=ANGOSTO, c="gold", d=0.8, dur=0.8, w=8)],
             textos=[dict(t="4.8 km", t2="3 mi", ll=(5.83, 51.045), ang=-28, d=1.2, size=80)],
             moviles=[dict(e="🚶", pts=ANGOSTO, d=2.8, dur=2.6, r=56)],
             etiquetas=[dict(t="Belgium", ll=(5.785, 51.075), c="cream", d=1.4),
                        dict(t="Germany", ll=(5.87, 51.04), c="cream", d=1.8)],
             sellos=[dict(t="1 HOUR WALK", xy=(470, 1180), d=4.2, ang=-6, size=84)],
             voz="At its thinnest, it's just 4.8 kilometers wide. You could walk across it in an hour.",
             voz_tts="At its thinnest, it's just four point eight kilometers wide. You could walk across it in an hour."),
        dict(titulo="PART GERMAN?", cam=(6.6, 51.1, 650), cam_fin=(6.2, 51.0, 480),
             colores={**HOY, "DEU": "green"},
             cambios=[dict(a3="NLI", c="green", d=3.0), dict(a3="NLI", c="signal", d=6.4)],
             sellos=[dict(t="GERMAN CONFEDERATION", xy=(470, 1180), d=3.6, ang=-6, size=62),
                     dict(t="UNTIL 1866", xy=(470, 760), d=5.6, ang=6, size=80, c="gold")],
             voz="And to balance the deal, the tail also joined the German Confederation, until 1866.",
             voz_tts="And to balance the deal, the tail also joined the German Confederation, until eighteen sixty-six."),
        dict(titulo="STILL THERE", cam=(5.85, 51.2, 330), cam_fin=(5.5, 51.9, 440), pausa=0.6,
             colores=dict(HOY),
             neones=[dict(pts=r, c="gold", d=1.2, dur=1.0, w=9) for r in COLA],
             sellos=[dict(t="PAID WITH LUXEMBOURG", xy=(470, 1180), d=2.6, ang=-6, size=64)],
             voz="Today it's just Dutch. A tail, paid for with half of Luxembourg."),
    ],
)

for _e in cola["escenas"]:  # tighter cuts between lines
    _e.setdefault("pausa", 0.2)

VIDEOS = [cola]

if __name__ == "__main__":
    elegidos = [v for v in VIDEOS if len(sys.argv) < 2 or v["id"] in sys.argv[1:]]
    M.producir_todos(elegidos)
