"""Genera PUBLICACION.md (titulo, descripcion, etiquetas y guion de cada video)."""
from guiones import CANAL, VIDEOS

HORARIOS = ["Lun 18:00", "Mar 18:00", "Mié 18:00", "Jue 18:00", "Vie 18:00",
            "Sáb 12:00", "Sáb 19:00", "Dom 12:00", "Dom 19:00", "Lun 18:00"]
ORDEN = ["02_dinero", "01_trucos", "06_easter_eggs", "03_pc", "04_record",
         "07_misterio", "05_notas", "09_mapa", "08_jason_lucia", "10_resumen"]

por_id = {v["id"]: v for v in VIDEOS}
out = [f"# {CANAL} — 10 Shorts listos para subir\n",
       "Archivos de cada video en `salida/<id>/`: el `.mp4` (vertical 1080x1920), "
       "la miniatura `.jpg` y los subtítulos `.srt`.\n",
       "## Calendario sugerido (hora de Argentina)\n",
       "| # | Día | Video |", "|---|---|---|"]
for i, vid in enumerate(ORDEN, 1):
    out.append(f"| {i} | {HORARIOS[i-1]} | {por_id[vid]['titulo']} |")
out.append("")
for vid in ORDEN:
    v = por_id[vid]
    hashtags = " ".join("#" + t.replace(" ", "") for t in v["tags"][:3])
    gancho = v["escenas"][0]["voz"]
    out += [f"---\n\n## {v['titulo']}\n", f"`salida/{vid}/{vid}.mp4`\n",
            "**Descripción:**\n", "```",
            f"{gancho}",
            "",
            f"Todo lo nuevo de GTA 6 cada día en {CANAL.title()}. ¡Suscríbete!",
            "",
            "Datos según reportes publicados tras el lanzamiento (19/11/2026). Las cifras no oficiales se indican como estimaciones.",
            "Canal de fans, sin relación con Rockstar Games ni Take-Two.",
            "",
            f"{hashtags} #shorts #gta6",
            "```\n",
            f"**Etiquetas:** {', '.join(v['tags'])}\n",
            "**Guion:**\n",
            "| # | En pantalla | Narración |", "|---|---|---|"]
    for i, e in enumerate(v["escenas"], 1):
        out.append(f"| {i} | {e['texto']} | {e['voz']} |")
    out.append("")
open("PUBLICACION.md", "w", encoding="utf-8").write("\n".join(out))
print("PUBLICACION.md generado")
