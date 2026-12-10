#!/usr/bin/env python3
"""
DRESSING CHALLENGE (apuesta 1 del CEO, 10/12). Réplica del formato de los virales de la semana (Yamal vs Ronaldo, 31 M / 12 M /
11 M; Gemini los desarmó segundo a segundo en datos/analisis_tendencias.json):
  - fondo liso de color, lista 1-2-3 arriba a la izquierda, los dos cracks lado a lado abajo (recortes reconocibles, sin pelar);
  - caen accesorios REALISTAS (assets/dress_ia, generados con IA y recortados) sobre los dos a la vez;
  - 1 y 2 (cadena, lentes) calzan: frenan en su lugar, ding y check verde;
  - 3: pelucas absurdas que NO van (quedan mal, X roja, se caen: el chiste) y al final la que va, con brillo;
  - pose final "WHO WEARS IT BETTER?" y corte seco al cuadro 0 (loop).
Diferencia con DRESS UP de noviembre (Issue #4): nada de cabezas peladas ni emojis; accesorios ubicados con los 68 puntos de la cara.

guion: {"id", "jugadores": ["lamine_yamal_0", "cristiano_ronaldo_1"], "nombres": ["Yamal", "Ronaldo"],
        "pasos": [{"n": "cadena_oro"}, {"n": "lentes_negros"}, {"n": "peluca_rosa", "ok": false}, ..., {"n": "corona"}],
        "fondo": [255, 214, 0], "musica": "...", "t_paso": 1.0, "t_falla": 1.3}
"""
import json
import math
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

import motor as M
import render_plinko as P

ROOT = Path(__file__).resolve().parent
W, H, FPS = 1080, 1920, 30
IA = ROOT / "assets" / "dress_ia"
REC = ROOT / "assets" / "recortes" / "torsos"
CARA_A = 185                                     # ancho de la cara (oreja a oreja, puntos 0-16) en px
Y_MENTON = 1230                                  # la cara queda arriba de Y=1450 (debajo tapa la interfaz de YouTube)
VERDE, ROJO = (40, 190, 70), (235, 40, 40)

# lugar, ancho en caras, y dónde se apoya (fracción del alto de la imagen que va al punto de anclaje)
ACC = {
    "cadena_oro": ("cuello", 1.45, 0.0), "cadena_diamantes": ("cuello", 1.45, 0.0), "cadena_doble": ("cuello", 1.5, 0.0),
    "lentes_negros": ("ojos", 1.12, 0.5), "lentes_dorados": ("ojos", 1.15, 0.5), "lentes_corazon": ("ojos", 1.2, 0.5),
    "lentes_futuristas": ("ojos", 1.25, 0.5),
    "peluca_rosa": ("cabeza", 1.85, 0.30), "peluca_afro": ("cabeza", 2.3, 0.45), "peluca_anime": ("cabeza", 2.0, 0.40),
    "peluca_rubia": ("cabeza", 1.95, 0.28), "peluca_roja": ("cabeza", 2.0, 0.40), "peluca_morada": ("cabeza", 1.85, 0.30), "peluca_violeta": ("cabeza", 1.7, 0.40), "panuelo_rastas": ("cabeza", 1.75, 0.22),
    "corona": ("sombrero", 1.0, 0.92), "gorro_vaquero": ("sombrero", 2.0, 0.80), "gorra_hacia_atras": ("sombrero", 1.35, 0.80),
    "durag": ("cabeza", 1.45, 0.30), "bigote": ("boca", 0.62, 0.5),
}
NOMBRE = {"cuello": "CHAIN", "ojos": "SHADES", "cabeza": "HAIR", "sombrero": "HAT", "boca": "MUSTACHE"}
NOMBRE_N = {"corona": "CROWN", "durag": "DURAG", "panuelo_rastas": "BANDANA", "gorra_hacia_atras": "CAP", "gorro_vaquero": "COWBOY HAT",
            "cadena_diamantes": "ICE CHAIN", "lentes_corazon": "HEART SHADES"}


