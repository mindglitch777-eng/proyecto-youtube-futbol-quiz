#!/usr/bin/env python3
"""
EXAMEN FIJO DEL ARQUITECTO (26/12). Mide con números, sin opinar, si un formato nuevo sirve antes de mostrarlo.

Se calibró con 14 videos publicados (con sus vistas reales) y los 18 formatos rechazados del 16 al 25/12:
  - Lo que rinde (CINTA, HEAD FIT, celebridad, SPLIT) se mueve el 95-100 % del tiempo; lo que no rindió (vasos, escape, GLOW UP,
    FOTO PERFECTA, WHO STOPS HIM) se mueve el 11-59 %. En un juego de "pausá en el momento justo" algo tiene que moverse siempre.
  - Las copias de HEAD FIT / CONVEYOR quedaron a 0,07-0,48 de distancia de un formato publicado; las mecánicas nuevas, a 0,65 o más.

Criterios (todos con número):
  C  se construyó          el render terminó y el video existe
  N  nuevo de verdad       distancia a los formatos publicados >= 0,55 (huella: dónde hay movimiento + colores)
  M  movimiento continuo   se mueve >= 90 % del tiempo y la zona que se mueve es >= 10 % de la pantalla
  G  gancho del 1er segundo  en el primer segundo ya se mueve >= 10 % de la pantalla
  D  duración              entre 5,5 y 12 s
  L  limpio, no un lío     la zona que se mueve es <= 35 % de la pantalla (lo publicado que rinde llega a 25 %; con 40-60 % el ojo
                           no sabe adónde mirar: pasó con la "lluvia" de torsos el 26/12, que aprobaba los otros 5 criterios)
Aprueba si cumple los seis. La nota (0-100) suma los criterios y premia más movimiento y más novedad.

VERSIÓN 3 (31/12), la que usa examinar(): el examen de arriba (v2, queda como examinar_v2) se calibró cuando WHO STOPS HIM todavía no
tenía vistas y lo puso entre "lo que no rindió". Con datos reales del 26 al 28/12 es el MEJOR formato del canal (18,6 K y 12,5 K a
las 48 h en el lugar de las 20:00, mediana de esa hora 2,6 K: 7,2x y 4,8x) y el v2 le ponía 41 y 33 (reprobado por M: "se mueve
10 % del tiempo"). Medido sobre 54 videos publicados del 20 al 28/12: el movimiento continuo no predice las vistas; lo que separa a
los que fracasaron (GLOW UP, ESCAPE, FOTO PERFECTA) es que en el primer segundo no pasa nada grande y que se quedan quietos.
Criterios v3 (todos con número):
  C  se construyó
  N  nuevo de verdad          igual que v2 (distancia >= 0,55)
  R  ritmo                    nunca queda quieto más de 1,3 s seguidos y algo cambia en >= 55 % de los cuadros
                              (cubre el "salta el marco" de WHO STOPS HIM y el movimiento continuo de CINTA / HEAD FIT)
  G  gancho del 1er segundo   en algún cuadro del primer segundo cambia >= 10 % de la pantalla (algo grande entra o se mueve)
  D  duración                 entre 5,5 y 12 s
  L  limpio                   igual que v2 (la zona que se mueve <= 35 %)

    python3 pipeline/arquitecto_v2/examen.py huellas video1.mp4 ...   # guarda las huellas de los formatos publicados
    python3 pipeline/arquitecto_v2/examen.py video1.mp4 ...           # examina
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

AQUI = Path(__file__).resolve().parent
HUELLAS = AQUI / "huellas_publicados.json"
W, H, FPS = 270, 480, 10
DIST_NUEVO, FRAC_MOV, AREA_MOV, AREA_1S, DUR, AREA_MAX = 0.55, 0.90, 0.10, 0.10, (4.5, 12.0), 0.35   # 31/12: 4,5 s (la ola "Pause on" dura 5)
QUIETO_MAX, PULSO_MIN, PICO_1S, UMBRAL_CAMBIO = 1.3, 0.55, 0.10, 0.002     # v3


def cuadros(p):
    r = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", str(p), "-vf", f"fps={FPS},scale={W}:{H}", "-f", "rawvideo",
                        "-pix_fmt", "rgb24", "-"], capture_output=True)
    a = np.frombuffer(r.stdout, np.uint8)
    return a.reshape(-1, H, W, 3) if a.size else np.zeros((0, H, W, 3), np.uint8)


def medir(p):
    f = cuadros(p)
    n = len(f)
    if n < FPS:
        return None
    f32 = f.astype(np.float32)
    y = f32 @ np.array([0.299, 0.587, 0.114], np.float32)
    d = np.abs(np.diff(y, axis=0))
    mov = d.mean((1, 2))
    mask = d > 18
    area = mask.mean((1, 2))
    mapa = mask.mean(0).reshape(16, H // 16, 9, W // 9).mean((1, 3)).ravel()
    color = f32.mean(0)[:, :268].reshape(8, H // 8, 4, 67, 3).mean((1, 3)).ravel() / 255
    huella = np.concatenate([mapa / (np.linalg.norm(mapa) + 1e-6), color * 0.15])
    cambia = area > UMBRAL_CAMBIO
    quieto = mx = 0
    for c in cambia:
        quieto = 0 if c else quieto + 1
        mx = max(mx, quieto)
    return dict(dur=round(n / FPS, 2), frac_mov=round(float((mov > 2.5).mean()), 3), area_mov=round(float(area.mean()), 3),
                area_1s=round(float(area[:FPS].mean()), 3), pico_1s=round(float(area[:FPS].max()), 3),
                quieto=round(mx / FPS, 2), pulso=round(float(cambia.mean()), 3), huella=[round(float(x), 4) for x in huella])


def cargar_huellas():
    return json.loads(HUELLAS.read_text()) if HUELLAS.exists() else {}


def distancia(h, huellas=None):
    huellas = cargar_huellas() if huellas is None else huellas
    if not huellas:
        return 9.0, None
    v = np.array(h)
    d = sorted((float(np.linalg.norm(v - np.array(x["huella"]))), x["formato"]) for x in huellas.values())
    return round(d[0][0], 3), d[0][1]


def examinar(p, huellas=None, excluir_formato=None):
    """Examen v3 (31/12). Ver el encabezado."""
    if not p or not Path(p).exists():
        return dict(aprueba=False, nota=0, criterios=dict(C=False), motivo="no se construyó", version=3)
    m = medir(p)
    if not m:
        return dict(aprueba=False, nota=0, criterios=dict(C=False), motivo="video vacío", version=3)
    hs = cargar_huellas() if huellas is None else huellas
    if excluir_formato:
        hs = {k: v for k, v in hs.items() if v["formato"] != excluir_formato}
    dist, cerca = distancia(m["huella"], hs)
    cr = dict(C=True, N=dist >= DIST_NUEVO, R=m["quieto"] <= QUIETO_MAX and m["pulso"] >= PULSO_MIN, G=m["pico_1s"] >= PICO_1S,
              D=DUR[0] <= m["dur"] <= DUR[1], L=m["area_mov"] <= AREA_MAX)
    nota = (10 * cr["C"] + 25 * min(1, dist / 0.8) + 20 * min(1, m["pulso"] / 0.9) + 20 * min(1, m["pico_1s"] / 0.2)
            + 10 * max(0.0, 1 - m["quieto"] / 1.5) + 15 * cr["D"]) - (30 if not cr["L"] else 0)
    nota = max(0, nota)
    faltas = [dict(N=f"se parece a {cerca} ({dist})", R=f"queda quieto {m['quieto']} s, cambia en {m['pulso']:.0%} de los cuadros",
                   G=f"en el primer segundo cambia como mucho {m['pico_1s']:.0%} de la pantalla", D=f"dura {m['dur']} s",
                   L=f"demasiado amontonado (se mueve {m['area_mov']:.0%} de la pantalla)").get(k) for k, ok in cr.items() if not ok]
    return dict(aprueba=all(cr.values()), nota=round(nota), criterios=cr, distancia=dist, parecido_a=cerca, version=3,
                **{k: m[k] for k in ("dur", "frac_mov", "area_mov", "area_1s", "pico_1s", "quieto", "pulso")},
                motivo="; ".join(x for x in faltas if x))


def examinar_v2(p, huellas=None, excluir_formato=None):
    """Examen v2 (26/12), queda para comparar. Reprobaba a WHO STOPS HIM, el mejor formato del canal."""
    if not p or not Path(p).exists():
        return dict(aprueba=False, nota=0, criterios=dict(C=False), motivo="no se construyó")
    m = medir(p)
    if not m:
        return dict(aprueba=False, nota=0, criterios=dict(C=False), motivo="video vacío")
    hs = cargar_huellas() if huellas is None else huellas
    if excluir_formato:
        hs = {k: v for k, v in hs.items() if v["formato"] != excluir_formato}
    dist, cerca = distancia(m["huella"], hs)
    cr = dict(C=True, N=dist >= DIST_NUEVO, M=m["frac_mov"] >= FRAC_MOV and m["area_mov"] >= AREA_MOV,
              G=m["area_1s"] >= AREA_1S, D=DUR[0] <= m["dur"] <= DUR[1], L=m["area_mov"] <= AREA_MAX)
    nota = (10 * cr["C"] + 25 * min(1, dist / 0.8) + 25 * min(1, m["frac_mov"]) * min(1, m["area_mov"] / 0.2)
            + 25 * min(1, m["area_1s"] / 0.2) + 15 * cr["D"]) - (30 if not cr["L"] else 0)
    nota = max(0, nota)
    faltas = [dict(N=f"se parece a {cerca} ({dist})", M=f"se mueve {m['frac_mov']:.0%} del tiempo, zona {m['area_mov']:.0%}",
                   G=f"primer segundo {m['area_1s']:.0%}", D=f"dura {m['dur']} s",
                   L=f"demasiado amontonado (se mueve {m['area_mov']:.0%} de la pantalla)").get(k) for k, ok in cr.items() if not ok]
    return dict(aprueba=all(cr.values()), nota=round(nota), criterios=cr, distancia=dist, parecido_a=cerca,
                **{k: m[k] for k in ("dur", "frac_mov", "area_mov", "area_1s")}, motivo="; ".join(x for x in faltas if x))


def guardar_huellas(rutas):
    hs = cargar_huellas()
    for p in rutas:
        m = medir(p)
        if m:
            nombre = Path(p).stem
            hs[nombre] = dict(formato=nombre.split("_")[-1], huella=m["huella"])
    HUELLAS.write_text(json.dumps(hs, ensure_ascii=False) + "\n")
    return hs


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "huellas":
        print(len(guardar_huellas(sys.argv[2:])), "huellas")
    else:
        for p in sys.argv[1:]:
            r = examinar(p)
            print(json.dumps(dict(video=Path(p).name, **r), ensure_ascii=False))
