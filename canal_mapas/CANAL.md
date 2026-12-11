# SHAPEOGRAPHY — guía del canal

**Nombre:** Shapeography · **Handle:** @Shapeography (libre al 28/11/2026; reservalo YA)
**Lema:** *Why the world looks the way it does*
**Idioma:** inglés · **Nicho:** historia y geografía explicadas con mapas animados
**Alternativa si lo toman:** @Mapquisitive (también libre)

Archivos de marca en `marca/`:

| Archivo | Uso | Dónde se sube |
|---|---|---|
| `avatar_800.png` | Foto de perfil | Studio → Personalización → Branding → Imagen |
| `banner_2560x1440.png` | Banner | Studio → Personalización → Branding → Banner |
| `banner_guia_zona_segura.png` | Solo para revisar qué se ve en el celular (no subir) | — |
| `marca_agua_150.png` | Marca de agua del video | Branding → Marca de agua (mostrar "todo el video") |
| `pantalla_final_1920x1080.png` | Últimos 10 s de los videos largos | Fondo de la pantalla final |
| `mini_chile.png` | Miniatura modelo (videos largos) | Al subir cada video |
| `paleta.png` | Colores de la marca | Referencia |

---

## 1. Armar el canal (paso a paso, ~30 min)

1. Creá una **cuenta de Google nueva** solo para el canal (no uses la personal).
2. En youtube.com → **Crear un canal** → nombre **Shapeography**, handle **@Shapeography**.
3. **Verificá el teléfono** en youtube.com/verify. Sin esto no podés subir miniaturas propias ni videos de más de 15 min.
4. Activá la **verificación en 2 pasos** de la cuenta (la pide el Programa de Socios).
5. Studio → **Personalización**:
   - **Branding:** avatar, banner y marca de agua (tabla de arriba).
   - **Información básica:** pegá la descripción de la sección 2, las palabras clave y el país.
   - **Diseño:** tráiler para no suscriptores = el mejor Short. Secciones: *Shorts*, *Popular*, y las listas de la sección 3.
6. Studio → **Configuración → Canal → País:** poné tu país real (Argentina). No afecta lo que paga
   YouTube por vista (eso depende de dónde está el público) y tiene que coincidir con AdSense.
7. Studio → **Configuración → Valores de subida predeterminados:** idioma inglés, categoría
   *Education*, y pegá el bloque de descripción base (sección 5).

## 2. Textos del canal (copiar y pegar)

**Descripción (About):**
```
Why is Chile so long? Why does Russia own a piece of Europe? Why are Africa's borders so straight?

Shapeography explains the stories behind the shapes on the map: borders, coastlines, mountains, wars and treaties that made the world look the way it does. Short, animated and fact-checked.

New Shorts every weekday. A deeper map story every week.

Map data: Natural Earth (public domain). Narration uses an AI voice; research and scripts are fact-checked.
```

**Palabras clave del canal:**
`geography, maps, history, borders, map explained, why is, geopolitics, countries, animated maps, world map, shapeography`

**Links:** ninguno al principio (después: Patreon o membresías).

## 3. Listas de reproducción

| Lista | Qué va |
|---|---|
| **Why Is It Shaped Like That?** | Formas de países (Chile, Italia, Gambia…) |
| **Strange Borders** | Enclaves, exclaves, fronteras raras |
| **Map Stories** | Videos largos de 8–12 min |
| **Quick Map Facts** | Todos los Shorts |

## 4. Estética (reglas fijas)

**Paleta**

| Nombre | Hex | Uso |
|---|---|---|
| Ocean | `#0A1A2B` | Fondo, océano |
| Deep | `#06101C` | Degradado del fondo |
| Land | `#1E2B38` | Países neutros |
| Edge | `#3A4B5C` | Bordes de países, grilla |
| **Signal** | `#FF5A36` | EL país protagonista (uno solo por escena), con brillo |
| **Gold** | `#FFC845` | Datos y medidas: reglas, km, fechas, flechas |
| Cream | `#F2D9B3` | Montañas, relieve, texto secundario |
| Blue | `#4AA3DF` | Países secundarios y agua destacada |
| Extras | `#2BB673` verde · `#8E6CFF` violeta | Otros países cuando hay 3 o más |

