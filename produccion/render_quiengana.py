#!/usr/bin/env python3
"""
WHO WINS? · LUCKY JUMP (12/12, investigación del radar: la ola de la semana es "elegí antes de que empiece").
Virales de la misma estructura: botellas por la escalera con Neymar/Messi/Ronaldo (2,1 M), laberinto Ronaldo & Yamal (1,9 M),
"WHO WINS THE LUCKY JUMP?" (1,0 M), "Who has better balance?" (0,8 M), "pick the winner before it starts" (0,2 M).
Estructura (Gemini, datos/analisis_tendencias.json): 3-4 caras arriba; cada uno hace UN intento; los que fallan → X roja;
el ÚLTIMO gana → tilde verde + festejo. El público elige antes y comenta su crack (debate = comentarios).
Acá: la pelota con la cara de cada crack baja por una rampa, salta un pozo y tiene que entrar al arco. Falla corta (cae al
pozo), larga (se va por arriba) o pega en el travesaño; el ganador la clava. ~10 s.

guion: {"id", "jugadores": ["cristiano_ronaldo", "lionel_messi", "neymar", "lamine_yamal"], "nombres": [...x4],
        "fallas": ["corta", "travesano", "larga"], "fondo": "estadio_3", "musica": "..."}  (el último jugador es el ganador)
"""
import json
import math
import random
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

import motor as M
import render_plinko as P

ROOT = Path(__file__).resolve().parent
W, H, FPS = 1080, 1920, 30
G = 2600.0                                   # gravedad px/s²
R = 80                                       # radio de la pelota-cara
LANZA = (560.0, 1120.0); ANG = math.radians(35)
POZO = (600, 800)                            # x del pozo
PISO_D = 1480                                # piso del lado del arco
ARCO = (820, 1070, 1200)                     # x palo, x fondo, y travesaño
T_RODAR, T_RESULT, T_INTRO, COLA = 0.8, 0.55, 1.1, 1.6
AV_Y, AV_D = 330, 150
VERDE, ROJO, AMARILLO = (40, 220, 90), (235, 45, 45), (255, 214, 0)
RAMPA = [(40, 640), (180, 790), (320, 940), (440, 1060), (510, 1120), LANZA]


def rampa_pos(u):
    """Punto de la rampa a la fracción u (0-1) del recorrido."""
    seg = [math.dist(a, b) for a, b in zip(RAMPA, RAMPA[1:])]
    d = u * sum(seg)
    for (a, b), s in zip(zip(RAMPA, RAMPA[1:]), seg):
        if d <= s:
            k = d / s; return a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k
        d -= s
    return RAMPA[-1]


def vuelo(tipo):
    """Lista de (x, y, giro) por cuadro desde el despegue + cuadro del impacto + resultado."""
    objetivo = {"gol": (ARCO[0], 1350), "corta": (POZO[1] - 60, 1700), "larga": (ARCO[0], 1060), "travesano": (ARCO[0] - 10, ARCO[2] - R + 6)}[tipo]
    D = objetivo[0] - LANZA[0]
    vx = math.sqrt(0.5 * G * D * D / (objetivo[1] - LANZA[1] + D * math.tan(ANG)))
    vy = -vx * math.tan(ANG)
    x, y, giro, out, imp = *LANZA, 0.0, [], None
    dt = 1 / FPS; quieto = 0
    for f in range(int(3 * FPS)):
        x += vx * dt; vy += G * dt; y += vy * dt; giro += vx * dt / R
        if tipo == "travesano" and imp is None and x >= ARCO[0] - 12:
            imp = f; vx, vy = -abs(vx) * 0.35, -abs(vy) * 0.45 - 300
        if tipo == "gol":
            if imp is None and x >= ARCO[0]:
                imp = f
            if x > ARCO[1] - R:                                                  # la red frena
                x = ARCO[1] - R; vx = -vx * 0.15
            if y > PISO_D - R:
                y = PISO_D - R; vy = -vy * 0.3; vx *= 0.8
                quieto += 1
        out.append((x, y, giro))
        if (tipo != "gol" and (y > H + R or x > W + R)) or quieto > 12:
            break
    if imp is None:
        imp = len(out) - 1
    return out, imp


def armar(g):
    """Línea de tiempo: [(t0 rodar, t despegue, cuadros de vuelo, t resultado, tipo)]."""
    tipos = list(g["fallas"]) + ["gol"]
    lin, t = [], T_INTRO
    for tipo in tipos:
        fr, imp = vuelo(tipo)
        t_desp = t + T_RODAR
        t_res = t_desp + (imp if tipo in ("gol", "travesano") else len(fr) - 1) / FPS
        t_fin = t_desp + len(fr) / FPS
        lin.append(dict(t0=t, t_desp=t_desp, fr=fr, t_res=t_res, t_fin=max(t_fin, t_res) + T_RESULT, tipo=tipo))
        t = lin[-1]["t_fin"]
    return lin, t + COLA


