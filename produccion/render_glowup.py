#!/usr/bin/env python3
"""
GLOW UP CHALLENGE (réplica de la ola de diciembre 2026: "Ronaldo vs Lamine Yamal #dressupchallenge" de Vfx__priya,
40,8 M en 35 h, 11,9 M, 6,6 M, 4,6 M; Mr Ashu 15,7 M; FootyMorph 14,7 M; Its Tenu 13,6 M; HM Fun Fact 8,4 M...
29 virales replicables con código y 178 M de vistas en 16 canales entre el 1 y el 18 de diciembre).

Qué copia (la mecánica, no los clips): dos cracks lado a lado arrancan DESASTRE (embarrados, gordos y con un pelo
ridículo) y les caen objetos desde arriba, uno por paso, que los van arreglando: ducha (se va el barro), pesas
(adelgazan con rebote), tijera (vuela el pelo) y drip (cadena y lentes). Fila de 4 pasos arriba que se va tildando.
Cierre: "WHO GLOWED UP MORE?" para que comenten, y corte seco (loop).

Diferencia con nuestro DRESSING (13-15/12, mediana ~1.700): aquel solo ponía accesorios sobre jugadores ya lindos.
Los virales grandes son TRANSFORMACIÓN de cuerpo (de mal a bien); eso es lo que replica este.

Anti-repetición (regla del canal): pareja, recorte, color de fondo, orden de pasos, peluca inicial, color del barro,
cuánto engordan, ritmo, bpm y título salen de perillas; guion_nuevo() no repite una combinación ya usada.

Uso:  python3 render_glowup.py SALIDA.mp4 [semilla]      (o importar render(guion, salida))
"""
import json
import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import replicas_base as B
from replicas_base import W, H, FPS

ROOT = Path(__file__).resolve().parent
DRESS = ROOT / "assets/dress_ia"
USADOS = ROOT / "guiones/glowup_usados.json"

JUGADORES = ["cristiano_ronaldo", "lamine_yamal", "lionel_messi", "erling_haaland", "kylian_mbapp", "neymar", "jude_bellingham"]
FONDOS = [(255, 205, 0), (0, 190, 255), (255, 120, 170), (120, 220, 90), (175, 120, 255), (255, 150, 40), (60, 220, 200), (240, 240, 240)]
PELUCAS = {"peluca_afro": (2.3, 0.45), "peluca_anime": (2.0, 0.40), "peluca_roja": (2.0, 0.40), "peluca_rosa": (1.85, 0.30),
           "peluca_morada": (1.85, 0.30), "peluca_violeta": (1.7, 0.40)}
BARROS = {"barro": (92, 60, 30), "barro_oscuro": (55, 40, 28), "slime": (90, 150, 40)}
ORDENES = [["ducha", "pesas", "tijera", "drip"], ["pesas", "ducha", "tijera", "drip"],
           ["ducha", "tijera", "pesas", "drip"], ["tijera", "ducha", "pesas", "drip"]]
ROTULO = {"ducha": "SHOWER", "pesas": "GYM", "tijera": "HAIRCUT", "drip": "DRIP"}
TITULOS = ["{a} vs {b} Glow Up Challenge 😱🔥 Who won?", "{a} vs {b}: from mess to GOAT 🔥 Who glowed up more?",
           "Glow Up Challenge: {a} vs {b} 😂🔥 Who did it better?", "{a} or {b}? 4-step glow up 😱 Who wins?"]

CARA = 185                           # ancho de la cara en px
X_CARAS = (300, 785)                 # centro de cara de cada uno
Y_MENTON = 800


