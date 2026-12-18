#!/usr/bin/env python3
"""
Base común de los formatos replicados de diciembre (GLOW UP y FOTO PERFECTA).
Solo usa Pillow + numpy + ffmpeg (no necesita cairo ni opencv), así corre en cualquier máquina.

- Recortes: carga un torso, lo recorta a su caja y lo escala; ubica cabeza, ojos y cuello mirando el ancho de cada fila.
- Texto con borde (Anton), escritor de video a ffmpeg y mezcla de audio sintetizado propio (sin derechos de terceros).
"""
import json
import subprocess
import wave
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
W, H, FPS, SR = 1080, 1920, 30, 44100
ANTON = str(ROOT / "assets/fuentes/Anton-Regular.ttf")
TORSOS = ROOT / "assets/recortes/torsos"

# Recortes revisados a mano (pose de frente, cara libre, sin marca de agua) con la cara medida sobre una grilla:
# archivo: (centro x, ojos y, mentón y, ancho de cara), todo en fracción del recorte ya ajustado a su caja.
ANCLAS = {
    "cristiano_ronaldo_0": (0.53, 0.13, 0.24, 0.17), "cristiano_ronaldo_14": (0.57, 0.14, 0.27, 0.20),
    "lionel_messi_0": (0.50, 0.18, 0.36, 0.27), "lionel_messi_3": (0.46, 0.14, 0.29, 0.20),
    "erling_haaland_1": (0.50, 0.19, 0.36, 0.21), "kylian_mbapp_0": (0.50, 0.11, 0.26, 0.29),
    "kylian_mbapp_10": (0.48, 0.11, 0.24, 0.22), "lamine_yamal_0": (0.47, 0.19, 0.31, 0.21),
    "lamine_yamal_10": (0.64, 0.17, 0.29, 0.19), "neymar_3": (0.58, 0.16, 0.27, 0.15),
    "jude_bellingham_1": (0.46, 0.15, 0.31, 0.25), "ishowspeed_0": (0.48, 0.26, 0.56, 0.44),
    "mrbeast_0": (0.47, 0.31, 0.63, 0.49), "mrbeast_1": (0.49, 0.24, 0.49, 0.42), "khaby_lame_3": (0.51, 0.09, 0.20, 0.26),
}
LIMPIOS = {}
for _a in ANCLAS:
    LIMPIOS.setdefault(_a.rsplit("_", 1)[0], []).append(_a)
CELEBRIDADES = ["ishowspeed", "mrbeast", "khaby_lame"]

NOMBRE = {"lamine_yamal": "YAMAL", "cristiano_ronaldo": "RONALDO", "lionel_messi": "MESSI", "erling_haaland": "HAALAND",
          "kylian_mbapp": "MBAPPÉ", "neymar": "NEYMAR", "vin_cius_j_nior": "VINÍCIUS", "jude_bellingham": "BELLINGHAM",
          "ishowspeed": "SPEED", "mrbeast": "MRBEAST", "khaby_lame": "KHABY", "luis_su_rez": "SUÁREZ",
          "karim_benzema": "BENZEMA", "rodrygo": "RODRYGO", "xavi": "XAVI", "andr_s_iniesta": "INIESTA",
          "pedri": "PEDRI", "gavi": "GAVI", "toni_kroos": "KROOS", "luka_modri": "MODRIĆ", "nico_williams": "NICO",
          "kevin_de_bruyne": "DE BRUYNE", "ronaldinho": "RONALDINHO", "sergio_ramos": "RAMOS", "iker_casillas": "CASILLAS",
          "mohamed_salah": "SALAH", "harry_kane": "KANE", "jamal_musiala": "MUSIALA", "ousmane_demb_l": "DEMBÉLÉ",
          "zinedine_zidane": "ZIDANE", "thierry_henry": "HENRY", "david_beckham": "BECKHAM", "raphinha": "RAPHINHA",
          "federico_valverde": "VALVERDE", "achraf_hakimi": "HAKIMI", "julian_alvarez": "JULIÁN", "lautaro_mart_nez": "LAUTARO"}


def nombre(clave):
    return NOMBRE.get(clave, clave.replace("_", " ").upper())


# ------------------------------------------------------------------ recortes
@lru_cache(maxsize=64)
def _cargar(archivo):
    im = Image.open(TORSOS / f"{archivo}.png").convert("RGBA")
    return im.crop(im.getbbox())


