#!/usr/bin/env python3
"""
Accesorios para DRESSING desde Wikimedia Commons (licencias libres, API oficial). Plan B del 10/12: la cuenta de Gemini no tiene
cupo para GENERAR imágenes (429 en los 6 modelos de imagen).
Por cada accesorio de produccion/assets/dress_ia/buscar.json [{"n", "q": [búsquedas]}] baja hasta 4 candidatos (PNG primero),
les saca el fondo (rembg) y los deja en dress_ia/candidatos/<n>_<k>.png + candidatos.json (autor, licencia, link) + hoja_candidatos.jpg.
Una persona elige a ojo cuál queda (se copia a dress_ia/<n>.png con su crédito). Corre en GitHub Actions (accesorios_ia.yml).
"""
import io
import json
import os
import time
from pathlib import Path

import requests
from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "produccion" / "assets" / "dress_ia"
CAND = DIR / "candidatos"
API = "https://commons.wikimedia.org/w/api.php"
UA = {"User-Agent": "Mozilla/5.0 (futbol-quiz-shorts accesorios)"}
LIBRES = ("cc0", "public domain", "cc by", "cc-by", "pd")


def buscar(q, n=12):
    r = requests.get(API, headers=UA, timeout=60, params=dict(action="query", format="json", generator="search", gsrnamespace=6,
                     gsrsearch=q, gsrlimit=n, prop="imageinfo", iiprop="url|size|mime|extmetadata", iiurlwidth=900))
    out = []
    for p in (r.json().get("query", {}).get("pages", {}) or {}).values():
        i = (p.get("imageinfo") or [{}])[0]; m = i.get("extmetadata", {})
        lic = (m.get("LicenseShortName", {}).get("value") or "").lower()
        if i.get("mime") not in ("image/png", "image/jpeg") or not any(l in lic for l in LIBRES) or "nc" in lic.split("-"):
            continue
        if min(i.get("width", 0), i.get("height", 0)) < 300:
            continue
        out.append(dict(titulo=p["title"], url=i.get("thumburl") or i["url"], pagina=i.get("descriptionurl"), mime=i["mime"],
                        licencia=m.get("LicenseShortName", {}).get("value"), autor=(m.get("Artist", {}).get("value") or "")[:200],
                        indice=p.get("index", 99)))
    return sorted(out, key=lambda c: (c["mime"] != "image/png", c["indice"]))


def buscar_web(q, n=10):
    """10/12 (CEO: "buscá en internet directo"): imágenes PNG transparentes de la web (como buscar_recortes.py)."""
    from ddgs import DDGS
    for intento in range(3):
        try:
            res = DDGS().images(q, max_results=n, type_image="transparent", size="Large")
            return [dict(titulo=r.get("image"), url=r.get("image"), pagina=r.get("url"), mime="web", licencia="web (revisar)",
                         autor=r.get("source", ""), indice=k) for k, r in enumerate(res) if r.get("image")]
        except Exception as e:
            print("  búsqueda web falló", q, e, flush=True); time.sleep(8 * (intento + 1))
    return []


def recortar(b, sesion):
    from rembg import remove
    im = Image.open(io.BytesIO(b)).convert("RGBA")
    if im.getextrema()[3][0] < 250:                                            # ya viene transparente
        out = im
    else:
        out = remove(im.convert("RGB"), session=sesion)
    bb = out.getbbox()
    if not bb:
        return None
    out = out.crop(bb)
    a = out.getchannel("A")
    lleno = sum(1 for v in a.getdata() if v > 128) / (out.width * out.height)
    return out if 0.08 < lleno < 0.97 else None                              # vacío o un rectángulo entero: no sirve


def hoja(cands):
    items = [(n, k) for n, cs in cands.items() for k in range(len(cs)) if (CAND / f"{n}_{k}.png").exists()]
    if not items:
        return
    c, lado = 6, 240
    filas = (len(items) + c - 1) // c
    w = Image.new("RGB", (c * lado, filas * (lado + 30)), (255, 214, 0))
    d = ImageDraw.Draw(w)
    for i, (n, k) in enumerate(items):
        im = Image.open(CAND / f"{n}_{k}.png").convert("RGBA"); im.thumbnail((lado - 16, lado - 16))
        x, y = (i % c) * lado, (i // c) * (lado + 30)
        w.paste(im, (x + (lado - im.width) // 2, y + (lado - im.height) // 2), im)
        d.text((x + 8, y + lado + 6), f"{n}_{k}", fill=(0, 0, 0))
    w.save(DIR / "hoja_candidatos.jpg", quality=85)


def main():
    from rembg import new_session
    sesion = new_session(os.environ.get("MODELO_FONDO", "birefnet-general"))
    pedido = json.loads((DIR / "buscar.json").read_text())
    CAND.mkdir(parents=True, exist_ok=True)
    cp = DIR / "candidatos.json"
    cands = json.loads(cp.read_text()) if cp.exists() else {}
    for it in pedido:
        n = it["n"]
        if cands.get(n):
            continue
        vistos, lista = set(), []
        for q in it["q"]:
            try:
                res = buscar_web(q + " png transparent") + buscar(q)
            except Exception as e:
                print("búsqueda falló:", q, e, flush=True); continue
            for c in res:
                if c["titulo"] in vistos or len(lista) >= 5:
                    continue
                vistos.add(c["titulo"])
                try:
                    b = requests.get(c["url"], headers=UA, timeout=60).content
                    im = recortar(b, sesion)
                except Exception as e:
                    print("  falló", c["titulo"][:60], e, flush=True); continue
                if im is None:
                    continue
                im.save(CAND / f"{n}_{len(lista)}.png")
                lista.append(c)
                time.sleep(0.5)
        cands[n] = lista
        cp.write_text(json.dumps(cands, ensure_ascii=False, indent=1))
        print("ok", n, len(lista), flush=True)
    hoja(cands)


if __name__ == "__main__":
    main()