# ---------------------------------------------------------------- guion
def guion_nuevo(semilla=None, usados=None):
    """usados: firmas ya salidas (la fábrica pasa las suyas, guardadas en variedad.json); si no, el archivo local."""
    rnd = random.Random(semilla)
    if usados is None:
        usados = set(json.loads(USADOS.read_text())) if USADOS.exists() else set()
    for _ in range(200):
        a, b = rnd.sample(JUGADORES, 2)
        g = {"a": rnd.choice(B.LIMPIOS[a]), "b": rnd.choice(B.LIMPIOS[b]), "na": B.nombre(a), "nb": B.nombre(b),
             "fondo": rnd.choice(FONDOS), "orden": rnd.choice(ORDENES), "peluca": rnd.choice(list(PELUCAS)),
             "barro": rnd.choice(list(BARROS)), "gordo": round(rnd.uniform(0.36, 0.5), 2),
             "t_paso": round(rnd.uniform(2.1, 2.5), 2), "bpm": rnd.choice([108, 114, 120, 126]),
             "semilla": rnd.randrange(10 ** 6)}
        firma = "|".join([g["a"], g["b"], str(g["fondo"]), "-".join(g["orden"]), g["peluca"], g["barro"]])
        if firma not in usados:
            g["firma"] = firma
            g["titulo"] = rnd.choice(TITULOS).format(a=g["na"].title(), b=g["nb"].title())
            return g
    raise RuntimeError("no quedan combinaciones nuevas")


def marcar_usado(g):
    usados = json.loads(USADOS.read_text()) if USADOS.exists() else []
    usados.append(g["firma"]); USADOS.parent.mkdir(exist_ok=True); USADOS.write_text(json.dumps(usados, indent=0))


# ---------------------------------------------------------------- dibujos de objetos
def ducha(s):
    im = Image.new("RGBA", (int(260 * s), int(200 * s))); d = ImageDraw.Draw(im)
    d.rounded_rectangle((im.width * 0.44, 0, im.width * 0.56, im.height * 0.45), 8, fill=(170, 175, 185), outline=(90, 95, 105), width=4)
    d.ellipse((0, im.height * 0.38, im.width, im.height * 0.98), fill=(200, 205, 215), outline=(90, 95, 105), width=6)
    for i in range(14):
        a = i / 14 * 2 * math.pi
        x, y = im.width / 2 + math.cos(a) * im.width * 0.32, im.height * 0.68 + math.sin(a) * im.height * 0.16
        d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(60, 70, 85))
    return im


def pesa(s):
    im = Image.new("RGBA", (int(330 * s), int(150 * s))); d = ImageDraw.Draw(im); w, h = im.size
    d.rounded_rectangle((w * 0.1, h * 0.42, w * 0.9, h * 0.58), 6, fill=(150, 150, 160), outline=(40, 40, 45), width=3)
    for x0 in (0.0, 0.12, 0.76, 0.88):
        d.rounded_rectangle((w * x0, h * 0.05, w * (x0 + 0.12), h * 0.95), 10, fill=(40, 40, 48), outline=(15, 15, 18), width=4)
    d.text((w / 2, h * 0.25), "20 KG", font=B.fuente(int(26 * s)), fill=(255, 255, 255), anchor="mm", stroke_width=3, stroke_fill=(0, 0, 0))
    return im


def tijera(s, abierta):
    im = Image.new("RGBA", (int(220 * s), int(220 * s))); d = ImageDraw.Draw(im); w, h = im.size
    px, py = w / 2, h * 0.55
    for lado in (-1, 1):
        ang = math.radians(-90 + lado * (6 + 22 * abierta))
        tip = (px + math.cos(ang) * h * 0.52, py + math.sin(ang) * h * 0.52)
        nrm = (math.cos(ang + math.pi / 2) * 13 * s, math.sin(ang + math.pi / 2) * 13 * s)
        d.polygon([(px + nrm[0], py + nrm[1]), tip, (px - nrm[0], py - nrm[1])], fill=(215, 220, 228), outline=(80, 85, 95))
        ba = math.radians(90 - lado * (14 + 18 * abierta))
        cx, cy = px + math.cos(ba) * h * 0.3, py + math.sin(ba) * h * 0.3
        d.line([(px, py), (cx, cy)], fill=(220, 40, 50), width=int(16 * s))
        d.ellipse((cx - 30 * s, cy - 30 * s, cx + 30 * s, cy + 30 * s), outline=(220, 40, 50), width=int(13 * s))
    d.ellipse((px - 9 * s, py - 9 * s, px + 9 * s, py + 9 * s), fill=(60, 60, 70))
    return im