**Tipografías** (gratis, licencia OFL, en `fonts/`):
- **Anton:** títulos y miniaturas, siempre en MAYÚSCULAS.
- **Barlow Bold / SemiBold:** subtítulos, etiquetas del mapa y textos chicos.

**Reglas de movimiento**
- Todo es un mapa real (Natural Earth). Nada de mapas inventados ni fotos de stock.
- La cámara siempre se mueve: pan o zoom suave entre escenas, nunca un corte en seco sobre el mapa.
- **Un solo protagonista en naranja por escena.** Si todo brilla, nada brilla.
- Los datos aparecen *dibujándose* (la regla mide, la frontera se traza, el contador sube).
- Subtítulos grandes en Barlow: blanco, y la segunda línea en dorado.
- **Zona segura de Shorts** (medida en iPhone): nada importante en los 340 px de arriba, en los 420 px de abajo,
  en los 100 px de cada costado (el celular recorta) ni a la derecha de x=850 entre y=860 e y=1500 (botones).
  Títulos centrados en y≈450, máximo 780 px de ancho; subtítulos en su propia franja: última línea en y=1440, centrados en x=470, máximo 680 px, 3 palabras, fondo oscuro.
  Revisar con `python zona_segura.py frame.png salida.png`.
- Barra de progreso dorada arriba. Sin etiqueta de canal (la tapa la barra de YouTube).
- **Países-personaje (desde el 07/12, ver `investigacion/mapas_dic/INFORME.md`):** el protagonista va con su
  bandera (`banderas=True`), ojos que parpadean (`caras`) y 1–2 globos de diálogo por video (`dice`) con un chiste
  corto que resuma la posición real del país. Los globos son dramatizaciones: decirlo en la descripción.
  El brillo naranja sigue marcando al protagonista. Los países con color de significado ("grey", "red") no llevan bandera.
- **Estilo satelital (desde el 07/12, tras ver capturas de WorldJike):** `estilo="satelite"` en el video. Mapa de
  colores naturales con fronteras blancas finas; solo el protagonista lleva bandera y brillo dorado; carteles con
  línea (`carteles`), flecha curva blanca (`curvas`), anillos que laten (`anillos`) y arcos entre lugares (`arcos`).
  Subtítulos karaoke: una línea grande en itálica, la palabra que se dice en dorado. Crédito en la descripción:
  "Satellite map texture: Solar System Scope (CC BY 4.0)." En los acercamientos (< 1000 km) la textura de 4096 px
  se ve borrosa: en el entorno "claude" bajar Natural Earth NE1_HR (dominio público, 21600 px).
- **Recursos de GeoGlobeTales (07/12):** insignias hexagonales con brillo e ícono blanco (`iconos`, Twemoji CC BY 4.0),
  banderas que flamean con sombra tipo sticker (automático en `estilo="satelite"`), países secundarios con color
  fuerte y brillo, marcas con punto + línea + nombre y recuadro punteado opcional (`marcas`), retratos en círculo
  con aro blanco o silueta misteriosa (`retratos`, `silueta=True`). Crédito: "Icons: Twemoji (CC BY 4.0)."
- **Kit infográfico (11/12, capturas de GeoGlobeTales "The Difference Between Asia's Regions", 85 mil likes y
  3 mil comentarios):** relleno translúcido con rayas diagonales y borde blanco que brilla (`relleno="rayado"`), el
  nombre de la región gigante en 3D encima de la región en vez de un título fijo arriba (`rotulos`, con `signo="?"`
  para una pregunta), pantalla partida con cortes blancos en diagonal para comparar 2 o 3 cosas (`paneles`), tablero
  azul tipo plano con figuras recortadas del satélite a la misma escala real (`tablero`: tamaños reales y rankings)
  y muñequitos que llenan una región para mostrar población (`poblar`). Ejemplo en `demo_kit.py`.
  Lo que hace que ese video explote: tema de "diferencia entre X e Y" (se busca mucho y genera discusión en los
  comentarios: "¡Afganistán es Asia Central!"), cada región con su color y su nombre gigante, y un dato con número
  por escena. Tomamos las técnicas, no el video: tema, guion y animaciones propios.
