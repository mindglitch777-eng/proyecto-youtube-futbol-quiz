#!/usr/bin/env python3
"""
ARQUITECTO AUTÓNOMO DE FORMATOS (13/12, pedido del CEO: "que sea autónomo y cree cosas espectaculares y virales").

Antes: Gemini proponía specs una vez por semana, a ciegas (leía títulos e ideas, nunca miraba un video) y todo esperaba el "sí" del
CEO. Las sesiones constructoras quedaban quietas y la cola de mecánicas nuevas no avanzaba.

Ahora, todos los días, con ojos (pipeline/ojos.py):
  1. REFERENCIAS: busca en las olas (datos/olas.json) los virales de la semana, dando prioridad a las familias donde canales CHICOS
     pasan el millón (eso prueba que el formato rompe solo, no por la fama del canal). Nunca repite una referencia ya trabajada.
  2. MIRA el viral entero y entiende su mecánica.
  3. DECIDE: si se puede armar con una mecánica que ya tiene render (cinta / cabezas / slot + piezas + perillas), escribe la spec.
     Si necesita una mecánica nueva, deja el pedido completo de construcción en la cola de tareas (datos/tareas_ia.json) para el
     constructor del sistema, con lo que vio en el viral. (Límite honesto: una mecánica nueva necesita código de render.)
  4. ITERA: renderiza una muestra, la compara con el viral (ojos.comparar) y corrige perillas y títulos hasta 3 vueltas.
  5. SALE SOLO si pasa la vara (puntaje ≥ 70, misma mecánica ≥ 6, sin defectos): entra al lugar de EXPLORACIÓN con una prueba de
     3 videos (si en 3 videos no supera la mediana del canal, la poda lo saca sola, regla del CEO del 10/12). Un solo formato
     automático a la vez. Si no pasa la vara, queda como "propuesta" y sigue el camino de siempre (muestra + sí del CEO).
  6. Avisa: deja el parte en reports/arquitecto/<fecha>.md (el workflow lo publica como Issue).

Interruptor: config.json → "arquitecto": {"autonomo": false} hace que nunca salga solo (todo queda como propuesta).

    python3 pipeline/arquitecto.py            # una corrida completa (necesita GEMINI_API_KEY y el entorno de render)
    python3 pipeline/arquitecto.py referencias
    python3 pipeline/arquitecto.py ya_corrio  # "si" si hoy (Argentina) ya corrió (el workflow tiene 3 horarios por si GitHub se saltea uno)
"""
import json
import os
import re
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import motor_formatos as MF  # noqa: E402
import ojos  # noqa: E402
import reglas  # noqa: E402
from comun import CONFIG, RAIZ, cargar, guardar  # noqa: E402

UMBRAL, UMBRAL_MECANICA, VUELTAS, REFS_POR_DIA = 70, 6, 3, 2
# 25/12 (análisis de por qué en 2 semanas no pasó ningún formato): la vara pedía "sin defectos" y Gemini SIEMPRE anota alguno
# (3 llegaron a 75/100 y quedaron como "no llegó a 70"). Ahora solo frenan los defectos GRAVES, y la nota mínima se calibra con
# lo que saca NUESTRO mejor video contra el mismo viral (nuestro HEAD FIT de 20 K sacaría 20-35: el juez castigaba lo que rinde).
UMBRAL_MINIMO, MARGEN_ANCLA = 55, 5
ART = timezone(timedelta(hours=-3))


def hoy_art():
    """El día de Argentina (los runners de GitHub están en UTC)."""
    return datetime.now(ART).date()


def ya_corrio(hoy=None):
    """15/12: GitHub se salteó la corrida programada del 14/12 y no había reintento. Ahora hay 3 horarios por día y el primero que
    corre de verdad marca el día; los otros terminan en segundos."""
    return estado().get("ultima_corrida") == (hoy or hoy_art()).isoformat()
PERILLAS_EXTRA = {"crudo": [True, False], "tam": (0.8, 1.2), "rapidez": [1, 2]}
FAMILIAS_NUESTRAS = {"wheel", "stop", "fit", "find", "quiz", "dress", "satisfying", "balance", "goat", "meme", "skills", "3d_ia",
                     "transformacion", "otros"}
