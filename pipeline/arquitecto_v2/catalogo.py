#!/usr/bin/env python3
"""
CATÁLOGO DE VIRALES PARA EL ARQUITECTO (26/12): lo que "estudia" antes de inventar.

Sale de datos/fuera_de_serie.json (703 virales analizados por la investigación diaria). Se queda con los que se pueden hacer con
código (replicable_con_codigo >= 4, sin clips reales) y traduce cada mecánica a las piezas del motor STOP (pieza, objetivo,
movimiento). Así el arquitecto puede responder "¿cuántos millones hizo algo parecido a esta combinación?".

Junta también lo que rinde en NUESTRO canal (rendimiento.json): vistas a 48 h de cada formato contra la mediana del canal.

    python3 pipeline/arquitecto_v2/catalogo.py      # rehace catalogo.json y muestra el resumen
"""
import json
import math
import re
import statistics
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
DATOS = AQUI.parent / "datos"
SALIDA = AQUI / "catalogo.json"

REGLAS_MOV = [
    ("puntero", r"tablero|grilla|cuadr[ií]cula|rejilla|panel numerado"),
    ("rueda", r"rueda|ruleta|gira(n)? (continuamente|en c[ií]rculo|r[aá]pidamente)|c[ií]rculo de|forma(ndo)? un c[ií]rculo|en c[ií]rculo"),
    ("caida", r"\bcae(n)?\b|cayendo|caer|bajan?\b|desciende|tubo|desde (la parte )?(de )?arriba"),
    ("cinta", r"desliza|de lado a lado|desfilan|se desplaza|cinta|pasan r[aá]pidamente|carril"),
    ("rebote", r"rebota"),
    ("pendulo", r"p[eé]ndulo|se balancea"),
    ("giro", r"rota (r[aá]pidamente|sobre)|gira sobre s[ií]"),
]
REGLAS_OBJ = [
    ("grilla", r"deformad|caricaturizad|distorsionad|solo una es (la )?real|cara (real|original)"),
    ("hueco_cara", r"falta una secci[oó]n|hueco|pieza recortada se desplaza|rompecabezas"),
    ("marca", r"marca (circular|roja)|c[ií]rculo luminoso|dentro de la marca"),
    ("silueta", r"sombra|silueta negra|silueta oscura"),
    ("piernas", r"piernas|torso"),
    ("cuerpo_sin_cabeza", r"cuerpo|decapitad|encaj"),
]


def _pieza(txt, obj):
    if obj in ("grilla", "hueco_cara"):
        return "cara"
    if obj == "piernas" or re.search(r"torso", txt, re.I):
        return "torso"
    return "cabeza"


def traducir(a):
    txt = " ".join(str(a.get(k) or "") for k in ("mecanica", "primer_segundo", "nombre_formato"))
    mov = next((m for m, r in REGLAS_MOV if re.search(r, txt, re.I)), None)
    obj = next((o for o, r in REGLAS_OBJ if re.search(r, txt, re.I)), None)
    if obj == "grilla":
        mov = "puntero"
    return dict(pieza=_pieza(txt, obj) if obj else None, objetivo=obj, movimiento=mov)


def construir():
    fs = json.loads((DATOS / "fuera_de_serie.json").read_text())
    out = []
    for v in fs.values():
        a = v.get("analisis") or {}
        if (a.get("replicable_con_codigo") or 0) < 4 or a.get("usa_clips_reales") or a.get("es_futbol") is False:
            continue
        g = traducir(a)
        out.append(dict(id=v["id"], titulo=v.get("titulo", "")[:120], vistas=v.get("vistas", 0), subs=v.get("subs", 0),
                        interaccion=a.get("interaccion"), nombre=a.get("nombre_formato"), mecanica=(a.get("mecanica") or "")[:400],
                        primer_segundo=(a.get("primer_segundo") or "")[:200], por_que=(a.get("por_que_engancha") or "")[:240], **g))
    out.sort(key=lambda x: -x["vistas"])
    canal = rendimiento_canal()
    SALIDA.write_text(json.dumps(dict(virales=out, canal=canal), ensure_ascii=False, indent=0) + "\n")
    return out, canal


