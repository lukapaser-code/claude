"""
Week 1 Shorts for Shapeography.  python semana1.py [id ...]
Facts checked 29/11/2026 (sources in PUBLICAR_SEMANA1.md).
v2 (07/12/2026): flags, countryball eyes and speech bubbles, after the map-channel outlier study
(investigacion/mapas_dic/). Bubbles are dramatizations of each side's position.
"""
import sys

import numpy as np

import motor as M

KALIN = "RUS@19,54,23.5,56"
RUS_MAIN = "RUS@26,40,180,82"
ESP_MAIN = "ESP@-10,35.95,5,44"


def fronteras(*pares, c="gold", d=0.6, dur=1.6, w=6):
    out = []
    for k, (a, b) in enumerate(pares):
        for pts in M.frontera_comun(a, b):
            out.append(dict(pts=pts, c=c, d=d + 0.25 * k, dur=dur, w=w))
    return out


def ancho_lat(region, lon):
    pts = np.concatenate(M.region(region))
    m = np.abs(pts[:, 0] - lon) < 0.05
    return float(pts[m][:, 1].min()), float(pts[m][:, 1].max())


RECTAS = [("EGY", "SDN"), ("EGY", "LBY"), ("LBY", "TCD"), ("NAM", "BWA"), ("MLI", "MRT"), ("DZA", "MLI"),
          ("DZA", "NER"), ("NER", "LBY"), ("MRT", "DZA")]

# ---------------------------------------------------------------- 1 Kaliningrad
kaliningrad = dict(
    id="kaliningrad",
    formato="pregunta",  # pregunta | historia | patron | comparacion | lista (see revisar.py)
    titulo_yt="Why does Russia own a piece of the EU? 🇷🇺🇪🇺",
    banderas=True,
    portada=dict(l1="RUSSIA IN", l2="THE EU?", cam=(23, 55.2, 1500), prota=[KALIN],
                 colores={"POL": "blue", "LTU": "blue", RUS_MAIN: "grey"}, caras=[dict(ll=(21.0, 54.75), s=0.7)]),
    escenas=[
        dict(titulo="RUSSIA... HERE?", cam=(25, 55.3, 2400), prota=[KALIN],
             colores={"POL": "blue", "LTU": "blue", RUS_MAIN: "grey"},
             etiquetas=[dict(t="POLAND", ll=(19.3, 52.3), big=True, c="white"),
                        dict(t="LITHUANIA", ll=(24.3, 55.4), big=True, c="white", size=46),
                        dict(t="RUSSIA", ll=(35, 57), big=True, c="white")],
             medidas=[dict(a=(22.8, 54.9), b=(28.2, 56.3), t="~370 km", d=2.2)],
             caras=[dict(ll=(20.9, 54.72), s=0.55)], dice=[dict(t="Hi! I'm Russia too.", ll=(20.9, 54.72), d=1.0, o=(-250, -260))],
             voz="This piece of land between Poland and Lithuania belongs to Russia. But the rest of Russia is hundreds of kilometers away. Why?"),
        dict(titulo="KÖNIGSBERG", cam=(21.5, 54.5, 1300), prota=[KALIN], colores={"POL": "blue", "LTU": "blue"},
             etiquetas=[dict(t="German until 1945", ll=(21.2, 55.35), c="cream", d=0.8)],
             voz="Until 1945, this was Königsberg, a German city and the capital of East Prussia.",
             voz_tts="Until nineteen forty-five, this was Koenigsberg, a German city and the capital of East Prussia."),
        dict(titulo="1945", cam=(21.5, 54.5, 1300), prota=[KALIN], colores={"POL": "blue", "LTU": "blue"},
             etiquetas=[dict(t="Potsdam Conference", ll=(21.2, 55.35), c="gold", d=0.6)],
             voz="After World War Two, the Allies at Potsdam gave its northern half to the Soviet Union.",
             voz_tts="After World War Two, the Allies at Potsdam gave its northern half to the Soviet Union."),
        dict(titulo="KALININGRAD", cam=(21.5, 54.5, 1300), prota=[KALIN], colores={"POL": "blue", "LTU": "blue"},
             etiquetas=[dict(t="Renamed in 1946", ll=(21.2, 55.35), c="gold", d=0.6)],
             voz="Its German population was expelled, and in 1946 the city was renamed Kaliningrad.",
             voz_tts="Its German population was expelled, and in nineteen forty-six the city was renamed Kaliningrad."),
        dict(titulo="ONE COUNTRY", cam=(27, 55.5, 2800), prota=[KALIN],
             colores={"LTU": "red", "LVA": "red", "EST": "red", "BLR": "red", RUS_MAIN: "red", "UKR": "red"},
             etiquetas=[dict(t="USSR", ll=(31, 56.5), big=True, c="white", size=90, d=0.8)],
             voz="Moscow made it part of Russia itself, not Soviet Lithuania. Back then, it didn't matter: it was all one country."),
        dict(titulo="1991", cam=(25, 55.3, 2400), prota=[KALIN],
             colores={"LTU": "blue", "LVA": "blue", "BLR": "grey", RUS_MAIN: "grey", "POL": "blue"},
             etiquetas=[dict(t="LITHUANIA", ll=(24.3, 55.4), big=True, c="white", size=46)],
             caras=[dict(ll=(20.9, 54.72), s=0.55, mira=(8, 0))],
             dice=[dict(t="Wait... where did everyone go?", ll=(20.9, 54.72), d=2.6, o=(0, 250))],
             voz="Then, in 1991, the Soviet Union collapsed. Lithuania became independent, and Kaliningrad was cut off.",
             voz_tts="Then, in nineteen ninety-one, the Soviet Union collapsed. Lithuania became independent, and Kaliningrad was cut off."),
        dict(titulo="BALTIC FLEET", cam=(21, 54.7, 900), prota=[KALIN], colores={"POL": "blue", "LTU": "blue"},
             pines=[dict(t="Baltiysk", ll=(19.9, 54.65), d=0.6)],
             etiquetas=[dict(t="EU + NATO", ll=(19.5, 53.8), c="blue", d=1.4), dict(t="EU + NATO", ll=(23.6, 55.3), c="blue", d=1.6)],
             voz="Today, it's home to Russia's Baltic Fleet, wedged between two members of the EU and NATO."),
        dict(titulo="FOLLOW", cam=(25, 55.3, 2600), prota=[KALIN], cta=True,
             voz="Follow for more maps that explain the world."),
    ],
)

