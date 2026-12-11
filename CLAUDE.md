# Proyecto: canales de YouTube hechos con IA

El usuario habla en español rioplatense (voseo). Respondé en español; los videos del canal principal van en inglés.

## Canal principal: Shapeography (@Shapeography)
Shorts de historia y geografía con mapas animados ("Why is Chile so long?"). Canal UCubrQWsY-XvyoJXLXmEA5uA, país AR.
Todo vive en `canal_mapas/`. **Para hacer videos nuevos usá la skill `shapeography`** (`.claude/skills/shapeography/`).
- `CANAL.md`: guía del canal (marca, paleta, fórmula, calendario, banco de temas). Es la fuente de verdad.
- `motor.py`: motor de Shorts (guion → MP4). `piloto_chile.py`: módulo base (cámara, dibujo, voz, subtítulos).
- `semana1.py`: ejemplo completo de 5 Shorts. `PUBLICAR_SEMANA1.md`: ejemplo de guía de publicación.
- `marca.py` → `marca/`: avatar, banner, marca de agua, miniaturas. `zona_segura.py`: revisa un cuadro.
- `data/`: Natural Earth (ver `data/FUENTES.md`). Salida en `canal_mapas/salida/` (no va a git).

## Preparar un contenedor nuevo
`bash canal_mapas/instalar.sh` (pip, fuentes, voz Kokoro ~350 MB, relieve). El entorno **"claude"** del usuario lo
corre solo al arrancar y permite naciscdn.org (relieve). En el entorno "Default" el relieve no baja (403).
**Relieve sombreado: el código está probado con un ráster sintético, no con el real.** La primera vez que exista
`canal_mapas/data/relieve/SR_50M.tif`, revisar cuadros (Andes, Lesoto) y ajustar `fuerza` en `motor.capa_relieve`.

## Lecciones aprendidas (no repetir errores)
- **Zona segura de Shorts, medida en el iPhone del usuario:** nada importante en y<340 (barra de arriba), y>1500
  (textos de abajo), 100 px de cada costado, ni x>850 con y entre 860 y 1500 (botones). Títulos en y≈450, ≤780 px.
- **Subtítulos:** franja propia, última línea en y=1440, centro x=470, ≤680 px, 3 palabras, fondo oscuro.
  Si suben más se pisan con las etiquetas del mapa (pasó); si bajan, los tapa la interfaz (pasó).
- **El primer cuadro es la miniatura del Short:** portada de 0,5 s con 2 líneas grandes. Sin eso salía "0 km".
- **No subir el `.srt`** en los Shorts: ya tienen subtítulos grabados y se ven duplicados.
- **Revisar cuadros** con `SOLO_FRAMES=2,10,25 python semana1.py <id>` (PNG en `salida/tmp/<id>/`) y pasarlos por
  `zona_segura.py` antes de renderizar todo. Las etiquetas del mapa no deben tocar el título ni entre sí.
- **No puedo escuchar el audio.** Nombres raros se escriben fonéticos en `voz_tts` y se avisa al usuario cuáles revisar.
- **Datos:** verificar cada dato con una fuente seria antes de escribir el guion; listar fuentes en la descripción.
  Descartar mitos populares (ej.: "la frontera de Gambia es el alcance de un cañón").
- Las fronteras rectas o compartidas salen de los datos (`motor.frontera_comun`), no a mano.
- Cada video tiene tema, guion y animaciones propios (política de YouTube de contenido no auténtico / repetitivo).
- **Voces guardadas:** el archivo de voz lleva una huella del texto (`motor.ruta_voz`). Antes se guardaba por número
  de escena y, al insertar escenas, quedaban voces desfasadas (pasó en el largo).
- **Render:** `producir` parte cada video en 4 tramos en paralelo. Un Short tarda ~6 min; el largo de 6 min, ~1 h.
  Para esperar un render largo, lanzarlo en segundo plano con timeout alto (si no, se corta y el MP4 queda roto).
