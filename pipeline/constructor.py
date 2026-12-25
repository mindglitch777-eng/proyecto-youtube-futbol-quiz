#!/usr/bin/env python3
"""
CONSTRUCTOR DE MECÁNICAS (15/12). Atiende la cola de tareas: toma los pedidos del arquitecto (tipo ARQUITECTO en datos/tareas_ia.json,
"mecánica nueva vista en un viral") y los convierte en un formato que la fábrica puede producir, con Gemini escribiendo el código.

Antes los pedidos quedaban en la cola sin que nadie los construyera (las sesiones constructoras estaban apagadas). Ahora, una vez por día:
  1. Toma UN pedido pendiente (el de más vistas). Si el viral necesita video real (compilaciones, jugadas de partidos, gente filmada),
     no se puede dibujar con código: lo descarta y lo marca hecho, con el motivo.
  2. Gemini mira el viral y escribe la mecánica como produccion/mecanicas/<base>.py usando SOLO el kit (caras, cuerpos, fondos revisados,
     pelota, sonido y música propios). Un revisor de código rechaza cualquier cosa fuera del kit (archivos, red, sistema).
  3. La dibuja: un video de prueba que tiene que durar 4-30 s y moverse de verdad; si falla, Gemini lo corrige (hasta 4 vueltas).
  4. La registra como base nueva del motor de formatos (reglas_canal.json) con su spec, y la compara con el viral (ojos.comparar).
  5. Si pasa la misma vara que el arquitecto (puntaje >= 70, misma mecánica >= 6, sin defectos) y el arquitecto es autónomo, entra en
     prueba de 3 videos igual que un formato del arquitecto (si no supera la mediana, la poda lo saca). Si no, queda como "propuesta"
     y sale la muestra para el CEO (muestra_formato.yml). Desde ahí el arquitecto puede iterarla sola como cualquier base.
  6. Parte en reports/constructor/<fecha>.md.

    python3 pipeline/constructor.py              # una corrida (necesita GEMINI_API_KEY y el entorno de render)
    python3 pipeline/constructor.py pendientes   # la cola de pedidos sin construir
"""
import ast
import json
import os
import re
import subprocess
import sys
from contextlib import contextmanager
from datetime import date
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import arquitecto as A  # noqa: E402
import motor_formatos as MF  # noqa: E402
import reglas  # noqa: E402
from comun import RAIZ, cargar, guardar  # noqa: E402

PROD = RAIZ / "produccion"
MEC = PROD / "mecanicas"
REPORTES = RAIZ / "reports" / "constructor"
VUELTAS, INTENTOS, MAX_LINEAS, TIMEOUT_RENDER = 4, 3, 600, 900
NECESITA_VIDEO = re.compile(r"compil|highlight|footage|broadcast|real match|real game|match clip|tv clip|metraje|jugadas? real|"
                            r"partido real|filmad|filmed|vlog|interview|entrevista|behind the scenes|live action", re.I)

# ------------------------------------------------------------------ revisor de código (lo que escribe Gemini corre en la fábrica)
IMPORTS_OK = {"math", "random", "colorsys", "functools", "itertools", "numpy", "PIL", "PIL.Image", "PIL.ImageDraw", "PIL.ImageFilter",
              "PIL.ImageOps", "PIL.ImageEnhance", "PIL.ImageChops", "kit"}
KIT_API = {"W", "H", "FPS", "estrellas", "cabeza", "cara_redonda", "cuerpos", "cuerpo_sin_cabeza", "torso", "fondo", "fondo_color",
           "pelota", "texto", "pegar", "suave", "grabar"}
NOMBRES_PROHIBIDOS = {"eval", "exec", "compile", "open", "__import__", "globals", "locals", "vars", "getattr", "setattr", "delattr",
                      "input", "breakpoint", "exit", "quit", "help", "memoryview", "type", "object", "super", "dir"}
ATRIBUTOS_PROHIBIDOS = {"save", "open", "load", "loads", "fromfile", "tofile", "loadtxt", "savetxt", "genfromtxt", "savez", "memmap",
                        "DataSource", "lib", "ctypeslib", "write", "write_text", "write_bytes", "read_text", "read_bytes", "unlink",
                        "system", "popen", "truetype", "frombuffer", "f_globals", "gi_frame", "tb_frame", "testing", "show"}
RUTA_SOSPECHOSA = re.compile(r"__|\.\./|^/|\.(py|git|env|json|sh|yml)\b|https?:", re.I)


