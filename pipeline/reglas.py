#!/usr/bin/env python3
"""
REGLAS (09/12, sistema 1 de 4, pedido del CEO): un solo libro de reglas (pipeline/reglas_canal.json) y los validadores que lo aplican.
Lo usan el control de calidad (control_calidad.py), el gerente diario (gerente_diario.py) y el motor de formatos (motor_formatos.py).
Sin IA: todo es código que decide igual siempre. A Gemini se le pasa `para_gemini()` para que razone con las mismas reglas.

    python3 pipeline/reglas.py "Ronaldo vs MrBeast or Messi stop challenge 🔥🛑" cinta Ronaldo MrBeast Messi
"""
import json
import re
import sys
import unicodedata
from pathlib import Path

RUTA = Path(__file__).resolve().parent / "reglas_canal.json"
_R = None

PALABRAS_CORTAS = {"vs", "or", "it", "me", "up", "go", "is", "in", "on", "to", "of", "no", "so", "ok", "us", "we", "he", "be", "do", "a", "i"}
EMOJI_RE = re.compile("[\U0001F000-\U0001FAFF☀-➿⬀-⯿]")


def cargar(recargar=False):
    global _R
    if _R is None or recargar:
        _R = json.loads(RUTA.read_text())
    return _R


def _plano(s):
    """minúsculas sin acentos ni símbolos: 'Mbappé' == 'mbappe'."""
    s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9 ]+", " ", s)


# ---------------------------------------------------------------- títulos
def validar_titulo(titulo, nombres=(), tipo=None):
    """Lista de problemas del título ([] = pasa). Cada problema es un texto corto que entiende el CEO."""
    T = cargar()["titulos"]
    p = []
    if not isinstance(titulo, str) or not titulo.strip():
        return ["título vacío"]
    t = titulo.strip()
    if len(t) > T["largo_max"]:
        p.append(f"título largo ({len(t)} > {T['largo_max']})")
    if len(t) < T["largo_min"]:
        p.append(f"título corto ({len(t)} < {T['largo_min']})")
    if "{" in t or "}" in t:
        p.append("plantilla sin completar ({...})")
    for x in T["prohibidos"]:
        if re.search(x["patron"], t):
            p.append(f"prohibido: {x['patron']} ({x['por']})")
    if len(re.findall(r"#\w+", t)) > T["hashtags_max"]:
        p.append("demasiados hashtags")
    if len(EMOJI_RE.findall(t)) > T["emojis_max"]:
        p.append("demasiados emojis")
    nom = [n for n in nombres if isinstance(n, str) and n.strip()]
    if T["requiere_jugador"] and tipo not in T["sin_jugador_permitido"]:
        pl = _plano(t)
        palabras = set(pl.split())
        if nom and not any(_plano(n).strip() in pl or any(len(w) >= 3 and w in palabras for w in _plano(n).split()) for n in nom):
            p.append("el título no nombra a ningún jugador del video")
    sin_tags = re.sub(r"(\s#\w+)+\s*$", "", t)                                # lo último antes de los hashtags
    ult = re.findall(r"[A-Za-z]+$", sin_tags)
    if len(t) >= T["cortado_si_termina_en_palabra_y_largo_mayor_a"] and ult and len(ult[0]) <= 2 \
            and ult[0].lower() not in PALABRAS_CORTAS:
        p.append("título cortado a mitad de palabra")
    return p