# ---------------------------------------------------------------- caras
@lru_cache(maxsize=1)
def _modelos():
    MOD = ROOT / "assets" / "modelos"
    det = cv2.FaceDetectorYN.create(str(MOD / "face_detection_yunet_2023mar.onnx"), "", (320, 320), 0.6)
    lbf = cv2.face.createFacemarkLBF(); lbf.loadModel(str(MOD / "lbfmodel.yaml"))
    return det, lbf


def pelar(im, p):
    """10/12 (CEO: "probá pelados", como el viral de 31 M). Solo se tocan los píxeles que son PELO (lejos del color de la piel
    de las mejillas en Lab): adentro del cráneo pasan a piel sombreada, afuera del cráneo se borran. La frente queda original,
    así no hay línea de corte (el DRESS de noviembre pintaba todo desde las cejas)."""
    a = np.asarray(im.getchannel("A"), np.float32)
    rgb = np.asarray(im.convert("RGB"), np.float32)
    h, w = a.shape
    A = float(np.linalg.norm(p[16] - p[0])); cx = (p[0, 0] + p[16, 0]) / 2; cejas = float(p[17:27, 1].min())
    parches = []
    for k in (27, 28, 29):                                                      # tabique de la nariz: piel limpia (sin barba ni sombra)
        x0, y0 = int(p[k, 0]), int(p[k, 1])
        parches.append(rgb[y0 - 3:y0 + 3, x0 - 3:x0 + 3].reshape(-1, 3))
    for k in (2, 14):
        x0, y0 = int((p[k, 0] + p[30, 0]) / 2), int(p[k, 1] - A * 0.08)
        parches.append(rgb[y0 - 3:y0 + 3, x0 - 3:x0 + 3].reshape(-1, 3))
    piel = np.median(np.vstack(parches), 0)
    lab = cv2.cvtColor(rgb.astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)
    lab_p = cv2.cvtColor(piel.reshape(1, 1, 3).astype(np.uint8), cv2.COLOR_RGB2LAB).astype(np.float32)[0, 0]
    dist = np.sqrt(((lab[..., 1:] - lab_p[1:]) ** 2).sum(-1) + (1.0 * (lab[..., 0] - lab_p[0])).clip(-999, 0) ** 2
                   + (0.5 * (lab[..., 0] - lab_p[0])).clip(0, 999) ** 2)                    # más oscuro, más claro (rubio) o de otro tono
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    sien = float((p[0, 1] + p[16, 1]) / 2)
    rx, ry = A * 0.52, (sien - cejas) + A * 0.50                                  # el cráneo mide lo mismo que la cara en las sienes
    cyk = sien                                                                    # sigue el contorno sin escalón
    e = (np.abs((xx - cx) / rx) ** 2.6 + np.abs((yy - cyk) / ry) ** 2.6) ** (2 / 2.6)   # superelipse: tapa redonda, no huevo
    arriba = yy < cejas - A * 0.02
    pelo = (dist > 20) & arriba & (a > 40)
    pelo = cv2.morphologyEx(pelo.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)).astype(bool)
    craneo = (e <= 1) & (yy < cyk)
    ojos = float(p[36:48, 1].min())
    patilla = pelo & (yy < ojos) & (np.abs(xx - cx) < A * 0.64)                # pelo de los costados hasta los ojos
    pinta = ((pelo | ((a < 128) & arriba)) & craneo) | patilla                                # pelo o hueco adentro del cráneo → piel
    luz = np.clip(1.06 - 0.22 * e - 0.08 * ((xx - cx + A * 0.15) / A) ** 2, 0.74, 1.1)
    calva = piel[None, None, :] * 0.95 * luz[..., None]
    calva += (np.exp(-(((xx - cx + A * 0.13) / (A * 0.17)) ** 2 + ((yy - (cyk - ry * 0.6)) / (A * 0.09)) ** 2)) * 34)[..., None]
    calva += np.random.default_rng(0).normal(0, 2.2, calva.shape)
    m = cv2.GaussianBlur(pinta.astype(np.float32), (0, 0), max(1.0, A * 0.018))
    sube = np.clip((cejas - A * 0.22 - yy) / (A * 0.28), 0, 1) * craneo          # arriba de la frente siempre es cráneo (degradé largo)
    m = np.maximum(m, cv2.GaussianBlur(sube.astype(np.float32), (0, 0), A * 0.03))[..., None]
    out = rgb * (1 - m) + calva * m
    alfa = a.copy()
    alfa = np.maximum(alfa, m[..., 0] * 255)
    # forma de la cabeza: cráneo ∪ cara ∪ orejas; el pelo que sobresale (arriba de la nariz y fuera de esa forma) se borra
    cab = np.zeros((h, w), np.uint8)
    cv2.fillConvexPoly(cab, cv2.convexHull(np.vstack([p[:17], [[p[16, 0], cyk], [p[0, 0], cyk]]]).astype(np.int32)), 1)
    for sgn, k in ((-1, 0), (1, 16)):
        cv2.ellipse(cab, (int(p[k, 0] + sgn * A * 0.06), int((cejas + p[33, 1]) / 2 + A * 0.06)), (int(A * 0.14), int(A * 0.30)), 0, 0, 360, 1, -1)
    cab = (cab > 0) | (e <= 1.0)
    borde = cv2.GaussianBlur(cab.astype(np.float32), (0, 0), 1.6)
    zona = yy < p[30, 1]
    alfa = np.where(zona, np.minimum(alfa, borde * 255), alfa)
    return Image.fromarray(np.dstack([np.clip(out, 0, 255), alfa]).astype(np.uint8))


