#!/usr/bin/env python3
"""
CARA REAL (23/12, ola de fin de diciembre: "Find Ronaldo, Speed & Arda Güler" 4,3 M · "Find Neymar" 3,6 M ·
"Find Ronaldo, Ronaldinho & Yamal" 2,3 M en 32 h · 4 canales chicos, ~14 M en 10 días).
Grilla de 16 (o 25) caras del mismo jugador deformadas con efectos graciosos: solo UNA es la real. Un marco rojo salta de
casilla en casilla cada vez más rápido y el que mira pausa cuando cae en la real; se revela con círculo y flecha.
3 rondas: dos cracks y al final una celebridad (Speed / MrBeast / Khaby). Hecho solo con código (PIL + numpy + ffmpeg).
Uso:  python3 render_carareal.py SALIDA.mp4 [semilla]   ·   modo fábrica: python3 render_carareal.py guion.json
"""
import json
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import replicas_base as B

ROOT = B.ROOT
W, H, FPS = B.W, B.H, B.FPS
USADOS = ROOT / "guiones/carareal_usados.json"

CRACKS = ["cristiano_ronaldo", "lionel_messi", "lamine_yamal", "neymar", "kylian_mbapp", "erling_haaland", "jude_bellingham"]
FONDOS = [((46, 140, 62), (30, 100, 44)), ((26, 92, 170), (16, 60, 120)), ((150, 40, 160), (100, 24, 110)),
          ((230, 120, 20), (180, 80, 10)), ((20, 20, 24), (40, 40, 48)), ((200, 30, 50), (140, 16, 30))]
EFECTOS = ["ojos", "boca", "chupado", "remolino", "ancho", "alto", "onda", "espejo_i", "espejo_d", "nariz", "cabezon", "aplastado"]
TITULOS = ["Can you find the REAL {a}, {b} & {c}? 👀🔥", "Find {a}, {b} & {c}! Only 1% get all 3 😱",
           "Find the real {a} 👀 Round 3 is {c}…", "Only one is the real {a} 🔍 Can you find all 3?"]


# ---------------------------------------------------------------- guion
def guion_nuevo(semilla=None, usados=None):
    """usados: firmas ya salidas (la fábrica pasa las suyas, guardadas en variedad.json); si no, el archivo local."""
    rnd = random.Random(semilla)
    if usados is None:
        usados = set(json.loads(USADOS.read_text())) if USADOS.exists() else set()
    for _ in range(300):
        a, b = rnd.sample(CRACKS, 2)
        c = rnd.choice(B.CELEBRIDADES)
        n = rnd.choice([4, 4, 4, 5])
        rondas = []
        for k in (a, b, c):
            ef = [rnd.choice(EFECTOS) for _ in range(n * n)]
            rondas.append({"clave": k, "archivo": rnd.choice(B.LIMPIOS[k]), "real": rnd.randrange(n * n), "efectos": ef,
                           "semilla": rnd.randrange(10 ** 6)})
        g = {"rondas": rondas, "n": n, "fondo": rnd.randrange(len(FONDOS)), "t_busca": round(rnd.uniform(3.6, 4.4), 2),
             "bpm": rnd.choice([112, 120, 128]), "semilla": rnd.randrange(10 ** 6)}
        firma = "|".join([a, b, c, str(n), str(g["fondo"])] + [str(r["real"]) for r in rondas])
        if firma not in usados:
            g["firma"] = firma
            g["titulo"] = rnd.choice(TITULOS).format(a=B.nombre(a).title(), b=B.nombre(b).title(), c=B.nombre(c).title())
            return g
    raise RuntimeError("no quedan combinaciones nuevas")


def marcar_usado(g):
    usados = json.loads(USADOS.read_text()) if USADOS.exists() else []
    usados.append(g["firma"]); USADOS.parent.mkdir(exist_ok=True); USADOS.write_text(json.dumps(usados, indent=0))