# ---------------------------------------------------------------- 2 African borders
africa = dict(
    id="africa_borders",
    formato="patron",  # pregunta | historia | patron | comparacion | lista (see revisar.py)
    titulo_yt="Why are so many African borders straight? 🌍📏",
    banderas=True,
    estilo="satelite",
    portada=dict(l1="WHY SO", l2="STRAIGHT?", cam=(17, 8, 8600), lineas=fronteras(*RECTAS, w=7)),
    escenas=[
        dict(titulo="STRAIGHT LINES", cam=(17, 8, 8600), lineas=fronteras(*RECTAS, d=0.8),
             voz="Look at Africa's borders. So many of them are perfectly straight lines. Why?"),
        dict(titulo="1884 – 1885", cam=(17, 8, 8600), lineas=fronteras(*RECTAS, d=0, dur=0.01),
             etiquetas=[dict(t="Berlin Conference", ll=(18, 8), c="gold", d=0.8)],
             iconos=[dict(e="📏", ll=(26, 18), c="gold", d=1.4, r=110)],
             dice=[dict(t="Just use a ruler.", ll=(18, 7.2), d=2.4, o=(0, 230))],
             voz="Most were set by European powers in the 1880s and 1890s, after the Berlin Conference laid down the rules for claiming the continent.",
             voz_tts="Most were set by European powers in the eighteen eighties and nineties, after the Berlin Conference laid down the rules for claiming the continent."),
        dict(titulo="DRAWN ON MAPS", cam=(12, 20, 3600), lineas=fronteras(*RECTAS, d=0, dur=0.01),
             etiquetas=[dict(t="Sahara", ll=(8, 23), big=True, c="cream", size=60, d=0.8)],
             voz="Diplomats in Europe often drew them on maps, along lines of latitude and longitude, through deserts they had barely explored."),
        dict(titulo="22°N · 25°E", cam=(29, 25.5, 2200), prota=["EGY"], colores={"SDN": "violet", "LBY": "green"},
             lineas=fronteras(("EGY", "SDN"), ("EGY", "LBY"), d=0.6, dur=1.4, w=7),
             caras=[dict(ll=(30.5, 24.6), s=0.8, mira=(0, 8))],
             dice=[dict(t="My borders? Pure geometry.", ll=(30.5, 24.6), d=2.8, o=(-120, 260))],
             etiquetas=[dict(t="EGYPT", ll=(29.8, 26.5), big=True, c="white"),
                        dict(t="SUDAN", ll=(30, 18.5), big=True, c="white"),
                        dict(t="LIBYA", ll=(19.5, 27), big=True, c="white"),
                        dict(t="22°N", ll=(33, 21.2), c="gold", d=1.4), dict(t="25°E", ll=(23.6, 24), c="gold", d=1.8)],
             voz="Egypt's border with Sudan follows the twenty-second parallel. Its border with Libya follows the twenty-fifth meridian.",
             sub="Egypt's border with Sudan follows the 22nd parallel. Its border with Libya follows the 25th meridian."),
        dict(titulo="SPLIT PEOPLES", cam=(17, 8, 8600), lineas=fronteras(*RECTAS, d=0, dur=0.01, c="red"),
             voz="Lines like these often split peoples apart, or forced rivals into the same country."),
        dict(titulo="1964", cam=(17, 8, 8600), lineas=fronteras(*RECTAS, d=0, dur=0.01),
             etiquetas=[dict(t="OAU · Cairo", ll=(31, 30), c="gold", d=0.8)],
             dice=[dict(t="Keep them. Fewer wars.", ll=(31, 27.5), d=3.4, o=(-200, 230))],
             voz="So why not redraw them? In 1964, newly independent African states agreed to keep the borders they inherited, to avoid endless wars.",
             voz_tts="So why not redraw them? In nineteen sixty-four, newly independent African states agreed to keep the borders they inherited, to avoid endless wars."),
        dict(titulo="STILL HERE", cam=(17, 8, 8600), lineas=fronteras(*RECTAS, d=0, dur=0.01),
             voz="That's why the ruler lines are still on the map today."),
        dict(titulo="FOLLOW", cam=(17, 8, 9200), lineas=fronteras(*RECTAS, d=0, dur=0.01), cta=True,
             voz="Follow for more maps that explain the world."),
    ],
)

