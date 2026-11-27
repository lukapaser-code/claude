# Canal "Leonida al Día" — fábrica de Shorts de GTA 6

- `guiones.py` — los 10 guiones (narración, texto en pantalla, animación). Edita aquí para hacer videos nuevos.
- `producir.py` — genera voz, música, animaciones y montaje → `salida/<id>/`.
- `PUBLICACION.md` — títulos, descripciones, etiquetas y calendario (`python generar_guia.py`).

## Cómo regenerar
```
pip install kokoro-onnx soundfile scipy pillow numpy   # y ffmpeg instalado
# modelo de voz (en la carpeta tts/):
#   https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/kokoro-v1.0.onnx
#   https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/voices-v1.0.bin
python producir.py              # los 10
python producir.py 02_dinero    # uno solo
VOZ=ef_dora python producir.py  # voz femenina (otra opción: em_santa)
```

Todo el arte (fondos, iconos, mapa ilustrativo) y la música se generan por código: no se usa material de Rockstar.
Fuente: Anton (licencia OFL, ver `fonts/OFL.txt`).

## Fuentes de los datos (consultadas el 27/11/2026)
- Fecha de lanzamiento: Rockstar Newswire — https://www.rockstargames.com/newswire/article/ak3ak31a49a221/grand-theft-auto-vi-is-now-set-to-launch-november-19-2026
- Ventas del día 1 ($3.790M, 32,5M reservas): Fox Business — https://www.foxbusiness.com/entertainment/grand-theft-auto-vi-shatters-entertainment-records-staggering-3-79b-debut
- 53M en una semana (estimación de Alinea): https://rockstarreport.com/news/gta-6-estimated-53-million-sales-first-week
- Trucos (91 misiones, 61 códigos, sin guardado ni trofeos): Infobae, LevelUp, 3DJuegos —
  https://www.infobae.com/tecno/2026/11/27/trucos-de-gta-6-lista-de-codigos-y-como-activarlos/ ,
  https://www.levelup.com/noticias/lista-completa-con-todos-los-cheats-oficiales-de-gta-6-como-desbloquear-e-introducir-los-trucos-para-conseguir-municion-infinita-dinero-y-mucho-mas/
- Dinero $100.000 en 10 min (almacén cerca de Hamlet): Vandal, Infobae —
  https://vandal.elespanol.com/noticia/2026329027/los-jugadores-de-gta-6-descubren-como-ganar-100000-dolares-en-apenas-10-minutos-gracias-a-un-curioso-truco/
- PC sin anunciar / rumores 2027 / port de fans cerrado: VGC — https://www.videogameschronicle.com/guide/gta-6-pc-version/ , https://shattered.io/gta-6-pc-march-2027-gamegpu-leak-zero-rockstar-confirmations-nov-25/
- Notas (99 crítica, 5,6 usuarios, 30 FPS, +600 tiendas): https://dotesports.com/gta/news/gta-6-review-roundup , https://tribune.com.pk/story/2641880/gta-6-user-score-falls-to-56-on-metacritic-amid-player-backlash
- Easter eggs y estatua de Manifest Canyon: https://comicbook.com/gaming/list/5-most-exciting-gta-6-easter-eggs-players-have-found-after-launch-day/ , https://gtaculture.com/guides/gta-6-secrets-and-mysteries
