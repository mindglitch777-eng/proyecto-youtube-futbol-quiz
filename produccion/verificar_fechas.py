#!/usr/bin/env python3
"""
VERIFICADOR DE FECHAS (03/12, pedido del Gerente para ERAS WHEEL): el año que sale en pantalla tiene que ser el año REAL de la
foto, no el que puso la búsqueda por año (fotos_epoca.py, que se equivoca). Para cada foto de fabrica.ERAS consulta Wikimedia
Commons y lee (1) la fecha EXIF DateTimeOriginal y (2) la fecha de la ficha de la descripción (extmetadata DateTimeOriginal,
que sale del campo "date" de {{Information}}). La foto queda verificada si alguna de las dos da el MISMO año que usamos.
Corre en GitHub Actions (verificar_fechas.yml): la nube de Claude no llega a Wikimedia.
Salida: produccion/assets/fotos_epoca/fechas_verificadas.json → {foto: {anio, exif, descripcion, ok}}
"""
import json
import re
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent
API = "https://commons.wikimedia.org/w/api.php"
S = requests.Session()
S.headers["User-Agent"] = "futbol-quiz-research/0.1 (https://github.com/mindglitch777-eng/proyecto-youtube-futbol-quiz)"


def fotos_eras():
    """Las fotos de fabrica.ERAS (leídas del código, sin importar fabrica: en Actions no están cv2 ni los modelos)."""
    txt = (ROOT / "fabrica.py").read_text()
    bloque = txt[txt.index("ERAS = {"): txt.index("TIT_ERAS")]
    return [(int(a), f) for a, f in re.findall(r'\((\d{4}), "([a-z_]+_\d{4}_\d+)"\)', bloque)]


def anio(texto):
    m = re.search(r"(19|20)\d{2}", texto or "")
    return int(m.group(0)) if m else None


def main():
    cred = json.loads((ROOT / "assets" / "fotos_epoca" / "creditos_epoca.json").read_text())
    out = {}
    for a, foto in fotos_eras():
        archivo = (cred.get(foto) or {}).get("archivo")
        r = dict(anio=a, archivo=archivo, exif=None, descripcion=None, ok=False)
        if archivo:
            for intento in range(3):
                try:
                    j = S.get(API, params=dict(action="query", titles=archivo, prop="imageinfo", iiprop="extmetadata|metadata",
                                               format="json"), timeout=30).json()
                    info = next(iter(j["query"]["pages"].values()))["imageinfo"][0]
                    meta = {m["name"]: m["value"] for m in (info.get("metadata") or []) if isinstance(m, dict)}
                    ext = info.get("extmetadata") or {}
                    r["exif"] = anio(str(meta.get("DateTimeOriginal") or ""))
                    r["descripcion"] = anio(re.sub(r"<[^>]+>", " ", str((ext.get("DateTimeOriginal") or {}).get("value") or "")))
                    break
                except Exception as e:
                    r["error"] = str(e)[:120]; time.sleep(3 * (intento + 1))
        r["ok"] = a in (r["exif"], r["descripcion"])
        out[foto] = r
        print(foto, a, "exif", r["exif"], "desc", r["descripcion"], "OK" if r["ok"] else "NO")
        time.sleep(0.5)
    (ROOT / "assets" / "fotos_epoca" / "fechas_verificadas.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
    print(f"verificadas {sum(v['ok'] for v in out.values())} de {len(out)}")


if __name__ == "__main__":
    main()
