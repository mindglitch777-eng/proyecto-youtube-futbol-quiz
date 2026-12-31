#!/usr/bin/env python3
"""
PAUSE CHALLENGE (31/12): copias fieles de la ola de "pausá en el momento justo" de fin de diciembre, pasadas a fútbol.

Fuente (fichas cuadro por cuadro hechas por Gemini, pipeline/datos/fichas_virales.json):
  - "Pause on 2027 🎆 Which Language Will You Get?" (hTeId9LdwZk): 26,8 M vistas en 3 días. 5,15 s en bucle perfecto. Arriba 3 líneas
    (NEW YEAR CHALLENGE / PAUSE on 2027 / Which language will you get?), al medio un 2027 gigante cuyo tercer dígito alterna 2↔7
    unas 8 veces por segundo, un reloj LED 23:59:59 y abajo una multitud festejando. Noche azul y violeta con dorado.
  - "Phone at 1%! Pause to Charge 🔋 Who Texted You?" (F9e7Y3ABxz8): 3,5 M. 5 s en bucle. Arriba 1% BATTERY / Pause to charge /
    Who will text you first?; un teléfono triste al 1 % con la silueta punteada del cargador; el cargador salta entre 5 lugares
    5 veces por segundo y solo en uno encaja. Violeta oscuro.
Lo que copiamos igual: duración, bucle, las 3 líneas de arriba, un objeto central gigante que cambia rápido, un solo estado correcto
y la pregunta para comentar. Lo que agregamos (fútbol): las caras reales de los cracks con gorritos de fiesta, y que al pausar en el
estado correcto TE TOCA un crack (foco en 2027; en el teléfono, el crack que te escribe). Dibujo vectorial con contorno negro grueso
(como los originales), hecho al doble de tamaño y achicado para que los bordes queden limpios.

    python3 render_pausa.py 2027|bateria SALIDA.mp4 [semilla]
"""
import json
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

import replicas_base as B

ROOT = B.ROOT
W, H, FPS = B.W, B.H, B.FPS
S = 2                                                   # se dibuja al doble y se achica (bordes limpios)
NEGRO = (14, 12, 24)
FUENTE = str(ROOT / "assets/fuentes/ArchivoBlack-Regular.ttf")
CRACKS = ["lionel_messi", "cristiano_ronaldo", "lamine_yamal", "neymar", "kylian_mbapp", "erling_haaland", "vin_cius_j_nior"]


def f(tam):
    return ImageFont.truetype(FUENTE, int(tam * S))


def texto(d, xy, s, tam, color=(255, 255, 255), borde=0, borde_col=NEGRO, anchor="mm"):
    d.text((xy[0] * S, xy[1] * S), s, font=f(tam), fill=color, stroke_width=int(borde * S), stroke_fill=borde_col, anchor=anchor)


def ajustar(s, tam, ancho):
    while tam > 20 and f(tam).getlength(s) > ancho * S:
        tam -= 2
    return tam


def lienzo(c1, c2):
    k = np.linspace(0, 1, H * S)[:, None, None]
    a = (np.array(c1, np.float32) * (1 - k) + np.array(c2, np.float32) * k).repeat(W * S, 1)
    return Image.fromarray(a.astype(np.uint8)).convert("RGBA")


def estrellas(d, rnd, n=90, y_max=0.6):
    for _ in range(n):
        x, y, r = rnd.uniform(0, W), rnd.uniform(0, H * y_max), rnd.choice([1.5, 2, 2.5, 3.5])
        d.ellipse([(x - r) * S, (y - r) * S, (x + r) * S, (y + r) * S], fill=(255, 250, 220, rnd.randint(150, 255)))


def ciudad(d, rnd, y0, col, ventana=(255, 214, 90)):
    x = -20
    while x < W:
        w = rnd.randint(70, 150)
        h = rnd.randint(160, 460)
        d.rectangle([x * S, (y0 - h) * S, (x + w) * S, H * S], fill=col, outline=NEGRO, width=4 * S)
        for vy in range(int(y0 - h + 24), int(y0 - 10), 34):
            for vx in range(int(x + 14), int(x + w - 18), 26):
                if rnd.random() < 0.45:
                    d.rectangle([vx * S, vy * S, (vx + 12) * S, (vy + 16) * S], fill=ventana)
        x += w - 4


