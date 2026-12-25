#!/usr/bin/env python3
"""
KIT DE MECÁNICAS (15/12). Lo único que puede usar una mecánica escrita por el constructor: piezas reales del canal (caras, cuerpos,
torsos, fondos revisados), dibujo, sonido propio y la grabación del video. Así una mecánica nueva sale con la misma calidad y las
mismas reglas que las hechas a mano, y no toca archivos, red ni secretos.

Una mecánica (produccion/mecanicas/<id>.py) define:
  NOMBRE   = "ON-SCREEN NAME"                         nombre del formato
  PERILLAS = {"dur": [6.0, 9.0], ...}                 perillas numéricas con su rango (dur obligatoria, entre 4 y 15 s)
  TITULOS  = ["... {n} ...", ...]                     3-5 plantillas en inglés ({n} protagonista, {a} y {b} otros cracks)
  def guion(rng):   -> dict con "nombre" (protagonista), "otros" (lista de nombres), "dur" y lo que la mecánica necesite
  def render(g, carpeta):  dibuja el video con kit.grabar(g, carpeta, dur, cuadro, eventos)

API (todo en 1080x1920, 30 cuadros por segundo):
  W, H, FPS
  estrellas(rng, n, leyendas=False)        -> [(clave, nombre)] superestrellas al azar (la primera va en el primer cuadro)
  cabeza(clave, alto=300)                  -> imagen RGBA de la cabeza recortada (cara + pelo, borde blanco)
  cara_redonda(clave, d=260)               -> imagen RGBA de la cara en un círculo de diámetro d
  cuerpos(rng, n=1)                        -> [(cuerpo, clave, nombre)] cuerpos de superestrellas SIN cabeza disponibles
  cuerpo_sin_cabeza(cuerpo, alto=900)      -> (imagen RGBA, x_del_cuello) cuerpo hasta el mentón
  torso(clave)                             -> imagen RGBA de un torso recortado de esa estrella (o None)
  fondo(rng=None)                          -> imagen RGBA 1080x1920 (estadio revisado, sin marcas de agua)
  fondo_color(c1, c2)                      -> degradé vertical RGBA
  pelota(d=120, ang=0.0, skin="clasica")   -> imagen RGBA de una pelota de diámetro d (skins: clasica, dorada, champions, neon, mundial)
  texto(draw, (x, y), s, tam, color=(255,255,255), borde=10, borde_col=(20,20,30))   texto centrado con borde (fuente del canal)
  pegar(fondo, img, x, y, ang=0, escala=1.0)  pega img centrada en (x, y), rotada ang grados
  suave(u)                                 -> curva 0..1 sin tirones
  grabar(g, carpeta, dur, cuadro, eventos=())  cuadro(t) devuelve la imagen del instante t (s); eventos = [(t, sonido, volumen)]
                                           con sonido en: golpe, ding, boom, whoosh, silbato, pluck, tribuna. Pone música propia.
"""
import math
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
W, H, FPS = 1080, 1920, 30
SONIDOS = ("golpe", "ding", "boom", "whoosh", "silbato", "pluck", "tribuna")


def _fab():
    import sys
    if str(ROOT) not in sys.path:
        sys.path.insert(0, str(ROOT))
    import fabrica
    return fabrica


def estrellas(rng, n, leyendas=False):
    F = _fab()
    sup = [c for c in F.SUPERESTRELLAS if c in F.FOTOS]; rng.shuffle(sup)
    resto = sup[1:] + ([c for c in F.LEYENDAS if c in F.FOTOS] if leyendas else [])
    rng.shuffle(resto)
    elegidas = [sup[0]] + resto[: max(0, n - 1)]
    return [(c, F.nombre_de(c)) for c in elegidas]


@lru_cache(maxsize=64)
def cabeza(clave, alto=300):
    from PIL import Image
    import render_cabezas as RC
    im, _ = RC.cabeza(clave)
    s = alto / im.height
    return im.resize((max(1, int(im.width * s)), int(alto)), Image.LANCZOS)


@lru_cache(maxsize=64)
def cara_redonda(clave, d=260):
    import render_plinko as P
    return P.cara(clave, int(d))


def cuerpos(rng, n=1):
    F = _fab()
    op = list(F.CUERPOS_FIT.items()); rng.shuffle(op)
    return [(cu, cl, F.nombre_de(cl)) for cu, cl in op[:n]]


def cuerpo_sin_cabeza(cuerpo, alto=900):
    import render_cabezas as RC
    return RC.cuerpo_sin_cabeza(cuerpo, int(alto))


def torso(clave):
    from PIL import Image
    p = sorted((ROOT / "assets" / "recortes" / "torsos").glob(f"{clave}_*.png"))
    return Image.open(p[0]).convert("RGBA") if p else None


def fondo(rng=None):
    import render_rueda as R
    op = sorted(R.ESTADIOS_REVISADOS)
    nom = rng.choice(op) + rng.choice(["", "~espejo"]) if rng else op[0]
    return R.fondo(nom).copy()


