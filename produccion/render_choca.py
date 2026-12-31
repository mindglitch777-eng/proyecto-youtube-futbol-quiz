#!/usr/bin/env python3
"""
GOAT HIGH FIVE (31/12, idea STOP original). Messi y Ronaldo, con los brazos abiertos, saltan uno hacia el otro desde los costados.
Casi se tocan una y otra vez (37 cm, 12 cm, 4 cm…) y una sola vez chocan las manos. Una regla entre las manos marca los centímetros
en vivo. El que mira PAUSA justo cuando se tocan. Se entiende sin leer: los dos GOAT, dos manos y una distancia que se achica.
Hecho solo con código (recortes reales + dibujo + sonido propio y memes del repo).

    python3 render_choca.py SALIDA.mp4 [semilla]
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
SUELO = 1640
CM_PX = 3.2                                         # píxeles por centímetro entre las manos (para el cartel)


def guion(semilla=None):
    r = random.Random(semilla)
    n = r.choice([5, 6])
    toca = r.randrange(2, n)
    gaps = []
    for i in range(n):
        gaps.append(0 if i == toca else r.choice([r.randint(28, 60), r.randint(9, 22), r.randint(2, 6)]))
    if not any(0 < x <= 6 for x in gaps):                 # siempre un "casi" de pocos centímetros
        k = r.choice([i for i in range(n) if i != toca])
        gaps[k] = r.randint(2, 5)
    return dict(semilla=semilla, gaps=gaps, toca=toca, estadio=r.choice([0, 6]), bpm=r.choice([118, 124]),
                titulo=r.choice(["Pause when Messi & Ronaldo touch hands 🛑", "Only 1% catch the GOAT high five 🛑"]))


def fondo(n):
    f = Image.open(ROOT / "assets/fondos" / f"estadio_{n}.jpg").convert("RGB")
    k = max(W / f.width, H / f.height)
    f = f.resize((int(f.width * k) + 1, int(f.height * k) + 1)).crop((0, 0, W, H))
    f = ImageEnhance.Brightness(f.filter(ImageFilter.GaussianBlur(6))).enhance(0.6).convert("RGBA")
    d = ImageDraw.Draw(f)
    for y in range(SUELO, H):
        c = (36, 128, 56) if ((y - SUELO) // 40) % 2 else (42, 145, 62)
        d.line([(0, y), (W, y)], fill=c + (255,))
    d.line([(0, SUELO), (W, SUELO)], fill=(255, 255, 255, 255), width=6)
    return f


def cuerpo(archivo, alto):
    im = Image.open(ROOT / "assets/recortes/cuerpos" / f"{archivo}.png").convert("RGBA")
    im = im.crop(im.getbbox())
    im = im.resize((int(im.width * alto / im.height), alto), Image.LANCZOS)
    a = np.asarray(im)[:, :, 3] > 100
    cols = np.where(a.any(0))[0]
    borde = im.split()[3].filter(ImageFilter.MaxFilter(11))
    c = Image.new("RGBA", im.size, (255, 255, 255, 0))
    c.putalpha(borde)
    c.alpha_composite(im)
    # altura de cada mano: el punto más a la izquierda y a la derecha del recorte
    izq_y = int(np.where(a[:, cols[0]])[0].mean())
    der_y = int(np.where(a[:, cols[-1]])[0].mean())
    return c, (int(cols[0]), izq_y), (int(cols[-1]), der_y)


def render(g, salida):
    rnd = random.Random(g["semilla"] or 1)
    salida = Path(salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    bg = fondo(g["estadio"])
    messi, _, m_der = cuerpo("lionel_messi_2", 880)
    ronaldo, r_izq, _ = cuerpo("cristiano_ronaldo_1", 820)
    T0, T = 0.4, 1.25
    n = len(g["gaps"])
    t_fin = T0 + n * T
    dur = t_fin + 1.8
    mano_y = 960                                        # altura de pantalla donde se encuentran las manos
    conf = [(rnd.uniform(0, W), rnd.uniform(-500, 0), rnd.uniform(-60, 60), rnd.uniform(350, 750),
             rnd.choice([(255, 215, 0), (255, 60, 80), (60, 200, 255), (255, 255, 255)]), rnd.uniform(0, 6)) for _ in range(110)]

    def posicion(t):
        """(separación entre manos en px, altura del salto en px, intento, u)"""
        lejos = 430
        if t < T0:
            return lejos, 0, -1, 0
        k = int((t - T0) // T)
        if k >= n:
            return lejos, 0, n, 1
        u = (t - T0) % T / T
        cerca = g["gaps"][k] * CM_PX
        if u < 0.45:
            q = B.suave(u / 0.45)
        elif u < 0.62:
            q = 1.0
        else:
            q = 1 - B.suave((u - 0.62) / 0.38)
        sep = lejos + (cerca - lejos) * q
        salto = 140 * math.sin(math.pi * min(1, u / 0.62)) if u < 0.62 else 0
        return sep, salto, k, u

    mudo = salida.with_name(salida.stem + "_mudo.mp4")
    video = B.Video(mudo)
    for fr in range(int(dur * FPS)):
        t = fr / FPS
        repe = t >= t_fin + 0.3
        if repe:
            sep, salto, k, u = 0.0, 0, g["toca"], 0.5
        else:
            sep, salto, k, u = posicion(t)
        im = bg.copy()
        d = ImageDraw.Draw(im)
        # Messi a la izquierda: su mano derecha (punto más a la derecha) queda en W/2 - sep/2
        mx = W / 2 - sep / 2 - m_der[0]
        my = SUELO + 10 - messi.height - salto
        rx = W / 2 + sep / 2 - r_izq[0]
        ry = SUELO + 10 - ronaldo.height - salto
        for (img, x, y) in ((messi, mx, my), (ronaldo, rx, ry)):
            pies = y + img.height
            s_ = max(0.4, 1 - (SUELO - pies) / 400)
            sw = int(img.width * 0.28 * s_)
            sh = Image.new("RGBA", (sw * 2, 50), (0, 0, 0, 0))
            ImageDraw.Draw(sh).ellipse([0, 0, sw * 2 - 1, 49], fill=(0, 0, 0, int(130 * s_)))
            im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(7)), (int(x + img.width / 2 - sw), SUELO - 22))
        im.alpha_composite(messi, (int(mx), int(my)))
        im.alpha_composite(ronaldo, (int(rx), int(ry)))
        yh = (my + m_der[1] + ry + r_izq[1]) / 2
        toca_ahora = (k == g["toca"] and 0.43 <= u <= 0.64) or repe
        if 0 <= k < n or repe:
            cm = 0 if toca_ahora else int(round(sep / CM_PX))
            col = (80, 255, 110) if toca_ahora else (255, 255, 255)
            if not toca_ahora:
                d.line([(W / 2 - sep / 2, yh - 70), (W / 2 + sep / 2, yh - 70)], fill=col, width=5)
                for xx in (W / 2 - sep / 2, W / 2 + sep / 2):
                    d.line([(xx, yh - 88), (xx, yh - 52)], fill=col, width=5)
            txt = "0 cm" if toca_ahora else f"{cm} cm"
            d.rounded_rectangle([W / 2 - 115, yh - 190, W / 2 + 115, yh - 110], 22, fill=(15, 15, 25), outline=col, width=6)
            B.texto(d, (W / 2, yh - 150), txt, 58, col, 0)
        t_toque = T0 + g["toca"] * T + 0.45 * T
        if t >= t_toque:
            tv = t - t_toque
            if tv < 0.18:
                im.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(170 * (1 - tv / 0.18)))))
            for (x, y0, vx, vy, c, ph) in conf:
                y = y0 + vy * tv
                if y < H:
                    xx = x + vx * tv + 30 * math.sin(tv * 4 + ph)
                    a_ = tv * 6 + ph
                    d.polygon([(xx + 16 * math.cos(a_ + j * math.pi / 2) * (1 if j % 2 else 0.5), y + 16 * math.sin(a_ + j * math.pi / 2))
                               for j in range(4)], fill=c)
            pop = B.resorte(min(1, tv / 0.35))
            B.texto(d, (W / 2, 400), "GOAT HIGH FIVE!", max(20, int(100 * pop)), (255, 215, 0), 10)
        if toca_ahora:
            for j in range(10):                          # estrella de choque en las manos
                a = j * math.pi / 5
                d.line([(W / 2 + 30 * math.cos(a), yh + 30 * math.sin(a)), (W / 2 + 85 * math.cos(a), yh + 85 * math.sin(a))],
                       fill=(255, 235, 80), width=9)
        B.texto(d, (W / 2, 120), "PAUSE WHEN THEIR", 92, (255, 220, 0), 10)
        B.texto(d, (W / 2, 225), "HANDS TOUCH", 108, (255, 220, 0), 10)
        if repe:
            B.texto(d, (W / 2, 1790), "DID YOU STOP AT 0 cm?", 66, (255, 255, 255), 8)
        elif 0 <= k < n:
            B.texto(d, (W / 2, 1790), f"TRY {k + 1} / {n}", 66, (255, 255, 255), 8)
        video.cuadro(im)
    video.cerrar()

    mez = B.Mezcla(dur)
    for k, gap in enumerate(g["gaps"]):
        t0 = T0 + k * T
        mez.add(t0, B.whoosh(0.45, k), 0.6)
        if k == g["toca"]:
            mez.add(t0 + 0.45 * T, B.golpe(0.2), 1.0)
            mez.add(t0 + 0.45 * T, B.meme("wow_0.mp3", 0.6), 0.9)
            mez.add(t0 + 0.5 * T, B.meme("crowd_cheer_0.mp3", 0.5), 0.8)
        else:
            mez.add(t0 + 0.45 * T, B.buzz(0.25), 0.4)
            if gap <= 6:
                mez.add(t0 + 0.5 * T, B.meme("oh_no_0.mp3", 0.5), 0.7)
    mez.unir(mudo, salida, g["bpm"], beat_vol=0.6)
    return salida


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "salida/choca_prueba.mp4"
    g = guion(int(sys.argv[2]) if len(sys.argv) > 2 else None)
    print(json.dumps(g, ensure_ascii=False))
    render(g, out)
