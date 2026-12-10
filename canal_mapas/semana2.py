"""
Week 2 Shorts for Shapeography.  python semana2.py [id ...]
Facts checked 08/12/2026 (sources in PUBLICAR_SEMANA2.md).
"""
import sys

import numpy as np

import motor as M
import piloto_chile as B

# ---------------------------------------------------------------- map helpers for the Bering Strait
# The camera is a plain lon/lat projection, so Russia's Far East (east of 180°) is copied 360° west
# to sit next to Alaska. Alaska gets two aliases so it can wear the Russian flag before 1867 and the
# US flag after.


def _aliases(paises):
    if not paises or "USA" not in paises:
        return
    usa, rus = paises["USA"], paises["RUS"]
    ak = [r for r in usa["rings"] if r[:, 0].mean() < -129 and r[:, 1].mean() > 50]
    lejano = [r - np.array([360.0, 0.0]) for r in rus["rings"] if r[:, 0].max() > 120]
    lejano += [r for r in rus["rings"] if r[:, 0].mean() < 0]
    for a3, rings in (("AKR", ak), ("AKU", ak), ("RUE", lejano)):
        paises[a3] = {"rings": rings, "name": a3,
                      "bbox": [(r[:, 0].min(), r[:, 1].min(), r[:, 0].max(), r[:, 1].max()) for r in rings]}


for _p in (B.PAISES, B.paises10()):
    _aliases(_p)
B.ISO2.update(AKR="ru", AKU="us", RUE="ru")

AK_RU, AK_US, RUE = "AKR", "AKU", "RUE"
SITKA = (-135.33, 57.05)
PETROPAVLOVSK = (158.65 - 360, 53.02)
NOME = (-165.41, 64.50)
PRUDHOE = (-148.34, 70.26)
D_CHICA, D_GRANDE = (-168.925, 65.755), (-169.045, 65.79)
VISTA = (-156, 63, 3200)
DEZHNEV, PRINCE_WALES = (-169.65, 66.08), (-168.09, 65.62)

