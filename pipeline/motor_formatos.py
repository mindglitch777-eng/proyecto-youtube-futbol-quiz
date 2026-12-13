#!/usr/bin/env python3
"""
MOTOR DE FORMATOS POR SPEC (09/12, sistema 4 de 4, pedido del CEO).

Un formato nuevo ya no necesita una sesión de Claude: es un archivo JSON (pipeline/formatos/<id>.json) que COMBINA piezas probadas:
  - base: una mecánica ganadora que ya tiene render (cinta = CONVEYOR, cabezas = HEAD FIT, slot = HEAD SLOT);
  - piezas: quién aparece (p. ej. "especial": "celebridad" mete a MrBeast / IShowSpeed / Khaby Lame entre los cracks);
  - perillas: duración, vueltas... SIEMPRE dentro de los rangos del libro de reglas;
  - titulos: plantillas copiadas de virales ({n} protagonista, {a} otro crack, {c} celebridad).

El motor valida la spec con reglas.validar_spec (si algo está fuera del libro, no se fabrica), arma el guion con la fábrica de la base
y le inyecta las piezas. La fábrica lo usa sola para cualquier tipo que tenga spec. Un formato con "estado": "propuesta" o con
"listo": false en el config NO sale al aire: primero va la muestra al CEO.

Gemini PROPONE specs nuevas (proponer): lee las ideas de la investigación, la cola del CEO y el banco de títulos, y escribe specs
que el motor valida. Las que no pasan las reglas se descartan solas.

    python3 pipeline/motor_formatos.py validar            # valida todas las specs
    python3 pipeline/motor_formatos.py guion celebridad   # muestra el guion y el título que saldrían
    python3 pipeline/motor_formatos.py muestra celebridad # renderiza 1 muestra (necesita el entorno de render)
    python3 pipeline/motor_formatos.py proponer           # Gemini propone hasta 2 specs nuevas
"""
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reglas  # noqa: E402

RAIZ = Path(__file__).resolve().parents[1]
DIR = Path(__file__).resolve().parent / "formatos"
PROD = RAIZ / "produccion"


def specs():
    out = {}
    for p in sorted(DIR.glob("*.json")):
        try:
            s = json.loads(p.read_text())
            out[s["id"]] = s
        except Exception as e:
            print("spec ilegible:", p.name, e, file=sys.stderr)
    return out


def hay_pieza(clave, tipo_pieza):
    if tipo_pieza == "torsos":
        return any((PROD / "assets" / "recortes" / "torsos").glob(f"{clave}_*.png"))
    if tipo_pieza == "caras":
        return any((PROD / "assets" / "fotos").glob(f"{clave}_*.jpg"))
    return False


def piezas_de(clave, tipo_pieza):
    if tipo_pieza == "torsos":
        return sorted(p.stem for p in (PROD / "assets" / "recortes" / "torsos").glob(f"{clave}_*.png"))
    return sorted(p.stem for p in (PROD / "assets" / "fotos").glob(f"{clave}_*.jpg"))


def _indice():
    try:
        return json.loads((PROD / "assets" / "recortes" / "indice.json").read_text())
    except Exception:
        return {}


def validar(spec):
    return reglas.validar_spec(spec, hay_pieza)


def _elegir_celebridad(spec, V, rng, tipo_pieza):
    cel = reglas.cargar()["produccion"]["celebridades"]
    pedidas = [c for c in (spec.get("piezas", {}).get("celebridades") or list(cel)) if c in cel and hay_pieza(c, tipo_pieza)]
    if not pedidas:
        raise ValueError("no hay recortes de ninguna celebridad")
    ult = V.contadores.setdefault(f"{spec['id']}_celeb", []) if V is not None else []
    c = min(pedidas, key=lambda k: (ult[-4:].count(k), rng.random()))       # rota: la menos usada últimamente
    ult.append(c); del ult[:-12]
    return c, cel[c]


