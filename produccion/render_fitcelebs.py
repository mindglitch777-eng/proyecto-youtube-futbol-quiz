#!/usr/bin/env python3
"""
FIT ALL CELEBS (23/12, pedido del CEO: "muchos formatos virales de stop"). Copia la mecánica de "Can Anyone Solve This? Fit All
IShowSpeed Stars" (6,3 M en 24 h, 20/12) y de los Fit All de RyukX (3,0 M) y GoalOrvion (2,0 M) con lo que mejor rinde en el
canal: HEAD FIT (1,7x la mediana) + una celebridad (1,5x).
Un crack sin cabeza abajo; arriba gira un anillo de cabezas: la suya y las de Speed, MrBeast y Khaby. Hay que pausar cuando
SU cabeza cae justo en el cuello. Al final del loop encaja (PERFECT FIT) y el video vuelve a empezar.
Hecho solo con código (PIL + numpy + ffmpeg).
Uso:  python3 render_fitcelebs.py SALIDA.mp4 [semilla]   ·   modo fábrica: python3 render_fitcelebs.py guion.json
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
USADOS = ROOT / "guiones/fitcelebs_usados.json"
FONDOS = ROOT / "assets/fondos"
ESTADIOS_LIMPIOS = [0, 6]                           # los demás estadios tienen marca de agua (ver FONDOS_LIMPIOS en fabrica.py)

ESTRELLAS = ["cristiano_ronaldo", "lionel_messi", "lamine_yamal", "neymar"] * 2 + ["erling_haaland", "jude_bellingham"]   # sin Mbappé (0,32x)
OTROS_CRACKS = ["cristiano_ronaldo", "lionel_messi", "lamine_yamal", "neymar", "erling_haaland", "jude_bellingham"]
TITULOS = ["Fit {a}'s head 🛑 {c} is everywhere 😂", "Only 1% can fit {a} 🎯 {c} edition",
           "Can anyone solve this? Fit {a} 😱🛑", "{a} lost his head… {c} took it? 😂🛑"]
CELEB_TITULO = {"ishowspeed": "IShowSpeed", "mrbeast": "MrBeast", "khaby_lame": "Khaby Lame"}
CARA = 165
CUELLO = (540, 1210)                        # donde tiene que caer el mentón


# ---------------------------------------------------------------- guion
def guion_nuevo(semilla=None, usados=None):
    """usados: firmas ya salidas (la fábrica pasa las suyas, guardadas en variedad.json); si no, el archivo local."""
    rnd = random.Random(semilla)
    if usados is None:
        usados = set(json.loads(USADOS.read_text())) if USADOS.exists() else set()
    for _ in range(300):
        est = rnd.choice(ESTRELLAS)
        n = rnd.choice([6, 8, 8])
        señ = []
        for i in range(n - 1):                                              # mayoría celebridades, 1-2 cracks de señuelo
            if rnd.random() < 0.72:
                señ.append(rnd.choice(B.CELEBRIDADES))
            else:
                señ.append(rnd.choice([c for c in OTROS_CRACKS if c != est]))
        if not any(s in B.CELEBRIDADES for s in señ):
            señ[0] = "ishowspeed"
        cabezas = [{"clave": est, "archivo": None}] + [{"clave": s, "archivo": rnd.choice(B.LIMPIOS[s])} for s in señ]
        orden = list(range(n)); rnd.shuffle(orden)
        g = {"estrella": est, "archivo": rnd.choice(B.LIMPIOS[est]), "cabezas": [cabezas[i] for i in orden],
             "real": orden.index(0), "vueltas": rnd.choice([3, 3, 4]), "sentido": rnd.choice([1, -1]),
             "dur": round(rnd.uniform(6.0, 7.0), 2), "estadio": rnd.choice(ESTADIOS_LIMPIOS), "bpm": rnd.choice([118, 124, 130]),
             "semilla": rnd.randrange(10 ** 6)}
        g["cabezas"][g["real"]]["archivo"] = g["archivo"]
        firma = "|".join([est, str(n), str(g["estadio"])] + [c["clave"] for c in g["cabezas"]])
        if firma not in usados:
            g["firma"] = firma
            celebs = [c["clave"] for c in g["cabezas"] if c["clave"] in CELEB_TITULO]
            cel = max(set(celebs), key=celebs.count)                       # el título nombra a la celebridad que más aparece
            g["titulo"] = rnd.choice(TITULOS).format(a=B.nombre(est).title(), c=CELEB_TITULO[cel])
            return g
    raise RuntimeError("no quedan combinaciones nuevas")


def marcar_usado(g):
    usados = json.loads(USADOS.read_text()) if USADOS.exists() else []
    usados.append(g["firma"]); USADOS.parent.mkdir(exist_ok=True); USADOS.write_text(json.dumps(usados, indent=0))


# ---------------------------------------------------------------- recortes
def cuerpo_sin_cabeza(archivo):
    """El torso con la cabeza borrada a la altura del cuello (corte suave). Devuelve imagen y posición en pantalla."""
    r = B.Recorte(archivo, cara_px=CARA)
    im = r.im.copy()
    a = np.asarray(im.getchannel("A"), np.float32)
    y = np.arange(r.h, dtype=np.float32)[:, None]
    corte = r.menton + 0.08 * (r.menton - r.ojos)
    a = a * np.clip((y - corte) / 10, 0, 1)
    im.putalpha(Image.fromarray(a.astype(np.uint8)))
    x = CUELLO[0] - r.cx; yy = CUELLO[1] - corte
    return im, (int(x), int(yy)), r


def cabeza(archivo):
    """Solo la cabeza (del tope al mentón + un poco de cuello), con el punto del mentón."""
    r = B.Recorte(archivo, cara_px=CARA)
    top = max(0, int(r.tope - 0.08 * r.cara)); bot = int(r.menton + 0.1 * (r.menton - r.ojos))
    x0 = max(0, int(r.cx - 0.95 * r.cara)); x1 = min(r.w, int(r.cx + 0.95 * r.cara))
    im = r.im.crop((x0, top, x1, bot))
    a = np.asarray(im.getchannel("A"), np.float32)
    h = im.height
    fade = np.clip((h - np.arange(h, dtype=np.float32)) / 12, 0, 1)[:, None]
    im.putalpha(Image.fromarray((a * fade).astype(np.uint8)))
    return im, (r.cx - x0, r.menton - top)


# ---------------------------------------------------------------- render
def render(g, salida):
    salida = Path(salida); salida.parent.mkdir(parents=True, exist_ok=True)
    fondo = Image.open(FONDOS / f"estadio_{g['estadio']}.jpg").convert("RGB")
    k = max(W / fondo.width, H / fondo.height)
    fondo = fondo.resize((int(fondo.width * k) + 1, int(fondo.height * k) + 1)).crop((0, 0, W, H))
    fondo = ImageEnhance.Brightness(fondo.filter(ImageFilter.GaussianBlur(6))).enhance(0.6)

    cuerpo, pos_c, rc = cuerpo_sin_cabeza(g["archivo"])
    cabezas = [cabeza(c["archivo"]) for c in g["cabezas"]]
    n = len(cabezas)
    R = 355
    centro = (CUELLO[0], CUELLO[1] - R)                                  # el punto más bajo del anillo es el cuello
    dur, T_FIT = g["dur"], 0.7
    vueltas, sentido = g["vueltas"], g["sentido"]
    paso = 2 * math.pi / n
    # ángulo de la cabeza i: base + i*paso + giro(t); la real (índice g["real"]) termina abajo (pi/2) justo en t = dur
    base = math.pi / 2 - g["real"] * paso

    def giro(t):
        u = min(1, t / dur)
        e = u - math.sin(2 * math.pi * u) / (2 * math.pi) * 0.85                # lento-rápido-lento: tres pasadas a distinta velocidad
        return sentido * (2 * math.pi * vueltas) * (e - 1)

    total = dur + T_FIT
    mez = B.Mezcla(total)
    video = B.Video(salida.with_name(salida.stem + "_mudo.mp4"))
    pasadas = []
    prev = None
    for f in range(int(total * FPS)):
        t = f / FPS
        th = giro(min(t, dur))
        im = fondo.copy().convert("RGBA")
        dr = ImageDraw.Draw(im)
        # aro guía
        dr.ellipse([centro[0] - R, centro[1] - R, centro[0] + R, centro[1] + R], outline=(255, 255, 255, 90), width=4)
        im.alpha_composite(cuerpo, pos_c)
        # marca del cuello
        if t < dur:
            dr.ellipse([CUELLO[0] - 26, CUELLO[1] - 10, CUELLO[0] + 26, CUELLO[1] + 10], outline=(255, 220, 0), width=5)
        orden = sorted(range(n), key=lambda i: math.sin(base + i * paso + th))  # las de abajo se dibujan arriba
        for i in orden:
            a = base + i * paso + th
            x = centro[0] + R * math.cos(a); y = centro[1] + R * math.sin(a)
            img, (mx, my) = cabezas[i]
            esc = 0.86 + 0.14 * (math.sin(a) + 1) / 2
            if esc != 1:
                img = img.resize((max(1, int(img.width * esc)), max(1, int(img.height * esc))), Image.BILINEAR)
                mx, my = mx * esc, my * esc
            im.alpha_composite(img, (int(x - mx), int(y - my)))
        # la cabeza real pasa por el cuello: anotar para el sonido
        ar = (base + g["real"] * paso + th) % (2 * math.pi)
        cerca = abs(ar - math.pi / 2) < 0.12
        if cerca and not prev and t < dur - 0.2:
            pasadas.append(t)
        prev = cerca
        # textos
        nom = B.nombre(g["estrella"])
        B.texto(dr, (W // 2, 140), f"FIT {nom}'S HEAD", B.ajustar(f"FIT {nom}'S HEAD", 118, 1000), (255, 220, 0), 9)
        if t < dur:
            B.texto(dr, (W // 2, 250), "PAUSE WHEN IT FITS", 66, (255, 255, 255), 7)
        else:
            u = (t - dur) / T_FIT
            if u < 0.25:
                fl = Image.new("RGBA", (W, H), (255, 255, 255, int(180 * (1 - u / 0.25))))
                im.alpha_composite(fl)
            B.texto(dr, (W // 2, 1690), "PERFECT FIT!", int(110 + 20 * B.resorte(min(1, u * 2))), (80, 255, 110), 10)
            B.check(dr, CUELLO[0] + 190, CUELLO[1] - 120, 44)
        video.cuadro(im)
    video.cerrar()

    for t0 in pasadas:
        mez.add(t0, B.pluck(880, 0.18, 0.3), 0.9)
    k = 0.0
    while k < dur:                                                       # tic de la ruleta, cada vez más rápido en el medio
        mez.add(k, B.golpe(0.05), 0.25)
        u = k / dur
        k += 0.22 - 0.14 * math.sin(math.pi * u)
    mez.add(dur, B.ding(0.9), 0.9)
    mez.add(dur, B.meme("crowd_cheer_0.mp3", 0.5), 0.7)
    mez.unir(salida.with_name(salida.stem + "_mudo.mp4"), salida, g["bpm"], beat_vol=0.7)
    return salida


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1].endswith(".json"):          # modo fábrica: python3 render_x.py guion.json
        g = json.loads(Path(sys.argv[1]).read_text())
        out = ROOT / "salida" / g["id"] / "short.mp4"
        render(g, out)
        print(out)
        sys.exit(0)
    out = sys.argv[1] if len(sys.argv) > 1 else "salida/fitcelebs_prueba.mp4"
    sem = int(sys.argv[2]) if len(sys.argv) > 2 else None
    g = guion_nuevo(sem)
    print(json.dumps({k: v for k, v in g.items() if k != "cabezas"}, ensure_ascii=False))
    render(g, out)