def rendimiento_canal():
    r = json.loads((DATOS / "rendimiento.json").read_text())
    vids = [v for v in r.get("videos", []) if v.get("vistas_48h")]
    med = statistics.median(v["vistas_48h"] for v in vids) if vids else 1
    por = {}
    for v in vids:
        por.setdefault(v.get("tipo"), []).append(v["vistas_48h"])
    return dict(mediana_48h=med, por_formato={k: dict(videos=len(x), ratio=round(statistics.median(x) / med, 2))
                                              for k, x in por.items() if len(x) >= 3})


def cargar():
    if not SALIDA.exists():
        construir()
    return json.loads(SALIDA.read_text())


def parecidos(spec, cat=None, n=5):
    """Los virales del catálogo más parecidos a una combinación (mismo movimiento pesa más que mismo objetivo y misma pieza)."""
    cat = cat or cargar()
    res = []
    for v in cat["virales"]:
        m = (0.45 * (v["movimiento"] == spec.get("movimiento")) + 0.35 * (v["objetivo"] == spec.get("objetivo"))
             + 0.20 * (v["pieza"] == spec.get("pieza")))
        if m > 0:
            res.append((m, v))
    res.sort(key=lambda t: (-t[0], -t[1]["vistas"]))
    return res[:n]


def potencial(spec, cat=None):
    """0-100: cuánto rindió en el mercado lo parecido a esta combinación. Suma vistas (en escala log) ponderadas por parecido al
    cuadrado y premia los de "pausar" (la interacción que gana en nuestro canal)."""
    cat = cat or cargar()
    tot = 0.0
    for v in cat["virales"]:
        m = (0.45 * (v["movimiento"] == spec.get("movimiento")) + 0.35 * (v["objetivo"] == spec.get("objetivo"))
             + 0.20 * (v["pieza"] == spec.get("pieza")))
        if m < 0.4:
            continue
        peso = math.log10(max(10, v["vistas"])) - 5                                   # 1 M -> 1, 10 M -> 2
        peso *= 1.5 if v.get("interaccion") == "pausar" else 1.0
        peso *= 1.2 if (v.get("subs") or 0) < 50000 else 1.0                          # canal chico: el formato rompe solo
        tot += max(0, peso) * m * m
    return round(100 * (1 - math.exp(-tot / 15)), 1)


# combinación -> formato del canal que ya la usa, y objetivo -> formatos del canal de esa familia (para el dato propio)
FORMATO_CANAL = {("cabeza", "cuerpo_sin_cabeza", "rueda"): "cabezas", ("torso", "piernas", "cinta"): "cinta",
                 ("cara", "grilla", "puntero"): "find"}
FAMILIA_CANAL = {"cuerpo_sin_cabeza": ["cabezas", "slot"], "piernas": ["cinta"], "grilla": ["find"]}


def canal(spec, cat=None):
    """Cuánto rinde en NUESTRO canal lo de la misma familia (vistas 48 h / mediana). Sin datos: 1,0 (ni premio ni castigo).
    La celebridad entre las piezas suma: en el canal rinde 4,2x."""
    cat = cat or cargar()
    pf = (cat.get("canal") or {}).get("por_formato") or {}
    k = (spec.get("pieza"), spec.get("objetivo"), spec.get("movimiento"))
    if k in FORMATO_CANAL:
        r = (pf.get(FORMATO_CANAL[k]) or {}).get("ratio", 1.0)
    else:
        rs = [(pf.get(f) or {}).get("ratio") for f in FAMILIA_CANAL.get(spec.get("objetivo"), [])]
        rs = [x for x in rs if x]
        r = math.exp(sum(math.log(x) for x in rs) / len(rs)) if rs else 1.0
    if "celebridad" in (spec.get("giros") or []):
        r *= 1.25
    return round(r, 2)


