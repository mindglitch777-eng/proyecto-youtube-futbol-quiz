#!/usr/bin/env python3
"""
TRAPPED · ¿QUIÉN SE SALVA? (12/12, CEO: "las dos, arrancá con la pecera").
Inspirado en lo que vio vidIQ en los virales del mes (Soccer Disc Speed Challenge 15,4 M; Free the Footballer 3,4 M; Pick the
Safe Stick 2,6 M): arriba las caras de 4 cracks con su contador; abajo, el crack ATRAPADO en una pecera de vidrio que se llena
(miel, Fanta, Coca + Mentos, lava, chocolate, hielo). El contador baja de 10 a 0: si se abre el candado antes, se salva (verde,
el líquido se va); si llega a 0, queda tapado (rojo, calavera, temblor). Caos visual + debate ("¿quién se salva?").
Sin gente filmada: todo con recortes, emojis 3D Fluent (MIT, assets/fluent) y física dibujada.

guion: {"id", "jugadores": ["lamine_yamal", ...x4], "torsos": ["lamine_yamal_0", ...x4], "nombres": [...x4],
        "peligros": ["miel", "fanta", "mentos", "lava"], "salva": [0, 3, 0, 6],   (0 = no se salva; k = se abre con k en el contador)
        "musica": "..."}
"""
import json
import math
import random
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import motor as M
import render_plinko as P

ROOT = Path(__file__).resolve().parent
W, H, FPS = 1080, 1920, 30
TX0, TX1, TY0, TY1 = 150, 930, 760, 1500          # interior de la pecera
T_ENTRA, T_PASO, T_RES, CONT0 = 0.35, 0.28, 0.95, 10
AV_Y, AV_D = 300, 140
VERDE, ROJO, AMARILLO, BLANCO = (40, 220, 90), (240, 40, 40), (255, 214, 0), (255, 255, 255)
PELIGROS = {   # color arriba, color abajo, alfa, fuente (emoji), extra
    "miel":     dict(c1=(255, 196, 40), c2=(200, 110, 0), a=0.86, fuente="honey_pot", extra="honeybee", nombre="HONEY"),
    "fanta":    dict(c1=(255, 160, 40), c2=(235, 80, 0), a=0.78, fuente="tangerine", extra="bubbles", nombre="FANTA"),
    "mentos":   dict(c1=(120, 60, 30), c2=(45, 18, 8), a=0.88, fuente="candy", extra="collision", nombre="COLA + MENTOS"),
    "lava":     dict(c1=(255, 140, 20), c2=(200, 20, 0), a=0.92, fuente="volcano", extra="fire", nombre="LAVA"),
    "chocolate": dict(c1=(150, 85, 45), c2=(80, 40, 18), a=0.92, fuente="chocolate_bar", extra=None, nombre="CHOCOLATE"),
    "hielo":    dict(c1=(200, 240, 255), c2=(110, 190, 245), a=0.70, fuente="snowflake", extra="snowflake", nombre="ICE"),
}


@lru_cache(maxsize=32)
def emoji(n, d):
    return Image.open(ROOT / "assets" / "fluent" / f"{n}_3d.png").convert("RGBA").resize((d, d), Image.LANCZOS)


@lru_cache(maxsize=8)
def torso(clave):
    im = Image.open(ROOT / "assets" / "recortes" / "torsos" / f"{clave}.png").convert("RGBA")
    im = im.crop(im.getbbox())
    s = 560 / im.width
    im = im.resize((560, int(im.height * s)), Image.LANCZOS)
    alto = int((TY1 - TY0) * 0.80)                                            # cabeza a ~20 % del techo
    return im.crop((0, 0, im.width, min(im.height, alto)))