def revisar_codigo(codigo):
    """Devuelve la lista de problemas (vacía = se puede correr). Mira el árbol del código, no lo ejecuta."""
    p = []
    if len(codigo.splitlines()) > MAX_LINEAS:
        p.append(f"más de {MAX_LINEAS} líneas")
    try:
        arbol = ast.parse(codigo)
    except SyntaxError as e:
        return [f"error de sintaxis en la línea {e.lineno}: {e.msg}"]
    alias_kit = set()
    for n in ast.walk(arbol):
        if isinstance(n, ast.Import):
            for a in n.names:
                if a.name not in IMPORTS_OK:
                    p.append(f"import no permitido: {a.name}")
                if a.name == "kit":
                    alias_kit.add(a.asname or "kit")
        elif isinstance(n, ast.ImportFrom):
            if n.level or n.module not in IMPORTS_OK:
                p.append(f"import no permitido: from {n.module}")
            for a in n.names:
                if a.name == "*":
                    p.append("import * no permitido")
                elif n.module == "kit" and a.name not in KIT_API:
                    p.append(f"el kit no tiene {a.name}")
        elif isinstance(n, ast.Name) and n.id in NOMBRES_PROHIBIDOS:
            p.append(f"no se puede usar {n.id}")
        elif isinstance(n, ast.Attribute):
            if n.attr.startswith("_"):
                p.append(f"atributo privado no permitido: .{n.attr}")
            elif n.attr in ATRIBUTOS_PROHIBIDOS:
                p.append(f"atributo no permitido: .{n.attr}")
        elif isinstance(n, (ast.Global, ast.Nonlocal)):
            p.append("global/nonlocal no permitido")
        elif isinstance(n, ast.Constant) and isinstance(n.value, str) and RUTA_SOSPECHOSA.search(n.value):
            p.append("texto con rutas o nombres internos no permitido")
    for n in ast.walk(arbol):
        if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id in alias_kit and n.attr not in KIT_API:
            p.append(f"el kit no tiene {n.attr}")
    nombres = {t.id for n in arbol.body if isinstance(n, ast.Assign) for t in n.targets if isinstance(t, ast.Name)}
    funciones = {n.name for n in arbol.body if isinstance(n, ast.FunctionDef)}
    for k in ("NOMBRE", "PERILLAS", "TITULOS"):
        if k not in nombres:
            p.append(f"falta {k}")
    for k in ("guion", "render"):
        if k not in funciones:
            p.append(f"falta la función {k}")
    return sorted(set(p))


def constantes(codigo):
    """NOMBRE, PERILLAS y TITULOS del módulo, leídos sin ejecutarlo."""
    out = {}
    for n in ast.parse(codigo).body:
        if isinstance(n, ast.Assign) and len(n.targets) == 1 and isinstance(n.targets[0], ast.Name) and n.targets[0].id in (
                "NOMBRE", "PERILLAS", "TITULOS"):
            try:
                out[n.targets[0].id] = ast.literal_eval(n.value)
            except ValueError:
                pass
    return out


# ------------------------------------------------------------------ cola
def estado():
    return cargar("constructor.json", {"intentos": {}, "historial": []})


def pendientes():
    """Pedidos del arquitecto sin construir, el de más vistas primero."""
    hechas = cargar("tareas_hechas.json", {}) or {}
    e = estado()
    out = []
    for t in (cargar("tareas_ia.json", {}) or {}).get("tareas", []):
        if t.get("tipo") == "ARQUITECTO" and t.get("id") not in hechas and e["intentos"].get(t.get("id"), 0) < INTENTOS:
            m = re.search(r"viral de ([\d,\.]+) vistas", t.get("que", ""))
            out.append((int(re.sub(r"\D", "", m.group(1)) or 0) if m else 0, t))
    return [t for _, t in sorted(out, key=lambda x: -x[0])]


def marcar_hecha(tid, resultado):
    h = cargar("tareas_hechas.json", {}) or {}
    h[tid] = date.today().isoformat()
    guardar("tareas_hechas.json", h)
    t = cargar("tareas_ia.json", {}) or {}
    if t.get("tareas"):
        t["tareas"] = [x for x in t["tareas"] if x.get("id") != tid]
        guardar("tareas_ia.json", t)


