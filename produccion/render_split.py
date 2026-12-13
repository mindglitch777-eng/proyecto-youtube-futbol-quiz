#!/usr/bin/env python3
"""
SPLIT FACE (30/11 · encargo del CEO, mecánica 1 de reports/gerente/brief_mecanicas_nuevas.md; referencia: Goal Clash, 21 M).
La pantalla en 3 FILAS (30/11: eran 4; con 3 las caras ocupan ≈80 % del ancho). En cada fila, la mitad IZQUIERDA de la cara de un crack queda fija; la mitad DERECHA es un carrusel
vertical con las mitades derechas de 6 famosos (todas alineadas por los ojos, así empalman en la nariz y las mezclas se ven
raras y graciosas). Cada fila coincide sola varias veces (de a una, en distintos momentos), pero todas juntas UNA sola vez
por loop: hay que pausar ahí. REGLAS V2: 6 s, loop sin costura (vueltas enteras de cada carrusel), cuadro 0 lejos del
acierto (ritmo.tau), acelera en la variante A, sin cartel de acierto (solo el ding), marco rojo→verde solo en la variante A,
nada debajo de Y=1450. Solo superestrellas y leyendas.

Uso: python3 produccion/render_split.py guion.json
guion: {"id", "filas": [{"clave": "lionel_messi", "carrusel": [6 claves con la de la fila], "giros": 1, "sentido": 1}, ...x4],
        "dur": 6.0, "t_match": 3.0, "tol": 0.12, "musica", "fondo"}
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

import caras_find as CF
import gancho as G
import motor as M
import render_plinko as P
import render_rueda as R
import ritmo as RT

ROOT = Path(__file__).resolve().parent
W, H, FPS = 1080, 1920, 30
FOTOS = json.loads((ROOT / "assets" / "fotos" / "frontales.json").read_text())
Y0, ALTO = 460, 960                   # zona segura Y 460-1420, entera para las filas
BW = 980                              # 30/11 (Gerente): bloque ≈90 % del ancho
X0 = (W - BW) // 2


def geo(n):
    """Medidas de cada fila según la cantidad de filas: alto, distancia entre ojos y altura de los ojos (todas iguales: empalman)."""
    bh = ALTO // n
    return bh, int(bh * 0.68), int(bh * 0.33)                                 # 30/11: cara más cerca (cejas → boca), más grande


@lru_cache(maxsize=32)
def banda(clave, n=4):
    """Banda de la cara alineada por los ojos (mismo tamaño y misma altura de ojos para todos)."""
    BH, OJOS, EY = geo(n)
    img, p = CF.base(FOTOS.get(clave, clave + "_0"), 1.6)
    oi, od = p[36:42].mean(0), p[42:48].mean(0)
    ang = math.degrees(math.atan2(od[1] - oi[1], od[0] - oi[0])); s = OJOS / float(np.linalg.norm(od - oi)); c = (oi + od) / 2
    Mx = cv2.getRotationMatrix2D((float(c[0]), float(c[1])), ang, s)
    Mx[0, 2] += BW / 2 - c[0]; Mx[1, 2] += EY - c[1]
    out = cv2.warpAffine(img, Mx, (BW, BH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    rgb = cv2.cvtColor(out, cv2.COLOR_BGR2RGB).astype(np.float32)
    # 30/11: óvalo de la cara + costados oscuros parejos (el fondo de cada foto —escenario violeta, pared blanca— se colaba como un bloque)
    yy, xx = np.mgrid[0:BH, 0:BW].astype(np.float32)
    d = ((xx - BW / 2) / (OJOS * 1.95)) ** 2 + ((yy - (EY + OJOS * 0.35)) / (OJOS * 2.3)) ** 2
    m = np.clip((1.0 - d) / 0.22, 0, 1)[..., None]
    fondo = np.array([18, 22, 34], np.float32)
    return Image.fromarray((rgb * m + fondo * (1 - m)).astype(np.uint8)).convert("RGBA")


def offsets(g, t):
    """Posición de cada carrusel (en ítems) en el tiempo t del ciclo. En t_match cada fila muestra su propia mitad."""
    out = []
    for f in g["filas"]:
        K = len(f["carrusel"]); p = f["carrusel"].index(f["clave"])
        out.append((p + f.get("sentido", 1) * f["giros"] * K * (t - g["t_match"]) / g["dur"]) % K)
    return out


def coincide_fila(f, o):
    K = len(f["carrusel"]); p = f["carrusel"].index(f["clave"])
    d = abs(o - p) % K
    return min(d, K - d)


def acierto(g, t, tol=None):
    tol = g.get("tol", 0.12) if tol is None else tol
    return all(coincide_fila(f, o) <= tol for f, o in zip(g["filas"], offsets(g, t)))


def cuadro(g, A, t):
    im = A["fondo"].copy()
    n = len(g["filas"]); BH = geo(n)[0]
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle([X0 - 16, Y0 - 16, X0 + BW + 16, Y0 + n * BH + 16], 26, fill=(10, 10, 16, 150))
    for i, (f, o) in enumerate(zip(g["filas"], offsets(g, t))):
        y = Y0 + i * BH
        izq = banda(f["clave"], n).crop((0, 0, BW // 2, BH))
        im.alpha_composite(izq, (X0, y))
        K = len(f["carrusel"]); col = Image.new("RGBA", (BW - BW // 2, BH), (0, 0, 0, 0))
        for j, c in enumerate(f["carrusel"]):                                 # el carrusel: solo se ve dentro de su fila
            dy = ((j - o + K / 2) % K - K / 2) * BH
            if abs(dy) < BH:
                col.alpha_composite(banda(c, n).crop((BW // 2, 0, BW, BH)), (0, int(round(dy))))
        im.alpha_composite(col, (X0 + BW // 2, y))
    d = ImageDraw.Draw(im, "RGBA")
    for i in range(1, n):                                                     # separadores de filas y la costura del medio
        d.line([(X0, Y0 + i * BH), (X0 + BW, Y0 + i * BH)], fill=(10, 10, 16, 255), width=6)
    d.line([(X0 + BW // 2, Y0), (X0 + BW // 2, Y0 + n * BH)], fill=(255, 255, 255, 200), width=4)
    RT.marco(im, (X0 - 10, Y0 - 10, X0 + BW + 10, Y0 + n * BH + 10), acierto(g, t))   # rojo; verde solo en el acierto (B: sin marco)
    if not g.get("crudo"):
        im = G.capa(im, t, g["dur"], A["textos"], 300, sin_fin=True) or im
    return im.convert("RGB")


def eventos(g):
    """Momentos (tiempo del ciclo) en que cada fila coincide sola, y el único en que coinciden las 4."""
    filas = []
    for i, f in enumerate(g["filas"]):
        for k in range(f["giros"]):
            filas.append(((g["t_match"] + k * g["dur"] / f["giros"]) % g["dur"], i))
    todas = [g["t_match"] % g["dur"]]
    if g.get("crudo") and int(g.get("rapidez", 2)) % 2 == 0:                     # giros pares: las 3 filas también coinciden a mitad del ciclo
        todas.append((g["t_match"] + g["dur"] / 2) % g["dur"])
    return sorted(todas), sorted(filas)


def audio(g, todas, filas, dur):
    sr = M.SR; n = int(dur * sr); fx = np.zeros(n, np.float32)

    def add(t0, sig, v=1.0):
        a = int(t0 * sr) % n; b = min(n, a + len(sig)); fx[a:b] += sig[: b - a] * v
    for te, _ in filas:                                                       # clic suave cuando una fila coincide sola
        add(te, M.golpe(0.04), 0.3)
    for te in todas:                                                          # ding SOLO cuando coinciden las 4
        add(te, M.ding(0.6), 0.7); add(te, M.boom(0.5), 0.35)
    add(0, G.silbato(sr), 1.0)
    mu = P.musica(g, dur)
    return np.tanh((mu * 0.75 + fx) * 1.1) * 0.9, np.tanh(fx * 1.1) * 0.85


def armar(g):
    return dict(fondo=R.fondo(g.get("fondo", "estadio_0")).copy())


def main(guion):
    global Y0, ALTO, BW, X0
    g = json.loads(Path(guion).read_text())
    if g.get("crudo"):                                                         # 13/12 prueba de 1 semana (CEO): sin carteles, caras ≈70 % de la
        tam = min(1.0, float(g.get("tam", 1.0)))                               # pantalla, el doble de rápido, corte seco (comparacion_virales.json)
        ALTO, BW = round(1380 * tam), round(1060 * tam); Y0 = 250 + (1380 - ALTO) // 2   # 13/12: perillas de la receta (tamaño ≤ 1: no entra más)
        X0 = (W - BW) // 2; banda.cache_clear()
        for f in g["filas"]:
            f["giros"] = f["giros"] * int(g.get("rapidez", 2))
    out = ROOT / "salida" / g["id"]; out.mkdir(parents=True, exist_ok=True)
    A = armar(g); dur = g["dur"]
    A["textos"] = g.get("textos") or G.elegir("split", g["id"], "")
    todas, filas = eventos(g)
    base = todas + [t for t, _ in filas]                                       # 09/12: arranca lejos de TODO acierto (también de una fila sola)
    mudo = out / "mudo.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", str(mudo)], stdin=subprocess.PIPE)
    for f in range(int(round(dur * FPS))):
        p.stdin.write(np.asarray(cuadro(g, A, RT.tau(f / FPS, dur, todas, base)), np.uint8).tobytes())
    p.stdin.close(); p.wait()
    con, solo = audio(g, RT.a_real(todas, dur, base), [(t, i) for t, i in RT.a_real(filas, dur, base)], dur)
    M.mezclar(out, mudo, {"short.mp4": con, "short_solo_efectos.mp4": solo})
    print(out / "short.mp4", dur, "s", "acierto (real)", [round(x, 2) for x in RT.a_real(todas, dur, base)])


if __name__ == "__main__":
    main(sys.argv[1])
