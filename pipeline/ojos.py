#!/usr/bin/env python3
"""
OJOS DE LA FÁBRICA (13/12, pedido del CEO: "agregarle ojos").

Hasta hoy la fábrica miraba 3-5 CUADROS sueltos de sus videos (control de calidad) y solo la investigación miraba virales enteros.
Ninguna parte miraba el VIDEO COMPLETO propio contra el viral que copia, ni comparaba lo que tienen nuestros videos que pegan contra
los que no. Este módulo le da ojos: Gemini mira el video entero (con sonido y movimiento), lo puntúa con la lógica de los virales de
Shorts y devuelve arreglos concretos.

  mirar(fuente)              → puntaje de un video (archivo local o link de YouTube) con la rúbrica viral.
  comparar(nuestro, viral)   → los dos juntos: qué le falta al nuestro para jugar en la liga del viral, en arreglos concretos.
  lecciones_propias()        → mira nuestros 2 mejores y 2 peores de los últimos días y anota qué los diferencia
                               (datos/ojos.json). El arquitecto y el gerente leen esas lecciones.

Todo falla "abierto": si Gemini no responde, devuelve None y nadie se frena por eso.

    python3 pipeline/ojos.py mirar <archivo.mp4 | id de YouTube>
    python3 pipeline/ojos.py comparar <nuestro> <viral>
    python3 pipeline/ojos.py lecciones
"""
import json
import os
import sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comun import cargar, guardar  # noqa: E402

RUBRICA = """Score this vertical football Short with the logic of viral Shorts (answer in English, numbers only where asked):
- gancho (0-10): in the FIRST SECOND, without reading anything, does a viewer instantly get what to do / what will happen?
- movimiento (0-10): is something big moving on screen at every moment (no dead frames)?
- caras_pct (0-100): share of the screen covered by recognisable player faces / bodies.
- texto_pct (0-100): share of the screen covered by text, labels, frames or counters.
- velocidad (0-10): pace (10 = as fast as the fastest viral of this kind).
- tension (0-10): is there a clear "will it stop/fit/win right now?" moment that makes people wait?
- loop (0-10): does the end flow back into the start so people watch twice?
- swipe (0-10): risk that a viewer swipes away in the first 2 seconds (10 = almost sure).
- defectos: list of visible technical defects (cut text, broken image, empty screen, frozen frames, watermark). [] if none.
- puntaje (0-100): overall chance this gets 100K+ views as a Short today.
- por_que: one sentence.
- arreglos: up to 4 concrete changes, each {"que": "...", "perilla": one of ["tam","rapidez","crudo","dur","vueltas","titulo","ninguna"], "valor": "..."}.
Answer JSON with exactly these keys."""


def _llamar_defecto():
    if not os.environ.get("GEMINI_API_KEY"):
        return None
    from comun import gemini
    return lambda partes: gemini(partes, json_out=True, intentos=2, timeout=300)  # noqa: E731


def parte(fuente):
    """Archivo local → se sube a Gemini; id o link de YouTube → Gemini lo mira directo."""
    f = str(fuente)
    if Path(f).exists():
        from comun import gemini_subir
        uri = gemini_subir(f)
        return {"file_data": {"mime_type": "video/mp4", "file_uri": uri}} if uri else None
    if not f.startswith("http"):
        f = f"https://www.youtube.com/watch?v={f}"
    return {"file_data": {"file_uri": f}}


def mirar(fuente, contexto="", llamar=None):
    llamar = llamar or _llamar_defecto()
    if not llamar:
        return None
    p = parte(fuente)
    if not p:
        return None
    try:
        r = llamar([p, {"text": (contexto + "\n\n" if contexto else "") + RUBRICA}])
    except Exception as e:
        print("ojos: no pude mirar", fuente, e, file=sys.stderr); return None
    return r if isinstance(r, dict) and "puntaje" in r else None


def comparar(nuestro, viral, contexto="", llamar=None):
    """Video 1 = nuestro, video 2 = el viral de referencia. Devuelve dict(puntaje_nuestro, puntaje_viral, misma_mecanica,
    diferencias=[{que, arreglo, perilla, valor}], veredicto)."""
    llamar = llamar or _llamar_defecto()
    if not llamar:
        return None
    a, b = parte(nuestro), parte(viral)
    if not a or not b:
        return None
    texto = ((contexto + "\n\n") if contexto else "") + (
        "Video 1 is OUR football Short. Video 2 is a VIRAL reference with millions of views. Compare them like a ruthless Shorts "
        "editor. Answer JSON: {\"puntaje_nuestro\": 0-100, \"puntaje_viral\": 0-100, \"misma_mecanica\": 0-10 (does ours play the same "
        "game as the viral?), \"diferencias\": [up to 5 {\"que\": \"what the viral does that ours does not\", \"arreglo\": \"concrete change\", "
        "\"perilla\": one of [\"tam\",\"rapidez\",\"crudo\",\"dur\",\"vueltas\",\"titulo\",\"nueva_mecanica\",\"ninguna\"], \"valor\": \"...\"}], "
        "\"defectos\": [visible defects in video 1], \"defectos_graves\": [ONLY the defects in video 1 that look broken or make a viewer "
        "swipe at once: broken or missing text glyphs, cut-off or wrong faces, black or frozen frames, a title that promises something "
        "not shown; empty list if none], \"veredicto\": \"one sentence\"}")
    try:
        r = llamar([a, b, {"text": texto}])
    except Exception as e:
        print("ojos: no pude comparar", e, file=sys.stderr); return None
    return r if isinstance(r, dict) and "puntaje_nuestro" in r else None