# ---------------------------------------------------------------- 1 Alaska
alaska = dict(
    id="alaska",
    formato="historia",  # pregunta | historia | patron | comparacion | lista (see revisar.py)
    titulo_yt="Why did Russia sell Alaska? 🇷🇺🇺🇸",
    banderas=True,
    estilo="satelite",
    portada=dict(l1="WHY SELL", l2="ALASKA?", cam=(-156, 65.5, 3200), prota=[AK_RU], colores={RUE: "violet", "CAN": "blue"},
                 caras=[dict(ll=(-152, 64.5), s=0.8)]),
    escenas=[
        dict(titulo="SOLD?!", cam=VISTA, prota=[AK_RU], colores={RUE: "violet", "CAN": "blue"},
             carteles=[dict(t="Russian Alaska", ll=(-152, 64), d=0.3)],
             caras=[dict(ll=(-152, 64.5), s=0.8)],
             voz="In 1867, Russia sold Alaska to the United States for 7.2 million dollars. Why would anyone sell all this?",
             voz_tts="In eighteen sixty-seven, Russia sold Alaska to the United States for seven point two million dollars. Why would anyone sell all this?"),
        dict(titulo="2¢ AN ACRE", cam=VISTA, prota=[AK_RU], colores={RUE: "violet", "CAN": "blue"},
             iconos=[dict(e="💰", ll=(-151, 61.2), c="gold", d=0.4, r=95)],
             etiquetas=[dict(t="2X TEXAS", ll=(-153, 66.6), big=True, c="white", d=1.6, size=90)],
             voz="That's about two cents an acre, for land more than twice the size of Texas."),
        dict(titulo="EMPTY", cam=(-147, 60.5, 2400), prota=[AK_RU], colores={"CAN": "blue"},
             marcas=[dict(t="Sitka", ll=SITKA, d=0.6, c="gold", caja=True)],
             caras=[dict(ll=(-152, 64), s=0.7, mira=(6, 6))],
             dice=[dict(t="Hello? Anyone?", ll=(-152, 64), d=2.2, o=(-40, -230))],
             voz="Russia barely used it. Never more than about 800 Russians lived there, most of them around Sitka."),
        dict(titulo="CRIMEAN WAR", cam=(-168, 58, 6000), prota=[AK_RU], colores={RUE: "violet", "CAN": "blue"},
             iconos=[dict(e="⚔️", ll=(PETROPAVLOVSK[0] + 1.5, PETROPAVLOVSK[1] - 5.5), c="red", d=0.4, r=85)],
             anillos=[dict(ll=PETROPAVLOVSK, d=0.6, c="red")],
             etiquetas=[dict(t="British", ll=(-145, 66), c="blue", d=2.0)],
             voz="In the Crimean War, Britain attacked Russia's Pacific coast. Russia knew it couldn't defend Alaska, right next to British Canada."),
        dict(titulo="BROKE", cam=(-155, 60, 3000), prota=[AK_RU], colores={"CAN": "blue"},
             iconos=[dict(e="💰", ll=(-150, 64), c="red", d=0.4, r=90),
                     dict(e="🦦", ll=(-158, 56.3), c="gold", d=2.0, r=90)],
             voz="The war had also left Russia short of money, and the sea otter fur trade was collapsing."),
        dict(titulo="SOLD!", cam=VISTA, prota=[AK_US], colores={RUE: "violet", "CAN": "blue"},
             arcos=[dict(a=(-170, 64.5), b=(-150, 63.5), d=0.4, c="gold")],
             caras=[dict(ll=(-152, 64.5), s=0.8)],
             dice=[dict(t="New flag, who dis?", ll=(-152, 64.5), d=2.6, o=(-40, -240))],
             voz="So instead of losing it to Britain for nothing, Russia sold it to Britain's rival, the United States."),
        dict(titulo="\"FOLLY\"", cam=(-152, 63, 2600), prota=[AK_US], colores={"CAN": "blue"},
             iconos=[dict(e="🪙", ll=NOME, c="gold", d=1.8, r=85), dict(e="🛢️", ll=(-149.0, 68.3), c="gold", d=3.2, r=85)],
             etiquetas=[dict(t="Gold, 1899", ll=(NOME[0], 62.0), c="gold", d=2.1), dict(t="Oil, 1968", ll=(-149.0, 65.7), c="gold", d=3.5)],
             voz="Critics called it Seward's Folly. Then came gold, and later, oil.",
             voz_tts="Critics called it Soo-erd's Folly. Then came gold, and later, oil."),
        dict(titulo="4 KM APART", cam=(-168.9, 65.85, 320), prota=[AK_US], colores={RUE: "violet"},
             etiquetas=[dict(t="RUSSIA", ll=(-171.0, 65.95), c="violet", d=0.4), dict(t="USA", ll=(-167.0, 65.15), c="signal", d=0.8)],
             anillos=[dict(ll=D_GRANDE, d=1.6, c="white"), dict(ll=D_CHICA, d=1.9, c="gold")],
             carteles=[dict(t="Diomede Islands", ll=(-169.0, 65.77), d=1.4)],
             voz="Russia sold land it couldn't defend, for cash it badly needed. Today, the two countries are still less than 4 kilometers apart.",
             voz_tts="Russia sold land it couldn't defend, for cash it badly needed. Today, the two countries are still less than four kilometers apart."),
        dict(titulo="FOLLOW", cam=VISTA, prota=[AK_US], colores={RUE: "violet", "CAN": "blue"}, cta=True,
             voz="Follow for more maps that explain the world."),
    ],
)

VIDEOS = [alaska]

if __name__ == "__main__":
    elegidos = [v for v in VIDEOS if len(sys.argv) < 2 or v["id"] in sys.argv[1:]]
    M.producir_todos(elegidos)
