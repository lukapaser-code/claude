"""
Script check before rendering (monetization and retention rules, see CANAL.md section 5).

    python revisar.py semana3.py            # check the videos of one file
    python revisar.py semana3.py no_coast   # one video

It warns about:
  - repeated format or opening line against the other Shorts of the channel (YouTube's inauthentic /
    repetitive content policy: every video needs its own identity),
  - scenes where the picture sits still (same camera, no cam_fin) or that only highlight a country,
  - typical AI filler phrases in the narration,
  - a slow hook (the question / promise must land in about 3 s), a "Follow" outro,
  - things the voice may mispronounce: accented letters, digits, and the proper names to listen to.
Nothing here blocks the render; read the warnings and decide.
"""
import importlib
import os
import re
import sys

FORMATOS = ("pregunta", "historia", "patron", "comparacion", "lista")
# pregunta    = one place, "Why is X like this?"      historia = one event told as a story
# patron      = a pattern across many places        comparacion = two places or two eras side by side
# lista       = countdown / ranking

VISUALES = ("arcos", "anillos", "rios", "rio", "lineas", "medidas", "flechas", "puntos", "pines", "etiquetas",
            "curvas", "carteles", "foto_completa", "marcas", "iconos", "retratos", "fotos", "caras", "dice",
            "neones", "costas", "textos", "mastiles", "lagos", "pantalla", "foco", "rotulos", "paneles",
            "tablero", "poblar")

EXTRA_RITMO = ("contadores", "sellos", "moviles", "cambios")
VISUALES = VISUALES + EXTRA_RITMO

RELLENO = ("let's dive", "dive into", "delve", "fascinating", "intriguing", "interestingly", "in conclusion",
           "it's worth noting", "worth mentioning", "rich history", "tapestry", "testament to", "buckle up",
           "you won't believe", "have you ever wondered", "here's the thing", "here's the twist", "truly",
           "remarkable", "stands as", "nestled", "boasts", "journey", "game-changer", "mind-blowing",
           "little-known", "a story of", "in today's video", "without further ado", "let's take a look",
           "ever wondered", "secrets of", "unravel", "unveil", "vibrant", "plays a crucial role")

ORDEN = ["semana1", "semana2", "semana3", "semana4", "semana5", "semana6", "semana7", "semana8"]


def _videos(nombre):
    mod = importlib.import_module(nombre)
    return list(getattr(mod, "VIDEOS", []))


def canal():
    """All Shorts of the channel in publishing order (semanaN.py files that exist)."""
    out = []
    for n in ORDEN:
        if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), n + ".py")):
            out += [(n, v) for v in _videos(n)]
    return out


def _paises():
    """Country names from the map data (to keep them out of the opening line)."""
    import json
    if not hasattr(_paises, "n"):
        d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "countries50.geojson")))
        _paises.n = sorted({f["properties"][k] for f in d["features"] for k in ("NAME", "ADMIN")
                            if f["properties"].get(k)} | {"Holland", "Russia", "China", "America"})
    return _paises.n


def _voz(e):
    return e.get("voz_tts", e["voz"])


