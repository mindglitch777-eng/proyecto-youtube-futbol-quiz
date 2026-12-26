#!/usr/bin/env python3
"""
RECETA POR VIDEO + MODELO QUE APRENDE DE LAS PERILLAS (13/12, hueco 1 de la auditoría).

El cerebro aprendía FORMATO y HORA. Pero dentro de un mismo formato los videos varían muchísimo (HEAD FIT: de 1 K a 25 K) y lo que
cambia son las PERILLAS: modo crudo (sin carteles, caras grandes), tamaño de las caras, velocidad. Eso no se anotaba en ningún lado,
así que nada aprendía de eso (la prueba "limpio" se hizo a mano y dio +84 %: era la variable que importaba).

Qué hace:
  1. aplicar(g, tipo, dia, rng): elige las perillas de ESTE video (muestreo de Thompson: prueba más lo que viene ganando, pero sigue
     explorando) y las escribe en el guion. Devuelve la receta, que la fábrica guarda en el manifiesto y e6_publicar en publicados.
  2. aprender(): cada noche cruza recetas con vistas a 48 h (que predicen las finales: Spearman 0,98). Compara cada video contra la
     mediana de SU formato en SU semana (así no confunde "la semana fue buena" con "la perilla es buena") y guarda en
     datos/perillas.json el efecto de cada valor y la probabilidad de que sea el mejor.
  3. Los formatos nuevos del arquitecto traen sus propias perillas ("perillas_aprender" en la spec): también se aprenden solas.

Reglas de seguridad:
  - Del 16 al 22/12 corre la prueba del modo crudo del CEO: NO se varía nada en esos formatos, solo se anota la receta.
  - Antes del 23/12 tampoco se varía (se anota lo que salió).
  - config.json → "receta": {"activa": false} lo apaga entero (vuelve a lo de antes).
  - Valores por defecto = lo que la fábrica ya hace (crudo con tamaño 1,0 y el doble de rápido).

    python3 pipeline/receta.py aprender      # recalcula datos/perillas.json y muestra el resumen
"""
import json
import math
import random
import statistics as st
import sys
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import CONFIG, cargar, guardar  # noqa: E402

DESDE = "2026-12-23"                                  # primer día en que se varían perillas (después de la prueba del modo crudo)
PRUEBA_CRUDO = ("2026-12-16", "2026-12-22")
# Perillas de los 3 formatos fijos. "crudo" manda: si sale False, el resto queda en su valor neutro (no se usa en el render).
BASE = {"crudo": [False], "rapidez": [2, 1], "tam": [1.0, 0.9, 1.1]}   # 26/12 CEO: HEAD FIT, SPLIT y CONVEYOR vuelven al estilo normal (la prueba crudo no rindió); la receta ya no prende el modo crudo
PERILLAS = {"cabezas": BASE, "cinta": BASE, "split": dict(BASE, tam=[1.0, 0.9])}   # split: la banda ya ocupa todo el ancho
DEPENDEN_DE_CRUDO = {"rapidez", "tam"}
PRIOR_K, RUIDO = 3.0, 0.8                              # prior: efecto 0 con el peso de 3 videos; ruido típico de log(vistas)


def _activa():
    return (CONFIG.get("receta") or {}).get("activa", True)


def _spec(tipo):
    try:
        import motor_formatos
        return motor_formatos.specs().get(tipo) or {}
    except Exception:
        return {}


def perillas_de(tipo):
    if tipo in PERILLAS:
        return PERILLAS[tipo]
    s = _spec(tipo)                                     # formatos por spec (arquitecto): "perillas_aprender": {"tam": [1.0, 1.15]}
    p, arr = s.get("perillas_aprender"), s.get("arranque") or {}
    if not isinstance(p, dict):
        return {}
    out = {}
    for k, v in p.items():
        if isinstance(v, list) and 2 <= len(v) <= 4:
            out[k] = sorted(v, key=lambda x: x != arr.get(k, v[0]))   # el valor de arranque va primero (es el neutro)
    return out


# ------------------------------------------------------------------ datos
def _receta_supuesta(p):
    """Videos viejos sin receta anotada: se deduce por fecha (antes del 16/12 nunca hubo crudo; del 16 al 22 sí, con los valores de la prueba)."""
    if p.get("receta"):
        return p["receta"]
    if p.get("tipo") not in PERILLAS:
        return None
    if PRUEBA_CRUDO[0] <= p.get("fecha", "") <= PRUEBA_CRUDO[1]:
        return {"crudo": True, "rapidez": 2, "tam": 1.0}
    if p.get("fecha", "") < PRUEBA_CRUDO[0] and p.get("fecha", "") >= "2026-12-03":   # desde el 03/12 todo es "limpio": base comparable
        return {"crudo": False}
    return None


