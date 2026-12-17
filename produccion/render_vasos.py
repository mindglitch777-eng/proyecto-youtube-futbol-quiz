#!/usr/bin/env python3
"""
TROPHY SHUFFLE (17/12, pedido del CEO: formato nuevo en lugar de ERAS): el juego de los vasos con TROFEOS dorados dados vuelta.
3 cracks sobre la mesa, la estrella marcada; caen los trofeos, se mezclan cada vez más rápido y al final se levantan: los dos
equivocados primero (sonido meme), la estrella al último (SIUUU + confeti). El espectador sigue el trofeo y comenta el número.
Corte seco al final (loop). Uso: python3 produccion/render_vasos.py guion.json
guion: {"id", "clave": "cristiano_ronaldo", "nombre": "Ronaldo", "otros": [2 claves], "semilla": 7, "cambios": 14, "fondo": "estadio_0"}
"""
import json
import math
import random
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import motor as M
import render_cabezas as RC
import render_plinko as P
import render_rueda as R

ROOT = Path(__file__).resolve().parent
W, H, FPS = 1080, 1920, 30
MESA = 1390                       # y de la mesa (donde apoyan mentones y bocas de los trofeos)
XS = [W / 2 - 345, W / 2, W / 2 + 345]
CW, CH = 330, 440                 # trofeo: ancho de la boca y alto


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def trofeo():
    """Trofeo dorado dado vuelta (boca abajo, base arriba) con asas; dibujado al doble y reducido."""
    s = 2; w, h = (CW + 140) * s, (CH + 10) * s
    m = Image.new("L", (w, h), 0); d = ImageDraw.Draw(m)
    cx = w / 2
    yb0, yb1 = 0, 46 * s                                  # base (arriba)
    yn0, yn1 = yb1, yb1 + 54 * s                          # cuello
    yc0, yc1 = yn1, h - 10 * s                            # copa
    d.rounded_rectangle([cx - 95 * s, yb0, cx + 95 * s, yb1], 10 * s, fill=255)
    d.polygon([(cx - 38 * s, yn0), (cx + 38 * s, yn0), (cx + 22 * s, yn1 - 20 * s), (cx + 60 * s, yn1), (cx - 60 * s, yn1), (cx - 22 * s, yn1 - 20 * s)], fill=255)
    pts = []
    for k in range(41):                                   # copa: curva que se abre hacia la boca
        u = k / 40; yy = yc0 + (yc1 - yc0) * u
        hw = (62 + (CW / 2 - 62) * (u ** 0.75)) * s
        pts.append((cx + hw, yy))
    d.polygon(pts + [(2 * cx - x, y) for x, y in reversed(pts)], fill=255)
    d.rounded_rectangle([cx - CW / 2 * s - 8 * s, yc1 - 26 * s, cx + CW / 2 * s + 8 * s, yc1 + 8 * s], 12 * s, fill=255)   # labio
    asa = Image.new("L", (w, h), 0); da = ImageDraw.Draw(asa)
    for sg in (-1, 1):                                    # asas
        x0 = cx + sg * (CW / 2 - 10) * s
        bb = [x0 - 58 * s, yc0 + 70 * s, x0 + 58 * s, yc0 + 230 * s]
        da.ellipse(bb, outline=255, width=20 * s)
    asa.paste(0, (int(cx - (CW / 2 - 20) * s), 0, int(cx + (CW / 2 - 20) * s), h))
    m = Image.composite(Image.new("L", (w, h), 255), m, asa)
    xx = (np.arange(w) - cx) / (CW / 2 * s)                # luz cilíndrica dorada
    luz = 0.55 + 0.55 * np.cos(np.clip(xx, -1.6, 1.6) * 1.1 + 0.45) ** 2
    luz += 0.9 * np.exp(-((xx + 0.38) / 0.09) ** 2) + 0.35 * np.exp(-((xx - 0.55) / 0.05) ** 2)
    oro = np.array([235, 178, 40], np.float32)
    col = np.clip(oro[None, :] * luz[:, None] + np.array([60, 50, 20]) * np.clip(luz[:, None] - 1.0, 0, 1) * 2, 0, 255)
    img = np.broadcast_to(col[None, :, :], (h, w, 3)).copy()
    for y0, y1 in ((yb0, yb1), (yc1 - 26 * s, yc1 + 8 * s)):  # bandas más oscuras (base y labio)
        img[y0:y1] *= 0.82
    rgba = Image.fromarray(np.dstack([img.astype(np.uint8), np.asarray(m)]), "RGBA")
    rgba = rgba.resize((w // s, h // s), Image.LANCZOS)
    dd = ImageDraw.Draw(rgba)
    dd.line([(rgba.width / 2 - 58, CH * 0.42), (rgba.width / 2 + 58, CH * 0.42)], fill=(255, 240, 170, 120), width=3)
    return rgba


def estrella_en(im, x, y, r, col=(255, 255, 255, 230)):
    d = ImageDraw.Draw(im)
    pts = [(x + (r if k % 2 == 0 else r * 0.45) * math.cos(math.radians(-90 + k * 36)),
            y + (r if k % 2 == 0 else r * 0.45) * math.sin(math.radians(-90 + k * 36))) for k in range(10)]
    d.polygon(pts, fill=col)


def plan(semilla, cambios):
    """Lista de mezclas (t0, dur, i, j): intercambian los trofeos de los lugares i y j, cada vez más rápido."""
    rng = random.Random(semilla)
    t = 1.75; out = []
    for k in range(cambios):
        dur = 0.52 * (0.2 / 0.52) ** (k / max(1, cambios - 1))
        i, j = rng.sample(range(3), 2)
        out.append((t, dur, i, j)); t += dur + (0.06 if k < 3 else 0.0)
    return out, t


def main(guion):
    g = json.loads(Path(guion).read_text())
    out = ROOT / "salida" / g["id"]; out.mkdir(parents=True, exist_ok=True)
    RC.ALTO_CABEZA = 370; RC.cabeza.cache_clear()
    claves = [g["clave"]] + list(g["otros"])[:2]
    rng = random.Random(g.get("semilla", 1))
    lugar0 = [0, 1, 2]; rng.shuffle(lugar0)               # lugar inicial de cada cabeza (0 = estrella)
    caras = [RC.cabeza(k)[0] for k in claves]
    mezclas, t_fin = plan(g.get("semilla", 1), int(g.get("cambios", 14)))
    copa_de = {lugar0[c]: c for c in range(3)}           # trofeo c cubre la cabeza c; seguimos dónde queda cada trofeo
    pos = {c: lugar0[c] for c in range(3)}
    for _, _, i, j in mezclas:
        a, b = copa_de[i], copa_de[j]; copa_de[i], copa_de[j] = b, a; pos[a], pos[b] = j, i
    final = dict(pos)
    T_PAUSA = t_fin + 0.15
    orden = sorted([c for c in range(3) if c != 0], key=lambda c: final[c]) + [0]
    T_LEV = [T_PAUSA + 0.9 + k * 0.75 for k in range(3)]
    dur = T_LEV[-1] + 1.6
    tr = trofeo()
    fondo = R.fondo(g.get("fondo", "estadio_0")).copy()
    fondo.alpha_composite(Image.new("RGBA", (W, H), (8, 10, 30, 90)))
    d = ImageDraw.Draw(fondo)                                                 # mesa de paño verde con borde de madera
    d.rectangle([0, MESA - 10, W, H], fill=(22, 105, 58))
    d.rectangle([0, MESA - 10, W, MESA + 8], fill=(160, 100, 45))
    for k in range(0, W, 6):
        d.line([(k, MESA + 8), (k + 30, H)], fill=(26, 115, 64), width=1)
    d.rectangle([0, MESA + 300, W, H], fill=(14, 70, 38))
    sombra = Image.new("RGBA", (W, H)); ds = ImageDraw.Draw(sombra)
    for x in XS:
        ds.ellipse([x - 185, MESA - 18, x + 185, MESA + 38], fill=(0, 0, 0, 120))
    fondo.alpha_composite(sombra.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(fondo)
    tit = f"WHERE'S {g['nombre'].upper()}?"; tam = 120
    while P.fuente(tam).getlength(tit) > 980:
        tam -= 4
    P.texto(d, (W / 2, 250), tit, tam, (255, 214, 40), 12)
    P.texto(d, (W / 2, 372), "ONLY 1% CAN TRACK IT", 60, (255, 255, 255), 8)
    mini = P.con_aro(P.cara(g["clave"], 150), (255, 214, 40), 8)
    confeti = [(rng.uniform(-1, 1), rng.uniform(-1.4, -0.5), rng.choice([(255, 214, 40), (60, 220, 110), (255, 80, 80), (80, 170, 255), (255, 255, 255)]),
                rng.uniform(0, 6.28)) for _ in range(90)]
    mudo = out / "mudo.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", str(mudo)], stdin=subprocess.PIPE)

    def estado(t):
        """(x, y, escala, z) de cada trofeo en el tiempo t."""
        lug = {c: lugar0[c] for c in range(3)}; mov = {}
        for t0, du, i, j in mezclas:
            a = next(c for c in range(3) if lug[c] == i); b = next(c for c in range(3) if lug[c] == j)
            if t < t0:
                break
            if t < t0 + du:
                u = ease((t - t0) / du); sn = math.sin(math.pi * u)
                mov[a] = (XS[i] + (XS[j] - XS[i]) * u, 40 * sn, 1 + 0.10 * sn, 1)
                mov[b] = (XS[j] + (XS[i] - XS[j]) * u, -70 * sn, 1 - 0.10 * sn, -1)
                break
            lug[a], lug[b] = j, i
        res = {}
        for c in range(3):
            x, dy, sc, z = mov.get(c, (XS[lug[c]], 0, 1.0, 0))
            res[c] = [x, MESA + dy, sc, z]
        return res

    for f in range(int(round(dur * FPS))):
        t = f / FPS
        im = fondo.copy()
        if t < T_LEV[0]:
            im.alpha_composite(mini, (int(W / 2 - mini.width / 2), 440))
        est = estado(t)
        visibles = []
        for c in range(3):                                                    # cabezas: visibles antes de caer y al levantar
            x_c = XS[lugar0[c]] if t < 1.5 else est[c][0]
            if t < 1.0:
                visibles.append((c, x_c, 1.0))
            elif t >= T_PAUSA and t >= T_LEV[orden.index(c)] + 0.05:
                k = t - T_LEV[orden.index(c)]
                visibles.append((c, x_c, 1 + 0.18 * math.exp(-k * 6) * math.sin(k * 30)))
        for c, x, sc in visibles:
            cimg = caras[c]
            if c != 0 and t >= T_PAUSA:
                cimg = Image.eval(cimg.convert("RGB"), lambda v: int(v * 0.7)).convert("RGBA"); cimg.putalpha(caras[c].split()[3])
            if sc != 1.0:
                cimg = cimg.resize((int(cimg.width * sc), int(cimg.height * sc)), Image.BICUBIC)
            if c == 0 and (t < 1.0 or t >= T_LEV[2]):
                aura = Image.new("RGBA", (W, H)); da = ImageDraw.Draw(aura)
                pul = 1 + 0.06 * math.sin(t * 12)
                rr = 225 * pul
                da.ellipse([x - rr, MESA - 190 - rr, x + rr, MESA - 190 + rr], fill=(255, 214, 40, 110) if c == 0 and t < 1.0 else (60, 230, 110, 130))
                im.alpha_composite(aura.filter(ImageFilter.GaussianBlur(26)))
            im.alpha_composite(cimg, (int(x - cimg.width / 2), int(MESA - cimg.height + 6)))
            if c == 0 and t < 1.0:                                            # flecha que rebota sobre la estrella
                yb = MESA - 410 - 18 * abs(math.sin(t * 9))
                ImageDraw.Draw(im).polygon([(x - 46, yb - 60), (x + 46, yb - 60), (x, yb)], fill=(255, 214, 40), outline=(20, 20, 30), width=5)
        capas = []
        for c in range(3):
            x, y, sc, z = est[c]
            if t < 1.5:                                                       # caída inicial
                u = ease((t - 0.95) / 0.45); y = MESA - 1500 * (1 - u) ** 1.6
            k = orden.index(c)
            if t >= T_LEV[k]:                                                 # levantar
                u = ease((t - T_LEV[k]) / 0.3); y = MESA - 470 * u
            capas.append((z, c, x, y, sc))
        for z, c, x, y, sc in sorted(capas):
            spr = tr if sc == 1.0 else tr.resize((int(tr.width * sc), int(tr.height * sc)), Image.BICUBIC)
            vel = 0
            for t0, du, i, j in mezclas:
                if t0 <= t < t0 + du:
                    vel = abs(XS[j] - XS[i]) / du
            if vel > 1500:                                                    # estela de movimiento en las mezclas rápidas
                fant = spr.copy(); fant.putalpha(spr.split()[3].point(lambda v: v * 0.28))
                x_prev = estado(t - 1 / FPS / 1.5)[c][0]
                im.alpha_composite(fant, (int(x_prev - spr.width / 2), int(y - spr.height)))
            im.alpha_composite(spr, (int(x - spr.width / 2), int(y - spr.height + 8)))
        d = ImageDraw.Draw(im)
        for n, x in enumerate(XS):                                            # números de los lugares (para comentar)
            pul = 1 + (0.14 * abs(math.sin((t - T_PAUSA) * 8)) if T_PAUSA <= t < T_LEV[0] else 0)
            P.texto(d, (x, MESA + 120), str(n + 1), int(96 * pul), (255, 255, 255), 10)
        if T_PAUSA <= t < T_LEV[0]:
            P.texto(d, (W / 2, MESA + 250), "PAUSE & COMMENT!", 78, (255, 214, 40), 10)
        for k, c in enumerate(orden):                                         # marcas al levantar: el número se vuelve verde o rojo
            if t >= T_LEV[k] + 0.25:
                x = XS[final[c]]; col = (40, 200, 90) if c == 0 else (225, 30, 40)
                d.ellipse([x - 70, MESA + 50, x + 70, MESA + 190], fill=col, outline=(255, 255, 255), width=7)
                P.texto(d, (x, MESA + 120), str(final[c] + 1), 96, (255, 255, 255), 8)
        tc = t - T_LEV[2] - 0.2
        if tc > 0:                                                            # confeti
            x0 = est[0][0]
            for vx, vy, col, ph in confeti:
                px = x0 + vx * 900 * tc; py = MESA - 300 + vy * 1500 * tc + 1400 * tc * tc
                a = math.sin(ph + tc * 14)
                d.polygon([(px - 12, py - 6 * a), (px + 12, py + 6 * a), (px + 12, py + 6 * a + 10), (px - 12, py - 6 * a + 10)], fill=col)
        if 0 < tc < 0.12:
            im.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(110 * (1 - tc / 0.12)))))
        p.stdin.write(np.asarray(im.convert("RGB"), np.uint8).tobytes())
    p.stdin.close(); p.wait()

    sr = M.SR; nm = int(dur * sr); fx = np.zeros(nm, np.float32)

    def add(t0, sig, v=1.0):
        if sig is None:
            return
        a = int(t0 * sr)
        if a >= nm:
            return
        b = min(nm, a + len(sig)); fx[a:b] += sig[: b - a] * v
    add(0.05, P.cargar("ding_0", 0.8), 0.6)
    add(1.38, M.golpe(0.12), 1.0); add(1.38, M.boom(0.4), 0.35)
    for t0, du, i, j in mezclas:
        add(t0, M.whoosh(min(0.4, du), int(t0 * 10) % 7), 0.55)
    k = T_PAUSA
    while k < T_LEV[0]:                                                       # redoble
        add(k, M.golpe(0.05), 0.35); k += 0.07
    add(T_LEV[0], P.cargar("bruh_0", 0.9), 0.9)
    add(T_LEV[1], P.cargar("boing_0", 0.9), 0.9)
    add(T_LEV[2], P.cargar("siuuu_0", 1.0), 1.0); add(T_LEV[2], P.cargar("crowd_cheer_0", 0.7), 0.6)
    mu = P.musica(g, dur)
    M.mezclar(out, mudo, {"short.mp4": np.tanh((mu * 0.6 + fx) * 1.1) * 0.9, "short_solo_efectos.mp4": np.tanh(fx * 1.1) * 0.85})
    print(out / "short.mp4", round(dur, 2), "s · la estrella termina en el lugar", final[0] + 1)


if __name__ == "__main__":
    main(sys.argv[1])
