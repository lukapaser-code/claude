"""
Week 4 Shorts for Shapeography.  python semana4.py [id ...]
Facts checked 10/12/2026 (sources in PUBLICAR_SEMANA4.md).

"China's lost land": Outer Manchuria, taken by Russia in 1858-1860 (Treaty of Aigun, Convention of Peking).
Format "historia" (a story with dates and characters), after the "lista" of no_coast.
Pacing from the vidIQ study: something new on screen every 2-3.5 s (stamps, a counter, moving boats, recolors).
"""
import sys

import numpy as np

import manchuria
import motor as M

COSTA_1860 = (130.6, 42.25, 141.6, 53.3)
M.costa("RUS", COSTA_1860)  # before the aliases exist (they share Russia's outline and would hide the coast)
manchuria.registrar()  # XMN = north of the Amur (1858), XMS = east of the Ussuri (1860), XMA = both

BEIJING = M.ciudad("Beijing")
VLADIVOSTOK = M.ciudad("Vladivostok")
KHABAROVSK = M.ciudad("Khabarovsk")
AIGUN = (127.45, 50.25)  # Aihui, near Heihe
_tumen = M.rio("Tumen")[0]
TUMEN_FINAL = _tumen[181:]  # last stretch, from the China-Russia-North Korea tripoint to the sea (NE 10m)


def _amur_abajo():
    """The Amur from where it starts (Shilka + Argun) down to Khabarovsk, thinned out for the boat path."""
    segs = {round(s[0][0], 1): s for s in M.rio("Amur")}
    tramo = list(reversed(segs[127.6])) + list(reversed(segs[136.8]))
    k = int(np.argmin([np.hypot(x - KHABAROVSK[0], y - KHABAROVSK[1]) for x, y in tramo]))
    tramo = tramo[:k + 1]
    return tramo[::25] + [tramo[-1]]


AMUR = _amur_abajo()
FRONTERA = M.frontera_comun("XMA", "CHN")  # the 1860 line: Amur + Ussuri, from the data
PUERTO = [(132.6, 42.2), (132.1, 42.75), (131.88, 43.08)]  # ship coming into the Golden Horn Bay

BASE = {"CHN": "red", "RUS": "blue", "MNG": "grey", "PRK": "grey", "KOR": "grey", "JPN": "grey"}

