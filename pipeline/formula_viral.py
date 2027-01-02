#!/usr/bin/env python3
"""
FÓRMULA VIRAL CON DATOS REALES (2/1/2027, pedido del CEO: "recopilá toda la información disponible... encontrá los outliers,
de qué forma interactúan, qué hacen, y armá la fórmula viral"). Solo lee; no publica ni cambia nada de la fábrica.

Partes (cada una falla "abierta": si una no anda, las otras siguen):
  A. propio   — YouTube Analytics (permiso del canal): TODOS los videos con vistas, vistas interesadas (= se quedaron a mirar),
                duración media, % visto, likes, comentarios, compartidos, subs; curvas de retención de los 12 que más se quedan
                y los 12 que menos (mín. 3.000 vistas), para ver en qué segundo se va la gente.
  B. nicho    — YouTube Data API: likes, comentarios y hasta 100 comentarios (relevancia) de cada outlier del nicho
                (formula_viral/ids_stats.txt, salidos de fuera_de_serie.json). Sirve para ver CÓMO interactúa la gente.
  C. anatomia — Gemini mira cada outlier entero (formula_viral/ids_virales.txt) y 7 nuestros (ids_propios.txt) y devuelve la
                anatomía de retención: qué hay en el cuadro 1, en qué segundo se entiende, qué promesa deja abierta, ritmo,
                pico, pausa/decisión, loop, por qué no deslizan y por qué lo comparten.

    python3 pipeline/formula_viral.py [propio] [nicho] [anatomia]     → pipeline/datos/formula_viral.json
"""
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import requests  # noqa: E402

import ojos  # noqa: E402
from comun import token_canal, yt  # noqa: E402

AQUI = Path(__file__).resolve().parent
SALIDA = AQUI / "datos" / "formula_viral.json"
API = "https://youtubeanalytics.googleapis.com/v2/reports"


def ids(nombre):
    return [x.strip() for x in (AQUI / "formula_viral" / nombre).read_text().split() if x.strip()]


def guardar(out):
    SALIDA.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")


# ------------------------------------------------------------------ A. propio
def reporte(tok, **p):
    p = {"ids": "channel==MINE", "startDate": "2026-10-20", "endDate": datetime.now(timezone.utc).date().isoformat(), **p}
    r = requests.get(API, params=p, headers={"Authorization": f"Bearer {tok}"}, timeout=60)
    if r.status_code != 200:
        raise RuntimeError(f"{r.status_code} {r.text[:300]}")
    j = r.json(); cols = [c["name"] for c in j.get("columnHeaders", [])]
    return [dict(zip(cols, f)) for f in j.get("rows", [])]


def propio():
    tok = token_canal()
    if not tok:
        return {"error": "sin permiso del canal"}
    pub = json.loads((AQUI / "datos" / "publicados.json").read_text())
    todos = list(dict.fromkeys(p["video_id"] for p in pub if p.get("video_id")))
    videos = []
    for i in range(0, len(todos), 150):                                   # el reporte por video acepta un filtro con lista de ids
        videos += reporte(tok, dimensions="video", filters="video==" + ",".join(todos[i:i + 150]), maxResults=200,
                          metrics="views,engagedViews,averageViewDuration,averageViewPercentage,likes,comments,shares,subscribersGained")
    print("propio: videos", len(videos), flush=True)
    con = [v for v in videos if v["views"] >= 3000]
    for v in con:
        v["se_quedan"] = round(v["engagedViews"] / v["views"], 3)
    con.sort(key=lambda v: -v["se_quedan"])
    curvas = {}
    for v in con[:12] + con[-12:]:
        try:
            f = reporte(tok, dimensions="elapsedVideoTimeRatio", filters=f"video=={v['video']}",
                        metrics="audienceWatchRatio,relativeRetentionPerformance")
            curvas[v["video"]] = [[round(x["elapsedVideoTimeRatio"], 2), round(x["audienceWatchRatio"], 3),
                                   round(x.get("relativeRetentionPerformance", 0), 3)] for x in f]
        except RuntimeError as e:
            print("sin curva", v["video"], e, flush=True)
    return {"videos": videos, "curvas": curvas}