# ---------------------------------------------------------------- 3 The Gambia
_lat_s, _lat_n = ancho_lat("GMB", -16.3)
_rio = dict(M.eje("GMB"))
_lon10 = min(_rio, key=lambda x: abs(x + 15.0))
_y10 = _rio[_lon10]
gambia = dict(
    id="gambia",
    formato="pregunta",  # pregunta | historia | patron | comparacion | lista (see revisar.py)
    titulo_yt="Why is The Gambia so thin? 🇬🇲",
    banderas=True,
    estilo="satelite",
    portada=dict(l1="WHY SO", l2="THIN?", cam=(-15.2, 13.4, 560), prota=["GMB"], colores={"SEN": "blue"},
                 caras=[dict(ll=(-15.6, 13.45), s=0.6)]),
    escenas=[
        dict(titulo="320 × 50 KM", cam=(-15.2, 13.4, 560), prota=["GMB"], colores={"SEN": "blue"},
             medidas=[dict(a=(-16.82, 12.95), b=(-13.83, 12.95), t="~320 km", d=0.8),
                      dict(a=(-16.3, _lat_s), b=(-16.3, _lat_n), t="≤ 50 km", d=2.4)],
             etiquetas=[dict(t="SENEGAL", ll=(-13.9, 12.35), big=True, c="white")],
             carteles=[dict(t="The Gambia", ll=(-15.0, 13.45), d=0.3)],
             voz="The Gambia is about 320 kilometers long, but never more than about 50 kilometers wide. And it's almost completely surrounded by Senegal. Why?",
             voz_tts="The Gambia is about three hundred twenty kilometers long, but never more than about fifty kilometers wide. And it's almost completely surrounded by Senegal. Why?"),
        dict(titulo="A RIVER", cam=(-15.2, 13.4, 560), prota=["GMB"], colores={"SEN": "blue"},
             rio=dict(region="GMB", c="cream", d=0.5),
             etiquetas=[dict(t="Gambia River", ll=(-15.4, 13.75), c="cream", d=1.6)],
             curvas=[dict(ll=(-16.55, 13.45), d=0.4, desde="der")],
             caras=[dict(ll=(-16.0, 13.42), s=0.6)], dice=[dict(t="I'm basically a river.", ll=(-16.0, 13.42), d=2.0, o=(60, 240))],
             voz="Look closer, and you'll see the country is basically a river."),
        dict(titulo="BRITAIN vs FRANCE", cam=(-15.0, 13.6, 1100), prota=["GMB"], colores={"SEN": "violet"},
             rio=dict(region="GMB", c="cream", d=0),
             iconos=[dict(e="⚓", ll=(-14.6, 12.2), c="red", d=0.9, r=95)],
             etiquetas=[dict(t="British trade", ll=(-15.6, 13.0), c="signal", d=0.6),
                        dict(t="French colony", ll=(-14.8, 14.6), c="violet", d=1.6)],
             voz="In the 1800s, Britain controlled trade along the Gambia River, while France built a colony all around it."),
        dict(titulo="1889", cam=(-15.0, 13.45, 300), prota=["GMB"], colores={"SEN": "violet"},
             rio=dict(region="GMB", c="cream", d=0),
             medidas=[dict(a=(_lon10, _y10), b=(_lon10, _y10 + 0.09), t="10 km", d=1.0),
                      dict(a=(_lon10 + 0.7, _y10 - 0.09), b=(_lon10 + 0.7, _y10), t="10 km", d=1.8)],
             voz="In 1889, the two powers settled it: Britain kept the river, plus about ten kilometers on each bank.",
             voz_tts="In eighteen eighty-nine, the two powers settled it: Britain kept the river, plus about ten kilometers on each bank."),
        dict(titulo="NEVER CHANGED", cam=(-15.2, 13.4, 560), prota=["GMB"], colores={"SEN": "blue"},
             rio=dict(region="GMB", c="cream", d=0),
             caras=[dict(ll=(-16.0, 13.42), s=0.6, mira=(-6, 4))],
             dice=[dict(t="\"Temporary\"... since 1889.", ll=(-16.0, 13.42), d=1.6, o=(60, 240))],
             voz="The border was meant to be temporary. It has never changed."),
        dict(titulo="RIVER = COUNTRY", cam=(-15.2, 13.4, 560), prota=["GMB"], colores={"SEN": "blue"},
             rio=dict(region="GMB", c="cream", d=0),
             voz="The river came first. The country was drawn around it."),
        dict(titulo="FOLLOW", cam=(-15.2, 13.6, 900), prota=["GMB"], colores={"SEN": "blue"}, cta=True,
             voz="Follow for more maps that explain the world."),
    ],
)