def revisar(v, todos):
    avisos = []
    esc = v["escenas"]

    # 1. identity: format and opening line
    f = v.get("formato")
    if f not in FORMATOS:
        avisos.append(f"Falta 'formato' (uno de {', '.join(FORMATOS)}).")
    otros = [o for _, o in todos if o["id"] != v["id"]]
    previos = []
    for _, o in todos:
        if o["id"] == v["id"]:
            break
        previos.append(o)
    seguidos = [o.get("formato") for o in previos[-2:]]
    if f and len(seguidos) == 2 and all(s == f for s in seguidos):
        avisos.append(f"Tercer video seguido con formato '{f}'. Alterná (historia, comparación, patrón, lista...).")
    if f == "lista" and sum(o.get("formato") == "lista" for o in previos[-4:]) >= 1:
        avisos.append("Ya hubo una lista en los últimos 4 Shorts: máximo 1 de cada 5.")
    inicio = " ".join(esc[0]["voz"].lower().split()[:3])
    for o in otros:
        if " ".join(o["escenas"][0]["voz"].lower().split()[:3]) == inicio:
            avisos.append(f"Empieza igual que '{o['id']}' (\"{inicio}...\"). Cambiá la primera frase.")
    tit = [e.get("titulo", "") for e in esc]
    for o in otros:
        comunes = set(tit) & {e.get("titulo", "") for e in o["escenas"]}
        if len(comunes) >= 3:
            avisos.append(f"Comparte {len(comunes)} títulos de escena con '{o['id']}': {sorted(comunes)}.")

    # 2. hook
    primera = esc[0]["voz"]
    corte = primera.find("?")
    gancho = primera[: corte + 1] if corte >= 0 else re.split(r"(?<=[.!])\s", primera)[0]
    seg = len(gancho.split()) / 2.6
    if seg > 3.5:
        avisos.append(f"Gancho lento: la pregunta/promesa llega a los ~{seg:.1f} s (\"{gancho}\"). Que sea ≤ 3 s.")

    # 2b. opening (vidIQ, 11/12/2026): first line = the oddity in one line, no country name, no "today we'll see",
    # shown big on a dark map with only the protagonist lit (`pantalla` + `foco`), then the map comes in
    abre = esc[0]
    linea = re.split(r"(?<=[.!?])\s", abre["voz"].strip())[0]
    if not abre.get("pantalla"):
        avisos.append("Apertura: la primera escena no es una 'pantalla' (la rareza en una línea, grande). Ver semana5.py.")
    if len(re.split(r"(?<=[.!?])\s", abre["voz"].strip())) > 1 or len(linea.split()) > 9:
        avisos.append(f"Apertura: que sea UNA frase corta (≤ 9 palabras): \"{abre['voz']}\".")
    nombres = [n for n in _paises() if re.search(r"\b" + re.escape(n.lower()) + r"\b", linea.lower())]
    if nombres:
        avisos.append(f"Apertura: nombra un país ({', '.join(nombres)}). La rareza va sin nombre; el nombre, después.")
    if re.search(r"\b(today|let's|we'll|we will|in this video)\b", linea.lower()):
        avisos.append(f"Apertura: nada de \"hoy vamos a ver\": \"{linea}\".")
    if not abre.get("foco") or not v.get("portada", {}).get("foco"):
        avisos.append("Apertura/portada sin 'foco': oscurecé todo menos la forma protagonista (contraste de los outliers).")

    # 3. pictures
    tipos = set()
    for i, e in enumerate(esc):
        propios = [k for k in VISUALES if e.get(k)]
        tipos.update(propios)
        if e.get("cta") or e.get("titulo", "").upper() == "FOLLOW":
            avisos.append(f"Escena {i} '{e.get('titulo', '')}': cierre 'Follow' (perdió ~25 % del público en Kaliningrado). Sacala.")
        if i and e["cam"] == esc[i - 1].get("cam_fin", esc[i - 1]["cam"]) and not e.get("cam_fin") \
                and not e.get("tablero") and not e.get("paneles"):  # board / panels hide the map
            avisos.append(f"Escena {i} '{e.get('titulo', '')}': misma cámara que la anterior y sin cam_fin (imagen quieta).")
        if not propios and not e.get("cta"):
            avisos.append(f"Escena {i} '{e.get('titulo', '')}': solo pinta países. Sumá flecha, línea, río, marca, ícono...")
        # pacing: the best Shorts in the niche show something new every 2-3.5 s (vidIQ, WhyMap)
        dur = len(_voz(e).split()) / 2.6 + e.get("pausa", 0.35)
        marcas = sorted({0.0, dur} | {float(x.get("d", 0.5)) for k in VISUALES + EXTRA_RITMO
                                       for x in (e.get(k) if isinstance(e.get(k), list) else [])
                                       if isinstance(x, dict) and x.get("d", 0.5) < dur}
                        | {float(x.get("d", 0.5)) for x in e.get("tablero", {}).get("piezas", [])
                           if x.get("d", 0.5) < dur})
        hueco = max((b - a, a) for a, b in zip(marcas, marcas[1:]))
        if hueco[0] > 3.5:
            avisos.append(f"Escena {i} '{e.get('titulo', '')}': ~{hueco[0]:.1f} s sin nada nuevo en pantalla (desde "
                          f"{hueco[1]:.1f} s). Sumá un sello, contador, móvil, cambio de color o etiqueta con 'd'.")
    if len(tipos) < 6:
        avisos.append(f"Poca variedad visual en el video ({len(tipos)} recursos: {sorted(tipos)}). Apuntá a 6 o más.")

    # 4. narration
    texto = " ".join(e["voz"] for e in esc)
    for fr in RELLENO:
        if re.search(r"\b" + re.escape(fr) + r"\b", texto.lower()):
            avisos.append(f"Frase de relleno típica de IA: \"{fr}\". Reescribila con un dato.")
    palabras = len(texto.split())
    if palabras > 160:
        avisos.append(f"{palabras} palabras: pasa de ~60 s. Cortá.")
    escuchar = set()
    for i, e in enumerate(esc):
        t = _voz(e)
        raros = re.findall(r"\w*[^\x00-\x7F’–—]\w*", t)
        if raros:
            avisos.append(f"Escena {i}: la voz lee letras con acento/raras {raros}. Escribilas fonéticas en voz_tts.")
        cifras = re.findall(r"\b\d[\d,.]*\b", t)
        if cifras:
            avisos.append(f"Escena {i}: la voz lee cifras {cifras}. Escribilas en palabras en voz_tts.")
        frases = re.split(r"(?<=[.!?:])\s+", t)
        for fr in frases:
            for w in re.findall(r"(?<!^)\b[A-Z][a-zA-Z'-]+", fr.strip()):
                escuchar.add(w)
    return avisos, sorted(escuchar)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    nombre = os.path.splitext(os.path.basename(sys.argv[1]))[0]
    todos = canal()
    if not any(n == nombre for n, _ in todos):
        todos += [(nombre, v) for v in _videos(nombre)]
    for n, v in todos:
        if n != nombre or (len(sys.argv) > 2 and v["id"] not in sys.argv[2:]):
            continue
        avisos, escuchar = revisar(v, todos)
        print(f"\n== {v['id']}  ({v.get('formato', '?')})")
        for a in avisos:
            print("  ⚠", a)
        if not avisos:
            print("  ✓ sin avisos")
        print("  🔊 Nombres para escuchar en el MP4:", ", ".join(escuchar))


if __name__ == "__main__":
    main()