# 25/12: las referencias salen solo de familias que se pueden hacer con código. Del 13 al 25/12 el peso "canales chicos que pasan
# el millón" elegía casi siempre meme / otros / skills (55, 26 y 27 contra 0-4 de stop, fit, find): sketches, partidos reales y
# 3D, que no se pueden copiar con recortes. Resultado: notas de 20-50 y "misma mecánica" 1-3. Esas familias siguen en la
# investigación diaria; el arquitecto ya no las usa de modelo.
FAMILIAS_CODIGO = {"wheel", "stop", "fit", "find", "quiz", "dress", "satisfying", "balance", "goat", "transformacion"}


def defectos_graves(c):
    """Los defectos que frenan: los que el juez marcó como graves. Sin esa lista (respuesta vieja), todos cuentan como antes."""
    c = c or {}
    return c.get("defectos_graves") if "defectos_graves" in c else c.get("defectos")


def umbral_efectivo(ancla=None):
    """Nota mínima: la de nuestro mejor video contra el mismo viral + 5, entre 55 y 70. Sin ancla, 70 como antes."""
    if not isinstance(ancla, (int, float)):
        return UMBRAL
    return max(UMBRAL_MINIMO, min(UMBRAL, int(ancla) + MARGEN_ANCLA))


def pasa_vara(c, ancla=None):
    c = c or {}
    return ((c.get("puntaje_nuestro") or 0) >= umbral_efectivo(ancla) and (c.get("misma_mecanica") or 0) >= UMBRAL_MECANICA
            and not defectos_graves(c))


def por_que_no(c, ancla=None):
    """Una frase con lo que le faltó (antes decía siempre "no llegó a la vara de 70", aunque tuviera 75)."""
    c = c or {}
    faltas = []
    if (c.get("puntaje_nuestro") or 0) < umbral_efectivo(ancla):
        faltas.append(f"nota {c.get('puntaje_nuestro')} < {umbral_efectivo(ancla)}")
    if (c.get("misma_mecanica") or 0) < UMBRAL_MECANICA:
        faltas.append(f"misma mecánica {c.get('misma_mecanica')}/10 < {UMBRAL_MECANICA}")
    if defectos_graves(c):
        faltas.append("defectos graves: " + "; ".join(str(x) for x in defectos_graves(c))[:160])
    return ", ".join(faltas)


def sin_sustitutos(o):
    """Gemini a veces devuelve emojis partidos (\\ud83d sueltos) y el guardado se caía con 'surrogates not allowed' (24/12)."""
    if isinstance(o, str):
        return o.encode("utf-16", "surrogatepass").decode("utf-16", "replace")
    if isinstance(o, list):
        return [sin_sustitutos(x) for x in o]
    if isinstance(o, dict):
        return {sin_sustitutos(k): sin_sustitutos(v) for k, v in o.items()}
    return o


def _autonomo():
    return (CONFIG.get("arquitecto") or {}).get("autonomo", True)


def estado():
    return cargar("arquitecto.json", {"trabajadas": [], "en_prueba": {}, "historial": []})


# ------------------------------------------------------------------ 1. referencias
def referencias(n=REFS_POR_DIA, olas=None, ya=None):
    olas = cargar("olas.json", {}) if olas is None else olas
    ya = set(estado()["trabajadas"]) if ya is None else set(ya)
    fam = (olas.get("7d") or {}).get("familias") or {}
    cand = []
    for nombre, f in fam.items():
        if nombre not in FAMILIAS_NUESTRAS or nombre not in FAMILIAS_CODIGO:
            continue
        peso = (f.get("canales_chicos_1M", 0) + 1) * (1.5 if (olas.get("estado") or {}).get(nombre, {}).get("estado") == "subiendo" else 1)
        for v in (f.get("top") or [])[:5]:
            if v.get("id") and v["id"] not in ya and (v.get("dur") or 60) <= 60:
                cand.append((peso * (v.get("vistas", 0) / max(1, v.get("subs") or 1)) ** 0.3, nombre, v))
    cand.sort(key=lambda t: -t[0])
    out, fams = [], set()
    for _, nombre, v in cand:                                      # variedad: una referencia por familia
        if nombre in fams:
            continue
        out.append(dict(familia=nombre, **v)); fams.add(nombre)
        if len(out) >= n:
            break
    return out