def fuegos(d, rnd, n=4, y_max=0.42):
    for _ in range(n):
        cx, cy = rnd.uniform(120, W - 120), rnd.uniform(H * 0.30, H * y_max)
        col = rnd.choice([(255, 90, 120), (90, 220, 255), (255, 214, 90), (140, 255, 140)])
        for k in range(16):
            a = k * math.pi / 8
            r1, r2 = 20, rnd.uniform(70, 110)
            d.line([((cx + r1 * math.cos(a)) * S, (cy + r1 * math.sin(a)) * S), ((cx + r2 * math.cos(a)) * S, (cy + r2 * math.sin(a)) * S)],
                   fill=col, width=5 * S)


def cabeza(clave, ancho, rnd):
    import motor_stop as MS
    tor = MS.indice()[0]
    rutas = tor[clave]
    return MS.cabeza(rnd.choice(rutas), ancho)[0]


def gorrito(im):
    """Un gorrito de fiesta (cono a rayas) encima de una cabeza recortada."""
    w = im.width
    capa = Image.new("RGBA", (w, im.height + int(w * 0.7)), (0, 0, 0, 0))
    capa.alpha_composite(im, (0, int(w * 0.7)))
    d = ImageDraw.Draw(capa)
    a = np.asarray(im)[:, :, 3] > 80
    top = int(np.where(a.any(1))[0][0]) + int(w * 0.7)
    cx = w / 2
    base = top + w * 0.08
    pts = [(cx - w * 0.22, base), (cx + w * 0.22, base), (cx + w * 0.04, base - w * 0.62)]
    d.polygon(pts, fill=(255, 70, 110), outline=NEGRO, width=max(3, w // 40))
    for k in (0.25, 0.5):
        y = base - w * 0.62 * k
        hw = w * 0.22 * (1 - k)
        d.line([(cx - hw + w * 0.04 * k, y), (cx + hw + w * 0.04 * k, y)], fill=(255, 220, 60), width=max(4, w // 22))
    d.ellipse([cx + w * 0.04 - w * 0.06, base - w * 0.62 - w * 0.06, cx + w * 0.04 + w * 0.06, base - w * 0.62 + w * 0.06], fill=(255, 220, 60),
              outline=NEGRO, width=max(2, w // 60))
    return capa


def achicar(im):
    return im.resize((W, H), Image.LANCZOS)


def escribir(salida, cuadros, secuencia, dur, bpm, mez_extra=None):
    """cuadros: imágenes distintas ya achicadas; secuencia: índice por cuadro de video."""
    salida = Path(salida)
    salida.parent.mkdir(parents=True, exist_ok=True)
    mudo = salida.with_name(salida.stem + "_mudo.mp4")
    v = B.Video(mudo)
    crudos = [np.asarray(c.convert("RGB"), np.uint8).tobytes() for c in cuadros]
    for i in secuencia:
        v.p.stdin.write(crudos[i])
    v.cerrar()
    m = B.Mezcla(dur)
    for t, sig, vol in (mez_extra or []):
        m.add(t, sig, vol)
    m.unir(mudo, salida, bpm, beat_vol=0.9)
    return salida


# =========================================================================================== PAUSE on 2027
def guion_2027(semilla=None):
    r = random.Random(semilla)
    cracks = r.sample(CRACKS, 5)
    return dict(tipo="2027", semilla=semilla, cracks=cracks, falso=r.choice(["2077", "2017", "2072"]),
                pregunta=r.choice(["Which star will be your teammate?", "Who will win the 2027 Ballon d'Or?", "Who will you play with in 2027?"]),
                bpm=r.choice([140, 150]), hz=r.choice([7.5, 10]))


def render_2027(g, salida):
    rnd = random.Random(g["semilla"] or 7)
    base = lienzo((11, 14, 47), (31, 27, 78))
    d = ImageDraw.Draw(base)
    estrellas(d, rnd)
    fuegos(d, rnd)
    ciudad(d, rnd, 1500, (40, 34, 96))
    # textos de arriba (como el original: caja oscura + 2 líneas blancas)
    tw = f(40).getlength("NEW YEAR CHALLENGE") / S
    d.rounded_rectangle([(W / 2 - tw / 2 - 26) * S, 240 * S, (W / 2 + tw / 2 + 26) * S, 300 * S], 16 * S, fill=(0, 0, 0, 140))
    texto(d, (W / 2, 270), "NEW YEAR CHALLENGE", 40, (255, 255, 255))
    texto(d, (W / 2, 370), "PAUSE on 2027", ajustar("PAUSE on 2027", 96, 980), (255, 255, 255), 6)
    texto(d, (W / 2, 465), g["pregunta"], ajustar(g["pregunta"], 50, 980), (255, 255, 255), 4)
    # reloj LED
    d.rounded_rectangle([(W / 2 - 250) * S, 1020 * S, (W / 2 + 250) * S, 1140 * S], 22 * S, fill=(18, 10, 14), outline=NEGRO, width=8 * S)
    texto(d, (W / 2, 1082), "23:59:59", 92, (255, 50, 50))
    # grúa con gancho que sostiene el último dígito
    ft = f(300)
    gx = W / 2 * S + ft.getlength("2027") / 2 - ft.getlength("7") / 2
    for xx in range(int(W * 0.55), W + 40, 46):              # brazo de la grúa (reticulado)
        d.line([(xx * S, 560 * S), ((xx + 46) * S, 560 * S)], fill=(255, 190, 40), width=10 * S)
        d.line([(xx * S, 560 * S), ((xx + 23) * S, 530 * S), ((xx + 46) * S, 560 * S)], fill=(255, 190, 40), width=6 * S)
    d.line([(W * 0.55 * S, 530 * S), ((W + 40) * S, 530 * S)], fill=(255, 190, 40), width=8 * S)
    d.line([(gx, 560 * S), (gx, 650 * S)], fill=(30, 30, 30), width=5 * S)
    d.arc([gx - 22 * S, 640 * S, gx + 22 * S, 684 * S], 200, 520, fill=(210, 210, 220), width=8 * S)
    # cracks con gorrito abajo (la "multitud")
    caras = [gorrito(cabeza(c, 175 * S, rnd)) for c in g["cracks"]]
    xs = [W * (k + 0.5) / len(caras) for k in range(len(caras))]

    def numero(dig):
        capa = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
        dd = ImageDraw.Draw(capa)
        txt = g["falso"][:2] + dig + "7" if dig in "27" else g["falso"]
        ft = f(300)
        x0 = W / 2 * S - ft.getlength("2027") / 2
        for i, ch in enumerate(txt):
            cx = x0 + ft.getlength("2027"[:i]) + ft.getlength("2") / 2
            dy = 30 * S if i == 3 else 0                       # el último cuelga de la grúa
            dd.text((cx + 12 * S, 820 * S + dy + 16 * S), ch, font=ft, fill=(0, 0, 0, 120), anchor="mm")
            dd.text((cx, 820 * S + dy), ch, font=ft, fill=(255, 202, 40), stroke_width=12 * S, stroke_fill=NEGRO, anchor="mm")
        return capa

    def cuadro(es_bueno, foco, t):
        im = base.copy()
        im.alpha_composite(numero("2" if es_bueno else g["falso"][2]))
        dd = ImageDraw.Draw(im)
        for k, c in enumerate(caras):
            bote = 10 * math.sin(t * 7 + k * 1.3)
            x = xs[k]
            y = 1665 + bote
            if k == foco:
                dd.ellipse([(x - 120) * S, (y - 150) * S, (x + 120) * S, (y + 110) * S], fill=(255, 240, 150, 90))
            im.alpha_composite(c, (int(x * S - c.width / 2), int(y * S - c.height / 2 - 30 * S)))
        if es_bueno:
            texto(dd, (xs[foco], 1500), B.nombre(g["cracks"][foco]), 44, (255, 220, 60), 5)
        return achicar(im)

    dur = 5.15
    n = int(dur * FPS)
    paso = FPS / g["hz"]
    cuadros, idx, seq = [], {}, []
    for fr in range(n):
        t = fr / FPS
        bueno = int(fr / paso) % 2 == 0
        foco = int(t * 2.2) % len(caras)                          # el foco recorre a los cracks (2 por segundo)
        fase = round((t * 7) % (2 * math.pi), 1)                  # el bote de las cabezas se repite: se reusan cuadros
        k = (bueno, foco, fase)
        if k not in idx:
            idx[k] = len(cuadros)
            cuadros.append(cuadro(bueno, foco, t))
        seq.append(idx[k])
    return escribir(salida, cuadros, seq, dur, g["bpm"], [(0.0, B.golpe(0.2), 0.6)])


# =========================================================================================== 1% BATTERY
def guion_bateria(semilla=None):
    r = random.Random(semilla)
    cracks = r.sample(CRACKS, 5)
    msgs = ["happy new year bro ⚽", "u coming to training?", "nice goal yesterday", "send me ur jersey", "1v1 tomorrow?"]
    return dict(tipo="bateria", semilla=semilla, cracks=cracks, mensajes=r.sample(msgs, 5),
                pregunta=r.choice(["Which star will text you first?", "Who will text you first?"]), bpm=r.choice([112, 116]))


def render_bateria(g, salida):
    rnd = random.Random(g["semilla"] or 3)
    base = lienzo((26, 11, 46), (42, 25, 62))
    d = ImageDraw.Draw(base)
    estrellas(d, rnd, 60, 0.5)
    ciudad(d, rnd, 1560, (50, 32, 78), ventana=(255, 200, 120))
    tw = f(38).getlength("1% BATTERY") / S
    d.rounded_rectangle([(W / 2 - tw / 2 - 24) * S, 240 * S, (W / 2 + tw / 2 + 24) * S, 300 * S], 14 * S, fill=(250, 204, 21))
    texto(d, (W / 2, 270), "1% BATTERY", 38, NEGRO)
    texto(d, (W / 2, 370), "Pause to charge", ajustar("Pause to charge", 92, 980), (255, 255, 255), 6)
    texto(d, (W / 2, 465), g["pregunta"], ajustar(g["pregunta"], 50, 980), (250, 204, 21), 4)
    # teléfono
    px0, py0, px1, py1 = W / 2 - 210, 560, W / 2 + 210, 1330
    pantalla = (px0 + 26, py0 + 60, px1 - 26, py1 - 60)
    puerto = (W / 2, py1)
    caras = [cabeza(c, 120 * S, rnd) for c in g["cracks"]]
    posiciones = [(W * 0.20, 1480), (W * 0.82, 1560), (W * 0.50, 1640), (W * 0.80, 1380), None]   # None = enchufado
    fila = [cabeza(c, 150 * S, rnd) for c in g["cracks"]]

    def cargador(d2, x, y, enchufado):
        # cable grueso + conector blanco grande con contorno negro (como el original)
        d2.line([(x * S, (y + 150) * S), (x * S, (y + 700) * S)], fill=NEGRO, width=34 * S)
        d2.line([(x * S, (y + 150) * S), (x * S, (y + 700) * S)], fill=(245, 245, 245), width=22 * S)
        d2.rounded_rectangle([(x - 62) * S, (y + 30) * S, (x + 62) * S, (y + 170) * S], 22 * S, fill=(250, 250, 250), outline=NEGRO,
                             width=9 * S)
        d2.rounded_rectangle([(x - 30) * S, (y - 30) * S, (x + 30) * S, (y + 34) * S], 6 * S, fill=(200, 200, 210), outline=NEGRO,
                             width=7 * S)

    def cuadro(pos, quien):
        im = base.copy()
        dd = ImageDraw.Draw(im)
        enchufado = posiciones[pos] is None
        dd.rounded_rectangle([px0 * S, py0 * S, px1 * S, py1 * S], 60 * S, fill=(30, 30, 40), outline=NEGRO, width=12 * S)
        dd.rounded_rectangle([pantalla[0] * S, pantalla[1] * S, pantalla[2] * S, pantalla[3] * S], 30 * S,
                             fill=(30, 200, 110) if enchufado else (60, 60, 80))
        if enchufado:
            texto(dd, (W / 2, 720), "CHARGING", 50, (255, 255, 255), 4)
            dd.polygon([((W / 2 - 30) * S, 770 * S), ((W / 2 + 40) * S, 770 * S), ((W / 2) * S, 840 * S), ((W / 2 + 30) * S, 840 * S),
                        ((W / 2 - 40) * S, 930 * S), ((W / 2 - 10) * S, 850 * S), ((W / 2 - 50) * S, 850 * S)], fill=(255, 230, 60),
                       outline=NEGRO, width=4 * S)
            # notificación del crack que te escribe
            bx0, by0, bx1, by1 = pantalla[0] - 60, 960, pantalla[2] + 60, 1190
            dd.rounded_rectangle([bx0 * S, by0 * S, bx1 * S, by1 * S], 26 * S, fill=(255, 255, 255), outline=NEGRO, width=5 * S)
            c = caras[quien]
            im.alpha_composite(c, (int((bx0 + 18) * S), int((by0 + 115) * S - c.height / 2)))
            texto(dd, (bx0 + 160, by0 + 62), B.nombre(g["cracks"][quien]), 42, NEGRO, anchor="lm")
            msg = g["mensajes"][quien].replace(" ⚽", "")
            texto(dd, (bx0 + 160, by0 + 150), msg, ajustar(msg, 36, bx1 - bx0 - 180), (60, 60, 70), anchor="lm")
        else:
            # batería roja al 1 % y carita triste
            bx, by = W / 2, 760
            dd.rounded_rectangle([(bx - 90) * S, (by - 44) * S, (bx + 80) * S, (by + 44) * S], 14 * S, outline=(255, 255, 255), width=8 * S)
            dd.rectangle([(bx + 82) * S, (by - 16) * S, (bx + 98) * S, (by + 16) * S], fill=(255, 255, 255))
            dd.rectangle([(bx - 78) * S, (by - 32) * S, (bx - 66) * S, (by + 32) * S], fill=(255, 50, 50))
            texto(dd, (W / 2, 860), "1%", 80, (255, 70, 70), 4)
            fx, fy = W / 2, 1060
            dd.ellipse([(fx - 50) * S, (fy - 40) * S, (fx - 26) * S, (fy - 10) * S], fill=(255, 255, 255))
            dd.ellipse([(fx + 26) * S, (fy - 40) * S, (fx + 50) * S, (fy - 10) * S], fill=(255, 255, 255))
            dd.arc([(fx - 60) * S, (fy + 30) * S, (fx + 60) * S, (fy + 110) * S], 200, 340, fill=(255, 255, 255), width=10 * S)
        # silueta punteada del cargador debajo del puerto
        sx, sy = puerto[0], puerto[1] + 8
        for k in range(0, 360, 24):
            pass
        for yy in range(int(sy), int(sy + 120), 22):
            dd.line([((sx - 46) * S, yy * S), ((sx - 46) * S, (yy + 11) * S)], fill=(255, 255, 255), width=5 * S)
            dd.line([((sx + 46) * S, yy * S), ((sx + 46) * S, (yy + 11) * S)], fill=(255, 255, 255), width=5 * S)
        for xx in range(int(sx - 46), int(sx + 46), 22):
            dd.line([(xx * S, (sy + 120) * S), ((xx + 11) * S, (sy + 120) * S)], fill=(255, 255, 255), width=5 * S)
        for k, c in enumerate(fila):                              # los cracks miran abajo, ansiosos (la "multitud" del original)
            cx = W * (k + 0.5) / len(fila)
            if enchufado and k == quien:
                dd.ellipse([(cx - 110) * S, (1750 - 120) * S, (cx + 110) * S, (1750 + 100) * S], fill=(255, 240, 150, 110))
            im.alpha_composite(c, (int(cx * S - c.width / 2), int(1750 * S - c.height / 2)))
        x, y = (puerto[0], puerto[1] + 26) if enchufado else posiciones[pos]
        cargador(dd, x, y, enchufado)
        return achicar(im)

    dur = 5.0
    n = int(dur * FPS)
    cuadros, idx, seq = [], {}, []
    orden = [0, 3, 1, 4, 2]                               # 5 lugares por segundo; el 4 (enchufado) una vez por segundo
    for fr in range(n):
        t = fr / FPS
        pos = orden[int(t * 5) % 5]
        quien = int(t) % 5                                # cada vez que encaja te escribe otro crack
        k = (pos, quien if posiciones[pos] is None else 0)
        if k not in idx:
            idx[k] = len(cuadros)
            cuadros.append(cuadro(pos, quien))
        seq.append(idx[k])
    return escribir(salida, cuadros, seq, dur, g["bpm"], [(0.0, B.golpe(0.2), 0.6)])


GUIONES = {"2027": guion_2027, "bateria": guion_bateria}
RENDERS = {"2027": render_2027, "bateria": render_bateria}

if __name__ == "__main__":
    tipo, out = sys.argv[1], sys.argv[2]
    g = GUIONES[tipo](int(sys.argv[3]) if len(sys.argv) > 3 else None)
    print(json.dumps(g, ensure_ascii=False))
    RENDERS[tipo](g, out)
