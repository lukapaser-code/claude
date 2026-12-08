# Videos largos de mapas (4–20 min): cómo rinden (08/12/2026)

**Datos:** 621 videos de 4 a 20 minutos publicados en los últimos 120 días, de 534 canales, a partir de 8 búsquedas en
inglés sobre mapas, fronteras y geopolítica (`buscar.py`, datos en `videos.json`). El "múltiplo" compara cada video con la
mediana de los videos largos (más de 3 minutos) de su propio canal. Se suman los 213 videos largos de los estudios
`../mapas_dic/` y `../mapas_dic2/`.

## Lo que rinde a 5–9 minutos

| Múltiplo | Vistas | Canal (subs) | Video | Duración |
|---|---|---|---|---|
| 38x | 2,1M | Glore (323k) | Shortest Borders Between Countries | 8:11 |
| 11x | 590k | Glore | Craziest Borders Between Countries | 8:07 |
| 11x | 203k | The Sniffy (1,5k) | The Strangest Countries That Don't Exist | 8:51 |
| 97x | 37k | Geografías Silenciosas (2,4k) | ¿Por qué los países tienen formas tan raras? | 8:07 |
| 80x | 24k | Más Allá del Mapa (17k) | ¿Por qué existe Uruguay? El país que NADIE firmó 🇺🇾 | 8:06 |
| 116x | 9k | Country by Country (36) | WHY UKRAINE BORDERS LOOK LIKE THAT \| MAP EXPLAINED | 8:37 |
| 10x | 332 | The Empty Atlas (6) | Why Does This Tiny Country Exist? (The Gambia) | 6:47 |

1. **El formato lista gana.** Los videos con más vistas en esta duración recorren 5 a 20 casos ("Shortest Borders",
   "Craziest Borders", "Strangest Countries"). Cada caso es un mini-Short, así que la gente no se aburre y siempre
   espera "el próximo".
2. **Un tema largo también funciona si es "por qué existe X"** (Uruguay, Ucrania), con historia y capítulos.
3. **Descripción con resumen + capítulos.** Glore abre con "one is barely 150 meters!" y The Sniffy con 4 frases
   que adelantan los casos más raros. Country by Country y CartoTales ponen capítulos con cada caso.
4. **Cuidado con las expectativas:** en canales chicos, el video largo típico tiene pocas vistas (mediana ~270 en la
   búsqueda). Los Shorts traen gente nueva y el video largo retiene a los suscriptores; Glore hace 266k de mediana
   en Shorts contra 55k en largos. El largo suma porque cuenta mucho más tiempo de visualización por persona.
5. **Duración:** los que rinden están entre 6:30 y 9 minutos. No hace falta llenar: mejor 6 minutos densos.

## Qué cambié para hacer el primero

- **Formato horizontal 16:9** en el motor (`FORMATO=horizontal`): títulos arriba, subtítulos abajo, carteles y
  globos dentro de la pantalla.
- **Render en paralelo:** antes un video usaba un solo núcleo (Alaska tardó 25 min). Ahora se parte en 4 tramos.
- **Voces con huella del texto:** antes, si se cambiaba un texto, podía quedar la voz vieja guardada.
- **Primer video largo:** "8 Places Cut Off From Their Own Country" (6:00), en formato lista con cuenta regresiva.
  Repite dos lugares nuestros (Kaliningrado) y suma 7 nuevos.

## Qué mejorar después (para los Shorts también)

- **Fotos reales** del lugar (Point Roberts, Büsingen, Llívia) desde Wikimedia: hace falta el entorno "claude".
- **Mapa satelital de alta resolución** (NE1, 21600 px): los acercamientos de menos de 300 km se ven borrosos con
  la textura actual. Por eso los primeros planos van en estilo vector (`estilo="vector"`, `banderas=False`).
- **Retención:** cuando el video tenga una semana, pedir la curva de YouTube Studio y ver en qué número se va la
  gente (skill `yt-retention`).
