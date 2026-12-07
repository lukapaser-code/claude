"""
Fotos con licencia libre desde Wikimedia Commons, con el crédito guardado.

  python fotos.py buscar "Potsdam Conference"          -> lista archivos con su licencia
  python fotos.py bajar "File:Potsdam conference 1945-8.jpg" potsdam.jpg

Solo acepta dominio público, CC0, CC BY y CC BY-SA (todas permiten uso comercial; BY y BY-SA piden crédito,
que va en la descripción: motor.creditos(video)). Guarda en data/fotos/ y anota autor y licencia en
data/fotos/creditos.json. Necesita commons.wikimedia.org y upload.wikimedia.org en la red del entorno.
"""
import json
import os
import re
import sys

import requests

API = "https://commons.wikimedia.org/w/api.php"
AQUI = os.path.dirname(os.path.abspath(__file__))
DIR = os.path.join(AQUI, "data", "fotos")
CRED = os.path.join(DIR, "creditos.json")
UA = {"User-Agent": "ShapeographyMapShorts/1.0 (educational map videos)"}
LIBRES = re.compile(r"^(public domain|pd|cc0|cc[ -]by(-sa)?[ -]?\d|cc[ -]by(-sa)?$)", re.I)


def limpio(html):
    return re.sub(r"<[^>]+>", "", html or "").strip()


def info(titulos):
    r = requests.get(API, headers=UA, timeout=30, params=dict(
        action="query", format="json", titles="|".join(titulos), prop="imageinfo",
        iiprop="url|extmetadata|size", iiurlwidth=1600)).json()
    out = []
    for p in r.get("query", {}).get("pages", {}).values():
        if "imageinfo" not in p:
            continue
        ii = p["imageinfo"][0]
        m = ii.get("extmetadata", {})
        lic = limpio(m.get("LicenseShortName", {}).get("value"))
        out.append(dict(titulo=p["title"], licencia=lic, libre=bool(LIBRES.match(lic)),
                        autor=limpio(m.get("Artist", {}).get("value")) or "unknown",
                        url=ii.get("thumburl") or ii["url"], pagina=ii.get("descriptionurl"),
                        ancho=ii.get("width"), alto=ii.get("height")))
    return out


def buscar(q, n=20):
    r = requests.get(API, headers=UA, timeout=30, params=dict(
        action="query", format="json", list="search", srsearch=f"{q} filetype:bitmap", srnamespace=6, srlimit=n)).json()
    for f in info([x["title"] for x in r.get("query", {}).get("search", [])]):
        marca = "OK " if f["libre"] else "NO "
        print(f"{marca} {f['licencia']:18} {f['ancho']}x{f['alto']}  {f['titulo']}  ({f['autor'][:40]})")


def bajar(titulo, nombre):
    (f,) = info([titulo])
    if not f["libre"]:
        sys.exit(f"Licencia no libre para uso comercial: {f['licencia']}")
    os.makedirs(DIR, exist_ok=True)
    datos = requests.get(f["url"], headers=UA, timeout=60).content
    open(os.path.join(DIR, nombre), "wb").write(datos)
    cred = json.load(open(CRED)) if os.path.exists(CRED) else {}
    cred[nombre] = dict(titulo=f["titulo"].removeprefix("File:"), autor=f["autor"], licencia=f["licencia"],
                        pagina=f["pagina"])
    json.dump(cred, open(CRED, "w"), indent=1, ensure_ascii=False)
    print(f"guardada {nombre}: {f['licencia']}, {f['autor']}")


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "buscar":
        buscar(" ".join(sys.argv[2:]))
    elif len(sys.argv) == 4 and sys.argv[1] == "bajar":
        bajar(sys.argv[2], sys.argv[3])
    else:
        print(__doc__)
