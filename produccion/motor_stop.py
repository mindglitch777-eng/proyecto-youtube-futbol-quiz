#!/usr/bin/env python3
"""
MOTOR STOP (26/12): el motor de los formatos de "pausá en el momento justo" que inventa el arquitecto.

Por qué existe: del 16 al 25/12 el constructor le pedía a Gemini que escribiera cada video desde cero y salían cajas planas, caras
chicas flotando y casi sin movimiento (0 de 18 aprobados). Lo que rinde en el canal es simple y grande: recortes reales de cracks que
llenan la pantalla, algo que se mueve TODO el tiempo y un instante exacto en que encaja (CINTA, HEAD FIT, celebridad).

Acá un formato es una COMBINACIÓN de piezas ya hechas y probadas, así el arquitecto inventa formatos nuevos sin escribir código y
todos salen con la misma calidad:
  pieza       qué se mueve          cabeza · torso · cara (el pedazo de cara de la foto)
  objetivo    dónde tiene que caer   cuerpo_sin_cabeza · piernas · silueta · hueco_cara · marca · grilla
  movimiento  cómo se mueve          cinta · caida · rueda · orbita · rebote · pendulo · giro · tamano · puntero
  giros       vueltas de tuerca      celebridad · rondas · doble · saltos
Ver COMPATIBLE y EXISTENTES (las combinaciones que la fábrica ya produce: el arquitecto no las cuenta como nuevas).

Solo PIL + numpy + ffmpeg (sin cairo ni OpenCV) y sonido propio sintetizado: corre igual en GitHub y en cualquier máquina.

    python3 produccion/motor_stop.py spec.json salida.mp4 [semilla]
"""
import json
import math
import random
import subprocess
import sys
import tempfile
import wave
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parent
REC = ROOT / "assets" / "recortes"
W, H, FPS, SR = 1080, 1920, 30, 44100

PIEZAS = ("cabeza", "torso", "cara")
OBJETIVOS = ("cuerpo_sin_cabeza", "piernas", "silueta", "hueco_cara", "marca", "grilla")
MOVIMIENTOS = ("cinta", "caida", "rueda", "orbita", "rebote", "pendulo", "giro", "tamano", "puntero")
GIROS = ("celebridad", "rondas", "saltos")      # "doble" (dos blancos a la vez) quedó afuera: todo salía chico (26/12)
COMPATIBLE = {                       # pieza -> objetivos donde puede encajar
    "cabeza": ("cuerpo_sin_cabeza", "silueta", "marca"),
    "torso": ("piernas", "silueta", "marca"),
    "cara": ("hueco_cara", "grilla"),
}
CARRUSEL = ("cinta", "caida", "rueda", "orbita")           # muchas piezas a la vez dando vueltas
UNA_A_LA_VEZ = ("rebote", "pendulo", "giro", "tamano")     # una pieza que cambia de identidad
EXISTENTES = {                        # (pieza, objetivo, movimiento) que ya están en la fábrica con otro render
    ("cabeza", "cuerpo_sin_cabeza", "rueda"): "cabezas (HEAD FIT)",
    ("torso", "piernas", "cinta"): "cinta (CONVEYOR)",
    ("cara", "grilla", "puntero"): "find (FIND THE REAL)",
}
# 23/12 (vistas a 48 h con ese crack en el título / mediana del canal): Yamal 1,35 · Messi 1,28 · Ronaldo 1,19 · Neymar 1,00 · Vini 0,86 ·
# Haaland 0,60 · Mbappé 0,32. El protagonista sale con esos pesos.
PESO_PROTA = {"lamine_yamal": 1.35, "lionel_messi": 1.28, "cristiano_ronaldo": 1.19, "neymar": 1.0, "vin_cius_j_nior": 0.86,
              "erling_haaland": 0.6, "kylian_mbapp": 0.32}
SUPER = ["lamine_yamal", "lionel_messi", "cristiano_ronaldo", "neymar", "vin_cius_j_nior", "kylian_mbapp", "erling_haaland"]
NOMBRES = {"lamine_yamal": "YAMAL", "lionel_messi": "MESSI", "cristiano_ronaldo": "RONALDO", "neymar": "NEYMAR",
           "vin_cius_j_nior": "VINI JR", "kylian_mbapp": "MBAPPE", "erling_haaland": "HAALAND", "mrbeast": "MRBEAST",
           "ishowspeed": "SPEED", "khaby_lame": "KHABY", "ronaldinho": "RONALDINHO", "jude_bellingham": "BELLINGHAM",
           "mohamed_salah": "SALAH", "harry_kane": "KANE", "kevin_de_bruyne": "DE BRUYNE", "luka_modri": "MODRIC",
           "robert_lewandowski": "LEWANDOWSKI", "pedri": "PEDRI", "raphinha": "RAPHINHA", "zlatan_ibrahimovi": "ZLATAN"}
CELEBS = ["mrbeast", "ishowspeed", "khaby_lame"]          # en el canal la celebridad entre las piezas rinde 4,2x
FONDOS_LIMPIOS = ["estadio_0", "estadio_6"]           # revisados sin marca de agua (23/12)
COLORES = [((255, 214, 0), (20, 20, 30)), ((255, 255, 255), (200, 20, 40)), ((0, 255, 140), (10, 30, 20)), ((255, 90, 60), (30, 10, 10))]


# =========================================================================================== piezas (recortes reales)
def _alfa(im):
    return np.asarray(im.split()[3]) > 60


def _corrida(fila, x):
    if not fila[x]:
        idx = np.where(fila)[0]
        if not len(idx):
            return 0, x, x
        x = int(idx[np.argmin(abs(idx - x))])
    i = x
    while i > 0 and fila[i - 1]:
        i -= 1
    d = x
    while d < len(fila) - 1 and fila[d + 1]:
        d += 1
    return d - i + 1, i, d


@lru_cache(maxsize=512)
def _abrir(ruta):
    return Image.open(ruta).convert("RGBA")