# ------------------------------------------------------------------ 3. decidir y escribir la spec
def _prompt_spec(ref, vista, lecciones, previa=None, diferencias=None):
    R = reglas.cargar()
    base = ("You are the format ARCHITECT of an automated football YouTube Shorts channel (6 videos/day, faceless, made by code). "
            "Goal: formats that go viral like the reference. You can ONLY build with mechanics that already have a renderer:\n" +
            json.dumps(R["motor_formatos"]["bases"]) + "\nExtra knobs every base supports: crudo (true = no labels, huge faces, hard cut), "
            "tam (0.8-1.2 size of faces/bodies), rapidez (1 or 2 = speed multiplier).\nSpecial pieces: " +
            json.dumps(R["motor_formatos"]["pieza_especial"]) + "; approved celebrities: " + json.dumps(R["produccion"]["celebridades"]) +
            "\nRules book:\n" + reglas.para_gemini("titulos", "produccion") +
            f"\n\nVIRAL REFERENCE ({ref.get('vistas', 0):,} views, channel {ref.get('subs', 0):,} subs, family {ref.get('familia')}): "
            f"\"{ref.get('titulo', '')}\"\nWhat our eyes saw in it: {json.dumps(vista, ensure_ascii=False)[:1800]}"
            "\nLessons from OUR best vs worst videos: " + json.dumps(lecciones, ensure_ascii=False)[:1500] +
            "\nExisting formats (do not repeat): " + json.dumps(list(MF.specs())))
    if previa:
        base += ("\n\nYour previous spec: " + json.dumps(previa, ensure_ascii=False) + "\nOur eyes compared its rendered sample with the "
                 "viral and found: " + json.dumps(diferencias, ensure_ascii=False)[:1800] + "\nRevise the spec to close those gaps.")
    return base + (
        "\n\nDecide. If the reference's game can be reproduced with one of the bases + pieces + knobs, answer "
        "{\"decision\": \"spec\", \"spec\": {\"id\": \"lowercase_id\", \"nombre\": \"ON-SCREEN NAME\", \"base\": \"cinta|cabezas|slot\", "
        "\"origen\": \"reference title and views\", \"piezas\": {\"especial\": \"celebridad|leyenda|superestrella\"} or {}, "
        "\"perillas\": {numbers inside the base ranges}, \"perillas_aprender\": {up to 2 knobs to A/B test, each a list of 2-3 values, "
        "e.g. \"tam\": [1.0, 1.15]}, \"arranque\": {\"crudo\": true|false, \"tam\": number, \"rapidez\": 1|2}, \"titulos\": [3-4 English "
        "templates with {n} {a} {b} {c}, modelled on the viral title], \"descripcion\": \"English\", \"fijado\": \"English pinned comment\"}}. "
        "If it needs a NEW mechanic that can be drawn 100% by code (our player face/body cut-outs, drawn shapes, synthesized sound), answer "
        "{\"decision\": \"nueva_mecanica\", \"nombre\": \"...\", \"como_es\": \"second by second what "
        "the viral shows\", \"que_hay_que_construir\": \"what the renderer must draw and animate\", \"por_que_pega\": \"...\"}. "
        "If the reference only works with real match footage, TV clips, compilations or filmed people (we never use those: copyright and "
        "reused-content risk), answer {\"decision\": \"descartar\", \"motivo\": \"...\"}.")


def validar_extra(spec):
    """Perillas que aprende y arranque: dentro de rangos (las de la base + crudo / tam / rapidez)."""
    rangos = reglas.cargar()["motor_formatos"]["bases"].get(spec.get("base"), {}).get("perillas", {})
    p = []
    def ok(k, v):
        if k in ("crudo",):
            return isinstance(v, bool)
        if k == "rapidez":
            return v in (1, 2)
        if k == "tam":
            return isinstance(v, (int, float)) and PERILLAS_EXTRA["tam"][0] <= v <= PERILLAS_EXTRA["tam"][1]
        r = rangos.get(k)
        return r is not None and isinstance(v, (int, float)) and not isinstance(v, bool) and r[0] <= v <= r[1]
    pa = spec.get("perillas_aprender") or {}
    if not isinstance(pa, dict) or len(pa) > 2:
        p.append("perillas_aprender: máximo 2")
    else:
        for k, vs in pa.items():
            if not isinstance(vs, list) or not 2 <= len(vs) <= 3 or not all(ok(k, v) for v in vs):
                p.append(f"perillas_aprender.{k} fuera de rango")
    for k, v in (spec.get("arranque") or {}).items():
        if not ok(k, v):
            p.append(f"arranque.{k}={v} fuera de rango")
    return p