# ---------------------------------------------------------------- caras
def cara_base(archivo, lado, bg):
    """Cuadrado de `lado` px con la cabeza centrada sobre un fondo liso (como una foto carnet)."""
    r = B.Recorte(archivo, cara_px=int(lado * 0.52))
    alto_cabeza = r.menton - r.tope
    cy = r.tope + alto_cabeza * 0.5
    x0, y0 = int(r.cx - lado / 2), int(cy - lado / 2)
    lienzo = Image.new("RGBA", (lado, lado), bg + (255,))
    lienzo.paste(r.im, (-x0, -y0), r.im)
    ojos = ((r.cx - x0) / lado, (r.ojos - y0) / lado)
    boca = ((r.cx - x0) / lado, (r.ojos + 0.62 * (r.menton - r.ojos) - y0) / lado)
    return lienzo.convert("RGB"), ojos, boca


def _remap(arr, fx, fy):
    """Muestreo bilineal: el pixel (y, x) toma el color de (fy, fx)."""
    h, w = arr.shape[:2]
    fx = np.clip(fx, 0, w - 1.001); fy = np.clip(fy, 0, h - 1.001)
    x0 = fx.astype(int); y0 = fy.astype(int); dx = (fx - x0)[..., None]; dy = (fy - y0)[..., None]
    a = arr[y0, x0]; b = arr[y0, x0 + 1]; c = arr[y0 + 1, x0]; d = arr[y0 + 1, x0 + 1]
    return (a * (1 - dx) * (1 - dy) + b * dx * (1 - dy) + c * (1 - dx) * dy + d * dx * dy).astype(np.uint8)


def _lupa(arr, cx, cy, rad, fuerza):
    """fuerza > 0 agranda lo que está en el círculo (ojos saltones), < 0 lo achica."""
    h, w = arr.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    dx, dy = xx - cx, yy - cy
    r = np.sqrt(dx * dx + dy * dy) / rad
    k = np.where(r < 1, 1 - fuerza * (1 - r) ** 2, 1.0)
    return _remap(arr, cx + dx * k, cy + dy * k)


def deformar(im, efecto, ojos, boca, rnd):
    arr = np.asarray(im).astype(np.float32)
    h, w = arr.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    ex, ey = ojos[0] * w, ojos[1] * h
    bx, by = boca[0] * w, boca[1] * h
    s = rnd.uniform(0.85, 1.15)
    if efecto == "ojos":
        d = w * 0.11
        out = _lupa(arr, ex - d, ey, w * 0.13, 0.55 * s)
        return Image.fromarray(_lupa(out.astype(np.float32), ex + d, ey, w * 0.13, 0.55 * s))
    if efecto == "boca":
        return Image.fromarray(_lupa(arr, bx, by, w * 0.2, 0.6 * s))
    if efecto == "nariz":
        return Image.fromarray(_lupa(arr, ex, (ey + by) / 2, w * 0.14, 0.7 * s))
    if efecto == "chupado":
        return Image.fromarray(_lupa(arr, ex, (ey + by) / 2, w * 0.36, -0.7 * s))
    if efecto == "cabezon":
        return Image.fromarray(_lupa(arr, ex, ey - h * 0.05, w * 0.42, 0.5 * s))
    if efecto == "remolino":
        cx, cy = ex, (ey + by) / 2
        dx, dy = xx - cx, yy - cy
        r = np.sqrt(dx * dx + dy * dy); R = w * 0.38
        ang = np.where(r < R, 1.6 * s * (1 - r / R) ** 2, 0)
        c, si = np.cos(ang), np.sin(ang)
        return Image.fromarray(_remap(arr, cx + dx * c - dy * si, cy + dx * si + dy * c))
    if efecto == "ancho":
        cx = ex
        return Image.fromarray(_remap(arr, cx + (xx - cx) / (1.35 * s), yy))
    if efecto == "alto":
        cy = (ey + by) / 2
        return Image.fromarray(_remap(arr, xx, cy + (yy - cy) / (1.32 * s)))
    if efecto == "aplastado":
        cy = (ey + by) / 2
        return Image.fromarray(_remap(arr, (xx - ex) * 0.85 + ex, cy + (yy - cy) * 1.35 * s))
    if efecto == "onda":
        return Image.fromarray(_remap(arr, xx + np.sin(yy / h * 6.3 * 2) * w * 0.035 * s, yy))
    if efecto in ("espejo_i", "espejo_d"):
        izq = efecto == "espejo_i"
        fx = np.where((xx < ex) if izq else (xx >= ex), xx, 2 * ex - xx)
        return Image.fromarray(_remap(arr, fx, yy))
    return im