@lru_cache(maxsize=16)
def jugador(clave, pelado=False):
    """Recorte del crack escalado para que la cara mida CARA_A, recortado a la altura del pecho, + sus 68 puntos."""
    im = Image.open(REC / f"{clave}.png").convert("RGBA")
    det, lbf = _modelos()
    bgr = cv2.cvtColor(np.asarray(Image.alpha_composite(Image.new("RGBA", im.size, (200, 200, 200, 255)), im).convert("RGB")), cv2.COLOR_RGB2BGR)
    det.setInputSize((bgr.shape[1], bgr.shape[0]))
    _, f = det.detect(bgr)
    if f is None or not len(f):
        raise ValueError(f"sin cara: {clave}")
    x, y, fw, fh = max(f, key=lambda c: c[2] * c[3])[:4]
    ok, pts = lbf.fit(bgr, np.array([[[x, y, fw, fh]]], np.int32))
    p = np.asarray(pts[0], np.float32).reshape(-1, 2)[:68]
    s = CARA_A / float(np.linalg.norm(p[16] - p[0]))
    im = im.resize((int(im.width * s), int(im.height * s)), Image.LANCZOS); p = p * s
    if pelado:
        im = pelar(im, p)
    return im, p


def colocar(ancho_mitad, cx_mitad, clave, pelado=False):
    im, p = jugador(clave, pelado)
    cx = (p[0, 0] + p[16, 0]) / 2
    dx = cx_mitad - cx
    dy = Y_MENTON - p[8, 1]                                                    # el torso sigue hasta abajo de la pantalla
    return im, (int(dx), int(dy)), p + np.array([dx, dy])


# ---------------------------------------------------------------- accesorios
@lru_cache(maxsize=64)
def png(n):
    return Image.open(IA / f"{n}.png").convert("RGBA")


def pieza(n, p):
    """Imagen del accesorio para la cara de puntos p + esquina de su lugar final."""
    lugar, ancho, fy = ACC[n]
    A = float(np.linalg.norm(p[16] - p[0])); cx = (p[0, 0] + p[16, 0]) / 2; cejas = float(p[17:27, 1].min())
    im = png(n); w = A * ancho
    im = im.resize((max(1, int(w)), max(1, int(im.height * w / im.width))), Image.LANCZOS)
    oi, od = p[36:42].mean(0), p[42:48].mean(0)
    ang = -math.degrees(math.atan2(od[1] - oi[1], od[0] - oi[0]))
    if lugar == "ojos":
        im = im.rotate(ang, expand=True, resample=Image.BICUBIC); c = (oi + od) / 2
        return im, (c[0] - im.width / 2, c[1] - im.height * fy)
    if lugar == "cuello":
        return im, (cx - im.width / 2, p[8, 1] + A * 0.05)
    if lugar == "boca":
        c = (p[33] + p[51]) / 2
        return im, (c[0] - im.width / 2, c[1] - im.height * fy)
    im = im.rotate(ang * 0.6, expand=True, resample=Image.BICUBIC)
    if lugar == "sombrero":                                                   # apoya sobre la frente
        return im, (cx - im.width / 2, cejas - A * 0.45 - im.height * fy)
    return im, (cx - im.width / 2, cejas - A * 0.25 - im.height * fy)         # fy: dónde está el borde de la frente en la peluca


