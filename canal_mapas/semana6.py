"""
Week 6 Shorts for Shapeography.  python semana6.py [id ...]
Facts checked 11/12/2026 (sources in PUBLICAR_SEMANA6.md).

"Scandinavia vs Nordic: what's the difference?": in the strict sense Scandinavia is Norway, Sweden and Denmark;
the Nordic countries add Finland and Iceland (plus Greenland, the Faroe Islands and Aland).
Format "comparacion". First Short built with the infographic kit (studied on GeoGlobeTales, 11/12/2026):
hatched fills, 3D region names, split screen, true-size board.
"""
import sys

import motor as M

NOR = "NOR@4,57,32,72"  # mainland Norway (no Svalbard / Jan Mayen)
ESC = [NOR, "SWE", "DNK"]
NORDIC = ESC + ["FIN", "ISL"]
HELSINKI, TALLINN, BUDAPEST = M.ciudad("Helsinki"), M.ciudad("Tallinn"), M.ciudad("Budapest")
BERGEN, REYKJAVIK = M.ciudad("Bergen"), M.ciudad("Reykjavik")
COPENHAGUE = (12.57, 55.68)

APERTURA = (4.5, 66.0, 3600)  # the five countries framed under the text block
TODOS = (5.0, 63.0, 3900)

escandinavia = dict(
    id="nordic",
    formato="comparacion",  # pregunta | historia | patron | comparacion | lista (see revisar.py)
    titulo_yt="Scandinavia vs Nordic: what's the difference?",
    estilo="satelite",
    relleno="rayado",
    banderas=False,
    portada=dict(l1="TWO OF THESE", l2="AREN'T SCANDINAVIAN", cam=APERTURA,
                 colores={k: "signal" for k in NORDIC}, foco=NORDIC),
    escenas=[
        # opening: the oddity in one line, dark map, only the five lit
        dict(pantalla=dict(l1="TWO OF THESE", l2="AREN'T SCANDINAVIAN"), cam=APERTURA, cam_fin=(5.0, 65.6, 3400),
             colores={k: "signal" for k in NORDIC}, foco=NORDIC,
             voz="Two of these countries aren't Scandinavian."),
        dict(cam=TODOS, cam_fin=(6.0, 62.5, 3500), colores={k: "gold" for k in NORDIC},
             rotulos=[dict(t="WHICH TWO?", xy=(470, 640), d=0.2, size=150, signo="?", sc="signal")],
             voz="Which two? Most people guess wrong."),
        dict(cam=(13.0, 62.0, 2900), cam_fin=(14.0, 61.5, 2500), colores={k: "green" for k in NORDIC},
             cambios=[dict(a3="FIN", c="grey", d=1.6), dict(a3="ISL", c="grey", d=2.2)],
             rotulos=[dict(t="Scandinavia", ll=(13.5, 61.5), d=2.6, size=140, t2="3 COUNTRIES")],
             voz="Scandinavia is just three countries: Norway, Sweden and Denmark."),
        dict(titulo="THE ODD ONE", cam=(13.0, 58.5, 1500), cam_fin=(11.5, 57.0, 1100),
             colores={NOR: "green", "SWE": "green", "DNK": "red"},
             curvas=[dict(ll=(9.3, 56.2), d=1.2, desde="der")],
             sellos=[dict(t="NOT ON THE PENINSULA", xy=(470, 1180), d=2.4, ang=-6, size=64)],
             voz="And the weird part? Denmark isn't even on the Scandinavian Peninsula."),
        dict(titulo="ONE LANGUAGE FAMILY", cam=(12.5, 61.0, 2300), cam_fin=(13.0, 60.0, 1900),
             colores={k: "green" for k in ESC},
             dice=[dict(t="Hei!", ll=(9.0, 61.5), d=1.0, o=(-40, -150)),
                   dict(t="Hej!", ll=(15.5, 62.5), d=1.6, o=(60, -170)),
                   dict(t="Hej!", ll=(9.4, 56.0), d=2.2, o=(-30, -150))],
             voz="What ties them is language. Danes, Norwegians and Swedes can often understand each other."),
        dict(cam=(23.0, 57.5, 2500), cam_fin=(22.5, 56.0, 2700), colores={"FIN": "signal", "EST": "violet",
                                                                        "HUN": "violet"},
             rotulos=[dict(t="Finland", ll=(26.0, 63.5), d=0.2, size=130, signo="?", sc="gold")],
             arcos=[dict(a=HELSINKI, b=TALLINN, d=2.2, c="gold"), dict(a=HELSINKI, b=BUDAPEST, d=2.8, c="gold")],
             etiquetas=[dict(t="Estonian", ll=(25.5, 58.7), c="gold", d=2.4),
                        dict(t="Hungarian", ll=(19.5, 48.3), c="gold", d=3.0)],
             voz="Finland is different. Finnish isn't related at all. Its cousins are Estonian and Hungarian."),
        dict(titulo="SWEDISH RULE", cam=(21.0, 62.5, 1900), cam_fin=(23.0, 63.0, 1650),
             colores={"SWE": "blue", "FIN": "signal"},
             cambios=[dict(a3="FIN", c="blue", d=0.4), dict(a3="FIN", c="signal", d=3.0)],
             contadores=[dict(xy=(330, 1150), de=0, a=600, fmt="~{:,.0f} years", d=0.5, dur=1.8, size=96)],
             sellos=[dict(t="UNTIL 1809", xy=(470, 760), d=2.8, ang=6, size=84, c="gold")],
             voz="Even after about six hundred years under Swedish rule.",
             voz_tts="Even after about six hundred years under Swedish rule."),
        dict(cam=(-8.0, 63.0, 2600), cam_fin=(-9.0, 63.3, 2350), colores={"ISL": "signal", NOR: "green"},
             rotulos=[dict(t="Iceland", ll=(-18.0, 62.4), d=0.2, size=120)],
             moviles=[dict(e="⛵", pts=[BERGEN, (-2.0, 62.0), (-12.0, 63.4), REYKJAVIK], d=0.9, dur=2.8, r=62)],
             marcas=[dict(t="Reykjavík", ll=REYKJAVIK, d=3.4, c="gold")],
             sellos=[dict(t="ALONE IN THE ATLANTIC", xy=(470, 1180), d=4.6, ang=-6, size=60)],
             voz="Iceland was settled from Norway, and speaks a cousin of Norwegian. "
                 "But it sits alone, far out in the Atlantic."),
        dict(cam=TODOS, colores={}, apilados=True,
             paneles=[dict(cam=(13.0, 61.5, 2700), colores={k: "green" for k in ESC}, t="Scandinavia", d=0.15,
                           size=120),
                      dict(cam=(6.0, 63.0, 3400), colores={k: "gold" for k in NORDIC}, t="Nordic", d=1.1,
                           size=140)],
             voz="So the word for all five is Nordic."),
        dict(cam=TODOS, colores={},
             tablero=dict(ancho_km=9500, piezas=[
                 dict(key="GRL", xy=(660, 590), n=1, t="Greenland", t2="2.17M km²", d=0.6, size=72),
                 dict(key="SWE", xy=(690, 905), n=2, t="Sweden", t2="450k km²", d=2.0, size=62),
                 dict(key=NOR, xy=(690, 1115), n=3, t="Norway", t2="324k km²", d=2.5, size=62),
                 dict(key="DNK", xy=(690, 1290), n=4, t="Denmark", t2="43k km²", d=3.0, size=62)]),
             sellos=[dict(t="OVER TWICE AS BIG", xy=(330, 765), d=4.4, ang=-6, size=52, c="gold")],
             voz="And Nordic brings a giant: Greenland, part of the Danish kingdom, "
                 "more than twice the size of Scandinavia."),
        dict(cam=(6.0, 63.0, 3500), cam_fin=APERTURA[:2] + (4100,), colores={k: "gold" for k in NORDIC},
             sellos=[dict(t="NORDIC", ll=(26.0, 63.0), d=0.9, ang=-8, size=80, c="gold"),
                     dict(t="NORDIC", ll=(-18.5, 65.0), d=1.5, ang=6, size=80, c="gold"),
                     dict(t="NOT SCANDINAVIAN", xy=(470, 1180), d=2.4, ang=-5, size=66)],
             pausa=0.6,
             voz="Finland and Iceland: Nordic, yes. Scandinavian, no."),
    ],
)

for _e in escandinavia["escenas"]:  # tighter cuts between lines
    _e.setdefault("pausa", 0.2)

VIDEOS = [escandinavia]

if __name__ == "__main__":
    elegidos = [v for v in VIDEOS if len(sys.argv) < 2 or v["id"] in sys.argv[1:]]
    M.producir_todos(elegidos)
