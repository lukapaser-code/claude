# Canales de mapas, parte 2 (07/12/2026)

**Datos:** 35 canales nuevos y 828 videos, a partir de búsquedas de geopolítica, historia y mapas en inglés y español.
Se suma al estudio `../mapas_dic/`. El "múltiplo" es cuántas veces un video superó la mediana de su propio canal.
Las descripciones y los comentarios de los videos de referencia están en `refs.txt`.

## Canales nuevos para seguir

| Canal | Subs | Vistas típicas por Short | Qué hace |
|---|---|---|---|
| **GeoGlobeTales** | 2,1M | 3,3M | Historia con mapa y humor. "How America Bought Louisiana 🇺🇸🤯" (19M, 101 s), "Why Cow Became Beef" (9,5M) |
| **Iffy Atlas** | 7,5k | 170k | "What if" con datos reales: "What If Napoleon Came Back to Beat Britain?" (1,9M) |
| **Geo on the go** | 4,6k | 16k | "What If Russia Disappeared Tonight?" (850k, 54x), "This Country Is a 93.4% Perfect Circle" |
| **Geo Stat** | 0,5k | 11k | "Why You Can't Drive From Britain to Ireland 🇬🇧" (212k, 19x). Descripción con "The facts:" en lista |
| **Mapas que hablan** (español) | 2k | 3k | Comparaciones de tamaño: "Estado de México…" (215k, 80x), "México vs Texas" |
| **GeoFronteras** (español) | 7k | 52k | "Estos Países se Declararon la Guerra ⚔️😱" (744k) |
| **Borderlapse** | 2k | 34k | Fronteras que se mueven en el tiempo (530k en 32 s) |
| How Building Explained | 72k | 200k | Fuera del nicho, pero muestra cuánto rinde el "How X works" ilustrado (8M) |

## Lo que se repite en los ganadores

1. **Formato "What if…"** con consecuencias reales: Geo on the go, Iffy Atlas y Hayal, con 14x–54x.
   La gente comenta para corregir o proponer el próximo ("Which country should disappear next?").
2. **Humor en la edición y en la voz.**
   - Los comentarios más votados de GeoGlobeTales elogian la edición: *"Editing is fire, that Bonjour was hilarious"*
     y *"The way he pronounced the French words"*.
   - Hay diálogos de países: *"France: so you want to buy a swamp from us?"*
   - Confirma lo de los globos de diálogo y agrega algo nuevo: **efectos de sonido y frases en el idioma del país**
     ("Bonjour", "Nyet").
3. **Duración de 55 a 110 s** en los mejores; el de 19M dura 101 s.
4. **Descripciones con datos en lista** ("The facts:" con cifras y fuentes), como Geo Stat e Iffy Atlas.
   También sirven para responder a quien corrige en los comentarios.
5. **Comparaciones de tamaño** ("¿cuántas veces cabe Texas en México?"): son fáciles de hacer con nuestro motor.

## Fotos e imágenes

No pude ver los videos, así que no sé exactamente qué fotos usan. En este tipo de canal lo habitual son retratos
de personajes históricos (Napoleón, Jefferson), cuadros, fotos de época y fotos del lugar.

**Ya está en el motor (`motor.py`):**
- `fotos=[dict(src, t, d, pos)]`: tarjeta tipo polaroid con zoom lento y pie de foto. Oscurece el mapa detrás
  y suena un "pop".
- `retratos=[dict(src, ll, t)]`: retrato redondo con aro dorado, clavado en un punto del mapa (ej.: Moshoeshoe I
  en Thaba Bosiu), con su nombre.
- `fotos.py`: busca y baja de **Wikimedia Commons** solo imágenes de dominio público, CC0, CC BY o CC BY-SA
  (todas sirven para un canal monetizado). Guarda el autor y la licencia; `motor.creditos(video)` arma las
  líneas de crédito para la descripción.

**Falta:** Wikimedia está bloqueado en el entorno "Default". Hay que permitir `commons.wikimedia.org` y
`upload.wikimedia.org` en el entorno **"claude"** y trabajar desde ahí.

**Reglas:**
- Nada de capturas de Google Maps/Earth, fotos de Getty o de otros videos.
- Fotos de personas reales solo si son históricas y con licencia libre.
- Una o dos fotos por Short, en el momento clave ("This is Potsdam, July 1945"); el mapa sigue siendo el protagonista.

## Próximas pruebas

1. **"What if"** con datos reales, por ejemplo "What if the Andes didn't exist?" o "What if Kaliningrad
   joined Lithuania?".
2. **Fotos de época** en 2 de los 5 Shorts de la semana 2, para comparar retención contra los que no las tienen.
3. **70–90 s** en uno o dos Shorts.
4. **Comparación de tamaño en español o inglés:** "Argentina sobre Europa", "How many Uruguays fit in Brazil?".
