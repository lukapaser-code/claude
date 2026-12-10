"""
First long-form video for Shapeography (16:9, ~6.5 min): "8 Places Cut Off From Their Own Country".
python largo1.py   (SOLO_FRAMES=... for check frames). Facts checked 08/12/2026, sources in PUBLICAR_LARGO1.md.
Format chosen after investigacion/mapas_largos/INFORME.md: list videos win at 5-9 min.
"""
import os
import sys

os.environ.setdefault("FORMATO", "horizontal")  # must be set before importing the engine

import motor as M  # noqa: E402

# ---------------------------------------------------------------- places (region keys from Natural Earth 10m)
PR = "USA@-123.1,48.95,-122.99,49.01"          # Point Roberts
LLIVIA = "ESP@1.9,42.43,2.05,42.5"
ESP_MAIN = "ESP@-10,35.95,5,44"
KALIN = "RUS@19,54,23.5,56"
RUS_MAIN = "RUS@26,40,180,82"
CABINDA = "AGO@11.5,-6.1,13.2,-4.3"
AGO_MAIN = "AGO@10,-20,25,-6.2"
NAKH = "AZE@44.7,38.8,46.7,39.8"
AZE_MAIN = "AZE@46.5,38,51,42"
MADHA = "OMN@56.2,25.2,56.4,25.4"
MUSANDAM = "OMN@55.9,25.6,56.6,26.5"
OMN_MAIN = "OMN@52,16,60,25"

P_PR, BLAINE = (-123.06, 48.985), (-122.75, 49.0)
P_ANGLE = (-95.08, 49.33)
P_LLIVIA = (1.98, 42.465)
P_BUSINGEN = (8.69, 47.697)
P_KALIN = (20.5, 54.7)
P_CABINDA = (12.4, -5.0)
P_NAKH = (45.4, 39.2)
P_MADHA, P_NAHWA = (56.30, 25.29), (56.274, 25.265)
OCHO = [P_PR, P_ANGLE, P_LLIVIA, P_BUSINGEN, P_KALIN, P_CABINDA, P_NAKH, P_MADHA]
MUNDO = (20, 25, 36000)

