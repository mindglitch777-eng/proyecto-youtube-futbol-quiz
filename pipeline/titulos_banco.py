#!/usr/bin/env python3
"""
BANCO DE TÍTULOS QUE APRENDE SOLO (09/12, plan B pieza 4, pedido del CEO: "un sistema para cada parte, sin gastar tokens").
Lee las plantillas de título de produccion/fabrica.py (listas TIT_*), reconoce con qué plantilla se armó cada video publicado
y mide cuánto rinde cada una a 48 h contra la mediana de SU formato (así no se confunde "plantilla buena" con "formato bueno").
Salida: datos/titulos_banco.json  {plantilla: {n, mediana_48h, ratio}}.
La fábrica (produccion/variedad.py, Variedad.titulo) elige más seguido las plantillas con ratio alto y menos las de ratio bajo;
las que tienen menos de 3 videos se siguen probando con peso normal (exploración).
"""
import ast
import re
import statistics as st
from pathlib import Path

from comun import cargar, guardar

RAIZ = Path(__file__).resolve().parent.parent


def plantillas():
    """Todas las plantillas TIT_* de la fábrica (solo listas literales)."""
    out = []
    for n in ast.parse((RAIZ / "produccion" / "fabrica.py").read_text()).body:
        if isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Name) and n.targets[0].id.startswith("TIT_"):
            try:
                v = ast.literal_eval(n.value)
            except Exception:
                continue
            out += [p for p in v if isinstance(p, str)]
    return out


def patron(p):
    """'{n} vs {a} or {b} stop challenge 🔥🛑' -> regex que reconoce el título ya armado (con hashtags al final)."""
    partes = re.split(r"\{\w+\}", p)
    return re.compile("^" + ".+?".join(re.escape(x) for x in partes), re.I)


def main():
    pls = plantillas()
    pats = [(p, patron(p)) for p in pls]
    rend = {v["id"]: v for v in cargar("rendimiento.json", {}).get("videos", [])}
    medidos = [(p, rend[p["video_id"]]["vistas_48h"]) for p in cargar("publicados.json", [])
               if p.get("video_id") and not p.get("cancelado") and p["video_id"] in rend
               and rend[p["video_id"]].get("vistas_48h") is not None and rend[p["video_id"]].get("horas", 0) >= 48]
    por_tipo = {}
    for p, v in medidos:
        por_tipo.setdefault(p["tipo"], []).append(v)
    med_tipo = {k: st.median(x) for k, x in por_tipo.items()}
    por_pl = {}
    for p, v in medidos:
        t = p.get("titulo_original") or p.get("titulo") or ""
        for pl, rx in pats:
            if rx.search(t):
                por_pl.setdefault(pl, []).append(v / max(1, med_tipo.get(p["tipo"], 1)))
                break
    banco = {pl: dict(n=len(x), ratio=round(st.median(x), 2)) for pl, x in por_pl.items()}
    guardar("titulos_banco.json", banco)
    top = sorted(((v["ratio"], k) for k, v in banco.items() if v["n"] >= 3), reverse=True)
    print(f"{len(banco)} plantillas medidas · mejores: " + " | ".join(f"{k[:40]} x{r}" for r, k in top[:3]))
    return banco


if __name__ == "__main__":
    main()
