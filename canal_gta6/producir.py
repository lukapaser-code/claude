"""
Produce los videos del canal a partir de guiones.py.

  python producir.py            -> todos los videos
  python producir.py 01_trucos  -> solo uno

Pasos por video: voz (Kokoro TTS) -> musica synthwave generada -> animaciones
-> montaje con subtitulos -> MP4 vertical 1080x1920 + miniatura + .srt.
Todo el arte se genera por codigo (no usa material de Rockstar).
"""
import math
import os
import random
import subprocess
import sys
import wave
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from guiones import CANAL, PRONUNCIACION, SUBTITULOS, VIDEOS

AQUI = os.path.dirname(os.path.abspath(__file__))
SALIDA = os.path.join(AQUI, "salida")
TTS_DIR = os.environ.get("KOKORO_DIR", os.path.join(AQUI, "tts"))
VOZ = os.environ.get("VOZ", "em_alex")
VELOCIDAD_VOZ = 1.08

W, H = 1080, 1920
FPS = 30
SR = 48000
PAUSA = 0.28          # silencio entre escenas (s)
COLA = 0.8            # final del video tras la ultima frase (s)
HORIZONTE = 1180

F_DISPLAY = os.path.join(AQUI, "fonts", "Anton-Regular.ttf")
F_SUB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
_cache_fuentes = {}


def fuente(ruta, tam):
    k = (ruta, tam)
    if k not in _cache_fuentes:
        _cache_fuentes[k] = ImageFont.truetype(ruta, tam)
    return _cache_fuentes[k]


def ease_out_back(x):
    x = min(max(x, 0.0), 1.0)
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2


