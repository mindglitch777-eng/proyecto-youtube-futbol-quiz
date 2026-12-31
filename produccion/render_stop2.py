#!/usr/bin/env python3
"""
Render de los formatos del ARQUITECTO v2 (26/12) para la fábrica: lee el guion (con la spec adentro) y dibuja con motor_stop.py
(o con motor_elegir.py si la spec dice "motor": "motor_elegir", la familia "pausá para elegir" del 31/12).
Deja salida/<id>/short.mp4 y salida/<id>/short_solo_efectos.mp4, como los otros formatos.

Prueba y error también acá: cada video pasa el examen fijo (pipeline/arquitecto_v2/examen.py). Si no aprueba (por ejemplo, con un
recorte que deja todo muy chico), se vuelve a dibujar con otra semilla, hasta 3 veces, y queda el de mejor nota.

    python3 produccion/render_stop2.py guion.json
"""
import json
import shutil
import sys
from pathlib import Path

import motor_elegir as ME
import motor_stop as MS

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT.parent / "pipeline" / "arquitecto_v2"))

if __name__ == "__main__":
    g = json.loads(Path(sys.argv[1]).read_text())
    spec = dict(g["spec"], _protagonista=g.get("protagonista"), _otros=g.get("otros_claves") or [])
    if isinstance(g.get("dur"), (int, float)) and 5.5 <= g["dur"] <= 12:
        spec.setdefault("perillas", {})["dur"] = float(g["dur"])
    out = ROOT / "salida" / g["id"]
    out.mkdir(parents=True, exist_ok=True)
    try:
        import examen as EX
    except Exception:
        EX = None
    mejor = None
    for k in range(3):
        sem = int(g.get("semilla", 1)) + k * 7919
        v, fx = out / f"_intento{k}.mp4", out / f"_intento{k}_fx.mp4"
        motor = ME if spec.get("motor") == "motor_elegir" else MS
        _, info = motor.render(spec, v, sem, solo_efectos=fx)
        nota = EX.examinar(v) if EX else {"aprueba": True, "nota": 0}
        if mejor is None or nota.get("nota", 0) > mejor[2].get("nota", 0):
            mejor = (v, fx, nota, info)
        if nota.get("aprueba"):
            break
    v, fx, nota, info = mejor
    shutil.move(str(v), out / "short.mp4")
    shutil.move(str(fx), out / "short_solo_efectos.mp4")
    for p in out.glob("_intento*.mp4"):
        p.unlink()
    print(json.dumps(dict(info, examen=nota.get("nota"), aprueba=nota.get("aprueba"), intentos=k + 1), ensure_ascii=False))
