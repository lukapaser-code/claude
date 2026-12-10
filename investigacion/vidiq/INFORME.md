# Shapeography: análisis del nicho con vidIQ (10/12/2026)

Datos sacados con el conector de vidIQ: auditoría pública del canal, canales parecidos, videos que superan el
promedio de su canal (outliers) en Shorts y largos, el análisis escena por escena de un Short competidor y
transcripciones. El canal no está conectado a vidIQ, así que solo se usaron datos públicos. Se gastaron ~55 de 150
créditos.

## 1. Dónde estamos
| Short | Vistas | Rendimiento (vidIQ) |
|---|---|---|
| Why does Russia own a piece of the EU? | 1,4 mil | 144× el primer video |
| Why did Russia sell Alaska? | 1,2 mil | 150× |
| Why are so many African borders straight? | 1,2 mil | 120× |
| Why is Chile so long and thin? | 10 | — |

El canal arrancó bien: YouTube ya le muestra cada Short a ~1.000 personas. El problema no es el alcance inicial.
El problema es que ningún video "pegó" para que lo siga empujando.

## 2. El competidor más parecido: Map Secrets (arrancó a fines de oct/2026)
- ~50 Shorts en 6 semanas (**2 por día**). 786 suscriptores, 1,16 M de vistas, +292 % de vistas en 30 días.
- Lo típico: 2–10 mil vistas por Short. Hits: *Why Does the Netherlands Have a Tail?* (414 mil), *Why Is Croatia Cut
  in Two?* (200 mil, es Neum), *Why Is Vietnam So Thin?* (114 mil). Más o menos 1 hit cada 15–20 videos.
- Comparación de los mismos temas:

| Tema | Map Secrets | Nosotros |
|---|---|---|
| Kaliningrado | 3,8 mil | 1,4 mil |
| Chile | 4,0 mil | 10 |
| Ceuta y Melilla | 9,1 mil | sin publicar |
| Lesoto | 20,2 mil | sin publicar |
| Gambia | 8,4 mil | sin publicar |

- Su fórmula de títulos: **la forma del país convertida en parte del cuerpo u objeto** (tail, finger, chimney, missing
  an arm, cut in two) + bandera + 🤔. Es muy visual y despierta curiosidad sin necesidad de saber geografía.
- Relación aproximada en este nicho: **~1 suscriptor cada 1.500 vistas.**

## 3. El mismo tema, 23 veces más vistas: WhyMap y Kaliningrado
*Stalin Took One of Germany's 10 Biggest Cities, and Russia Still Has It*: canal de 345 suscriptores, 33 mil vistas
en 1 día. Nuestro Kaliningrado: 1,4 mil. Diferencias, escena por escena:

| | WhyMap | Nosotros |
|---|---|---|
| Gancho (0–3 s) | "Stalin took one of Germany's 10 biggest cities, and Russia still has it." Tiene un villano, una cifra y algo que sigue pasando hoy. | "This piece of land between Poland and Lithuania belongs to Russia…" El "Why?" llega a los 8 s. |
| Cambio de imagen | cada **2 a 3,5 s** | cada ~7 s (una escena por frase) |
| Recursos | foto de archivo de Stalin con "WHY?", tanque 3D, barco que entra al puerto, **contador** que sube a 375.000, la región **cortada en dos** con un destello, **sellos** grandes ("STILL RUSSIAN", "NOT CONNECTED", "CUT OFF"), el nombre viejo tachado y reemplazado | colores, etiquetas, carita y globo |
| Sonido | un efecto por acción: tic-tac del contador, corte, sello, derrumbe, viento helado, crescendo | whoosh y pop |
| Datos | concretos: 375.000 habitantes, puerto libre de hielo, 350 km | buenos, pero más genéricos |
| Final | vuelve al mapa del principio (loop), sin pedir suscripción | "Follow for more" (ahí se iba la gente) |
| Duración | 50 s | 54 s |

## 4. Qué está rompiendo en el nicho (outliers de los últimos 3 meses)
- **Historia con protagonistas y giros** (1:10–1:25): *Why Couldn't the Ottomans Conquer Persia?* (30×),
  *Why the UAE Almost Had 9 Emirates* (41×, canal de 512 suscriptores), *How One War Changed Germany's Map
  Forever* (54×), *Spain and Portugal Split the World in Half* (11×). Los guiones tienen verbos de acción,
  personajes ("pretended to go hunting… instead, he took back Tabriz") y **cierran con una pregunta al espectador**
  ("Who really won?").
- **"What if"** de 16–20 s, puramente visuales: *What If These Countries Got Their Ideal Borders?* (189×).
- **Rarezas de forma**: *Why Utah Is Missing a Corner* (242 mil), *Countries That Almost Snap In Half*.
- **Antes y ahora**: *World Map: 1918 vs Now* (10,8×), *World Map: 1582 vs Now* (157 mil).
- **Enclaves imposibles**: *A piece of India inside Bangladesh inside India inside Bangladesh* (207 mil).
- **Videos largos**: los mapas de **"Every Year"** (*History of the World: Every Year 3400 BCE–2026*, 581 mil, 836×,
  canal de 2,7 mil suscriptores) y *Evolution of X (Map Animation)* son los que más rompen en formato largo.
  *Countries That No Longer Exist* (12×).
- Saturación: aparecieron decenas de canales nuevos de mapas con IA (la mayoría con 0–100 suscriptores). Gana el
  que tiene el mejor gancho y el mejor ritmo, no el que tiene la idea.

## 5. Camino a la monetización
- Shorts: 1.000 suscriptores + 10 M de vistas en 90 días. Con ~1 suscriptor cada 1.500 vistas, los 1.000
  suscriptores llegan con ~1,5 M de vistas. Los 10 M solo se alcanzan con varios hits.
- Largos: 1.000 suscriptores + 4.000 h. Un largo de 7 min que llega a 50 mil vistas con ~40 % de retención da
  ~2.300 h. **Los largos tipo "Every Year" / "Evolution" son el camino más corto a las horas.**
- Volumen: Map Secrets llegó a 1,16 M de vistas en 6 semanas con 2 Shorts por día. Con 1 por día y un hit cada
  ~15, los primeros hits llegan en 2–3 semanas.

## 6. Cambios que salen de esto (implementados el 10/12/2026)
1. Motor: `contadores` (cifra que sube con tic-tac), `sellos` (palabra grande que "cae" con impacto),
   `moviles` (barco/tanque/avión que viaja por una ruta), `cambios` (una región cambia de color a mitad de escena,
   con sonido de corte) y efectos de sonido sincronizados.
2. `revisar.py` avisa cuando pasan más de ~3,5 s sin que cambie nada en pantalla.
3. Guion: gancho con **protagonista + cifra + "todavía hoy"**, cerrar con una **pregunta** (no con "Follow"),
   datos concretos (habitantes, km, años).
4. Títulos: forma como parte del cuerpo ("tail", "finger", "cut in two") o villano + consecuencia actual
   ("Stalin Took…, and Russia Still Has It").
