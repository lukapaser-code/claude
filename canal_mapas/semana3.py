"""
Week 3 Shorts for Shapeography.  python semana3.py [id ...]
Facts checked 09/12/2026 (sources in PUBLICAR_SEMANA3.md).

Style taken from what works in the niche (WorldJike, Que Tiene): flat strong country colors over the terrain,
white glowing outlines, the coastline lit up as a neon strip, big km / mi numbers along the coast,
and each country's flag on a pole. No 'Follow' outro: the last line loops back into the first.
"""
import sys

import motor as M

# Coastline stretches (lon0, lat0, lon1, lat1) when the data also has river banks or islands
COD_COSTA = (11.9, -6.1, 12.34, -5.7)
NEUM = (17.59, 42.93)
PUENTE = [(17.546, 42.943), (17.524, 42.921)]  # Peljesac Bridge, Komarna -> Brijesta

APERTURA = (18.0, 44.58, 480)  # Bosnia under the opening line, clear of the side buttons

costas = dict(
    id="no_coast",
    formato="lista",  # pregunta | historia | patron | comparacion | lista (see revisar.py)
    titulo_yt="Countries that BARELY touch the sea 🌊",
    estilo="satelite",
    relleno="solido",
    banderas=False,
    portada=dict(l1="ONE COUNTRY", l2="20 KM OF SEA", cam=APERTURA, colores={"BIH": "green"}, foco=["BIH"],
                 costas=[dict(a3="BIH", c="gold", w=14)]),
    escenas=[
        # opening (vidIQ, 11/12): the oddity in one line, no country name, on a dark map with only the shape lit
        dict(pantalla=dict(l1="ONE COUNTRY", l2="20 KM OF SEA"), cam=APERTURA, cam_fin=(18.0, 44.5, 450),
             colores={"BIH": "green"}, foco=["BIH"],
             costas=[dict(a3="BIH", c="gold", d=0.0, dur=0.01, w=14)],
             voz="One country, twenty kilometers of sea."),
        dict(titulo="ALMOST NO SEA", cam=(17.7, 43.55, 520), cam_fin=(17.6, 42.98, 75), estilo="vector",
             colores={"BIH": "green", "HRV": "red"},
             costas=[dict(a3="BIH", c="gold", d=0.2, w=12)],
             textos=[dict(t="20 km", t2="12 mi", ll=(17.5, 42.87), ang=-8, d=2.4)],
             voz="Five countries barely touch the sea."),
        dict(titulo="#5 IRAQ", cam=(44.3, 33.0, 1500), cam_fin=(47.6, 30.3, 520),
             colores={"IRQ": "green", "KWT": "red", "IRN": "grey", "SAU": "grey"},
             mastiles=[dict(a3="IRQ", ll=(47.0, 30.9), d=0.3)],
             costas=[dict(a3="IRQ", c="gold", d=1.4)],
             textos=[dict(t="58 km", t2="36 mi", ll=(48.6, 29.55), ang=0, d=2.4, size=80)],
             sellos=[dict(t="KUWAIT KEPT IT", xy=(470, 1180), d=5.0, ang=-6, size=80)],
             voz="Number five: Iraq, fifty-eight kilometers. Britain drew its borders in the 1920s, "
                 "and Kuwait kept the coast.",
             voz_tts="Number five: Iraq, fifty-eight kilometers. Britain drew its borders in the nineteen "
                     "twenties, and Kuwait kept the coast."),
        dict(titulo="#4 SLOVENIA", cam=(14.8, 46.05, 420), cam_fin=(13.75, 45.6, 190),
             colores={"SVN": "violet", "HRV": "red", "ITA": "grey"},
             mastiles=[dict(a3="SVN", ll=(14.1, 45.8), d=0.3, h=200)],
             costas=[dict(a3="SVN", c="gold", d=1.2)],
             textos=[dict(t="47 km", t2="29 mi", ll=(13.25, 45.27), ang=-20, d=2.0, size=80)],
             neones=[dict(pts=[(13.6, 45.53), (13.42, 45.5), (13.15, 45.55)], c="white", d=3.6, dur=1.0, w=7)],
             sellos=[dict(t="CROATIA: NO", xy=(470, 1180), d=5.6, ang=-6, size=84)],
             voz="Number four: Slovenia, forty-seven kilometers. A 2017 ruling gave it a path "
                 "to open sea. Croatia rejects it.",
             voz_tts="Number four: Slovenia, forty-seven kilometers. A twenty seventeen ruling gave it a path "
                     "to open sea. Croatia rejects it."),
        dict(titulo="#3 DR CONGO", cam=(22.5, -3.0, 3600), cam_fin=(12.9, -5.9, 520),
             colores={"COD": "blue", "AGO": "red", "COG": "grey"},
             mastiles=[dict(a3="COD", ll=(13.6, -5.2), d=0.3, h=200)],
             costas=[dict(a3="COD", caja=COD_COSTA, c="gold", d=1.6, w=12)],
             textos=[dict(t="37 km", t2="23 mi", ll=(12.05, -6.45), ang=0, d=4.0, size=80)],
             contadores=[dict(xy=(580, 1190), de=0, a=2345409, sub="km² of land", d=1.4, dur=1.8, size=96)],
             sellos=[dict(t="1885", xy=(700, 900), d=6.6, ang=-8, size=90)],
             voz="Number three: DR Congo. Africa's second-largest country, and just thirty-seven kilometers, "
                 "won in 1885 at the Congo River's mouth.",
             voz_tts="Number three: D R Congo. Africa's second-largest country, and just thirty-seven kilometers, "
                     "won in eighteen eighty-five at the Congo River's mouth."),
        dict(titulo="#2 JORDAN", cam=(36.6, 31.0, 750), cam_fin=(35.1, 29.5, 260),
             colores={"JOR": "red", "SAU": "green", "ISR": "grey", "EGY": "grey"},
             mastiles=[dict(a3="JOR", ll=(35.5, 29.75), d=0.3, h=190)],
             costas=[dict(a3="JOR", c="gold", d=1.2)],
             textos=[dict(t="26 km", t2="16 mi", ll=(34.45, 29.25), ang=0, d=2.0, size=80)],
             moviles=[dict(e="🚢", pts=[(34.62, 28.1), (34.75, 28.65), (34.88, 29.15)], d=3.6, dur=2.6, r=60)],
             sellos=[dict(t="LAND SWAP", xy=(470, 720), d=5.4, ang=-6, size=84)],
             voz="Number two: Jordan, twenty-six kilometers. In 1965, it swapped desert with Saudi Arabia "
                 "to stretch its coast at Aqaba.",
             voz_tts="Number two: Jordan, twenty-six kilometers. In nineteen sixty-five, it swapped desert with "
                     "Saudi Arabia to stretch its coast at Aqaba."),
        dict(titulo="#1 BOSNIA", cam=(17.9, 43.9, 600), cam_fin=(17.62, 43.0, 150),
             colores={"BIH": "green", "HRV": "red"},
             mastiles=[dict(a3="BIH", ll=(17.8, 43.12), d=0.3, h=190)],
             costas=[dict(a3="BIH", c="gold", d=1.4, w=12)],
             textos=[dict(t="20 km", t2="12 mi", ll=(17.33, 42.8), ang=-8, d=2.2, size=80)],
             etiquetas=[dict(t="Ragusa (Dubrovnik)", ll=(18.15, 42.55), c="cream", d=4.4)],
             sellos=[dict(t="BUFFER ZONE", xy=(470, 720), d=6.0, ang=-6, size=84)],
             voz="Number one: Bosnia, twenty kilometers at Neum. In 1699, Ragusa gave this strip "
                 "to the Ottomans, as a buffer against Venice.",
             voz_tts="Number one: Bosnia, twenty kilometers at Ne-oom. In sixteen ninety-nine, Ragusa gave this "
                     "strip to the Ottomans, as a buffer against Venice."),
        dict(titulo="THE BRIDGE", cam=(17.58, 42.95, 90), colores={"BIH": "green", "HRV": "red"},
             estilo="vector",
             costas=[dict(a3="BIH", c="gold", d=0.0, dur=0.01, w=12)],
             neones=[dict(pts=PUENTE, c="white", d=1.4, dur=1.0, w=9)],
             etiquetas=[dict(t="Pelješac Bridge, 2022", ll=(17.45, 42.87), c="cream", d=2.2)],
             sellos=[dict(t="DETOUR", xy=(470, 1180), d=4.4, ang=-6, size=90)],
             carteles=[dict(t="NEUM", ll=NEUM, d=0.5)],
             voz="It cuts Croatia in two. So in 2022, Croatia built a bridge, just to go around it.",
             voz_tts="It cuts Croatia in two. So in twenty twenty-two, Croatia built a bridge, just to go around it."),
    ],
)

for _e in costas["escenas"]:  # tighter cuts between lines
    _e.setdefault("pausa", 0.2)

VIDEOS = [costas]

if __name__ == "__main__":
    elegidos = [v for v in VIDEOS if len(sys.argv) < 2 or v["id"] in sys.argv[1:]]
    M.producir_todos(elegidos)