# ---------------------------------------------------------------- render
def render(g, salida):
    rnd = random.Random(g["semilla"])
    salida = Path(salida); salida.parent.mkdir(parents=True, exist_ok=True)
    n = g["n"]; gap = 12 if n == 4 else 10
    lado = (W - 2 * 56 - (n - 1) * gap) // n
    ancho = n * lado + (n - 1) * gap
    X0, Y0 = (W - ancho) // 2, 470
    c1, c2 = FONDOS[g["fondo"]]
    fondo = Image.new("RGB", (W, H), c1)
    dfo = ImageDraw.Draw(fondo)
    for i in range(0, H, 120):                                         # franjas de cancha
        dfo.rectangle([0, i, W, i + 60], fill=c2)
    fondo = fondo.filter(ImageFilter.GaussianBlur(2))

    T_INTRO, T_REV, T_PASO = 0.35, 1.25, None
    t_busca = g["t_busca"]
    t_ronda = T_INTRO + t_busca + T_REV
    T_FIN = 1.4
    dur = 3 * t_ronda + T_FIN
    mez = B.Mezcla(dur)

    rondas = []
    for r in g["rondas"]:
        rr = random.Random(r["semilla"])
        base, ojos, boca = cara_base(r["archivo"], lado, (236, 236, 236))
        celdas = []
        for i in range(n * n):
            celdas.append(base if i == r["real"] else deformar(base, r["efectos"][i], ojos, boca, rr))
        # recorrido del marco rojo: saltos cada vez más rápidos, sin repetir casilla seguida; cae varias veces en la real
        saltos, t = [], 0.0
        pos = rr.randrange(n * n)
        while t < t_busca:
            u = t / t_busca
            paso = 0.36 - 0.27 * u
            saltos.append((t, pos)); t += paso
            nxt = pos
            while nxt == pos:
                nxt = r["real"] if rr.random() < 0.14 else rr.randrange(n * n)
            pos = nxt
        rondas.append(dict(celdas=celdas, saltos=saltos, real=r["real"], nombre=B.nombre(r["clave"])))

    video = B.Video(salida.with_name(salida.stem + "_mudo.mp4"))
    for f in range(int(dur * FPS)):
        t = f / FPS
        k = min(2, int(t // t_ronda))
        tl = t - k * t_ronda
        im = fondo.copy()
        dr = ImageDraw.Draw(im)
        if t >= 3 * t_ronda:                                           # cierre
            u = (t - 3 * t_ronda) / T_FIN
            B.texto(dr, (W // 2, 820), "HOW MANY DID", 120, (255, 255, 255), 9)
            B.texto(dr, (W // 2, 950), "YOU GET?", 120, (255, 220, 0), 9)
            B.texto(dr, (W // 2, 1110), "1, 2 OR 3? COMMENT", 74, (255, 255, 255), 7)
            video.cuadro(im); continue
        R = rondas[k]
        # cabecera
        B.texto(dr, (W // 2, 205), f"FIND {R['nombre']}", B.ajustar(f"FIND {R['nombre']}", 150, 980), (255, 220, 0), 10)
        B.texto(dr, (W // 2, 330), f"ROUND {k + 1}/3", 62, (255, 255, 255), 6)
        # grilla
        entra = B.suave(min(1, tl / T_INTRO))
        rev = tl >= T_INTRO + t_busca
        for i, c in enumerate(R["celdas"]):
            fila, col = divmod(i, n)
            x, y = X0 + col * (lado + gap), Y0 + fila * (lado + gap)
            if entra < 1:
                y += int((1 - entra) * (60 + 20 * fila))
            im.paste(c, (x, y))
            if rev and i != R["real"]:
                capa = Image.new("RGBA", (lado, lado), (0, 0, 0, 150))
                im.paste(capa, (x, y), capa)
            dr.ellipse([x + 6, y + 6, x + 52, y + 52], fill=(20, 20, 20))
            B.texto(dr, (x + 29, y + 29), str(i + 1), 30, (255, 255, 255), 0)
        tb = tl - T_INTRO
        if 0 <= tb < t_busca:                                          # marco rojo que salta
            pos = [p for (t0, p) in R["saltos"] if t0 <= tb][-1]
            fila, col = divmod(pos, n)
            x, y = X0 + col * (lado + gap), Y0 + fila * (lado + gap)
            dr.rectangle([x - 7, y - 7, x + lado + 7, y + lado + 7], outline=(255, 30, 30), width=11)
            yb = Y0 + n * (lado + gap) + 40                            # barra de tiempo
            dr.rounded_rectangle([90, yb, W - 90, yb + 34], 17, fill=(0, 0, 0))
            q = 1 - tb / t_busca
            dr.rounded_rectangle([96, yb + 6, 96 + int((W - 192) * q), yb + 28], 11,
                                 fill=(60, 220, 90) if q > 0.4 else (255, 170, 0) if q > 0.18 else (255, 50, 50))
            B.texto(dr, (W // 2, yb + 110), "PAUSE ON THE REAL ONE", 66, (255, 255, 255), 7)
        if rev:
            ur = min(1, (tl - T_INTRO - t_busca) / 0.3)
            fila, col = divmod(R["real"], n)
            x, y = X0 + col * (lado + gap), Y0 + fila * (lado + gap)
            cx, cy = x + lado // 2, y + lado // 2
            rad = int(lado * (0.95 - 0.25 * B.resorte(ur)))
            dr.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], outline=(255, 30, 30), width=12)
            yb = Y0 + n * (lado + gap) + 40
            B.texto(dr, (W // 2, yb + 60), f"#{R['real'] + 1} IS THE REAL {R['nombre']}", B.ajustar(f"#{R['real'] + 1} IS THE REAL {R['nombre']}", 78, 980),
                    (80, 255, 110), 8)
            B.check(dr, x + lado - 34, y + 34, 30)
        video.cuadro(im)
    video.cerrar()

    for k, R in enumerate(rondas):
        t0 = k * t_ronda
        mez.add(t0 + 0.05, B.whoosh(0.35, k), 0.5)
        for (ts, _) in R["saltos"]:
            mez.add(t0 + T_INTRO + ts, B.pluck(660 + 220 * (ts / t_busca), 0.12, 0.22), 0.8)
        mez.add(t0 + T_INTRO + t_busca, B.ding(0.9), 0.8)
        if k == 2:
            mez.add(t0 + T_INTRO + t_busca, B.meme("wow_0.mp3", 0.5), 1.0)
    mez.add(3 * t_ronda, B.meme("crowd_cheer_0.mp3", 0.5), 0.7)
    mez.unir(salida.with_name(salida.stem + "_mudo.mp4"), salida, g["bpm"], beat_vol=0.6)
    return salida


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1].endswith(".json"):          # modo fábrica: python3 render_x.py guion.json
        g = json.loads(Path(sys.argv[1]).read_text())
        out = ROOT / "salida" / g["id"] / "short.mp4"
        render(g, out)
        print(out)
        sys.exit(0)
    out = sys.argv[1] if len(sys.argv) > 1 else "salida/carareal_prueba.mp4"
    sem = int(sys.argv[2]) if len(sys.argv) > 2 else None
    g = guion_nuevo(sem)
    print(json.dumps({k: v for k, v in g.items() if k != "rondas"}, ensure_ascii=False))
    render(g, out)
