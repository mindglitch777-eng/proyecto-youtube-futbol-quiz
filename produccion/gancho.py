#!/usr/bin/env python3
"""
GANCHO + APUESTA + CTA (guía de la IA de YouTube para subir "visto vs. descartado" del 51% a +65%):
- 0 a 1,5 s: texto grande, centrado, 4-6 palabras, amarillo con borde negro sobre fondo oscuro (el reto ya está en marcha).
- Durante el reto: la "apuesta" (condición que compromete: "STOP AT 100% OR LOSE", "ONLY 3 TRIES").
- Último 1,2 s: CTA corto ("COMMENT YOUR NUMBER · FOLLOW FOR PART 2"), sin pantalla fija ni silencio: el loop sigue.
- Silbato de árbitro en el segundo 0 (estímulo agudo que frena el scroll).
Cada formato tiene sus propios textos (no todos iguales).
"""
import math
import os
import random
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
FUENTE = ROOT / "assets" / "fuentes" / "ArchivoBlack-Regular.ttf"
T_GANCHO, T_CTA = 1.5, 1.2

TEXTOS = {
    "stop": dict(gancho=["STOP AT 100%", "ONLY 1% CAN", "STOP IT AT 100%"],
                 apuesta=["99% IMPOSSIBLE", "IMPOSSIBLE LEVEL", "NOBODY STOPS IT AT 100%"],
                 dificil=["IMPOSSIBLE LEVEL: 3 TRIES", "HARD MODE: ONLY 3 TRIES"],
                 cta=["HOW MANY TRIES? COMMENT 👇 · FOLLOW FOR PART 2"]),
    "rueda": dict(gancho=["STOP ON {n}", "FIND {n}'S BODY", "STOP ON {n}'S BODY"],
                  apuesta=["99% IMPOSSIBLE", "IMPOSSIBLE LEVEL", "ONLY 1% GET IT"],
                  cta=["HOW MANY TRIES? COMMENT 👇 · FOLLOW FOR PART 2"]),
    "escape": dict(gancho=["FREE YOUR GOAT", "WHO ESCAPES?"], apuesta=["TINY KEYHOLE · 1% CAN"], cta=["HOW MANY TRIES? WHO ESCAPED?"]),
    "favorito": dict(gancho=["STOP ON YOUR FAVORITE", "PAUSE ON YOUR GOAT", "STOP THE BALL ON YOUR IDOL"],
                     apuesta=["IT GETS FASTER...", "ONLY REAL FANS GET HIM", "BE QUICK!"],
                     cta=["COMMENT WHO YOU GOT · FOLLOW FOR PART 2"]),
    "piernas": dict(gancho=["FIND {n}'S REAL LEGS", "STOP ON {n}'S LEGS", "GIVE {n} HIS LEGS BACK"],
                    apuesta=["99% IMPOSSIBLE", "ONLY 1% GET IT", "6 LEGS · ONLY 1 FITS"],
                    cta=["HOW MANY TRIES? COMMENT 👇 · FOLLOW FOR PART 2"]),
    "eras": dict(gancho=["STOP ON {n}"], apuesta=["ONLY 1% CAN"], cta=["HOW MANY TRIES?"]),
    "split": dict(gancho=["STOP WHEN THE FACES MATCH"], apuesta=["ONLY ONCE PER LOOP"], cta=["HOW MANY TRIES?"]),
    "anillos": dict(gancho=["FIX {n}'S FACE", "STOP WHEN IT'S FIXED"], apuesta=["ONLY 1% STOP IT", "PERFECT FACE = WIN"],
                    cta=["HOW MANY TRIES? COMMENT NOW"]),
    "cano": dict(gancho=["STOP THE NUTMEG", "NUTMEG {n}"], apuesta=["ONLY 1% STOP IT", "BETWEEN THE LEGS = WIN"],
                 cta=["HOW MANY TRIES? COMMENT NOW"]),
    "vs": dict(gancho=["STOP ON YOUR GOAT", "WHO WINS? STOP IT", "PICK YOUR GOAT"],
               apuesta=["STOP IN THE GOLD ZONE", "ONLY 1% STOP IT IN TIME", "GOLD ZONE = HE WINS"],
               cta=["WHO DID YOU PICK? COMMENT NOW"]),
    "cinta": dict(gancho=["STOP ON {n}'S BODY", "FIND {n}'S BODY", "STOP THE BELT ON {n}"],
                  apuesta=["99% IMPOSSIBLE", "ONLY 1% GET IT", "6 STARS · ONLY 1 FITS"],
                  cta=["HOW MANY TRIES? COMMENT 👇 · FOLLOW FOR PART 2"]),
    "slot": dict(gancho=["FIT {n}'S HEAD", "HIT THE {n} JACKPOT", "STOP ON {n}'S HEAD"],
                 apuesta=["99.9% IMPOSSIBLE", "ONLY 1% HIT THE JACKPOT", "6 STARS · ONLY 1 FITS"],
                 cta=["HOW MANY TRIES? COMMENT 👇 · FOLLOW FOR PART 2"]),
    "find": dict(gancho=["FIND THE REAL {n}", "ONLY 1% FIND THEM ALL"], apuesta=["3 ROUNDS · NO MISTAKES"],
                 cta=["COMMENT YOUR NUMBERS · FOLLOW FOR PART 2"]),
    "plinko": dict(gancho=["PICK YOUR PLAYER NOW", "WHO LANDS ON 99?"], apuesta=["WRONG PICK = YOU LOSE"],
                   cta=["COMMENT YOUR PICK · FOLLOW FOR PART 2"]),
    "cabeza": dict(gancho=["CATCH {n}'S REAL HEAD", "WHICH HEAD IS {n}?"], apuesta=["GUESS BEFORE IT LANDS"],
                   cta=["COMMENT 1, 2 OR 3 · FOLLOW FOR PART 2"]),
    "dress": dict(gancho=["PAUSE WHEN IT FITS", "STOP IT ON THE FACE"], apuesta=["4 TRIES · NO MISTAKES"],
                  cta=["COMMENT HOW MANY · FOLLOW FOR PART 2"]),
    "fitall": dict(gancho=["CAN ANYONE SOLVE THIS?", "FIND {n}'S REAL HEAD", "FIT {n}'S REAL HEAD"],
                   apuesta=["8 HEADS · ONLY 1 IS REAL", "99% PICK THE WRONG HEAD", "IMPOSSIBLE LEVEL"],
                   cta=["HOW MANY TRIES? COMMENT 👇 · FOLLOW FOR PART 2"]),
    "torre": dict(gancho=["GUESS THE FLAG FIRST", "WHOSE FLAG IS THIS?"], apuesta=["GUESS BEFORE THE COLORS"],
                  cta=["COMMENT YOUR GUESS · FOLLOW FOR PART 2"]),
}
FIJADO = {"stop": "How many tries did it take you? 😤 I read them all 👇",
          "rueda": "What number did you stop it on? 👀 I read them all 👇",
          "favorito": "Who did you stop on? 👀 Be honest, was it your favorite? I read them all 👇",
          "piernas": "What number were his REAL legs? 🦵 Be honest 👀 I read them all 👇",
          "eras": "Which year is your favorite version of him? And how many tries did it take? 👇",
          "split": "How many tries until all the faces matched? 🧩 Be honest 👀",
          "anillos": "How many tries to fix his face? 😵 Be honest, I read them all 👇",
          "cano": "How many tries to nutmeg him? 😤 Be honest, I read them all 👇",
          "vs": "Who did you make win? 👑 And how many tries did it take? I read them all 👇",
          "cinta": "What number did you stop the belt on? 👀 I read them all 👇",
          "slot": "Did you hit the JACKPOT? 🎰 What number? I read them all 👇",
          "find": "How many did you get right? Be honest 👀 I read them all 👇",
          "plinko": "Who did you pick? 👀 I read them all 👇",
          "cabeza": "Did you get it before it landed? 👀 I read them all 👇",
          "dress": "How many did you stop on time? 😂 I read them all 👇",
          "fitall": "Which number was the REAL head? 👀 Be honest, how many tries? I read them all 👇",
          "torre": "Did you guess it before the colors? 👀 I read them all 👇",
          "siuu": "What number did you stop on? Be honest 😤 I read them all 👇",
          "penal": "Did you hit the top corner? ⚽ How many tries? I read them all 👇",
          "balon": "Did you give him the Ballon d'Or? 🏆 How many tries? I read them all 👇",
          "cabezas": "What number did you stop on? 💀 I read them all 👇",
          "pared": "Who did you pick BEFORE the fall? Be honest 👀 I read them all 👇",
          "circulo": "Who's your GOAT? 🐐 I read them all 👇",
          "trayectoria": "Did you guess him before 3 seconds? Be honest 👀 I read them all 👇",
          "tridente": "What was your total? Did you go bankrupt? 💸 I read them all 👇"}