# ---------------------------------------------------------------- 4 Lesotho
LSO_AP = (28.2, -28.57, 650)  # opening: Lesotho under the opening line, South Africa around it
LSO_BORDE = [list(map(tuple, r)) for r in M.B.paises10()["LSO"]["rings"] if len(r) > 50]

lesotho = dict(
    id="lesotho",
    formato="pregunta",  # pregunta | historia | patron | comparacion | lista (see revisar.py)
    titulo_yt="Why is there a country inside South Africa? 🇱🇸🇿🇦",
    banderas=True,
    estilo="satelite",
    portada=dict(l1="A COUNTRY", l2="INSIDE ANOTHER", cam=LSO_AP, prota=["LSO"], colores={"ZAF": "blue"}, foco=["LSO"]),
    escenas=[
        # opening (vidIQ, 11/12): the oddity in one line, no country name, on a dark map with only the shape lit
        dict(pantalla=dict(l1="A COUNTRY", l2="INSIDE ANOTHER"), cam=LSO_AP, cam_fin=(28.2, -28.65, 600),
             prota=["LSO"], colores={"ZAF": "blue"}, foco=["LSO"],
             voz="A whole country, trapped inside another."),
        dict(titulo="INSIDE?", cam=(25, -29.3, 2400), cam_fin=(27.0, -29.4, 1600), prota=["LSO"], colores={"ZAF": "blue"},
             etiquetas=[dict(t="SOUTH AFRICA", ll=(23.5, -31), big=True, c="white", size=56, d=0.3)],
             carteles=[dict(t="Lesotho", ll=(28.2, -29.4), d=0.6)],
             caras=[dict(ll=(28.2, -29.55), s=0.5)],
             dice=[dict(t="Yes, I'm a whole country.", ll=(28.2, -29.55), d=2.2, o=(-60, 250))],
             voz="It's Lesotho, inside South Africa. Why does it exist?",
             voz_tts="It's Lesootoo, inside South Africa. Why does it exist?"),
        dict(titulo="1 OF 3", cam=(27.5, -29.5, 1200), cam_fin=(28.0, -29.6, 900), prota=["LSO"], colores={"ZAF": "blue"},
             etiquetas=[dict(t="San Marino", ll=(27.5, -27.9), c="cream", d=1.4),
                        dict(t="Vatican City", ll=(27.5, -31.1), c="cream", d=1.8)],
             sellos=[dict(t="SURROUNDED", xy=(470, 1180), d=4.4, ang=-6, size=90)],
             voz="It's one of only three countries completely surrounded by another, along with San Marino and Vatican City."),
        dict(titulo="1,400 M", cam=(28.2, -30.1, 950), cam_fin=(28.0, -30.25, 820), prota=["LSO"], colores={"ZAF": "blue"},
             pines=[dict(t="Lowest point", ll=(27.6, -30.25), d=1.0)],
             contadores=[dict(xy=(470, 1150), de=0, a=1400, fmt="{:,.0f} m", sub="above sea level", d=2.6, dur=1.6, size=96)],
             sellos=[dict(t="HIGHEST LOW POINT", xy=(470, 1310), d=5.6, ang=-6, size=66)],
             voz="And it's high. Its lowest point is about 1,400 meters above sea level, the highest low point of any country.",
             voz_tts="And it's high. Its lowest point is about fourteen hundred meters above sea level, the highest low point of any country."),
        dict(titulo="1820s", cam=(28.0, -29.4, 520), cam_fin=(27.75, -29.35, 280), prota=["LSO"], colores={"ZAF": "blue"},
             marcas=[dict(t="Thaba Bosiu", ll=(27.67, -29.36), d=1.2, caja=True)],
             iconos=[dict(e="🛡️", ll=(28.05, -29.62), c="blue", d=2.6, r=80)],
             sellos=[dict(t="MOUNTAIN FORTRESS", xy=(470, 1180), d=5.0, ang=-6, size=74)],
             voz="In the 1820s, King Moshoeshoe the First gathered his people in these mountains, where they could defend themselves.",
             voz_tts="In the eighteen twenties, King Moshweshwe the First gathered his people in these mountains, where they could defend themselves."),
        dict(titulo="1868", cam=(27, -29.3, 1300), cam_fin=(27.4, -29.5, 1000), prota=["LSO"], colores={"ZAF": "blue"},
             flechas=[dict(a=(25.3, -28.6), b=(27.0, -29.1), c="red", d=0.6)],
             etiquetas=[dict(t="Boer settlers", ll=(25.1, -28.2), c="red", d=0.6),
                        dict(t="Basutoland", ll=(28.6, -30.6), c="gold", d=6.0)],
             iconos=[dict(e="👑", ll=(29.6, -27.9), c="gold", d=3.4)],
             sellos=[dict(t="BRITISH PROTECTION", xy=(470, 1180), d=4.6, ang=-6, size=70)],
             voz="Boer settlers took the fertile lowlands, so he asked Britain for protection. In 1868, it became the British protectorate of Basutoland.",
             voz_tts="Boer settlers took the fertile lowlands, so he asked Britain for protection. In eighteen sixty-eight, it became the British protectorate of Basutoland."),
        dict(titulo="1910", cam=(25, -29.3, 2400), cam_fin=(25.8, -29.4, 2000), prota=["LSO"], colores={"ZAF": "violet"},
             etiquetas=[dict(t="Union of South Africa", ll=(23.5, -31), c="violet", d=0.6)],
             sellos=[dict(t="KEPT SEPARATE", xy=(470, 1180), d=2.8, ang=-6, size=84)],
             voz="When South Africa was formed in 1910, Britain kept Basutoland separate.",
             voz_tts="When South Africa was formed in nineteen ten, Britain kept Basutoland separate."),
        dict(titulo="1966", cam=(27.5, -29.5, 1200), cam_fin=(28.2, -29.6, 800), prota=["LSO"], colores={"ZAF": "blue"},
             pausa=0.6,
             etiquetas=[dict(t="LESOTHO", ll=(28.2, -28.4), c="signal", d=0.6)],
             sellos=[dict(t="INDEPENDENT", xy=(470, 1180), d=2.4, ang=-6, size=90)],
             neones=[dict(pts=r, c="gold", d=5.0, dur=1.6, w=9) for r in LSO_BORDE],
             voz="And in 1966, it became independent, as Lesotho: a mountain kingdom with a border all the way around it.",
             voz_tts="And in nineteen sixty-six, it became independent, as Lesootoo: a mountain kingdom with a border all the way around it."),
    ],
)