def _guardar_spec(spec):
    (MF.DIR / f"{spec['id']}.json").write_text(json.dumps(sin_sustitutos(spec), ensure_ascii=False, indent=1) + "\n")


def quitar_perillas_ajenas(spec):
    """25/12: Gemini pedía t_encaje en HEAD FIT (cabezas no la tiene) y se perdía la vuelta entera (4 veces del 16 al 24/12).
    Ahora se quita la perilla que la base no tiene y se sigue. Devuelve las que se quitaron."""
    rangos = reglas.cargar()["motor_formatos"]["bases"].get(spec.get("base"), {}).get("perillas", {})
    if not rangos:
        return []
    quitadas = []
    for campo in ("perillas", "perillas_aprender"):
        d = spec.get(campo)
        if isinstance(d, dict):
            for k in [k for k in d if k not in rangos and k not in PERILLAS_EXTRA and k != "crudo"]:
                d.pop(k); quitadas.append(k)
    return quitadas


def _limpiar(spec):
    spec = {k: v for k, v in spec.items() if k in ("id", "nombre", "base", "origen", "piezas", "perillas", "perillas_aprender", "arranque",
                                                  "titulos", "descripcion", "fijado")}
    spec["id"] = re.sub(r"[^a-z0-9_]", "", str(spec.get("id", "")).lower())[:21]
    return spec


def pedir_mecanica(ref, r):
    """Mecánica nueva: queda el pedido de construcción en la cola de tareas del sistema (lo toma el constructor)."""
    t = cargar("tareas_ia.json", {"tareas": []})
    tid = f"arquitecto_{ref['id']}"
    if any(x.get("id") == tid for x in t.get("tareas", [])):
        return
    t.setdefault("tareas", []).append(dict(
        id=tid, prioridad=2, tipo="ARQUITECTO",
        que=(f"Mecánica nueva vista por el arquitecto en un viral de {ref.get('vistas', 0):,} vistas (familia {ref.get('familia')}): "
             f"{r.get('nombre', '')}. Cómo es: {r.get('como_es', '')[:600]} · Qué construir: {r.get('que_hay_que_construir', '')[:600]} · "
             f"Por qué pega: {r.get('por_que_pega', '')[:300]}. Construir el render como base nueva del motor de formatos "
             f"(reglas.json → motor_formatos.bases) para que el arquitecto pueda iterarla solo."),
        referencia=f"https://www.youtube.com/watch?v={ref['id']}"))
    guardar("tareas_ia.json", t)