# 15/11 (IA de YouTube Studio): lo que más comenta nuestro público es EN QUÉ INTENTO LO LOGRÓ ("first try", "8 tries but I did it").
FIJADO_INTENTO = "How many tries did it take you? 🛑 If it was the 1st, drop a 🔥"
FIJADO["escape"] = "Who did you free, and on which try? 🔑 First try = drop a 🔥"
for _k in ("rueda", "piernas", "cinta", "cabezas", "slot", "fitall", "balon", "siuu", "penal"):
    FIJADO[_k] = FIJADO_INTENTO


def elegir(tipo, semilla, nombre="", dificil=False):
    """Textos del video (dict gancho/apuesta/cta), estables por semilla."""
    r = random.Random(semilla); T = TEXTOS[tipo]
    ap = T.get("dificil") if dificil and T.get("dificil") else T["apuesta"]
    f = lambda xs: r.choice(xs).format(n=nombre.upper())
    return dict(gancho=f(T["gancho"]), apuesta=f(ap), cta=f(T["cta"]))


@lru_cache(maxsize=16)
def _fuente(tam):
    return ImageFont.truetype(str(FUENTE), tam)


def sin_emojis(txt):
    """16/11: la fuente de los carteles no tiene emojis (el 👇 del CTA salía como un cuadradito vacío en todos los formatos)."""
    limpio = "".join(ch for ch in txt if ord(ch) < 0x2190 or ch in "·")
    return " ".join(limpio.split())


