#!/usr/bin/env python3
"""
Accesorios realistas para DRESSING CHALLENGE (apuesta 1, 10/12): Gemini genera cada accesorio como foto de producto sobre
fondo blanco, rembg le saca el fondo y queda un PNG recortado en produccion/assets/dress_ia/<nombre>.png.
Entrada: produccion/assets/dress_ia/pedido.json [{"n", "prompt", "lugar"}]. Solo genera los que faltan.
Salida: los PNG + indice.json (modelo usado, prompt) + hoja.jpg (hoja de control para revisar a ojo).
Corre en GitHub Actions (accesorios_ia.yml, secreto GEMINI_API_KEY). Sin Claude.
"""
import base64
import io
import json
import os
import sys
import time
from pathlib import Path

import requests
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "produccion" / "assets" / "dress_ia"
API = "https://generativelanguage.googleapis.com/v1beta"
ESTILO = ("Photorealistic studio product photo of {cosa}. Front view, perfectly centered, symmetrical, the whole object visible "
          "with margin around it. Isolated on a plain pure white background. No person, no mannequin, no head, no text, no logo, "
          "no shadow on the background. Sharp, high detail, bright even lighting.")


def modelos_imagen(key):
    """Los modelos de Gemini que generan imágenes, del más nuevo al más viejo (la lista cambia seguido: se pregunta)."""
    try:
        ms = requests.get(f"{API}/models?key={key}&pageSize=200", timeout=60).json().get("models", [])
    except Exception:
        ms = []
    nombres = [m["name"].split("/")[-1] for m in ms
               if "image" in m["name"] and "generateContent" in m.get("supportedGenerationMethods", [])]
    nombres.sort(key=lambda n: ("flash" not in n, "preview" in n, n), reverse=False)
    return nombres or ["gemini-2.5-flash-image", "gemini-2.5-flash-image-preview", "gemini-2.0-flash-preview-image-generation"]


def generar(key, modelos, prompt):
    for m in modelos:
        for intento in range(2):
            try:
                r = requests.post(f"{API}/models/{m}:generateContent?key={key}", timeout=90,
                                  json={"contents": [{"parts": [{"text": prompt}]}],
                                        "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]}})
            except requests.RequestException as e:
                print("  ", m, "sin respuesta:", type(e).__name__, flush=True); continue
            if r.status_code != 200:
                print("  ", m, r.status_code, r.text[:160], flush=True)
                if r.status_code in (400, 404, 403):
                    break                                                   # este modelo no sirve: el siguiente
                time.sleep(15 * (intento + 1)); continue
            for c in r.json().get("candidates", []):
                for p in c.get("content", {}).get("parts", []):
                    d = p.get("inlineData") or p.get("inline_data")
                    if d and d.get("data"):
                        return m, base64.b64decode(d["data"])
    return None, None


def recortar(png_bytes, sesion):
    from rembg import remove
    im = Image.open(io.BytesIO(png_bytes)).convert("RGB")
    out = remove(im, session=sesion)
    bb = out.getbbox()
    return out.crop(bb) if bb else None


def hoja(indice):
    items = [n for n in indice if (DIR / f"{n}.png").exists()]
    if not items:
        return
    c, lado = 5, 300
    filas = (len(items) + c - 1) // c
    w = Image.new("RGB", (c * lado, filas * (lado + 40)), (168, 245, 106))
    d = ImageDraw.Draw(w)
    for i, n in enumerate(items):
        im = Image.open(DIR / f"{n}.png").convert("RGBA")
        im.thumbnail((lado - 20, lado - 20))
        x, y = (i % c) * lado, (i // c) * (lado + 40)
        w.paste(im, (x + (lado - im.width) // 2, y + (lado - im.height) // 2), im)
        d.text((x + 10, y + lado + 8), n, fill=(0, 0, 0))
    w.save(DIR / "hoja.jpg", quality=85)


def main():
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        sys.exit("falta GEMINI_API_KEY")
    pedido = json.loads((DIR / "pedido.json").read_text())
    ip = DIR / "indice.json"
    indice = json.loads(ip.read_text()) if ip.exists() else {}
    modelos = modelos_imagen(key)[:3]
    print("modelos de imagen:", modelos[:6], flush=True)
    from rembg import new_session
    sesion = new_session(os.environ.get("MODELO_FONDO", "birefnet-general"))
    (DIR / "crudo").mkdir(parents=True, exist_ok=True)
    for it in pedido:
        n = it["n"]
        if (DIR / f"{n}.png").exists() and not it.get("rehacer"):
            continue
        print("pidiendo", n, flush=True)
        prompt = ESTILO.format(cosa=it["prompt"])
        m, b = generar(key, modelos, prompt)
        if not b:
            print("sin imagen:", n, flush=True); continue
        (DIR / "crudo" / f"{n}.png").write_bytes(b)
        im = recortar(b, sesion)
        if im is None or im.width < 80:
            print("recorte vacío:", n, flush=True); continue
        im.save(DIR / f"{n}.png")
        indice[n] = dict(modelo=m, prompt=it["prompt"], lugar=it.get("lugar"), tam=list(im.size), origen="generado con IA (Gemini)")
        ip.write_text(json.dumps(indice, ensure_ascii=False, indent=1))
        print("ok", n, m, im.size, flush=True)
    hoja(indice)


if __name__ == "__main__":
    main()