@lru_cache(maxsize=1)
def fondo():
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    a, b = np.array([70, 20, 140]), np.array([10, 40, 110])
    u = (y / H)[..., None]
    arr = a * (1 - u) + b * u
    luz = np.exp(-(((x - W / 2) / 520) ** 2 + ((y - 1100) / 700) ** 2))[..., None]   # foco detrás de la pecera
    arr = arr + luz * np.array([120, 90, 160])
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))              # RGB: así los rayos se mezclan (en RGBA se pisan)
    d = ImageDraw.Draw(im, "RGBA")
    for k in range(14):                                                        # rayos del foco
        ang = -math.pi / 2 + (k - 6.5) * 0.16
        d.polygon([(W / 2, 1100), (W / 2 + math.cos(ang - 0.04) * 1500, 1100 + math.sin(ang - 0.04) * 1500),
                   (W / 2 + math.cos(ang + 0.04) * 1500, 1100 + math.sin(ang + 0.04) * 1500)], fill=(255, 255, 255, 9))
    return im.convert("RGBA")


def linea(g):
    rondas, t = [], 0.25
    for k, s in enumerate(g["salva"]):
        fin_cuenta = CONT0 - s if s else CONT0
        t_res = t + T_ENTRA + fin_cuenta * T_PASO
        rondas.append(dict(t0=t, t_res=t_res, t_fin=t_res + T_RES, salva=s, peligro=g["peligros"][k]))
        t = t_res + T_RES
    return rondas, t + 0.6


def nivel_de(r, t):
    """Fracción de llenado (0 = vacío, 1 = tapa la cabeza)."""
    cuenta_t = (t - r["t0"] - T_ENTRA) / T_PASO
    base = 0.06 + 0.94 * max(0.0, min(1.0, cuenta_t / CONT0)) ** 1.15
    if t < r["t_res"]:
        return max(0.06, base)
    dt = t - r["t_res"]
    if r["salva"]:
        return max(0.0, base * (1 - dt / 0.45))                              # se abre: el líquido se va
    return min(1.12, base + dt * 0.8)


def liquido(im, cfg, lvl, t, semilla):
    """Dibuja el líquido con olas, degradé, brillo y burbujas dentro de la pecera."""
    if lvl <= 0:
        return
    w, h = TX1 - TX0, TY1 - TY0
    xs = np.arange(w, dtype=np.float32)
    sup = h - lvl * h * 0.86 - 10 * np.sin(xs * 0.022 + t * 5) - 5 * np.sin(xs * 0.061 - t * 7.3)
    yy = np.arange(h, dtype=np.float32)[:, None]
    dentro = yy >= sup[None, :]
    u = np.clip((yy - sup[None, :]) / max(60.0, lvl * h), 0, 1)[..., None]
    col = np.array(cfg["c1"]) * (1 - u) + np.array(cfg["c2"]) * u
    borde = (np.abs(yy - sup[None, :]) < 5)[..., None]
    col = np.where(borde, np.minimum(255, col + 70), col)
    a = dentro * cfg["a"] * 255
    capa = Image.fromarray(np.dstack([col.astype(np.uint8).reshape(h, w, 3), a.astype(np.uint8)]), "RGBA")
    d = ImageDraw.Draw(capa)
    rng = random.Random(semilla)
    for k in range(26):                                                        # burbujas que suben
        bx = rng.uniform(20, w - 20); v = rng.uniform(90, 220); r = rng.uniform(5, 15); fase = rng.uniform(0, 10)
        by = h - ((t * v + fase * 80) % (h * 1.2))
        if by > sup[int(bx)] + r:
            d.ellipse((bx - r, by - r, bx + r, by + r), outline=(255, 255, 255, 150), width=3)
            d.ellipse((bx - r * 0.4, by - r * 0.6, bx, by - r * 0.2), fill=(255, 255, 255, 140))
    im.alpha_composite(capa, (TX0, TY0))
    return float(sup.mean()) + TY0


