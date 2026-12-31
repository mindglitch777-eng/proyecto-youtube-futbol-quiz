#!/usr/bin/env python3
"""
MOTOR ELEGIR (31/12): la familia STOP "PAUSÁ PARA ELEGIR Y MIRÁ QUÉ PASA".

Por qué existe: WHO STOPS HIM (render_quienpara.py, 26/12) es el mejor formato del canal: 18,6 K y 12,5 K vistas a las 48 h en el
lugar de las 20:00, donde la mediana es ~2,6 K (7,2x y 4,8x). Es un STOP distinto al de encajar: el que mira PAUSA para ELEGIR
(arquero, caja, corredor) y después mira si acertó. Engancha dos veces: en la pausa y en el resultado (comentan "I picked X").
El examen del 26/12 lo reprobaba (pedía movimiento continuo); el examen v3 lo corrige (ver pipeline/arquitecto_v2/examen.py).

Acá un formato es una COMBINACIÓN de piezas, igual que en motor_stop.py, así el arquitecto inventa formatos sin escribir código:
  opciones   entre qué elegís       arqueros · defensores · cracks · celebridades · sobres (cartas sorpresa)
  selector   cómo se mueve la elección   marco (salta entre las cartas) · ruleta (flecha que gira) · cinta (pasan bajo la flecha)
                                    · luz (un foco que recorre)
  prueba     qué pasa después        penal (el crack le patea a cada uno) · regate (el crack los encara) · tiro (cada uno le patea
                                    a un arquero) · carrera (corren 4 carriles) · sobre (se abre cada carta, una es WALKOUT)
  giros      vuelta de tuerca        celebridad (una celebridad entre las opciones) · sorpresa (gana el de menos rating)
Perillas con variación real en cada video: protagonista (ponderado por rendimiento), qué 4 opciones y en qué orden, quién gana,
ratings, colores de las cartas, fondo y tinte, velocidad y duración de la elección, bpm, sonidos meme, título y texto de arriba.

Solo PIL + numpy + ffmpeg y sonido propio + biblioteca de sonidos meme del repo.

    python3 produccion/motor_elegir.py spec.json salida.mp4 [semilla]
    python3 produccion/motor_elegir.py demo carpeta/          # una muestra de cada combinación buena
"""
import json
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import motor_stop as MS  # noqa: E402
import replicas_base as B  # noqa: E402

W, H, FPS = B.W, B.H, B.FPS

OPCIONES = ("arqueros", "defensores", "cracks", "celebridades", "sobres")
SELECTORES = ("marco", "ruleta", "cinta", "luz")
PRUEBAS = ("penal", "regate", "tiro", "carrera", "sobre")
GIROS = ("celebridad", "sorpresa")
COMPATIBLE = {                       # prueba -> opciones que tienen sentido
    "penal": ("arqueros", "celebridades"),
    "regate": ("defensores", "celebridades"),
    "tiro": ("cracks", "celebridades"),
    "carrera": ("cracks", "celebridades"),
    "sobre": ("sobres",),
}
EXISTENTES = {("arqueros", "marco", "penal"): "WHO STOPS HIM (quienpara)"}

POOL = {
    "arqueros": ["alisson_becker", "gianluigi_buffon", "iker_casillas", "thibaut_courtois"],
    "defensores": ["sergio_ramos", "virgil_van_dijk", "jo_ko_gvardiol", "casemiro", "rodri", "declan_rice", "mois_s_caicedo",
                   "achraf_hakimi", "federico_valverde", "toni_kroos", "luka_modri"],
    "cracks": ["lamine_yamal", "lionel_messi", "cristiano_ronaldo", "neymar", "vin_cius_j_nior", "kylian_mbapp", "erling_haaland",
               "jude_bellingham", "ronaldinho", "harry_kane", "raphinha", "pedri", "kevin_de_bruyne", "robert_lewandowski",
               "ronaldo_naz_rio", "zlatan_ibrahimovi", "rafael_le_o", "bukayo_saka", "cole_palmer", "florian_wirtz"],
    "celebridades": ["mrbeast", "khaby_lame"],
}
ETIQUETA = {"arqueros": "GK", "defensores": "CB", "cracks": "ST", "celebridades": "???"}
PALETAS = [((255, 214, 90), (190, 140, 30)), ((120, 220, 255), (40, 110, 190)), ((235, 235, 245), (150, 150, 170)),
           ((255, 120, 150), (170, 40, 80)), ((150, 255, 170), (30, 140, 70)), ((200, 150, 255), (90, 40, 170)),
           ((255, 170, 90), (190, 70, 20)), ((60, 60, 70), (15, 15, 20))]