@lru_cache(maxsize=4)
def escenario(fondo):
    p = ROOT / "assets" / "fondos" / f"{fondo}.jpg"
    im = Image.open(p).convert("RGB")
    s = max(W / im.width, H / im.height)
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS)
    im = im.crop(((im.width - W) // 2, (im.height - H) // 2, (im.width - W) // 2 + W, (im.height - H) // 2 + H))
    im = ImageEnhance.Brightness(im.filter(ImageFilter.GaussianBlur(6))).enhance(0.55).convert("RGBA")
    d = ImageDraw.Draw(im)
    # bloque izquierdo (rampa) y bloque derecho (arco), pasto arriba; el pozo en el medio
    for x0, x1, y0 in ((0, POZO[0], 1120 + R), (POZO[1], W, PISO_D)):
        d.rectangle((x0, y0, x1, H), fill=(92, 62, 40, 255))
        for k in range(0, H - y0, 46):
            d.line((x0, y0 + 30 + k, x1, y0 + 30 + k), fill=(78, 52, 33, 255), width=3)
        d.rectangle((x0, y0 - 6, x1, y0 + 26), fill=(70, 185, 70, 255))
    d.rectangle((POZO[0], 1620, POZO[1], H), fill=(15, 15, 20, 255))
    # rampa (rieles) y soportes
    pts = [(x, y + R) for x, y in RAMPA]
    for k in range(len(pts) - 1):
        d.line((pts[k][0], pts[k][1] + 18, pts[k][0], 1120 + R), fill=(150, 150, 160, 255), width=12)
    d.line(pts, fill=(255, 120, 30, 255), width=26, joint="curve")
    d.line([(x, y - 9) for x, y in pts], fill=(255, 190, 80, 255), width=8, joint="curve")
    return im


def arco(d, sacude=0.0):
    x0, x1, yt = ARCO
    off = int(18 * math.sin(sacude * 30) * max(0, 1 - sacude / 0.6)) if sacude else 0
    for k in range(0, x1 - x0 + 1, 22):
        d.line((x0 + k + off // 2, yt, x0 + k + off, PISO_D), fill=(255, 255, 255, 120), width=3)
    for k in range(0, PISO_D - yt + 1, 22):
        d.line((x0, yt + k, x1 + off, yt + k), fill=(255, 255, 255, 120), width=3)
    d.line((x0, yt, x0, PISO_D), fill=(255, 255, 255, 255), width=14)
    d.line((x0, yt, x1, yt), fill=(255, 255, 255, 255), width=14)
    d.line((x1, yt, x1 + off, PISO_D), fill=(220, 220, 220, 255), width=8)


def pelota(clave, ang):
    c = P.con_aro(P.cara(clave, 2 * R - 10), (255, 255, 255), 5)
    return c.rotate(-math.degrees(ang), resample=Image.BICUBIC)


def marca(d, x, y, ok, r=34):
    d.ellipse((x - r, y - r, x + r, y + r), fill=(VERDE if ok else ROJO) + (255,), outline=(255, 255, 255, 255), width=5)
    if ok:
        d.line((x - 16, y, x - 4, y + 13, x + 17, y - 13), fill=(255, 255, 255, 255), width=9, joint="curve")
    else:
        d.line((x - 13, y - 13, x + 13, y + 13), fill=(255, 255, 255, 255), width=9)
        d.line((x - 13, y + 13, x + 13, y - 13), fill=(255, 255, 255, 255), width=9)


def confeti(d, t, x0, y0):
    rng = random.Random(7)
    for k in range(70):
        a = rng.uniform(-math.pi, 0); v = rng.uniform(500, 1300)
        x = x0 + math.cos(a) * v * t; y = y0 + math.sin(a) * v * t + 0.5 * 1800 * t * t
        col = rng.choice([AMARILLO, VERDE, (255, 80, 160), (80, 170, 255), (255, 255, 255)])
        d.rectangle((x - 7, y - 4, x + 7, y + 4), fill=col + (255,))


def cuadro(g, lin, t, dur):
    im = escenario(g["fondo"]).copy(); d = ImageDraw.Draw(im)
    js, ns = g["jugadores"], g["nombres"]
    P.texto(d, (W // 2, 150), "WHO WINS?", 120, AMARILLO, stroke=8)
    actual = next((k for k, a in enumerate(lin) if a["t0"] <= t < a["t_fin"]), len(lin) - 1 if t >= lin[-1]["t0"] else -1)
    sacude = 0.0
    for k, (c, n) in enumerate(zip(js, ns)):                                     # las caras de arriba con su resultado
        x = int(W * (k + 0.5) / len(js))
        av = P.con_aro(P.cara(c, AV_D), AMARILLO if k == actual else (255, 255, 255), 8 if k == actual else 5)
        if k == actual and t < lin[k]["t_res"]:
            s = 1.12 + 0.04 * math.sin(t * 12); av = av.resize((int(av.width * s), int(av.height * s)), Image.LANCZOS)
        im.alpha_composite(av, (x - av.width // 2, AV_Y - av.height // 2))
        P.texto(d, (x, AV_Y + 108), n.upper(), 40, (255, 255, 255), stroke=6)
        a = lin[k]
        if t >= a["t_res"]:
            marca(d, x + 52, AV_Y - 52, a["tipo"] == "gol")
    if t < T_INTRO:
        P.texto(d, (W // 2, 540), "PICK ONE BEFORE IT STARTS!", 56, (255, 255, 255), stroke=8)
    arco_capa = []
    if actual >= 0:
        a = lin[actual]; clave = js[actual]
        if t < a["t_desp"]:
            u = ((t - a["t0"]) / T_RODAR) ** 1.7
            x, y = rampa_pos(u); ang = u * 7
        else:
            i = min(int((t - a["t_desp"]) * FPS), len(a["fr"]) - 1); x, y, ang = a["fr"][i]; ang += 7
        if not (a["tipo"] != "gol" and t > a["t_desp"] + len(a["fr"]) / FPS):
            arco_capa.append((pelota(clave, ang), x, y))
        if a["tipo"] == "gol" and t >= a["t_res"]:
            sacude = t - a["t_res"]
    for pel, x, y in arco_capa:                                                  # la pelota pasa POR DETRÁS de la red
        im.alpha_composite(pel, (int(x - pel.width / 2), int(y - pel.height / 2)))
    arco(d, sacude)
    if actual >= 0:
        a = lin[actual]
        if t >= a["t_res"]:
            dt = t - a["t_res"]; s = min(1.0, dt / 0.12)
            txt = {"gol": "GOAL!", "corta": "TOO SHORT!", "larga": "TOO FAR!", "travesano": "CROSSBAR!"}[a["tipo"]]
            P.texto(d, (W // 2, 540), txt, int(120 * (0.6 + 0.4 * s)), VERDE if a["tipo"] == "gol" else ROJO, stroke=10)
            if a["tipo"] == "gol":
                confeti(d, dt, 940, 1300)
                if t >= a["t_fin"] - T_RESULT + 0.3:
                    P.texto(d, (W // 2, 680), f"{ns[actual].upper()} WINS!", 92, AMARILLO, stroke=9)
    return im.convert("RGB")


def audio(g, lin, dur):
    sr = M.SR; n = int(dur * sr); fx = np.zeros(n, np.float32)

    def add(t0, sig, v=1.0):
        a = int(t0 * sr)
        if sig is None or a >= n:
            return
        sig = sig if sig.ndim == 1 else sig.mean(1)
        b = min(n, a + len(sig)); fx[a:b] += sig[: b - a] * v
    for a in lin:
        add(a["t0"], M.whoosh(0.8), 0.35); add(a["t_desp"], M.whoosh(0.4, 5), 0.5)
        if a["tipo"] == "gol":
            add(a["t_res"], M.golpe(0.1), 0.6); add(a["t_res"], P.cargar("airhorn_0", 0.7), 0.8)
            add(a["t_res"] + 0.1, M.tribuna(1.8), 0.6)
        elif a["tipo"] == "travesano":
            add(a["t_res"], M.golpe(0.15), 0.9); add(a["t_res"] + 0.25, P.cargar("bruh_0", 0.8), 0.8)
        else:
            add(a["t_res"], P.cargar("boing_0" if a["tipo"] == "larga" else "bruh_0", 0.8), 0.8)
    mu = P.musica(g, dur)
    return np.tanh((mu * 0.7 + fx) * 1.1) * 0.9, np.tanh(fx * 1.1) * 0.85


def main(guion):
    g = json.loads(Path(guion).read_text())
    out = ROOT / "salida" / g["id"]; out.mkdir(parents=True, exist_ok=True)
    lin, dur = armar(g)
    mudo = out / "mudo.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", str(mudo)], stdin=subprocess.PIPE)
    for f in range(int(round(dur * FPS))):
        p.stdin.write(np.asarray(cuadro(g, lin, f / FPS, dur), np.uint8).tobytes())
    p.stdin.close(); p.wait()
    con, solo = audio(g, lin, dur)
    M.mezclar(out, mudo, {"short.mp4": con, "short_solo_efectos.mp4": solo})
    print(out / "short.mp4", round(dur, 2), "s")


if __name__ == "__main__":
    main(sys.argv[1])
