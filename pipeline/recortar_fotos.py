#!/usr/bin/env python3
"""
RECORTES DESDE FOTOS LIBRES (09/12, pedido del CEO: "buscá también MrBeast e IShowSpeed").
Cuando la búsqueda de PNG sin fondo (buscar_recortes.py) no encuentra nada bueno, hace el recorte desde las fotos de Wikimedia
(produccion/assets/fotos/, con licencia y autor en creditos.json): saca el fondo (rembg, BiRefNet de retratos), se queda con la persona
de la cara más grande (en fotos con gente atrás), exige 1 cara de frente con el mismo control que buscar_recortes.evaluar
(salvo el cuerpo debajo, porque las fotos cortan en el pecho) y guarda el torso como los demás.
Cada recorte anota en recortes/indice.json la foto de origen ("foto"), para poner el crédito en la descripción del video.

    python3 pipeline/recortar_fotos.py mrbeast:0,1,2,7 ishowspeed:0,2,7
"""
import io
import os
import json
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

RAIZ = Path(__file__).resolve().parents[1]
FOTOS = RAIZ / "produccion" / "assets" / "fotos"
OUT = RAIZ / "produccion" / "assets" / "recortes"
MODELO = RAIZ / "produccion" / "assets" / "modelos" / "face_detection_yunet_2023mar.onnx"


def sin_fondo(im, sesion):
    from rembg import remove
    b = io.BytesIO(); im.save(b, "PNG")
    return Image.open(io.BytesIO(remove(b.getvalue(), session=sesion))).convert("RGBA")


def cara(rgba, det):
    bgr = cv2.cvtColor(rgba[..., :3], cv2.COLOR_RGB2BGR)
    bgr[rgba[..., 3] < 30] = 255
    h, w = bgr.shape[:2]
    det.setInputSize((w, h))
    _, f = det.detect(bgr)
    if f is None or not len(f):
        return None
    f = max(f, key=lambda x: x[2] * x[3])
    x, y, fw, fh = f[:4]
    ojo_d, ojo_i, nariz = f[4:6], f[6:8], f[8:10]
    sim = abs((nariz[0] - ojo_d[0]) - (ojo_i[0] - nariz[0])) / max(fw, 1)
    return dict(caja=(float(x), float(y), float(fw), float(fh)), simetria=float(sim))


def solo_la_persona(rgba, caja):
    """Deja solo la mancha (componente conectado) que contiene la cara: borra a la gente de atrás."""
    a = (rgba[..., 3] > 40).astype(np.uint8)
    n, et = cv2.connectedComponents(a)
    x, y, fw, fh = caja
    cx, cy = int(x + fw / 2), int(y + fh / 2)
    k = et[min(cy, et.shape[0] - 1), min(cx, et.shape[1] - 1)]
    if k == 0:
        return rgba
    out = rgba.copy()
    out[..., 3] = np.where(et == k, rgba[..., 3], 0)
    return out


def busto(rgba, caja):
    """Silueta de busto centrada en la cara: angosta a la altura de la cabeza y se abre hacia los hombros (máx ±1,75 caras).
    Saca a la gente de atrás que el detector de fondo deja pegada a la persona."""
    x, y, fw, fh = caja
    cx = x + fw / 2
    h, w = rgba.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]
    abajo = np.clip((yy - (y + fh)) / fh, 0, None)                             # caras por debajo del mentón
    ancho = np.where(yy < y + fh, fw * 0.68, np.minimum(fw * 0.68 + abajo * fw * 1.4, fw * 1.75))
    m = (np.abs(xx - cx) <= ancho) & (yy >= y - fh * 0.9)
    m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), max(2.0, fw * 0.02))
    out = rgba.copy()
    out[..., 3] = (rgba[..., 3] * m).astype(np.uint8)
    return out


def recortar(clave, idx, det, sesion):
    src = FOTOS / f"{clave}_{idx}.jpg"
    im = Image.open(src).convert("RGB")
    rgba = np.asarray(sin_fondo(im, sesion)).copy()
    c = cara(rgba, det)
    if not c:
        return None, "sin cara"
    if c["simetria"] > 0.22:
        return None, f"cara de costado ({c['simetria']:.2f})"
    x, y, fw, fh = c["caja"]
    if fh < 80:
        return None, "cara chica"
    rgba = solo_la_persona(rgba, c["caja"])
    rgba = busto(rgba, c["caja"])
    rgba = solo_la_persona(rgba, c["caja"])                                   # lo que quedó suelto (restos de otros) afuera
    if (rgba[..., 3] > 40).mean() < 0.08:
        return None, "casi no quedó persona"
    t = Image.fromarray(rgba)
    bb = t.getbbox()
    torso = t.crop((bb[0], bb[1], bb[2], int(min(bb[3], y + fh * 4.2))))
    return torso, dict(score=round(fh * (1 - c["simetria"]), 1), simetria=round(c["simetria"], 2))


def main(pedidos):
    from rembg import new_session
    det = cv2.FaceDetectorYN.create(str(MODELO), "", (320, 320), 0.7)
    sesion = new_session(os.environ.get("MODELO_FONDO", "birefnet-portrait"))   # 09/12: BiRefNet separa a la persona de la gente de atrás
    (OUT / "torsos").mkdir(parents=True, exist_ok=True)
    ind_p = OUT / "indice.json"
    indice = json.loads(ind_p.read_text()) if ind_p.exists() else {}
    for p in pedidos:
        clave, _, idxs = p.partition(":")
        for idx in [int(i) for i in idxs.split(",") if i.strip()]:
            torso, info = recortar(clave, idx, det, sesion)
            if torso is None:
                print(f"{clave}_{idx}: descartada ({info})"); continue
            k = 0
            while (OUT / "torsos" / f"{clave}_{k}.png").exists():
                k += 1
            torso.save(OUT / "torsos" / f"{clave}_{k}.png")
            indice[f"{clave}_{k}"] = dict(jugador=clave, foto=f"{clave}_{idx}", origen="wikimedia+rembg", **info)
            print(f"{clave}_{k}: desde la foto {clave}_{idx} {info}")
    ind_p.write_text(json.dumps(indice, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