# ---------------------------------------------------------------- video (medidas de ffprobe)
def validar_video(info):
    """info: dict(dur, ancho, alto, fps, audio, luz0, diferencia, kb). Devuelve problemas duros (rechazan el video)."""
    V = cargar()["video"]
    p = []
    if not info:
        return ["el video no existe o no se puede leer"]
    d = info.get("dur") or 0
    if d < V["dur_min"]:
        p.append(f"dura {d:.1f} s (mín {V['dur_min']})")
    if d > V["dur_max"]:
        p.append(f"dura {d:.1f} s (máx {V['dur_max']}: deja de ser Short)")
    if (info.get("ancho"), info.get("alto")) != (V["ancho"], V["alto"]):
        p.append(f"tamaño {info.get('ancho')}x{info.get('alto')} (tiene que ser {V['ancho']}x{V['alto']})")
    if (info.get("fps") or 0) < V["fps_min"]:
        p.append(f"{info.get('fps')} cuadros/s (mín {V['fps_min']})")
    if V["audio_obligatorio"] and not info.get("audio"):
        p.append("sin audio")
    if info.get("luz0") is not None and info["luz0"] < V["luz_min_primer_cuadro"]:
        p.append("el primer cuadro está negro")
    if info.get("diferencia") is not None and info["diferencia"] < V["diferencia_min_entre_cuadros"]:
        p.append("el video está congelado (los cuadros son iguales)")
    if info.get("kb") is not None and info["kb"] < V["peso_min_kb"]:
        p.append(f"archivo muy chico ({info['kb']} KB)")
    return p


# ---------------------------------------------------------------- acciones del gerente diario
def validar_accion(a, ctx):
    """a: dict(accion, objetivo, valor, motivo). ctx: dict(pruebas=config['pruebas'], banco=titulos_banco, historial=[acciones previas
    con 'fecha'], hoy='AAAA-MM-DD', pausadas_por_gerente=set()). Devuelve (ok, motivo). Es la BARANDA: Gemini propone, esto decide."""
    from datetime import date
    G = cargar()["gerente_diario"]
    P = cargar()["produccion"]
    if not isinstance(a, dict):
        return False, "acción mal formada"
    tipo, obj, val = a.get("accion"), a.get("objetivo"), a.get("valor")
    if tipo not in G["acciones"]:
        return False, f"acción no permitida: {tipo}"
    if not isinstance(obj, str) or not obj:
        return False, "sin objetivo"
    hoy = date.fromisoformat(ctx["hoy"])
    for h in ctx.get("historial", []):
        if h.get("objetivo") == obj and h.get("estado") in ("aplicada", "revertida") \
                and (hoy - date.fromisoformat(h["fecha"])).days < G["enfriamiento_dias"]:
            return False, f"{obj} se tocó hace menos de {G['enfriamiento_dias']} días"
    hechas_hoy = sum(1 for h in ctx.get("historial", []) if h.get("fecha") == ctx["hoy"] and h.get("estado") == "aplicada")
    if hechas_hoy >= G["acciones_max_por_dia"]:
        return False, "ya se hicieron las acciones máximas del día"
    reg = G["acciones"][tipo]
    pruebas = ctx.get("pruebas", {})
    if tipo == "peso_plantilla":
        b = ctx.get("banco", {}).get(obj)
        if not b:
            return False, "plantilla desconocida"
        if b.get("n", 0) < reg["requiere_medidos"]:
            return False, f"plantilla con menos de {reg['requiere_medidos']} videos medidos"
        if not isinstance(val, (int, float)) or not (reg["min"] <= val <= reg["max"]):
            return False, f"peso fuera de rango [{reg['min']}, {reg['max']}]"
        return True, "ok"
    if obj in P["fijos"]:
        return False, f"{obj} es un formato fijo: el gerente no lo toca"
    if obj not in pruebas:
        return False, f"{obj} no es una prueba del config"
    if not pruebas[obj].get("listo"):
        return False, f"{obj} no está aprobado por el CEO (listo: false)"
    if tipo == "tope_semana":
        if not isinstance(val, int) or isinstance(val, bool) or not (reg["min"] <= val <= reg["max"]):
            return False, f"tope fuera de rango [{reg['min']}, {reg['max']}]"
        actual = pruebas[obj].get("max_semana", 7)
        if abs(val - actual) > reg["paso_max"]:
            return False, f"cambio de tope muy grande ({actual} → {val}, máx ±{reg['paso_max']})"
        if val == actual:
            return False, "no cambia nada"
        return True, "ok"
    if tipo == "pausar_prueba":
        m = ctx.get("medidas", {}).get(obj, {})
        if m.get("n", 0) < reg["min_medidos"]:
            return False, f"{obj} tiene menos de {reg['min_medidos']} videos medidos"
        if m.get("ratio", 1) >= reg["ratio_max"]:
            return False, f"{obj} rinde x{m.get('ratio'):.2f}: no está tan mal como para pausarla"
        activas = [k for k, v in pruebas.items() if v.get("listo") and k not in ctx.get("pausadas", set()) and k not in P["fijos"]]
        if len(activas) - 1 < 3:
            return False, "quedarían menos de 3 pruebas activas"
        return True, "ok"
    if tipo == "reactivar_prueba":
        if obj not in ctx.get("pausadas_por_gerente", set()):
            return False, f"{obj} no la pausó el gerente (solo puede deshacer lo suyo)"
        return True, "ok"
    return False, "acción sin regla"