def observaciones(publicados=None, rendimiento=None):
    publicados = cargar("publicados.json", []) if publicados is None else publicados
    rend = {v["id"]: v for v in (cargar("rendimiento.json", {}) if rendimiento is None else rendimiento).get("videos", [])}
    filas = []
    for p in publicados:
        r = rend.get(p.get("video_id"))
        if not r or r.get("vistas_48h") is None or r.get("horas", 0) < 48 or p.get("reemplazado"):
            continue
        rec = _receta_supuesta(p)
        if not rec:
            continue
        sem = date.fromisoformat(p["fecha"]).isocalendar()[:2]
        filas.append(dict(tipo=p["tipo"], semana=sem, y=math.log1p(r["vistas_48h"]), receta=rec, v48=r["vistas_48h"]))
    grupos = {}
    for f in filas:
        grupos.setdefault((f["tipo"], f["semana"]), []).append(f["y"])
    por_tipo = {}
    for f in filas:
        por_tipo.setdefault(f["tipo"], []).append(f["y"])
    recetas = {}
    for f in filas:
        recetas.setdefault((f["tipo"], f["semana"]), set()).add(json.dumps(f["receta"], sort_keys=True))
    for f in filas:                                     # residuo contra su formato en su semana si esa semana tuvo recetas distintas
        clave = (f["tipo"], f["semana"])               # (así no confunde una semana buena con una perilla buena); si toda la semana
        g = grupos[clave]                              # tuvo la misma receta (p. ej. la prueba del modo crudo), contra su formato en general
        ref = g if len(g) >= 3 and len(recetas[clave]) > 1 else por_tipo[f["tipo"]]
        f["r"] = f["y"] - st.fmean(ref)
    return filas


def modelo(filas=None):
    """Posterior normal del efecto (en log-vistas) de cada valor de cada perilla. Se agrupan los 3 formatos fijos (la mecánica de
    "cara grande / más rápido" es la misma); los formatos del arquitecto aprenden aparte."""
    filas = observaciones() if filas is None else filas
    M = {}
    for f in filas:
        grupo = "fijos" if f["tipo"] in PERILLAS else f["tipo"]
        rec = f["receta"]
        for k, v in rec.items():
            if k in DEPENDEN_DE_CRUDO and not rec.get("crudo", True) and grupo == "fijos":
                continue
            M.setdefault(grupo, {}).setdefault(k, {}).setdefault(json.dumps(v), []).append(f["r"])
    out = {}
    for grupo, ks in M.items():
        for k, vals in ks.items():
            for v, rs in vals.items():
                n = len(rs)
                media = sum(rs) / (n + PRIOR_K)
                out.setdefault(grupo, {}).setdefault(k, {})[v] = dict(n=n, efecto=round(media, 4), var=round(RUIDO ** 2 / (n + PRIOR_K), 4),
                                                                      x=round(math.exp(media), 2))
    return out


def _elegir(post, opciones, rng):
    mejor, mejor_s = opciones[0], -1e9
    for v in opciones:
        p = post.get(json.dumps(v)) or dict(efecto=0.0, var=RUIDO ** 2 / PRIOR_K)
        s = rng.gauss(p["efecto"], math.sqrt(p["var"]))
        if s > mejor_s:
            mejor, mejor_s = v, s
    return mejor


# ------------------------------------------------------------------ fábrica
def aplicar(g, tipo, dia, rng=None, M=None):
    """Elige y escribe las perillas en el guion `g`. Devuelve la receta (dict) para el manifiesto, o None si el formato no tiene."""
    if tipo not in PERILLAS:                            # arranque de un formato del arquitecto: lo que vio con ojos que funciona
        for k, v in (_spec(tipo).get("arranque") or {}).items():
            g.setdefault(k, v)
    ops = perillas_de(tipo)
    if not ops:
        return None
    dia = dia if isinstance(dia, str) else dia.isoformat()
    neutro = {k: v[0] for k, v in ops.items()}
    if tipo in PERILLAS:
        neutro["crudo"] = bool(g.get("crudo"))         # lo que la fábrica ya decidió (prueba del CEO o no)
    if not _activa() or dia < DESDE or (PRUEBA_CRUDO[0] <= dia <= PRUEBA_CRUDO[1] and tipo in PERILLAS):
        rec = {k: g.get(k, v) if k != "crudo" else neutro["crudo"] for k, v in neutro.items()}
        if not rec.get("crudo", True) and tipo in PERILLAS:
            rec = {"crudo": False}
        return rec
    rng = rng or random.Random()
    M = modelo() if M is None else M
    post = M.get("fijos" if tipo in PERILLAS else tipo, {})
    rec = {}
    for k, opciones in ops.items():
        if k in DEPENDEN_DE_CRUDO and tipo in PERILLAS and not rec.get("crudo"):
            continue
        rec[k] = _elegir(post.get(k, {}), opciones, rng)
    for k, v in rec.items():
        g[k] = v
    return rec


# ------------------------------------------------------------------ informe nocturno
def aprender():
    filas = observaciones()
    M = modelo(filas)
    rng = random.Random(7)
    prob = {}
    for grupo, ks in M.items():                         # probabilidad de que cada valor sea el mejor (2.000 sorteos)
        for k, vals in ks.items():
            gan = {v: 0 for v in vals}
            for _ in range(2000):
                s = {v: rng.gauss(p["efecto"], math.sqrt(p["var"])) for v, p in vals.items()}
                gan[max(s, key=s.get)] += 1
            prob.setdefault(grupo, {})[k] = {v: round(c / 2000, 2) for v, c in gan.items()}
    out = dict(fecha=date.today().isoformat(), videos=len(filas), modelo=M, prob_mejor=prob, activa=_activa(), varia_desde=DESDE)
    guardar("perillas.json", out)
    return out


def resumen(out):
    L = [f"Perillas aprendidas con {out['videos']} videos (efecto = veces el promedio de su formato):"]
    for grupo, ks in out["modelo"].items():
        for k, vals in ks.items():
            L.append(f"  {grupo}.{k}: " + " · ".join(f"{v} x{p['x']} (n={p['n']}, P mejor {out['prob_mejor'][grupo][k][v]:.0%})"
                                                       for v, p in sorted(vals.items())))
    return "\n".join(L)


if __name__ == "__main__":
    if (sys.argv[1] if len(sys.argv) > 1 else "aprender") == "aprender":
        print(resumen(aprender()))