TEXTO_ARRIBA = {
    "penal": ["WHO STOPS {n}?", "ONLY ONE STOPS {n}", "PICK A KEEPER VS {n}"],
    "regate": ["WHO STOPS {n}'S SKILLS?", "CAN ANYONE STOP {n}?", "PICK A DEFENDER VS {n}"],
    "tiro": ["WHO SCORES VS {g}?", "ONLY ONE BEATS {g}", "PICK A SHOOTER VS {g}"],
    "carrera": ["WHO WINS THE RACE?", "PICK THE FASTEST", "WHO IS FASTER?"],
    "sobre": ["PAUSE TO PICK YOUR PACK", "ONE PACK IS A WALKOUT", "PICK A PACK"],
}
TEXTO_ABAJO = {"marco": "PAUSE TO PICK", "ruleta": "PAUSE THE ARROW", "cinta": "PAUSE ON YOUR PICK", "luz": "PAUSE THE LIGHT"}
TITULOS = {                          # solo {n} (el protagonista): así la fábrica los arma igual que los demás formatos del arquitecto
    "penal": ["Who stops {n}? 🧤 Pause and pick your keeper", "Only one keeper stops {n} 😱 Who is it?", "Pick the keeper who stops {n} 🛑🧤"],
    "regate": ["Who stops {n}'s skills? 🛑 Pause and pick", "Only one defender stops {n} 😱", "{n} vs 4 defenders: pick one 🛑"],
    "tiro": ["Can {n} beat the keeper? 🛑 Pause and pick who scores", "Only one scores 😱 Is it {n}?", "{n} or the others? Pick who scores 🛑"],
    "carrera": ["{n} vs 3 stars: who wins the race? 🛑", "Pause on the fastest 🏃 Is it {n}?", "Who wins the race? {n} 🛑 99% fail"],
    "sobre": ["Find the {n} walkout 🛑 Pause and pick a pack", "One pack is {n} 😱 Pause and pick", "Pick a pack 🛑 99% miss {n}"],
}
CARD_W, CARD_H = 430, 560
POS = [(W // 2 - 235, 790), (W // 2 + 235, 790), (W // 2 - 235, 1380), (W // 2 + 235, 1380)]
MEMES_FALLO = ["bruh_0.mp3", "fail_0.mp3", "emotional_damage_0.mp3", "nope_0.mp3", "oh_no_0.mp3"]
MEMES_GANA = ["crowd_cheer_0.mp3", "wow_0.mp3", "level_up_0.mp3", "yeah_boy_0.mp3", "airhorn_0.mp3"]


# =========================================================================================== reglas
def validar(spec):
    p = []
    op, se, pr = spec.get("opciones"), spec.get("selector"), spec.get("prueba")
    if op not in OPCIONES:
        p.append(f"opciones desconocidas: {op}")
    if se not in SELECTORES:
        p.append(f"selector desconocido: {se}")
    if pr not in PRUEBAS:
        p.append(f"prueba desconocida: {pr}")
    if not p and op not in COMPATIBLE[pr]:
        p.append(f"{pr} no va con {op}")
    for g in spec.get("giros") or []:
        if g not in GIROS:
            p.append(f"giro desconocido: {g}")
    if "celebridad" in (spec.get("giros") or []) and op in ("celebridades", "sobres"):
        p.append("el giro celebridad va con arqueros, defensores o cracks")
    if "sorpresa" in (spec.get("giros") or []) and op == "sobres":
        p.append("en los sobres siempre gana el walkout: sin giro sorpresa")
    P = spec.get("perillas") or {}
    if not 2.6 <= float(P.get("t_elige", 3.5)) <= 4.6:
        p.append("t_elige fuera de 2,6-4,6 s")
    return p


def combinacion(spec):
    return (spec.get("opciones"), spec.get("selector"), spec.get("prueba"))


def es_existente(spec):
    return EXISTENTES.get(combinacion(spec))


def todas_las_combinaciones():
    out = []
    for pr, ops in COMPATIBLE.items():
        for op in ops:
            for se in SELECTORES:
                for giros in ([], ["celebridad"], ["sorpresa"]):
                    s = dict(opciones=op, selector=se, prueba=pr, giros=list(giros))
                    if not validar(s):
                        out.append(s)
    return out


def variantes_posibles():
    """Cuántos videos distintos salen (orden de magnitud), para no prometer de más."""
    tor = MS.indice()[0]
    n = 0
    for s in todas_las_combinaciones():
        prot = len([c for c in POOL["cracks"] if c in tor])
        if s["opciones"] == "sobres":
            ops = math.perm(len([c for c in POOL["cracks"] if c in tor]), 4)
        else:
            k = len([c for c in POOL.get(s["opciones"], []) if c in tor])
            ops = math.perm(k, min(4, k)) if k >= 2 else 1
        n += prot * ops * 4 * 6 * math.perm(len(PALETAS), 4) * 3 * len(MEMES_FALLO) * len(MEMES_GANA) * 3 * 5
    return n


# =========================================================================================== guion
def guion(spec, semilla):
    """Todo lo que varía en un video, decidido de una vez (así se guarda la firma y no se repite)."""
    rnd = random.Random(semilla)
    tor = MS.indice()[0]
    P = spec.get("perillas") or {}
    op, pr = spec["opciones"], spec["prueba"]
    giros = spec.get("giros") or []
    cracks = [c for c in POOL["cracks"] if c in tor]
    pesos = [MS.PESO_PROTA.get(c, 0.45) ** 2 for c in cracks]
    prota = spec.get("_protagonista") or rnd.choices(cracks, weights=pesos)[0]
    g = dict(semilla=semilla, prota=prota, prueba=pr, opciones=op, selector=spec["selector"], giros=giros)
    if pr == "tiro":
        g["arquero"] = rnd.choice([c for c in POOL["arqueros"] if c in tor])
    n_op = 4
    if op == "sobres":
        dentro = rnd.sample([c for c in cracks if c != prota], n_op)
        g["cartas"] = [dict(clave=c, ruta=rnd.choice(tor[c]), rating=rnd.randint(78, 88)) for c in dentro]
        g["ganador"] = rnd.randrange(n_op)
        g["cartas"][g["ganador"]].update(clave=prota, ruta=rnd.choice(tor[prota]), rating=rnd.randint(93, 97))
    else:
        pool = [c for c in POOL[op] if c in tor and c != prota]
        if op == "celebridades":
            pool = pool + [c for c in rnd.sample(cracks, len(cracks)) if c != prota][: n_op - len(pool)]
        elegidos = rnd.sample(pool, n_op) if len(pool) >= n_op else (pool * n_op)[:n_op]
        if pr in ("tiro", "carrera"):                           # el protagonista corre / patea con los otros (es el del título)
            elegidos[rnd.randrange(n_op)] = prota
        g["cartas"] = []
        for c in elegidos:
            celeb = c in POOL["celebridades"]
            g["cartas"].append(dict(clave=c, ruta=rnd.choice(tor[c]), rating=rnd.randint(55, 68) if celeb else rnd.randint(84, 92)))
        if "celebridad" in giros:
            cel = [c for c in POOL["celebridades"] if c in tor]
            k = rnd.randrange(n_op)
            c = rnd.choice(cel)
            g["cartas"][k] = dict(clave=c, ruta=rnd.choice(tor[c]), rating=rnd.randint(55, 68))
        ratings = [c["rating"] for c in g["cartas"]]
        if "sorpresa" in giros or ("celebridad" in giros and rnd.random() < 0.5):
            g["ganador"] = int(np.argmin(ratings))           # gana el que nadie elegiría: el de menos rating
        else:
            g["ganador"] = rnd.randrange(n_op)
    orden = [i for i in range(n_op) if i != g["ganador"]]
    rnd.shuffle(orden)
    g["orden"] = orden + [g["ganador"]]                    # el que gana siempre al final: suspenso
    g["t_elige"] = float(P.get("t_elige", round(rnd.uniform(3.2, 4.0), 2)))
    g["fondo"] = P.get("fondo") or rnd.choice(MS.FONDOS_LIMPIOS + ["degrade"])
    g["tinte"] = rnd.choice(["azul", "rojo", "verde", "violeta"])
    g["paletas"] = rnd.sample(range(len(PALETAS)), n_op)
    g["bpm"] = rnd.choice([118, 124, 130])
    g["meme_fallo"] = rnd.choice(MEMES_FALLO)
    g["meme_gana"] = rnd.choice(MEMES_GANA)
    g["texto"] = rnd.choice(TEXTO_ARRIBA[pr])
    g["vel"] = rnd.choice([0.85, 1.0, 1.15])               # velocidad del selector
    g["firma"] = "|".join([op, spec["selector"], pr, prota, str(g["ganador"])] + [c["clave"] for c in g["cartas"]])
    return g


# =========================================================================================== dibujo
NOMBRES = {"alisson_becker": "ALISSON", "gianluigi_buffon": "BUFFON", "iker_casillas": "CASILLAS", "thibaut_courtois": "COURTOIS",
           "jo_ko_gvardiol": "GVARDIOL", "mois_s_caicedo": "CAICEDO", "virgil_van_dijk": "VAN DIJK", "sergio_ramos": "RAMOS",
           "declan_rice": "RICE", "achraf_hakimi": "HAKIMI", "federico_valverde": "VALVERDE", "toni_kroos": "KROOS",
           "luka_modri": "MODRIC", "casemiro": "CASEMIRO", "rodri": "RODRI", "ronaldo_naz_rio": "R9", "rafael_le_o": "LEAO",
           "bukayo_saka": "SAKA", "cole_palmer": "PALMER", "florian_wirtz": "WIRTZ", "khaby_lame": "KHABY", "mrbeast": "MRBEAST"}


def nombre(c):
    return NOMBRES.get(c) or (MS.nombre(c) if c in MS.NOMBRES else B.nombre(c))


def carta(c, paleta, rating, etiqueta):
    """Carta estilo FIFA hecha con código: degradé, rating y puesto arriba, el recorte real del jugador y el nombre abajo."""
    c1, c2 = paleta
    im = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0))
    g = np.linspace(0, 1, CARD_H)[:, None, None]
    arr = (np.array(c1, np.float32) * (1 - g) + np.array(c2, np.float32) * g).repeat(CARD_W, 1)
    gim = Image.fromarray(arr.astype(np.uint8)).convert("RGBA")
    forma = [(40, 0), (CARD_W - 40, 0), (CARD_W, 50), (CARD_W, CARD_H - 90), (CARD_W // 2, CARD_H), (0, CARD_H - 90), (0, 50)]
    mask = Image.new("L", (CARD_W, CARD_H))
    ImageDraw.Draw(mask).polygon(forma, fill=255)
    im.paste(gim, (0, 0), mask)
    t = MS.torso(c["ruta"], 500)
    s = min(1.0, (CARD_W * 0.92) / t.width)
    if s < 1:
        t = MS._escalar(t, s)
    capa = Image.new("RGBA", (CARD_W, CARD_H))
    capa.alpha_composite(t, (max(0, int(CARD_W * 0.56 - t.width / 2)), 60) if t.width <= CARD_W else (0, 60))
    a = np.asarray(capa.getchannel("A"), np.float32) * (np.asarray(mask, np.float32) / 255)
    yy = np.arange(CARD_H, dtype=np.float32)[:, None]
    a *= np.clip((CARD_H - 115 - yy) / 40, 0, 1)
    capa.putalpha(Image.fromarray(a.astype(np.uint8)))
    im.alpha_composite(capa)
    d = ImageDraw.Draw(im)
    oscuro = sum(c1) < 300
    tinta = (255, 255, 255) if oscuro else (30, 20, 10)
    B.texto(d, (74, 78), str(rating), 78, tinta, 0)
    B.texto(d, (74, 140), etiqueta, 40, tinta, 0)
    nom = nombre(c["clave"])
    B.texto(d, (CARD_W // 2, CARD_H - 82), nom, B.ajustar(nom, 54, CARD_W - 60), (255, 255, 255), 6)
    ImageDraw.Draw(im).polygon(forma, outline=(255, 255, 255), width=6)
    return im


def sobre(paleta, k):
    """El dorso de un sobre sorpresa: degradé con brillo, un "?" enorme y una pelota dibujada."""
    c1, c2 = paleta
    im = Image.new("RGBA", (CARD_W, CARD_H), (0, 0, 0, 0))
    g = np.linspace(0, 1, CARD_H)[:, None, None]
    arr = (np.array(c1, np.float32) * (1 - g) + np.array(c2, np.float32) * g).repeat(CARD_W, 1)
    yy, xx = np.mgrid[0:CARD_H, 0:CARD_W]
    rayos = (np.sin(np.arctan2(yy - CARD_H * 0.45, xx - CARD_W / 2) * 10 + k) > 0.55) * 28
    arr = np.clip(arr + rayos[..., None], 0, 255)
    gim = Image.fromarray(arr.astype(np.uint8)).convert("RGBA")
    mask = Image.new("L", (CARD_W, CARD_H))
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, CARD_W - 1, CARD_H - 1], 36, fill=255)
    im.paste(gim, (0, 0), mask)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, CARD_W - 1, CARD_H - 1], 36, outline=(255, 255, 255), width=8)
    B.texto(d, (CARD_W // 2, CARD_H // 2 - 20), "?", 300, (255, 255, 255), 12, (30, 20, 10))
    bx, by = CARD_W // 2, CARD_H - 90
    d.ellipse([bx - 36, by - 36, bx + 36, by + 36], fill=(255, 255, 255), outline=(0, 0, 0), width=5)
    d.polygon([(bx, by - 16), (bx + 15, by - 5), (bx + 9, by + 14), (bx - 9, by + 14), (bx - 15, by - 5)], fill=(0, 0, 0))
    return im


def pelota(d, x, y, r=30):
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255), outline=(0, 0, 0), width=5)
    d.polygon([(x, y - r * 0.47), (x + r * 0.43, y - r * 0.13), (x + r * 0.27, y + r * 0.4), (x - r * 0.27, y + r * 0.4),
               (x - r * 0.43, y - r * 0.13)], fill=(0, 0, 0))


