#!/usr/bin/env python3
"""
ARQUITECTO DE VIRALIDAD v2 (26/12). Inventa formatos de "pausá en el momento justo" que se arman 100 % con código, los construye,
los examina y descarta lo malo antes de mostrarlo. Corre sin pagar nada (Gemini gratis es opcional).

Qué cambió respecto del arquitecto viejo (0 de 18 aprobados del 16 al 25/12):
  - Antes copiaba un viral por vez y, si no era CINTA / HEAD FIT / SLOT, le pedía a Gemini que escribiera el video desde cero
    (cajas planas, casi sin movimiento). Ahora compone con las piezas del motor STOP (produccion/motor_stop.py): siempre recortes
    reales grandes, movimiento continuo y un instante exacto de encaje.
  - Estudia: catálogo de 187 virales hechos con código (42 de pausar) traducidos a piezas, más lo que rinde en nuestro canal.
  - Puntúa cada idea antes de construirla: potencial en el mercado + rendimiento de la familia en el canal + novedad.
  - Prueba y error: construye, pasa el EXAMEN FIJO (examen.py) y si falla corrige solo (más vueltas, otro arranque, otra duración,
    otro movimiento) hasta 3 veces. Solo propone lo que aprueba.
  - Nunca toca la fábrica: deja la spec en pipeline/formatos_stop/ con estado "propuesta" y la muestra; pasar a la fábrica es
    decisión del CEO.

    python3 pipeline/arquitecto_v2/arquitecto.py ideas          # ranking de combinaciones (sin construir)
    python3 pipeline/arquitecto_v2/arquitecto.py correr [n]     # inventa, construye y examina n formatos
    python3 pipeline/arquitecto_v2/arquitecto.py banco          # el examen fijo de 12 casos (antes / después)
"""
import itertools
import json
import os
import random
import re
import sys
import time
from datetime import date
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parents[1]
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(RAIZ / "produccion"))
import catalogo as CAT  # noqa: E402
import examen as EX  # noqa: E402
import motor_elegir as ME  # noqa: E402
import motor_stop as MS  # noqa: E402

SPECS = RAIZ / "pipeline" / "formatos_stop"
MUESTRAS = RAIZ / "produccion" / "salida" / "arquitecto_v2"
ESTADO = RAIZ / "pipeline" / "datos" / "arquitecto_v2.json"
REPORTES = RAIZ / "reports" / "arquitecto_v2"
INTENTOS = 3

NOMBRE_EN_PANTALLA = {
    ("cuerpo_sin_cabeza", "caida"): "HEAD DROP", ("cuerpo_sin_cabeza", "cinta"): "HEAD LINE", ("cuerpo_sin_cabeza", "orbita"): "HEAD ORBIT",
    ("cuerpo_sin_cabeza", "rebote"): "BOUNCING HEAD", ("cuerpo_sin_cabeza", "pendulo"): "HEAD SWING", ("cuerpo_sin_cabeza", "giro"): "SPIN THE HEAD",
    ("cuerpo_sin_cabeza", "tamano"): "RIGHT SIZE HEAD", ("cuerpo_sin_cabeza", "rueda"): "HEAD WHEEL",
    ("piernas", "caida"): "BODY DROP", ("piernas", "rebote"): "BOUNCING BODY", ("piernas", "pendulo"): "BODY SWING",
    ("piernas", "giro"): "SPIN THE BODY", ("piernas", "tamano"): "RIGHT SIZE BODY",
    ("silueta", "cinta"): "SHADOW FIT", ("silueta", "caida"): "SHADOW DROP", ("silueta", "rueda"): "SHADOW WHEEL",
    ("silueta", "orbita"): "SHADOW ORBIT", ("silueta", "rebote"): "SHADOW BOUNCE", ("silueta", "pendulo"): "SHADOW SWING",
    ("silueta", "giro"): "SHADOW SPIN", ("silueta", "tamano"): "SHADOW SIZE",
    ("hueco_cara", "cinta"): "FACE FIX", ("hueco_cara", "caida"): "FACE DROP", ("hueco_cara", "rebote"): "FACE BOUNCE",
    ("hueco_cara", "pendulo"): "FACE SWING", ("hueco_cara", "giro"): "FACE SPIN", ("hueco_cara", "tamano"): "FACE SIZE",
    ("marca", "cinta"): "STOP IN THE CIRCLE", ("marca", "caida"): "CATCH IN THE CIRCLE", ("marca", "rueda"): "CIRCLE WHEEL",
    ("marca", "orbita"): "CIRCLE ORBIT", ("marca", "rebote"): "BOUNCE INTO THE CIRCLE", ("marca", "pendulo"): "SWING INTO THE CIRCLE",
    ("marca", "giro"): "SPIN STOP", ("marca", "tamano"): "SIZE STOP", ("grilla", "puntero"): "FIND THE REAL",
}
TITULOS = {
    "cuerpo_sin_cabeza": ["Pause when {n}'s head fits 🛑", "Can you stop {n}'s head in time? 99% fail", "Only 1% can fit {n}'s head ⚽",
                          "{n} vs {a} vs {b}: pause at the right moment 🛑"],
    "piernas": ["Stop when {n} is complete 🛑", "Can you build {n}? 99% fail ⚽", "Pause on the real {n} body 🛑"],
    "silueta": ["Pause on {n}'s shadow 🛑", "Which one fits {n}'s shadow? 99% fail", "Match {n} with his shadow ⚽"],
    "hueco_cara": ["Fix {n}'s face 🛑", "Pause when {n}'s face is perfect 99% fail", "Only 1% can fix {n} ⚽"],
    "marca": ["Stop {n} in the circle 🛑", "Pause when {n} is inside 99% fail", "{n} vs {a}: stop him in the circle ⚽"],
    "grilla": ["Find the real {n} 🛑", "Only one is the real {n} 99% fail", "Pause on the real {n} ⚽"],
}


