#!/usr/bin/env python3
"""
HIGHEST SIUUU (31/12, idea STOP original). Ronaldo salta una y otra vez con los brazos abiertos (su festejo SIUUU) al lado de una
regla de alturas con la línea roja del récord. Cada salto llega a otra altura y uno solo rompe el récord: el que mira PAUSA en el
salto más alto. Se entiende sin leer: un crack saltando, una regla y una línea roja.
Hecho solo con código (recorte real + dibujo + sonido propio y memes del repo).

    python3 render_siuuu.py SALIDA.mp4 [semilla]
"""
import json
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

import replicas_base as B

ROOT = B.ROOT
W, H, FPS = B.W, B.H, B.FPS
SUELO = 1660
PX_M = 470                                   # píxeles por metro
CUERPOS = {"cristiano_ronaldo": ("cristiano_ronaldo_1", 1.87, "RONALDO"), "lionel_messi": ("lionel_messi_2", 1.70, "MESSI")}


def guion(semilla=None, quien="cristiano_ronaldo"):
    r = random.Random(semilla)
    rec = r.choice([2.44, 2.51, 2.56, 2.60])
    n = r.choice([5, 6])
    rompe = r.randrange(2, n)                       # nunca el primero ni el último: hay que mirar
    alturas = []
    for i in range(n):
        if i == rompe:
            alturas.append(round(rec + r.uniform(0.12, 0.22), 2))
        else:
            alturas.append(round(rec - r.uniform(0.04, 0.36), 2))
    if max(a for i, a in enumerate(alturas) if i != rompe) > rec - 0.05:     # al menos uno "casi" para la tensión
        pass
    else:
        k = r.choice([i for i in range(n) if i != rompe])
        alturas[k] = round(rec - r.uniform(0.01, 0.04), 2)
    return dict(semilla=semilla, quien=quien, record=rec, alturas=alturas, rompe=rompe, estadio=r.choice([0, 6]),
                bpm=r.choice([118, 124]), titulo=r.choice(["Pause on Ronaldo's highest SIUUU 🛑", "Only 1% stop the record jump 🛑",
                                                             "Can you pause at the new record? SIUUU 🛑"]))


