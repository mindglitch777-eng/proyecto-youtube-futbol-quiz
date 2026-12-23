#!/usr/bin/env python3
"""
CARRERA DE BATERÍAS (23/12, ola de fin de diciembre: "Ronaldo vs IShowSpeed Challenge" 3,4 M · "Power Up Evolution / Help me!"
3,0 M · "Kiss or Save Run" 2,4 M en 31 h · "Car Jump Challenge" 1,6 M · 4 canales, ~13 M en una semana).
Un crack contra una celebridad corren por una pista; en cada tramo vienen dos baterías por carril, una verde (+%) y una roja
(−%). Cada uno agarra una; la barra de energía sube o baja y el que llega a 100 % se vuelve DORADO. El que mira pausa y
elige quién gana. Hecho solo con código (PIL + numpy + ffmpeg).
Uso:  python3 render_baterias.py SALIDA.mp4 [semilla]   ·   modo fábrica: python3 render_baterias.py guion.json
"""
import json
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import replicas_base as B

ROOT = B.ROOT
W, H, FPS = B.W, B.H, B.FPS
USADOS = ROOT / "guiones/baterias_usados.json"

CRACKS = ["cristiano_ronaldo", "lionel_messi", "lamine_yamal", "neymar", "kylian_mbapp", "erling_haaland", "jude_bellingham"]
PISTAS = [((14, 18, 40), (90, 40, 200)), ((10, 30, 30), (0, 190, 160)), ((30, 10, 20), (230, 40, 90)),
          ((8, 20, 46), (30, 140, 255)), ((26, 22, 6), (255, 170, 0))]
TITULOS = ["{a} vs {b} Challenge 😱🔋 Who is the real champion?", "{a} or {b}? Pick the right battery 🔋⚡",
           "Help {a} beat {b}! 🔋 Pause and pick", "{a} vs {b}: only one reaches 100% ⚡🐐"]

HORIZ, BASE = 640, 1920                     # pista: horizonte y borde inferior
L0, R0, L1, R1 = 470, 610, -60, 1140        # bordes de la pista arriba y abajo
Y_TOMA = 1390                               # donde el corredor agarra la batería


# ---------------------------------------------------------------- guion
def guion_nuevo(semilla=None, usados=None):
    """usados: firmas ya salidas (la fábrica pasa las suyas, guardadas en variedad.json); si no, el archivo local."""
    rnd = random.Random(semilla)
    if usados is None:
        usados = set(json.loads(USADOS.read_text())) if USADOS.exists() else set()
    for _ in range(300):
        a = rnd.choice(CRACKS); b = rnd.choice(B.CELEBRIDADES)
        if rnd.random() < 0.5:
            a, b = b, a
        gana = rnd.randrange(2)
        tramos = 4
        # cada tramo: qué lado (0 izq, 1 der) tiene la verde en cada carril, y si el corredor agarra la verde
        verde_izq = [[rnd.random() < 0.5 for _ in range(2)] for _ in range(tramos)]
        buenas = {gana: [True, True, rnd.random() < 0.5, True], 1 - gana: [rnd.random() < 0.6, False, rnd.random() < 0.4, False]}
        if not buenas[gana][2]:
            buenas[gana][1] = True
        g = {"a": a, "b": b, "archivo_a": rnd.choice(B.LIMPIOS[a]), "archivo_b": rnd.choice(B.LIMPIOS[b]), "gana": gana,
             "verde_izq": verde_izq, "buenas": [buenas[0], buenas[1]], "pista": rnd.randrange(len(PISTAS)),
             "inicio": rnd.choice([20, 25, 30]), "t_tramo": round(rnd.uniform(2.6, 3.0), 2), "bpm": rnd.choice([120, 126, 132]),
             "semilla": rnd.randrange(10 ** 6)}
        firma = "|".join([a, b, str(gana), str(g["pista"])] + ["".join("1" if x else "0" for x in fila) for fila in g["buenas"]])
        if firma not in usados:
            g["firma"] = firma
            g["titulo"] = rnd.choice(TITULOS).format(a=B.nombre(a).title(), b=B.nombre(b).title())
            return g
    raise RuntimeError("no quedan combinaciones nuevas")


def marcar_usado(g):
    usados = json.loads(USADOS.read_text()) if USADOS.exists() else []
    usados.append(g["firma"]); USADOS.parent.mkdir(exist_ok=True); USADOS.write_text(json.dumps(usados, indent=0))


