# Canales de mapas: qué está funcionando (estudio del 07/12/2026)

**Datos:** 32 canales de mapas, geografía e historia (en inglés, español, hindi e indonesio), con sus últimos ~30
videos cada uno: 856 videos en total. Los canales salieron de búsquedas de los últimos 30 días. El "múltiplo" es
cuántas veces superó un video a la mediana de su propio canal. Datos crudos en `outliers.csv`; descripciones y
comentarios de los 12 mejores en `refs.txt`.

**Límite:** desde el contenedor no se pueden ver miniaturas ni videos de YouTube (están bloqueados). Lo visual
se dedujo de descripciones, etiquetas y comentarios, que lo describen bastante bien, pero no es lo mismo que
verlo. Para confirmarlo hacen falta capturas.

## Los que más rinden (Shorts)

| Múltiplo | Vistas | Canal (subs) | Video | Duración |
|---|---|---|---|---|
| 303x | 4,0M | Scribble Atlas (3k) | Portugal Swore Goa Wasn't a Colony. It Had Just Changed the Word 🇵🇹🇮🇳 | 116 s |
| **223x** | **11,7M** | Nikhil Panwar (19k) | **Why Chile Is So Long & Narrow 🇨🇱** | 65 s |
| 196x | 1,1M | ByTheMap (2k) | How One of History's Largest Empires Became Iran 🇮🇷 | 60 s |
| 147x | 0,8M | ByTheMap | How America 🇺🇸 Got Its Land From Britain, France, Mexico and Russia | 59 s |
| 48x | 0,6M | Scribble Atlas | Stalin Offered Finland Twice the Land. Finland Wouldn't Sign 🇫🇮 | 103 s |
| 32x | 3,0M | Had I Known (6k) | Can Countries Roll Down a Hill (Roundest city) | 68 s |
| 21x | 2,5M | Más Allá del Mapa (17k) | ¿Cuál es el país más difícil de conquistar en Sudamérica? | 87 s |
| 16x | 86k | ByTheMap | Afghanistan's Weirdest Border, Explained 🇷🇺 Vs 🇮🇳 | 56 s |

**El tema de nuestro piloto (Chile) hizo 11,7M en un canal chico.** El nicho y el tipo de tema están validados.
Lo que cambia es el envoltorio.

## Diferencias con lo nuestro

1. **Los países son personajes que hablan.** Es la diferencia más grande.
   - Scribble Atlas aclara en cada descripción: *"Cartoons are dramatizations. The countries' lines are our own
     wording of the positions each side took."*
   - En el Chile de 11,7M, varios de los comentarios más votados citan un chiste del video: *"Dude where is my
     ocean"* (Bolivia hablando).
   - El chiste del país-personaje es lo que la gente comenta y comparte. Nosotros teníamos solo narrador y mapa.
2. **Banderas.**
   - Had I Known rellena cada país "wearing its flag".
   - El 32 % de los títulos ganadores lleva emoji de bandera, contra el 23 % del total.
   - Nosotros teníamos colores planos y títulos sin emoji.
3. **Duración.** La mediana de los ganadores es de **72 s**; la de todos los Shorts del nicho, 64 s. Los
   nuestros duran 42–56 s. Scribble Atlas hace 100–116 s y le va muy bien.
4. **Títulos.** Además del "Why…?", funcionan las frases con giro (*"X Swore… It Had Just Changed the Word"*) y
   el formato *"How X Became Y"* con mapa en el tiempo (ByTheMap).
5. **Preguntas para comentar.** Más Allá del Mapa fija un comentario con una pregunta (*"¿Estás de acuerdo con
   el podio?"*) y tiene cientos de respuestas. Los temas con orgullo nacional o debate (Goa, Irán, Uruguay)
   explotan en comentarios.

## Qué cambié en la semana 1 (v2)

- **Banderas:** el protagonista va relleno con su bandera, con el brillo naranja de la marca. Los países
  secundarios llevan la bandera tenue para que no compitan. `banderas=True` en el video.
- **Ojos estilo countryball** que parpadean sobre el protagonista (`caras`).
- **Globos de diálogo** con un chiste corto que resume la posición del país, más un "pop" de sonido (`dice`):
  - Kaliningrado: *"Hi! I'm Russia too."* / *"Wait… where did everyone go?"*
  - África: *"Just use a ruler."* / Egipto: *"My borders? Pure geometry."* / OUA: *"Keep them. Fewer wars."*
  - Gambia: *"I'm basically a river."* / *"\"Temporary\"… since 1889."*
  - Lesoto: *"Yes, I'm a whole country."* / *"My lowest point: 1,400 m up."*
  - Marruecos: *"We still want them back."*
- **Títulos con emoji de bandera** y un **comentario fijado con pregunta** (en `PUBLICAR_SEMANA1.md`).
- En la descripción, la aclaración de que los globos son dramatizaciones, igual que Scribble Atlas.

## Próximas pruebas (semana 2)

- **Duración:** un Short de 70–90 s con una historia más larga, para comparar retención contra los de 50 s.
- **Formato "How X became Y":** el mapa cambiando por años (por ejemplo, cómo Brasil llegó a hablar portugués).
- **Ranking:** un formato tipo podio con pregunta final ("¿el país más difícil de conquistar?").
- **Temas con debate**, pero con datos verificados y neutrales.