# ---------------------------------------------------------------- specs del motor de formatos
def validar_spec(spec, hay_pieza=None):
    """spec: dict(id, nombre, base, piezas: {especial, ...}, perillas: {...}, titulos: [...]). hay_pieza(clave, tipo_pieza) -> bool
    para saber si existe el recorte. Devuelve la lista de problemas."""
    M = cargar()["motor_formatos"]
    P = cargar()["produccion"]
    p = []
    if not isinstance(spec, dict):
        return ["spec mal formada"]
    for k in ("id", "nombre", "base", "titulos"):
        if not spec.get(k):
            p.append(f"falta '{k}'")
    if spec.get("id") and not re.fullmatch(r"[a-z][a-z0-9_]{2,20}", spec["id"]):
        p.append("id inválido (minúsculas, 3-21 letras)")
    base = spec.get("base")
    if base not in M["bases"]:
        p.append(f"base desconocida: {base} (válidas: {', '.join(M['bases'])})")
        return p
    if spec.get("id") in P["retirados"] or base in P["retirados"]:
        p.append("usa un formato retirado")
    for k, v in (spec.get("perillas") or {}).items():
        rango = M["bases"][base]["perillas"].get(k)
        if rango is None:
            p.append(f"perilla no permitida en {base}: {k}")
        elif not isinstance(v, (int, float)) or not (rango[0] <= v <= rango[1]):
            p.append(f"{k}={v} fuera de rango {rango}")
    piezas = spec.get("piezas") or {}
    esp = piezas.get("especial")
    if esp and esp not in M["pieza_especial"]:
        p.append(f"pieza especial desconocida: {esp}")
    if esp == "celebridad":
        cel = piezas.get("celebridades") or list(P["celebridades"])
        malas = [c for c in cel if c not in P["celebridades"]]
        if malas:
            p.append(f"celebridades no aprobadas: {', '.join(malas)}")
        tipo_pieza = M["bases"][base]["piezas"]
        if hay_pieza and not any(hay_pieza(c, tipo_pieza) for c in cel if c in P["celebridades"]):
            p.append(f"no hay recortes ({tipo_pieza}) de ninguna celebridad todavía")
    for t in spec.get("titulos") or []:
        if not isinstance(t, str):
            p.append(f"título {t!r}: no es texto"); continue
        ej = t.format(n="Ronaldo", a="Messi", b="Mbappé", c="MrBeast", m="Yamal") if isinstance(t, str) else ""
        prob = validar_titulo(ej, ["Ronaldo", "Messi", "Mbappé", "MrBeast"], base)
        if not isinstance(t, str) or prob:
            p.append(f"título '{t}': {'; '.join(prob) or 'no es texto'}")
    return p


# ---------------------------------------------------------------- para Gemini
def para_gemini(*secciones):
    """Resumen en texto de las reglas que necesita Gemini para decidir (así razona con el MISMO libro que el código)."""
    R = cargar()
    out = []
    for s in secciones or ("canal", "titulos", "produccion"):
        v = R.get(s)
        if v is not None:
            out.append(f"## {s.upper()}\n{json.dumps(v, ensure_ascii=False, indent=0)}")
    out.append("## SEGURIDAD\n" + "\n".join("- " + x for x in R["seguridad"]))
    return "\n\n".join(out)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        print(validar_titulo(sys.argv[1], sys.argv[3:], sys.argv[2] if len(sys.argv) > 2 else None) or "pasa")
    else:
        print(para_gemini())