- **Fotos (desde el 07/12):** 1–2 por Short en el momento clave, como tarjeta polaroid (`fotos`) o retrato en el
  mapa (`retratos`). Solo de Wikimedia Commons con licencia libre, vía `python fotos.py`; créditos en la
  descripción con `motor.creditos(video)`. Nunca capturas de Google Maps/Earth, Getty ni de otros videos.

**Voz:** Kokoro "am_michael" (inglés de EE. UU.), velocidad 1.05. Tono de documental: tranquilo, sin gritar.
**Música:** pad/synth suave al 16% que baja cuando habla la voz. Whoosh en cada cambio de escena.

## 5. Fórmula de cada video

**Short (55–70 s, vertical)**
1. **0–2 s, apertura (vidIQ, 11/12/2026):** la rareza en UNA línea, sin nombre de país y sin "hoy vamos a ver"
   ("This country has a tail.", "A whole country, trapped inside another."). Se ve en letras grandes sobre el mapa
   oscuro con solo la forma protagonista iluminada (`pantalla` + `foco`, igual que la portada). Después entra el
   mapa a todo color y llega el "Why?". Nunca empezar con "Hi" ni con el nombre del canal.
2. **3–10 s:** una comparación que haga *ver* la escala (por ejemplo, Chile sobre Europa).
3. **10–50 s:** 2–3 causas, cada una con su animación (geografía → tratado → guerra).
4. **50–60 s:** remate de una frase que responde la pregunta del gancho.
5. **Sin "Follow for more" al final** (09/12/2026). En el de Kaliningrado se fue ~25 % del público en esos 4 s.
   El remate tiene que enganchar con la primera frase para que el video vuelva a empezar (loop). La pregunta va en
   el comentario fijado.
6. **Que la imagen nunca quede quieta:** cada escena con otra cámara o con `cam_fin`.
7. **Algo nuevo en pantalla cada 2–3,5 s** (lo que hacen los Shorts que explotan, ver
   `investigacion/vidiq/INFORME.md`): sellos ("STILL RUSSIAN"), contadores que suben, íconos que se mueven por una
   ruta, cambios de color, etiquetas que aparecen. Cada uno trae su efecto de sonido.

**Rotación de formatos (para que cada video tenga identidad propia y no parezca hecho en serie):**
cada video lleva `formato=` y se alterna entre `pregunta` (un lugar: "Why is X like this?"), `historia` (un hecho
contado como relato), `patron` (algo que se repite en muchos lugares), `comparacion` (dos lugares o dos épocas) y
`lista` (ranking). Nunca 3 seguidos del mismo y como máximo 1 lista cada 5 Shorts. Cada uno con su propia primera
frase (nada de abrir siempre con "Why..." o "Five countries...").

**Antes de renderizar:** `python revisar.py semanaN.py`. Avisa:
- formato o arranque repetidos;
- gancho lento;
- imagen quieta o escenas que solo pintan países (mínimo 6 recursos visuales por video: flechas, líneas, ríos,
  marcas, íconos, costas, textos...);
- frases de relleno típicas de IA, cifras o letras raras que la voz puede leer mal;
- el cierre "Follow".

También lista los nombres que hay que escuchar en el MP4. Releer el guion en voz alta y cortar lo que no sea un dato.

**Video largo (8–12 min, horizontal 1920x1080)**: misma lógica, con 5–7 capítulos, un gancho que
"abre un loop" en los primeros 30 s, y la pantalla final con 2 videos recomendados.

**Títulos:** `Why is/does [lugar] [rasgo raro]?` o `How [X] became [Y]` · máximo 50 caracteres + emojis de bandera al final.
**Comentario fijado** en cada Short con una pregunta que invite a opinar.
Ejemplos: *Why is Chile so long and thin?* · *Why does Russia own a piece of Europe?*

**Miniaturas (largos):** el mapa a la izquierda con el país en naranja · 2 líneas a la derecha
(máximo 3 palabras en blanco + 1–2 palabras en naranja con "?") · nada más. Plantilla: `marca.py → miniatura()`.

