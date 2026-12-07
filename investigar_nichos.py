"""
Investiga que videos estan funcionando por nicho, medido como MULTIPLO de la
mediana del propio canal (un video de 400k en un canal que suele hacer 30k es la
senal; uno de 400k en un canal de 2M de suscriptores es un martes normal).

  python investigar_nichos.py            -> genera investigacion/colectado.json y outliers.csv

Clave: YOUTUBE_API_KEY o un network secret para www.googleapis.com (X-Goog-Api-Key).
Cuota aprox.: 100 unidades por busqueda + ~3 por canal (limite gratis: 10.000/dia).
"""
import csv
import json
import os
import re
import statistics
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone

import requests

API_KEY = os.environ.get("YOUTUBE_API_KEY")
BASE = "https://www.googleapis.com/youtube/v3"
SALIDA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "investigacion", os.environ.get("ESTUDIO", ""))

DIAS_BUSQUEDA = int(os.environ.get("DIAS", 14))       # videos publicados en esta ventana para descubrir canales
CANALES_POR_NICHO = 12    # canales a estudiar por nicho
VIDEOS_POR_CANAL = 30     # ultimas subidas para calcular la mediana
EDAD_MINIMA_H = 48        # videos mas nuevos no se comparan (todavia no maduraron)
IDIOMA = os.environ.get("IDIOMA", "es")
NICHOS_JSON = os.environ.get("NICHOS")  # ej: '{"historia": ["history explained"]}'
NICHOS = json.loads(NICHOS_JSON) if NICHOS_JSON else {
    "gta6": ["GTA 6", "GTA VI español"],
    "minecraft": ["Minecraft"],
    "fortnite": ["Fortnite"],
    "roblox": ["Roblox"],
    "free_fire": ["Free Fire"],
    "ea_fc": ["EA FC 26"],
    "brawl_stars": ["Brawl Stars"],
    "curiosidades_gaming": ["curiosidades videojuegos"],
}

cuota = 0


def get(endpoint, costo=1, **params):
    global cuota
    if API_KEY:
        params["key"] = API_KEY
    r = requests.get(f"{BASE}/{endpoint}", params=params, timeout=30)
    cuota += costo
    if r.status_code != 200:
        sys.exit(f"Error de la API ({r.status_code}) en {endpoint}: {r.text[:300]}")
    return r.json()


def lotes(xs, n=50):
    xs = list(xs)
    for i in range(0, len(xs), n):
        yield xs[i:i + n]


def duracion_s(iso):
    m = re.match(r"P(?:(\d+)D)?T?(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso or "")
    if not m:
        return 0
    d, h, mi, s = (int(x or 0) for x in m.groups())
    return d * 86400 + h * 3600 + mi * 60 + s


def detalles(ids):
    out = {}
    for lote in lotes(ids):
        for it in get("videos", part="snippet,statistics,contentDetails", id=",".join(lote)).get("items", []):
            out[it["id"]] = it
    return out


def main():
    os.makedirs(SALIDA, exist_ok=True)
    ahora = datetime.now(timezone.utc)
    desde = (ahora - timedelta(days=DIAS_BUSQUEDA)).strftime("%Y-%m-%dT%H:%M:%SZ")

    # 1) descubrir canales por nicho
    canal_nicho, puntaje = {}, defaultdict(int)
    for nicho, consultas in NICHOS.items():
        vistos = defaultdict(int)
        for q in consultas:
            res = get("search", costo=100, part="snippet", q=q, type="video", order="viewCount",
                      publishedAfter=desde, relevanceLanguage=IDIOMA, maxResults=50)
            ids = [it["id"]["videoId"] for it in res.get("items", []) if "videoId" in it.get("id", {})]
            for vid, v in detalles(ids).items():
                titulo = v["snippet"]["title"] + " " + v["snippet"].get("description", "")[:200]
                if IDIOMA == "es" and v["snippet"].get("defaultAudioLanguage", "es")[:2] not in ("es", "") and not re.search(r"[áéíóúñ¿¡]", titulo):
                    continue  # descartar canales que no son en espanol
                vistos[v["snippet"]["channelId"]] += int(v.get("statistics", {}).get("viewCount", 0))
        top = sorted(vistos, key=vistos.get, reverse=True)[:CANALES_POR_NICHO]
        for c in top:
            canal_nicho.setdefault(c, nicho)
        print(f"{nicho:20s} {len(vistos):3d} canales encontrados, estudiando {len(top)}", flush=True)

    # 2) info de canal + playlist de subidas
    canales = {}
    for lote in lotes(canal_nicho):
        for it in get("channels", part="snippet,statistics,contentDetails", id=",".join(lote)).get("items", []):
            st = it["statistics"]
            canales[it["id"]] = {
                "nombre": it["snippet"]["title"],
                "subs": None if st.get("hiddenSubscriberCount") else int(st.get("subscriberCount", 0)),
                "uploads": it["contentDetails"]["relatedPlaylists"]["uploads"],
            }

    # 3) ultimas subidas de cada canal
    filas = []
    for cid, c in canales.items():
        pl = get("playlistItems", part="contentDetails", playlistId=c["uploads"], maxResults=VIDEOS_POR_CANAL)
        ids = [it["contentDetails"]["videoId"] for it in pl.get("items", [])]
        for vid, v in detalles(ids).items():
            sn, st = v["snippet"], v.get("statistics", {})
            pub = datetime.fromisoformat(sn["publishedAt"].replace("Z", "+00:00"))
            horas = (ahora - pub).total_seconds() / 3600
            if horas < EDAD_MINIMA_H:
                continue
            dur = duracion_s(v["contentDetails"].get("duration"))
            formato = "Short" if dur <= 180 else "Largo"
            vistas = int(st.get("viewCount", 0))
            filas.append({
                "channel": f"{c['nombre']} [{formato}]",
                "canal": c["nombre"], "nicho": canal_nicho[cid], "formato": formato,
                "suscriptores": c["subs"], "title": sn["title"], "views": vistas,
                "likes": int(st.get("likeCount", 0)), "comentarios": int(st.get("commentCount", 0)),
                "duration": dur, "publicado": sn["publishedAt"][:10],
                "vistas_por_hora": round(vistas / max(horas, 1), 1),
                "url": f"https://www.youtube.com/watch?v={vid}",
            })

    # 4) multiplo sobre la mediana del canal (por formato)
    por_canal = defaultdict(list)
    for f in filas:
        por_canal[f["channel"]].append(f)
    for vids in por_canal.values():
        med = statistics.median(v["views"] for v in vids) if len(vids) >= 4 else None
        for v in vids:
            v["mediana_canal"] = int(med) if med else None
            v["multiplo"] = round(v["views"] / med, 2) if med else None

    with open(os.path.join(SALIDA, "colectado.json"), "w", encoding="utf-8") as fh:
        json.dump(filas, fh, ensure_ascii=False, indent=1)
    outl = sorted((f for f in filas if f["multiplo"]), key=lambda f: -f["multiplo"])
    with open(os.path.join(SALIDA, "outliers.csv"), "w", newline="", encoding="utf-8-sig") as fh:
        campos = ["multiplo", "nicho", "formato", "canal", "title", "views", "mediana_canal", "suscriptores",
                  "vistas_por_hora", "likes", "comentarios", "duration", "publicado", "url"]
        w = csv.DictWriter(fh, fieldnames=campos, extrasaction="ignore")
        w.writeheader()
        w.writerows(outl)
    print(f"\n{len(filas)} videos de {len(canales)} canales. Cuota usada: ~{cuota} unidades.")


if __name__ == "__main__":
    main()