manchuria_v = dict(
    id="lost_land",
    formato="historia",  # pregunta | historia | patron | comparacion | lista (see revisar.py)
    titulo_yt="China lost THIS to Russia… and never got it back",
    estilo="satelite",
    relleno="solido",
    banderas=False,
    portada=dict(l1="CHINA'S", l2="LOST LAND", cam=(129.5, 47.5, 2700), colores={**BASE, "XMA": "red"},
                 neones=[dict(pts=AMUR, c="gold", w=8)]),
    escenas=[
        dict(titulo="CHINA'S LOST LAND", cam=(124.0, 44.5, 4300), cam_fin=(130.0, 48.0, 2700),
             colores={**BASE, "XMA": "red"},
             contadores=[dict(xy=(470, 1180), de=0, a=1000000, fmt="~{:,.0f}", sub="km² (386,000 mi²)",
                              d=1.9, dur=1.6, size=96)],
             cambios=[dict(a3="XMA", c="blue", d=4.4)],
             sellos=[dict(t="RUSSIAN SINCE 1860", xy=(470, 760), d=4.9, ang=-6, size=76)],
             voz="China once owned all of this. Almost a million square kilometers. And Russia still has it."),
        dict(titulo="1858", cam=(128.5, 51.5, 2300), cam_fin=(129.5, 50.6, 1500),
             colores={**BASE, "XMA": "red"},
             rios=[dict(n="Amur", c="gold", d=0.3, dur=1.4, w=6)],
             etiquetas=[dict(t="Amur River", ll=(131.8, 48.75), c="cream", d=1.6)],
             moviles=[dict(e="🚢", pts=AMUR, d=3.4, dur=3.2, r=56)],
             marcas=[dict(t="Aigun", ll=AIGUN, d=6.2, c="white")],
             cambios=[dict(a3="XMN", c="blue", d=8.0)],
             sellos=[dict(t="TREATY OF AIGUN", xy=(450, 1200), d=8.6, ang=-6, size=66)],
             voz="In 1858, China was at war with Britain and France. Russia sent soldiers down the Amur River, "
                 "and China signed away everything north of it.",
             voz_tts="In eighteen fifty-eight, China was at war with Britain and France. Russia sent soldiers "
                     "down the Ah-moor River, and China signed away everything north of it."),
        dict(titulo="1860", cam=(124.5, 43.0, 2500), cam_fin=(130.5, 45.0, 1500),
             colores={**BASE, "XMN": "blue", "XMS": "red"},
             marcas=[dict(t="Beijing", ll=BEIJING, d=0.3, c="white")],
             iconos=[dict(e="🔥", ll=(BEIJING[0] + 1.4, BEIJING[1] + 1.2), c="red", d=1.4, r=70)],
             sellos=[dict(t="SUMMER PALACE BURNED", xy=(470, 1240), d=3.0, ang=-6, size=64)],
             arcos=[dict(a=BEIJING, b=VLADIVOSTOK, d=5.6, c="gold")],
             cambios=[dict(a3="XMS", c="blue", d=7.6)],
             costas=[dict(a3="RUS", caja=COSTA_1860, c="gold", d=8.0, w=10)],
             voz="In 1860, British and French troops burned the Emperor's Summer Palace. A Russian envoy offered "
                 "to help China, and his price was the coast.",
             voz_tts="In eighteen sixty, British and French troops burned the Emperor's Summer Palace. A Russian "
                     "envoy offered to help China, and his price was the coast."),
        dict(titulo="A NEW PORT", cam=(132.3, 43.6, 700), cam_fin=(131.95, 43.1, 260),
             colores={**BASE, "XMS": "blue"},
             moviles=[dict(e="🚢", pts=PUERTO, d=0.4, dur=2.6, r=60)],
             carteles=[dict(t="VLADIVOSTOK", ll=VLADIVOSTOK, d=2.2)],
             sellos=[dict(t="RULE THE EAST", xy=(470, 1180), d=5.0, ang=-6, size=84)],
             voz="That year, Russia built a port at the tip and called it Vladivostok. The name means: rule the East."),
        dict(titulo="CUT OFF", cam=(130.4, 42.75, 230), cam_fin=(130.6, 42.5, 130), estilo="vector",
             colores={"CHN": "red", "RUS": "blue", "PRK": "grey"},
             rios=[dict(n="Tumen", c="cream", d=0.2, dur=1.0, w=5)],
             etiquetas=[dict(t="North Korea", ll=(130.2, 42.3), c="cream", d=1.2),
                        dict(t="Sea of Japan", ll=(130.85, 42.35), c="cream", d=2.0)],
             neones=[dict(pts=TUMEN_FINAL, c="gold", d=3.6, dur=1.2, w=7)],
             sellos=[dict(t="NO SEA", xy=(470, 1180), d=5.4, ang=-6, size=96)],
             mastiles=[dict(a3="CHN", ll=(130.35, 42.68), d=0.6, h=190)],
             voz="China lost its whole coast on this sea. Today its border stops just short of the water, "
                 "on the Tumen River."),
        dict(titulo="NEW MAPS", cam=(129.0, 46.5, 3000), cam_fin=(131.0, 47.5, 2400),
             colores={**BASE, "XMA": "blue"},
             mastiles=[dict(a3="RUS", ll=(139.5, 49.5), d=0.4, h=200)],
             sellos=[dict(t="BORDER SETTLED 2008", xy=(470, 800), d=1.6, ang=-6, size=70),
                     dict(t="NEW MAPS 2023", xy=(470, 1180), d=4.2, ang=6, size=80, c="gold")],
             anillos=[dict(ll=VLADIVOSTOK, d=6.2, c="red")],
             carteles=[dict(t="HAISHENWAI", ll=VLADIVOSTOK, d=8.4)],
             voz="In 2008, China and Russia settled the last piece of their border. But since 2023, "
                 "China's official maps print Vladivostok's old Chinese name: Haishenwai.",
             voz_tts="In two thousand eight, China and Russia settled the last piece of their border. But since "
                     "twenty twenty-three, China's official maps print Vladivostok's old Chinese name: High-shen-why."),
        dict(titulo="TODAY", cam=(129.0, 46.5, 3000), cam_fin=(124.0, 44.5, 4300), pausa=0.7,
             colores={**BASE, "XMA": "blue"},
             lineas=[dict(pts=ln, c="gold", d=1.3, dur=0.8, w=8, dash=[22, 14]) for ln in FRONTERA if len(ln) > 5],
             sellos=[dict(t="RUSSIA HOLDS IT", xy=(470, 760), d=0.2, ang=-6, size=80, c="blue"),
                     dict(t="CHINA REMEMBERS", xy=(470, 1180), d=1.5, ang=6, size=80)],
             voz="Russia holds it. China remembers it."),
    ],
)

for _e in manchuria_v["escenas"]:  # tighter cuts between lines
    _e.setdefault("pausa", 0.2)

VIDEOS = [manchuria_v]

if __name__ == "__main__":
    elegidos = [v for v in VIDEOS if len(sys.argv) < 2 or v["id"] in sys.argv[1:]]
    M.producir_todos(elegidos)