# ================================================================================================ estado
def estado():
    return json.loads(ESTADO.read_text()) if ESTADO.exists() else {"probadas": [], "historial": []}


def guardar_estado(e):
    ESTADO.parent.mkdir(parents=True, exist_ok=True)
    ESTADO.write_text(json.dumps(e, ensure_ascii=False, indent=1) + "\n")


NOMBRE_ELEGIR = {"penal": "WHO STOPS HIM", "regate": "WHO STOPS HIS SKILLS", "tiro": "WHO SCORES", "carrera": "WHO WINS THE RACE",
                 "sobre": "PICK YOUR PACK"}
SELECTOR_EN_PANTALLA = {"marco": "", "ruleta": "SPIN", "cinta": "LINE", "luz": "LIGHT"}


def es_elegir(spec):
    return spec.get("motor") == "motor_elegir" or "prueba" in spec


def firma(spec):
    if es_elegir(spec):
        return "|".join(["elegir", spec["opciones"], spec["selector"], spec["prueba"]] + sorted(spec.get("giros") or []))
    return "|".join([spec["pieza"], spec["objetivo"], spec["movimiento"]] + sorted(spec.get("giros") or []))


def existe(spec):
    return ME.es_existente(spec) if es_elegir(spec) else MS.es_existente(spec)


def render(spec, mp4, semilla):
    return (ME if es_elegir(spec) else MS).render(spec, mp4, semilla)


# ================================================================================================ ideas
def todas_las_combinaciones():
    """Todo lo que el motor sabe armar y que se puede validar (es el espacio donde busca el arquitecto)."""
    out = []
    for pieza, objs in MS.COMPATIBLE.items():
        for obj in objs:
            for mov in MS.MOVIMIENTOS:
                for giros in ([], ["celebridad"], ["saltos"], ["rondas"]):
                    s = dict(pieza=pieza, objetivo=obj, movimiento=mov, giros=list(giros),
                             perillas=dict(dur=9.5 if "rondas" in giros else 7.0, vueltas=2, n_piezas=6, t_encaje=0.5))
                    if not MS.validar(s):
                        out.append(s)
    for s in ME.todas_las_combinaciones():              # 31/12: la familia "pausá para elegir" (la de WHO STOPS HIM)
        out.append(dict(s, motor="motor_elegir", perillas=dict(t_elige=3.6)))
    return out


