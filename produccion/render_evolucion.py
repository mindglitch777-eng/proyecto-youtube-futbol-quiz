#!/usr/bin/env python3
"""
EVOLUCIÓN / THEN vs NOW (apuesta 2 del CEO, 10/12). Copia de la familia "transformación" del radar
("Ronaldinho, Lamine Yamal & Neymar Evolution: Then vs Now", 520 K; "Pelé & Neymar Age Evolution", 1 M; Gemini los desarmó en
datos/analisis_tendencias.json): un contador de AÑOS grande arriba que avanza solo, y 3 cracks en filas con su EDAD de ese año;
la cara cambia a la foto de esa época cuando el año llega (fotos con fecha VERIFICADA de ERAS, assets/fotos_epoca).
Mejoras que sugirió el análisis: "click" por año, pop + ding cuando cambia la cara, cartel NOW al final. Solo mirar y comparar.

guion: {"id", "filas": [{"nombre": "RONALDO", "nacio": 1985, "fotos": [[2008, "cristiano_ronaldo_2008_4"], ...]}, x3],
        "desde": 2005, "hasta": 2026, "t_anio": 0.55, "cola": 1.4, "fondo": [18, 22, 34], "musica": "..."}
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

import motor as M
import render_eras as E
import render_plinko as P

ROOT = Path(__file__).resolve().parent
W, H, FPS = 1080, 1920, 30
Y_ANIO = 330
FILAS_Y = [660, 960, 1260]                      # centro de cada fila (zona segura: nada debajo de 1450)
X_CARA = 250
AMARILLO = (255, 214, 0)


def anio_en(g, t):
    k = min(int(t / g["t_anio"]), g["hasta"] - g["desde"])
    return g["desde"] + k, t - k * g["t_anio"]


def foto_de(fila, anio):
    """La última foto con año ≤ anio (None si todavía no hay foto de él)."""
    xs = [(a, f) for a, f in fila["fotos"] if a <= anio]
    return xs[-1] if xs else None


def silueta():
    d = E.D + 16
    im = Image.new("RGBA", (d, d), (0, 0, 0, 0)); dr = ImageDraw.Draw(im)
    dr.ellipse((0, 0, d - 1, d - 1), fill=(255, 255, 255, 90))
    dr.ellipse((8, 8, d - 9, d - 9), fill=(52, 58, 76, 255))
    M.texto(dr, (d // 2, d // 2), "?", 170, (120, 128, 150))
    return im


def cuadro(g, t, dur):
    im = Image.new("RGBA", (W, H), tuple(g["fondo"]) + (255,))
    dr = ImageDraw.Draw(im)
    anio, dt = anio_en(g, t)
    fin = t >= (g["hasta"] - g["desde"] + 1) * g["t_anio"]
    M.texto(dr, (W // 2, 150), "THEN vs NOW", 70, AMARILLO, borde=6)
    pop = 1.0 + 0.10 * max(0.0, 1 - dt / 0.12)                                    # el año late en cada cambio
    M.texto(dr, (W // 2, Y_ANIO), "NOW" if fin else str(anio), int(200 * pop), (255, 255, 255), borde=10)
    u = (anio - g["desde"]) / max(1, g["hasta"] - g["desde"])                      # barra de progreso de la línea de tiempo
    dr.rounded_rectangle((140, 460, 940, 476), 8, fill=(60, 66, 86))
    dr.rounded_rectangle((140, 460, 140 + int(800 * u) + 16, 476), 8, fill=AMARILLO)
    for fila, cy in zip(g["filas"], FILAS_Y):
        fo = foto_de(fila, anio)
        if fo:
            c = E.cara(fo[1])
            nueva = fo[0] == anio and anio != g["desde"] and dt < 0.25
            if nueva:                                                             # pop de la cara nueva
                s = 1.0 + 0.18 * (1 - dt / 0.25)
                c = c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS)
            im.alpha_composite(c, (X_CARA - c.width // 2, cy - c.height // 2))
            if nueva:
                r = E.D // 2 + 8 + int(60 * dt / 0.25)
                dr.ellipse((X_CARA - r, cy - r, X_CARA + r, cy + r), outline=(255, 255, 255, int(255 * (1 - dt / 0.25))), width=10)
        else:
            s_ = silueta(); im.alpha_composite(s_, (X_CARA - s_.width // 2, cy - s_.height // 2))
        edad = anio - fila["nacio"]
        M.texto(dr, (430, cy - 70), fila["nombre"], 76, AMARILLO, borde=6, anchor="lm")
        M.texto(dr, (430, cy + 40), f"AGE {edad}", 120, (255, 255, 255), borde=8, anchor="lm")
    return im.convert("RGB")


def eventos(g):
    """(t, tipo) de cada cambio de año y de cada cara nueva (para el sonido)."""
    ev = []
    for k in range(g["hasta"] - g["desde"] + 1):
        a = g["desde"] + k; t = k * g["t_anio"]
        if k:
            ev.append((t, "click"))
        if any(fa == a for fila in g["filas"] for fa, _ in fila["fotos"]) and k:
            ev.append((t, "cara"))
    ev.append(((g["hasta"] - g["desde"] + 1) * g["t_anio"], "fin"))
    return ev


def audio(g, dur):
    sr = M.SR; n = int(dur * sr); fx = np.zeros(n, np.float32)

    def add(t0, sig, v=1.0):
        a = int(t0 * sr)
        if sig is None or a >= n:
            return
        b = min(n, a + len(sig)); fx[a:b] += sig[: b - a] * v
    for t, que in eventos(g):
        if que == "click":
            add(t, M.golpe(0.06), 0.35)
        elif que == "cara":
            add(t, M.whoosh(0.3), 0.35); add(t + 0.02, M.ding(0.45), 0.35)
        else:
            add(t, M.ding(0.9), 0.55)
    mu = P.musica(g, dur)
    return np.tanh((mu * 0.75 + fx) * 1.1) * 0.9, np.tanh(fx * 1.1) * 0.85


def main(guion):
    g = json.loads(Path(guion).read_text())
    out = ROOT / "salida" / g["id"]; out.mkdir(parents=True, exist_ok=True)
    dur = (g["hasta"] - g["desde"] + 1) * g["t_anio"] + g.get("cola", 1.4)
    mudo = out / "mudo.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", str(mudo)], stdin=subprocess.PIPE)
    for f in range(int(round(dur * FPS))):
        p.stdin.write(np.asarray(cuadro(g, f / FPS, dur), np.uint8).tobytes())
    p.stdin.close(); p.wait()
    con, solo = audio(g, dur)
    M.mezclar(out, mudo, {"short.mp4": con, "short_solo_efectos.mp4": solo})
    print(out / "short.mp4", round(dur, 2), "s")


if __name__ == "__main__":
    main(sys.argv[1])