# ------------------------------------------------------------------ B. nicho
def nicho():
    lista = ids("ids_stats.txt")
    out = {}
    for i in range(0, len(lista), 50):
        r = yt("videos", part="statistics,contentDetails,snippet", id=",".join(lista[i:i + 50]))
        for it in r.get("items", []):
            s = it.get("statistics", {})
            out[it["id"]] = dict(titulo=it["snippet"]["title"], canal=it["snippet"]["channelTitle"],
                                 publicado=it["snippet"]["publishedAt"], duracion=it["contentDetails"]["duration"],
                                 vistas=int(s.get("viewCount", 0)), likes=int(s.get("likeCount", 0)),
                                 comentarios=int(s.get("commentCount", 0)), comentarios_texto=[])
    for vid in out:
        try:
            r = yt("commentThreads", part="snippet", videoId=vid, maxResults=100, order="relevance", textFormat="plainText")
            out[vid]["comentarios_texto"] = [[c["snippet"]["topLevelComment"]["snippet"]["textDisplay"][:220],
                                              c["snippet"]["topLevelComment"]["snippet"].get("likeCount", 0)]
                                             for c in r.get("items", [])]
        except Exception as e:
            print("sin comentarios", vid, str(e)[:120], flush=True)
    print("nicho:", len(out), "videos", flush=True)
    return out


# ------------------------------------------------------------------ C. anatomia
ANATOMIA = """You are a YouTube Shorts retention analyst. Watch this WHOLE vertical Short with sound, as a viewer scrolling the Shorts feed
would, and explain precisely why people STAY instead of swiping away, and why they rewatch, like, comment or share. Be concrete
(seconds, sizes, counts). Answer JSON with exactly these keys (Spanish text, numbers as numbers):
- duracion_s
- cuadro_1: exactly what is on screen in the very first frame (every element, how big, where, any text verbatim).
- se_entiende_en_s: seconds until a brand-new viewer understands what is going on or what to watch for, without reading.
- promesa: the open question or curiosity planted in the first second that is only answered later (what the viewer waits for).
- cuando_se_responde_s: when that promise pays off.
- primer_cambio_s: when the first big visual change happens.
- cambios_por_segundo: average number of distinct visual changes per second.
- linea_de_tiempo: list of {"t": "a-b", "que_pasa": "...", "tension": 0-10} covering the whole video second by second.
- interaccion: what the viewer is asked or tempted to do (pause, choose, guess, comment, nothing) and at what second.
- pico: the strongest moment (second + what happens).
- final_y_loop: how it ends and whether the last frame flows into the first one (seamless loop yes/no and how).
- audio: music (style, bpm, is it a trending sound?), every sound effect and when, voice lines verbatim.
- texto_en_pantalla: every text verbatim, size (% of screen width) and when it is shown.
- caras: how many recognisable famous people, what share of the screen they cover, are they real photos, AI, cartoon or cut-outs.
- emocion: the main emotion it triggers (laugh, surprise, satisfaction, competition, nostalgia...).
- por_que_no_deslizan: 3 concrete reasons viewers keep watching.
- por_que_lo_repiten: why people watch it twice or more.
- por_que_comentan_o_comparten: what makes people comment, tag a friend or share.
- riesgo_deslizar: 0-10 (10 = most viewers swipe in the first 2 s).
- calidad_visual: 0-10 and what makes it look polished or cheap.
- receta: 5 numbered rules to reproduce THIS retention mechanic in an animated football Short made only with code (photo cut-outs,
  shapes, text, synthesized sound; no real footage, no AI video)."""


def anatomia(previo=None):
    llamar = ojos._llamar_defecto()
    if not llamar:
        return {"error": "falta GEMINI_API_KEY"}
    out = {k: v for k, v in (previo or {}).items() if isinstance(v, dict) and "error" not in v}   # solo rehace los que fallaron
    for grupo, nombre in (("viral", "ids_virales.txt"), ("propio", "ids_propios.txt")):
        for vid in ids(nombre):
            if vid in out:
                continue
            try:
                r = llamar([ojos.parte(vid), {"text": ANATOMIA}])
            except Exception as e:
                r = {"error": str(e)[:200]}
            out[vid] = dict(grupo=grupo, **(r if isinstance(r, dict) else {"error": "sin respuesta"}))
            print("anatomia", grupo, vid, "ok" if "error" not in out[vid] else "error", flush=True)
            time.sleep(4)
    return out


if __name__ == "__main__":
    partes = sys.argv[1:] or ["propio", "nicho", "anatomia"]
    out = json.loads(SALIDA.read_text()) if SALIDA.exists() else {}
    for p in partes:
        try:
            out[p] = globals()[p](out.get(p)) if p == "anatomia" else globals()[p]()
        except Exception as e:
            out[p] = {"error": f"{type(e).__name__}: {str(e)[:300]}"}
            print("falló", p, e, flush=True)
        out["fecha"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        guardar(out)