@lru_cache(maxsize=1024)
def cuello(ruta, escaneo=None, cabeza_max=None):
    """(y_corte, x_cuello, ancho_cabeza, y_arriba, ok). Sin OpenCV: sigue el ancho del recorte bajo la coronilla; la cabeza es la parte
    angosta de arriba y el corte va entre el cuello y los hombros. ok=False si la proporción de la cabeza no es creíble."""
    im = _abrir(ruta)
    entero = "/cuerpos/" in str(ruta)
    escaneo = escaneo or (0.3 if entero else 0.6)
    cabeza_max = cabeza_max or (0.09 if entero else 0.18)
    a = _alfa(im)
    filas = np.where(a.any(1))[0]
    if not len(filas):
        return 0, 0, 0, 0, False
    top, bot = int(filas[0]), int(filas[-1])
    h = bot - top
    tt = a[top:top + max(3, int(h * 0.03))]
    xc = int(np.where(tt.any(0))[0].mean())
    ws, cs = [], []
    for y in range(top, top + int(h * escaneo)):
        w, i, d = _corrida(a[y], xc)
        ws.append(w)
        xc = (i + d) // 2 if w else xc
        cs.append(xc)
    sm = np.convolve(np.array(ws, float), np.ones(5) / 5, "same")
    n = len(sm)
    if n < 20:
        return 0, 0, 0, top, False
    hi = int(np.argmax(sm[:max(5, int(h * cabeza_max))]))
    hw = float(sm[hi])
    j = hi
    while j < n - 1 and sm[j] < 1.45 * hw:
        j += 1
    seg = sm[hi:j + 1]
    nk = hi + int(np.argmin(seg)) if len(seg) else j
    corte = int(nk + 0.35 * (j - nk))
    alto_cab = corte
    ok = hw > 20 and 0.9 <= alto_cab / max(hw, 1) <= 1.75 and j < n - 1
    return top + corte, int(cs[min(corte, n - 1)]), hw, top, bool(ok)


CACHE = REC / "motor_stop_indice.json"


@lru_cache(maxsize=1)
def indice():
    """Qué recortes sirven de cada jugador: torsos con cabeza creíble y cuerpos enteros con cuello creíble (queda guardado: medirlos
    todos tarda ~40 s). Si cambian los recortes, se rehace solo."""
    firma = sorted(p.name for d in ("torsos", "cuerpos") for p in (REC / d).glob("*.png"))
    if CACHE.exists():
        c = json.loads(CACHE.read_text())
        if c.get("firma") == len(firma) and c.get("version") == 4:
            return ({k: [str(REC / "torsos" / x) for x in v] for k, v in c["torsos"].items()},
                    {k: [str(REC / "cuerpos" / x) for x in v] for k, v in c["cuerpos"].items()})
    tor, cue = {}, {}
    for p in sorted((REC / "torsos").glob("*.png")):
        clave = p.stem.rsplit("_", 1)[0]
        if cuello(str(p))[4]:
            cab = cabeza(str(p), 120)[0]
            # 26/12: fuera las cabezas cortadas en la boca (alto/ancho < 1,05) y las que son un brazo o una mano (poca piel)
            if cab.height / cab.width >= 1.05 and piel(cab) >= 0.55:
                tor.setdefault(clave, []).append(str(p))
    for p in sorted((REC / "cuerpos").glob("*.png")):
        clave = p.stem.rsplit("_", 1)[0]
        im = _abrir(str(p))
        if im.height < 900:
            continue
        y, x, hw, top, ok = cuello(str(p))
        if ok and (y - top) < 0.25 * (im.height - top):
            cue.setdefault(clave, []).append(str(p))
    try:
        CACHE.write_text(json.dumps(dict(version=4, firma=len(firma), torsos={k: [Path(x).name for x in v] for k, v in tor.items()},
                                         cuerpos={k: [Path(x).name for x in v] for k, v in cue.items()}), ensure_ascii=False) + "\n")
    except OSError:
        pass
    return tor, cue


def piel(im):
    """Fracción de la cabeza recortada que tiene color de piel (YCrCb, sirve para todos los tonos). Descarta recortes donde la
    "cabeza" resultó ser una mano o una pelota (pasó con un decoy de la rueda el 26/12)."""
    a = np.asarray(im.convert("RGBA")).astype(np.float32)
    m = a[..., 3] > 128
    if m.sum() < 50:
        return 0.0
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    cr = 128 + 0.5 * r - 0.4187 * g - 0.0813 * b
    cb = 128 - 0.1687 * r - 0.3313 * g + 0.5 * b
    ok = (cr > 133) & (cr < 175) & (cb > 75) & (cb < 130)
    return float(ok[m].mean())


def nombre(clave):
    return NOMBRES.get(clave, clave.replace("_", " ").upper()[:12])


def _escalar(im, s):
    return im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)


def _borde(im, grosor=6, color=(255, 255, 255)):
    a = im.split()[3].filter(ImageFilter.MaxFilter(grosor * 2 + 1))
    out = Image.new("RGBA", im.size, color + (0,))
    out.putalpha(a)
    out.alpha_composite(im)
    return out


def _sombra(im, r=18, op=110):
    a = im.split()[3].filter(ImageFilter.GaussianBlur(r)).point(lambda v: int(v * op / 255))
    s = Image.new("RGBA", im.size, (0, 0, 0, 0))
    s.putalpha(a)
    return s


def cabeza(ruta, ancho):
    """Cabeza (con cuello) recortada del torso, escalada a `ancho` de cabeza. Devuelve (img, (x_cuello, y_cuello) en la img)."""
    im = _abrir(ruta)
    y, x, hw, top, ok = cuello(ruta)
    pad = int(hw * 0.9)
    caja = (max(0, x - pad), max(0, top - 4), min(im.width, x + pad), y)
    c = im.crop(caja)
    # que no entren hombros ni brazos levantados: máscara elíptica suave alrededor de la cabeza
    m = Image.new("L", c.size, 0)
    ImageDraw.Draw(m).ellipse([x - caja[0] - hw * 0.62, 0, x - caja[0] + hw * 0.62, c.height + hw * 0.5], fill=255)
    m = m.filter(ImageFilter.GaussianBlur(3))
    c.putalpha(Image.fromarray(np.minimum(np.asarray(c.split()[3]), np.asarray(m))))
    bb = c.getbbox() or (0, 0, c.width, c.height)
    c = c.crop(bb)
    s = ancho / max(hw, 1)
    c = _borde(_escalar(c, s), 5)
    return c, ((x - caja[0] - bb[0]) * s + 5, c.height - 5)


def torso(ruta, alto):
    im = _abrir(ruta)
    bb = im.getbbox()
    im = im.crop(bb)
    return _borde(_escalar(im, alto / im.height), 6)


def cuerpo_sin_cabeza(ruta, alto):
    """Cuerpo entero sin cabeza, de `alto` px. Devuelve (img, (x_cuello, y_cuello), ancho_cabeza)."""
    im = _abrir(ruta)
    y, x, hw, top, ok = cuello(ruta)
    c = im.crop((0, y, im.width, im.getbbox()[3]))
    s = alto / c.height
    c = _escalar(c, s)
    bb = c.getbbox()
    c = c.crop((bb[0], 0, bb[2], c.height))
    return _borde(c, 6), ((x * s) - bb[0] + 6, 6), hw * s