def chorro(d, cfg, lvl, t, sup_y):
    x = (TX0 + TX1) // 2 + 6 * math.sin(t * 9)
    d.rounded_rectangle((x - 22, 640, x + 22, sup_y), 20, fill=cfg["c1"] + (235,))
    d.rounded_rectangle((x - 8, 640, x - 1, sup_y), 4, fill=tuple(min(255, c + 60) for c in cfg["c1"]) + (255,))


def pecera(im, d, lock_abierto, sacude):
    ox = int(sacude * 18 * math.sin(sacude * 90)) if sacude else 0
    vidrio = Image.new("RGBA", (W, H)); dv = ImageDraw.Draw(vidrio)
    dv.rounded_rectangle((TX0 - 14 + ox, TY0 - 30, TX1 + 14 + ox, TY1 + 14), 36, fill=(190, 230, 255, 26), outline=(235, 250, 255, 220), width=10)
    for k, (a, b) in enumerate(((0.10, 0.18), (0.22, 0.25))):                 # reflejos diagonales del vidrio
        x0 = TX0 + (TX1 - TX0) * a
        dv.polygon([(x0 + ox, TY0), (x0 + 70 * (1 + k) + ox, TY0), (x0 - 120 + ox, TY1), (x0 - 190 - 40 * k + ox, TY1)], fill=(255, 255, 255, 34 - 12 * k))
    im.alpha_composite(vidrio)
    # tapa y base de metal con tornillos
    for y0, y1 in ((TY0 - 64, TY0 - 18), (TY1 + 6, TY1 + 70)):
        d.rounded_rectangle((TX0 - 40 + ox, y0, TX1 + 40 + ox, y1), 16, fill=(70, 78, 96, 255), outline=(30, 34, 44, 255), width=5)
        d.rectangle((TX0 - 26 + ox, y0 + 8, TX1 + 26 + ox, y0 + 16), fill=(140, 150, 170, 255))
        for bx in (TX0 - 10, TX1 + 10):
            d.ellipse((bx - 10 + ox, (y0 + y1) / 2 - 10, bx + 10 + ox, (y0 + y1) / 2 + 10), fill=(180, 186, 200, 255), outline=(40, 40, 50, 255), width=3)
    lk = emoji("unlocked" if lock_abierto else "locked", 120)
    im.alpha_composite(lk, ((TX0 + TX1) // 2 - 60 + ox, TY1 + 38 - 60 + 40))


def contador(d, n, alarma):
    x, y = TX1 - 120, TY0 - 160
    d.rounded_rectangle((x - 110, y - 70, x + 110, y + 70), 22, fill=(20, 20, 26, 255), outline=(ROJO if alarma else (90, 90, 110)) + (255,), width=8)
    P.texto(d, (x, y + 4), f"{n:02d}", 112, ROJO if n <= 3 else (255, 80, 60), stroke=0)


def cuadro(g, R_, t, dur):
    im = fondo().copy(); d = ImageDraw.Draw(im, "RGBA")
    P.texto(d, (W // 2, 120), "WHO SURVIVES?", 104, AMARILLO, stroke=9)
    k = next((i for i, r in enumerate(R_) if r["t0"] <= t < r["t_fin"]), len(R_) - 1)
    r = R_[k]; cfg = PELIGROS[r["peligro"]]
    for i, (c, n) in enumerate(zip(g["jugadores"], g["nombres"])):              # HUD de arriba
        x = int(W * (i + 0.5) / 4)
        hecho = t >= R_[i]["t_res"]
        col = (VERDE if R_[i]["salva"] else ROJO) if hecho else (AMARILLO if i == k else BLANCO)
        av = P.con_aro(P.cara(c, AV_D), col, 9 if i == k or hecho else 5)
        if hecho and not R_[i]["salva"]:
            av = Image.merge("RGBA", (*[av.convert("L")] * 3, av.getchannel("A")))
            av = P.con_aro(P.cara(c, AV_D).convert("LA").convert("RGBA"), ROJO, 9)
        if i == k and not hecho:
            s = 1.12 + 0.05 * math.sin(t * 14); av = av.resize((int(av.width * s), int(av.height * s)), Image.LANCZOS)
        im.alpha_composite(av, (x - av.width // 2, AV_Y - av.height // 2))
        if hecho:
            e = emoji("crown", 70) if R_[i]["salva"] else emoji("skull", 70)
            im.alpha_composite(e, (x + 30, AV_Y - 100))
        P.texto(d, (x, AV_Y + 100), n.upper(), 38, BLANCO, stroke=6)
    # fuente del peligro arriba de la tapa, inclinada vertiendo
    if t < r["t_res"]:
        ang = -35 + 6 * math.sin(t * 6)
        f = emoji(cfg["fuente"], 210).rotate(ang, resample=Image.BICUBIC, expand=True)
        im.alpha_composite(f, ((TX0 + TX1) // 2 - f.width // 2 - 40, 560 - f.height // 2))
    P.texto(d, (TX0 + 150, TY0 - 160), cfg["nombre"], 64 if len(cfg["nombre"]) < 8 else 48, cfg["c1"], stroke=7)
    # el crack atrapado (con pánico) y el líquido encima
    lvl = nivel_de(r, t)
    tor = torso(g["torsos"][k])
    panico = 0.0 if (r["salva"] and t >= r["t_res"]) else min(1.0, 0.3 + lvl)
    entra = min(1.0, (t - r["t0"]) / T_ENTRA)
    dx = int(9 * panico * math.sin(t * 43)); ang = 2.5 * panico * math.sin(t * 23)
    tr = tor.rotate(ang, resample=Image.BICUBIC, expand=False)
    py = TY1 - tr.height - int((1 - entra) ** 2 * 900)
    if r["peligro"] == "hielo" and lvl > 0.6:
        tr = Image.blend(tr, Image.new("RGBA", tr.size, (150, 210, 255, 0)), 0.25); tr.putalpha(tor.getchannel("A"))
    im.alpha_composite(tr, ((TX0 + TX1) // 2 - tr.width // 2 + dx, py))
    sup_y = liquido(im, cfg, lvl, t, k * 7 + 1) or TY1
    d = ImageDraw.Draw(im, "RGBA")
    if t < r["t_res"] and t > r["t0"] + T_ENTRA:
        chorro(d, cfg, lvl, t, sup_y)
        if cfg["extra"] in ("honeybee",):
            for j in range(3):
                bx = W / 2 + 330 * math.sin(t * 2.3 + j * 2.1); by = 600 + 90 * math.sin(t * 3.1 + j)
                im.alpha_composite(emoji("honeybee", 90), (int(bx - 45), int(by - 45)))
    if t < r["t_res"] and lvl > 0.45 and not (r["salva"] and lvl < 0.2):       # globo de "HELP!"
        hx, hy = TX0 + 120, TY0 + 70
        d.rounded_rectangle((hx - 95, hy - 45, hx + 95, hy + 45), 30, fill=BLANCO + (255,), outline=(0, 0, 0, 255), width=5)
        d.polygon([(hx + 60, hy + 40), (hx + 110, hy + 90), (hx + 20, hy + 42)], fill=BLANCO + (255,))
        P.texto(d, (hx, hy + 2), "HELP!", 60, ROJO, stroke=0)
    sac = (t - r["t_res"]) if (t >= r["t_res"] and not r["salva"] and t - r["t_res"] < 0.5) else 0.0
    pecera(im, d, bool(r["salva"]) and t >= r["t_res"], sac)
    d = ImageDraw.Draw(im, "RGBA")
    n = max(0, CONT0 - int(max(0.0, t - r["t0"] - T_ENTRA) / T_PASO)) if t < r["t_res"] else (r["salva"] or 0)
    contador(d, n, n <= 3)
    if t >= r["t_res"]:                                                        # resultado
        dt = t - r["t_res"]; s = min(1.0, dt / 0.12)
        if r["salva"]:
            P.texto(d, (W // 2, 700), "SAVED!", int(130 * (0.6 + 0.4 * s)), VERDE, stroke=11)
            for j in range(10):
                a = j * 0.63; rr = 120 + dt * 700
                im.alpha_composite(emoji("crown", 60) if j % 5 == 0 else emoji("party_popper", 60) if j % 5 == 1 else emoji("gem_stone", 50),
                                   (int(W / 2 + math.cos(a) * rr - 30), int(1100 + math.sin(a) * rr - 30)))
        else:
            if dt < 0.25:
                rojo = Image.new("RGBA", (W, H), ROJO + (int(110 * (1 - dt / 0.25)),)); im.alpha_composite(rojo)
            if r["peligro"] == "mentos":                                       # la espuma revienta la tapa
                for j in range(16):
                    a = -math.pi * (j / 15); rr = 60 + dt * 900
                    x0, y0 = W / 2 + math.cos(a) * rr, TY0 - 40 + math.sin(a) * rr * 0.8
                    d.ellipse((x0 - 55, y0 - 55, x0 + 55, y0 + 55), fill=(250, 245, 235, 235))
                im.alpha_composite(emoji("collision", 260), (W // 2 - 130, TY0 - 260))
            sk = emoji("skull", int(220 * min(1, dt / 0.15 + 0.3)))
            im.alpha_composite(sk, (W // 2 - sk.width // 2, 1080 - sk.height // 2))
            P.texto(d, (W // 2, 700), "FAILED!", int(130 * (0.6 + 0.4 * s)), ROJO, stroke=11)
    return im.convert("RGB")


def audio(g, R_, dur):
    sr = M.SR; n = int(dur * sr); fx = np.zeros(n, np.float32)

    def add(t0, sig, v=1.0):
        a = int(t0 * sr)
        if sig is None or a >= n:
            return
        sig = sig if sig.ndim == 1 else sig.mean(1)
        b = min(n, a + len(sig)); fx[a:b] += sig[: b - a] * v
    for i, r in enumerate(R_):
        add(r["t0"], M.whoosh(0.4), 0.5)
        pasos = int((r["t_res"] - r["t0"] - T_ENTRA) / T_PASO + 0.01)
        for j in range(pasos):
            add(r["t0"] + T_ENTRA + j * T_PASO, M.pluck(440 * 2 ** (j / 12), 0.12), 0.7)
        if r["salva"]:
            add(r["t_res"], P.cargar("level_up_0", 0.8), 0.9)
            if i == len(R_) - 1 and "ronaldo" in g["jugadores"][i]:
                add(r["t_res"] + 0.2, P.cargar("siuuu_0", 0.9), 0.9)
        else:
            add(r["t_res"], P.cargar("explosion_0" if r["peligro"] == "mentos" else "fail_0", 0.8), 0.9)
    mu = P.musica(g, dur)
    return np.tanh((mu * 0.6 + fx) * 1.1) * 0.9, np.tanh(fx * 1.1) * 0.85


def main(guion):
    g = json.loads(Path(guion).read_text())
    out = ROOT / "salida" / g["id"]; out.mkdir(parents=True, exist_ok=True)
    R_, dur = linea(g)
    mudo = out / "mudo.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", str(mudo)], stdin=subprocess.PIPE)
    for f in range(int(round(dur * FPS))):
        p.stdin.write(np.asarray(cuadro(g, R_, f / FPS, dur), np.uint8).tobytes())
    p.stdin.close(); p.wait()
    con, solo = audio(g, R_, dur)
    M.mezclar(out, mudo, {"short.mp4": con, "short_solo_efectos.mp4": solo})
    print(out / "short.mp4", round(dur, 2), "s")


if __name__ == "__main__":
    main(sys.argv[1])