def fondo(n):
    f = Image.open(ROOT / "assets/fondos" / f"estadio_{n}.jpg").convert("RGB")
    k = max(W / f.width, H / f.height)
    f = f.resize((int(f.width * k) + 1, int(f.height * k) + 1)).crop((0, 0, W, H))
    f = ImageEnhance.Brightness(f.filter(ImageFilter.GaussianBlur(6))).enhance(0.62).convert("RGBA")
    d = ImageDraw.Draw(f)
    for y in range(SUELO, H):                       # césped con franjas
        k = (y - SUELO) / (H - SUELO)
        c = (34 + int(18 * k), 120 + int(25 * k), 52) if ((y - SUELO) // 40) % 2 else (40 + int(18 * k), 138 + int(25 * k), 60)
        d.line([(0, y), (W, y)], fill=c + (255,))
    d.line([(0, SUELO), (W, SUELO)], fill=(255, 255, 255, 255), width=6)
    return f


def y_de(m):
    return SUELO - m * PX_M


def regla(d, record):
    x = W - 150
    d.rectangle([x, y_de(3.3), x + 26, SUELO], fill=(250, 250, 250))
    for k in range(0, 34):
        m = k / 10
        y = y_de(m)
        largo = 46 if k % 5 == 0 else 22
        d.line([(x - largo, y), (x, y)], fill=(255, 255, 255), width=4 if k % 5 == 0 else 2)
        if k % 5 == 0 and k:
            B.texto(d, (x + 70, y), f"{m:.1f}m", 34, (255, 255, 255), 5)
    yr = y_de(record)
    for xx in range(0, W - 160, 44):
        d.line([(xx, yr), (xx + 26, yr)], fill=(255, 40, 40), width=8)
    B.texto(d, (150, yr - 34), f"RECORD {record:.2f} m", 44, (255, 60, 60), 6)


def render(g, salida):
    rnd = random.Random(g["semilla"])
    salida = Path(salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    archivo, alto_m, nombre = CUERPOS[g["quien"]]
    cuerpo = Image.open(ROOT / "assets/recortes/cuerpos" / f"{archivo}.png").convert("RGBA")
    cuerpo = cuerpo.crop(cuerpo.getbbox())
    alto_px = int(alto_m * PX_M * 1.02)             # brazos arriba: la cabeza queda a ~alto_m
    cuerpo = cuerpo.resize((int(cuerpo.width * alto_px / cuerpo.height), alto_px), Image.LANCZOS)
    a = np.asarray(cuerpo)[:, :, 3] > 100
    top_cab = int(np.where(a.any(1))[0][0])
    borde = cuerpo.split()[3].filter(ImageFilter.MaxFilter(13))
    contorno = Image.new("RGBA", cuerpo.size, (255, 255, 255, 0))
    contorno.putalpha(borde)
    contorno.alpha_composite(cuerpo)
    cuerpo = contorno
    bg = fondo(g["estadio"])

    cab0 = (alto_px - top_cab) / PX_M                 # altura real de la coronilla parado
    T0, T_SALTO = 0.35, 1.05
    n = len(g["alturas"])
    t_fin_saltos = T0 + n * T_SALTO
    dur = t_fin_saltos + 1.9
    cx = W // 2 - 70
    conf = [(rnd.uniform(0, W), rnd.uniform(-400, 0), rnd.uniform(-60, 60), rnd.uniform(300, 700), rnd.choice(
        [(255, 215, 0), (255, 60, 80), (60, 200, 255), (120, 255, 120), (255, 255, 255)]), rnd.uniform(0, 6)) for _ in range(90)]

    def estado(t):
        """(altura de los pies en m, escala_x, escala_y, índice de salto, fase 0-1, en el aire)"""
        if t < T0:
            return 0.0, 1, 1, -1, 0, False
        k = int((t - T0) // T_SALTO)
        if k >= n:
            return 0.0, 1, 1, n, 1, False
        u = (t - T0) % T_SALTO / T_SALTO
        sube = g["alturas"][k] - cab0
        if u < 0.14:                                  # se agacha
            q = u / 0.14
            return 0.0, 1 + 0.06 * q, 1 - 0.09 * q, k, u, False
        if u < 0.86:                                  # vuelo (parábola)
            q = (u - 0.14) / 0.72
            h = sube * 4 * q * (1 - q)
            st = 1 - 0.05 * abs(1 - 2 * q)
            return h, 2 - (st + 0.02), st + 0.02, k, u, True
        q = (u - 0.86) / 0.14                         # cae y se aplasta
        return 0.0, 1 + 0.07 * (1 - q), 1 - 0.1 * (1 - q), k, u, False

    mudo = salida.with_name(salida.stem + "_mudo.mp4")
    video = B.Video(mudo)
    mez = B.Mezcla(dur)
    for f in range(int(dur * FPS)):
        t = f / FPS
        im = bg.copy()
        d = ImageDraw.Draw(im)
        regla(d, g["record"])
        # en el final se repite en cámara lenta el salto del récord
        repe = t >= t_fin_saltos + 0.35
        if repe:
            tt = T0 + g["rompe"] * T_SALTO + T_SALTO * (0.14 + 0.72 * 0.5) + (t - t_fin_saltos - 0.35) * 0.0
            h, sx, sy, k, u, aire = estado(tt)
        else:
            h, sx, sy, k, u, aire = estado(t)
        img = cuerpo.resize((int(cuerpo.width * sx), int(cuerpo.height * sy)))
        ypies = SUELO - h * PX_M
        # sombra en el piso: más chica cuanto más alto
        s = max(0.35, 1 - h * 0.7)
        sw = int(260 * s)
        sombra = Image.new("RGBA", (sw * 2, 60), (0, 0, 0, 0))
        ImageDraw.Draw(sombra).ellipse([0, 0, sw * 2 - 1, 59], fill=(0, 0, 0, int(140 * s)))
        im.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(8)), (cx - sw, SUELO - 30))
        im.alpha_composite(img, (int(cx - img.width / 2), int(ypies - img.height)))
        cabeza_y = ypies - img.height + top_cab * sy
        altura_cab = cab0 + h
        # marcador que sigue la cabeza
        rompe_ahora = (k == g["rompe"]) and aire and altura_cab > g["record"]
        if 0 <= k < n or repe:
            col = (80, 255, 110) if (altura_cab > g["record"] or repe) else (255, 255, 255)
            txt = f"{altura_cab:.2f} m"
            x0 = W - 300
            d.rounded_rectangle([x0 - 120, cabeza_y - 40, x0 + 120, cabeza_y + 40], 20, fill=(15, 15, 25, 255), outline=col, width=6)
            B.texto(d, (x0, cabeza_y), txt, 54, col, 0)
            d.line([(cx + 120, cabeza_y), (x0 - 120, cabeza_y)], fill=col, width=4)
        # cartel de récord y papelitos
        t_rec = T0 + g["rompe"] * T_SALTO + T_SALTO * 0.5
        if t >= t_rec:
            tv = t - t_rec
            if tv < 0.18:
                capa = Image.new("RGBA", (W, H), (255, 255, 255, int(160 * (1 - tv / 0.18))))
                im.alpha_composite(capa)
            for (x, y0, vx, vy, c, ph) in conf:
                y = y0 + vy * tv
                if y < H:
                    xx = x + vx * tv + 30 * math.sin(tv * 4 + ph)
                    a_ = tv * 6 + ph
                    pts = [(xx + 16 * math.cos(a_ + j * math.pi / 2) * (1 if j % 2 else 0.5), y + 16 * math.sin(a_ + j * math.pi / 2))
                           for j in range(4)]
                    d.polygon(pts, fill=c)
            pop = B.resorte(min(1, tv / 0.35))
            tam = int(120 * pop) or 1
            B.texto(d, (W // 2 - 60, 345), "SIUUU!", tam, (255, 215, 0), 10)
            if not repe:
                B.texto(d, (W // 2, 1730), f"NEW RECORD {g['alturas'][g['rompe']]:.2f} m", max(20, int(72 * pop)), (80, 255, 110), 8)
        elif aire and k >= 0 and u > 0.4 and u < 0.62:
            B.texto(d, (cx, cabeza_y - 70), "SIUUU", 70, (255, 255, 255), 7)
        # títulos
        B.texto(d, (W // 2, 120), f"PAUSE ON {nombre}'S", 96, (255, 220, 0), 10)
        B.texto(d, (W // 2, 225), "HIGHEST JUMP", 104, (255, 220, 0), 10)
        if repe:
            B.texto(d, (W // 2, 1790), f"DID YOU STOP AT {g['alturas'][g['rompe']]:.2f} m?", 64, (255, 255, 255), 8)
        elif 0 <= k < n and t < t_rec:
            B.texto(d, (W // 2, 1790), f"JUMP {k + 1} / {n}", 64, (255, 255, 255), 8)
        video.cuadro(im)
    video.cerrar()

    for k, alt in enumerate(g["alturas"]):
        t0 = T0 + k * T_SALTO
        mez.add(t0 + 0.12, B.whoosh(0.35, k), 0.6)
        mez.add(t0 + 0.88 * T_SALTO, B.golpe(0.14), 0.9)
        if k == g["rompe"]:
            mez.add(t0 + 0.5 * T_SALTO, B.meme("siuuu_0.mp3", 0.7), 1.0)
            mez.add(t0 + 0.5 * T_SALTO, B.ding(0.9), 0.8)
            mez.add(t0 + 0.6 * T_SALTO, B.meme("crowd_cheer_0.mp3", 0.5), 0.8)
        else:
            mez.add(t0 + 0.5 * T_SALTO, B.pluck(520 + 60 * k, 0.2, 0.25), 0.7)
    mez.add(t_fin_saltos + 0.35, B.whoosh(0.5, 9), 0.5)
    mez.unir(mudo, salida, g["bpm"], beat_vol=0.6)
    return salida


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "salida/siuuu_prueba.mp4"
    g = guion(int(sys.argv[2]) if len(sys.argv) > 2 else None)
    print(json.dumps(g, ensure_ascii=False))
    render(g, out)