class Recorte:
    """Torso escalado. Con cara_px (recortes de ANCLAS) la cara queda de ese ancho; si no, alto fijo.
    Da cx, ojos, menton, tope (de la cabeza) y cara en píxeles del recorte escalado."""

    def __init__(self, archivo, cara_px=None, alto=None):
        base = _cargar(archivo)
        an = ANCLAS.get(archivo)
        if cara_px and an:
            k = cara_px / (an[3] * base.width)
        else:
            k = (alto or 900) / base.height
        self.im = base.resize((max(1, int(base.width * k)), max(1, int(base.height * k))), Image.LANCZOS)
        w, h = self.im.size
        self.mask = np.asarray(self.im)[:, :, 3] > 110
        if an:
            self.cx, self.ojos, self.menton, self.cara = an[0] * w, an[1] * h, an[2] * h, an[3] * w
        else:
            self.cx, self.ojos, self.menton, self.cara = w / 2, 0.15 * h, 0.27 * h, 0.2 * w
        self.tope = max(0.0, self.ojos - 1.15 * (self.menton - self.ojos))
        self.cuello = self.menton + 0.25 * (self.menton - self.ojos)

    @property
    def w(self):
        return self.im.width

    @property
    def h(self):
        return self.im.height


# ------------------------------------------------------------------ dibujo
@lru_cache(maxsize=32)
def fuente(tam):
    return ImageFont.truetype(ANTON, tam)


def texto(dr, xy, s, tam, color=(255, 255, 255), borde=8, borde_col=(0, 0, 0), anchor="mm"):
    dr.text(xy, s, font=fuente(tam), fill=color, stroke_width=borde, stroke_fill=borde_col, anchor=anchor)


def ajustar(s, tam, ancho):
    while tam > 20 and fuente(tam).getlength(s) > ancho:
        tam -= 2
    return tam


def fondo_liso(color, vineta=0.35):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    d = np.sqrt(((xx - W / 2) / W) ** 2 + ((yy - H * 0.45) / H) ** 2)
    k = np.clip(1 - vineta * d * 1.6, 0, 1)[..., None]
    arr = np.array(color, np.float32)[None, None, :] * k
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


def check(dr, x, y, r, col=(40, 190, 70)):
    dr.ellipse((x - r, y - r, x + r, y + r), fill=col, outline=(255, 255, 255), width=5)
    dr.line([(x - r * 0.45, y + r * 0.02), (x - r * 0.1, y + r * 0.38), (x + r * 0.5, y - r * 0.35)], fill=(255, 255, 255), width=max(4, int(r * 0.22)), joint="curve")


def cruz(dr, x, y, r, col=(235, 40, 40), ancho=None):
    ancho = ancho or max(8, int(r * 0.28))
    dr.line([(x - r, y - r), (x + r, y + r)], fill=col, width=ancho)
    dr.line([(x - r, y + r), (x + r, y - r)], fill=col, width=ancho)


def suave(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def caer(u):
    """Caída con un rebotito al final (0 -> 1)."""
    u = min(max(u, 0.0), 1.0)
    if u < 0.75:
        return (u / 0.75) ** 2
    v = (u - 0.75) / 0.25
    return 1 - 0.08 * np.sin(np.pi * v)


def resorte(u, rebote=0.18):
    u = min(max(u, 0.0), 1.0)
    return 1 - np.exp(-6 * u) * np.cos(9 * u) * (1 - rebote) - rebote * np.exp(-6 * u) * 0


# ------------------------------------------------------------------ video
class Video:
    def __init__(self, ruta):
        self.ruta = Path(ruta)
        self.p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                                   "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                                   "-crf", "20", "-pix_fmt", "yuv420p", str(self.ruta)], stdin=subprocess.PIPE)

    def cuadro(self, im):
        self.p.stdin.write(np.asarray(im.convert("RGB"), np.uint8).tobytes())

    def cerrar(self):
        self.p.stdin.close(); self.p.wait()


# ------------------------------------------------------------------ audio propio (suave)
def _t(d):
    return np.arange(int(d * SR)) / SR


def pluck(f, d=0.3, vol=0.2):
    t = _t(d)
    return (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 12) * vol


def ding(d=0.8, f=1318):
    t = _t(d)
    return (np.sin(2 * np.pi * f * t) + 0.5 * np.sin(2 * np.pi * f * 1.5 * t)) * np.exp(-t * 5) * 0.16


def buzz(d=0.35):
    t = _t(d)
    s = np.sign(np.sin(2 * np.pi * 110 * t)) * 0.5 + np.sin(2 * np.pi * 116 * t) * 0.5
    return np.convolve(s, np.ones(40) / 40, mode="same") * np.minimum(t / 0.01, 1) * np.exp(-t * 4) * 0.22


def golpe(d=0.14):
    t = _t(d)
    return np.sin(2 * np.pi * (120 + 260 * np.exp(-40 * t)) * t) * np.exp(-t * 30) * 0.3


def whoosh(d=0.35, semilla=2):
    nz = np.random.default_rng(semilla).standard_normal(int(d * SR))
    t = _t(d)
    return np.convolve(nz, np.ones(24) / 24, mode="same") * np.sin(np.pi * t / d) ** 2 * 0.35


def agua(d=1.0, semilla=5):
    nz = np.random.default_rng(semilla).standard_normal(int(d * SR))
    t = _t(d)
    s = np.convolve(nz, np.ones(6) / 6, mode="same") - np.convolve(nz, np.ones(60) / 60, mode="same")
    return s * np.minimum(t / 0.08, 1) * np.minimum((d - t) / 0.2, 1) * 0.16


def tijera(d=0.12):
    t = _t(d)
    nz = np.random.default_rng(9).standard_normal(len(t))
    return (nz * 0.5 + np.sin(2 * np.pi * 3200 * t)) * np.exp(-t * 60) * 0.25


def flash(d=0.5):
    t = _t(d)
    nz = np.random.default_rng(3).standard_normal(len(t))
    return (np.convolve(nz, np.ones(4) / 4, mode="same") * np.exp(-t * 18) * 0.35
            + np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 30) * 0.08)