def puntuar(spec, cat=None, ya=None):
    cat = cat or CAT.cargar()
    el = es_elegir(spec)
    pot = CAT.potencial_elegir(spec, cat) if el else CAT.potencial(spec, cat)
    can = CAT.canal_elegir(spec, cat) if el else CAT.canal(spec, cat)
    existe = bool(ME.es_existente(spec)) if el else MS.es_existente(spec)
    ya = ya or set()
    nov = 0 if existe else (40 if firma(spec) in ya else 100)
    # movimientos que el canal nunca usó suman un poco (novedad real para la audiencia)
    if not el and spec["movimiento"] in ("rebote", "pendulo", "giro", "tamano", "caida", "orbita"):
        nov = min(100, nov + 10) if nov else 0
    total = 0.45 * pot + 0.35 * min(100, can / 3 * 100) + 0.20 * nov
    if existe:
        total *= 0.3                        # ya existe: casi nunca vale la pena "inventarlo" de nuevo
    return dict(potencial=pot, canal=can, novedad=nov, total=round(total, 1), existe=existe)


def ranking(cat=None, ya=None):
    cat = cat or CAT.cargar()
    res = [(puntuar(s, cat, ya), s) for s in todas_las_combinaciones()]
    res.sort(key=lambda t: -t[0]["total"])
    return res


def completar(spec):
    """De combinación a spec del formato: id, nombre, títulos y perillas razonables."""
    s = json.loads(json.dumps(spec))
    if es_elegir(s):
        nom = NOMBRE_ELEGIR[s["prueba"]]
        if SELECTOR_EN_PANTALLA[s["selector"]]:
            nom += " " + SELECTOR_EN_PANTALLA[s["selector"]]
        if s["opciones"] == "celebridades":
            nom += " CELEBS"
        nom += {"celebridad": " + CELEB", "sorpresa": " UPSET"}.get((s.get("giros") or [""])[0], "")
        s.setdefault("nombre", nom)
        s.setdefault("id", re.sub(r"[^a-z0-9_]", "", ("el_" + "_".join([s["prueba"], s["selector"], s["opciones"][:5]] +
                                                                       [g[:4] for g in s.get("giros", [])])).lower())[:30])
        s.setdefault("titulos", ME.TITULOS[s["prueba"]])
        s.setdefault("perillas", {}).setdefault("t_elige", 3.6)
        s.update(motor="motor_elegir", propuesta_por="arquitecto_v2")
        return s
    nom = NOMBRE_EN_PANTALLA.get((s["objetivo"], s["movimiento"]), f"{s['objetivo']} {s['movimiento']}".upper())
    if "celebridad" in s.get("giros", []):
        nom += " + CELEB"
    if "rondas" in s.get("giros", []):
        nom += " LEVELS"
    s.setdefault("nombre", nom)
    s.setdefault("id", re.sub(r"[^a-z0-9_]", "", ("st_" + "_".join([s["movimiento"], s["objetivo"][:6], s["pieza"][:3]] +
                                                                  [g[:4] for g in s.get("giros", [])])).lower())[:28])
    s.setdefault("titulos", TITULOS[s["objetivo"]])
    s.setdefault("perillas", {})
    p = s["perillas"]
    p.setdefault("dur", 9.5 if "rondas" in s.get("giros", []) else 7.0)
    p.setdefault("vueltas", 2)
    p.setdefault("n_piezas", 6)
    p.setdefault("t_encaje", 0.5)
    s.update(motor="motor_stop", propuesta_por="arquitecto_v2")
    return s