def energias(g, rnd):
    """Valores de cada batería y la energía de cada corredor después de cada tramo (el ganador cierra justo en 100 %)."""
    e = [g["inicio"], g["inicio"]]
    hist, vals = [list(e)], []
    for k in range(4):
        fila = []
        for j in range(2):
            mas = rnd.choice([20, 25, 30, 35]); menos = rnd.choice([10, 15, 20])
            if k == 3 and j == g["gana"]:
                mas = 100 - e[j]
            if k < 3 and j == g["gana"]:
                mas = min(mas, max(5, 60 + 10 * k - e[j]))           # el ganador entra al último tramo con 80 % o menos
            if j != g["gana"] and g["buenas"][j][k]:
                mas = min(mas, max(5, 90 - e[j]))
            v = mas if g["buenas"][j][k] else -menos
            if j == g["gana"] and k < 3 and e[j] + v >= 100:
                v = max(5, 80 - e[j])
            e[j] = max(0, min(100, e[j] + v))
            fila.append((mas, menos, v))
        vals.append(fila); hist.append(list(e))
    return vals, hist


# ---------------------------------------------------------------- dibujo
def borde_pista(y):
    u = (y - HORIZ) / (BASE - HORIZ)
    return L0 + (L1 - L0) * u, R0 + (R1 - R0) * u


def x_en(f, y):
    l, r = borde_pista(y)
    return l + f * (r - l)


def fondo_pista(c_cielo, c_neon, avance):
    im = Image.new("RGB", (W, H), c_cielo)
    dr = ImageDraw.Draw(im)
    for i in range(HORIZ):                                             # cielo con degradé
        k = i / HORIZ
        dr.line([(0, i), (W, i)], fill=tuple(int(c_cielo[j] * (1 - 0.5 * k) + c_neon[j] * 0.35 * k) for j in range(3)))
    dr.polygon([(L0, HORIZ), (R0, HORIZ), (R1, BASE), (L1, BASE)], fill=(26, 26, 34))
    for f in (0.0, 0.5, 1.0):                                          # bordes y centro de neón
        dr.line([(x_en(f, HORIZ), HORIZ), (x_en(f, BASE), BASE)], fill=c_neon, width=10 if f != 0.5 else 14)
    for f in (0.25, 0.75):                                             # líneas de carril que corren hacia el que mira
        for i in range(14):
            u = ((i / 14) + avance) % 1.0
            y0 = HORIZ + (BASE - HORIZ) * u ** 2.2; y1 = HORIZ + (BASE - HORIZ) * min(1, (u + 0.03)) ** 2.2
            dr.line([(x_en(f, y0), y0), (x_en(f, y1), y1)], fill=(210, 210, 230), width=max(2, int(9 * u)))
    glow = im.filter(ImageFilter.GaussianBlur(10))
    return Image.blend(im, glow, 0.25)


def bateria(dr, cx, cy, alto, verde, txt):
    an = alto * 0.56
    col = (60, 230, 90) if verde else (240, 50, 50)
    x0, y0, x1, y1 = cx - an / 2, cy - alto / 2, cx + an / 2, cy + alto / 2
    dr.rounded_rectangle([cx - an * 0.2, y0 - alto * 0.09, cx + an * 0.2, y0 + 2], max(2, int(alto * 0.03)), fill=(230, 230, 230))
    dr.rounded_rectangle([x0, y0, x1, y1], max(3, int(alto * 0.09)), fill=(20, 20, 20), outline=(240, 240, 240), width=max(2, int(alto * 0.05)))
    nivel = 0.85 if verde else 0.25
    m = alto * 0.07
    dr.rounded_rectangle([x0 + m, y1 - m - (alto - 2 * m) * nivel, x1 - m, y1 - m], max(2, int(alto * 0.06)), fill=col)
    if alto > 40:
        B.texto(dr, (cx, cy + alto * 0.62 + 4), txt, max(16, int(alto * 0.3)), col, max(2, int(alto * 0.04)))


def bateria_hud(dr, x, y, w, h, pct, nombre, dorado):
    col = (255, 200, 0) if dorado else (60, 230, 90) if pct >= 50 else (255, 170, 0) if pct >= 25 else (240, 50, 50)
    dr.rounded_rectangle([x + w, y + h * 0.3, x + w + 22, y + h * 0.7], 6, fill=(230, 230, 230))
    dr.rounded_rectangle([x, y, x + w, y + h], 22, fill=(16, 16, 16), outline=(255, 255, 255), width=7)
    dr.rounded_rectangle([x + 12, y + 12, x + 12 + (w - 24) * pct / 100, y + h - 12], 14, fill=col)
    B.texto(dr, (x + w / 2, y + h / 2), f"{int(round(pct))}%", 64, (255, 255, 255), 7)
    B.texto(dr, (x + w / 2, y - 48), nombre, B.ajustar(nombre, 66, w + 40), (255, 255, 255), 7)


