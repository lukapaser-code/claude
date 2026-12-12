"""
Week 7 Shorts for Shapeography.  python semana7.py [id ...]
Facts checked 12/12/2026 (sources in PUBLICAR_SEMANA7.md).

"Why do Americans cross Canada to get home?": the Northwest Angle (Minnesota), the only part of the contiguous US
north of the 49th parallel. The 1783 Treaty of Paris, drawn on the Mitchell map, sent the border "due west" from the
Lake of the Woods to the Mississippi, which starts farther south; the Convention of 1818 patched it with a line due
south from the lake's northwesternmost point to the 49th parallel, and that line cut off the Angle.
Format "historia". Close-ups use the vector map (the 4096 px satellite texture is blurry under ~800 km).
"""
import sys

from shapely.geometry import Polygon, box
from shapely.ops import unary_union

import motor as M
import piloto_chile as B

NOROESTE = (-95.153, 49.384)  # most northwestern point of the Lake of the Woods (1818 / 1925 treaties)
ITASCA = (-95.21, 47.24)  # Lake Itasca, source of the Mississippi
WARROAD = (-95.314, 48.905)
ANGLE_INLET = (-95.064, 49.345)
JIMS = (-95.14, 49.33)  # Jim's Corner reporting booth (approximate, on the Angle road)
RUTA = [WARROAD, (-95.33, 48.99), (-95.60, 49.02), (-95.60, 49.25), (-95.32, 49.31), (-95.16, 49.33), ANGLE_INLET]
PARALELO_49 = [(-123.3, 49.0), (-95.153, 49.0)]
LAGO = [dict(n="Lake of the Woods", c="blue")]


def registrar():
    """XNA = the Northwest Angle: US territory north of the 49th parallel (land and its share of the lake)."""
    for paises in (B.PAISES, B.paises10()):
        if "XNA" in paises:
            continue
        rings = paises["USA"]["rings"]
        g = Polygon(max(rings, key=len)).buffer(0).intersection(box(-95.4, 49.0, -94.5, 49.6))
        lago = unary_union([Polygon(r).buffer(0) for r in M.lago("Lake of the Woods") if len(r) >= 4])
        g = g.difference(lago)  # land only: the lake is drawn on top anyway
        partes = list(getattr(g, "geoms", [g]))
        import numpy as np
        anillos = [np.array(p.exterior.coords) for p in partes if p.area > 1e-4]
        paises["XNA"] = {"rings": anillos, "name": "XNA",
                         "bbox": [(r[:, 0].min(), r[:, 1].min(), r[:, 0].max(), r[:, 1].max()) for r in anillos]}
    B.ISO2.update(XNA="us")


registrar()

APERTURA = (-95.03, 49.44, 85)  # the Angle framed under the text block
ANGULO = ["XNA"]