# ================================================================================================ Gemini (opcional, gratis)
def prompt_gemini(cat, top, n=6):
    pausar = [v for v in cat["virales"] if v["interaccion"] == "pausar"][:14]
    return (
        "You are the format ARCHITECT of an automated football YouTube Shorts channel made 100% by code (real photo cut-outs of star "
        "players, no footage). Invent NEW 'pause at the right moment' formats by COMBINING the pieces our engine already renders well.\n"
        f"Engine pieces: pieza (what moves) {list(MS.PIEZAS)}; objetivo (where it must land) {list(MS.OBJETIVOS)}; movimiento "
        f"{list(MS.MOVIMIENTOS)}; giros (twists) {list(MS.GIROS)}. Compatible pieza->objetivo: {json.dumps(MS.COMPATIBLE)}. Rules: grilla "
        "only with puntero; torso never with rueda/orbita; hueco_cara never with rueda/orbita.\n"
        f"ALREADY on our channel (not new): {json.dumps([list(k) + [v] for k, v in MS.EXISTENTES.items()])}.\n"
        "Our channel data (48h views vs channel median): " + json.dumps(cat["canal"]["por_formato"]) +
        ". Stars by performance: Yamal 1.35, Messi 1.28, Ronaldo 1.19, Neymar 1.0, Vini 0.86, Haaland 0.6, Mbappe 0.32. Formats where "
        "something keeps moving and fits at one exact instant win (conveyor 3.0x, head fit 3.0x, celebrity decoy 4.2x); static ones lose.\n"
        "Viral pause formats in the market (views, mechanic, why it hooks): " +
        json.dumps([dict(vistas=v["vistas"], nombre=v["nombre"], mecanica=v["mecanica"][:220], por_que=v["por_que"][:160],
                         piezas=[v["pieza"], v["objetivo"], v["movimiento"]]) for v in pausar], ensure_ascii=False) +
        "\nOur own scoring of combinations (higher is better): " + json.dumps([dict(s=[x["pieza"], x["objetivo"], x["movimiento"]] +
                                                                                 x.get("giros", []), puntos=p["total"]) for p, x in top[:15]]) +
        f"\n\nAnswer JSON: {{\"ideas\": [up to {n} of {{\"pieza\": ..., \"objetivo\": ..., \"movimiento\": ..., \"giros\": [...], "
        "\"perillas\": {\"dur\": 5.5-12, \"vueltas\": 1-5, \"n_piezas\": 4-8, \"t_encaje\": 0.2-0.8}, \"gancho\": {\"texto\": \"English, "
        "max 6 words, use {n} for the star\", \"insignia\": \"99% FAIL style, max 3 words\"}, \"titulos\": [3 English templates with {n} {a} "
        "{b}], \"por_que_pega\": \"one sentence\"}}]}}. Only valid combinations. Prefer ideas that are new for our channel AND close to "
        "market virals.")


def ideas_gemini(cat, top, llamar=None):
    if llamar is None:
        if not os.environ.get("GEMINI_API_KEY"):
            return []
        sys.path.insert(0, str(RAIZ / "pipeline"))
        import ojos
        llamar = ojos._llamar_defecto()
        if not llamar:
            return []
    try:
        r = llamar([{"text": prompt_gemini(cat, top)}])
    except Exception as e:
        print("arquitecto_v2: Gemini falló", e)
        return []
    out = []
    for x in (r or {}).get("ideas", []) if isinstance(r, dict) else []:
        s = {k: x.get(k) for k in ("pieza", "objetivo", "movimiento", "giros", "perillas", "gancho", "titulos") if x.get(k) is not None}
        s["giros"] = [g for g in (s.get("giros") or []) if g in MS.GIROS]
        if isinstance(s.get("titulos"), list) and not all(isinstance(t, str) and "{n}" in t for t in s["titulos"]):
            s.pop("titulos")
        if not MS.validar(dict(s, perillas=s.get("perillas") or {})):
            s["origen"] = "gemini"
            s["por_que_pega"] = str(x.get("por_que_pega", ""))[:240]
            out.append(s)
    return out


