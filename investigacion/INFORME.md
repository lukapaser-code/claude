# Qué está funcionando — GTA 6 y gaming en español (28/11/2026)

**Método.** YouTube Data API: búsqueda de los videos más vistos de los últimos 14 días en 8 nichos.
Para cada canal se tomaron sus últimas 30 subidas. Cada video se mide como **múltiplo de la mediana
de su propio canal**, separando Shorts de videos largos y descartando los de menos de 48 horas.
Muestra: 94 canales, de los que quedaron **34 de habla hispana** (1.016 videos).
Datos crudos en `colectado_es.json` y `outliers.csv`. Para regenerar: `python investigar_nichos.py`.

> El múltiplo dice QUÉ funcionó, no POR QUÉ. La fórmula de cada título es una lectura del texto,
> no una explicación del éxito.

## Top 5 (canales en español)

| Múltiplo | Vistas | Mediana del canal | Canal | Título | Fórmula |
|---|---|---|---|---|---|
| 1.473x | 3,08M | 2.089 | xValDrax (8,4k subs) | Día 25 y aún no me toca el Token 🪙😔 #fortnite | Serie diaria / reto |
| 102x | 154k | 1.503 | EmptyClips (596 subs) | Videojuegos por país: ¿de dónde son realmente? | Pregunta + serie (tuvo parte 2: 85x) |
| 49x | 73k | 1.503 | EmptyClips | Mapa de GTA 6: ¿qué tan grande es? (vs GTA V) | Comparación |
| 47x | 19,9M | 422k | Sergio Encinas (8,7M) | El GTA VI en consola RETRO (Sale MUY MAL) | Comparación absurda |
| 36x | 19,8M | 555k | Rossi (624k) | Cuando NO PUEDES Jugar GTA 6⚠️😭 | "Cuando…" (sketch relatable) |

## Lo que comparten

**Los ganadores son un tema concreto puesto en una comparación o en una serie numerada, y no la
noticia sola.** "GTA 6 vs GTA V", "Día 25", "parte 2", "por país", "de punta a punta".
Los títulos tipo noticia ("GTA 6 rompió récords") casi no aparecen entre los outliers.

## Lo más útil para tu canal (Leonida al Día)

**EmptyClips es el espejo de tu formato:** un canal de 596 suscriptores sin cara, con datos de GTA 6
en vertical. Sus 3 mejores videos:
- `Mapa de GTA 6: ¿qué tan grande es? (vs GTA V)` — 49x
- `5 easter eggs de GTA 6 que ya encontraron… y el último da miedo 👻` — 18x
- `¿Cuánto tardas en cruzar GTA 6 de punta a punta?` — 13x

Otros patrones en español:
- **Secretos perturbadores de GTA viejos** (Busted Datos 48,8k, ZOKER 118k): "¡Encontré al HOMBRE CERDO
  en GTA San Andreas!" (25x), "¡¡NUNCA entres en la BOCA del MEGALODÓN en GTA!!" (7x). Es contenido
  que no caduca y no depende de las noticias de GTA 6.
- **Sketch "Cuando juegas GTA 6"** (Rossi, YERRIKILLERXD): de 10 a 36x, pero requiere actuar frente a cámara.
- **Serie con contador** (xValDrax, Fortnite): un mismo reto contado por días.

Los Shorts dominan: 94 de los 101 outliers de 3x o más en español son Shorts.

## Qué cambiaría en los 10 videos ya hechos

| Video actual | Retitulado con la fórmula ganadora |
|---|---|
| 09 Así es LEONIDA, el mapa | **Mapa de GTA 6 vs GTA 5: ¿cuántas veces más grande?** (sin cifra oficial: citar las estimaciones de fans como estimaciones) |
| 06 5 SECRETOS de GTA 6 | **5 secretos de GTA 6… y el último da miedo 👽** |
| 04 Rompió TODOS los récords | **GTA 6 vs GTA 5: el primer día en dinero 🤯** |
| 05 99 vs 5,6 | ya es comparación: dejar |
| 01 Trucos con TRAMPA | **Trucos de GTA 6: lo que NADIE te dice (parte 1)** |

Nuevos para grabar esta semana, con lo que ya tienes (voz + animación, sin cara):
1. **¿Cuánto tardas en cruzar Leonida de punta a punta?** (comparación con GTA V y San Andreas)
2. **GTA 6 vs GTA 5: 5 cosas que cambiaron** (serie: parte 1, 2, 3…)
3. **NUNCA hagas esto en GTA 6 de madrugada 😨** (el OVNI de Port Gellhorn, en tono de miedo)