# ------------------------------------------------------------------ Gemini escribe
def _prompt(tarea, previo=None, problemas=None):
    kit = (MEC / "kit.py").read_text().split('"""')[1]
    ejemplo = (MEC / "_ejemplo.py").read_text()
    R = reglas.cargar()
    ya = sorted(set(R["motor_formatos"]["bases"]) | set(MF.specs()))
    t = ("You write the code of ONE new game mechanic for a football YouTube Shorts channel (vertical 1080x1920, 4-15 s, no voice). "
         "The channel's videos are drawn 100% by code with cut-out photos of real stars, shapes and synthesized sound.\n"
         f"REQUEST from our format scout, after watching a viral video (the reference is attached):\n{tarea.get('que', '')}\n\n"
         "FIRST decide: if the mechanic can only work with real footage (match clips, TV broadcasts, compilations, filmed people, "
         "vlogs), answer {\"decision\":\"descartar\",\"motivo\":\"...\"}. Otherwise rebuild the SAME game mechanic (same rules, same "
         "tension, same payoff) with our pieces and answer {\"decision\":\"construir\",\"id\":\"short_snake_case_id\",\"codigo\":\"...\"}.\n"
         "RULES for the code (a reviewer rejects anything else): a single Python module; imports only from: "
         + ", ".join(sorted(IMPORTS_OK)) + ". Everything visual and audio goes through the kit (import kit as K); no files, no network, "
         "no os/sys, no private attributes (._x), no eval/exec/getattr/open, no .save(). Max 600 lines. "
         "Faces of the stars must be clearly visible; the protagonist (guion's 'nombre') appears in the first frame. "
         "English on-screen text, short and huge. Titles: English, max 70 chars, {n}/{a}/{b} placeholders, emojis ok, no clickbait lies.\n"
         f"id must be new (not one of: {', '.join(ya)}), 3-16 lowercase letters/digits/_.\n\nKIT API:\n{kit}\n\nEXAMPLE MODULE:\n{ejemplo}")
    if previo:
        t += ("\n\nYOUR PREVIOUS VERSION:\n" + previo + "\n\nFIX THESE PROBLEMS (keep the same id):\n" +
              "\n".join(f"- {x}" for x in (problemas or [])))
    partes = [{"text": t}]
    if tarea.get("referencia"):
        partes.append({"file_data": {"file_uri": tarea["referencia"]}})
    return partes


# ------------------------------------------------------------------ dibujar y revisar el video
@contextmanager
def sin_secretos():
    """El código escrito por Gemini corre sin ninguna clave en el entorno."""
    guardadas = {k: os.environ.pop(k) for k in list(os.environ) if re.search(r"KEY|TOKEN|SECRET|PASSWORD|CREDENTIAL", k, re.I)}
    try:
        yield
    finally:
        os.environ.update(guardadas)


def render_prueba(base, carpeta):
    with sin_secretos():
        env = dict(os.environ, PYTHONPATH=str(PROD), GANCHO_LIMPIO="1", RITMO_V2="1")
        try:
            r = subprocess.run([sys.executable, str(PROD / "render_mecanica.py"), "--prueba", base, str(carpeta)], capture_output=True,
                               text=True, cwd=PROD, env=env, timeout=TIMEOUT_RENDER)
        except subprocess.TimeoutExpired:
            return None, f"el render tardó más de {TIMEOUT_RENDER // 60} minutos"
    mp4 = Path(carpeta) / "short.mp4"
    if r.returncode or not mp4.exists():
        return None, "el render falló: " + (r.stderr or r.stdout)[-1200:]
    return mp4, None


def revisar_video(mp4):
    """Problemas del video (vacío = ok): duración 4-30 s, que no sea negro ni quieto."""
    try:
        d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp4)],
                                 capture_output=True, text=True, timeout=60).stdout.strip())
    except (ValueError, subprocess.TimeoutExpired):
        return ["no se puede leer el video"]
    p = [] if 4 <= d <= 30 else [f"dura {d:.1f} s (tiene que durar 4-30 s)"]
    import numpy as np
    cuadros = []
    for t in (d * 0.1, d * 0.5, d * 0.9):
        raw = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(mp4), "-frames:v", "1", "-vf", "scale=108:192,format=gray",
                              "-f", "rawvideo", "-"], capture_output=True, timeout=60).stdout
        if len(raw) == 108 * 192:
            cuadros.append(np.frombuffer(raw, np.uint8).astype(np.float32))
    if len(cuadros) < 3:
        return p + ["no se pueden leer los cuadros"]
    if max(c.std() for c in cuadros) < 8:
        p.append("la imagen está vacía (un solo color)")
    if max(abs(cuadros[i] - cuadros[j]).mean() for i, j in ((0, 1), (1, 2), (0, 2))) < 2:
        p.append("la imagen no se mueve")
    return p


# ------------------------------------------------------------------ registrar como base del motor de formatos
def registrar_base(base, c, origen):
    R = reglas.cargar(recargar=True)
    R["motor_formatos"]["bases"][base] = dict(script="render_mecanica.py", perillas=c["PERILLAS"], piezas="ninguna", mecanica=True,
                                              origen=origen)
    reglas.RUTA.write_text(json.dumps(R, ensure_ascii=False, indent=1) + "\n")
    reglas.cargar(recargar=True)