# ================================================================================================ prueba y error
def corregir(spec, ex, intento, rng):
    """Lo que hace después de un examen que no aprobó. Cada arreglo apunta a un criterio que falló."""
    s = json.loads(json.dumps(spec))
    p = s["perillas"]
    c = ex.get("criterios", {})
    cambios = []
    if es_elegir(s):
        if not c.get("R", True) or not c.get("N", True):
            otros = [x for x in ("ruleta", "cinta", "luz", "marco") if x != s["selector"]
                     and not ME.validar(dict(s, selector=x)) and not ME.es_existente(dict(s, selector=x))]
            if otros:
                s["selector"] = rng.choice(otros)
                cambios.append(f"otra forma de elegir ({s['selector']})")
                s.pop("id", None); s.pop("nombre", None)
                s = completar(s)
        if not c.get("D", True):
            p["t_elige"] = 3.0
            cambios.append("elige más rápido (3 s)")
        if not c.get("G", True):
            p["t_elige"] = max(2.8, float(p.get("t_elige", 3.6)) - 0.4)
            cambios.append("arranque más rápido")
        return s, cambios
    if not c.get("M", True):
        if "saltos" in s.get("giros", []):
            s["giros"].remove("saltos"); cambios.append("sin saltos (se mueve todo el tiempo)")
        else:
            p["vueltas"] = min(5, int(p.get("vueltas", 2)) + 1); cambios.append(f"más vueltas ({p['vueltas']})")
    if not c.get("G", True):
        p["t_encaje"] = 0.3 if p.get("t_encaje", 0.5) > 0.35 else 0.6; cambios.append(f"arranque distinto (encaje {p['t_encaje']})")
        p["vueltas"] = min(5, int(p.get("vueltas", 2)) + 1)
    if not c.get("L", True):
        p["lluvia"] = False
        p["n_piezas"] = max(4, int(p.get("n_piezas", 6)) - 1); cambios.append("menos piezas a la vez (estaba amontonado)")
    if not c.get("D", True):
        p["dur"] = 7.0; cambios.append("duración 7 s")
    if not c.get("N", True):
        nuevos = [m for m in ("caida", "rebote", "pendulo", "giro", "tamano") if not MS.validar(dict(s, movimiento=m))]
        if nuevos:
            s["movimiento"] = rng.choice(nuevos); cambios.append(f"otro movimiento ({s['movimiento']})")
            s.pop("id", None); s.pop("nombre", None)
            s = completar(s)
    return s, cambios


# 31/12 CEO sobre las 12 muestras de "pausá para elegir": "se ven horribles, baratos y no se entienden; no viene de formatos virales
# que ya funcionaron; cero creatividad". El examen de píxeles las aprobó (11 de 12): el movimiento y el gancho medidos no ven si un
# video se ve barato, si un recorte es de otro jugador (pasó: "R9" con la cara de Cristiano) o si una cara tapa el puntaje.
# Por eso, antes del examen, dos puertas que no se miden con píxeles y que esas 12 no pasaban:
#   F  fuente: el formato copia un viral real de 1 M+ vistas con su ficha cuadro por cuadro (pipeline/datos/fichas_virales.json),
#      o es una idea original que el CEO ya vio y aprobó ("aprobada_por_ceo"). Sin eso no se propone.
#   V  recortes verificados a mano: solo los de RECORTES_VERIFICADOS (vistos uno por uno el 31/12). Nada del índice automático.
FICHAS = RAIZ / "pipeline" / "datos" / "fichas_virales.json"
RECORTES_VERIFICADOS = {"cuerpos/cristiano_ronaldo_1", "cuerpos/lionel_messi_2", "cuerpos/gianluigi_buffon_2"}


def puertas(spec):
    """Problemas que impiden proponer el formato aunque apruebe el examen de píxeles."""
    p = []
    fichas = json.loads(FICHAS.read_text()) if FICHAS.exists() else {}
    fuente = spec.get("fuente_viral")
    if not spec.get("aprobada_por_ceo") and not (fuente and fuente in fichas and "error" not in fichas[fuente]):
        p.append("F: no copia un viral real con ficha ni es una idea que el CEO ya aprobó")
    usados = set(spec.get("recortes") or [])
    if es_elegir(spec) or not usados or not usados <= RECORTES_VERIFICADOS:
        p.append("V: usa recortes que nadie revisó a mano")
    return p


def construir_y_examinar(spec, semilla=1, carpeta=MUESTRAS, rng=None):
    rng = rng or random.Random(semilla)
    s = completar(spec)
    vueltas = []
    mejor = None
    for k in range(INTENTOS):
        mp4 = carpeta / f"{s['id']}_{semilla}_{k + 1}.mp4"
        t = time.time()
        try:
            _, info = render(s, mp4, semilla + k)
            ex = EX.examinar(mp4)
        except Exception as e:
            info, ex = {}, dict(aprueba=False, nota=0, criterios=dict(C=False), motivo=f"no se construyó: {str(e)[:160]}")
        v = dict(intento=k + 1, nota=ex.get("nota"), aprueba=ex.get("aprueba"), criterios=ex.get("criterios"), motivo=ex.get("motivo"),
                 muestra=(str(mp4.relative_to(RAIZ)) if mp4.is_relative_to(RAIZ) else str(mp4)) if mp4.exists() else None, segundos=round(time.time() - t, 1),
                 protagonista=info.get("protagonista"))
        vueltas.append(v)
        if mejor is None or (ex.get("nota") or 0) > (mejor[1].get("nota") or 0):
            mejor = (dict(s), ex, v)
        if ex.get("aprueba"):
            break
        s, cambios = corregir(s, ex, k, rng)
        v["arreglo"] = cambios
        if not cambios:
            break
    return dict(spec=mejor[0], examen=mejor[1], vueltas=vueltas, aprueba=bool(mejor[1].get("aprueba")))