**Bloque base de la descripción:**
```
[1–2 frases con la respuesta corta]

The facts:
• [dato con cifra]
• [dato con cifra]

Sources: [lista]
Map data: Natural Earth (public domain). Narration: AI voice.
#geography #history #maps #shorts
```

## 6. Calendario

| Día | Qué |
|---|---|
| Lun–Vie | 1 Short por día, a las 15:00 UTC (12:00 de Argentina, mañana en EE. UU.) |
| Sábado | 1 video largo (desde la semana 3) |
| Domingo | Responder comentarios; elegir los temas de la semana según lo que pidan |

**Camino a la monetización:** 1.000 suscriptores + 4.000 h de videos largos en 12 meses (o 10M de vistas
de Shorts en 90 días). Los Shorts traen suscriptores; los largos traen horas y la mejor RPM.

## 7. Checklist antes de publicar cada video

- [ ] Los datos tienen al menos 1 fuente seria (y se listan en la descripción).
- [ ] La frase del gancho dice el dato raro en menos de 3 s.
- [ ] El título tiene menos de 50 caracteres y termina en "?".
- [ ] Miniatura propia (en los largos).
- [ ] **No subir el `.srt`** en los Shorts: ya traen subtítulos grabados y YouTube los mostraría duplicados.
- [ ] Lista de reproducción asignada.
- [ ] "Contenido alterado o sintético": **No** (mapas animados, no realista). La voz IA se aclara en la descripción.
  Solo se marca "Sí" si algo parece real y no lo es: una voz que imita a una persona real, una persona o un hecho
  recreados de forma realista, o una foto o filmación alterada. Un narrador de texto a voz genérico no la requiere.
- [ ] Ningún video es una copia con plantilla de otro: tema, guion y animaciones distintas (política de contenido no auténtico).
- [ ] `python revisar.py semanaN.py` sin avisos importantes y los nombres de la lista "para escuchar" suenan bien.

## 8. Banco de temas (los datos se verifican al escribir cada guion)

**Formas raras**
1. Why is Chile so long and thin? ✅ (piloto)
2. Why is The Gambia so thin?
3. Why is Italy shaped like a boot?
4. Why does Panama's canal run "backwards" (Pacific end east of the Atlantic end)?
5. Why is Norway so long and Sweden so wide?
6. Why is Egypt's population almost all along the Nile?

**Fronteras raras**
7. Why does Russia own Kaliningrad?
8. Why does Lesotho sit inside South Africa?
9. Why are so many African borders straight lines?
10. Why does Spain own two cities in Africa? (Ceuta y Melilla)
11. Why is Baarle the world's most confusing border town?
12. Why does the US have a piece of land only reachable through Canada? (Point Roberts)
13. Why does the Northwest Angle exist?
14. Why is Liechtenstein "doubly landlocked"?
15. Why does France border Brazil?
16. Why is Cyprus divided?
17. Why does the UK own Gibraltar?

**Por qué la gente vive donde vive**
18. Why do most people live in the Northern Hemisphere?
19. Why do Australians live on the coast?
20. Why does Mongolia have so few people?
21. Why is Venice built on water?
22. Why did Kazakhstan move its capital north?
23. Why does China use only one time zone?

**"What if" (formato que más rinde en otros canales, ver `investigacion/mapas_dic2/INFORME.md`)**
31. What if the Andes didn't exist?
32. What if Kaliningrad joined Lithuania?
33. What if Africa's borders followed its peoples?
34. How many Uruguays fit in Brazil? / Argentina on top of Europe

**Historia en el mapa**
24. Why does Brazil speak Portuguese? (Tratado de Tordesillas)
25. Why does Denmark own Greenland?
26. Why did Russia sell Alaska?
27. Why does Bolivia still have a navy?
28. Why does no country own Antarctica?
29. Why is Istanbul on two continents?
30. Why is the Caspian Sea legally not a sea?

**Plan de las primeras 2 semanas:** Shorts 1, 7, 9, 2, 8 · 10, 26, 25, 24, 18 → mirar cuáles
superan la mediana del canal y repetir ese tipo de tema.
