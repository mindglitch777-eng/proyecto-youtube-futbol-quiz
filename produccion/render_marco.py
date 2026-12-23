#!/usr/bin/env python3
"""
FOTO PERFECTA ("Who completes the photo?"). Réplica de la mecánica de pro Rider: "Wait for the PERFECT FIT! Ronaldo
Football Edition" (1,76 M) y "Who will Ronaldo choose to stand next to..." (1,59 M), primos directos de nuestros mejores
formatos (CABEZAS, CINTA: probar hasta que encaja).

Cómo es: un marco de foto con un crack a la izquierda y la SILUETA BLANCA de su dupla histórica a la derecha
(Messi + Neymar, Xavi + Iniesta, Kroos + Modrić...). Van entrando candidatos que no calzan con la silueta: se ve el
blanco asomando, X roja, buzz, se caen y quedan tachados abajo (uno suele ser una celebridad: MrBeast, Speed o Khaby,
nuestro formato CELEBRIDAD es el de mejor mediana). Al final entra el correcto, calza exacto, flash de cámara y
"PERFECT FIT". La pregunta del título hace que la gente comente el nombre antes de que aparezca.

Anti-repetición: dupla, recortes, cantidad y orden de señuelos, celebridad sí/no, estilo de marco, estadio de fondo,
velocidad y título salen de perillas; guion_nuevo() no repite una combinación ya usada.

Uso:  python3 render_marco.py SALIDA.mp4 [semilla]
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
USADOS = ROOT / "guiones/marco_usados.json"
FONDOS = ROOT / "assets/fondos"

R = {  # recortes limpios (sin marca de agua, silueta clara)
    "lionel_messi": "lionel_messi_0", "neymar": "neymar_3", "luis_su_rez": "luis_su_rez_0",
    "cristiano_ronaldo": "cristiano_ronaldo_0", "karim_benzema": "karim_benzema_3", "vin_cius_j_nior": "vin_cius_j_nior_13",
    "rodrygo": "rodrygo_2", "xavi": "xavi_2", "andr_s_iniesta": "andr_s_iniesta_2", "pedri": "pedri_2", "gavi": "gavi_1",
    "toni_kroos": "toni_kroos_1", "luka_modri": "luka_modri_1", "lamine_yamal": "lamine_yamal_0",
    "nico_williams": "nico_williams_3", "erling_haaland": "erling_haaland_1", "kevin_de_bruyne": "kevin_de_bruyne_2",
    "sergio_ramos": "sergio_ramos_0", "iker_casillas": "iker_casillas_0", "ronaldinho": "ronaldinho_3",
    "kylian_mbapp": "kylian_mbapp_10", "ousmane_demb_l": "ousmane_demb_l_3", "jude_bellingham": "jude_bellingham_1",
    "mrbeast": "mrbeast_0", "ishowspeed": "ishowspeed_0", "khaby_lame": "khaby_lame_3",
}
DUOS = [("lionel_messi", "neymar"), ("lionel_messi", "luis_su_rez"), ("cristiano_ronaldo", "karim_benzema"),
        ("vin_cius_j_nior", "rodrygo"), ("xavi", "andr_s_iniesta"), ("pedri", "gavi"), ("toni_kroos", "luka_modri"),
        ("lamine_yamal", "nico_williams"), ("erling_haaland", "kevin_de_bruyne"), ("sergio_ramos", "iker_casillas"),
        ("ronaldinho", "lionel_messi"), ("kylian_mbapp", "ousmane_demb_l"), ("jude_bellingham", "vin_cius_j_nior")]
MARCOS = {"oro": ((212, 170, 60), (255, 225, 120)), "madera": ((120, 72, 35), (170, 110, 60)),
          "blanco": ((245, 245, 245), (255, 255, 255)), "neon": ((20, 20, 30), (0, 255, 200)), "rojo": ((180, 20, 40), (255, 80, 90))}
TITULOS = ["Who completes the photo? 📸 {a} + ???", "Wait for the PERFECT FIT 😍📸 {a} needs the duo",
           "Only one fits next to {a} 📸 Who is it?", "{a}'s perfect duo 📸 Guess before the end!"]

# geometría
MX0, MY0, MX1, MY1 = 70, 400, 1010, 1440          # interior del marco
BORDE = 34
ALTO = 840                                        # alto de cada persona dentro del marco
XS = (290, 715)                                   # centro de A y de la silueta (coordenadas de pantalla)


def guion_nuevo(semilla=None, usados=None):
    """usados: firmas ya salidas (la fábrica pasa las suyas, guardadas en variedad.json); si no, el archivo local."""
    rnd = random.Random(semilla)
    if usados is None:
        usados = set(json.loads(USADOS.read_text())) if USADOS.exists() else set()
    for _ in range(300):
        a, b = rnd.choice(DUOS)
        if rnd.random() < 0.5:
            a, b = b, a                           # la dupla funciona para los dos lados
        pool = [k for k in R if k not in (a, b) and k not in B.CELEBRIDADES]
        n = rnd.choice([2, 3, 3, 4])
        señ = rnd.sample(pool, n)
        if rnd.random() < 0.65:
            señ[rnd.randrange(n)] = rnd.choice(B.CELEBRIDADES)
        g = {"a": a, "b": b, "señuelos": señ, "marco": rnd.choice(list(MARCOS)),
             "estadio": rnd.choice([0, 6]), "t_señuelo": round(rnd.uniform(1.25, 1.55), 2), "bpm": rnd.choice([110, 118, 124]),
             "semilla": rnd.randrange(10 ** 6)}
        firma = "|".join([a, b, ",".join(señ), g["marco"]])
        if firma not in usados:
            g["firma"] = firma
            g["titulo"] = rnd.choice(TITULOS).format(a=B.nombre(a).title())
            return g
    raise RuntimeError("no quedan combinaciones nuevas")


def marcar_usado(g):
    usados = json.loads(USADOS.read_text()) if USADOS.exists() else []
    usados.append(g["firma"]); USADOS.parent.mkdir(exist_ok=True); USADOS.write_text(json.dumps(usados, indent=0))


def persona(clave):
    """Recorte del jugador a ALTO px de alto (los busto-retrato de celebridades salen más angostos: no calzan, es el chiste)."""
    return B.Recorte(R[clave], alto=ALTO).im


def silueta(im):
    a = im.getchannel("A")
    blanco = Image.new("RGBA", im.size, (255, 255, 255, 0)); blanco.putalpha(a)
    borde = a.filter(ImageFilter.MaxFilter(9)); sombra = Image.new("RGBA", im.size, (40, 40, 40, 0)); sombra.putalpha(borde)
    out = Image.new("RGBA", im.size); out.alpha_composite(sombra); out.alpha_composite(blanco)
    return out


def render(g, salida):
    rnd = random.Random(g["semilla"])
    salida = Path(salida); salida.parent.mkdir(parents=True, exist_ok=True)
    est = Image.open(FONDOS / f"estadio_{g['estadio']}.jpg").convert("RGB")
    k = max(W / est.width, H / est.height)
    est = est.resize((int(est.width * k), int(est.height * k))).crop((0, 0, W, H))
    fondo = Image.blend(est.filter(ImageFilter.GaussianBlur(14)), Image.new("RGB", (W, H), (10, 10, 20)), 0.55)
    adentro = est.crop((MX0, MY0, MX1, MY1)).filter(ImageFilter.GaussianBlur(4))
    adentro = Image.blend(adentro, Image.new("RGB", adentro.size, (235, 235, 240)), 0.35).convert("RGBA")
    c_borde, c_luz = MARCOS[g["marco"]]

    A = persona(g["a"]); Bc = persona(g["b"]); sil = silueta(Bc)
    cand = [(k, persona(k)) for k in g["señuelos"]] + [(g["b"], Bc)]
    iw, ih = MX1 - MX0, MY1 - MY0
    base_y = ih - ALTO + 120                       # las piernas quedan cortadas por el borde de abajo
    def pos(im, xc):
        return int(xc - MX0 - im.width / 2), int(base_y + (ALTO - im.height))

    T0, TS = 0.1, g["t_señuelo"]
    n = len(g["señuelos"])
    T_OK = T0 + n * TS
    DUR = T_OK + 2.4
    mez = B.Mezcla(DUR)
    for i in range(n):
        t = T0 + i * TS
        mez.add(t, B.whoosh(0.3, i + 3), 0.9)
        mez.add(t + 0.55 * TS, B.buzz(), 1.0)
        mez.add(t + 0.78 * TS, B.golpe(), 0.6)
    mez.add(T_OK, B.whoosh(0.3, 11), 0.9)
    mez.add(T_OK + 0.42, B.flash(), 1.0)
    mez.add(T_OK + 0.5, B.ding(1.0, 1568), 1.0)
    mez.add(T_OK + 0.6, B.brillo(1.2), 1.0)
    mez.add(T_OK + 0.55, B.meme("crowd_cheer_0.mp3", 0.35))

    tachados = []
    video = B.Video(salida.with_name(salida.stem + "_mudo.mp4"))
    for f in range(int(DUR * FPS)):
        t = f / FPS
        im = fondo.copy()
        dr = ImageDraw.Draw(im)
        B.texto(dr, (W / 2, 140), "WHO COMPLETES", 92, (255, 255, 255), 8)
        B.texto(dr, (W / 2, 240), "THE PHOTO?", 92, (255, 220, 0), 8)
        # interior del marco
        cap = adentro.copy()
        cap.alpha_composite(A, pos(A, XS[0]))
        ok_u = (t - T_OK) / 0.42
        if ok_u < 1:
            cap.alpha_composite(sil, pos(sil, XS[1]))
        dc = ImageDraw.Draw(cap)
        if ok_u < 0.9:
            B.texto(dc, (XS[1] - MX0, 120), "?", 150, (40, 40, 40), 0)
        # candidato actual
        i = int((t - T0) // TS) if t < T_OK else n
        if t >= T0:
            nombre, ci = cand[min(i, n)]
            if i < n:
                u = (t - T0 - i * TS) / TS
                ent = B.suave(u / 0.3)
                x = XS[1] + (1 - ent) * 700
                y_off = 0
                if u > 0.42:
                    x += math.sin((u - 0.42) * 70) * 14 * max(0, 1 - (u - 0.42) / 0.3)
                if u > 0.72:
                    y_off = ((u - 0.72) / 0.28) ** 2 * 1300
                px, py = pos(ci, x)
                cap.alpha_composite(ci, (px, py + int(y_off)))
                if 0.42 < u < 0.78:
                    B.cruz(dc, XS[1] - MX0, 430, 120)
                if u > 0.78 and nombre not in tachados:
                    tachados.append(nombre)
            else:
                u = (t - T_OK) / 0.42
                x = XS[1] + (1 - B.suave(u)) * 700
                px, py = pos(ci, x)
                cap.alpha_composite(ci, (px, py))
        im.paste(cap, (MX0, MY0), cap)
        dr = ImageDraw.Draw(im)
        dr.rounded_rectangle((MX0 - BORDE, MY0 - BORDE, MX1 + BORDE, MY1 + BORDE), 26, outline=c_borde, width=BORDE)
        dr.rounded_rectangle((MX0 - BORDE + 6, MY0 - BORDE + 6, MX1 + BORDE - 6, MY1 + BORDE - 6), 22, outline=c_luz, width=5)
        dr.rounded_rectangle((MX0 - 4, MY0 - 4, MX1 + 4, MY1 + 4), 10, outline=c_luz, width=4)
        # nombre de A en el marco
        B.texto(dr, (XS[0], MY1 - 50), B.nombre(g["a"]), 58, (255, 255, 255), 7)
        # tachados
        for j, nm in enumerate(tachados):
            x = 150 + j * 260; y = 1580
            txt = B.nombre(nm); tam = B.ajustar(txt, 46, 220)
            dr.rounded_rectangle((x - 120, y - 40, x + 120, y + 40), 18, fill=(255, 255, 255), outline=(0, 0, 0), width=4)
            B.texto(dr, (x, y), txt, tam, (60, 60, 60), 0)
            dr.line([(x - 105, y), (x + 105, y)], fill=(235, 40, 40), width=8)
        # final
        if t >= T_OK + 0.42:
            v = t - T_OK - 0.42
            if v < 0.18:
                fl = Image.new("RGB", (W, H), (255, 255, 255))
                im = Image.blend(im, fl, 0.85 * (1 - v / 0.18)); dr = ImageDraw.Draw(im)
            B.texto(dr, (XS[1], MY1 - 50), B.nombre(g["b"]), 58, (255, 255, 255), 7)
            esc = min(1.0, v / 0.2)
            B.texto(dr, (W / 2, 1720), "PERFECT FIT!", int(110 * (0.5 + 0.5 * esc)), (60, 230, 90), 9)
            B.check(dr, XS[1] + 210, MY0 + 80, 52)
            for s in range(10):
                a = s / 10 * 2 * math.pi + v * 1.6
                x = W / 2 + math.cos(a) * 520; y = (MY0 + MY1) / 2 + math.sin(a) * 620
                r = 9 + 7 * abs(math.sin(v * 5 + s))
                dr.polygon([(x, y - r * 2), (x + r * 0.5, y - r * 0.5), (x + r * 2, y), (x + r * 0.5, y + r * 0.5),
                            (x, y + r * 2), (x - r * 0.5, y + r * 0.5), (x - r * 2, y), (x - r * 0.5, y - r * 0.5)], fill=(255, 240, 150))
        elif t >= T0:
            B.texto(dr, (W / 2, 1720), "WAIT FOR THE PERFECT FIT", 62, (255, 255, 255), 7)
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
    out = sys.argv[1] if len(sys.argv) > 1 else "salida/marco_prueba.mp4"
    sem = int(sys.argv[2]) if len(sys.argv) > 2 else None
    g = guion_nuevo(sem)
    print(json.dumps(g, ensure_ascii=False))
    render(g, out)
