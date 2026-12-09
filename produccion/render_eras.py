#!/usr/bin/env python3
"""
ERAS WHEEL (03/12 · encargo del CEO, mecánica 2 de reports/gerente/brief_mecanicas_nuevas.md; referencia: collage de Ronaldinho, 12,5 M).
Una rueda con el MISMO crack en 8 épocas (caras con su año: Messi 2005, 2007, 2013, 2015...). Gira alrededor del año que
pide el título, escrito grande en el centro. Hay que parar cuando ESA cara queda en la casilla de arriba (marco objetivo).
Fotos con fecha de Wikimedia Commons (assets/fotos_epoca), elegidas A OJO (la verificación automática de poses_epoca.csv
confundía personas: ver fabrica.ERAS). REGLAS V2: 6 s, loop sin costura (3 vueltas enteras), cuadro 0 lejos del acierto
(ritmo.tau), sin aviso del acierto (solo el ding), marco rojo→verde solo en la variante A, nada debajo de Y=1450.

Uso: python3 produccion/render_eras.py guion.json
guion: {"id", "nombre": "Messi", "fotos": [[2005, "lionel_messi_2005_0"], ...x8], "objetivo": 2015, "dur": 6.0, "vueltas": 3,
        "sentido": 1, "tol": 8.0, "musica", "fondo"}
"""
import json
import math
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw

import gancho as G
import motor as M
import render_plinko as P
import render_rueda as R
import ritmo as RT

ROOT = Path(__file__).resolve().parent
W, H, FPS = 1080, 1920, 30
CX, CY = 540, 930                     # centro de la rueda (zona segura Y 460-1420)
RADIO = 340
D = 270                               # diámetro de cada cara (03/12 Gerente: un poco más grandes, ≈27 % del ancho)
ARRIBA = -90.0                        # la casilla objetivo: arriba de la rueda


@lru_cache(maxsize=32)
def cara(foto):
    im = Image.open(ROOT / "assets" / "fotos_epoca" / f"{foto}.jpg").convert("RGB")
    bgr = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    R._det.setInputSize((bgr.shape[1], bgr.shape[0])); _, fc = R._det.detect(bgr)
    x, y, fw, fh = max(fc, key=lambda c: c[2] * c[3])[:4]
    cx, cy, s = x + fw / 2, y + fh * 0.45, fh * 1.85
    s = min(s, im.width, im.height)                                           # el recorte nunca se sale de la foto (sin franjas negras)
    x0 = min(max(0, cx - s / 2), im.width - s); y0 = min(max(0, cy - s / 2), im.height - s)
    crop = im.crop((int(x0), int(y0), int(x0 + s), int(y0 + s))).resize((D, D), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (D * 3, D * 3), 0); ImageDraw.Draw(m).ellipse((0, 0, D * 3 - 1, D * 3 - 1), fill=255)
    crop.putalpha(m.resize((D, D), Image.LANCZOS))
    out = Image.new("RGBA", (D + 16, D + 16), (0, 0, 0, 0))
    ImageDraw.Draw(out).ellipse((0, 0, D + 15, D + 15), fill=(255, 255, 255, 255))      # borde blanco (se despega del fondo)
    out.alpha_composite(crop, (8, 8))
    return out


def angulo(g, k, t):
    """Ángulo de la cara k en el tiempo t del ciclo. La objetivo pasa por ARRIBA en t_match (y cada dur/vueltas)."""
    n = len(g["fotos"]); paso = 360 / n
    j = [a for a, _ in g["fotos"]].index(g["objetivo"])
    vel = g.get("sentido", 1) * 360.0 * g["vueltas"] / g["dur"]
    return ARRIBA + (k - j) * paso + vel * (t - g["t_match"])


def acierto(g, t):
    j = [a for a, _ in g["fotos"]].index(g["objetivo"])
    d = (angulo(g, j, t) - ARRIBA) % 360
    return min(d, 360 - d) <= g.get("tol", 8.0)


def eventos(g):
    return [(g["t_match"] + k * g["dur"] / g["vueltas"]) % g["dur"] for k in range(g["vueltas"])]