def ancla(viral, llamar=None):
    """25/12: cuánto saca NUESTRO mejor video reciente (a 48 h) contra el mismo viral. Sirve de vara: un formato nuevo tiene que
    salir al menos como lo que ya nos funciona, no como un viral de otro tipo. Se guarda en datos/ojos.json (una vez por viral)."""
    viral_id = str(viral).rsplit("=", 1)[-1]
    memo = cargar("ojos.json", {})
    hechas = memo.get("anclas", {})
    if viral_id in hechas:
        return hechas[viral_id].get("puntaje")
    desde = (date.today() - timedelta(days=14)).isoformat()
    rend = [v for v in cargar("rendimiento.json", {}).get("videos", []) if v.get("vistas_48h") is not None
            and v.get("horas", 0) >= 48 and v.get("publicado", "") >= desde]
    if not rend:
        return None
    mejor = max(rend, key=lambda v: v["vistas_48h"])
    c = comparar(mejor["id"], viral, llamar=llamar)
    if not c:
        return None
    hechas[viral_id] = dict(puntaje=c.get("puntaje_nuestro"), video=mejor["id"], vistas_48h=mejor["vistas_48h"],
                            fecha=date.today().isoformat())
    memo["anclas"] = dict(list(hechas.items())[-60:])
    guardar("ojos.json", memo)
    return c.get("puntaje_nuestro")


def lecciones_propias(dias=4, llamar=None):
    """Mira nuestros 2 mejores y 2 peores (a 48 h) de los últimos días y anota qué los separa. Guarda datos/ojos.json."""
    llamar = llamar or _llamar_defecto()
    rend = {v["id"]: v for v in cargar("rendimiento.json", {}).get("videos", [])}
    desde = (date.today() - timedelta(days=dias + 2)).isoformat()
    xs = [(rend[p["video_id"]]["vistas_48h"], p) for p in cargar("publicados.json", [])
          if p.get("video_id") in rend and rend[p["video_id"]].get("vistas_48h") is not None and p.get("fecha", "") >= desde]
    xs.sort(key=lambda t: t[0])
    if len(xs) < 4 or not llamar:
        return None
    peores, mejores = xs[:2], xs[-2:]
    partes = [parte(p["video_id"]) for _, p in mejores + peores]
    texto = ("Videos 1-2 are our BEST football Shorts of the last days (" + ", ".join(f"{v:,} views" for v, _ in mejores) +
             "); videos 3-4 our WORST (" + ", ".join(f"{v:,} views" for v, _ in peores) + "). Same channel, same audience. "
             "What visible differences explain it? Answer JSON: {\"diferencias\": [up to 5 {\"que\": \"...\", \"en_los_buenos\": \"...\", "
             "\"en_los_malos\": \"...\", \"perilla\": one of [\"tam\",\"rapidez\",\"crudo\",\"dur\",\"vueltas\",\"titulo\",\"jugadores\",\"hora\",\"ninguna\"]}], "
             "\"regla\": \"one rule the factory should follow from now on\"}")
    try:
        r = llamar(partes + [{"text": texto}])
    except Exception as e:
        print("ojos: lecciones fallaron", e, file=sys.stderr); return None
    if not isinstance(r, dict):
        return None
    hist = cargar("ojos.json", {"lecciones": []})
    hist["lecciones"] = (hist.get("lecciones") or [])[-29:] + [dict(fecha=date.today().isoformat(),
                                                                     mejores=[(p["id"], v) for v, p in mejores],
                                                                     peores=[(p["id"], v) for v, p in peores], **r)]
    guardar("ojos.json", hist)
    return r


def ultimas_lecciones(n=5):
    return [dict(fecha=x.get("fecha"), regla=x.get("regla"), diferencias=(x.get("diferencias") or [])[:3])
            for x in (cargar("ojos.json", {}).get("lecciones") or [])[-n:]]


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "lecciones"
    if cmd == "mirar":
        print(json.dumps(mirar(sys.argv[2]), ensure_ascii=False, indent=1))
    elif cmd == "comparar":
        print(json.dumps(comparar(sys.argv[2], sys.argv[3]), ensure_ascii=False, indent=1))
    elif cmd == "lecciones":
        print(json.dumps(lecciones_propias(), ensure_ascii=False, indent=1))