def brillo(d=1.0):
    t = _t(d)
    s = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * (3 + i)) for i, f in enumerate((1568, 2093, 2637, 3136)))
    return s * 0.06


def beat(dur, bpm=118, semilla=1):
    n = int(dur * SR); mix = np.zeros(n, np.float32); paso = 60 / bpm / 2
    tt = _t(0.3)
    kick = np.sin(2 * np.pi * (48 + 80 * np.exp(-25 * tt)) * tt) * np.exp(-10 * tt)
    th = _t(0.04)
    hat = np.random.default_rng(semilla).standard_normal(len(th)) * np.exp(-70 * th)
    acordes = [(220, 277.2, 329.6), (196, 246.9, 293.7), (174.6, 220, 261.6), (196, 246.9, 293.7)]
    for i in range(int(dur / paso)):
        s = int(i * paso * SR)
        if i % 4 == 0:
            j = min(n, s + len(kick)); mix[s:j] += 0.38 * kick[: j - s]
        if i % 2 == 1:
            j = min(n, s + len(hat)); mix[s:j] += 0.04 * hat[: j - s]
        if i % 8 == 0:
            ch = acordes[(i // 8) % 4]; tc = _t(min(paso * 8, dur - i * paso))
            pad = sum(np.sin(2 * np.pi * f * tc) for f in ch) / 3 * np.minimum(tc / 0.05, 1) * np.exp(-tc * 0.8) * 0.07
            j = min(n, s + len(pad)); mix[s:j] += pad[: j - s]
    return mix


def meme(nombre_mp3, vol=0.5):
    """Decodifica un sonido de la biblioteca de memes (si existe) a un array mono."""
    ruta = ROOT / "assets/sonidos_meme" / nombre_mp3
    if not ruta.exists():
        return np.zeros(1, np.float32)
    raw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(ruta), "-f", "s16le", "-ac", "1", "-ar", str(SR), "-"],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.int16).astype(np.float32) / 32768 * vol


class Mezcla:
    def __init__(self, dur):
        self.x = np.zeros(int(dur * SR) + SR, np.float32); self.dur = dur

    def add(self, t, sig, vol=1.0):
        i = int(t * SR); j = min(len(self.x), i + len(sig))
        if 0 <= i < len(self.x):
            self.x[i:j] += vol * sig[: j - i]

    def unir(self, mudo, salida, bpm=118, beat_vol=0.8):
        solo = self.x[: int(self.dur * SR)]
        pista = np.tanh((solo + beat(self.dur, bpm)[: len(solo)] * beat_vol) * 1.1) * 0.85
        wav = Path(salida).with_suffix(".wav")
        with wave.open(str(wav), "wb") as w:
            w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
            w.writeframes((np.clip(pista, -1, 1) * 32767).astype(np.int16).tobytes())
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mudo), "-i", str(wav), "-c:v", "copy", "-c:a", "aac",
                        "-b:a", "160k", "-shortest", "-movflags", "+faststart", str(salida)], check=True)
        Path(mudo).unlink(); wav.unlink()


def guardar_guion(ruta, guion):
    Path(ruta).write_text(json.dumps(guion, ensure_ascii=False, indent=1))
