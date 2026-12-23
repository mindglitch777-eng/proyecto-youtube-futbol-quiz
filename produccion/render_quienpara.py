#!/usr/bin/env python3
"""
WHO STOPS HIM? (23/12, pedido del CEO: "muchos formatos virales de stop"). Copia la mecánica de "Who stops Neymar?" (8,2 M,
el STOP más visto del mes en el radar) y "Interactive Penalty Pick" (3,4 M en 27 h): elegís pausando y después se ve el resultado.
Cuatro cartas de arquero (Alisson, Buffon, Casillas, Courtois… y a veces una celebridad de arquero). Un marco rojo salta entre
las cartas cada vez más rápido: el que mira PAUSA para elegir su arquero. Después el crack le patea a cada uno: GOAL, GOAL,
GOAL… y uno solo la ataja. La carta sube o baja de rating. Hecho solo con código (PIL + numpy + ffmpeg).
Uso:  python3 render_quienpara.py SALIDA.mp4 [semilla]   ·   modo fábrica: python3 render_quienpara.py guion.json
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
USADOS = ROOT / "guiones/quienpara_usados.json"
FONDOS = ROOT / "assets/fondos"
ESTADIOS_LIMPIOS = [0, 6]                           # los demás estadios tienen marca de agua (ver FONDOS_LIMPIOS en fabrica.py)

ESTRELLAS = ["cristiano_ronaldo", "lionel_messi", "lamine_yamal", "neymar", "erling_haaland"]
ARQUEROS = {"alisson_becker": ["alisson_becker_0", "alisson_becker_1", "alisson_becker_2", "alisson_becker_3"],
            "gianluigi_buffon": ["gianluigi_buffon_0", "gianluigi_buffon_1", "gianluigi_buffon_3"],
            "iker_casillas": ["iker_casillas_0", "iker_casillas_3"],
            "thibaut_courtois": ["thibaut_courtois_0", "thibaut_courtois_3"]}
NOMBRES_GK = {"alisson_becker": "ALISSON", "gianluigi_buffon": "BUFFON", "iker_casillas": "CASILLAS", "thibaut_courtois": "COURTOIS"}
CARTAS = [((255, 214, 90), (190, 140, 30)), ((120, 220, 255), (40, 110, 190)), ((235, 235, 245), (150, 150, 170)),
          ((255, 120, 150), (170, 40, 80))]
TITULOS = ["Who stops {a}? 🧤 Pause and pick your keeper", "Only one keeper stops {a} 😱 Who is it?",
           "{a} vs 4 keepers 🧤 Who saves it?", "Pick the keeper who stops {a} 🛑🧤"]
CARD_W, CARD_H = 430, 560
POS = [(W // 2 - 235, 760), (W // 2 + 235, 760), (W // 2 - 235, 1360), (W // 2 + 235, 1360)]   # centro x, centro y de cada carta


# ---------------------------------------------------------------- guion
def guion_nuevo(semilla=None, usados=None):
    """usados: firmas ya salidas (la fábrica pasa las suyas, guardadas en variedad.json); si no, el archivo local."""
    rnd = random.Random(semilla)
    if usados is None:
        usados = set(json.loads(USADOS.read_text())) if USADOS.exists() else set()
    for _ in range(300):
        est = rnd.choice(ESTRELLAS)
        gks = list(ARQUEROS); rnd.shuffle(gks)
        cartas = [{"clave": k, "archivo": rnd.choice(ARQUEROS[k]), "rating": rnd.randint(86, 92)} for k in gks[:4]]
        if rnd.random() < 0.6:                                               # una celebridad de arquero (rating bajo)
            c = rnd.choice(B.CELEBRIDADES)
            cartas[rnd.randrange(4)] = {"clave": c, "archivo": rnd.choice(B.LIMPIOS[c]), "rating": rnd.randint(55, 70)}
        ataja = rnd.randrange(4)
        orden = [i for i in range(4) if i != ataja]; rnd.shuffle(orden); orden.append(ataja)
        g = {"estrella": est, "archivo": rnd.choice(B.LIMPIOS[est]), "cartas": cartas, "ataja": ataja, "orden": orden,
             "estadio": rnd.choice(ESTADIOS_LIMPIOS), "t_elige": round(rnd.uniform(3.2, 3.9), 2), "bpm": rnd.choice([118, 124, 130]),
             "semilla": rnd.randrange(10 ** 6)}
        firma = "|".join([est, str(ataja), str(g["estadio"])] + [c["clave"] for c in cartas])
        if firma not in usados:
            g["firma"] = firma
            g["titulo"] = rnd.choice(TITULOS).format(a=B.nombre(est).title())
            return g
    raise RuntimeError("no quedan combinaciones nuevas")


def marcar_usado(g):
    usados = json.loads(USADOS.read_text()) if USADOS.exists() else []
    usados.append(g["firma"]); USADOS.parent.mkdir(exist_ok=True); USADOS.write_text(json.dumps(usados, indent=0))


# ---------------------------------------------------------------- carta
def nombre_carta(clave):
    return NOMBRES_GK.get(clave) or B.nombre(clave)


def carta(c, paleta, rating):
    """Carta estilo FIFA: degradé, rating y GK arriba a la izquierda, torso del arquero y el nombre abajo."""
    c1, c2 = paleta
    im = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0))
    g = Image.new("RGBA", (CARD_W, CARD_H))
    gd = ImageDraw.Draw(g)
    for y in range(CARD_H):
        k = y / CARD_H
        gd.line([(0, y), (CARD_W, y)], fill=tuple(int(c1[j] * (1 - k) + c2[j] * k) for j in range(3)) + (255,))
    mask = Image.new("L", (CARD_W, CARD_H)); md = ImageDraw.Draw(mask)
    md.polygon([(40, 0), (CARD_W - 40, 0), (CARD_W, 50), (CARD_W, CARD_H - 90), (CARD_W // 2, CARD_H), (0, CARD_H - 90), (0, 50)], fill=255)
    im.paste(g, (0, 0), mask)
    an = B.ANCLAS.get(c["archivo"])
    r = B.Recorte(c["archivo"], cara_px=120) if an else B.Recorte(c["archivo"], alto=470)
    x = int(CARD_W * 0.58 - r.cx); y = int(150 - r.tope)
    capa = Image.new("RGBA", (CARD_W, CARD_H)); capa.paste(r.im, (x, y), r.im)
    a = np.asarray(capa.getchannel("A"), np.float32) * (np.asarray(mask, np.float32) / 255)
    yy = np.arange(CARD_H, dtype=np.float32)[:, None]
    a *= np.clip((CARD_H - 120 - yy) / 40, 0, 1)                       # se funde antes del nombre
    capa.putalpha(Image.fromarray(a.astype(np.uint8)))
    im.alpha_composite(capa)
    d = ImageDraw.Draw(im)
    B.texto(d, (74, 78), str(rating), 78, (30, 20, 10), 0)
    B.texto(d, (74, 140), "GK", 40, (30, 20, 10), 0)
    nom = nombre_carta(c["clave"])
    B.texto(d, (CARD_W // 2, CARD_H - 82), nom, B.ajustar(nom, 54, CARD_W - 60), (255, 255, 255), 6)
    md2 = ImageDraw.Draw(im)
    md2.polygon([(40, 0), (CARD_W - 40, 0), (CARD_W, 50), (CARD_W, CARD_H - 90), (CARD_W // 2, CARD_H), (0, CARD_H - 90), (0, 50)],
                outline=(255, 255, 255), width=6)
    return im


# ---------------------------------------------------------------- render
def render(g, salida):
    rnd = random.Random(g["semilla"])
    salida = Path(salida); salida.parent.mkdir(parents=True, exist_ok=True)
    fondo = Image.open(FONDOS / f"estadio_{g['estadio']}.jpg").convert("RGB")
    k = max(W / fondo.width, H / fondo.height)
    fondo = fondo.resize((int(fondo.width * k) + 1, int(fondo.height * k) + 1)).crop((0, 0, W, H))
    fondo = ImageEnhance.Brightness(fondo.filter(ImageFilter.GaussianBlur(7))).enhance(0.55).convert("RGBA")
    paletas = list(CARTAS); rnd.shuffle(paletas)
    cartas_ini = [carta(c, paletas[i], c["rating"]) for i, c in enumerate(g["cartas"])]
    finales = []
    for i, c in enumerate(g["cartas"]):
        nuevo = c["rating"] + (rnd.randint(3, 6) if i == g["ataja"] else -rnd.randint(2, 5))
        finales.append((nuevo, carta(c, paletas[i], nuevo)))
    est = B.Recorte(g["archivo"], cara_px=150)
    cab = est.im.crop((int(est.cx - 1.0 * est.cara), int(max(0, est.tope - 10)), int(est.cx + 1.0 * est.cara), int(est.menton + 20)))
    nom = B.nombre(g["estrella"])

    T_IN, T_EL, T_C, T_FIN = 0.4, g["t_elige"], 1.15, 1.3
    t_rev = T_IN + T_EL
    dur = t_rev + 4 * T_C + T_FIN
    # recorrido del marco rojo
    saltos, t, pos = [], 0.0, rnd.randrange(4)
    while t < T_EL:
        saltos.append((t, pos)); t += 0.34 - 0.24 * (t / T_EL)
        pos = (pos + rnd.choice([1, 2, 3])) % 4
    mez = B.Mezcla(dur)
    video = B.Video(salida.with_name(salida.stem + "_mudo.mp4"))
    for f in range(int(dur * FPS)):
        t = f / FPS
        im = fondo.copy(); dr = ImageDraw.Draw(im)
        B.texto(dr, (W // 2, 150), f"WHO STOPS {nom}?", B.ajustar(f"WHO STOPS {nom}?", 124, 1010), (255, 220, 0), 10)
        im.alpha_composite(cab, (W // 2 - cab.width // 2, 240))
        hechas = [] if t < t_rev else g["orden"][:min(4, int((t - t_rev) // T_C))]
        actual = None if t < t_rev or t >= t_rev + 4 * T_C else g["orden"][int((t - t_rev) // T_C)]
        for i in range(4):
            cx, cy = POS[i]
            entra = B.resorte(min(1, max(0, (t - 0.08 * i) / T_IN)))
            img = finales[i][1] if i in hechas else cartas_ini[i]
            if entra < 1:
                img = img.resize((max(1, int(CARD_W * entra)), max(1, int(CARD_H * entra))))
            dx = 0
            if i == actual:
                u = (t - t_rev) % T_C / T_C
                if i != g["ataja"] and 0.45 < u < 0.7:
                    dx = int(14 * math.sin(u * 80))
            im.alpha_composite(img, (int(cx - img.width / 2 + dx), int(cy - img.height / 2)))
            if i in hechas or (i == actual and (t - t_rev) % T_C / T_C > 0.45):
                ok = i == g["ataja"]
                if ok:
                    B.texto(dr, (cx, cy + 40), "SAVED!", 92, (80, 255, 110), 9)
                    B.check(dr, cx + CARD_W // 2 - 40, cy - CARD_H // 2 + 40, 40)
                else:
                    B.texto(dr, (cx, cy + 40), "GOAL", 92, (255, 70, 70), 9)
                if i in hechas:
                    d_ = finales[i][0] - g["cartas"][i]["rating"]
                    B.texto(dr, (cx - CARD_W // 2 + 150, cy - CARD_H // 2 + 78), f"{d_:+d}", 52, (80, 255, 110) if d_ > 0 else (255, 70, 70), 6)
        # la pelota viaja de la cabeza del crack a la carta
        if actual is not None:
            u = (t - t_rev) % T_C / T_C
            if u < 0.45:
                q = B.suave(u / 0.45)
                x0, y0 = W // 2, 240 + cab.height
                x1, y1 = POS[actual]
                bx = x0 + (x1 - x0) * q; by = y0 + (y1 - y0) * q - 160 * math.sin(math.pi * q)
                dr.ellipse([bx - 30, by - 30, bx + 30, by + 30], fill=(255, 255, 255), outline=(0, 0, 0), width=5)
                dr.polygon([(bx, by - 14), (bx + 13, by - 4), (bx + 8, by + 12), (bx - 8, by + 12), (bx - 13, by - 4)], fill=(0, 0, 0))
        # elección: marco rojo que salta
        tb = t - T_IN
        if 0 <= tb < T_EL:
            p = [p for (t0, p) in saltos if t0 <= tb][-1]
            cx, cy = POS[p]
            dr.rounded_rectangle([cx - CARD_W // 2 - 14, cy - CARD_H // 2 - 14, cx + CARD_W // 2 + 14, cy + CARD_H // 2 + 14], 30,
                                 outline=(255, 30, 30), width=14)
            B.texto(dr, (W // 2, 1770), "PAUSE TO PICK YOUR KEEPER", B.ajustar("PAUSE TO PICK YOUR KEEPER", 70, 1000), (255, 255, 255), 8)
        if t >= t_rev + 4 * T_C:
            gk = nombre_carta(g["cartas"][g["ataja"]]["clave"])
            B.texto(dr, (W // 2, 1770), f"{gk} STOPPED {nom}!", B.ajustar(f"{gk} STOPPED {nom}!", 72, 1000), (80, 255, 110), 8)
            B.texto(dr, (W // 2, 1860), "WHO DID YOU PICK?", 50, (255, 255, 255), 6)
        video.cuadro(im)
    video.cerrar()

    for (t0, _) in saltos:
        mez.add(T_IN + t0, B.pluck(700, 0.12, 0.22), 0.8)
    for j, i in enumerate(g["orden"]):
        t0 = t_rev + j * T_C
        mez.add(t0, B.golpe(0.12), 0.9); mez.add(t0 + 0.05, B.whoosh(0.4, j), 0.5)
        if i == g["ataja"]:
            mez.add(t0 + 0.45 * T_C, B.ding(0.9), 0.9)
            mez.add(t0 + 0.45 * T_C, B.meme("crowd_cheer_0.mp3", 0.5), 0.8)
        else:
            mez.add(t0 + 0.45 * T_C, B.buzz(0.3), 0.5)
            if g["cartas"][i]["rating"] >= 90:
                mez.add(t0 + 0.5 * T_C, B.meme("bruh_0.mp3", 0.5), 0.7)
    mez.unir(salida.with_name(salida.stem + "_mudo.mp4"), salida, g["bpm"], beat_vol=0.7)
    return salida


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1].endswith(".json"):          # modo fábrica: python3 render_x.py guion.json
        g = json.loads(Path(sys.argv[1]).read_text())
        out = ROOT / "salida" / g["id"] / "short.mp4"
        render(g, out)
        print(out)
        sys.exit(0)
    out = sys.argv[1] if len(sys.argv) > 1 else "salida/quienpara_prueba.mp4"
    sem = int(sys.argv[2]) if len(sys.argv) > 2 else None
    g = guion_nuevo(sem)
    print(json.dumps({k: v for k, v in g.items() if k != "cartas"}, ensure_ascii=False))
    render(g, out)