# ================================================================================================ corrida diaria
def correr(n=2, llamar=None, semilla=None):
    semilla = semilla or int(date.today().strftime("%Y%m%d"))
    rng = random.Random(semilla)
    cat = CAT.cargar()
    e = estado()
    ya = set(e["probadas"])
    top = ranking(cat, ya)
    cand = ideas_gemini(cat, top, llamar) + [s for p, s in top if not p["existe"]]
    vistos, hechos, regs = set(), [], []
    for s in cand:
        f = firma(s)
        if f in vistos or f in ya or existe(s):
            continue
        vistos.add(f)
        if es_elegir(s) and puertas(completar(s)):
            continue                                         # 31/12: la familia ELEGIR sin fuente ni recortes revisados no se propone
        r = construir_y_examinar(s, semilla=rng.randrange(1, 10 ** 6), rng=rng)
        pts = puntuar(r["spec"], cat, ya)
        reg = dict(fecha=date.today().isoformat(), firma=firma(r["spec"]), nombre=r["spec"]["nombre"], origen=s.get("origen", "busqueda"),
                   puntos=pts, aprueba=r["aprueba"], nota=r["examen"].get("nota"), vueltas=r["vueltas"])
        regs.append(reg)
        e["probadas"] = (e["probadas"] + [f, firma(r["spec"])])[-500:]
        if r["aprueba"]:
            sp = dict(r["spec"], estado="propuesta", examen=r["examen"], puntos=pts, muestra=r["vueltas"][-1]["muestra"],
                      fecha=date.today().isoformat())
            SPECS.mkdir(parents=True, exist_ok=True)
            (SPECS / f"{sp['id']}.json").write_text(json.dumps(sp, ensure_ascii=False, indent=1) + "\n")
            hechos.append(sp)
        if len(hechos) >= n or len(regs) >= n * 3:
            break
    e["historial"] = (e["historial"] + regs)[-200:]
    e["ultima_corrida"] = date.today().isoformat()
    guardar_estado(e)
    parte(regs)
    return hechos, regs


def parte(regs):
    REPORTES.mkdir(parents=True, exist_ok=True)
    L = [f"# Arquitecto v2 · {date.today().isoformat()}", ""]
    for r in regs:
        L.append(f"- **{r['nombre']}** ({r['firma']}) · {'APROBÓ' if r['aprueba'] else 'no aprobó'} · examen {r['nota']}/100 · "
                 f"potencial {r['puntos']['potencial']}, canal {r['puntos']['canal']}x, novedad {r['puntos']['novedad']}")
        for v in r["vueltas"]:
            L.append(f"  - intento {v['intento']}: {v['nota']}/100 {v.get('motivo') or 'aprueba'}"
                     + (f" → arreglo: {', '.join(v['arreglo'])}" if v.get("arreglo") else ""))
    (REPORTES / f"{date.today().isoformat()}.md").write_text("\n".join(L) + "\n")


# ================================================================================================ examen fijo de 12 casos
def casos_banco(cat=None):
    """12 virales de pausar del catálogo, fijos (los de más vistas que se pueden traducir a piezas), uno por mecánica distinta."""
    cat = cat or CAT.cargar()
    pausar = [v for v in cat["virales"] if v["interaccion"] == "pausar"]
    out, vistos = [], set()
    for v in pausar:
        k = (v["objetivo"], v["movimiento"])
        if k not in vistos:
            vistos.add(k); out.append(v)
    for v in pausar:                                   # si no hay 12 mecánicas distintas, se completa con los de más vistas
        if len(out) >= 12:
            break
        if v not in out:
            out.append(v)
    return out[:12]