class Elegir:
    """Un video de 'pausá para elegir'. Fases: entran las cartas (0,4 s) → el selector se mueve (t_elige) → se resuelve cada opción
    (1,15 s c/u, el ganador último) → cierre con el resultado y "WHO DID YOU PICK?"."""

    T_IN, T_C, T_FIN = 0.4, 1.15, 1.3

    def __init__(self, spec, semilla=1):
        prob = validar(spec)
        if prob:
            raise ValueError("; ".join(prob))
        self.spec = spec
        self.g = g = guion(spec, semilla)
        self.rnd = random.Random(semilla * 13 + 5)
        self.bg = MS.fondo(g["fondo"], g["tinte"])
        self.bg = self.bg.filter(ImageFilter.GaussianBlur(5))
        oscuro = Image.new("RGBA", (W, H), (0, 0, 0, 90))
        self.bg.alpha_composite(oscuro)
        tor = MS.indice()[0]
        self.etq = "ST" if g["opciones"] == "sobres" else ETIQUETA[g["opciones"]]
        pal = [PALETAS[i] for i in g["paletas"]]
        self.frentes, self.finales = [], []
        for i, c in enumerate(g["cartas"]):
            et = "???" if c["clave"] in POOL["celebridades"] else self.etq
            self.frentes.append(carta(c, pal[i], c["rating"], et))
            nuevo = c["rating"] + (self.rnd.randint(3, 6) if i == g["ganador"] else -self.rnd.randint(2, 5))
            if g["prueba"] == "sobre":
                nuevo = c["rating"]
            self.finales.append((nuevo, carta(c, pal[i], nuevo, et)))
        self.dorsos = [sobre(pal[i], i) for i in range(4)] if g["opciones"] == "sobres" else None
        cab_ruta = self.rnd.choice(tor[g["prota"]])
        self.cab = MS.cabeza(cab_ruta, 190)[0]
        self.cab_chica = MS.cabeza(cab_ruta, 150)[0]
        if g["prueba"] == "tiro":
            self.gk = MS.torso(self.rnd.choice(tor[g["arquero"]]), 330)
        self.cabezas_op = [MS.cabeza(c["ruta"], 175)[0] for c in g["cartas"]]
        self.t_rev = self.T_IN + g["t_elige"]
        self.dur_res = 3.6 if g["prueba"] == "carrera" else 4 * self.T_C
        self.dur = self.t_rev + self.dur_res + self.T_FIN
        n = nombre(g["prota"])
        gk = nombre(g.get("arquero", "")) if g.get("arquero") else ""
        self.arriba = g["texto"].replace("{n}", n).replace("{g}", gk)
        self.mez = B.Mezcla(self.dur)
        self._plan_selector()

    # ------------------------------------------------------------------ selector
    def _plan_selector(self):
        g, r = self.g, self.rnd
        self.saltos = []
        if g["selector"] == "marco":
            t, pos = 0.0, r.randrange(4)
            while t < g["t_elige"]:
                self.saltos.append((t, pos))
                t += (0.34 - 0.24 * (t / g["t_elige"])) / g["vel"]
                pos = (pos + r.choice([1, 2, 3])) % 4
        self.ang0 = r.uniform(0, 360)

    def seleccion(self, tb):
        """(índice de la carta señalada, datos de dibujo) en el instante tb de la fase de elegir."""
        g = self.g
        se = g["selector"]
        if se == "marco":
            p = [p for (t0, p) in self.saltos if t0 <= tb][-1]
            return p, None
        if se == "ruleta":
            # gira rápido y cada vez más rápido (más tensión): ~4-6 vueltas en t_elige
            vueltas = 4.5 * g["vel"]
            u = tb / g["t_elige"]
            ang = self.ang0 + 360 * vueltas * (0.6 * u + 0.4 * u * u)
            a = ang % 360
            idx = [3, 2, 0, 1][int(a // 90) % 4]          # ángulo en pantalla (horario desde la derecha) -> carta de ese cuadrante
            return idx, ang
        if se == "luz":
            u = tb * 1.6 * g["vel"]
            x = W / 2 + 235 * math.sin(u * 1.7)
            y = 1085 + 300 * math.sin(u * 1.1 + 0.7)
            idx = (0 if x < W / 2 else 1) + (0 if y < 1085 else 2)
            return idx, (x, y)
        if se == "cinta":
            paso = 470
            v = 900 * g["vel"]
            xs = [((i * paso - v * tb) % (4 * paso)) - 1.5 * paso + W / 2 for i in range(4)]
            idx = int(np.argmin([abs(x - W / 2) for x in xs]))
            return idx, xs
        return 0, None

    def eventos_selector(self):
        g = self.g
        if g["selector"] == "marco":
            return [self.T_IN + t0 for t0, _ in self.saltos]
        ev, prev = [], None
        for f in range(int(g["t_elige"] * FPS)):
            tb = f / FPS
            i, _ = self.seleccion(tb)
            if i != prev and prev is not None:
                ev.append(self.T_IN + tb)
            prev = i
        return ev

    # ------------------------------------------------------------------ resultado de cada opción
    def resultado(self, i):
        gana = i == self.g["ganador"]
        pr = self.g["prueba"]
        if pr == "penal":
            return ("SAVED!", (80, 255, 110)) if gana else ("GOAL", (255, 70, 70))
        if pr == "regate":
            return ("STOPPED!", (80, 255, 110)) if gana else ("SKILLED", (255, 70, 70))
        if pr == "tiro":
            return ("GOAL!", (80, 255, 110)) if gana else ("SAVED", (255, 70, 70))
        if pr == "sobre":
            return ("WALKOUT!", (255, 215, 0)) if gana else ("", (255, 255, 255))
        return ("1ST", (255, 215, 0)) if gana else ("", (255, 255, 255))

    def frase_final(self):
        g = self.g
        k = g["ganador"]
        quien = nombre(g["cartas"][k]["clave"])
        n = nombre(g["prota"])
        return {"penal": f"{quien} STOPPED {n}!", "regate": f"{quien} STOPPED {n}!", "tiro": f"{quien} SCORED!",
                "carrera": f"{quien} WINS!", "sobre": f"{quien} WALKOUT!"}[g["prueba"]]

    # ------------------------------------------------------------------ un cuadro
    def cuadro(self, t):
        g = self.g
        im = self.bg.copy()
        d = ImageDraw.Draw(im)
        MS.octogono(d, 100, 150, 70)
        B.texto(d, (W // 2 + 60, 150), self.arriba, B.ajustar(self.arriba, 112, 860), (255, 220, 0), 10)
        tb = t - self.T_IN
        eligiendo = t < self.t_rev
        if g["prueba"] == "carrera" and t >= self.t_rev:
            self._carrera(im, d, t - self.t_rev)
        else:
            self._cartas(im, d, t, tb, eligiendo)
        # cabeza del protagonista arriba (penal y regate: es el que patea / encara)
        if g["prueba"] in ("penal", "regate") and not (g["prueba"] == "regate" and self._viajando(t)):
            im.alpha_composite(self.cab, (W // 2 - self.cab.width // 2, 245))
        if g["prueba"] == "tiro":
            im.alpha_composite(self.gk, (W // 2 - self.gk.width // 2, 230))
        if eligiendo and tb >= 0:
            txt = TEXTO_ABAJO[g["selector"]]
            B.texto(d, (W // 2, 1790), txt, B.ajustar(txt, 76, 1000), (255, 255, 255), 8)
        elif t >= self.t_rev + self.dur_res:
            f = self.frase_final()
            B.texto(d, (W // 2, 1770), f, B.ajustar(f, 76, 1000), (80, 255, 110), 8)
            B.texto(d, (W // 2, 1862), "WHO DID YOU PICK?", 52, (255, 255, 255), 6)
        return im

    def _viajando(self, t):
        if t < self.t_rev or t >= self.t_rev + self.dur_res:
            return False
        u = (t - self.t_rev) % self.T_C / self.T_C
        return u < 0.6

    def _pos_cartas(self, t, tb, eligiendo):
        """Dónde está cada carta (x, y, escala). Con la cinta pasan en fila y después vuelan a la grilla."""
        g = self.g
        if g["selector"] != "cinta":
            return [(x, y, 1.0) for x, y in POS]
        if eligiendo and tb >= 0:
            _, xs = self.seleccion(tb)
            return [(x, 1085, 0.92) for x in xs]
        if eligiendo:
            _, xs = self.seleccion(0)
            return [(x, 1085, 0.92) for x in xs]
        _, xs = self.seleccion(g["t_elige"])
        u = MS.suave((t - self.t_rev) / 0.35)
        return [(xs[i] + (POS[i][0] - xs[i]) * u, 1085 + (POS[i][1] - 1085) * u, 0.92 + 0.08 * u) for i in range(4)]

    def _cartas(self, im, d, t, tb, eligiendo):
        g = self.g
        pos = self._pos_cartas(t, tb, eligiendo)
        en_res = not eligiendo and t < self.t_rev + self.dur_res
        k_act = int((t - self.t_rev) // self.T_C) if en_res else None
        actual = g["orden"][k_act] if en_res and k_act < 4 else None
        u = (t - self.t_rev) % self.T_C / self.T_C if en_res else 0
        hechas = [] if eligiendo else g["orden"][:min(4, int((t - self.t_rev) // self.T_C))]
        sel = self.seleccion(tb)[0] if eligiendo and tb >= 0 else None
        k = g["ganador"]
        if g["prueba"] == "sobre" and (k in hechas or (k == actual and u > 0.5)):
            self._rayos(im, pos[k][0], pos[k][1], t)
        for i in range(4):
            cx, cy, esc = pos[i]
            entra = B.resorte(min(1, max(0, (t - 0.08 * i) / self.T_IN)))
            if g["prueba"] == "sobre":
                img = self._sobre_img(i, t, hechas, actual, u)
            else:
                img = self.finales[i][1] if i in hechas else self.frentes[i]
            e = esc * entra
            dx = 0
            if i == actual and i != g["ganador"] and 0.45 < u < 0.7 and g["prueba"] in ("penal", "regate"):
                dx = int(14 * math.sin(u * 80))
            if e <= 0.02:
                continue
            if abs(e - 1) > 0.01:
                img = img.resize((max(1, int(img.width * e)), max(1, int(img.height * e))))
            if g["selector"] == "luz" and eligiendo and tb >= 0 and i != sel:
                img = img.copy()
                img.putalpha(img.getchannel("A").point(lambda v: int(v * 0.45)))
            im.alpha_composite(img, (int(cx - img.width / 2 + dx), int(cy - img.height / 2)))
            mostrar = i in hechas or (i == actual and u > 0.45)
            if mostrar:
                txt, col = self.resultado(i)
                if txt:
                    B.texto(d, (cx, cy + 40), txt, B.ajustar(txt, 92, CARD_W - 20), col, 9)
                if i == g["ganador"]:
                    B.check(d, cx + CARD_W // 2 - 40, cy - CARD_H // 2 + 40, 40)
                if i in hechas and g["prueba"] != "sobre":
                    d_ = self.finales[i][0] - g["cartas"][i]["rating"]
                    B.texto(d, (cx - CARD_W // 2 + 150, cy - CARD_H // 2 + 78), f"{d_:+d}", 52,
                            (80, 255, 110) if d_ > 0 else (255, 70, 70), 6)
        # marcas del selector
        if eligiendo and tb >= 0:
            se = g["selector"]
            if se == "marco":
                cx, cy, _ = pos[sel]
                d.rounded_rectangle([cx - CARD_W // 2 - 14, cy - CARD_H // 2 - 14, cx + CARD_W // 2 + 14, cy + CARD_H // 2 + 14], 30,
                                    outline=(255, 30, 30), width=14)
            elif se == "ruleta":
                _, ang = self.seleccion(tb)
                self._flecha(im, ang)
                cx, cy, _ = pos[sel]
                d.rounded_rectangle([cx - CARD_W // 2 - 10, cy - CARD_H // 2 - 10, cx + CARD_W // 2 + 10, cy + CARD_H // 2 + 10], 30,
                                    outline=(255, 220, 0), width=10)
            elif se == "luz":
                _, (x, y) = self.seleccion(tb)
                for k, a in enumerate((60, 40, 25)):
                    r = 170 + 40 * k
                    d.ellipse([x - r, y - r, x + r, y + r], outline=(255, 255, 200, 255 - a), width=8 - 2 * k)
                cx, cy, _ = pos[sel]
                d.rounded_rectangle([cx - CARD_W // 2 - 10, cy - CARD_H // 2 - 10, cx + CARD_W // 2 + 10, cy + CARD_H // 2 + 10], 30,
                                    outline=(255, 255, 160), width=10)
            elif se == "cinta":
                d.rectangle([0, 1085 + CARD_H // 2 * 0.92 + 14, W, 1085 + CARD_H // 2 * 0.92 + 40], fill=(40, 44, 52))
                x = W / 2
                yb = 1085 - CARD_H / 2 * 0.92 - 30
                d.polygon([(x - 50, yb - 70), (x + 50, yb - 70), (x, yb)], fill=(255, 30, 30), outline=(255, 255, 255))
                cx, cy, e = pos[sel]
                if abs(cx - x) < 120:
                    d.rounded_rectangle([cx - CARD_W * e / 2 - 10, cy - CARD_H * e / 2 - 10, cx + CARD_W * e / 2 + 10,
                                         cy + CARD_H * e / 2 + 10], 30, outline=(255, 30, 30), width=12)
        # la acción de cada opción
        if actual is not None:
            self._accion(im, d, actual, u, pos)

    def _rayos(self, im, cx, cy, t):
        capa = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        dd = ImageDraw.Draw(capa)
        for k in range(16):
            a = math.radians(k * 22.5 + t * 90)
            a2 = a + math.radians(9)
            dd.polygon([(cx, cy), (cx + 900 * math.cos(a), cy + 900 * math.sin(a)), (cx + 900 * math.cos(a2), cy + 900 * math.sin(a2))],
                       fill=(255, 215, 60, 110))
        im.alpha_composite(capa.filter(ImageFilter.GaussianBlur(4)))

    def _flecha(self, im, ang):
        cx, cy = W // 2, 1085
        L = 620
        capa = Image.new("RGBA", (L, L), (0, 0, 0, 0))
        dd = ImageDraw.Draw(capa)
        c = L // 2
        dd.polygon([(c - 20, c - 34), (L - 30, c - 12), (L - 30, c - 44), (L - 2, c), (L - 30, c + 44), (L - 30, c + 12), (c - 20, c + 34)],
                   fill=(255, 30, 30), outline=(255, 255, 255))
        dd.ellipse([c - 62, c - 62, c + 62, c + 62], fill=(255, 255, 255), outline=(20, 20, 30), width=10)
        B.texto(dd, (c, c), "STOP", 40, (220, 25, 35), 0)
        sombra = MS._sombra(capa, 10, 140)
        capa = capa.rotate(-ang, resample=Image.BICUBIC)
        sombra = sombra.rotate(-ang, resample=Image.BICUBIC)
        im.alpha_composite(sombra, (cx - c + 10, cy - c + 14))
        im.alpha_composite(capa, (cx - c, cy - c))

    def _sobre_img(self, i, t, hechas, actual, u):
        """Sobre cerrado → se da vuelta (se achica de costado) → carta del jugador."""
        if i in hechas:
            return self.frentes[i]
        if i == actual:
            if u < 0.25:
                return self.dorsos[i]
            k = (u - 0.25) / 0.3
            if k < 0.5:
                w = max(1, int(CARD_W * (1 - 2 * k)))
                return self.dorsos[i].resize((w, CARD_H)).crop((0, 0, w, CARD_H)) if w > 1 else self.dorsos[i].resize((1, CARD_H))
            if k < 1:
                w = max(1, int(CARD_W * (2 * k - 1)))
                return self.frentes[i].resize((w, CARD_H))
            return self.frentes[i]
        return self.dorsos[i]

    def _accion(self, im, d, i, u, pos):
        g = self.g
        x1, y1, _ = pos[i]
        pr = g["prueba"]
        if pr == "penal" and u < 0.45:
            q = B.suave(u / 0.45)
            x0, y0 = W // 2, 245 + self.cab.height
            pelota(d, x0 + (x1 - x0) * q, y0 + (y1 - y0) * q - 160 * math.sin(math.pi * q))
        elif pr == "tiro" and u < 0.45:
            q = B.suave(u / 0.45)
            x0, y0 = x1, y1 - CARD_H * 0.3
            x2, y2 = W // 2 + (60 if i % 2 else -60), 230 + self.gk.height * 0.5
            pelota(d, x0 + (x2 - x0) * q, y0 + (y2 - y0) * q - 120 * math.sin(math.pi * q))
        elif pr == "regate" and u < 0.6:
            # la cabeza del crack baja hasta la carta haciendo un zigzag (gambeta)
            q = B.suave(u / 0.6)
            x0, y0 = W // 2, 245 + self.cab.height / 2
            x = x0 + (x1 - x0) * q + 70 * math.sin(q * math.pi * 4) * (1 - q)
            y = y0 + (y1 - CARD_H * 0.25 - y0) * q
            c = self.cab_chica
            im.alpha_composite(c, (int(x - c.width / 2), int(y - c.height / 2)))
            pelota(d, x + 40, y + c.height / 2 + 10, 22)
        elif pr == "regate":
            c = self.cab_chica
            gana = i == g["ganador"]
            x = x1 + (0 if gana else 120 * (u - 0.6) / 0.4 * 3)
            y = y1 - CARD_H * 0.25 + (0 if gana else -140 * (u - 0.6) / 0.4)
            im.alpha_composite(c, (int(x - c.width / 2), int(y - c.height / 2)))

    def _carrera(self, im, d, tr):
        """Pista de atletismo con 4 carriles: la cabeza de cada opción corre con tirones distintos (se pasan entre ellos) y el ganador
        llega primero. Las posiciones cambian en vivo a la izquierda."""
        g = self.g
        y0, alto = 400, 330
        meta = W - 110
        x_ini = 150
        u = min(1.0, tr / (self.dur_res - 0.5))
        rnd = random.Random(g["semilla"] * 3 + 1)
        frenos = [[rnd.uniform(-0.09, 0.09) for _ in range(5)] for _ in range(4)]
        fines = [1.0 if k == g["ganador"] else 0.74 + 0.06 * g["orden"].index(k) for k in range(4)]
        d.rectangle([0, y0 - 10, W, y0 + 4 * alto + 10], fill=(196, 74, 52))
        avances = []
        for k in range(4):
            ruido = sum(f * math.sin(math.pi * u * (j + 1)) for j, f in enumerate(frenos[k]))
            avances.append(max(0.0, min(fines[k], fines[k] * B.suave(u) + ruido * math.sin(math.pi * u))))
        puesto = {k: 1 + p for p, k in enumerate(sorted(range(4), key=lambda j: -avances[j]))}
        for k in range(4):
            yt = y0 + k * alto
            y = yt + alto / 2
            d.line([(0, yt), (W, yt)], fill=(255, 255, 255), width=6)
            for xx in range(-60, W, 140):                       # marcas del piso que pasan (sensación de velocidad)
                x2 = (xx - tr * 700) % (W + 140) - 70
                d.line([(x2, yt + alto - 20), (x2 + 50, yt + alto - 20)], fill=(225, 120, 100), width=6)
            x = x_ini + (meta - x_ini) * avances[k]
            for z in range(1, 5):                               # estela
                d.line([(x - 70 - z * 36, y - 30 + z * 14), (x - 30 - z * 36, y - 30 + z * 14)], fill=(255, 255, 255), width=5)
            c = self.cabezas_op[k]
            bote = 10 * abs(math.sin(tr * 16 + k * 1.3))
            if puesto[k] == 1 and u > 0.1:
                d.ellipse([x - c.width / 2 - 16, y - c.height / 2 - 16 - bote, x + c.width / 2 + 16, y + c.height / 2 + 16 - bote],
                          outline=(255, 215, 0), width=10)
            im.alpha_composite(c, (int(x - c.width / 2), int(y - c.height / 2 - bote)))
            B.texto(d, (20, yt + 34), nombre(g["cartas"][k]["clave"]), 40, (255, 255, 255), 5, anchor="lm")
            col = (255, 215, 0) if puesto[k] == 1 else (255, 255, 255)
            B.texto(d, (60, y + 30), f"{puesto[k]}", 84, col, 8)
        d.line([(0, y0 + 4 * alto), (W, y0 + 4 * alto)], fill=(255, 255, 255), width=6)
        for yy in range(y0, y0 + 4 * alto, 40):                  # línea de llegada a cuadros
            for q in range(2):
                col = (255, 255, 255) if (yy // 40 + q) % 2 else (20, 20, 20)
                d.rectangle([meta + q * 20, yy, meta + q * 20 + 20, yy + 40], fill=col)
        B.texto(d, (meta + 20, y0 - 40), "FINISH", 46, (255, 255, 255), 6)

    # ------------------------------------------------------------------ sonido
    def sonido(self):
        g, m = self.g, self.mez
        m.add(0.0, B.golpe(0.2), 1.0)
        m.add(0.05, B.meme("vine_boom_0.mp3", 0.5), 0.6)
        for t0 in self.eventos_selector():
            m.add(t0, B.pluck(700, 0.12, 0.22), 0.8)
        if g["selector"] in ("ruleta", "cinta", "luz"):
            m.add(self.T_IN, B.whoosh(min(1.2, g["t_elige"]), 4), 0.4)
        if g["prueba"] == "carrera":
            m.add(self.t_rev, B.golpe(0.12), 1.0)
            m.add(self.t_rev + 0.05, B.whoosh(0.8, 7), 0.6)
            m.add(self.t_rev + self.dur_res - 0.5, B.ding(0.9), 0.9)
            m.add(self.t_rev + self.dur_res - 0.5, B.meme(g["meme_gana"], 0.5), 0.8)
            return
        for j, i in enumerate(g["orden"]):
            t0 = self.t_rev + j * self.T_C
            m.add(t0, B.golpe(0.12), 0.9)
            m.add(t0 + 0.05, B.whoosh(0.4, j), 0.5)
            if i == g["ganador"]:
                m.add(t0 + 0.45 * self.T_C, B.ding(0.9), 0.9)
                m.add(t0 + 0.45 * self.T_C, B.meme("pack_opening_0.mp3" if g["prueba"] == "sobre" else g["meme_gana"], 0.5), 0.8)
            else:
                m.add(t0 + 0.45 * self.T_C, B.buzz(0.3), 0.5)
                if j == 1:
                    m.add(t0 + 0.5 * self.T_C, B.meme(g["meme_fallo"], 0.5), 0.7)

    def render(self, salida, solo_efectos=None):
        salida = Path(salida)
        salida.parent.mkdir(parents=True, exist_ok=True)
        mudo = salida.with_name(salida.stem + "_mudo.mp4")
        v = B.Video(mudo)
        try:
            for f in range(int(self.dur * FPS)):
                v.cuadro(self.cuadro(f / FPS))
        finally:
            v.cerrar()
        self.sonido()
        if solo_efectos:                        # como los otros formatos: una copia sin la base musical (para música de la plataforma)
            copia = salida.with_name(salida.stem + "_mudo2.mp4")
            copia.write_bytes(mudo.read_bytes())
            self.mez.unir(copia, Path(solo_efectos), self.g["bpm"], beat_vol=0.0)
        self.mez.unir(mudo, salida, self.g["bpm"], beat_vol=0.7)
        return salida


def render(spec, salida, semilla=1, solo_efectos=None):
    e = Elegir(spec, semilla)
    e.render(salida, solo_efectos=solo_efectos)
    g = e.g
    return Path(salida), dict(protagonista=g["prota"], nombres=[nombre(c["clave"]) for c in g["cartas"]],
                              ganador=nombre(g["cartas"][g["ganador"]]["clave"]), texto=e.arriba, firma=g["firma"],
                              dur=round(e.dur, 2))


def titulo(spec, info, rnd=None):
    rnd = rnd or random.Random(info.get("firma"))
    return rnd.choice(spec.get("titulos") or TITULOS[spec["prueba"]]).format(n=nombre(info["protagonista"]).title())


if __name__ == "__main__":
    if sys.argv[1] == "demo":
        out = Path(sys.argv[2])
        for s in todas_las_combinaciones():
            if s["giros"]:
                continue
            nom = "_".join(combinacion(s))
            print(nom, render(s, out / f"{nom}.mp4", 7)[1])
    else:
        spec = json.loads(Path(sys.argv[1]).read_text())
        print(json.dumps(render(spec, sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1)[1], ensure_ascii=False))