def tinte_dorado(im, k):
    if k <= 0:
        return im
    arr = np.asarray(im).astype(np.float32)
    lum = arr[..., :3].mean(axis=2, keepdims=True) / 255
    oro = np.concatenate([lum * 255 * 1.15 + 40, lum * 205 + 25, lum * 60], axis=2)
    arr[..., :3] = arr[..., :3] * (1 - k) + np.clip(oro, 0, 255) * k
    return Image.fromarray(arr.astype(np.uint8), "RGBA")


# ---------------------------------------------------------------- render
def render(g, salida):
    rnd = random.Random(g["semilla"])
    salida = Path(salida); salida.parent.mkdir(parents=True, exist_ok=True)
    c_cielo, c_neon = PISTAS[g["pista"]]
    vals, hist = energias(g, rnd)
    corr = [B.Recorte(g["archivo_a"], alto=480), B.Recorte(g["archivo_b"], alto=480)]
    nombres = [B.nombre(g["a"]), B.nombre(g["b"])]
    T0, TT, TF = 1.0, g["t_tramo"], 2.6
    dur = T0 + 4 * TT + TF
    mez = B.Mezcla(dur)
    CARRIL = (0.25, 0.75)
    SUB = 0.12                                                        # media distancia entre las dos baterías de un carril

    def eleccion(k, j):
        verde_izq = g["verde_izq"][k][j]
        agarra_verde = g["buenas"][j][k]
        lado_izq = verde_izq == agarra_verde
        return CARRIL[j] + (-SUB if lado_izq else SUB), verde_izq

    video = B.Video(salida.with_name(salida.stem + "_mudo.mp4"))
    sonidos = []
    for f in range(int(dur * FPS)):
        t = f / FPS
        avance = (t * 0.9) % 1.0
        im = fondo_pista(c_cielo, c_neon, avance).convert("RGBA")
        dr = ImageDraw.Draw(im)
        k = int((t - T0) // TT) if t >= T0 else -1
        k = min(k, 3)
        tl = (t - T0 - k * TT) if k >= 0 else 0
        u = tl / TT if k >= 0 else 0
        fin = t >= T0 + 4 * TT
        # energía mostrada (sube/baja animada al agarrar)
        e = []
        for j in range(2):
            if k < 0:
                e.append(hist[0][j]); continue
            antes, despues = hist[k][j], hist[k + 1][j]
            e.append(antes + (despues - antes) * B.suave(min(1, max(0, (u - 0.78) / 0.15))))
        dorado = [fin and j == g["gana"] for j in range(2)]
        # baterías que vienen por la pista
        if k >= 0 and not fin and u < 0.8:
            q = min(1, u / 0.78) ** 1.6
            y = HORIZ + 20 + (Y_TOMA - HORIZ - 20) * q
            alto = 50 + 150 * q
            for j in range(2):
                _, verde_izq = eleccion(k, j)
                mas, menos, _ = vals[k][j]
                for lado in (-1, 1):
                    verde = (lado == -1) == verde_izq
                    bateria(dr, x_en(CARRIL[j] + lado * SUB, y), y, alto, verde, f"+{mas}%" if verde else f"-{menos}%")
        # corredores
        for j in range(2):
            r = corr[j]
            if k >= 0 and not fin:
                fx_dest, _ = eleccion(k, j)
                fx = CARRIL[j] + (fx_dest - CARRIL[j]) * B.suave(min(1, max(0, (u - 0.25) / 0.4)))
                if u > 0.85:
                    fx = fx_dest + (CARRIL[j] - fx_dest) * B.suave((u - 0.85) / 0.15)
            else:
                fx = CARRIL[j]
            esc = 0.82 + 0.3 * e[j] / 100
            if fin and j != g["gana"]:
                esc *= 1 - 0.25 * B.suave(min(1, (t - T0 - 4 * TT) / 0.6))
            im_r = r.im.resize((int(r.w * esc), int(r.h * esc)), Image.LANCZOS)
            if dorado[j]:
                im_r = tinte_dorado(im_r, 0.75 * B.suave(min(1, (t - T0 - 4 * TT) / 0.5)))
            cx = x_en(fx, Y_TOMA) - r.cx * esc
            yb = H - 40
            aura_r = int(130 + 110 * e[j] / 100)
            pad = 70
            aura = Image.new("RGBA", (aura_r * 2 + 2 * pad, aura_r * 2 + 2 * pad), (0, 0, 0, 0))
            ImageDraw.Draw(aura).ellipse([pad, pad, pad + aura_r * 2, pad + aura_r * 2],
                                         fill=(255, 200, 0, 150) if dorado[j] else (60, 230, 90, int(40 + 90 * e[j] / 100)))
            aura = aura.filter(ImageFilter.GaussianBlur(40))
            ax = int(cx + im_r.width / 2 - aura_r - pad); ay = int(yb - im_r.height * 0.55 - aura_r - pad)
            im.alpha_composite(aura, (max(0, ax), max(0, ay)), (max(0, -ax), max(0, -ay)))
            im.alpha_composite(im_r, (int(cx), int(yb - im_r.height)))
        # destello al agarrar
        if k >= 0 and not fin and 0.78 <= u < 0.9:
            for j in range(2):
                fx_dest, _ = eleccion(k, j)
                bueno = g["buenas"][j][k]
                x = x_en(fx_dest, Y_TOMA); rr_ = int(120 * (u - 0.78) / 0.12 + 40)
                dr.ellipse([x - rr_, Y_TOMA - rr_, x + rr_, Y_TOMA + rr_], outline=(80, 255, 120) if bueno else (255, 60, 60), width=10)
                B.texto(dr, (x, Y_TOMA - 200), f"{vals[k][j][2]:+d}%", 90, (80, 255, 120) if bueno else (255, 60, 60), 8)
        # HUD
        bateria_hud(dr, 70, 190, 400, 120, e[0], nombres[0], dorado[0])
        bateria_hud(dr, 590, 190, 400, 120, e[1], nombres[1], dorado[1])
        B.texto(dr, (W // 2, 250), "VS", 70, (255, 220, 0), 7)
        if k >= 0 and not fin:
            B.texto(dr, (W // 2, 400), f"ROUND {k + 1}/4", 60, (255, 255, 255), 6)
            if u < 0.6:
                B.texto(dr, (W // 2, 480), "PAUSE AND PICK!", 76, (255, 220, 0), 8)
        elif k < 0:
            B.texto(dr, (W // 2, 440), "WHO REACHES 100%?", 84, (255, 220, 0), 8)
        if fin:
            tf = t - T0 - 4 * TT
            gan = nombres[g["gana"]]
            B.texto(dr, (W // 2, 470), f"{gan} WINS!", B.ajustar(f"{gan} WINS!", 130, 1000), (255, 210, 0), 10)
            if tf > 0.8:
                B.texto(dr, (W // 2, 600), "WHO DID YOU PICK? COMMENT", 60, (255, 255, 255), 6)
            for s_ in range(14):                                       # chispas doradas
                a_ = s_ * 2.4 + tf * 3; rad = 260 + 60 * math.sin(tf * 4 + s_)
                x = x_en(CARRIL[g["gana"]], Y_TOMA) + rad * math.cos(a_); y = 1350 + rad * 0.8 * math.sin(a_)
                dr.regular_polygon((x, y, 14 + 6 * math.sin(tf * 9 + s_)), 4, rotation=45, fill=(255, 230, 90))
        video.cuadro(im)
    video.cerrar()

    for k in range(4):
        t0 = T0 + k * TT
        mez.add(t0 + 0.1, B.whoosh(0.4, k), 0.5)
        tt = t0 + 0.78 * TT
        for j in range(2):
            mez.add(tt, B.ding(0.6, 1568) if g["buenas"][j][k] else B.buzz(0.3), 0.6)
        if not g["buenas"][1 - g["gana"]][k] and k in (1, 3):
            mez.add(tt + 0.05, B.meme("bruh_0.mp3", 0.5), 0.8)
    mez.add(T0 + 4 * TT, B.brillo(1.2), 0.8)
    mez.add(T0 + 4 * TT + 0.1, B.meme("crowd_cheer_0.mp3", 0.5), 0.8)
    mez.unir(salida.with_name(salida.stem + "_mudo.mp4"), salida, g["bpm"], beat_vol=0.7)
    return salida


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1].endswith(".json"):          # modo fábrica: python3 render_x.py guion.json
        g = json.loads(Path(sys.argv[1]).read_text())
        out = ROOT / "salida" / g["id"] / "short.mp4"
        render(g, out)
        print(out)
        sys.exit(0)
    out = sys.argv[1] if len(sys.argv) > 1 else "salida/baterias_prueba.mp4"
    sem = int(sys.argv[2]) if len(sys.argv) > 2 else None
    g = guion_nuevo(sem)
    print(json.dumps(g, ensure_ascii=False))
    render(g, out)