def idea_para(ref, cat, ya):
    """La mejor combinación inspirada en ese viral: comparte lo más posible con él, pero tiene que ser nueva para el canal."""
    mejores = []
    for p, s in ranking(cat, ya):
        if p["existe"] or firma(s) in ya or es_elegir(s):
            continue
        cerca = (s["movimiento"] == ref["movimiento"]) * 2 + (s["objetivo"] == ref["objetivo"]) * 2 + (s["pieza"] == ref["pieza"])
        mejores.append((cerca, p["total"], s))
    mejores.sort(key=lambda t: (-t[0], -t[1]))
    return mejores[0][2] if mejores else None


def banco(salida=None):
    cat = CAT.cargar()
    casos = casos_banco(cat)
    ya, res = set(), []
    carpeta = MUESTRAS / "banco"
    for i, ref in enumerate(casos):
        s = idea_para(ref, cat, ya)
        if not s:
            res.append(dict(caso=i + 1, referencia=ref["nombre"], resultado="sin idea"))
            continue
        ya.add(firma(s))
        r = construir_y_examinar(s, semilla=100 + i, carpeta=carpeta)
        res.append(dict(caso=i + 1, referencia=f"{ref['nombre']} ({ref['vistas'] / 1e6:.1f} M)", idea=r["spec"]["nombre"],
                        firma=firma(r["spec"]), aprueba=r["aprueba"], nota=r["examen"].get("nota"), criterios=r["examen"].get("criterios"),
                        intentos=len(r["vueltas"]), muestra=r["vueltas"][-1]["muestra"], motivo=r["examen"].get("motivo")))
        print(json.dumps(res[-1], ensure_ascii=False))
    resumen = dict(casos=len(res), aprueban=sum(bool(x.get("aprueba")) for x in res),
                   nota_media=round(sum(x.get("nota") or 0 for x in res) / max(1, len(res)), 1),
                   **{k: sum(bool((x.get("criterios") or {}).get(k)) for x in res) for k in "CNMRGDL"})
    out = dict(fecha=date.today().isoformat(), resumen=resumen, casos=res)
    if salida:
        Path(salida).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    return out


def banco_elegir(salida=None, n=12):
    """31/12: examen fijo de la familia ELEGIR. Una idea por cada par (prueba, selector), las de más puntaje, sin repetir la que ya
    existe (WHO STOPS HIM). Mismo examen v3 que el resto."""
    cat = CAT.cargar()
    vistos, casos = set(), []
    for p, s in ranking(cat):
        if not es_elegir(s) or p["existe"] or (s["prueba"], s["selector"]) in vistos:
            continue
        vistos.add((s["prueba"], s["selector"]))
        casos.append(s)
    casos = casos[:n]
    res = []
    for i, s in enumerate(casos):
        r = construir_y_examinar(s, semilla=300 + i, carpeta=MUESTRAS / "banco_elegir")
        res.append(dict(caso=i + 1, idea=r["spec"]["nombre"], firma=firma(r["spec"]), aprueba=r["aprueba"], nota=r["examen"].get("nota"),
                        criterios=r["examen"].get("criterios"), intentos=len(r["vueltas"]), muestra=r["vueltas"][-1]["muestra"],
                        motivo=r["examen"].get("motivo")))
        print(json.dumps(res[-1], ensure_ascii=False))
    resumen = dict(casos=len(res), aprueban=sum(bool(x.get("aprueba")) for x in res),
                   nota_media=round(sum(x.get("nota") or 0 for x in res) / max(1, len(res)), 1),
                   **{k: sum(bool((x.get("criterios") or {}).get(k)) for x in res) for k in "CNRGDL"})
    out = dict(fecha=date.today().isoformat(), resumen=resumen, casos=res)
    if salida:
        Path(salida).write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
    return out


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "correr"
    if cmd == "ideas":
        for p, s in ranking()[:25]:
            print(p["total"], firma(s), p)
    elif cmd == "banco_elegir":
        print(json.dumps(banco_elegir(sys.argv[2] if len(sys.argv) > 2 else None)["resumen"], ensure_ascii=False))
    elif cmd == "banco":
        print(json.dumps(banco(sys.argv[2] if len(sys.argv) > 2 else None)["resumen"], ensure_ascii=False))
    else:
        h, r = correr(int(sys.argv[2]) if len(sys.argv) > 2 else 2)
        print(f"{len(h)} formatos aprobados de {len(r)} probados")