def construir(spec, gid, rng, V, fecha, F):
    """Devuelve (guion, titulo, nombres, descripcion, fijado). F = módulo fabrica (para usar el guion de la base)."""
    problemas = validar(spec)
    if problemas:
        raise ValueError(f"spec {spec.get('id')} no pasa las reglas: {'; '.join(problemas)}")
    base = spec["base"]
    B = reglas.cargar()["motor_formatos"]["bases"][base]
    g = getattr(F, f"guion_{base}")(gid, rng, V, fecha)
    for k, v in (spec.get("perillas") or {}).items():
        g[k] = v
    nombres = [g.get("nombre")] + list(g.get("otros") or [])
    c_nombre = None
    if (spec.get("piezas") or {}).get("especial") == "celebridad":
        clave, c_nombre = _elegir_celebridad(spec, V, rng, B["piezas"])
        if base == "cinta":
            i = rng.randrange(len(g["torsos"]))
            g["torsos"][i] = rng.choice(piezas_de(clave, "torsos"))
            g["otros"][i] = c_nombre
            foto = _indice().get(g["torsos"][i], {}).get("foto")             # recorte hecho desde una foto libre: va su crédito
            if foto:
                g["creditos"] = [foto]
        else:
            i = rng.randrange(len(g["cabezas"]))
            g["cabezas"][i] = clave
            if "otros" in g:
                g["otros"][i] = c_nombre
        g["celebridad"] = clave
    otros = [x for x in (g.get("otros") or []) if x and x != c_nombre]
    a = rng.choice(otros) if otros else "Messi"
    vals = dict(n=g.get("nombre", ""), a=a, b=rng.choice([x for x in otros if x != a] or [a]), c=c_nombre or a)
    tpl = V.titulo(spec["id"], spec["titulos"], rng) if V is not None else rng.choice(spec["titulos"])
    titulo = tpl.format(**vals)
    nombres = [vals["n"], vals["c"], vals["a"]] if c_nombre else [vals["n"], vals["a"], vals["b"]]
    desc = (spec.get("descripcion") or "").format(**vals)
    fijado = (spec.get("fijado") or "").format(**vals)
    g["spec"] = spec["id"]
    return g, titulo, nombres, desc, fijado


# ---------------------------------------------------------------- muestra (render local)
def muestra(spec_id, semilla=1, salida=None, extra=None):
    sys.path.insert(0, str(PROD))
    import subprocess
    import fabrica as F
    from variedad import Variedad
    spec = specs()[spec_id]
    rng = random.Random(semilla)
    V = Variedad.cargar()
    gid = f"muestra_{spec_id}_{semilla}"
    g, titulo, nombres, desc, fijado = construir(spec, gid, rng, V, "2026-12-31", F)
    g.update(estilo="B", limpio=True, v2=True, texto_fijo="")
    g.update(extra or {})                                                       # 13/12: el arquitecto prueba perillas (crudo, tam, rapidez)
    ruta = PROD / "salida" / f"{gid}.json"
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(json.dumps(g, ensure_ascii=False, indent=1))
    import os
    env = dict(os.environ, GANCHO_LIMPIO="1", RITMO_V2="1", TEXTO_FIJO="", ESTILO_B="1")
    script = reglas.cargar()["motor_formatos"]["bases"][spec["base"]]["script"]
    r = subprocess.run([sys.executable, str(PROD / script), str(ruta)], capture_output=True, text=True, cwd=PROD, env=env)
    mp4 = PROD / "salida" / gid / "short.mp4"
    if r.returncode or not mp4.exists():
        raise RuntimeError(f"el render falló: {r.stderr[-600:]}")
    if salida:
        Path(salida).parent.mkdir(parents=True, exist_ok=True)
        mp4.replace(salida); mp4 = Path(salida)
        import shutil
        shutil.rmtree(PROD / "salida" / gid, ignore_errors=True); ruta.unlink(missing_ok=True)   # sin restos en produccion/salida
    print(f"muestra lista: {mp4}\n  título: {titulo}")
    return mp4, titulo