def quitar_base(base):
    R = reglas.cargar(recargar=True)
    if R["motor_formatos"]["bases"].pop(base, None) is not None:
        reglas.RUTA.write_text(json.dumps(R, ensure_ascii=False, indent=1) + "\n")
    reglas.cargar(recargar=True)


def _spec(base, c, tarea):
    return dict(id=base, nombre=str(c.get("NOMBRE", base.upper()))[:30], base=base, titulos=list(c.get("TITULOS") or [])[:5],
                origen=f"constructor: {tarea['id']}", estado="borrador", propuesta_por="constructor", referencia=tarea.get("referencia"))


def _limpiar_intento(base):
    if base:
        (MEC / f"{base}.py").unlink(missing_ok=True)
        (MF.DIR / f"{base}.json").unlink(missing_ok=True)
        quitar_base(base)


# ------------------------------------------------------------------ un pedido de punta a punta
def construir(tarea, llamar=None, render=None, muestra=None, comparar=None, ancla=None):
    """Las funciones se pueden inyectar (pruebas). Devuelve el registro de lo que pasó."""
    if llamar is None:
        llamar = A.ojos._llamar_defecto()
    render = render or render_prueba
    comparar = comparar or A.ojos.comparar
    muestra = muestra or (lambda sid, i: _muestra(sid, i))
    reg = dict(fecha=date.today().isoformat(), tarea=tarea["id"], referencia=tarea.get("referencia"), vueltas=[])
    if NECESITA_VIDEO.search(tarea.get("que", "")):
        reg["resultado"] = "descartada: el viral necesita video real (no se dibuja con código)"
        return reg
    if not llamar:
        reg["resultado"] = "sin Gemini"; return reg
    codigo, problemas, base, mejor = None, None, None, None
    nota_ancla = None
    if tarea.get("referencia"):                                         # 25/12: vara calibrada con nuestro mejor video
        try:
            nota_ancla = (ancla or (lambda u: A.ojos.ancla(u, llamar=llamar)))(tarea["referencia"])
        except Exception as e:
            print("constructor: sin ancla", e)
    if nota_ancla is not None:
        reg["ancla"] = nota_ancla
    for i in range(VUELTAS):
        r = llamar(_prompt(tarea, codigo, problemas))
        if not isinstance(r, dict):
            reg["resultado"] = "Gemini no respondió"; break
        if r.get("decision") == "descartar":
            reg["resultado"] = f"descartada: {str(r.get('motivo', ''))[:200]}"; break
        nuevo = str(r.get("codigo") or "")
        if base is None:
            cand = re.sub(r"[^a-z0-9_]", "", str(r.get("id", "")).lower())[:16]
            ocupados = set(reglas.cargar()["motor_formatos"]["bases"]) | set(MF.specs()) | set(reglas.cargar()["produccion"]["retirados"])
            if not re.fullmatch(r"[a-z][a-z0-9_]{2,15}", cand) or cand in ocupados or (MEC / f"{cand}.py").exists():
                cand = f"mec_{tarea['id'][-8:].lower()}"
                cand = re.sub(r"[^a-z0-9_]", "", cand)
            base = cand
        vuelta = dict(vuelta=i + 1)
        reg["vueltas"].append(vuelta)
        codigo, problemas = nuevo, revisar_codigo(nuevo)
        c = constantes(nuevo) if not problemas else {}
        if not problemas:
            per = c.get("PERILLAS")
            if not isinstance(per, dict) or "dur" not in per or not all(
                    isinstance(v, list) and len(v) == 2 and all(isinstance(x, (int, float)) for x in v) for v in per.values()):
                problemas.append("PERILLAS tiene que ser {nombre: [mín, máx]} e incluir dur")
            elif not (4 <= per["dur"][0] <= per["dur"][1] <= 15):
                problemas.append("dur tiene que estar entre 4 y 15 s")
        if problemas:
            vuelta["codigo"] = problemas[:6]; continue
        (MEC / f"{base}.py").write_text(nuevo)
        mp4, error = render(base, PROD / "salida" / "constructor" / base)
        problemas = [error] if error else revisar_video(mp4)
        if problemas:
            vuelta["render"] = [x[:300] for x in problemas]; continue
        registrar_base(base, c, tarea["id"])
        spec = _spec(base, c, tarea)
        problemas = MF.validar(spec)
        if problemas:
            vuelta["spec"] = problemas[:6]; continue
        A._guardar_spec(spec)
        try:
            mp4 = muestra(base, i)                                      # el camino de la fábrica: spec -> guion_<base> -> render
        except Exception as e:
            problemas = [f"la fábrica no la pudo producir: {str(e)[-600:]}"]
            vuelta["fabrica"] = problemas; continue
        cmp = comparar(str(mp4), tarea.get("referencia")) if tarea.get("referencia") else {}
        cmp = cmp or {}
        vuelta.update(puntaje=cmp.get("puntaje_nuestro"), mecanica=cmp.get("misma_mecanica"), defectos=cmp.get("defectos"))
        if mejor is None or (cmp.get("puntaje_nuestro") or 0) >= (mejor[0].get("puntaje_nuestro") or 0):
            mejor = (cmp, dict(spec), nuevo)
        if _pasa(cmp, nota_ancla):
            break
        problemas = [f"{d.get('que', '')} -> {d.get('arreglo', '')}" for d in (cmp.get("diferencias") or []) if isinstance(d, dict)][:8] or [
            "make it closer to the reference mechanic and more exciting"]
    if mejor:
        cmp, s, cod = mejor
        (MEC / f"{base}.py").write_text(cod)                            # queda la mejor versión, no la última
        registrar_base(base, constantes(cod), tarea["id"])
        s["puntaje_ojos"] = cmp.get("puntaje_nuestro")
        if _pasa(cmp, nota_ancla) and A._autonomo() and not A.estado()["en_prueba"]:
            s["estado"] = "aprobada_por_ojos"; A._guardar_spec(s); A.poner_en_prueba(s["id"])
            reg["resultado"] = f"SALE SOLO: {s['nombre']} ({cmp.get('puntaje_nuestro')}/100), prueba de 3 videos"
        else:
            s["estado"] = "propuesta"; A._guardar_spec(s)
            reg["resultado"] = (f"propuesta para el CEO: {s['nombre']} ({cmp.get('puntaje_nuestro')}/100)" +
                                ("" if _pasa(cmp, nota_ancla) else f", no pasó ({A.por_que_no(cmp, nota_ancla)})") +
                                (" · ya hay un formato automático en prueba" if _pasa(cmp, nota_ancla) and A.estado()["en_prueba"] else ""))
        reg["spec"] = s["id"]
    else:
        _limpiar_intento(base)
        reg.setdefault("resultado", "ninguna versión se pudo dibujar: " + "; ".join(str(x)[:160] for x in (problemas or []))[:400])
    return reg


