"""
Investigador de tendencias de YouTube (nichos de GTA VI)

Uso:
  1) pip install requests
  2) Definir la clave:   export YOUTUBE_API_KEY="tu_clave"      (Windows: set YOUTUBE_API_KEY=tu_clave)
     (o, en Claude Code en la nube, un network secret para www.googleapis.com con X-Goog-Api-Key)
  3) python youtube_trends.py

Genera 'tendencias_gta6.csv' con los videos cortos mas fuertes de los ultimos
DIAS dias, ordenados por vistas por hora, e imprime un resumen por consola.
"""
import csv
import os
import re
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone

import requests

API_KEY = os.environ.get("YOUTUBE_API_KEY")
BASE = "https://www.googleapis.com/youtube/v3"

# ---- Configuracion (editala a gusto) ----
DIAS = 7                      # ventana de tiempo
REGION = "AR"                 # pais
IDIOMA = "es"                 # idioma de relevancia
MAX_POR_BUSQUEDA = 50         # maximo permitido por la API
ARCHIVO_SALIDA = "tendencias_gta6.csv"
NICHOS = {
    "curiosidades": ["GTA 6 curiosidades", "GTA 6 cosas que no sabias"],
    "secretos": ["GTA 6 secretos", "GTA 6 easter eggs"],
    "dinero": ["GTA 6 como ganar dinero", "GTA 6 dinero rapido"],
    "mapa": ["GTA 6 mapa", "GTA 6 Vice City"],
    "noticias": ["GTA 6 noticias", "GTA 6 actualizacion"],
    "policia_ia": ["GTA 6 policia", "GTA 6 IA"],
}
# Costo aprox. de cuota: 100 unidades por busqueda (limite gratis diario: 10.000).
# Con la config por defecto: 12 busquedas = ~1.200 unidades por ejecucion.
# -----------------------------------------


def get(endpoint, **params):
    # Con YOUTUBE_API_KEY la clave va en la URL; sin ella se asume que el entorno
    # (proxy con "network secret") agrega el encabezado X-Goog-Api-Key.
    if API_KEY:
        params["key"] = API_KEY
    try:
        r = requests.get(f"{BASE}/{endpoint}", params=params, timeout=30)
    except requests.RequestException as e:
        sys.exit(f"Error de red al llamar a la API: {e}")
    if r.status_code in (401, 403) and not API_KEY:
        sys.exit("La API rechazo la llamada: falta la clave. Define YOUTUBE_API_KEY "
                 "o agrega un network secret para www.googleapis.com (X-Goog-Api-Key).")
    if r.status_code != 200:
        sys.exit(f"Error de la API ({r.status_code}): {r.text[:300]}")
    return r.json()


def buscar_ids(query, desde_iso):
    data = get(
        "search",
        part="snippet",
        q=query,
        type="video",
        order="viewCount",
        videoDuration="short",  # menos de 4 minutos
        publishedAfter=desde_iso,
        regionCode=REGION,
        relevanceLanguage=IDIOMA,
        maxResults=MAX_POR_BUSQUEDA,
    )
    return [it["id"]["videoId"] for it in data.get("items", []) if "videoId" in it.get("id", {})]


def en_lotes(lista, n=50):
    for i in range(0, len(lista), n):
        yield lista[i : i + n]


def main():
    if not API_KEY:
        print("YOUTUBE_API_KEY no definida: se usara la clave del entorno (X-Goog-Api-Key).")

    ahora = datetime.now(timezone.utc)
    desde = (ahora - timedelta(days=DIAS)).strftime("%Y-%m-%dT%H:%M:%SZ")

    # 1) Buscar videos por nicho
    nicho_de = {}  # videoId -> nicho
    for nicho, consultas in NICHOS.items():
        for q in consultas:
            for vid in buscar_ids(q, desde):
                nicho_de.setdefault(vid, nicho)
    ids = list(nicho_de)
    print(f"Videos encontrados: {len(ids)}")
    if not ids:
        return

    # 2) Detalle de cada video
    videos = {}
    for lote in en_lotes(ids):
        data = get("videos", part="snippet,statistics", id=",".join(lote))
        for it in data.get("items", []):
            videos[it["id"]] = it

    # 3) Suscriptores de cada canal
    canales = {v["snippet"]["channelId"] for v in videos.values()}
    subs = {}
    for lote in en_lotes(list(canales)):
        data = get("channels", part="statistics", id=",".join(lote))
        for it in data.get("items", []):
            st = it.get("statistics", {})
            subs[it["id"]] = None if st.get("hiddenSubscriberCount") else int(st.get("subscriberCount", 0))

    # 4) Metricas
    filas = []
    for vid, v in videos.items():
        sn, st = v["snippet"], v.get("statistics", {})
        publicado = datetime.fromisoformat(sn["publishedAt"].replace("Z", "+00:00"))
        horas = max((ahora - publicado).total_seconds() / 3600, 1)
        vistas = int(st.get("viewCount", 0))
        likes = int(st.get("likeCount", 0))  # puede faltar si el canal oculta los likes
        s = subs.get(sn["channelId"])
        filas.append(
            {
                "nicho": nicho_de[vid],
                "titulo": sn["title"],
                "canal": sn["channelTitle"],
                "suscriptores": s if s is not None else "",
                "vistas": vistas,
                "likes": likes,
                "horas_publicado": round(horas, 1),
                "vistas_por_hora": round(vistas / horas, 1),
                # Si es alto, el video rindio mucho mas que el tamano del canal (outlier)
                "vistas_por_suscriptor": round(vistas / s, 2) if s else "",
                "url": f"https://www.youtube.com/watch?v={vid}",
            }
        )
    if not filas:
        print("La API no devolvio detalles de ningun video.")
        return
    filas.sort(key=lambda f: f["vistas_por_hora"], reverse=True)

    with open(ARCHIVO_SALIDA, "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.DictWriter(fh, fieldnames=list(filas[0].keys()))
        w.writeheader()
        w.writerows(filas)

    # 5) Resumen
    print("\nPromedio de vistas por hora segun nicho:")
    por_nicho = {}
    for f in filas:
        por_nicho.setdefault(f["nicho"], []).append(f["vistas_por_hora"])
    for n, vals in sorted(por_nicho.items(), key=lambda x: -sum(x[1]) / len(x[1])):
        print(f"  {n:14s} {sum(vals)/len(vals):10.1f}   ({len(vals)} videos)")

    print("\nTop 15 por vistas/hora:")
    for f in filas[:15]:
        print(f"  [{f['nicho']}] {f['vistas_por_hora']:>9} v/h  {f['titulo'][:70]}  ({f['canal']})")

    palabras = Counter()
    for f in filas[:50]:
        for p in re.findall(r"\w{4,}", f["titulo"].lower()):  # \w ya incluye acentos y ñ
            palabras[p] += 1
    print("\nPalabras mas repetidas en los titulos top:")
    print("  " + ", ".join(f"{p} ({c})" for p, c in palabras.most_common(15)))
    print(f"\nListo: se guardo {ARCHIVO_SALIDA}")


if __name__ == "__main__":
    main()