def falla(img, xy, k):
    """Cómo queda MAL una peluca (el chiste): tapando la cara, torcida o de costado."""
    x, y = xy
    if k % 3 == 0:
        return img, (x, y + img.height * 0.45)                                   # se hunde: tapa la cara
    if k % 3 == 1:
        r = img.rotate(28, expand=True, resample=Image.BICUBIC)
        return r, (x - img.width * 0.25, y + img.height * 0.1)                   # torcida
    return img.transpose(Image.FLIP_TOP_BOTTOM), (x, y + img.height * 0.2)        # al revés


# ---------------------------------------------------------------- tiempos
VEL = 2100                                       # px/s: todo cae a la misma velocidad (cruza la pantalla en ~1 s)


def linea(g, A=None):
    """[(paso, t0, t_fin, ok)] y duración. El siguiente arranca cuando el anterior ya se trabó (o va por la mitad, si no va)."""
    t, out = 0.0, []
    for k, s in enumerate(g["pasos"]):
        d = (A["traba"][k] + 0.3 if A else g.get("t_paso", 0.95)) if s.get("ok", True) else g.get("t_falla", 0.75)
        out.append((k, t, t + d, s.get("ok", True))); t += d
    return out, t + g.get("cola", 1.6)


def suave(u):
    u = min(1.0, max(0.0, u)); return 1 - (1 - u) ** 3


def armar(g):
    js = [colocar(W / 2, W * (0.26 + 0.48 * i), c, g.get("pelados", False)) for i, c in enumerate(g["jugadores"])]
    piezas = [[pieza(s["n"], j[2]) for j in js] for s in g["pasos"]]
    traba = [max((y + img.height) / VEL for img, (x, y) in pz) for pz in piezas]   # cuándo llega a su lugar cada accesorio
    return dict(js=js, piezas=piezas, traba=traba)


ORDEN = {"cuello": 0, "boca": 1, "ojos": 2, "cabeza": 3, "sombrero": 4}


def cuadro(g, A, t, dur):
    lin, _ = linea(g, A)
    im = Image.new("RGBA", (W, H), tuple(g.get("fondo", (255, 214, 0))) + (255,))
    for j_im, xy, _ in A["js"]:
        im.alpha_composite(j_im, xy)
    capas = []
    for k, t0, t1, ok in lin:                                                  # 10/12 CEO: NADA frena ni "se sienta" mal:
        lugar = ACC[g["pasos"][k]["n"]][0]                                     # todo cae de corrido atravesando el cuerpo; el que
        if t < t0:                                                             # va se queda fijo al pasar por su lugar, el que no
            continue                                                           # sigue de largo y desaparece por abajo (la gente pausa)
        for i in range(2):
            img, (x, y) = A["piezas"][k][i]
            yc = -img.height + VEL * (t - t0)
            if ok:
                capas.append((ORDEN[lugar], img, x, min(y, yc)))
            elif yc < H:
                capas.append((ORDEN[lugar] + 10, img, x, yc))                    # el que pasa va por encima de todo
    # un accesorio que calzó en el paso 3 reemplaza (tapa) a las pelucas que fallaron: ya se fueron
    for _, img, x, y in sorted(capas, key=lambda c: c[0]):
        im.alpha_composite(img, (int(x), int(y)))
    d = ImageDraw.Draw(im)
    puestos = [(k, g["pasos"][k]) for k, t0, _, ok in lin if ok and t >= t0 + A["traba"][k]]
    actual = None
    filas = g.get("filas", 3)
    for r in range(filas):
        y = 120 + r * 112
        d.text((78, y), f"{r + 1}", font=P.fuente(96), fill=(20, 150, 255), anchor="mm", stroke_width=10, stroke_fill=(255, 255, 255))
        if r < len(puestos):
            n = puestos[r][1]["n"]
            nom = NOMBRE_N.get(n, NOMBRE[ACC[n][0]])
            d.text((132, y), nom, font=P.fuente(62), fill=VERDE, anchor="lm", stroke_width=8, stroke_fill=(255, 255, 255))
            ok_x = 132 + d.textlength(nom, font=P.fuente(62)) + 50
            tilde(d, ok_x, y, 30, VERDE)
        elif r == len(puestos) and actual and not actual[1] and t - actual[2] > 0.42:
            cruz(d, 165, y, 30, ROJO)
    if g.get("final", True) and t >= lin[-1][2] + 0.25:                        # pose final (el viral no la tiene: corta seco)
        P.texto(d, (W / 2, 560), "WHO WEARS IT BETTER?", 72, (255, 255, 255), 10)
        for i, (j_im, xy, pp) in enumerate(A["js"]):
            P.texto(d, (int(W * (0.26 + 0.48 * i)), 665), g["nombres"][i].upper(), 70, (255, 255, 255), 9)
    return im.convert("RGB")