# ------------------------------------------------------------------ 4-5. iterar con ojos y decidir si sale
def trabajar(ref, llamar=None, render=None, comparar=None, mirar=None, lecciones=None, ancla=None):
    """Una referencia de punta a punta. Las funciones se pueden inyectar (pruebas). Devuelve el registro de lo que pasó."""
    llamar = llamar or ojos._llamar_defecto()
    mirar = mirar or (lambda u: ojos.mirar(u, "This is a VIRAL reference. Also describe its game mechanic second by second in 'por_que'."))
    comparar = comparar or ojos.comparar
    render = render or (lambda sid, extra, i: MF.muestra(sid, semilla=i + 1, salida=str(RAIZ / "produccion" / "salida" / "arquitecto" /
                                                                                        f"{sid}_{i}.mp4"), extra=extra)[0])
    lecciones = ojos.ultimas_lecciones() if lecciones is None else lecciones
    reg = dict(fecha=date.today().isoformat(), referencia=ref.get("id"), familia=ref.get("familia"), vistas=ref.get("vistas"), vueltas=[])
    if not llamar:
        reg["resultado"] = "sin Gemini"; return reg
    url = f"https://www.youtube.com/watch?v={ref['id']}"
    vista = mirar(url) or {}
    nota_ancla = None
    try:                                                                # 25/12: cuánto saca nuestro mejor video contra este viral
        nota_ancla = (ancla or (lambda u: ojos.ancla(u, llamar=llamar)))(url)
    except Exception as e:
        print("arquitecto: sin ancla", e)
    if nota_ancla is not None:
        reg["ancla"] = nota_ancla; reg["vara"] = umbral_efectivo(nota_ancla)
    spec, difs, mejor = None, None, None
    for i in range(VUELTAS):
        r = llamar([{"text": _prompt_spec(ref, vista, lecciones, spec, difs)}])
        if not isinstance(r, dict):
            reg["resultado"] = "Gemini no respondió"; break
        if r.get("decision") == "descartar":
            reg["resultado"] = f"descartada (necesita video real, no se hace con código): {str(r.get('motivo', ''))[:160]}"; break
        if r.get("decision") == "nueva_mecanica":
            pedir_mecanica(ref, r)
            reg["resultado"] = f"mecánica nueva pedida al constructor: {r.get('nombre', '')}"; break
        nueva = _limpiar(r.get("spec") or {})
        if spec and spec.get("id"):
            nueva["id"] = spec["id"]                                # misma spec en todas las vueltas
        nueva.update(estado="borrador", propuesta_por="arquitecto", referencia=url)
        quitadas = quitar_perillas_ajenas(nueva)
        prob = MF.validar(nueva) + validar_extra(nueva)
        if prob:
            reg["vueltas"].append(dict(vuelta=i + 1, problemas=prob)); difs = [{"que": p} for p in prob]
            spec = nueva; continue
        if nueva["id"] in MF.specs() and MF.specs()[nueva["id"]].get("propuesta_por") != "arquitecto":
            nueva["id"] = (nueva["id"] + "_a")[:21]
        _guardar_spec(nueva); spec = nueva
        try:
            mp4 = render(nueva["id"], nueva.get("arranque") or {}, i)
        except Exception as e:
            reg["vueltas"].append(dict(vuelta=i + 1, render=f"falló: {str(e)[:200]}"))
            difs = [{"que": "the render failed", "arreglo": "use simpler pieces/knobs"}]; continue
        c = comparar(str(mp4), url) or {}
        reg["vueltas"].append(dict(vuelta=i + 1, puntaje=c.get("puntaje_nuestro"), viral=c.get("puntaje_viral"),
                                   mecanica=c.get("misma_mecanica"), defectos=c.get("defectos"), graves=defectos_graves(c),
                                   veredicto=c.get("veredicto"), **({"perillas_quitadas": quitadas} if quitadas else {})))
        difs = c.get("diferencias")
        if c and (mejor is None or (c.get("puntaje_nuestro") or 0) > (mejor[0].get("puntaje_nuestro") or 0)):
            mejor = (c, dict(nueva))
        if pasa_vara(c, nota_ancla):
            break
    if mejor:
        c, s = mejor
        pasa = pasa_vara(c, nota_ancla)
        s["puntaje_ojos"] = c.get("puntaje_nuestro")
        if pasa and _autonomo() and not estado()["en_prueba"]:
            s["estado"] = "aprobada_por_ojos"; _guardar_spec(s); poner_en_prueba(s["id"])
            reg["resultado"] = f"SALE SOLO: {s['nombre']} ({c.get('puntaje_nuestro')}/100), prueba de 3 videos"
        else:
            s["estado"] = "propuesta"; _guardar_spec(s)
            variante = {"cinta": "CONVEYOR", "cabezas": "HEAD FIT", "slot": "HEAD SLOT"}.get(s.get("base"))
            reg["resultado"] = (f"propuesta para el CEO: {s['nombre']}" + (f" (variante de {variante}, no formato nuevo)" if variante else "") +
                                f" ({c.get('puntaje_nuestro')}/100)" +
                                ("" if pasa else f", no pasó ({por_que_no(c, nota_ancla)})") +
                                (" · ya hay un formato automático en prueba" if pasa and estado()["en_prueba"] else ""))
        reg["spec"] = s["id"]
    elif spec and "resultado" not in reg:
        reg["resultado"] = "ninguna versión se pudo renderizar ni validar"
        p = MF.DIR / f"{spec['id']}.json"
        if spec.get("id") and p.exists() and json.loads(p.read_text()).get("estado") == "borrador":
            p.unlink()
    return reg