video = dict(
    id="cut_off",
    formato="lista",  # pregunta | historia | patron | comparacion | lista (see revisar.py)
    titulo_yt="8 Places Cut Off From Their Own Country",
    banderas=True,
    estilo="satelite",
    portada=dict(l1="8 PLACES", l2="CUT OFF", cam=(21, 54.8, 1100), prota=[KALIN],
                 colores={"POL": "green", "LTU": "blue", RUS_MAIN: "violet"}),
    escenas=[
        # ------------------------------------------------ intro
        dict(titulo="CUT OFF", cam=(22, 55, 1500), prota=[KALIN], colores={"POL": "green", "LTU": "blue", RUS_MAIN: "violet"},
             caras=[dict(ll=(21.2, 54.75), s=0.7)],
             voz="Imagine living in your own country, but to drive to the rest of it, you have to cross a foreign border. For about two million people, that's everyday life. Some of these places are tiny towns. One is a region with almost a million people."),
        dict(titulo="8 PLACES", cam=MUNDO, puntos=[dict(ll=p, d=0.4 + 0.25 * k) for k, p in enumerate(OCHO)],
             voz="Here are eight places cut off from their own country, and the strange reasons they ended up that way. We'll go from a US town where kids commute to school through Canada, to a Spanish town saved by a single word. And number one is a border inside a border inside a border."),
        # ------------------------------------------------ 8 Point Roberts
        dict(titulo="#8 POINT ROBERTS", cam=(-123.0, 49.05, 130), prota=[PR], colores={"CAN": "blue"},
             lineas=[dict(pts=[(-123.35, 49.0), (-122.6, 49.0)], c="gold", d=1.4, dur=1.6, w=5, dash=[18, 12])],
             etiquetas=[dict(t="49th parallel", ll=(-122.75, 48.96), c="gold", d=2.4),
                        dict(t="CANADA", ll=(-122.8, 49.1), big=True, c="white", d=0.6)],
             carteles=[dict(t="Point Roberts, USA", ll=(-123.06, 48.98), d=0.3)],
             voz="Number eight: Point Roberts, Washington. In 1846, Britain and the United States agreed to split this region along the 49th parallel. Nobody worried about the tip of a small peninsula hanging just below the line."),
        dict(titulo="SCHOOL VIA CANADA", banderas=False, cam=(-122.92, 49.02, 70), estilo="vector", prota=[PR], colores={"CAN": "blue"},
             lineas=[dict(pts=[(-123.06, 48.99), (-123.06, 49.03), (-122.95, 49.06), (-122.8, 49.04), (-122.75, 49.0)],
                          c="gold", d=1.6, dur=2.5, w=7)],
             iconos=[dict(e="🚌", ll=(-122.9, 49.075), c="gold", d=1.4, r=70)],
             marcas=[dict(t="Blaine, USA", ll=BLAINE, d=3.6, c="white")],
             caras=[dict(ll=(-123.06, 48.982), s=0.5)],
             dice=[dict(t="Hi Canada, just going to school!", ll=(-123.06, 48.982), d=4.2, o=(-20, -200))],
             voz="About a thousand people live here, on a piece of the US you can only reach by land through Canada. After the early grades, kids ride a bus through Canada, crossing the border twice, just to get to school."),
        dict(titulo="STRANDED", cam=(-123.0, 49.05, 160), prota=[PR], colores={"CAN": "blue"},
             iconos=[dict(e="🚧", ll=(-123.06, 49.03), c="red", d=0.6, r=70)],
             voz="When the border closed during the pandemic, the town was almost completely isolated for more than a year."),
        # ------------------------------------------------ 7 Northwest Angle
        dict(titulo="#7 NORTHWEST ANGLE", banderas=False, cam=(-94.9, 48.9, 700), prota=["USA"], colores={"CAN": "blue"},
             lagos=[dict(n="Lake of the Woods", c="blue")],
             anillos=[dict(ll=P_ANGLE, d=1.2, c="gold")],
             carteles=[dict(t="Northwest Angle", ll=P_ANGLE, d=0.6)],
             voz="Number seven: the Northwest Angle, in Minnesota. The 1783 treaty that ended the American Revolution drew this border using a map that got the region badly wrong. The treaty said the line ran from the lake's most northwestern point due west to the Mississippi River. But the Mississippi starts far to the south. That line could never reach it."),
        dict(titulo="BAD MAP", banderas=False, cam=(-95.0, 49.2, 260), prota=["USA"], colores={"CAN": "blue"},
             lagos=[dict(n="Lake of the Woods", c="blue")],
             iconos=[dict(e="🗺️", ll=(-94.55, 49.45), c="gold", d=0.5, r=70)],
             marcas=[dict(t="Northwest Angle", ll=P_ANGLE, d=0.9, c="gold", caja=True)],
             voz="When surveyors finally traced the line, a chunk of land on the far side of Lake of the Woods ended up American. It's the only part of the lower 48 states north of the 49th parallel."),
        dict(titulo="BOAT OR CANADA", banderas=False, cam=(-95.0, 49.2, 260), prota=["USA"], colores={"CAN": "blue"},
             lagos=[dict(n="Lake of the Woods", c="blue")],
             iconos=[dict(e="🚗", ll=(-95.55, 49.5), c="blue", d=0.4, r=65), dict(e="⛵", ll=(-94.75, 49.0), c="gold", d=1.8, r=65)],
             voz="To drive there, you go through Canada. The other options: cross the lake by boat, or over the ice in winter. In 1998, angry about fishing rules, some residents even asked to leave the US and join Canada. A congressman proposed letting them vote on it. It went nowhere."),
        # ------------------------------------------------ 6 Llivia
        dict(titulo="#6 LLÍVIA", cam=(1.95, 42.5, 240), prota=[LLIVIA], colores={"FRA": "violet", ESP_MAIN: "blue", "AND": "green"},
             carteles=[dict(t="Llívia, Spain", ll=P_LLIVIA, d=0.4)],
             etiquetas=[dict(t="FRANCE", ll=(2.25, 42.62), big=True, c="white", d=0.8), dict(t="SPAIN", ll=(1.9, 42.25), big=True, c="white", d=1.0)],
             voz="Number six: Llívia, a Spanish town completely surrounded by France. In 1659, Spain handed France thirty-three villages in this valley.",
             voz_tts="Number six: Yee-vee-ah, a Spanish town completely surrounded by France. In sixteen fifty-nine, Spain handed France thirty-three villages in this valley."),
        dict(titulo="TOWN, NOT VILLAGE", banderas=False, cam=(1.97, 42.46, 22), estilo="vector", prota=[LLIVIA], colores={"FRA": "violet"},
             caras=[dict(ll=(1.975, 42.462), s=0.7)],
             dice=[dict(t="Village? I'm a TOWN.", ll=(1.975, 42.462), d=2.0, o=(-40, -230))],
             voz="But Llívia argued it wasn't a village. It was a town, and the treaty only mentioned villages. So it stayed Spanish, linked to Spain by a short neutral road.",
             voz_tts="But Yee-vee-ah argued it wasn't a village. It was a town, and the treaty only mentioned villages. So it stayed Spanish, linked to Spain by a short neutral road."),
        dict(titulo="NEUTRAL ROAD", banderas=False, cam=(1.94, 42.46, 40), estilo="vector", prota=[LLIVIA, ESP_MAIN], colores={"FRA": "violet"},
             lineas=[dict(pts=[(1.975, 42.455), (1.955, 42.447), (1.935, 42.44), (1.92, 42.432)], c="gold", d=0.6, dur=2.0, w=8)],
             iconos=[dict(e="💊", ll=(2.0, 42.475), c="green", d=3.4, r=60)],
             voz="That road crosses French land, and it's still officially neutral. Llívia even has one of the oldest pharmacies in Europe, from the early 1400s. Today it's a museum.",
             voz_tts="That road crosses French land, and it's still officially neutral. Yee-vee-ah even has one of the oldest pharmacies in Europe, from the early fourteen hundreds. Today it's a museum."),
        # ------------------------------------------------ 5 Busingen
        dict(titulo="#5 BÜSINGEN", banderas=False, cam=(8.6, 47.65, 180), prota=["DEU"], colores={"CHE": "violet"},
             anillos=[dict(ll=P_BUSINGEN, d=0.8, c="gold")],
             carteles=[dict(t="Büsingen, Germany", ll=P_BUSINGEN, d=0.4)],
             etiquetas=[dict(t="SWITZERLAND", ll=(8.55, 47.45), big=True, c="white", d=0.8)],
             voz="Number five: Büsingen, a German village of about 1,500 people, surrounded by Switzerland. In 1918, 96 percent of its voters chose to join Switzerland.",
             voz_tts="Number five: Bee-zing-en, a German village of about fifteen hundred people, surrounded by Switzerland. In nineteen eighteen, ninety-six percent of its voters chose to join Switzerland."),
        dict(titulo="GERMAN... ISH", banderas=False, cam=(8.69, 47.7, 40), estilo="vector", prota=["DEU"], colores={"CHE": "violet"},
             puntos=[dict(ll=P_BUSINGEN, d=0)],
             iconos=[dict(e="💰", ll=(8.62, 47.735), c="gold", d=1.6, r=70), dict(e="⚽", ll=(8.76, 47.735), c="gold", d=3.4, r=70)],
             caras=[dict(ll=P_BUSINGEN, s=0.5)],
             dice=[dict(t="Officially German. Basically Swiss.", ll=P_BUSINGEN, d=5.0, o=(0, 210))],
             voz="It never happened: Switzerland had nothing to offer Germany in exchange. Today Büsingen is German land inside Swiss customs, where people mostly pay in Swiss francs. Even its football club plays in the Swiss league. It has two postcodes, one German and one Swiss, and two phone codes.",
             voz_tts="It never happened: Switzerland had nothing to offer Germany in exchange. Today Bee-zing-en is German land inside Swiss customs, where people mostly pay in Swiss francs. Even its football club plays in the Swiss league. It has two postcodes, one German and one Swiss, and two phone codes."),
        # ------------------------------------------------ 4 Kaliningrad
        dict(titulo="#4 KALININGRAD", cam=(21, 54.8, 800), prota=[KALIN], colores={"POL": "green", "LTU": "blue"},
             etiquetas=[dict(t="Königsberg until 1945", ll=(20.6, 54.1), c="gold", d=2.4)],
             voz="Number four: Kaliningrad, a piece of Russia between Poland and Lithuania. Until 1945 it was Königsberg, a German city. After World War Two, it was given to the Soviet Union.",
             voz_tts="Number four: Kaliningrad, a piece of Russia between Poland and Lithuania. Until nineteen forty-five it was Kurnigsberg, a German city. After World War Two, it was given to the Soviet Union."),
        dict(titulo="1991", cam=(27, 55.5, 2200), prota=[KALIN], colores={"POL": "green", "LTU": "blue", "LVA": "blue", "BLR": "green", RUS_MAIN: "violet"},
             caras=[dict(ll=(21.2, 54.75), s=0.6, mira=(6, 0))],
             dice=[dict(t="Wait... where did everyone go?", ll=(21.2, 54.75), d=3.0, o=(30, -210))],
             voz="When Lithuania, Latvia and Belarus became independent in 1991, nearly a million Russians suddenly found themselves cut off from the rest of the country.",
             voz_tts="When Lithuania, Latvia and Belarus became independent in nineteen ninety-one, nearly a million Russians suddenly found themselves cut off from the rest of the country."),
        dict(titulo="BALTIC FLEET", cam=(21, 55.0, 700), prota=[KALIN], colores={"POL": "green", "LTU": "blue"},
             iconos=[dict(e="⚓", ll=(19.6, 55.25), c="blue", d=0.5, r=65), dict(e="🚆", ll=(23.6, 55.3), c="gold", d=3.6, r=65)],
             voz="Russia kept it anyway. It's home to Russia's Baltic Fleet, and its port stays free of ice in winter. Trains from Russia still cross Lithuania under a special transit agreement."),
        # ------------------------------------------------ 3 Cabinda
        dict(titulo="#3 CABINDA", cam=(13.2, -5.2, 1100), prota=[CABINDA, AGO_MAIN], colores={"COD": "blue", "COG": "green"},
             rios=[dict(n="Congo", c="cream", d=1.0)],
             carteles=[dict(t="Cabinda, Angola", ll=(12.4, -5.0), d=0.4)],
             voz="Number three: Cabinda, part of Angola. In 1885, Portugal took this coast as a protectorate. But the Congo Free State was given a narrow corridor to the sea, along the Congo River. It was the same year European powers met in Berlin to divide Africa between them."),
        dict(titulo="OIL", cam=(12.6, -5.6, 500), prota=[CABINDA, AGO_MAIN], colores={"COD": "blue", "COG": "green"},
             iconos=[dict(e="🛢️", ll=(11.75, -5.2), c="gold", d=1.4, r=70)],
             voz="That strip still separates Cabinda from the rest of Angola. And this small territory produces a large share of Angola's oil. Portugal ran it as a separate colony until 1956, which is one reason many Cabindans never felt Angolan. A separatist movement has fought for its independence since the 1960s."),
        # ------------------------------------------------ 2 Nakhchivan
        dict(titulo="#2 NAKHCHIVAN", cam=(46.5, 40.0, 950), prota=[NAKH, AZE_MAIN], colores={"ARM": "violet", "IRN": "green", "TUR": "blue", "GEO": "blue"},
             carteles=[dict(t="Nakhchivan, Azerbaijan", ll=P_NAKH, d=0.4)],
             etiquetas=[dict(t="ARMENIA", ll=(44.9, 40.3), c="violet", d=1.2)],
             voz="Number two: Nakhchivan, part of Azerbaijan, separated from the rest of it by Armenia. In 1921, the Treaty of Kars put it under Azerbaijan, even though Armenia lay in between.",
             voz_tts="Number two: Nakh-chee-vahn, part of Azerbaijan, separated from the rest of it by Armenia. In nineteen twenty-one, the Treaty of Kars put it under Azerbaijan, even though Armenia lay in between."),
        dict(titulo="VIA IRAN", cam=(46.5, 39.4, 950), prota=[NAKH, AZE_MAIN], colores={"ARM": "violet", "IRN": "green"},
             arcos=[dict(a=(49.0, 40.4), b=(45.6, 39.0), d=1.6, c="gold")],
             iconos=[dict(e="✈️", ll=(47.3, 40.6), c="gold", d=1.0, r=65)],
             voz="Nearly half a million people live there. For decades the border with Armenia was closed, so people flew, or drove the long way around, through Iran. It even touches Turkey, along a border less than twenty kilometers long.",
             voz_tts="Nearly half a million people live there. For decades the border with Armenia was closed, so people flew, or drove the long way around, through Iran. It even touches Turkey, along a border less than twenty kilometers long."),
        # ------------------------------------------------ 1 Madha and Nahwa
        dict(titulo="#1 MADHA", cam=(56.3, 25.6, 600), prota=[MUSANDAM, MADHA, OMN_MAIN], colores={"ARE": "blue"},
             marcas=[dict(t="Madha, Oman", ll=P_MADHA, d=1.8, c="gold", caja=True)],
             etiquetas=[dict(t="Musandam, Oman", ll=(55.55, 26.15), c="signal", d=0.6), dict(t="UAE", ll=(55.4, 24.9), big=True, c="white", d=0.8)],
             voz="And number one: Madha. Oman's Musandam peninsula is already cut off from the rest of Oman by the United Arab Emirates. But between them sits Madha, another piece of Oman, completely surrounded by the Emirates."),
        dict(titulo="BORDER INCEPTION", banderas=False, cam=(56.285, 25.27, 24), estilo="vector", prota=[MADHA], colores={"ARE": "blue"},
             marcas=[dict(t="Nahwa (UAE)", ll=P_NAHWA, d=2.6, c="white", caja=True)],
             caras=[dict(ll=(56.31, 25.3), s=0.5)],
             dice=[dict(t="Surprise! Still the Emirates.", ll=P_NAHWA, d=4.4, o=(260, 150))],
             voz="Decades ago, Madha's elders chose Oman. But one village inside it, Nahwa, chose Sharjah, one of the Emirates. So inside this piece of Oman, there's a piece of the UAE. A border inside a border inside a border. And there are no checkpoints between any of them.",
             voz_tts="Decades ago, Mad-ha's elders chose Oman. But one village inside it, Nah-wa, chose Sharjah, one of the Emirates. So inside this piece of Oman, there's a piece of the U A E. A border inside a border inside a border. And there are no checkpoints between any of them."),
        # ------------------------------------------------ outro
        dict(titulo="WHY?", cam=MUNDO, puntos=[dict(ll=p, d=0.2 + 0.15 * k) for k, p in enumerate(OCHO)],
             voz="A straight line that clipped a peninsula. A treaty written from a bad map. A town that wasn't a village. A war that moved a city from Germany to Russia, and a few villages that simply picked a side. Rivers, treaties, bad maps, and one argument about the word village. That's how a country ends up in pieces. Which one surprised you most? Tell me in the comments."),
        dict(titulo="FOLLOW", cam=MUNDO, cta=True, puntos=[dict(ll=p, d=0) for p in OCHO],
             voz="And subscribe for more maps that explain the world."),
    ],
)

VIDEOS = [video]

if __name__ == "__main__":
    elegidos = [v for v in VIDEOS if len(sys.argv) < 2 or v["id"] in sys.argv[1:]]
    M.producir_todos(elegidos)