# ---------------------------------------------------------------- 5 Ceuta & Melilla
CEUTA, MELILLA = (-5.31, 35.89), (-2.94, 35.29)
ceuta = dict(
    id="ceuta_melilla",
    formato="pregunta",  # pregunta | historia | patron | comparacion | lista (see revisar.py)
    titulo_yt="Why does Spain own two cities in Africa? 🇪🇸🇲🇦",
    banderas=True,
    estilo="satelite",
    portada=dict(l1="SPAIN IN", l2="AFRICA?", cam=(-4.3, 36.6, 1000), colores={ESP_MAIN: "blue", "MAR": "green"},
                 puntos=[CEUTA, MELILLA]),
    escenas=[
        dict(titulo="SPAIN IN AFRICA?", cam=(-4.6, 36.6, 1100), colores={ESP_MAIN: "blue", "MAR": "green"},
             anillos=[dict(ll=CEUTA, d=0.8), dict(ll=MELILLA, d=1.2)],
             caras=[dict(ll=(-5.5, 37.6), s=0.6, mira=(0, 8)), dict(ll=(-4.6, 33.2), s=0.6, mira=(0, -8))],
             etiquetas=[dict(t="SPAIN", ll=(-4.2, 38.3), big=True, c="white"),
                        dict(t="MOROCCO", ll=(-5.4, 34.2), big=True, c="white"),
                        dict(t="Ceuta", ll=(-5.9, 36.25), c="signal", d=1.0),
                        dict(t="Melilla", ll=(-2.4, 35.75), c="signal", d=1.4)],
             voz="Spain has two cities on the coast of Africa, Ceuta and Melilla, right on Morocco's border. Why?",
             voz_tts="Spain has two cities on the coast of Africa, Say-oota and Meh-lee-ya, right on Morocco's border. Why?"),
        dict(titulo="1497", cam=(-3.4, 36.2, 700), colores={ESP_MAIN: "blue", "MAR": "green"},
             puntos=[dict(ll=MELILLA, d=0)],
             flechas=[dict(a=(-4.4, 36.7), b=(-3.05, 35.4), c="gold", d=0.6)],
             etiquetas=[dict(t="Castile", ll=(-4.5, 37.1), c="gold", d=0.6)],
             voz="Melilla was taken by Castile in 1497, five years after Columbus reached the Americas.",
             voz_tts="Meh-lee-ya was taken by Castile in fourteen ninety-seven, five years after Columbus reached the Americas."),
        dict(titulo="1415", cam=(-7, 37.3, 1100), colores={"PRT": "green", ESP_MAIN: "blue", "MAR": "grey"},
             puntos=[dict(ll=CEUTA, d=0)],
             arcos=[dict(a=(-9.14, 38.72), b=(-5.31, 35.89), c="green", d=0.6)],
             etiquetas=[dict(t="Portugal", ll=(-8.6, 39.4), c="green", d=0.6)],
             iconos=[dict(e="⚔️", ll=(-6.6, 34.9), c="red", d=1.6, r=100)],
             voz="Ceuta was conquered by Portugal in 1415. But from 1580, Spain and Portugal shared the same king.",
             voz_tts="Say-oota was conquered by Portugal in fourteen fifteen. But from fifteen eighty, Spain and Portugal shared the same king."),
        dict(titulo="1668", cam=(-5.3, 36.2, 600), colores={ESP_MAIN: "blue", "MAR": "grey"},
             puntos=[dict(ll=CEUTA, d=0)],
             etiquetas=[dict(t="Stays Spanish", ll=(-5.3, 36.55), c="blue", d=0.8)],
             voz="When Portugal broke away in 1640, Ceuta stayed with Spain, and in 1668 Portugal accepted it.",
             voz_tts="When Portugal broke away in sixteen forty, Say-oota stayed with Spain, and in sixteen sixty-eight Portugal accepted it."),
        dict(titulo="1912", cam=(-5.5, 33, 1500), colores={"MAR": "violet", ESP_MAIN: "blue"},
             puntos=[dict(ll=CEUTA, d=0), dict(ll=MELILLA, d=0)],
             etiquetas=[dict(t="Spanish & French protectorates", ll=(-6, 32), c="violet", d=0.8)],
             voz="Both were Spanish for centuries before Spain and France split Morocco into protectorates in 1912.",
             voz_tts="Both were Spanish for centuries before Spain and France split Morocco into protectorates in nineteen twelve."),
        dict(titulo="1956", cam=(-5.5, 33, 1500), colores={"MAR": "green", ESP_MAIN: "blue"},
             puntos=[dict(ll=CEUTA, d=0), dict(ll=MELILLA, d=0)],
             etiquetas=[dict(t="MOROCCO", ll=(-6, 32.4), big=True, c="white"), dict(t="Still claims them", ll=(-6, 31.2), c="green", d=1.6)],
             caras=[dict(ll=(-3.6, 33.6), s=0.8, mira=(-6, -8))],
             dice=[dict(t="We still want them back.", ll=(-3.6, 33.6), d=2.6, o=(-80, -230))],
             voz="When Morocco became independent in 1956, the two cities stayed Spanish. Morocco still claims them.",
             voz_tts="When Morocco became independent in nineteen fifty-six, the two cities stayed Spanish. Morocco still claims them."),
        dict(titulo="EU IN AFRICA", cam=(-4.2, 35.7, 700), colores={ESP_MAIN: "blue", "MAR": "green"},
             puntos=[dict(ll=CEUTA, d=0), dict(ll=MELILLA, d=0)],
             etiquetas=[dict(t="EU land border", ll=(-5.6, 35.45), c="blue", d=0.8), dict(t="EU land border", ll=(-2.6, 34.9), c="blue", d=1.2)],
             voz="Today, they're the European Union's only land borders in Africa."),
        dict(titulo="FOLLOW", cam=(-4.6, 36.6, 1200), colores={ESP_MAIN: "blue", "MAR": "green"}, cta=True,
             puntos=[dict(ll=CEUTA, d=0), dict(ll=MELILLA, d=0)],
             voz="Follow for more maps that explain the world."),
    ],
)

VIDEOS = [kaliningrad, africa, gambia, lesotho, ceuta]

if __name__ == "__main__":
    elegidos = [v for v in VIDEOS if len(sys.argv) < 2 or v["id"] in sys.argv[1:]]
    M.producir_todos(elegidos)