def ease_out(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def mezclar(c1, c2, t):
    return tuple(int(a + (b - a) * t) for a, b in zip(c1, c2))


# --------------------------------------------------------------------------- voz
def texto_para_voz(t):
    for a, b in PRONUNCIACION:
        t = t.replace(a, b)
    return t


_kokoro = None


def sintetizar(texto):
    global _kokoro
    if _kokoro is None:
        from kokoro_onnx import Kokoro
        _kokoro = Kokoro(os.path.join(TTS_DIR, "kokoro-v1.0.onnx"), os.path.join(TTS_DIR, "voices-v1.0.bin"))
    muestras, sr = _kokoro.create(texto_para_voz(texto), voice=VOZ, speed=VELOCIDAD_VOZ, lang="es")
    muestras = np.asarray(muestras, dtype=np.float32)
    # recortar silencios de los bordes
    umbral = 0.01
    activos = np.where(np.abs(muestras) > umbral)[0]
    if len(activos):
        muestras = muestras[max(activos[0] - int(0.03 * sr), 0): activos[-1] + int(0.08 * sr)]
    # re-muestrear a 48 kHz
    n = int(len(muestras) * SR / sr)
    x = np.linspace(0, len(muestras) - 1, n)
    return np.interp(x, np.arange(len(muestras)), muestras).astype(np.float32)


def guardar_wav(ruta, audio):
    a = np.clip(audio, -1, 1)
    pcm = (a * 32767).astype(np.int16)
    if pcm.ndim == 1:
        pcm = np.stack([pcm, pcm], axis=1)
    with wave.open(ruta, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def leer_wav_mono(ruta):
    with wave.open(ruta, "rb") as w:
        pcm = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).reshape(-1, w.getnchannels())
    return pcm[:, 0].astype(np.float32) / 32767


# ------------------------------------------------------------------------ musica
def nota(midi):
    return 440.0 * 2 ** ((midi - 69) / 12)


def lowpass(x, corte):
    a = math.exp(-2 * math.pi * corte / SR)
    from scipy.signal import lfilter  # noqa: E402  (scipy viene con kokoro/onnx deps)
    return lfilter([1 - a], [1, -a], x).astype(np.float32)


def saw(f, t):
    return 2 * ((t * f) % 1.0) - 1


def musica(duracion, semilla):
    rng = np.random.default_rng(semilla)
    bpm = 100 + (semilla % 4) * 4
    beat = 60 / bpm
    n = int(duracion * SR) + SR
    t = np.arange(n) / SR
    raiz = 45 + (semilla % 5)  # La grave, transpuesto por video
    progresion = [0, -4, 3, -2]  # i - VI - III - VII
    out_bajo = np.zeros(n, np.float32)
    out_pad = np.zeros(n, np.float32)
    out_arp = np.zeros(n, np.float32)
    out_bat = np.zeros(n, np.float32)
    compas = 4 * beat
    i = 0
    while i * compas < duracion + 1:
        grado = progresion[i % 4]
        ini, fin = int(i * compas * SR), min(int((i + 1) * compas * SR), n)
        tt = t[ini:fin] - t[ini]
        # pad (acorde menor/mayor segun grado)
        tercera = 3 if grado in (0,) else 4
        for semi in (0, tercera, 7, 12):
            f = nota(raiz + 12 + grado + semi)
            out_pad[ini:fin] += 0.05 * (saw(f, tt) + saw(f * 1.005, tt))
        # bajo en corcheas
        for k in range(8):
            a = ini + int(k * beat / 2 * SR)
            b = min(a + int(beat / 2 * SR * 0.9), fin)
            if a >= n:
                break
            seg = t[a:b] - t[a]
            env = np.exp(-seg * 6)
            out_bajo[a:b] += 0.35 * saw(nota(raiz + grado), seg) * env
        # arpegio en semicorcheas
        notas_arp = [0, tercera, 7, 12, 7, tercera]
        for k in range(16):
            a = ini + int(k * beat / 4 * SR)
            b = min(a + int(beat / 4 * SR * 0.8), fin)
            if a >= n:
                break
            seg = t[a:b] - t[a]
            f = nota(raiz + 24 + grado + notas_arp[k % len(notas_arp)])
            out_arp[a:b] += 0.06 * np.sign(np.sin(2 * np.pi * f * seg)) * np.exp(-seg * 12)
        # bateria
        for k in range(4):
            a = ini + int(k * beat * SR)
            if a >= n:
                break
            seg = np.arange(min(int(0.25 * SR), n - a)) / SR
            out_bat[a:a + len(seg)] += 0.6 * np.sin(2 * np.pi * (50 + 120 * np.exp(-seg * 30)) * seg) * np.exp(-seg * 12)
            if k % 2 == 1:  # caja
                ruido = rng.standard_normal(len(seg)).astype(np.float32)
                out_bat[a:a + len(seg)] += 0.18 * ruido * np.exp(-seg * 18)
            h = a + int(beat / 2 * SR)  # hi-hat a contratiempo
            if h < n:
                ln = min(int(0.05 * SR), n - h)
                out_bat[h:h + ln] += 0.05 * rng.standard_normal(ln) * np.exp(-np.arange(ln) / SR * 80)
        i += 1
    mezcla = lowpass(out_pad, 1800) + lowpass(out_bajo, 600) + lowpass(out_arp, 3000) + out_bat
    mezcla = mezcla[: int(duracion * SR)]
    fade = int(1.0 * SR)
    mezcla[:fade] *= np.linspace(0, 1, fade)
    mezcla[-fade:] *= np.linspace(1, 0, fade)
    return mezcla / (np.max(np.abs(mezcla)) + 1e-6)


def whoosh(rng):
    d = 0.35
    seg = np.arange(int(d * SR)) / SR
    ruido = rng.standard_normal(len(seg)).astype(np.float32)
    env = np.sin(np.pi * seg / d) ** 2
    return lowpass(ruido, 2500) * env * 0.5


def pop():
    seg = np.arange(int(0.12 * SR)) / SR
    return (np.sin(2 * np.pi * (900 - 2500 * seg) * seg) * np.exp(-seg * 35) * 0.35).astype(np.float32)


# ------------------------------------------------------------------------ iconos
def icono(nombre, tam, color, acento):
    im = Image.new("RGBA", (tam, tam), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = tam / 100.0
    c = color + (255,)
    a = acento + (255,)
    k = (0, 0, 0, 255)

    def R(x0, y0, x1, y1):
        return [x0 * s, y0 * s, x1 * s, y1 * s]

    def P(pts):
        return [(x * s, y * s) for x, y in pts]

    lw = max(int(6 * s), 2)
    if nombre == "gamepad":
        d.rounded_rectangle(R(8, 30, 92, 72), radius=20 * s, fill=c)
        d.rectangle(R(20, 46, 36, 52), fill=k)
        d.rectangle(R(25, 41, 31, 57), fill=k)
        d.ellipse(R(62, 40, 70, 48), fill=a)
        d.ellipse(R(72, 50, 80, 58), fill=a)
    elif nombre == "money":
        d.ellipse(R(8, 8, 92, 92), fill=a)
        d.ellipse(R(16, 16, 84, 84), outline=k, width=lw)
        f = fuente(F_DISPLAY, int(62 * s))
        d.text((50 * s, 52 * s), "$", font=f, fill=k, anchor="mm")
    elif nombre == "pc":
        d.rounded_rectangle(R(8, 14, 92, 70), radius=6 * s, fill=c)
        d.rectangle(R(14, 20, 86, 64), fill=acento + (255,))
        d.polygon(P([(40, 70), (60, 70), (66, 86), (34, 86)]), fill=c)
        d.rectangle(R(26, 84, 74, 90), fill=c)
    elif nombre == "trophy":
        d.polygon(P([(24, 12), (76, 12), (70, 48), (50, 60), (30, 48)]), fill=a)
        d.arc(R(6, 16, 34, 44), 90, 270, fill=a, width=lw)
        d.arc(R(66, 16, 94, 44), 270, 90, fill=a, width=lw)
        d.rectangle(R(44, 58, 56, 76), fill=a)
        d.rectangle(R(28, 76, 72, 88), fill=a)
    elif nombre == "star":
        pts = []
        for i in range(10):
            r = 46 if i % 2 == 0 else 19
            ang = -math.pi / 2 + i * math.pi / 5
            pts.append((50 + r * math.cos(ang), 52 + r * math.sin(ang)))
        d.polygon(P(pts), fill=a)
    elif nombre == "target":
        for i, r in enumerate((44, 32, 20, 8)):
            d.ellipse(R(50 - r, 50 - r, 50 + r, 50 + r), fill=a if i % 2 == 0 else c)
    elif nombre == "save":
        d.rounded_rectangle(R(12, 12, 88, 88), radius=8 * s, fill=c)
        d.rectangle(R(26, 12, 70, 38), fill=a)
        d.rectangle(R(24, 54, 76, 88), fill=k)
    elif nombre == "chat":
        d.rounded_rectangle(R(8, 14, 92, 70), radius=18 * s, fill=c)
        d.polygon(P([(24, 66), (40, 66), (20, 88)]), fill=c)
        for x in (32, 50, 68):
            d.ellipse(R(x - 6, 36, x + 6, 48), fill=acento + (255,))
    elif nombre == "check":
        d.ellipse(R(6, 6, 94, 94), fill=a)
        d.line(P([(28, 52), (44, 68), (74, 34)]), fill=k, width=int(11 * s), joint="curve")
    elif nombre == "clock":
        d.ellipse(R(8, 8, 92, 92), fill=c)
        d.ellipse(R(16, 16, 84, 84), fill=k)
        d.line(P([(50, 50), (50, 24)]), fill=a, width=lw)
        d.line(P([(50, 50), (68, 60)]), fill=a, width=lw)
    elif nombre == "calendar":
        d.rounded_rectangle(R(10, 18, 90, 90), radius=8 * s, fill=c)
        d.rectangle(R(10, 18, 90, 38), fill=a)
        for x in (28, 72):
            d.rectangle(R(x - 4, 8, x + 4, 28), fill=c)
        f = fuente(F_DISPLAY, int(40 * s))
        d.text((50 * s, 64 * s), "19", font=f, fill=k, anchor="mm")
    elif nombre == "lock":
        d.arc(R(26, 8, 74, 60), 180, 360, fill=c, width=int(10 * s))
        d.rectangle(R(26 - 5, 30, 31, 46), fill=c)
        d.rectangle(R(69, 30, 79, 46), fill=c)
        d.rounded_rectangle(R(16, 42, 84, 92), radius=8 * s, fill=a)
        d.ellipse(R(44, 56, 56, 68), fill=k)
        d.rectangle(R(47, 62, 53, 80), fill=k)
    elif nombre == "eye":
        d.ellipse(R(4, 24, 96, 76), fill=c)
        d.ellipse(R(30, 26, 70, 74), fill=a)
        d.ellipse(R(42, 38, 58, 62), fill=k)
    elif nombre == "egg":
        d.ellipse(R(22, 6, 78, 94), fill=c)
        d.line(P([(26, 50), (36, 42), (46, 52), (56, 42), (66, 52), (74, 44)]), fill=a, width=lw)
        for x, y in ((40, 26), (58, 30), (44, 70), (60, 74)):
            d.ellipse(R(x - 4, y - 4, x + 4, y + 4), fill=a)
    elif nombre == "foot":
        d.ellipse(R(26, 30, 74, 94), fill=c)
        for i, (x, y) in enumerate(((24, 22), (38, 12), (54, 10), (68, 16), (78, 28))):
            r = 8 if i else 9
            d.ellipse(R(x - r, y - r, x + r, y + r), fill=c)
    elif nombre == "ufo":
        d.polygon(P([(30, 56), (70, 56), (92, 96), (8, 96)]), fill=acento + (110,))
        d.ellipse(R(30, 20, 70, 52), fill=acento + (255,))
        d.ellipse(R(4, 40, 96, 64), fill=c)
        for x in (20, 38, 62, 80):
            d.ellipse(R(x - 4, 48, x + 4, 56), fill=k)
    elif nombre == "building":
        d.rectangle(R(20, 8, 80, 94), fill=c)
        for fila in range(6):
            for col in range(3):
                x, y = 28 + col * 18, 16 + fila * 12
                d.rectangle(R(x, y, x + 9, y + 7), fill=a if (fila + col) % 3 else k)
    elif nombre == "book":
        d.polygon(P([(50, 22), (90, 12), (90, 82), (50, 92)]), fill=c)
        d.polygon(P([(50, 22), (10, 12), (10, 82), (50, 92)]), fill=a)
        d.line(P([(50, 22), (50, 92)]), fill=k, width=lw)
    elif nombre == "horse":  # herradura
        d.arc(R(14, 10, 86, 90), 150, 30, fill=a, width=int(16 * s))
        for x, y in ((30, 30), (22, 50), (70, 30), (78, 50)):
            d.ellipse(R(x - 3, y - 3, x + 3, y + 3), fill=k)
    elif nombre == "mountain":
        d.polygon(P([(4, 90), (40, 20), (62, 56), (72, 42), (96, 90)]), fill=c)
        d.polygon(P([(32, 36), (40, 20), (48, 36), (44, 32), (40, 38), (36, 32)]), fill=a)
    elif nombre == "house":
        d.polygon(P([(8, 46), (50, 10), (92, 46)]), fill=a)
        d.rectangle(R(18, 44, 82, 92), fill=c)
        d.rectangle(R(42, 62, 58, 92), fill=k)
        d.rectangle(R(24, 54, 36, 66), fill=k)
    elif nombre == "person":
        d.ellipse(R(32, 6, 68, 42), fill=c)
        d.rounded_rectangle(R(16, 46, 84, 98), radius=24 * s, fill=a)
    elif nombre == "heart":
        d.ellipse(R(8, 14, 54, 58), fill=a)
        d.ellipse(R(46, 14, 92, 58), fill=a)
        d.polygon(P([(10, 44), (90, 44), (50, 92)]), fill=a)
    elif nombre == "pin":
        d.ellipse(R(20, 4, 80, 64), fill=a)
        d.polygon(P([(24, 46), (76, 46), (50, 96)]), fill=a)
        d.ellipse(R(38, 22, 62, 46), fill=k)
    elif nombre == "palm":
        d.line(P([(50, 96), (54, 70), (52, 44), (50, 30)]), fill=c, width=int(9 * s), joint="curve")
        for ang in (-160, -125, -90, -55, -20, 10, 200):
            r = math.radians(ang)
            ex, ey = 50 + 44 * math.cos(r), 30 + 30 * math.sin(r) + 14
            d.line(P([(50, 30), ((50 + ex) / 2, 30 + (ey - 30) / 2 - 10), (ex, ey)]), fill=a, width=int(8 * s), joint="curve")
    elif nombre == "map":
        d.polygon(P([(8, 20), (36, 10), (64, 20), (92, 10), (92, 82), (64, 92), (36, 82), (8, 92)]), fill=c)
        d.line(P([(36, 10), (36, 82)]), fill=k, width=lw // 2)
        d.line(P([(64, 20), (64, 92)]), fill=k, width=lw // 2)
        d.ellipse(R(44, 40, 58, 54), fill=a)
    elif nombre == "warning":
        d.polygon(P([(50, 6), (96, 90), (4, 90)]), fill=a)
        d.polygon(P([(50, 20), (84, 82), (16, 82)]), fill=k)
        d.rectangle(R(45, 38, 55, 64), fill=a)
        d.ellipse(R(44, 68, 56, 78), fill=a)
    elif nombre == "bell":
        d.chord(R(18, 10, 82, 80), 180, 360, fill=c)
        d.rectangle(R(18, 44, 82, 72), fill=c)
        d.polygon(P([(10, 80), (90, 80), (82, 70), (18, 70)]), fill=c)
        d.ellipse(R(42, 78, 58, 94), fill=c)
    else:
        d.ellipse(R(10, 10, 90, 90), fill=a)
    return im


def con_brillo(im, color, radio=28):
    """Agrega un halo de neon detras del icono."""
    pad = radio * 2
    base = Image.new("RGBA", (im.width + pad * 2, im.height + pad * 2), (0, 0, 0, 0))
    alfa = im.split()[3]
    halo = Image.new("RGBA", alfa.size, color + (255,))
    halo.putalpha(alfa)
    base.paste(halo, (pad, pad), halo)
    base = base.filter(ImageFilter.GaussianBlur(radio))
    base.paste(im, (pad, pad), im)
    return base


# ------------------------------------------------------------------------- texto
def envolver(texto, ruta, tam, ancho_max, lineas_max=3, tam_min=60):
    while True:
        f = fuente(ruta, tam)
        palabras, lineas, actual = [w for w in texto.split(" ") if w], [], ""
        for p in palabras:
            prueba = (actual + " " + p).strip()
            if f.getlength(prueba) <= ancho_max or not actual:
                actual = prueba
            else:
                lineas.append(actual)
                actual = p
        lineas.append(actual)
        largo_ok = all(f.getlength(l) <= ancho_max for l in lineas)
        if (len(lineas) <= lineas_max and largo_ok) or tam <= tam_min:
            return f, lineas
        tam -= 8


def bloque_texto(texto, ruta, tam, ancho_max, color, borde=(0, 0, 0), grosor=10, lineas_max=3,
                 color_alt=None, interlineado=1.08, sombra=True):
    f, lineas = envolver(texto, ruta, tam, ancho_max, lineas_max)
    asc, desc = f.getmetrics()
    alto_linea = int((asc + desc) * interlineado)
    ancho = int(max(f.getlength(l) for l in lineas)) + grosor * 2 + 30
    alto = alto_linea * len(lineas) + grosor * 2 + 30
    im = Image.new("RGBA", (ancho, alto), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for i, l in enumerate(lineas):
        y = grosor + 10 + i * alto_linea
        col = color_alt if (color_alt and i % 2 == 1) else color
        if sombra:
            d.text((ancho / 2 + 8, y + 10), l, font=f, fill=(0, 0, 0, 150), anchor="ma",
                   stroke_width=grosor, stroke_fill=(0, 0, 0, 150))
        d.text((ancho / 2, y), l, font=f, fill=col + (255,), anchor="ma", stroke_width=grosor,
               stroke_fill=borde + (255,))
    return im


def apilar(*imgs, sep=20):
    imgs = [i for i in imgs if i is not None]
    ancho = max(i.width for i in imgs)
    alto = sum(i.height for i in imgs) + sep * (len(imgs) - 1)
    out = Image.new("RGBA", (ancho, alto), (0, 0, 0, 0))
    y = 0
    for i in imgs:
        out.paste(i, ((ancho - i.width) // 2, y), i)
        y += i.height + sep
    return out


def formatear_numero(n, extra, progreso=1.0):
    v = n * progreso
    if extra.get("sin_separador"):
        txt = str(int(round(v)))
    elif isinstance(n, float) and not float(n).is_integer():
        txt = f"{v:.1f}".replace(".", ",")
    else:
        txt = f"{int(round(v)):,}".replace(",", ".")
    return extra.get("prefijo", "") + txt


# ----------------------------------------------------------------------- fondo
def fondo(tema, semilla):
    prim, oscuro, acento = tema
    rng = random.Random(semilla)
    arr = np.zeros((H, W, 3), np.float32)
    y = np.linspace(0, 1, HORIZONTE)[:, None]
    cielo_arriba = np.array(mezclar(oscuro, (0, 0, 0), 0.4), np.float32)
    cielo_abajo = np.array(mezclar(prim, oscuro, 0.35), np.float32)
    arr[:HORIZONTE] = cielo_arriba + (cielo_abajo - cielo_arriba) * (y ** 1.6)[:, :, None] * np.ones((1, W, 1))
    piso = np.array(mezclar(oscuro, (0, 0, 0), 0.55), np.float32)
    arr[HORIZONTE:] = piso
    im = Image.fromarray(arr.clip(0, 255).astype(np.uint8)).convert("RGBA")
    d = ImageDraw.Draw(im)
    # estrellas
    for _ in range(140):
        x, yy = rng.randrange(W), rng.randrange(int(HORIZONTE * 0.75))
        r = rng.choice((1, 1, 2, 3))
        d.ellipse([x - r, yy - r, x + r, yy + r], fill=(255, 255, 255, rng.randrange(80, 230)))
    # sol con franjas
    sol = Image.new("RGBA", (720, 720), (0, 0, 0, 0))
    grad = np.zeros((720, 720, 4), np.uint8)
    for fila in range(720):
        grad[fila, :, :3] = mezclar(acento, prim, fila / 720)
    grad[:, :, 3] = 255
    mascara = Image.new("L", (720, 720), 0)
    md = ImageDraw.Draw(mascara)
    md.ellipse([0, 0, 719, 719], fill=255)
    for i in range(8):
        yy = 380 + i * 42
        md.rectangle([0, yy, 720, yy + 6 + i * 3], fill=0)
    sol = Image.fromarray(grad)
    sol.putalpha(mascara)
    halo = sol.filter(ImageFilter.GaussianBlur(50))
    im.alpha_composite(halo, (W // 2 - 360, HORIZONTE - 600))
    im.alpha_composite(sol, (W // 2 - 360, HORIZONTE - 600))
    # cubrir parte inferior del sol con el piso
    d = ImageDraw.Draw(im)
    d.rectangle([0, HORIZONTE, W, H], fill=tuple(int(v) for v in piso) + (255,))
    # montañas lejanas
    pts = [(0, HORIZONTE)]
    for x in range(0, W + 40, 40):
        pts.append((x, HORIZONTE - 40 - 50 * abs(math.sin(x / 170 + semilla)) - rng.randrange(0, 25)))
    pts.append((W, HORIZONTE))
    d.polygon(pts, fill=mezclar(oscuro, (0, 0, 0), 0.3) + (255,))
    # lineas de fuga del piso
    for i in range(-12, 13):
        x_lejos = W / 2 + i * 40
        x_cerca = W / 2 + i * 260
        d.line([(x_lejos, HORIZONTE), (x_cerca, H)], fill=prim + (150,), width=3)
    d.line([(0, HORIZONTE), (W, HORIZONTE)], fill=prim + (255,), width=4)
    # palmeras
    for lado in (-1, 1):
        base_x = W // 2 + lado * 470
        tronco = []
        for k in range(30):
            tt = k / 29
            tronco.append((base_x - lado * 120 * tt ** 1.5, H - 120 - tt * 900))
        for k in range(len(tronco) - 1):
            d.line([tronco[k], tronco[k + 1]], fill=(8, 4, 16, 255), width=int(34 - 16 * k / 29))
        cx, cy = tronco[-1]
        for ang in range(0, 360, 36):
            r = math.radians(ang + rng.randrange(-10, 10))
            largo = rng.randrange(220, 300)
            hoja = []
            for k in range(12):
                tt = k / 11
                hoja.append((cx + math.cos(r) * largo * tt, cy + math.sin(r) * largo * tt * 0.6 + 140 * tt ** 2))
            for k in range(len(hoja) - 1):
                d.line([hoja[k], hoja[k + 1]], fill=(8, 4, 16, 255), width=int(22 - 18 * k / 11))
    # vineta
    vig = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vig)
    vd.rectangle([0, 0, W, H], fill=170)
    vd.ellipse([-300, -200, W + 300, H + 200], fill=0)
    vig = vig.filter(ImageFilter.GaussianBlur(160))
    negro = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    negro.putalpha(vig)
    im.alpha_composite(negro)
    return im


# ----------------------------------------------------------------------- mapa
REGIONES = {
    "Port Gellhorn": (0.20, 0.22),
    "Ambrosia": (0.50, 0.20),
    "Mount Kalaga": (0.74, 0.12),
    "Manifest Canyon": (0.38, 0.34),
    "Grassrivers": (0.52, 0.56),
    "Vice City": (0.76, 0.62),
    "Hamlet": (0.66, 0.76),
    "Leonida Keys": (0.42, 0.88),
}
ZONAS_TODAS = ["Vice City", "Leonida Keys", "Grassrivers", "Port Gellhorn", "Ambrosia", "Mount Kalaga"]


def mapa_base(tema, ancho=900, alto=980):
    prim, oscuro, acento = tema
    im = Image.new("RGBA", (ancho, alto), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, ancho - 1, alto - 1], radius=40, fill=(6, 30, 60, 235), outline=prim + (255,), width=6)
    for g in range(1, 9):  # cuadricula
        d.line([(g * ancho / 9, 10), (g * ancho / 9, alto - 10)], fill=(255, 255, 255, 18), width=2)
        d.line([(10, g * alto / 9), (ancho - 10, g * alto / 9)], fill=(255, 255, 255, 18), width=2)
    contorno = [(0.04, 0.08), (0.30, 0.04), (0.62, 0.06), (0.92, 0.05), (0.94, 0.30), (0.86, 0.50),
                (0.88, 0.66), (0.78, 0.80), (0.64, 0.84), (0.54, 0.74), (0.42, 0.62), (0.34, 0.44),
                (0.22, 0.34), (0.08, 0.32), (0.04, 0.20)]
    pts = [(x * ancho, y * alto) for x, y in contorno]
    d.polygon(pts, fill=(40, 120, 80, 255), outline=(230, 220, 160, 255), width=5)
    d.ellipse([0.44 * ancho, 0.48 * alto, 0.62 * ancho, 0.66 * alto], fill=(30, 90, 60, 255))  # pantano
    for i in range(7):  # cayos
        x = 0.62 - i * 0.05
        y = 0.86 + i * 0.012
        d.ellipse([x * ancho - 18, y * alto - 10, x * ancho + 18, y * alto + 10], fill=(230, 220, 160, 255))
    f = fuente(F_SUB, 26)
    d.text((ancho - 24, alto - 20), "mapa ilustrativo", font=f, fill=(255, 255, 255, 120), anchor="rb")
    return im


# ------------------------------------------------------------------- escenas
class Escena:
    def __init__(self, datos, tema, inicio, dur):
        self.d = datos
        self.tema = tema
        self.inicio = inicio
        self.dur = dur
        self.tipo = datos["tipo"]
        self.extra = datos.get("extra", {})
        self._cache = {}
        prim, _, acento = tema
        txt = datos["texto"]
        if self.tipo in ("hook", "pregunta"):
            self.txt = bloque_texto(txt, F_DISPLAY, 170, 960, (255, 255, 255), color_alt=acento, grosor=12)
        elif self.tipo == "aviso":
            self.txt = bloque_texto(txt, F_DISPLAY, 140, 960, (255, 214, 0), grosor=12)
        elif self.tipo == "numero":
            self.txt = bloque_texto(txt, F_DISPLAY, 96, 960, (255, 255, 255), grosor=9)
        else:
            self.txt = bloque_texto(txt, F_DISPLAY, 130, 960, (255, 255, 255), color_alt=acento, grosor=11)
        nombre_icono = self.extra.get("icono")
        self.ico = con_brillo(icono(nombre_icono, 300, (255, 255, 255), acento), prim) if nombre_icono else None
        if self.tipo == "aviso":
            self.ico = con_brillo(icono("warning", 330, (255, 255, 255), (255, 214, 0)), (255, 40, 40), 34)
        if self.tipo == "mapa":
            self.mapa = mapa_base(tema)
        if self.tipo == "cta":
            self.boton = self._boton()
        if self.tipo == "versus":
            self.cartas = [self._carta(*self.extra["a"], (120, 120, 140)), self._carta(*self.extra["b"], acento)]

    def _boton(self):
        im = Image.new("RGBA", (820, 220), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([10, 10, 810, 210], radius=60, fill=(230, 20, 40, 255), outline=(255, 255, 255, 255), width=6)
        f = fuente(F_DISPLAY, 120)
        d.text((470, 112), "SUSCRÍBETE", font=f, fill=(255, 255, 255, 255), anchor="mm")
        campana = icono("bell", 130, (255, 255, 255), (255, 255, 255))
        im.paste(campana, (40, 45), campana)
        return con_brillo(im, (255, 40, 60), 30)

    def _carta(self, etiqueta, valor, color):
        im = Image.new("RGBA", (470, 560), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle([5, 5, 465, 555], radius=40, fill=(10, 10, 25, 225), outline=color + (255,), width=8)
        fe, _ = envolver(etiqueta, F_DISPLAY, 90, 420, 1)
        d.text((235, 150), etiqueta, font=fe, fill=(255, 255, 255, 255), anchor="mm")
        fv, _ = envolver(valor, F_DISPLAY, 130, 420, 1)
        d.text((235, 360), valor, font=fv, fill=color + (255,), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0, 255))
        return im

    # devuelve lista de (imagen, (x_centro, y_centro))
    def elementos(self, t):
        ta = t - self.inicio
        prim, _, acento = self.tema
        sal = []
        entra = ease_out_back(ta / 0.45)
        centro_y = 720
        if self.tipo in ("hook", "pregunta"):
            if self.tipo == "pregunta":
                q = self._cache.get("q")
                if q is None:
                    q = bloque_texto("?", F_DISPLAY, 900, 1000, acento, grosor=0, sombra=False, lineas_max=1)
                    q.putalpha(q.split()[3].point(lambda v: v * 0.22))
                    self._cache["q"] = q
                sal.append((q, (W / 2 + 40 * math.sin(ta * 2), 640), 1.0))
            shake = (math.sin(ta * 90) * 14 * max(0, 1 - ta / 0.35))
            if self.ico:
                sal.append((self.ico, (W / 2, 430 + 12 * math.sin(ta * 3)), 0.3 + 0.7 * entra))
            sal.append((self.txt, (W / 2 + shake, 840), 1.6 - 0.6 * entra if ta < 0.45 else 1.0))
        elif self.tipo == "numero":
            p = ease_out(ta / 0.9)
            clave = formatear_numero(self.extra["n"], self.extra, p)
            num = self._cache.get(clave)
            if num is None:
                color = (255, 82, 82) if self.extra.get("malo") else acento
                num = bloque_texto(clave, F_DISPLAY, 330, 1000, color, grosor=14, lineas_max=1)
                self._cache = {k: v for k, v in self._cache.items() if not k.startswith("#")}
                self._cache[clave] = num
            pulso = 1 + 0.06 * math.exp(-max(ta - 0.9, 0) * 6) * (ta > 0.9)
            sal.append((num, (W / 2, 610), (0.5 + 0.5 * entra) * pulso))
            sal.append((self.txt, (W / 2, 900 + 80 * (1 - ease_out(ta / 0.5))), 1.0))
        elif self.tipo == "lista":
            badge = self._cache.get("badge")
            if badge is None:
                badge = Image.new("RGBA", (260, 260), (0, 0, 0, 0))
                d = ImageDraw.Draw(badge)
                d.ellipse([10, 10, 250, 250], fill=acento + (255,), outline=(255, 255, 255, 255), width=8)
                d.text((130, 138), str(self.extra["n"]), font=fuente(F_DISPLAY, 170), fill=(0, 0, 0, 255), anchor="mm")
                badge = con_brillo(badge, acento, 24)
                self._cache["badge"] = badge
            dx = (1 - ease_out(ta / 0.4)) * 900
            sal.append((badge, (W / 2 - 190 + dx, 470), entra))
            if self.ico:
                sal.append((self.ico, (W / 2 + 170 + dx, 470 + 10 * math.sin(ta * 4)), 0.8))
            sal.append((self.txt, (W / 2 + dx * 0.6, 820), 1.0))
        elif self.tipo == "aviso":
            pulso = 1 + 0.05 * math.sin(ta * 9)
            sal.append((self.ico, (W / 2, 470), entra * pulso))
            sal.append((self.txt, (W / 2, 860 + 60 * (1 - ease_out(ta / 0.4))), 1.0))
        elif self.tipo == "info":
            if self.ico:
                sal.append((self.ico, (W / 2, 450 + 14 * math.sin(ta * 2.5)), entra))
            sal.append((self.txt, (W / 2, 850 + 90 * (1 - ease_out(ta / 0.45))), 1.0))
        elif self.tipo == "versus":
            sal.append((self.txt, (W / 2, 420), entra))
            off = (1 - ease_out(ta / 0.5)) * 700
            sal.append((self.cartas[0], (W / 2 - 255 - off, 860), 1.0))
            sal.append((self.cartas[1], (W / 2 + 255 + off, 860), 1.0))
            vs = self._cache.get("vs")
            if vs is None:
                vs = bloque_texto("VS", F_DISPLAY, 150, 400, (255, 255, 255), grosor=12, lineas_max=1)
                self._cache["vs"] = vs
            sal.append((vs, (W / 2, 860), ease_out_back((ta - 0.35) / 0.3) if ta > 0.35 else 0.01))
        elif self.tipo == "mapa":
            m = self.mapa.copy()
            d = ImageDraw.Draw(m)
            f = fuente(F_SUB, 34)
            nombres = ZONAS_TODAS if self.extra.get("todas") else [self.extra["pin"]]
            for i, nombre in enumerate(nombres):
                aparece = ta - (i * 0.45 if self.extra.get("todas") else 0.25)
                if aparece <= 0:
                    continue
                x, y = REGIONES[nombre]
                x, y = x * m.width, y * m.height
                rebote = abs(math.sin(aparece * 5)) * 26 * math.exp(-aparece * 2)
                r = 16 + 6 * math.sin(aparece * 6)
                d.ellipse([x - r - 14, y - r - 14, x + r + 14, y + r + 14], outline=acento + (160,), width=4)
                pin = icono("pin", 80, (255, 255, 255), (255, 60, 80))
                m.paste(pin, (int(x - 40), int(y - 80 - rebote)), pin)
                d.text((x, y + 40), nombre.upper(), font=f, fill=(255, 255, 255, 255), anchor="ma",
                       stroke_width=5, stroke_fill=(0, 0, 0, 255))
            sal.append((m, (W / 2, 730), 0.8 * (0.4 + 0.6 * entra)))
            sal.append((self.txt, (W / 2, 1210), 0.9))
        elif self.tipo == "cta":
            sal.append((self.txt, (W / 2, 470), entra))
            pulso = 1 + 0.05 * math.sin(ta * 7)
            sal.append((self.boton, (W / 2, 820), ease_out_back((ta - 0.2) / 0.4) * pulso if ta > 0.2 else 0.01))
        else:
            sal.append((self.txt, (W / 2, centro_y), entra))
        return sal


def pegar(lienzo, im, centro, escala):
    if escala <= 0.02:
        return
    if abs(escala - 1) > 0.01:
        nw, nh = max(int(im.width * escala), 1), max(int(im.height * escala), 1)
        im = im.resize((nw, nh), Image.BILINEAR)
    x, y = int(centro[0] - im.width / 2), int(centro[1] - im.height / 2)
    if x >= lienzo.width or y >= lienzo.height or x + im.width <= 0 or y + im.height <= 0:
        return
    if x + im.width > lienzo.width or y + im.height > lienzo.height:
        im = im.crop((0, 0, min(im.width, lienzo.width - x), min(im.height, lienzo.height - y)))
    lienzo.alpha_composite(im, (max(x, 0), max(y, 0)), (max(-x, 0), max(-y, 0)))


# ------------------------------------------------------------------ subtitulos
def trozos_subtitulos(voz, inicio, dur, palabras_por_trozo=3):
    for a, b in SUBTITULOS:
        voz = voz.replace(a, b)
    for marca in ("GTA ", "Take-Two", "Vice City", "Port Gellhorn", "Red Dead", "Mount Kalaga", "Washington Island"):
        voz = voz.replace(marca, marca.replace(" ", "\u00a0"))
    palabras = [w for w in voz.split(" ") if w]
    grupos = [" ".join(palabras[i:i + palabras_por_trozo]) for i in range(0, len(palabras), palabras_por_trozo)]
    total = sum(len(g) + 2 for g in grupos)
    t, salida = inicio, []
    for g in grupos:
        d = dur * (len(g) + 2) / total
        salida.append((t, t + d, g))
        t += d
    return salida


def imagen_subtitulo(texto, acento):
    f, lineas = envolver(texto.upper(), F_SUB, 78, 940, 2, 52)
    asc, desc = f.getmetrics()
    alto_l = asc + desc + 6
    ancho = int(max(f.getlength(l) for l in lineas)) + 70
    alto = alto_l * len(lineas) + 40
    im = Image.new("RGBA", (ancho, alto), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, ancho - 1, alto - 1], radius=26, fill=(0, 0, 0, 150))
    for i, l in enumerate(lineas):
        d.text((ancho / 2, 20 + i * alto_l), l, font=f, fill=(255, 255, 255, 255) if i == 0 else acento + (255,),
               anchor="ma", stroke_width=6, stroke_fill=(0, 0, 0, 255))
    return im


def srt_tiempo(s):
    h, rem = divmod(s, 3600)
    m, s2 = divmod(rem, 60)
    return f"{int(h):02d}:{int(m):02d}:{int(s2):02d},{int((s2 % 1) * 1000):03d}"


# ------------------------------------------------------------------ miniatura
def miniatura(video, ruta):
    tema = video["tema"]
    prim, _, acento = tema
    bg = fondo(tema, hash(video["id"]) % 1000).convert("RGB")
    # recorte horizontal 16:9 centrado en el sol
    alto_rec = int(W * 9 / 16)
    y0 = HORIZONTE - alto_rec + 120
    bg = bg.crop((0, y0, W, y0 + alto_rec)).resize((1280, 720), Image.LANCZOS).convert("RGBA")
    oscurecer = Image.new("RGBA", bg.size, (0, 0, 0, 90))
    bg.alpha_composite(oscurecer)
    l1, l2 = video["miniatura"]
    t1 = bloque_texto(l1, F_DISPLAY, 210, 800, (255, 255, 255), grosor=14, lineas_max=1)
    t2 = bloque_texto(l2, F_DISPLAY, 170, 800, acento, grosor=14, lineas_max=1)
    pegar(bg, t1, (430, 250), 1.0)
    pegar(bg, t2, (430, 470), 1.0)
    ico = con_brillo(icono(video["icono"], 380, (255, 255, 255), acento), prim, 36)
    pegar(bg, ico, (1040, 380), 1.0)
    d = ImageDraw.Draw(bg)
    d.rounded_rectangle([30, 26, 360, 90], radius=20, fill=(230, 20, 40, 255))
    d.text((195, 58), CANAL, font=fuente(F_DISPLAY, 44), fill=(255, 255, 255, 255), anchor="mm")
    bg.convert("RGB").save(ruta, quality=92)


# --------------------------------------------------------------------- video
def producir(video):
    vid = video["id"]
    carpeta = os.path.join(SALIDA, vid)
    os.makedirs(carpeta, exist_ok=True)
    tema = video["tema"]
    prim, _, acento = tema
    semilla = sum(ord(c) for c in vid)
    rng = np.random.default_rng(semilla)

    # 1) voz por escena
    pistas, t = [], 0.35
    for i, esc in enumerate(video["escenas"]):
        ruta = os.path.join(carpeta, f"voz_{i:02d}.wav")
        if not os.path.exists(ruta):
            guardar_wav(ruta, sintetizar(esc["voz"]))
        a = leer_wav_mono(ruta)
        dur = len(a) / SR
        pistas.append((t, dur, a))
        t += dur + PAUSA
    total = t - PAUSA + COLA
    n = int(total * SR)

    # 2) mezcla de audio
    voz = np.zeros(n, np.float32)
    efectos = np.zeros(n, np.float32)
    for i, (ini, dur, a) in enumerate(pistas):
        p = int(ini * SR)
        voz[p:p + len(a)] += a[: n - p]
        w = whoosh(rng) if i else pop()
        q = max(p - int(0.18 * SR), 0)
        efectos[q:q + len(w)] += w[: n - q]
        if video["escenas"][i]["tipo"] in ("numero", "lista"):
            pp = pop()
            efectos[p:p + len(pp)] += pp[: n - p] * 0.8
    voz /= np.max(np.abs(voz)) + 1e-6
    voz *= 0.92
    env = np.convolve(np.abs(voz), np.ones(int(0.15 * SR)) / int(0.15 * SR), mode="same")
    ducking = 1 - 0.55 * np.clip(env * 8, 0, 1)
    mus = musica(total, semilla) * 0.22 * ducking
    mezcla = voz + mus + efectos * 0.5
    mezcla /= max(1.0, np.max(np.abs(mezcla)) / 0.98)
    ruta_audio = os.path.join(carpeta, "audio.wav")
    guardar_wav(ruta_audio, mezcla)

    # 3) escenas y subtitulos
    escenas, subs = [], []
    for i, (esc, (ini, dur, _)) in enumerate(zip(video["escenas"], pistas)):
        inicio_vis = 0 if i == 0 else ini - PAUSA / 2
        fin_vis = (pistas[i + 1][0] - PAUSA / 2) if i + 1 < len(pistas) else total
        escenas.append(Escena(esc, tema, inicio_vis, fin_vis - inicio_vis))
        subs += trozos_subtitulos(esc["voz"], ini, dur)
    with open(os.path.join(carpeta, f"{vid}.srt"), "w", encoding="utf-8") as fh:
        for k, (a, b, txt) in enumerate(subs, 1):
            fh.write(f"{k}\n{srt_tiempo(a)} --> {srt_tiempo(b)}\n{txt.replace(chr(160), ' ')}\n\n")
    cache_subs = {}

    # 4) render
    bg = fondo(tema, semilla)
    etiqueta = Image.new("RGBA", (520, 84), (0, 0, 0, 0))
    de = ImageDraw.Draw(etiqueta)
    de.rounded_rectangle([0, 0, 519, 83], radius=24, fill=(230, 20, 40, 235))
    de.text((260, 44), CANAL, font=fuente(F_DISPLAY, 54), fill=(255, 255, 255, 255), anchor="mm")
    particulas = [(random.Random(semilla + j).random() * W, random.Random(semilla * 7 + j).random() * H,
                   1.5 + random.Random(j).random() * 3, 20 + random.Random(j * 3).random() * 60) for j in range(45)]

    salida_mp4 = os.path.join(carpeta, f"{vid}.mp4")
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
           "-r", str(FPS), "-i", "-", "-i", ruta_audio, "-c:v", "libx264", "-preset", "medium", "-crf", "21",
           "-pix_fmt", "yuv420p", "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", salida_mp4]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    frames = int(total * FPS)
    idx_esc = 0
    for fr in range(frames):
        t = fr / FPS
        while idx_esc + 1 < len(escenas) and t >= escenas[idx_esc + 1].inicio:
            idx_esc += 1
        esc = escenas[idx_esc]
        lienzo = bg.copy()
        d = ImageDraw.Draw(lienzo)
        # piso en movimiento
        fase = (t * 0.9) % 1.0
        for k in range(16):
            p = (k + fase) / 16
            y = HORIZONTE + (H - HORIZONTE) * p ** 2.3
            d.line([(0, y), (W, y)], fill=prim + (int(60 + 150 * p),), width=2 + int(3 * p))
        # particulas
        for (px, py, r, vel) in particulas:
            y = (py - t * vel) % H
            x = px + 12 * math.sin(t + py)
            d.ellipse([x - r, y - r, x + r, y + r], fill=acento + (120,))
        # elementos de la escena
        for im, centro, escala in esc.elementos(t):
            pegar(lienzo, im, centro, escala)
        # subtitulos
        actual = next((s for s in subs if s[0] <= t < s[1]), None)
        if actual:
            im = cache_subs.get(actual[2])
            if im is None:
                im = imagen_subtitulo(actual[2], acento)
                cache_subs[actual[2]] = im
            edad = t - actual[0]
            pegar(lienzo, im, (W / 2, 1530), 0.85 + 0.15 * ease_out_back(edad / 0.18))
        # cabecera y progreso
        lienzo.alpha_composite(etiqueta, ((W - 520) // 2, 90))
        d = ImageDraw.Draw(lienzo)
        d.rectangle([0, 0, W, 14], fill=(0, 0, 0, 160))
        d.rectangle([0, 0, int(W * t / total), 14], fill=acento + (255,))
        # destello de transicion
        dt = t - esc.inicio
        if idx_esc > 0 and dt < 0.13:
            flash = Image.new("RGBA", (W, H), (255, 255, 255, int(150 * (1 - dt / 0.13))))
            lienzo.alpha_composite(flash)
        proc.stdin.write(lienzo.tobytes())
    proc.stdin.close()
    proc.wait()

    miniatura(video, os.path.join(carpeta, f"{vid}_miniatura.jpg"))
    for f in os.listdir(carpeta):
        if f.startswith("voz_") or f == "audio.wav":
            os.remove(os.path.join(carpeta, f))
    return vid, round(total, 1)


def preparar_voces(videos):
    """La voz se genera en serie (el modelo ocupa memoria); el render va en paralelo."""
    for v in videos:
        carpeta = os.path.join(SALIDA, v["id"])
        os.makedirs(carpeta, exist_ok=True)
        for i, esc in enumerate(v["escenas"]):
            ruta = os.path.join(carpeta, f"voz_{i:02d}.wav")
            if not os.path.exists(ruta):
                guardar_wav(ruta, sintetizar(esc["voz"]))
        print("voz lista:", v["id"], flush=True)


if __name__ == "__main__":
    elegidos = [v for v in VIDEOS if len(sys.argv) < 2 or v["id"] in sys.argv[1:]]
    preparar_voces(elegidos)
    with Pool(int(os.environ.get("PROCESOS", "3"))) as pool:
        for vid, dur in pool.imap_unordered(producir, elegidos):
            print(f"listo: {vid}  ({dur} s)", flush=True)