angle = dict(
    id="northwest_angle",
    formato="historia",  # pregunta | historia | patron | comparacion | lista (see revisar.py)
    titulo_yt="Why do Americans cross Canada to get home? 🇺🇸",
    estilo="vector",
    relleno="rayado",
    banderas=False,
    portada=dict(l1="YOU CAN ONLY DRIVE HERE", l2="FROM ANOTHER COUNTRY", cam=APERTURA, colores={"XNA": "signal"},
                 foco=ANGULO, lagos=LAGO),
    escenas=[
        # opening: the oddity in one line, dark map, only the Angle lit
        dict(pantalla=dict(l1="YOU CAN ONLY DRIVE HERE", l2="FROM ANOTHER COUNTRY"), cam=APERTURA,
             cam_fin=(-95.03, 49.43, 78), colores={"XNA": "signal"}, foco=ANGULO, lagos=LAGO,
             voz="You can only drive here from another country."),
        dict(cam=(-95.2, 49.1, 300), cam_fin=(-95.1, 49.15, 240), lagos=LAGO,
             colores={"USA": "blue", "CAN": "grey", "XNA": "signal"},
             rotulos=[dict(t="Northwest Angle", xy=(470, 1190), d=0.3, size=110)],
             curvas=[dict(ll=(-95.0, 49.25), d=1.0, desde="der")],
             etiquetas=[dict(t="Minnesota", ll=(-95.75, 48.85), c="cream", d=1.6),
                        dict(t="Canada", ll=(-95.75, 49.55), c="cream", d=2.0)],
             voz="This is the Northwest Angle: part of Minnesota, cut off by land. Why?"),
        dict(titulo="49°N", estilo="satelite", cam=(-108.0, 46.5, 3300), cam_fin=(-99.0, 48.0, 2200),
             colores={"USA": "blue", "CAN": "grey", "XNA": "signal"},
             neones=[dict(pts=PARALELO_49, c="gold", d=0.4, dur=1.6, w=8)],
             anillos=[dict(ll=(-95.0, 49.2), d=2.2, c="red")],
             sellos=[dict(t="NORTH OF THE LINE", xy=(470, 1180), d=2.8, ang=-6, size=70)],
             voz="It's the only piece of the lower 48 north of the 49th parallel.",
             voz_tts="It's the only piece of the lower forty-eight north of the forty-ninth parallel."),
        dict(titulo="1783", estilo="satelite", cam=(-84.0, 45.0, 3000), cam_fin=(-88.0, 46.0, 2600),
             colores={"USA": "blue", "CAN": "grey"},
             iconos=[dict(e="📜", ll=(-77.0, 40.5), d=0.6, c="gold", r=100)],
             sellos=[dict(t="TREATY OF PARIS", xy=(470, 760), d=1.0, ang=6, size=80, c="gold"),
                     dict(t="FLAWED MAP", xy=(470, 1180), d=3.0, ang=-6, size=84)],
             voz="Blame 1783. The peace treaty with Britain drew this border on a flawed map.",
             voz_tts="Blame seventeen eighty-three. The peace treaty with Britain drew this border on a flawed map."),
        dict(titulo="DUE WEST", estilo="satelite", cam=(-97.5, 48.6, 1300), cam_fin=(-98.5, 48.8, 1150),
             colores={"USA": "blue", "CAN": "grey"}, lagos=LAGO,
             marcas=[dict(t="Lake of the Woods", ll=NOROESTE, d=0.3, c="white")],
             lineas=[dict(pts=[NOROESTE, (-103.5, 49.384)], c="gold", d=1.4, dur=2.2, w=7, dash=[22, 14])],
             flechas=[dict(a=(-101.0, 49.384), b=(-103.6, 49.384), d=3.2, c="gold")],
             etiquetas=[dict(t="to the Mississippi?", ll=(-101.2, 49.75), c="gold", d=2.4)],
             voz="From the Lake of the Woods, go due west, until you hit the Mississippi."),
        dict(titulo="NO RIVER", estilo="satelite", cam=(-96.0, 47.4, 1000), cam_fin=(-95.6, 47.3, 880),
             colores={"USA": "blue", "CAN": "grey"}, lagos=LAGO,
             lineas=[dict(pts=[NOROESTE, (-103.5, 49.384)], c="gold", d=0.0, dur=0.01, w=7, dash=[22, 14])],
             rios=[dict(n="Mississippi", caja=(-96.0, 44.0, -90.0, 48.3), c="blue", d=0.4, dur=2.0, w=6)],
             marcas=[dict(t="Its source", ll=ITASCA, d=1.4, c="gold", caja=True)],
             sellos=[dict(t="NEVER MEETS", xy=(470, 1180), d=3.4, ang=-6, size=88)],
             voz="But the river starts way down here. Go west, and you never reach it."),
        dict(titulo="1818 FIX", cam=(-95.1, 49.1, 300), cam_fin=(-95.05, 49.18, 220), lagos=LAGO,
             colores={"USA": "blue", "CAN": "grey"},
             neones=[dict(pts=[NOROESTE, (-95.153, 49.0)], c="gold", d=1.6, dur=1.2, w=8),
                     dict(pts=[(-95.153, 49.0), (-96.6, 49.0)], c="gold", d=2.8, dur=1.0, w=8)],
             cambios=[dict(a3="XNA", c="signal", d=3.6)],
             marcas=[dict(t="Northwest corner", ll=NOROESTE, d=0.6, c="white")],
             voz="In 1818, they patched it: from the lake's northwest corner, straight south to the 49th parallel.",
             voz_tts="In eighteen eighteen, they patched it: from the lake's northwest corner, straight south "
                     "to the forty-ninth parallel."),
        dict(titulo="THE DRIVE HOME", cam=(-95.3, 49.15, 190), cam_fin=(-95.25, 49.18, 165), lagos=LAGO,
             colores={"USA": "blue", "CAN": "grey", "XNA": "signal"},
             moviles=[dict(e="🚗", pts=RUTA, d=1.6, dur=4.0, r=48)],
             etiquetas=[dict(t="Minnesota", ll=(-95.55, 48.9), c="cream", d=0.4),
                        dict(t="Manitoba, Canada", ll=(-95.75, 49.42), c="cream", d=0.8)],
             sellos=[dict(t="THROUGH CANADA", xy=(470, 1180), d=4.4, ang=-6, size=80)],
             anillos=[dict(ll=ANGLE_INLET, d=6.2, c="gold")],
             voz="That line cut off this corner. So to drive home from the rest of Minnesota, "
                 "people cross into Canada and back."),
        dict(titulo="NO GUARDS", cam=(-95.1, 49.3, 80), cam_fin=(-95.12, 49.31, 62), lagos=LAGO,
             colores={"XNA": "signal", "CAN": "grey"},
             marcas=[dict(t="Jim's Corner", ll=JIMS, d=0.4, c="gold", caja=True)],
             iconos=[dict(e="📹", ll=(-95.03, 49.27), d=1.6, c="blue", r=95)],
             sellos=[dict(t="CHECK IN BY VIDEO", xy=(470, 1180), d=2.8, ang=-6, size=70)],
             anillos=[dict(ll=JIMS, d=4.4, c="red")],
             voz="There's no guard at the border. You check in at a small booth, by video call."),
        dict(cam=(-95.1, 49.3, 160), cam_fin=APERTURA, colores={"USA": "blue", "CAN": "grey", "XNA": "signal"},
             lagos=LAGO, pausa=0.6,
             neones=[dict(pts=[NOROESTE, (-95.153, 49.0)], c="gold", d=0.3, dur=0.8, w=8)],
             sellos=[dict(t="MAP MISTAKE · 1783", xy=(470, 760), d=1.2, ang=-6, size=74, c="gold")],
             anillos=[dict(ll=(-95.0, 49.25), d=3.0, c="gold")],
             voz="A map mistake from 1783, still on every map today.",
             voz_tts="A map mistake from seventeen eighty-three, still on every map today."),
    ],
)

for _e in angle["escenas"]:  # tighter cuts between lines
    _e.setdefault("pausa", 0.2)

VIDEOS = [angle]

if __name__ == "__main__":
    elegidos = [v for v in VIDEOS if len(sys.argv) < 2 or v["id"] in sys.argv[1:]]
    M.producir_todos(elegidos)