def piernas(ruta, alto):
    """Mitad de abajo de un cuerpo (cintura para abajo). Devuelve (img, (x_cintura, y_cintura), ancho_cintura)."""
    im = _abrir(ruta)
    bb = im.getbbox()
    y, x, hw, top, ok = cuello(ruta)
    total = bb[3] - top
    yc = int(top + total * 0.47)
    c = im.crop((bb[0], yc, bb[2], bb[3]))
    s = alto / c.height
    c = _borde(_escalar(c, s), 6)
    fila = _alfa(c)[8]
    xs = np.where(fila)[0]
    xm = int(xs.mean()) if len(xs) else c.width // 2
    ancho = (xs[-1] - xs[0]) if len(xs) else c.width // 3
    return c, (xm, 6), ancho


def silueta(im, color=(8, 8, 14), brillo=(255, 230, 60)):
    a = im.split()[3]
    s = Image.new("RGBA", im.size, color + (0,))
    s.putalpha(a.point(lambda v: 255 if v > 90 else 0))
    glow = Image.new("RGBA", im.size, brillo + (0,))
    glow.putalpha(a.filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(3)).point(lambda v: min(255, int(v * 1.2))))
    glow.alpha_composite(s)
    return glow


def deformar(im, tipo, rng):
    """Caras "trucadas" para la grilla (una sola queda real). Todo con PIL: estirar, aplastar, ojos chicos, espejo raro, ondas."""
    w, h = im.size
    if tipo == "ancha":
        return im.resize((int(w * 1.35), int(h * 0.85))).resize((w, h))
    if tipo == "larga":
        return im.resize((int(w * 0.72), int(h * 1.2))).resize((w, h))
    if tipo == "onda":
        a = np.asarray(im).copy()
        for y in range(h):
            a[y] = np.roll(a[y], int(10 * math.sin(y / 18 + rng.random())), axis=0)
        return Image.fromarray(a)
    if tipo == "bulto":
        a = np.asarray(im)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        cx, cy = w / 2, h * 0.45
        dx, dy = xx - cx, yy - cy
        r = np.sqrt(dx * dx + dy * dy) / (0.5 * min(w, h))
        k = np.where(r < 1, (r ** 0.55) / np.maximum(r, 1e-3), 1.0)
        sx = np.clip(cx + dx * k, 0, w - 1).astype(int)
        sy = np.clip(cy + dy * k, 0, h - 1).astype(int)
        return Image.fromarray(a[sy, sx])
    if tipo == "medio_espejo":
        izq = im.crop((0, 0, w // 2, h))
        out = im.copy()
        out.paste(izq.transpose(Image.FLIP_LEFT_RIGHT), (w // 2, 0))
        return out
    if tipo == "color":
        r, g, b, a = im.split()
        return Image.merge("RGBA", (b, r, g, a))
    return im.rotate(180)


# =========================================================================================== dibujo
@lru_cache(maxsize=16)
def fuente(tam, cual="Anton-Regular.ttf"):
    return ImageFont.truetype(str(ROOT / "assets" / "fuentes" / cual), int(tam))


def texto(d, xy, s, tam, color=(255, 255, 255), borde=10, borde_col=(15, 15, 25), ancho_max=W - 60):
    s = str(s).upper()
    f = fuente(tam)
    while d.textlength(s, font=f) > ancho_max and tam > 30:
        tam -= 4
        f = fuente(tam)
    d.text(xy, s, font=f, fill=color, anchor="mm", stroke_width=borde, stroke_fill=borde_col)


def octogono(d, cx, cy, r, color=(220, 25, 35)):
    pts = [(cx + r * math.cos(math.pi / 8 + k * math.pi / 4), cy + r * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    d.polygon(pts, fill=(255, 255, 255))
    pts2 = [(cx + r * 0.86 * math.cos(math.pi / 8 + k * math.pi / 4), cy + r * 0.86 * math.sin(math.pi / 8 + k * math.pi / 4)) for k in range(8)]
    d.polygon(pts2, fill=color)
    texto(d, (cx, cy + 2), "STOP", int(r * 0.62), borde=0)


@lru_cache(maxsize=8)
def fondo(nombre_fondo, tinte):
    if nombre_fondo.startswith("estadio"):
        im = Image.open(ROOT / "assets" / "fondos" / f"{nombre_fondo}.jpg").convert("RGB")
        s = max(W / im.width, H / im.height)
        im = _escalar(im, s)
        im = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H))
        im = im.filter(ImageFilter.GaussianBlur(3))
        a = np.asarray(im).astype(np.float32) * 0.82
        return Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA")
    c1, c2 = {"azul": ((10, 40, 110), (5, 10, 35)), "rojo": ((150, 15, 30), (30, 5, 10)), "verde": ((10, 110, 60), (5, 30, 15)),
              "violeta": ((80, 20, 140), (15, 5, 40))}.get(tinte, ((20, 20, 40), (5, 5, 10)))
    k = np.linspace(0, 1, H)[:, None, None]
    a = np.array(c1, np.float32) * (1 - k) + np.array(c2, np.float32) * k
    a = np.repeat(a, W, axis=1)
    yy, xx = np.mgrid[0:H, 0:W]
    rayos = (np.sin(np.arctan2(yy - H * 0.55, xx - W / 2) * 14) > 0.6) * 14
    return Image.fromarray(np.clip(a + rayos[..., None], 0, 255).astype(np.uint8)).convert("RGBA")


def pegar(base, img, x, y, ancla=(0.5, 0.5), ang=0.0, esc=1.0, alfa=1.0):
    if esc != 1.0:
        img = _escalar(img, esc)
    ax, ay = img.width * ancla[0], img.height * ancla[1]
    if ang:
        r = img.rotate(ang, expand=True, resample=Image.BICUBIC)
        # el ancla rota con la imagen
        cx, cy = img.width / 2, img.height / 2
        dx, dy = ax - cx, ay - cy
        t = math.radians(-ang)
        ax = r.width / 2 + dx * math.cos(t) - dy * math.sin(t)
        ay = r.height / 2 + dx * math.sin(t) + dy * math.cos(t)
        img = r
    if alfa < 1.0:
        img = img.copy()
        img.putalpha(img.split()[3].point(lambda v: int(v * alfa)))
    px, py = int(x - ax), int(y - ay)
    if px > base.width or py > base.height or px + img.width < 0 or py + img.height < 0:
        return
    base.alpha_composite(img, (px, py)) if px >= 0 and py >= 0 and px + img.width <= base.width and py + img.height <= base.height \
        else _pegar_recortado(base, img, px, py)


def _pegar_recortado(base, img, px, py):
    x0, y0 = max(0, -px), max(0, -py)
    x1, y1 = min(img.width, base.width - px), min(img.height, base.height - py)
    if x1 > x0 and y1 > y0:
        base.alpha_composite(img.crop((x0, y0, x1, y1)), (px + x0, py + y0))


def suave(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


# =========================================================================================== sonido propio
def _env(n, ataque=0.005, caida=0.2):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(ataque, 1e-4)) * np.exp(-t / max(caida, 1e-4))


def _kick():
    n = int(0.35 * SR)
    t = np.arange(n) / SR
    f = 50 + 110 * np.exp(-t * 28)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * _env(n, 0.002, 0.12)


def _hat(rng):
    n = int(0.06 * SR)
    x = rng.standard_normal(n)
    x = np.diff(x, prepend=0)
    return x * _env(n, 0.001, 0.02) * 0.25


def _tono(f, dur, caida=0.25, armonicos=(1, 0.5, 0.25)):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = sum(a * np.sin(2 * np.pi * f * (k + 1) * t) for k, a in enumerate(armonicos))
    return s * _env(n, 0.003, caida)


def efecto(nombre_ef):
    rng = np.random.default_rng(len(nombre_ef))
    if nombre_ef == "tick":
        return _tono(1400, 0.06, 0.02, (1, 0.3)) * 0.35
    if nombre_ef == "pluck":
        return _tono(660, 0.25, 0.08) * 0.4
    if nombre_ef == "ding":
        return (_tono(1318.5, 0.9, 0.35, (1, 0.2)) + _tono(1975.5, 0.9, 0.3, (0.6,))) * 0.45
    if nombre_ef == "whoosh":
        n = int(0.35 * SR)
        x = rng.standard_normal(n)
        k = np.hanning(n)
        y = np.convolve(x, np.ones(30) / 30, "same") * k
        return y * 0.9
    if nombre_ef == "boom":
        return (_kick() * 1.3 + np.concatenate([_hat(rng) * 4, np.zeros(int(0.29 * SR))])[:int(0.35 * SR)]) * 0.8
    if nombre_ef == "pop":
        return _tono(320, 0.12, 0.03, (1, 0.6, 0.3)) * 0.6
    return np.zeros(10)


def musica(dur, semilla, bpm=None):
    """Base propia (bombo, platillo, bajo y acordes) a 120-132 bpm. Sin música de terceros."""
    rng = np.random.default_rng(semilla)
    bpm = bpm or int(rng.choice([120, 124, 128, 132]))
    n = int(dur * SR) + SR
    out = np.zeros(n, np.float32)
    beat = 60 / bpm
    raiz = float(rng.choice([55.0, 58.27, 61.74, 65.41]))
    prog = [[0, 3, 7], [-4, 0, 3], [-2, 2, 5], [-5, -1, 2]]
    k = _kick()
    for i in range(int(dur / beat) + 2):
        a = int(i * beat * SR)
        b = min(n, a + len(k))
        out[a:b] += k[: b - a] * 0.9
        h = _hat(rng)
        a2 = int((i + 0.5) * beat * SR)
        b2 = min(n, a2 + len(h))
        out[a2:b2] += h[: b2 - a2]
        acorde = prog[(i // 4) % 4]
        f = raiz * 2 ** (acorde[0] / 12)
        ba = _tono(f, beat * 0.9, beat * 0.5, (1, 0.6, 0.3)) * 0.35
        b3 = min(n, a + len(ba))
        out[a:b3] += ba[: b3 - a]
        if i % 2 == 0:
            for nota in acorde:
                st = _tono(raiz * 4 * 2 ** (nota / 12), beat * 0.4, 0.08, (1, 0.3)) * 0.09
                b4 = min(n, a + len(st))
                out[a:b4] += st[: b4 - a]
    return out[: int(dur * SR)]


def mezclar(dur, eventos, semilla):
    n = int(dur * SR)
    fx = np.zeros(n, np.float32)
    for t, ef, vol in eventos:
        s = efecto(ef) * vol
        a = int(t * SR)
        if 0 <= a < n:
            b = min(n, a + len(s))
            fx[a:b] += s[: b - a]
    m = musica(dur, semilla) * 0.55
    # que la música respire en el momento exacto (se nota el encaje)
    return np.tanh((m + fx) * 1.2) * 0.85


# =========================================================================================== escena
class Escena:
    """Una ronda de juego dentro de una caja de la pantalla. `cuadro(base, t)` la dibuja; `eventos` son los sonidos."""

    def __init__(self, spec, rng, caja=(0, 0, W, H), protagonista=None, velocidad=1.0, t0=0.0, dur=None, deco=True):
        self.spec, self.rng, self.caja = spec, rng, caja
        self.S = caja[3] / H
        P = spec.get("perillas") or {}
        self.dur = dur or float(P.get("dur", 7.0))
        self.t0 = t0
        self.vueltas = max(1, int(round(float(P.get("vueltas", 2)) * velocidad)))
        self.n = int(P.get("n_piezas", 6))
        self.t_enc = float(P.get("t_encaje", 0.5))
        self.saltos = "saltos" in (spec.get("giros") or []) or float(P.get("saltos", 0)) > 0
        self.quieto = float(P.get("saltos", 0.35)) if self.saltos else 0.0
        self.tam = float(P.get("tam", 1.0))
        # lluvia de señuelos a los costados en la caída: sí con cabezas y caras (chicas), no con torsos (queda un lío)
        self.lluvia = bool(P.get("lluvia", spec.get("pieza") != "torso"))
        self.deco = deco
        self.pieza, self.objetivo, self.mov = spec["pieza"], spec["objetivo"], spec["movimiento"]
        self.eventos = []
        tor, cue = indice()
        disponibles = [c for c in SUPER if c in tor and (self.objetivo not in ("cuerpo_sin_cabeza", "piernas") or c in cue)]
        if not disponibles:
            raise RuntimeError("no hay recortes para esta combinación")
        protagonista = protagonista or spec.get("_protagonista")
        self.prota = protagonista if protagonista in disponibles else rng.choices(
            disponibles, weights=[PESO_PROTA.get(c, 0.5) ** 2 for c in disponibles])[0]
        otros = [c for c in tor if c != self.prota and c in NOMBRES and c not in CELEBS]
        rng.shuffle(otros)
        otros.sort(key=lambda c: c not in SUPER)                 # primero superestrellas (el título es "crack vs crack")
        pedidos = [c for c in (spec.get("_otros") or []) if c in otros]   # los que nombra el título van seguro
        otros = pedidos + [c for c in otros if c not in pedidos]
        self.decoys = otros[: self.n - 1]
        if "celebridad" in (spec.get("giros") or []):
            celeb = [c for c in CELEBS if c in tor]
            if celeb:
                self.decoys[rng.randrange(len(self.decoys))] = rng.choice(celeb)
        self.claves = [self.prota] + self.decoys                 # índice 0 = la correcta
        self._preparar(tor, cue)

    # ------------------------------------------------------------------ piezas a tamaño
    def _preparar(self, tor, cue):
        S, rng = self.S, self.rng
        cx, cy, cw, ch = self.caja
        self.cx = cx + cw / 2
        o = self.objetivo
        self.blanco_img, self.blanco_xy = None, None
        if o == "cuerpo_sin_cabeza":
            # cuerpo grande (las piernas pueden salir de cuadro): el cuello queda al 42 % de la pantalla y la cabeza se ve grande
            img, (nx, ny), hw = cuerpo_sin_cabeza(rng.choice(cue[self.prota]), int(1950 * S * self.tam))
            self.blanco_img = img
            self.blanco_pos = (self.cx - nx, cy + ch * 0.42 - ny)
            self.P = (self.blanco_pos[0] + nx, self.blanco_pos[1] + ny)
            self.ancho_cab = hw * 1.05
            hechas = [cabeza(rng.choice(tor[c]), self.ancho_cab) for c in self.claves]
            self.imgs = [h[0] for h in hechas]
            self.anclas = [(h[1][0] / h[0].width, h[1][1] / h[0].height) for h in hechas]
        elif o == "piernas":
            img, (wx, wy), ancho = piernas(rng.choice(cue[self.prota]), int(860 * S * self.tam))
            self.blanco_img = img
            self.blanco_pos = (self.cx - wx, cy + ch - img.height - int(30 * S))
            self.P = (self.blanco_pos[0] + wx, self.blanco_pos[1] + wy + 10 * S)
            self.imgs = [torso(rng.choice(tor[c]), int(720 * S * self.tam)) for c in self.claves]
            self.anclas = [(0.5, 0.97)] * len(self.imgs)
        elif o in ("silueta", "marca"):
            alto = int((760 if self.pieza == "torso" else 360) * S * self.tam)
            if self.pieza == "torso":
                self.imgs = [torso(rng.choice(tor[c]), alto) for c in self.claves]
            else:
                self.imgs = [cabeza(rng.choice(tor[c]), alto * 0.62)[0] for c in self.claves]
            self.anclas = [(0.5, 0.5)] * len(self.imgs)
            self.P = (self.cx, cy + ch * (0.62 if self.mov not in ("rueda",) else 0.70))
            if o == "silueta":
                self.blanco_img = silueta(self.imgs[0])
                self.blanco_pos = (self.P[0] - self.blanco_img.width / 2, self.P[1] - self.blanco_img.height / 2)
        elif o == "hueco_cara":
            # la cara del crack sale de la foto como un óvalo; las piezas son óvalos iguales con caras de otros (Face Slice, 6,2 M)
            ruta = rng.choice(tor[self.prota])
            foto = torso(ruta, int(1350 * S * self.tam))
            y, x, hw, top, ok = cuello(ruta)
            im0 = _abrir(ruta)
            b0 = im0.getbbox()
            s = (foto.height - 12) / (b0[3] - b0[1])
            bx = (x - b0[0]) * s + 6
            yt, yb = (top - b0[1]) * s + 6, (y - b0[1]) * s + 6
            ww, hh = int(hw * s * 0.86), int((yb - yt) * 0.62)
            cxo, cyo = bx, yt + (yb - yt) * 0.52
            caja_cara = (int(cxo - ww / 2), int(cyo - hh / 2), int(cxo - ww / 2) + ww, int(cyo - hh / 2) + hh)
            mascara = Image.new("L", (ww, hh), 0)
            ImageDraw.Draw(mascara).ellipse([0, 0, ww - 1, hh - 1], fill=255)
            mascara = mascara.filter(ImageFilter.GaussianBlur(1.5))

            def ovalo(img):
                o2 = img.convert("RGBA").resize((ww, hh)) if img.size != (ww, hh) else img.convert("RGBA")
                o2.putalpha(Image.fromarray(np.minimum(np.asarray(o2.split()[3]), np.asarray(mascara))))
                return _borde(o2, 5)
            pedazo = ovalo(foto.crop(caja_cara))
            arr = np.asarray(foto).copy()
            hm = np.zeros(arr.shape[:2], bool)
            hm[caja_cara[1]:caja_cara[3], caja_cara[0]:caja_cara[2]] = np.asarray(mascara) > 128
            arr[hm, :3] = (arr[hm, :3] * 0.1 + np.array([8, 8, 14]) * 0.9).astype(np.uint8)
            self.blanco_img = Image.fromarray(arr)
            dd = ImageDraw.Draw(self.blanco_img)
            for k in range(0, 360, 20):                       # borde punteado blanco
                dd.arc(caja_cara, k, k + 11, fill=(255, 255, 255, 255), width=max(4, int(8 * S)))
            self.blanco_pos = (self.cx - foto.width / 2, cy + ch - foto.height + int(40 * S))
            self.P = (self.blanco_pos[0] + cxo, self.blanco_pos[1] + cyo)
            self.imgs = [pedazo]
            for c in self.decoys:
                r2 = rng.choice(tor[c])
                cab = cabeza(r2, ww / 0.86)[0]
                fx, fy = cab.width / 2, cab.height * 0.5
                self.imgs.append(ovalo(cab.crop((int(fx - ww / 2), int(fy - hh / 2), int(fx - ww / 2) + ww, int(fy - hh / 2) + hh))))
            self.anclas = [(0.5, 0.5)] * len(self.imgs)
        elif o == "grilla":
            self.lado = 4
            self.celda = int(240 * S)
            base_cab = cabeza(rng.choice(tor[self.prota]), self.celda * 0.62)[0]
            tipos = ["ancha", "larga", "onda", "bulto", "medio_espejo", "color", "ancha", "larga", "onda", "bulto", "medio_espejo",
                     "larga", "ancha", "onda", "bulto"]
            rng.shuffle(tipos)
            self.real = rng.randrange(self.lado * self.lado)
            self.imgs = []
            for i in range(self.lado * self.lado):
                self.imgs.append(base_cab if i == self.real else deformar(base_cab, tipos[i % len(tipos)], rng))
            gx0 = self.cx - self.lado * self.celda / 2
            gy0 = cy + ch * 0.25
            self.celdas = [(gx0 + (i % self.lado + 0.5) * self.celda, gy0 + (i // self.lado + 0.5) * self.celda * 1.08)
                           for i in range(self.lado * self.lado)]
            self.P = self.celdas[self.real]
        self.sombras = [_sombra(im) for im in self.imgs]

    # ------------------------------------------------------------------ tiempo -> posición en el carrusel
    def fase(self, t):
        """u: vueltas recorridas. La pieza correcta (0) está sobre el blanco cuando u es entero + t_enc (una vez por vuelta)."""
        u = self.vueltas * (t / self.dur)
        if self.saltos:
            paso = 1.0 / self.n
            k = math.floor(u / paso)
            f = (u - k * paso) / paso
            mov = max(0.0, (f - self.quieto) / (1 - self.quieto))
            u = (k + suave(mov)) * paso
        return u

    def momentos(self):
        """Instantes (s) en que la correcta queda perfecta."""
        return [self.t0 + (k + self.t_enc) * self.dur / self.vueltas for k in range(self.vueltas)]

    def posiciones(self, t):
        """[(i, x, y, ang, esc, alfa)] de las piezas visibles en el instante t (local)."""
        S, P, mov, n = self.S, self.P, self.mov, self.n
        out = []
        if mov in CARRUSEL:
            for i in range(n):
                s = ((i / n) - (self.fase(t) - self.fase(self.t_enc * self.dur / self.vueltas))) % 1.0
                if mov == "cinta":
                    paso = (max(im.width for im in self.imgs) * 1.18 if self.pieza != "torso"
                            else max(560 * S, max(im.width for im in self.imgs) * 0.92))
                    x = P[0] + ((s + 0.5) % 1.0 - 0.5) * n * paso * -1
                    out.append((i, x, P[1], 0.0, 1.0, 1.0))
                elif mov == "caida":
                    paso = max(im.height for im in self.imgs) * 1.45
                    y = P[1] + ((s + 0.5) % 1.0 - 0.5) * n * paso * -1
                    sway = math.sin((y - P[1]) / (220 * S)) * 6 * (1 if i % 2 else -1)
                    debajo = (y - P[1]) / (0.6 * self.imgs[i].height)
                    alfa = 1.0 if debajo <= 0 else max(0.0, 1 - debajo)
                    if alfa > 0:
                        out.append((i, P[0] + sway * S * 4, y, sway, 1.0, alfa))
                    # lluvia a los costados (solo señuelos, a otra velocidad): llena la pantalla de acción sin tapar el encaje
                    if i > 0 and self.lluvia:
                        for lado in (-1, 1):
                            s2 = (s * 1.0 + 0.37 * lado + 0.5 * (i % 2)) % 1.0
                            y2 = (self.caja[1] - 300 * S) + s2 * (self.caja[3] + 600 * S)
                            x2 = P[0] + lado * 360 * S
                            out.append((i, x2, y2, sway * 2 * lado, 0.78, 0.9))
                elif mov == "rueda":
                    R = 330 * S
                    C = (P[0], P[1] - R)
                    a = math.pi / 2 + s * 2 * math.pi
                    out.append((i, C[0] + R * math.cos(a), C[1] + R * math.sin(a), 0.0, 1.0, 1.0))
                elif mov == "orbita":
                    C = (self.cx, P[1] - 380 * S)
                    a = math.pi / 2 + s * 2 * math.pi
                    out.append((i, C[0] + 380 * S * math.cos(a), C[1] + 380 * S * math.sin(a) * 1.0, 0.0,
                                0.78 + 0.22 * (0.5 + 0.5 * math.sin(a)), 1.0))
            return out
        if mov == "puntero":
            pasos = len(self.celdas)
            u = self.fase(t) * pasos / self.n           # recorre toda la grilla una vez por vuelta
            orden = getattr(self, "_orden", None)
            if orden is None:
                orden = list(range(pasos))
                self.rng.shuffle(orden)
                orden.remove(self.real)
                k = int(round(self.t_enc * pasos)) % pasos
                orden.insert(k, self.real)
                self._orden = orden
            j = int(math.floor(u + 1e-6)) % pasos
            return [("puntero", orden[j], u - math.floor(u))]
        # una pieza a la vez que cambia de identidad: cada "segmento" es una pieza; la correcta pasa en t_enc de cada vuelta
        seg_por_vuelta = n
        dseg = self.dur / self.vueltas / seg_por_vuelta
        tc = self.t_enc * self.dur / self.vueltas                # instante del primer encaje
        z = (t - tc) / dseg + 0.5                                 # la correcta está en la mitad de su segmento
        k = math.floor(z)
        f = z - k
        idx = k % seg_por_vuelta
        ident = 0 if idx == 0 else 1 + ((idx - 1) % (n - 1))
        if mov == "rebote":
            # rebota contra las paredes; en la mitad del segmento pasa justo por el blanco
            vx, vy = 900 * S, 1340 * S
            xm, xM, ym, yM = 140 * S, self.caja[2] - 140 * S, self.caja[1] + 260 * S, P[1] + 60 * S
            def plegar(v, a, b):
                L = b - a
                v = (v - a) % (2 * L)
                return a + (v if v < L else 2 * L - v)
            tt = t - tc
            x = plegar(P[0] + vx * tt, xm, xM)
            y = plegar(P[1] + vy * tt, ym, yM)
            ident = self._ident_rebote(t)
            return [(ident, x, y, 0.0, 1.0, 1.0)]
        if mov == "pendulo":
            A = 34.0
            ang = A * math.sin(math.pi * (f - 0.5))              # pasa por 0 en la mitad de cada segmento
            L = 620 * S
            piv = (P[0], P[1] - L)
            a = math.radians(ang)
            x, y = piv[0] + L * math.sin(a), piv[1] + L * math.cos(a)
            return [(ident, x, y, -ang * 0.6, 1.0, 1.0, piv)]
        if mov == "giro":
            ang = 360.0 * (f - 0.5)
            return [(ident, P[0], P[1], ang, 1.0, 1.0)]
        if mov == "tamano":
            esc = 1.0 + 0.75 * math.sin(math.pi * (f - 0.5)) * (1 if k % 2 else -1) * 0.7
            esc = max(0.35, esc)
            return [(ident, P[0], P[1], 0.0, esc, 1.0)]
        return out

    def _ident_rebote(self, t):
        # cambia de cara cada vez que toca una pared (aprox: por segmentos de tiempo)
        n = self.n
        dseg = self.dur / self.vueltas / n
        tc = self.t_enc * self.dur / self.vueltas
        k = math.floor((t - tc) / dseg + 0.5)
        idx = k % n
        return 0 if idx == 0 else 1 + ((idx - 1) % (n - 1))

    # ------------------------------------------------------------------ dibujo de un cuadro
    def perfecto(self, t):
        tol = 1.6 / FPS
        return any(abs(t + self.t0 - m) < tol for m in self.momentos())

    def cuadro(self, base, t):
        S = self.S
        perfecto = self.perfecto(t)
        d = ImageDraw.Draw(base)
        if self.objetivo == "marca":
            r = 250 * S * (1.15 if self.pieza == "torso" else 0.62) * self.tam
            pul = 1 + 0.05 * math.sin(t * 9)
            col = (0, 255, 120) if perfecto else (255, 220, 0)
            for k in range(3):
                rr = r * pul + k * 8 * S
                d.ellipse([self.P[0] - rr, self.P[1] - rr, self.P[0] + rr, self.P[1] + rr], outline=col + (255 - k * 70,),
                          width=max(3, int((10 - k * 3) * S)))
        if self.blanco_img is not None:
            if self.objetivo != "silueta":
                base.alpha_composite(_sombra(self.blanco_img), (int(self.blanco_pos[0] + 14 * S), int(self.blanco_pos[1] + 20 * S))) \
                    if self.deco else None
            pegar(base, self.blanco_img, self.blanco_pos[0], self.blanco_pos[1], ancla=(0, 0))
        if self.mov == "puntero":
            _, cel, f = self.posiciones(t)[0]
            for i, (x, y) in enumerate(self.celdas):
                pegar(base, self.imgs[i], x, y)
            x, y = self.celdas[cel]
            c = self.celda * 0.52
            col = (0, 255, 120) if (cel == self.real and perfecto) else (255, 40, 40)
            d.rounded_rectangle([x - c, y - c * 1.05, x + c, y + c * 1.05], radius=int(22 * S), outline=col, width=max(6, int(12 * S)))
            return
        if self.mov in ("cinta",):
            d.rectangle([self.caja[0], self.P[1] - (720 if self.pieza == "torso" else 330) * S - 40 * S, self.caja[0] + self.caja[2],
                         self.P[1] - (720 if self.pieza == "torso" else 330) * S - 18 * S], fill=(40, 44, 52, 255))
        if self.mov == "rueda":
            R = 330 * S
            d.ellipse([self.P[0] - R * 1.0, self.P[1] - 2 * R, self.P[0] + R, self.P[1]], outline=(255, 255, 255, 90), width=max(2, int(5 * S)))
        for pos in self.posiciones(t):
            i, x, y, ang, esc, alfa = pos[:6]
            im = self.imgs[i]
            an = self.anclas[i]
            if self.mov == "cinta":
                top = y - im.height * an[1] * esc
                d.line([(x, top), (x, self.P[1] - (720 if self.pieza == "torso" else 330) * S - 18 * S)], fill=(220, 220, 220, 255),
                       width=max(2, int(4 * S)))
            if self.mov == "pendulo":
                piv = pos[6]
                d.line([piv, (x, y - im.height * an[1])], fill=(235, 235, 235, 255), width=max(3, int(6 * S)))
                d.ellipse([piv[0] - 14 * S, piv[1] - 14 * S, piv[0] + 14 * S, piv[1] + 14 * S], fill=(60, 60, 70, 255))
            if self.deco:
                sh = self.sombras[i]
                pegar(base, sh, x + 16 * S, y + 22 * S, ancla=an, ang=ang, esc=esc, alfa=0.8)
            if i == 0 and perfecto:
                g = _borde(im, 10, (0, 255, 120))
                pegar(base, g, x, y, ancla=an, ang=ang, esc=esc)
            pegar(base, im, x, y, ancla=an, ang=ang, esc=esc, alfa=alfa)

    def eventos_sonido(self):
        ev = [(m, "ding", 1.0) for m in self.momentos()]
        if self.mov in CARRUSEL:
            paso = self.dur / self.vueltas / self.n
            t = self.momentos()[0] - self.t0
            while t > 0:
                t -= paso
            t += paso
            while t < self.dur:
                ev.append((self.t0 + t, "tick", 0.8))
                t += paso
        elif self.mov == "puntero":
            paso = self.dur / self.vueltas / len(self.celdas) * (self.n / self.n)
            t = 0.0
            while t < self.dur:
                ev.append((self.t0 + t, "tick", 0.7))
                t += self.dur / self.vueltas / len(self.celdas) * self.n / self.n
        else:
            dseg = self.dur / self.vueltas / self.n
            t = self.momentos()[0] - self.t0 - dseg / 2
            while t > 0:
                t -= dseg
            while t < self.dur:
                if t >= 0:
                    ev.append((self.t0 + t, "whoosh" if self.mov in ("pendulo", "giro") else "pop", 0.6))
                t += dseg
        return ev


# =========================================================================================== video completo
def validar(spec):
    p = []
    if spec.get("pieza") not in PIEZAS:
        p.append(f"pieza desconocida: {spec.get('pieza')}")
    if spec.get("objetivo") not in OBJETIVOS:
        p.append(f"objetivo desconocido: {spec.get('objetivo')}")
    if spec.get("movimiento") not in MOVIMIENTOS:
        p.append(f"movimiento desconocido: {spec.get('movimiento')}")
    if not p and spec["objetivo"] not in COMPATIBLE[spec["pieza"]]:
        p.append(f"{spec['pieza']} no encaja en {spec['objetivo']}")
    if spec.get("objetivo") == "grilla" and spec.get("movimiento") != "puntero":
        p.append("la grilla solo va con puntero")
    if spec.get("movimiento") == "puntero" and spec.get("objetivo") != "grilla":
        p.append("el puntero solo va con grilla")
    if spec.get("pieza") == "torso" and spec.get("movimiento") in ("rueda", "orbita"):
        p.append("los torsos no entran en una rueda (quedan amontonados): usar cinta, caída o una pieza a la vez")
    if spec.get("objetivo") == "hueco_cara" and spec.get("movimiento") in ("rueda", "orbita"):
        p.append("el hueco de la cara va con cinta, caída o una pieza a la vez")
    for g in spec.get("giros") or []:
        if g not in GIROS:
            p.append(f"giro desconocido: {g}")
    P = spec.get("perillas") or {}
    if not 5.5 <= float(P.get("dur", 7)) <= 12:
        p.append("dur fuera de 5,5-12 s")
    if not 4 <= int(P.get("n_piezas", 6)) <= 8:
        p.append("n_piezas fuera de 4-8")
    if not 1 <= int(P.get("vueltas", 2)) <= 5:
        p.append("vueltas fuera de 1-5")
    if not 0.2 <= float(P.get("t_encaje", 0.5)) <= 0.8:
        p.append("t_encaje fuera de 0,2-0,8")
    return p


def combinacion(spec):
    return (spec.get("pieza"), spec.get("objetivo"), spec.get("movimiento"))


def es_existente(spec):
    return EXISTENTES.get(combinacion(spec))


def textos_gancho(spec, prota):
    g = spec.get("gancho") or {}
    n = nombre(prota)
    arriba = (g.get("texto") or {
        "cuerpo_sin_cabeza": "PAUSE WHEN {n}'S HEAD FITS", "piernas": "STOP WHEN {n} IS COMPLETE", "silueta": "PAUSE ON {n}'S SHADOW",
        "hueco_cara": "FIX {n}'S FACE", "marca": "STOP {n} IN THE CIRCLE", "grilla": "PAUSE ON THE REAL {n}"}[spec["objetivo"]])
    return arriba.replace("{n}", n), g.get("insignia") or random.Random(prota).choice(["99% FAIL", "ONLY 1% CAN", "IMPOSSIBLE?"])


def render(spec, salida, semilla=1, solo_efectos=None):
    """Dibuja el formato y guarda el mp4 (con música propia). Devuelve (ruta, info)."""
    prob = validar(spec)
    if prob:
        raise ValueError("; ".join(prob))
    rng = random.Random(semilla)
    P = spec.get("perillas") or {}
    dur = float(P.get("dur", 7.0))
    giros = spec.get("giros") or []
    fondo_nom = P.get("fondo") or rng.choice(FONDOS_LIMPIOS + ["degrade"])
    tinte = rng.choice(["azul", "rojo", "verde", "violeta"])
    bg = fondo(fondo_nom, tinte)
    escenas = []
    if "doble" in giros:
        dos = rng.sample([c for c in SUPER if c in indice()[0]], 2)
        escenas = [Escena(spec, random.Random(semilla * 7 + k), caja=(0, int(260 + k * 830), W, 830), protagonista=dos[k], dur=dur, deco=False)
                   for k in range(2)]
        for e in escenas[1:]:
            e.t_enc = escenas[0].t_enc
    elif "rondas" in giros:
        r = 3 if dur >= 9 else 2
        dd = dur / r
        protas = sorted([c for c in SUPER if c in indice()[0]], key=lambda c: -PESO_PROTA.get(c, 0) * (0.7 + 0.6 * rng.random()))[:r]
        escenas = [Escena(spec, random.Random(semilla * 11 + k), protagonista=protas[k], velocidad=1 + 0.5 * k, t0=k * dd, dur=dd)
                   for k in range(r)]
    else:
        escenas = [Escena(spec, rng, dur=dur)]
    prota = escenas[0].prota
    arriba, insignia = textos_gancho(spec, prota)
    if "doble" in giros:
        arriba = "PAUSE WHEN BOTH FIT"
    col, colb = rng.choice(COLORES)
    eventos = [(0.0, "boom", 0.7)]
    for e in escenas:
        eventos += e.eventos_sonido()

    def cuadro(t):
        base = bg.copy()
        if "rondas" in giros:
            k = min(len(escenas) - 1, int(t // escenas[0].dur))
            e = escenas[k]
            e.cuadro(base, t - e.t0)
            dd = ImageDraw.Draw(base)
            texto(dd, (W / 2, 1830), f"LEVEL {k + 1}", 70, color=(255, 255, 255), borde=8)
        else:
            for e in escenas:
                e.cuadro(base, t - e.t0)
        d = ImageDraw.Draw(base)
        octogono(d, 112, 150, 78)
        texto(d, (W / 2 + 70, 150), arriba, 92, color=col, borde=11, borde_col=colb, ancho_max=W - 240)
        bw = d.textlength(insignia, font=fuente(52)) + 50
        d.rounded_rectangle([W / 2 - bw / 2, 236, W / 2 + bw / 2, 306], radius=18, fill=(220, 25, 35))
        texto(d, (W / 2, 271), insignia, 52, borde=0)
        if "doble" not in giros and "rondas" not in giros and escenas[0].objetivo not in ("grilla",):
            texto(d, (W / 2, 1855), nombre(prota), 76, color=(255, 255, 255), borde=9)
        return base

    out = Path(salida)
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        mudo = Path(tmp) / "mudo.mp4"
        p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                              "-i", "-", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p", str(mudo)],
                             stdin=subprocess.PIPE)
        try:
            for f in range(int(round(dur * FPS))):
                p.stdin.write(np.asarray(cuadro(f / FPS).convert("RGB"), np.uint8).tobytes())
        finally:
            p.stdin.close()
            p.wait()
        audio = mezclar(dur, eventos, semilla)
        wav = Path(tmp) / "a.wav"
        with wave.open(str(wav), "wb") as w:
            w.setnchannels(1)
            w.setsampwidth(2)
            w.setframerate(SR)
            w.writeframes((np.clip(audio, -1, 1) * 32000).astype(np.int16).tobytes())
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mudo), "-i", str(wav), "-c:v", "copy", "-c:a", "aac", "-b:a", "160k",
                        "-shortest", str(out)], check=True)
        if solo_efectos:                                     # como los otros formatos: una copia sin música (para música de TikTok/YouTube)
            n = int(dur * SR)
            fx = np.zeros(n, np.float32)
            for t, ef, vol in eventos:
                s_ = efecto(ef) * vol
                a = int(t * SR)
                if 0 <= a < n:
                    b = min(n, a + len(s_))
                    fx[a:b] += s_[: b - a]
            wav2 = Path(tmp) / "fx.wav"
            with wave.open(str(wav2), "wb") as w:
                w.setnchannels(1)
                w.setsampwidth(2)
                w.setframerate(SR)
                w.writeframes((np.clip(np.tanh(fx * 1.2) * 0.85, -1, 1) * 32000).astype(np.int16).tobytes())
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(mudo), "-i", str(wav2), "-c:v", "copy", "-c:a", "aac", "-b:a",
                            "160k", "-shortest", str(solo_efectos)], check=True)
    info = dict(protagonista=prota, nombres=[nombre(c) for c in escenas[0].claves], momentos=[round(m, 2) for e in escenas for m in e.momentos()],
                texto=arriba, insignia=insignia)
    return out, info


if __name__ == "__main__":
    spec = json.loads(Path(sys.argv[1]).read_text())
    print(json.dumps(render(spec, sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1)[1], ensure_ascii=False))