def tilde(d, x, y, r, col):
    pts = [(x - r, y), (x - r * 0.3, y + r * 0.75), (x + r * 1.1, y - r * 0.9)]
    d.line(pts, fill=(255, 255, 255), width=int(r * 0.75), joint="curve")
    d.line(pts, fill=col, width=int(r * 0.42), joint="curve")


def cruz(d, x, y, r, col):
    for a, b in (((x - r, y - r), (x + r, y + r)), ((x - r, y + r), (x + r, y - r))):
        d.line([a, b], fill=(255, 255, 255), width=int(r * 0.75)); d.line([a, b], fill=col, width=int(r * 0.42))


def buzzer(d=0.35):
    t = np.arange(int(d * M.SR)) / M.SR
    s = np.sign(np.sin(2 * math.pi * 140 * t)) * 0.35 + np.sign(np.sin(2 * math.pi * 147 * t)) * 0.35
    return (s * np.exp(-t * 3)).astype(np.float32)


def audio(g, dur, A):
    sr = M.SR; n = int(dur * sr); fx = np.zeros(n, np.float32)

    def add(t0, sig, v=1.0):
        a = int(t0 * sr)
        if sig is None or a >= n:
            return
        b = min(n, a + len(sig)); fx[a:b] += sig[: b - a] * v
    lin, _ = linea(g, A)
    for k, t0, t1, ok in lin:
        add(t0, M.whoosh(0.4), 0.45)
        if ok:
            add(t0 + A["traba"][k], M.golpe(0.1), 0.6); add(t0 + A["traba"][k], M.ding(0.5), 0.5)
    add(lin[-1][2] + 0.25, M.ding(0.9), 0.4)
    mu = P.musica(g, dur)
    return np.tanh((mu * 0.75 + fx) * 1.1) * 0.9, np.tanh(fx * 1.1) * 0.85


def main(guion):
    g = json.loads(Path(guion).read_text())
    out = ROOT / "salida" / g["id"]; out.mkdir(parents=True, exist_ok=True)
    A = armar(g); _, dur = linea(g, A)
    mudo = out / "mudo.mp4"
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                          "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", str(mudo)], stdin=subprocess.PIPE)
    for f in range(int(round(dur * FPS))):
        p.stdin.write(np.asarray(cuadro(g, A, f / FPS, dur), np.uint8).tobytes())
    p.stdin.close(); p.wait()
    con, solo = audio(g, dur, A)
    M.mezclar(out, mudo, {"short.mp4": con, "short_solo_efectos.mp4": solo})
    print(out / "short.mp4", round(dur, 2), "s")


if __name__ == "__main__":
    main(sys.argv[1])