def cartel(im, txt, cy, ancho_max=1000, tam=88, pop=1.0, fondo=(10, 10, 16, 215), color=(255, 230, 40)):
    txt = sin_emojis(txt)
    d = ImageDraw.Draw(im, "RGBA")
    tam = int(tam * pop)
    while tam > 30 and _fuente(tam).getlength(txt) > ancho_max:
        tam -= 2
    f = _fuente(tam); w = f.getlength(txt); h = tam * 1.2
    cx = im.width / 2
    d.rounded_rectangle([cx - w / 2 - 26, cy - h / 2 - 10, cx + w / 2 + 26, cy + h / 2 + 10], int(h / 2.6), fill=fondo)
    d.text((cx, cy), txt, font=f, fill=color, anchor="mm", stroke_width=max(3, tam // 14), stroke_fill=(0, 0, 0))
    return im


@lru_cache(maxsize=8)
def icono_stop(r):
    """Cartel de tránsito STOP (octógono rojo con borde blanco): se entiende sin leer."""
    from PIL import Image
    im = Image.new("RGBA", (2 * r + 8, 2 * r + 8), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    c = r + 4
    pts = lambda rr: [(c + rr * math.cos(math.radians(22.5 + 45 * k)), c + rr * math.sin(math.radians(22.5 + 45 * k))) for k in range(8)]
    d.polygon(pts(r + 3), fill=(0, 0, 0)); d.polygon(pts(r), fill=(255, 255, 255)); d.polygon(pts(r * 0.86), fill=(225, 20, 30))
    f = _fuente(int(r * 0.62)); d.text((c, c), "STOP", font=f, fill=(255, 255, 255), anchor="mm")
    return im


def cartel_gancho(im, txt, cy, pop=1.0):
    """Gancho GRANDE (pedido: que se entienda en el menor tiempo posible): franja oscura de lado a lado,
    cartel STOP rojo a la izquierda y 3-4 palabras enormes en amarillo con borde negro grueso, latiendo."""
    from PIL import Image
    txt = sin_emojis(txt)
    W = im.width; alto = 230
    base = im if im.mode == "RGBA" else im.convert("RGBA")
    banda = Image.new("RGBA", (W, alto), (8, 8, 12, 225))
    ImageDraw.Draw(banda).rectangle([0, 0, W, 7], fill=(255, 220, 0)); ImageDraw.Draw(banda).rectangle([0, alto - 8, W, alto], fill=(255, 220, 0))
    base.alpha_composite(banda, (0, int(cy - alto / 2)))
    ic = icono_stop(int(88 * pop)); base.alpha_composite(ic, (34, int(cy - ic.height / 2)))
    d = ImageDraw.Draw(base)
    x0 = 34 + ic.width + 22; ancho = W - x0 - 30
    palabras = txt.split(); lineas = [txt]
    tam = int(132 * pop)
    while tam > 70 and _fuente(tam).getlength(txt) > ancho:
        tam -= 3
    if _fuente(tam).getlength(txt) > ancho and len(palabras) > 1:            # no entra: dos renglones grandes
        m = (len(palabras) + 1) // 2; lineas = [" ".join(palabras[:m]), " ".join(palabras[m:])]
        tam = int(96 * pop)
        while tam > 50 and max(_fuente(tam).getlength(l) for l in lineas) > ancho:
            tam -= 3
    f = _fuente(tam); xc = x0 + ancho / 2
    for i, l in enumerate(lineas):
        y = cy + (i - (len(lineas) - 1) / 2) * tam * 1.02
        d.text((xc, y), l, font=f, fill=(255, 225, 0), anchor="mm", stroke_width=max(6, tam // 11), stroke_fill=(0, 0, 0))
    if base is not im:
        im.paste(base.convert(im.mode))
    return im


def capa(im, t, dur, tx, cy, ancho_max=1000, tam=88, sin_fin=False, grande=True):
    if os.environ.get("ESTILO_B") == "1" and os.environ.get("RITMO_V2") == "1":
        return im                                                              # 30/11 prueba A/B: B = sin texto en pantalla
    if os.environ.get("TEXTO_FIJO"):                                           # 29/11 ritmo v2 (IA de YouTube): UNA línea fija los 6 s
        return capa_fija(im, os.environ["TEXTO_FIJO"], cy, ancho_max)
    if os.environ.get("GANCHO_LIMPIO") == "1":                                 # 22/11 prueba A/B "versión limpia" (CEO + IA de YouTube)
        return capa_limpia(im, t, tx, cy, ancho_max)
    return _capa(im, t, dur, tx, cy, ancho_max, tam, sin_fin, grande)


def capa_fija(im, txt, cy, ancho_max=1000):
    """29/11 (IA de YouTube): texto fijo todo el video en 2 líneas cortas, blanco con borde negro, en la zona segura (Y 230-420,
    margen 90 px), sin caja amarilla que le robe espacio al jugador; sin CTA ni cartel final."""
    capa_ = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(capa_)
    lineas = [x.strip() for x in sin_emojis(txt).split("·")][:2]
    for i, l in enumerate(lineas):
        tam = 70
        while tam > 34 and _fuente(tam).getlength(l) > 900:
            tam -= 2
        y = 285 + i * 95
        d.text((im.size[0] / 2, y), l, font=_fuente(tam), fill=(255, 255, 255), anchor="mm", stroke_width=6, stroke_fill=(0, 0, 0))
    if im.mode == "RGBA":
        im.alpha_composite(capa_); return im
    base = im.convert("RGBA"); base.alpha_composite(capa_); im.paste(base.convert(im.mode)); return im


def capa_limpia(im, t, tx, cy, ancho_max=1000):
    """VERSIÓN LIMPIA: el juego se ve entero desde el cuadro 0. Solo el gancho, chico, el primer segundo (se apaga 1,0-1,3 s);
    sin apuesta ni CTA ni cartel final: el video vuelve a empezar sin corte (desde el 16/11 cada repetición cuenta como vista)."""
    if t >= 1.3:
        return im
    a = 1.0 if t < 1.0 else 1 - (t - 1.0) / 0.3
    if a <= 0:
        return im
    capa_ = Image.new("RGBA", im.size, (0, 0, 0, 0))
    cartel(capa_, tx["gancho"], cy, min(ancho_max, 860), 64, 1.0)
    if a < 1:
        capa_.putalpha(capa_.split()[3].point(lambda v: int(v * a)))
    if im.mode == "RGBA":
        im.alpha_composite(capa_); return im
    base = im.convert("RGBA"); base.alpha_composite(capa_); im.paste(base.convert(im.mode)); return im


def _capa(im, t, dur, tx, cy, ancho_max=1000, tam=88, sin_fin=False, grande=True):
    """Dibuja el texto que toca en el segundo t: gancho (0-1,5 s), apuesta (medio) o CTA (último 1,2 s).
    sin_fin=True (loops cortos): gancho → apuesta → CTA en el medio → el gancho vuelve 0,9 s antes de la costura,
    así el final no se nota (los datos de Studio mostraban la caída justo cuando "terminaba" el reto)."""
    if sin_fin:
        cortes = [(0.0, "gancho"), (T_GANCHO, "apuesta"), (dur * 0.5, "cta"), (dur - 0.9, "gancho")]
        t0, k = [c for c in cortes if t >= c[0]][-1]
        txt = tx[k]
        if k == "gancho" and t0 > 0:
            t0 = -1.0                                                          # sin golpe: sigue igual del otro lado de la costura
    elif t < T_GANCHO:
        txt, t0 = tx["gancho"], 0.0
    elif t >= dur - T_CTA:
        txt, t0 = tx["cta"], dur - T_CTA
    else:
        txt, t0 = tx["apuesta"], T_GANCHO
    e = t - t0
    pop = 1.0 + 0.18 * math.exp(-e * 14) * (e > 0.0) * (t0 > 0)            # el golpe solo en los cambios del medio                    # golpe chiquito al cambiar de texto
    if txt == tx["gancho"] and grande:
        return cartel_gancho(im, txt, cy, 1.0 + 0.045 * math.sin(t * 2 * math.pi * 2.2))   # late a 2,2 Hz
    col = (255, 255, 255) if txt == tx["cta"] else (255, 230, 40)
    return cartel(im, txt, cy, ancho_max, max(tam, 92), pop, color=col)


def silbato(sr, dur=0.42):
    """Pitazo de árbitro (dos tonos con trino), corto y agudo."""
    t = np.arange(int(dur * sr)) / sr
    trino = 1 + 0.035 * np.sign(np.sin(2 * np.pi * 26 * t))
    s = np.sin(2 * np.pi * 2900 * np.cumsum(trino) / sr) * 0.6 + np.sin(2 * np.pi * 3400 * np.cumsum(trino) / sr) * 0.3
    s += np.random.default_rng(1).standard_normal(len(t)) * 0.05
    env = np.minimum(1, t / 0.012) * np.minimum(1, (dur - t) / 0.06)
    return (s * env * 0.45).astype(np.float32)


def textos_de(g, tipo, nombre="", con_gancho=True):
    """Textos del guion (si los trae) o elegidos por formato. Si el formato ya tiene su título-gancho arriba,
    el cartel arranca directo con la apuesta (no repite el título)."""
    tx = g.get("textos") or elegir(tipo, g["id"], nombre, dificil=g.get("nivel_dificil", False))
    if not con_gancho:
        tx = dict(tx, gancho=tx["apuesta"])
    return tx


def con_pito(x, sr=None):
    """Suma el pitazo en el segundo 0 a una pista (array) o a todas las de un dict {archivo: array}."""
    import motor as M
    sr = sr or M.SR
    if isinstance(x, dict):
        return {k: con_pito(v, sr) for k, v in x.items()}
    p = silbato(sr); a = np.array(x, np.float32, copy=True)
    if a.ndim == 1:
        a[:len(p)] = np.tanh(a[:len(p)] + p)
    else:
        a[:len(p)] = np.tanh(a[:len(p)] + p[:, None])
    return a