def poner_en_prueba(sid, hoy=None):
    hoy = hoy or date.today()
    e = estado()
    e["en_prueba"][sid] = dict(desde=hoy.isoformat(), estreno_hasta=(hoy + timedelta(days=4)).isoformat())
    guardar("arquitecto.json", e)


def pruebas_automaticas(hoy=None):
    """Lo que el planificador (e4_plan._con_ajustes) suma a las pruebas: los formatos que el arquitecto aprobó con ojos.
    Se sueltan solos a los 14 días (para entonces la poda ya decidió con la prueba de 3 videos)."""
    if not _autonomo():
        return {}
    hoy = (hoy or date.today()).isoformat()
    out, e, cambio = {}, estado(), False
    specs = MF.specs()
    for sid, x in list(e.get("en_prueba", {}).items()):
        if sid not in specs or (date.fromisoformat(x["desde"]) + timedelta(days=14)).isoformat() < hoy:
            e["en_prueba"].pop(sid); cambio = True; continue
        out[sid] = dict(listo=True, max_semana=3, prueba_videos=3, estreno_hasta=x["estreno_hasta"], auto_arquitecto=True,
                        nota=f"Formato creado y aprobado por el arquitecto con ojos el {x['desde']} (prueba de 3 videos).")
    if cambio:
        guardar("arquitecto.json", e)
    return out


def main(llamar=None):
    e = estado()
    try:
        ojos.lecciones_propias(llamar=llamar)
    except Exception as ex:
        print("lecciones propias fallaron:", ex)
    regs = []
    for ref in referencias():
        try:
            reg = trabajar(ref, llamar=llamar)
        except Exception as ex:
            reg = dict(fecha=date.today().isoformat(), referencia=ref.get("id"), resultado=f"error: {str(ex)[:200]}")
        reg = sin_sustitutos(reg)
        regs.append(reg)
        e = estado(); e["trabajadas"] = (e["trabajadas"] + [ref["id"]])[-400:]; e["historial"] = (e["historial"] + [reg])[-100:]
        guardar("arquitecto.json", e)
        print(json.dumps(reg, ensure_ascii=False))
    e = estado(); e["ultima_corrida"] = hoy_art().isoformat(); guardar("arquitecto.json", e)
    L = [f"# Arquitecto · {hoy_art().isoformat()}", ""]
    for r in regs:
        L.append(f"- **{r.get('familia', '')}** · viral https://www.youtube.com/watch?v={r.get('referencia')} "
                 f"({(r.get('vistas') or 0):,} vistas) → {r.get('resultado', '-')}")
        for v in r.get("vueltas", []):
            L.append(f"  - vuelta {v.get('vuelta')}: " + (f"{v.get('puntaje')}/100 (viral {v.get('viral')}), mecánica {v.get('mecanica')}/10, "
                                                         f"{v.get('veredicto') or ''}" if "puntaje" in v else json.dumps(v, ensure_ascii=False)))
    d = RAIZ / "reports" / "arquitecto"
    d.mkdir(parents=True, exist_ok=True)
    (d / f"{hoy_art().isoformat()}.md").write_text(sin_sustitutos("\n".join(L) + "\n"))
    return regs


if __name__ == "__main__":
    if (sys.argv[1] if len(sys.argv) > 1 else "") == "referencias":
        print(json.dumps(referencias(), ensure_ascii=False, indent=1))
    elif (sys.argv[1] if len(sys.argv) > 1 else "") == "ya_corrio":           # para el workflow: "si" corta las vueltas de reintento
        print("si" if ya_corrio() and not os.environ.get("FORZAR") else "no")
    else:
        if not os.environ.get("GEMINI_API_KEY"):
            print("arquitecto: sin GEMINI_API_KEY"); sys.exit(0)
        main()