def fondo_color(c1, c2):
    from PIL import Image
    import numpy as np
    k = np.linspace(0, 1, H)[:, None, None]
    a = (np.array(c1, np.float32)[None, None, :3] * (1 - k) + np.array(c2, np.float32)[None, None, :3] * k)
    a = np.repeat(a, W, axis=1).astype(np.uint8)
    return Image.fromarray(a, "RGB").convert("RGBA")


@lru_cache(maxsize=32)
def _pelota_base(d, skin):
    from PIL import Image
    import numpy as np
    import motor as M
    import cairocffi as cairo
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, d + 8, d + 8)

    class L0(M.Lienzo):
        def __init__(self):
            self.s = s; self.c = cairo.Context(s); self.c.set_antialias(cairo.ANTIALIAS_BEST)
    L = L0()
    M.pelota(L, (d + 8) / 2, (d + 8) / 2, d / 2 - 2, 0.0, skin if skin in M.SKINS else "clasica")
    buf = np.ndarray((d + 8, d + 8, 4), np.uint8, s.get_data()).copy()
    rgba = buf[:, :, [2, 1, 0, 3]].astype(np.float32)
    al = np.maximum(rgba[:, :, 3:4], 1) / 255.0
    rgba[:, :, :3] = np.clip(rgba[:, :, :3] / al, 0, 255)
    return Image.fromarray(rgba.astype(np.uint8), "RGBA")


def pelota(d=120, ang=0.0, skin="clasica"):
    from PIL import Image
    im = _pelota_base(int(d), skin)
    return im.rotate(-ang, resample=Image.BICUBIC) if ang else im


def sin_emojis(s):
    """25/12: la fuente de los carteles no tiene emojis y salían cuadraditos (⊠) en ASSIST THE GOAL, POP CHAIR, GLOW UP y CANDY."""
    import re
    s = re.sub("[\U0001F000-\U0001FFFF\u2600-\u27BF\u2B00-\u2BFF\uFE0F\u200D]", "", str(s))
    return re.sub(r"\s{2,}", " ", s).strip()


def texto(draw, xy, s, tam, color=(255, 255, 255), borde=10, borde_col=(20, 20, 30)):
    import render_plinko as P
    P.texto(draw, xy, sin_emojis(s), int(tam), tuple(color), int(borde), tuple(borde_col))


def pegar(base, img, x, y, ang=0, escala=1.0):
    from PIL import Image
    if escala != 1.0:
        img = img.resize((max(1, int(img.width * escala)), max(1, int(img.height * escala))), Image.LANCZOS)
    if ang:
        img = img.rotate(ang, expand=True, resample=Image.BICUBIC)
    base.alpha_composite(img.convert("RGBA"), (int(x - img.width / 2), int(y - img.height / 2))) if (
        -img.width < x < W + img.width and -img.height < y < H + img.height) else None
    return base


def suave(u):
    u = min(max(u, 0.0), 1.0)
    return u * u * (3 - 2 * u)


def _sonido(nombre):
    import motor as M
    return {"golpe": lambda: M.golpe(0.12), "ding": lambda: M.ding(0.7), "boom": lambda: M.boom(0.8), "whoosh": lambda: M.whoosh(0.4),
            "silbato": lambda: M.silbato(0.45), "pluck": lambda: M.pluck(523.3, 0.25), "tribuna": lambda: M.tribuna(1.6)}[nombre]()


def grabar(g, carpeta, dur, cuadro, eventos=()):
    """Graba carpeta/short.mp4 (con música) y carpeta/short_solo_efectos.mp4. cuadro(t) -> imagen PIL de 1080x1920."""
    import subprocess
    import numpy as np
    import motor as M
    import render_plinko as P
    dur = float(dur)
    if not 3.0 <= dur <= 30.0:
        raise ValueError(f"duración fuera de rango: {dur}")
    out = Path(carpeta); out.mkdir(parents=True, exist_ok=True)
    mudo = out / "mudo.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", str(mudo)],
                         stdin=subprocess.PIPE)
    try:
        for f in range(int(round(dur * FPS))):
            im = cuadro(f / FPS)
            if im is None or im.size != (W, H):
                raise ValueError(f"el cuadro {f} no mide {W}x{H}")
            p.stdin.write(np.asarray(im.convert("RGB"), np.uint8).tobytes())
    finally:
        p.stdin.close(); p.wait()
    sr = M.SR; n = int(dur * sr); fx = np.zeros(n, np.float32)
    for t, nombre, vol in list(eventos)[:400]:
        if nombre not in SONIDOS or not 0 <= float(t) < dur:
            continue
        s = _sonido(nombre); a = int(float(t) * sr); b = min(n, a + len(s))
        fx[a:b] += s[: b - a] * max(0.0, min(1.5, float(vol)))
    mu = P.musica(dict(g, musica="propia"), dur)[:n]
    if len(mu) < n:
        mu = np.pad(mu, (0, n - len(mu)))
    M.mezclar(out, mudo, {"short.mp4": np.tanh((mu * 0.75 + fx) * 1.1) * 0.9, "short_solo_efectos.mp4": np.tanh(fx * 1.1) * 0.85})
    return out / "short.mp4"