def cuadro(g, A, t):
    im = A["fondo"].copy()
    d = ImageDraw.Draw(im, "RGBA")
    d.ellipse([CX - RADIO - D / 2 - 16, CY - RADIO - D / 2 - 16, CX + RADIO + D / 2 + 16, CY + RADIO + D / 2 + 16], fill=(10, 10, 16, 120))
    P.texto(d, (CX, CY - 40), str(g["objetivo"]), 150, (255, 230, 40), 14)           # el año que hay que parar, grande en el centro
    P.texto(d, (CX, CY + 70), g["nombre"].upper(), 64, (255, 255, 255), 9)
    pos = []
    for k, (anio, foto) in enumerate(g["fotos"]):
        a = math.radians(angulo(g, k, t))
        x, y = CX + RADIO * math.cos(a), CY + RADIO * math.sin(a)
        c = A["caras"][k]
        im.alpha_composite(c, (int(x - c.width / 2), int(y - c.height / 2)))
        pos.append((anio, x, y))
    d = ImageDraw.Draw(im, "RGBA")
    for anio, x, y in pos:                                                    # los años encima de todas las caras (nunca tapados)
        d.rounded_rectangle([x - 62, y + D / 2 - 34, x + 62, y + D / 2 + 14], 16, fill=(10, 10, 16, 230))
        P.texto(d, (x, y + D / 2 - 10), str(anio), 40, (255, 255, 255), 5)
    s = D / 2 + 22
    RT.marco(im, (CX - s, CY - RADIO - s, CX + s, CY - RADIO + s + 30), acierto(g, t))   # la casilla de arriba (B: sin marco)
    im = G.capa(im, t, g["dur"], A["textos"], 300, sin_fin=True) or im
    return im.convert("RGB")


def audio(g, aciertos, pasos, dur):
    sr = M.SR; n = int(dur * sr); fx = np.zeros(n, np.float32)

    def add(t0, sig, v=1.0):
        a = int(t0 * sr) % n; b = min(n, a + len(sig)); fx[a:b] += sig[: b - a] * v
    for te in pasos:                                                          # clic por cada cara que pasa por la casilla
        add(te, M.golpe(0.04), 0.25)
    for te in aciertos:                                                       # ding SOLO con la cara del año pedido
        add(te, M.ding(0.6), 0.7); add(te, M.boom(0.5), 0.35)
    add(0, G.silbato(sr), 1.0)
    mu = P.musica(g, dur)
    return np.tanh((mu * 0.75 + fx) * 1.1) * 0.9, np.tanh(fx * 1.1) * 0.85


def armar(g):
    return dict(fondo=R.fondo(g.get("fondo", "estadio_0")).copy(), caras=[cara(f) for _, f in g["fotos"]])


def main(guion):
    g = json.loads(Path(guion).read_text())
    out = ROOT / "salida" / g["id"]; out.mkdir(parents=True, exist_ok=True)
    A = armar(g); dur = g["dur"]
    A["textos"] = g.get("textos") or G.elegir("eras", g["id"], g.get("nombre", ""))
    ev = eventos(g)
    n = len(g["fotos"]); pasos = [(g["t_match"] + k * dur / (g["vueltas"] * n)) % dur for k in range(g["vueltas"] * n)]
    mudo = out / "mudo.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", str(mudo)], stdin=subprocess.PIPE)
    for f in range(int(round(dur * FPS))):
        p.stdin.write(np.asarray(cuadro(g, A, RT.tau(f / FPS, dur, ev)), np.uint8).tobytes())
    p.stdin.close(); p.wait()
    con, solo = audio(g, RT.a_real(ev, dur), RT.a_real(pasos, dur, ev), dur)
    M.mezclar(out, mudo, {"short.mp4": con, "short_solo_efectos.mp4": solo})
    print(out / "short.mp4", dur, "s", "aciertos (real)", [round(x, 2) for x in RT.a_real(ev, dur)])


if __name__ == "__main__":
    main(sys.argv[1])