# ---------------------------------------------------------------- Gemini propone
def proponer(llamar=None, maximo=2):
    """Gemini propone specs nuevas combinando piezas probadas. Solo se guardan las que pasan las reglas. Devuelve las guardadas."""
    import os
    from comun import cargar
    if llamar is None:
        if not os.environ.get("GEMINI_API_KEY"):
            print("proponer: sin GEMINI_API_KEY"); return []
        from comun import gemini
        llamar = lambda partes: gemini(partes, json_out=True, intentos=2, timeout=240)  # noqa: E731
    actuales = specs()
    ideas = cargar("ideas.json", {})
    top_ideas = sorted(((v.get("puntaje", 0), k, v.get("nombre"), v.get("como")) for k, v in ideas.items() if isinstance(v, dict)),
                       reverse=True)[:12]
    banco = cargar("titulos_banco.json", {})
    mejores = sorted(((b.get("ratio", 0), t) for t, b in banco.items() if b.get("n", 0) >= 3), reverse=True)[:10]
    R = reglas.cargar()
    texto = ("You design NEW formats for a football YouTube Shorts channel by COMBINING proven pieces only (never invent a new mechanic). "
             "A format is a JSON spec. Allowed bases and knobs (ranges):\n" + json.dumps(R["motor_formatos"]["bases"]) +
             "\nSpecial pieces: " + json.dumps(R["motor_formatos"]["pieza_especial"]) + " · approved celebrities: " +
             json.dumps(R["produccion"]["celebridades"]) + "\nRules book:\n" + reglas.para_gemini("titulos", "produccion") +
             "\nExisting specs (do not repeat): " + json.dumps(list(actuales)) +
             "\nResearch ideas (score, id, name, how): " + json.dumps(top_ideas, ensure_ascii=False) +
             "\nBest measured title templates (ratio vs channel): " + json.dumps(mejores, ensure_ascii=False) +
             f"\n\nPropose up to {maximo} specs. Answer JSON: {{\"specs\": [{{\"id\": \"lowercase_id\", \"nombre\": \"ON-SCREEN NAME\", "
             "\"base\": \"cinta|cabezas|slot\", \"origen\": \"which viral/idea it copies and its views\", \"piezas\": {\"especial\": "
             "\"celebridad|leyenda|superestrella\"}, \"perillas\": {}, \"titulos\": [\"3-4 English templates with {n} {a} {b} {c}\"], "
             "\"descripcion\": \"English\", \"fijado\": \"English pinned comment\"}]}")
    r = llamar([{"text": texto}])
    nuevas = []
    lista = r.get("specs") if isinstance(r, dict) else None
    for s in (lista if isinstance(lista, list) else [])[:maximo]:
        if not isinstance(s, dict) or s.get("id") in actuales:
            continue
        s["estado"] = "propuesta"; s["propuesta_por"] = "gemini"
        prob = validar(s)
        if prob:
            print("spec descartada", s.get("id"), prob); continue
        (DIR / f"{s['id']}.json").write_text(json.dumps(s, ensure_ascii=False, indent=1) + "\n")
        nuevas.append(s["id"])
    print("specs nuevas:", nuevas or "ninguna")
    return nuevas


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "validar"
    if cmd == "validar":
        mal = 0
        for k, s in specs().items():
            p = validar(s)
            mal += bool(p)
            print(("OK   " if not p else "MAL  ") + k + ("" if not p else ": " + "; ".join(p)))
        sys.exit(1 if mal and "--estricto" in sys.argv else 0)
    elif cmd == "guion":
        sys.path.insert(0, str(PROD))
        import fabrica as F
        g, t, n, d, f = construir(specs()[sys.argv[2]], "prueba", random.Random(int(sys.argv[3]) if len(sys.argv) > 3 else 1), None, "2026-12-31", F)
        print(json.dumps(dict(titulo=t, nombres=n, desc=d, fijado=f, guion=g), ensure_ascii=False, indent=1))
    elif cmd == "muestra":
        muestra(sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1, sys.argv[4] if len(sys.argv) > 4 else None)
    elif cmd == "proponer":
        proponer()