def png(nombre, ancho):
    im = Image.open(DRESS / f"{nombre}.png").convert("RGBA"); im = im.crop(im.getbbox())
    return im.resize((max(1, int(ancho)), max(1, int(im.height * ancho / im.width))), Image.LANCZOS)


# ---------------------------------------------------------------- persona
class Persona:
    PAD_X, PAD_TOP = 320, 420

    def __init__(self, archivo, xcara, g, rnd):
        self.r = B.Recorte(archivo, CARA)
        r = self.r
        self.xcara = xcara
        # lienzo local con margen para la peluca
        self.lw, self.lh = r.w + 2 * self.PAD_X, r.h + self.PAD_TOP
        self.ox = xcara - (r.cx + self.PAD_X)                   # dónde va el lienzo local en pantalla
        self.oy = Y_MENTON - (r.menton + self.PAD_TOP)
        self.cx_l, self.menton_l = r.cx + self.PAD_X, r.menton + self.PAD_TOP
        self.ojos_l = r.ojos + self.PAD_TOP
        self.cejas_l = self.ojos_l - 0.22 * r.cara
        self.base = Image.new("RGBA", (self.lw, self.lh)); self.base.paste(r.im, (self.PAD_X, self.PAD_TOP), r.im)
        a = np.asarray(self.base.getchannel("A"), np.float32)                     # el borde de abajo se funde (no queda cortado)
        fade = np.clip((self.lh - np.arange(self.lh)) / (0.16 * r.h), 0, 1)[:, None]
        self.base.putalpha(Image.fromarray((a * fade).astype(np.uint8)))
        self.barro = self._barro(BARROS[g["barro"]], rnd)
        an, fy = PELUCAS[g["peluca"]]
        self.peluca = png(g["peluca"], r.cara * an)
        self.peluca_xy = (self.cx_l - self.peluca.width / 2, self.cejas_l - 0.25 * r.cara - self.peluca.height * fy)
        self.gordo_max = g["gordo"]

    def _barro(self, col, rnd):
        a = np.asarray(self.base)[:, :, 3].astype(np.float32) / 255
        manchas = Image.new("L", (self.lw, self.lh)); d = ImageDraw.Draw(manchas)
        for _ in range(70):
            x = rnd.uniform(self.PAD_X, self.PAD_X + self.r.w); y = rnd.uniform(self.PAD_TOP, self.lh)
            rr = rnd.uniform(25, 90)
            d.ellipse((x - rr, y - rr * 0.7, x + rr, y + rr * 0.7), fill=rnd.randint(150, 235))
        m = np.asarray(manchas.filter(ImageFilter.GaussianBlur(14)), np.float32) / 255
        # la cara se tiene que reconocer en el primer segundo: ahí el barro es leve
        yy, xx = np.mgrid[0:self.lh, 0:self.lw].astype(np.float32)
        cara = ((xx - self.cx_l) / (self.r.cara * 0.6)) ** 2 + ((yy - (self.ojos_l + self.menton_l) / 2) / (self.r.cara * 0.75)) ** 2 < 1
        cara = np.asarray(Image.fromarray((cara * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(20)), np.float32) / 255
        m = m * (1 - 0.75 * cara)
        rgb = np.asarray(self.base)[:, :, :3].astype(np.float32)
        k = (0.38 * (1 - 0.6 * cara))[..., None]
        tinte = rgb * (1 - k) + np.array(col, np.float32) * k                    # el cuerpo queda opaco y sucio
        sucio = tinte * (1 - m[..., None]) + np.array(col, np.float32) * 0.8 * m[..., None]
        out = np.dstack([np.clip(sucio, 0, 255), a * 255]).astype(np.uint8)
        return Image.fromarray(out, "RGBA")

    def imagen(self, barro, gordo, peluca):
        """barro 0..1, gordo 0..1 (fracción del máximo), peluca: None o (dx, dy, ang, alpha)."""
        im = self.base.copy()
        if barro > 0.01:
            b = self.barro.copy(); b.putalpha(b.getchannel("A").point(lambda v: int(v * barro)))
            im.alpha_composite(b)
        if peluca is not None:
            dx, dy, ang, al = peluca
            p = self.peluca if ang == 0 else self.peluca.rotate(ang, expand=True, resample=Image.BICUBIC)
            if al < 1:
                p = p.copy(); p.putalpha(p.getchannel("A").point(lambda v: int(v * al)))
            im.alpha_composite(p, (int(self.peluca_xy[0] + dx - (p.width - self.peluca.width) / 2), int(self.peluca_xy[1] + dy)))
        if gordo > 0.003:
            return self._engordar(im, gordo)
        return im, (int(self.ox), int(self.oy))

    def _engordar(self, im, gordo):
        """Estira cada fila hacia los costados: poco en la cara, mucho en la panza (se lee 'gordo' al instante)."""
        a = np.asarray(im, np.float32)
        h, w = a.shape[:2]
        y = np.arange(h, dtype=np.float32)
        panza = np.clip((y - self.menton_l) / (0.9 * self.r.cara), 0, 1)        # 0 en el mentón, 1 en el pecho para abajo
        perfil = np.where(y < self.menton_l, 0.45, 0.45 + 0.55 * panza)
        sx = 1 + self.gordo_max * gordo * perfil                                 # factor por fila
        extra = int(w * self.gordo_max * gordo * 0.6)
        wo = w + 2 * extra
        xo = np.arange(wo, dtype=np.float32) - extra
        src = self.cx_l + (xo[None, :] - self.cx_l) / sx[:, None]
        x0 = np.floor(src).astype(np.int32); fr = (src - x0)[..., None]
        ok = (x0 >= 0) & (x0 < w - 1)
        x0c = np.clip(x0, 0, w - 2)
        rows = np.arange(h)[:, None]
        out = a[rows, x0c] * (1 - fr) + a[rows, x0c + 1] * fr
        out[~ok] = 0
        return Image.fromarray(out.astype(np.uint8), "RGBA"), (int(self.ox - extra), int(self.oy))

    # puntos en pantalla (cuerpo ya flaco)
    def cabeza_sup(self):
        return self.xcara, self.oy + self.cejas_l - 0.45 * self.r.cara

    def cuello(self):
        return self.xcara, Y_MENTON + 0.05 * self.r.cara

    def ojos(self):
        return self.xcara, self.oy + self.ojos_l


# ---------------------------------------------------------------- render
def render(g, salida):
    rnd = random.Random(g["semilla"])
    salida = Path(salida); salida.parent.mkdir(parents=True, exist_ok=True)
    fondo = B.fondo_liso(g["fondo"])
    P = [Persona(g["a"], X_CARAS[0], g, rnd), Persona(g["b"], X_CARAS[1], g, rnd)]
    T0, TP = 0.12, g["t_paso"]
    pasos = g["orden"]
    T_FIN = T0 + len(pasos) * TP
    DUR = T_FIN + 1.7
    mez = B.Mezcla(DUR)
    cadena = png("cadena_oro", CARA * 1.45); lentes = png("lentes_negros", CARA * 1.12)
    ducha_im, pesa_im = ducha(1.0), pesa(1.0)
    oscuro = sum(g["fondo"]) > 600
    tinta = (25, 25, 25) if oscuro else (255, 255, 255)
    gotas = [(rnd.uniform(-90, 90), rnd.uniform(0, 1), rnd.uniform(0.8, 1.2)) for _ in range(40)]
    mechones = [(rnd.uniform(-1, 1), rnd.uniform(0.6, 1.4), rnd.uniform(-40, 40)) for _ in range(2)]

    # momentos de sonido
    for k, paso in enumerate(pasos):
        t = T0 + k * TP
        mez.add(t, B.whoosh(0.35, k + 1), 0.8)
        if paso == "ducha":
            mez.add(t + 0.65, B.agua(1.0, k), 1.0)
        elif paso == "pesas":
            mez.add(t + 0.7, B.golpe(), 1.0)
            for j in range(3):
                mez.add(t + 0.8 + j * 0.16, B.pluck(392 * 2 ** (j * 4 / 12), 0.3, 0.14))
        elif paso == "tijera":
            for j in range(3):
                mez.add(t + 0.8 + j * 0.17, B.tijera())
        else:
            mez.add(t + 0.7, B.ding(0.6, 1568), 0.8); mez.add(t + 1.15, B.ding(0.6, 1760), 0.8)
        mez.add(t + TP * 0.82, B.ding(0.8, [1046, 1175, 1318, 1568][k]), 1.0)
    mez.add(T_FIN, B.brillo(1.4), 1.0)
    mez.add(T_FIN + 0.1, B.meme("wow_0.mp3", 0.45))

    def estado(t):
        """barro, gordo, peluca(dx,dy,ang,alpha) o None, drip (cadena_u, lentes_u)."""
        barro, gordo, pel, drip = 1.0, 1.0, (0, 0, 0, 1.0), (0.0, 0.0)
        for k, paso in enumerate(pasos):
            u = (t - (T0 + k * TP)) / TP
            if u <= 0:
                continue
            if paso == "ducha":
                barro = 1 - B.suave((u - 0.32) / 0.33)
            elif paso == "pesas":
                v = min(max((u - 0.33) / 0.35, 0), 1)
                gordo = max(0.0, math.exp(-5 * v) * math.cos(7 * v)) if v > 0 else 1.0
                gordo = gordo if v < 1 else 0.0
            elif paso == "tijera":
                v = (u - 0.5) / 0.35
                if v >= 1.2:
                    pel = None
                elif v > 0:
                    pel = (mechones[0][0] * 160 * v, 900 * v * v, 50 * v * mechones[0][1], max(0.0, 1 - v))
            else:
                drip = (min(max((u - 0.05) / 0.25, 0), 1), min(max((u - 0.25) / 0.25, 0), 1))
        return barro, gordo, pel, drip

    video = B.Video(salida.with_name(salida.stem + "_mudo.mp4"))
    n = int(DUR * FPS)
    for f in range(n):
        t = f / FPS
        im = fondo.copy()
        dr = ImageDraw.Draw(im)
        # cabecera
        B.texto(dr, (W / 2, 150), "GLOW UP CHALLENGE", 96, tinta, 8, (0, 0, 0) if not oscuro else (255, 255, 255))
        vs = f"{g['na']}  vs  {g['nb']}"
        B.texto(dr, (W / 2, 250), vs, B.ajustar(vs, 64, 900), (255, 230, 0) if not oscuro else (200, 30, 30), 7)
        # fila de pasos
        for k, paso in enumerate(pasos):
            x = 175 + k * 243; y = 365
            hecho = t >= T0 + k * TP + TP * 0.82
            activo = T0 + k * TP <= t < T0 + (k + 1) * TP
            dr.rounded_rectangle((x - 108, y - 46, x + 108, y + 46), 22, fill=(255, 255, 255) if not activo else (255, 235, 60),
                                 outline=(0, 0, 0), width=5)
            dr.ellipse((x - 98, y - 32, x - 34, y + 32), fill=(0, 0, 0))
            B.texto(dr, (x - 66, y), f"{k + 1}", 44, (255, 255, 255), 0)
            B.texto(dr, (x + 32, y), ROTULO[paso], B.ajustar(ROTULO[paso], 38, 126), (0, 0, 0), 0)
            if hecho:
                B.check(dr, x + 92, y - 36, 26)
        barro, gordo, pel, drip = estado(t)
        for p in P:
            ip, xy = p.imagen(barro, gordo, pel)
            im.paste(ip, xy, ip)
        dr = ImageDraw.Draw(im)
        # objetos que caen
        for k, paso in enumerate(pasos):
            u = (t - (T0 + k * TP)) / TP
            if not 0 <= u <= 1:
                continue
            for j, p in enumerate(P):
                uj = u - 0.04 * j
                hx, hy = p.cabeza_sup()
                if paso == "ducha":
                    yd = -250 + (hy - 175 + 250) * B.caer(uj / 0.3)
                    if uj > 0.72:
                        yd -= (uj - 0.72) / 0.28 * 1500
                    if 0.3 < uj < 0.72:
                        for gx, gf, gv in gotas:
                            yy = hy - 120 + ((uj * 7 * gv + gf) % 1) * 520
                            dr.line([(hx + gx * 1.2, yy), (hx + gx * 1.25, yy + 38)], fill=(120, 200, 255), width=5)
                    im.paste(ducha_im, (int(hx - ducha_im.width / 2), int(yd)), ducha_im)
                elif paso == "pesas":
                    yd = -200 + (Y_MENTON + 260 + 200) * B.caer(uj / 0.33)
                    if uj > 0.75:
                        yd += (uj - 0.75) / 0.25 * 1400
                    im.paste(pesa_im, (int(hx - pesa_im.width / 2), int(yd)), pesa_im)
                elif paso == "tijera":
                    yd = -220 + (hy - 120 + 220) * B.caer(uj / 0.3)
                    if uj > 0.85:
                        yd -= (uj - 0.85) / 0.15 * 1300
                    ab = abs(math.sin(max(0.0, uj - 0.33) * 26)) if 0.33 < uj < 0.55 else 1.0
                    ti = tijera(1.0, ab)
                    im.paste(ti, (int(hx + 40 - ti.width / 2), int(yd)), ti)
                else:
                    cu, le = drip
                    if cu > 0:
                        cx, cy = p.cuello(); yc = -400 + (cy + 400) * B.caer(cu)
                        im.paste(cadena, (int(cx - cadena.width / 2), int(yc)), cadena)
                    if le > 0:
                        ex, ey = p.ojos(); ye = -300 + (ey - lentes.height / 2 + 300) * B.caer(le)
                        im.paste(lentes, (int(ex - lentes.width / 2), int(ye)), lentes)
        # el drip queda puesto después de su paso
        if "drip" in pasos and t > T0 + (pasos.index("drip") + 1) * TP:
            for p in P:
                cx, cy = p.cuello(); im.paste(cadena, (int(cx - cadena.width / 2), int(cy)), cadena)
                ex, ey = p.ojos(); im.paste(lentes, (int(ex - lentes.width / 2), int(ey - lentes.height / 2)), lentes)
        # cierre
        if t >= T_FIN:
            v = t - T_FIN
            dr = ImageDraw.Draw(im)
            for p in P:
                for i in range(8):
                    a = i / 8 * 2 * math.pi + v * 2
                    x = p.xcara + math.cos(a) * 230; y = Y_MENTON - 60 + math.sin(a) * 260
                    r = 10 + 8 * abs(math.sin(v * 6 + i))
                    dr.polygon([(x, y - r * 2), (x + r * 0.5, y - r * 0.5), (x + r * 2, y), (x + r * 0.5, y + r * 0.5),
                                (x, y + r * 2), (x - r * 0.5, y + r * 0.5), (x - r * 2, y), (x - r * 0.5, y - r * 0.5)], fill=(255, 245, 160))
            esc = min(1.0, v / 0.25)
            B.texto(dr, (W / 2, 1460), "WHO GLOWED UP MORE?", int(84 * (0.6 + 0.4 * esc)), (255, 255, 255), 9)
            B.texto(dr, (W / 2, 1560), f"{g['na']} or {g['nb']}? COMMENT", B.ajustar(f"{g['na']} or {g['nb']}? COMMENT", 54, 950), (255, 230, 0), 7)
        video.cuadro(im)
    video.cerrar()
    mez.unir(salida.with_name(salida.stem + "_mudo.mp4"), salida, g["bpm"])
    return salida


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1].endswith(".json"):          # modo fábrica: python3 render_x.py guion.json
        g = json.loads(Path(sys.argv[1]).read_text())
        out = ROOT / "salida" / g["id"] / "short.mp4"
        render(g, out)
        print(out)
        sys.exit(0)
    out = sys.argv[1] if len(sys.argv) > 1 else "salida/glowup_prueba.mp4"
    sem = int(sys.argv[2]) if len(sys.argv) > 2 else None
    g = guion_nuevo(sem)
    print(json.dumps(g, ensure_ascii=False))
    render(g, out)