- **Retención real (Kaliningrado, CSV de Studio 09/12/2026, 54 s):** 1,4 mil vistas, 59,9 % se quedó a mirar.
  Por tramo: 0–4 s 113→108 % (el gancho anda bien y hay repeticiones); 4–9 s 108→84 % (la frase del gancho es larga y
  el "Why?" llega recién a los 6 s); 9–28 s 84→50 % (bloque de historia con la misma cámara: ~1,8 puntos por segundo);
  28–51 s 50→40 % (~0,45 puntos por segundo, bien); 51–54 s 40→17 % ("Follow for more").
  Reglas: el "Why?" o la promesa en ≤ 3 s, **sin escena FOLLOW**, cerrar con un remate que haga loop, y una cámara
  nueva o `cam_fin` en cada escena. 28 % del público fue de Rusia: el tema atrae al país protagonista.
- **Ritmo (estudio vidIQ, `investigacion/vidiq/INFORME.md`):** los Shorts que explotan en el nicho cambian algo en
  pantalla cada 2–3,5 s. Motor: `sellos`, `contadores`, `moviles`, `cambios` (con sonido). `revisar.py` avisa huecos.
- **Apertura (vidIQ, 11/12/2026):** primera escena `pantalla` con la rareza en una línea, sin nombre de país ni
  "hoy vamos a ver", sobre el mapa oscuro con solo el protagonista iluminado (`foco`, también en la portada).
  Después entra el mapa a color. Ejemplos: `semana5.py`, `semana3.py`, Lesotho en `semana1.py`.
- **Kit infográfico (GeoGlobeTales, 11/12):** `relleno="rayado"`, `rotulos` (nombre 3D sobre la región), `paneles`
  (pantalla partida), `tablero` (recortes a escala real) y `poblar`. Ver `demo_kit.py`. Temas "diferencia entre X e Y".
- **Mapa satelital nítido:** en el entorno "Default" solo hay la textura de 4096 px (borrosa en acercamientos). En el
  entorno "claude", `instalar.sh` baja Natural Earth NE1_HR (21600 px) y el motor lo usa solo: renderizar ahí.
- **Antes de renderizar, `python revisar.py semanaN.py`** (identidad propia de cada video para la monetización,
  variedad visual, relleno de IA y pronunciación). Cada video lleva `formato=`; rotar formatos.
- **Antimeridiano:** la cámara no da la vuelta en 180°. Para Alaska/Bering, copiar los anillos rusos 360° al oeste
  (ver `semana2.py`, `_aliases`).

## Videos largos (16:9)
`FORMATO=horizontal` antes de importar el motor (ver `largo1.py`). Formato que rinde a 6–9 min: **lista** de 5–10 casos
(ver `investigacion/mapas_largos/INFORME.md`). Llevan miniatura propia 1280×720 (`miniatura_largo1.py`), capítulos en
la descripción y pantalla final arriba. Primeros planos de < 300 km: `estilo="vector", banderas=False` (la textura
satelital de 4096 px se ve borrosa y las banderas tapan todo).

## YouTube Data API
La clave la inyecta el proxy como header `X-Goog-Api-Key` para www.googleapis.com (secreto de red del entorno).
Nunca pedir claves por chat. `investigar_nichos.py` y `youtube_trends.py` la usan así. youtube.com y las
imágenes de ytimg están bloqueados desde el contenedor: para ver un video, pedir capturas o el MP4.
La retención (en qué segundo se va la gente) no sale con la API pública: pedir captura/CSV de YouTube Studio
y usar la skill `yt-retention`.

## Otros
- `canal_gta6/`: primer intento (Shorts en español sobre GTA 6, motor PIL). Pausado.
- `investigacion/`: estudios de nichos y outliers. `.claude/skills/`: HyperFrames y yt-* (MIT, Jake Schincariol).
- Skill `watch` (`.claude/skills/watch/`, MIT, Bradley Bonanno, de github.com/bradautomates/claude-video): mira un
  video (cuadros + transcripción). Acá anda con MP4 locales (los nuestros o los que mande el usuario) usando
  `--engine local`; con links de YouTube falla porque youtube.com está bloqueado. Sin Whisper ni clave de Gemini.
- No subir ni reutilizar videos de otros creadores: se analizan, no se copian.
- Rama de trabajo: `claude/youtube-gta6-trends-sooyeb`.