# ================================================================================================ familia ELEGIR (31/12)
# "Pausá para elegir y mirá qué pasa" (motor_elegir.py). En el mercado son los virales de interacción "elegir" y los de pausar
# donde se elige (Who stops Neymar 8,2 M, Player Choice Battery Race 3,4 M, Choose & Pause 3,3 M); en el canal, WHO STOPS HIM.
REGLAS_PRUEBA = {
    "penal": r"arquero|portero|penal|atajar|ataj|keeper",
    "regate": r"gambet|regate|dribbl|defensor|esquiva",
    "tiro": r"\bpatea|dispara|\btiros?\b|remate|qui[eé]n (hizo|meti[oó]) m[aá]s goles",
    "carrera": r"\bcarreras?\b|\brace\b|carriles?|bater[ií]a|velocidad",
    "sobre": r"\bsobres?\b|\bpacks?\b|caja|cofre|misteri|recompensa|premio",
}
SELECTOR_MERCADO = {"marco": r"marco|recuadro|resalta|señala", "ruleta": r"ruleta|rueda|gira", "cinta": r"desliza|cinta|pasan|desfilan",
                    "luz": r"luz|foco|ilumina"}


def potencial_elegir(spec, cat=None):
    """0-100, como potencial(): vistas (escala log) de los virales de elegir/pausar que se parecen a esta prueba y selector."""
    cat = cat or cargar()
    tot = 0.0
    for v in cat["virales"]:
        if v.get("interaccion") not in ("elegir", "pausar"):
            continue
        txt = " ".join(str(v.get(k) or "") for k in ("mecanica", "nombre", "primer_segundo", "titulo"))
        m = 0.7 * bool(re.search(REGLAS_PRUEBA[spec["prueba"]], txt, re.I)) + 0.3 * bool(
            re.search(SELECTOR_MERCADO[spec["selector"]], txt, re.I))
        if m < 0.3:
            continue
        peso = math.log10(max(10, v["vistas"])) - 5
        peso *= 1.5 if v.get("interaccion") == "pausar" else 1.2
        peso *= 1.2 if (v.get("subs") or 0) < 50000 else 1.0
        tot += max(0, peso) * m * m
    return round(100 * (1 - math.exp(-tot / 15)), 1)


_CANAL_HOY = {}


def _canal_hoy():
    if not _CANAL_HOY:
        try:
            _CANAL_HOY.update(rendimiento_canal()["por_formato"])
        except Exception:
            pass
    return _CANAL_HOY


def canal_elegir(spec, cat=None):
    """Lo de la familia en NUESTRO canal: WHO STOPS HIM (quienpara). Lo que no es exactamente eso se descuenta 20 % (no está probado)."""
    cat = cat or cargar()
    pf = (cat.get("canal") or {}).get("por_formato") or {}
    if "quienpara" not in pf:                   # el catálogo fijo es del 26/12 (WHO STOPS HIM todavía sin 3 videos): datos de hoy
        pf = _canal_hoy()
    r = (pf.get("quienpara") or {}).get("ratio", 1.0)
    if (spec["opciones"], spec["selector"], spec["prueba"]) != ("arqueros", "marco", "penal"):
        r *= 0.8
    if "celebridad" in (spec.get("giros") or []):
        r *= 1.25
    return round(r, 2)


if __name__ == "__main__":
    virales, canal = construir()
    print(len(virales), "virales hechos con código ·", sum(v["interaccion"] == "pausar" for v in virales), "de pausar")
    from collections import Counter
    print("movimientos:", Counter(v["movimiento"] for v in virales if v["interaccion"] == "pausar"))
    print("objetivos:", Counter(v["objetivo"] for v in virales if v["interaccion"] == "pausar"))
    print("canal:", json.dumps(canal, ensure_ascii=False)[:600])
    sys.exit(0)
