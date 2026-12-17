#!/usr/bin/env python3
"""
Dibuja un video de una mecánica hecha por el constructor (produccion/mecanicas/<base>.py), igual que los demás render_*.py:
  python produccion/render_mecanica.py guion.json          -> produccion/salida/<id>/short.mp4 (+ short_solo_efectos.mp4)
  python produccion/render_mecanica.py --prueba <base> <carpeta> [semilla]   -> arma un guion y lo dibuja en <carpeta>
"""
import importlib
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
for p in (ROOT, ROOT / "mecanicas"):
    if str(p) not in sys.path:
        sys.path.insert(0, str(p))


def modulo(base):
    if not base.replace("_", "").isalnum() or base.startswith("_") and base != "_ejemplo":
        raise ValueError(f"base inválida: {base}")
    return importlib.import_module(base)


def main():
    if sys.argv[1] == "--prueba":
        base, carpeta = sys.argv[2], Path(sys.argv[3])
        m = modulo(base)
        g = m.guion(random.Random(int(sys.argv[4]) if len(sys.argv) > 4 else 1))
        g.update(id=f"prueba_{base}", mecanica=base)
        (carpeta).mkdir(parents=True, exist_ok=True)
        (carpeta / "guion.json").write_text(json.dumps(g, ensure_ascii=False, indent=1))
        m.render(g, carpeta)
        return
    g = json.loads(Path(sys.argv[1]).read_text())
    m = modulo(g["mecanica"])
    m.render(g, ROOT / "salida" / g["id"])


if __name__ == "__main__":
    main()