def _pasa(c, ancla=None):
    """25/12: la misma vara que el arquitecto (solo frenan defectos graves; nota calibrada con nuestro mejor video)."""
    return A.pasa_vara(c, ancla)


def _muestra(sid, i):
    with sin_secretos():
        return MF.muestra(sid, semilla=i + 1, salida=str(PROD / "salida" / "constructor" / f"{sid}_muestra_{i}.mp4"))[0]


# ------------------------------------------------------------------ corrida diaria
def main(llamar=None, **inyectar):
    cola = pendientes()
    hoy = A.hoy_art().isoformat()
    if not cola:
        print("constructor: la cola de pedidos del arquitecto está vacía"); return None
    tarea = cola[0]
    reg = construir(tarea, llamar=llamar, **inyectar)
    e = estado()
    e["intentos"][tarea["id"]] = e["intentos"].get(tarea["id"], 0) + 1
    terminado = reg.get("spec") or str(reg.get("resultado", "")).startswith("descartada")
    if terminado or e["intentos"][tarea["id"]] >= INTENTOS:
        marcar_hecha(tarea["id"], reg.get("resultado"))
        reg["cola"] = "hecha"
    e["historial"] = (e.get("historial", []) + [reg])[-60:]
    e["ultima_corrida"] = hoy
    guardar("constructor.json", e)
    parte = [f"# Constructor de mecánicas — {hoy}", "", f"Pedido: {tarea.get('que', '')[:400]}", f"Viral: {tarea.get('referencia', '-')}",
             "", f"**Resultado:** {reg.get('resultado')}", ""]
    for v in reg["vueltas"]:
        parte.append(f"- vuelta {v['vuelta']}: " + "; ".join(f"{k}={v[k]}" for k in v if k != "vuelta"))
    parte += ["", f"Quedan en la cola: {len(pendientes())}"]
    out = REPORTES / f"{hoy}.md"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n".join(parte) + "\n")
    print("\n".join(parte))
    return reg


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "pendientes":
        for t in pendientes():
            print(t["id"], "·", t.get("que", "")[:140])
    else:
        main()
