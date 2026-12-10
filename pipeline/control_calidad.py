#!/usr/bin/env python3
"""
CONTROL DE CALIDAD ANTES DE SUBIR (09/12, sistema 2 de 4, pedido del CEO). Corre en la fábrica, video por video, dentro del control de
e5_produccion.py: lo que falla se vuelve a fabricar con otra combinación (hasta 2 veces) y nunca llega a YouTube roto.

Tres capas, de la más barata a la más cara:
 1. MEDIDAS (ffprobe + 3 cuadros, sin IA): duración, 1080x1920, cuadros/s, audio, primer cuadro negro, video congelado, peso.
 2. TÍTULO (reglas.py, sin IA): largo, plantillas prohibidas (V2 genéricos, IMPOSSIBLE), nombra a un jugador del video, cortado.
 3. VISTA (Gemini mira 3 cuadros con la lista del libro de reglas): pantalla vacía, imagen rota, texto cortado, marca de agua,
    recorte feo, nada inapropiado, coincide con el título. Solo rechaza con confianza >= 0,75 y en las categorías del libro
    (control_calidad.rechazan); el resto queda anotado como aviso. Si Gemini no contesta, el video NO se frena por eso.

Cada revisión queda en pipeline/datos/control_calidad.json (últimas 400) para ver qué rechaza y si se equivoca.
    python3 pipeline/control_calidad.py produccion/semana_2026-12-11/<id>.mp4 "título" cinta Ronaldo Messi
"""
import base64
import io
import json
import os
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reglas  # noqa: E402

DATOS = Path(__file__).resolve().parent / "datos"
LOG = DATOS / "control_calidad.json"
_USADOS = {"gemini": 0}


# ---------------------------------------------------------------- capa 1: medidas
def medir(ruta):
    """dict(dur, ancho, alto, fps, audio, kb, luz0, diferencia, cuadros=[jpg bytes]) o None si no se puede leer."""
    ruta = Path(ruta)
    if not ruta.exists():
        return None
    try:
        r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_type,width,height,r_frame_rate:format=duration",
                            "-of", "json", str(ruta)], capture_output=True, text=True, timeout=60)
        d = json.loads(r.stdout or "{}")
    except Exception:
        return None
    vs = [s for s in d.get("streams", []) if s.get("codec_type") == "video"]
    if not vs:
        return None
    num, _, den = (vs[0].get("r_frame_rate") or "0/1").partition("/")
    info = dict(dur=float(d.get("format", {}).get("duration") or 0), ancho=vs[0].get("width"), alto=vs[0].get("height"),
                fps=round(float(num) / float(den or 1), 2) if num else 0,
                audio=any(s.get("codec_type") == "audio" for s in d.get("streams", [])), kb=ruta.stat().st_size // 1024)
    info["cuadros"], lums, arrs = [], [], []
    try:
        import numpy as np
        from PIL import Image
        for f in (0.0, 0.23, 0.47, 0.71, 0.9):   # 10/12: 5 cuadros en tiempos que no caen en la misma fase del loop
            t = max(0.0, info["dur"] * f - (0 if f == 0 else 0.05))
            with tempfile.NamedTemporaryFile(suffix=".jpg") as tmp:
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(ruta), "-frames:v", "1", "-vf", "scale=540:960",
                                "-q:v", "4", tmp.name], capture_output=True, timeout=60)
                b = Path(tmp.name).read_bytes()
            if not b:
                continue
            im = Image.open(io.BytesIO(b)).convert("L")
            a = np.asarray(im, dtype=np.float32)
            lums.append(float(a.mean())); arrs.append(a); info["cuadros"].append(b)
        info["luz0"] = round(lums[0], 1) if lums else None
        info["diferencia"] = (round(max(float(np.abs(arrs[i] - arrs[j]).mean()) for i in range(len(arrs)) for j in range(i + 1, len(arrs))), 2)
                              if len(arrs) >= 2 else None)
    except Exception as e:
        print("control de calidad: no pude sacar cuadros:", e, file=sys.stderr)
    return info


# ---------------------------------------------------------------- capa 3: vista (Gemini)
def preguntar_gemini(cuadros, titulo, tipo, nombres, llamar=None):
    """Devuelve dict(aprobado, confianza, problemas=[{categoria, detalle}]) o None si Gemini no está o no contesta bien.
    `llamar` permite simular a Gemini en las pruebas."""
    R = reglas.cargar()["control_calidad"]
    if llamar is None:
        if not os.environ.get("GEMINI_API_KEY") or _USADOS["gemini"] >= R["gemini_max_por_corrida"]:
            return None
        from comun import gemini
        llamar = lambda partes: gemini(partes, json_out=True, intentos=1, timeout=120)  # noqa: E731
    _USADOS["gemini"] += 1
    texto = ("You are the quality inspector of a football YouTube Shorts channel (pause/stop challenges with superstar footballers). "
             "These are 3 frames (start, middle, end) of a vertical video that is about to be uploaded.\n"
             f"Title: {titulo}\nFormat: {tipo}\nPeople that should appear: {', '.join(nombres) or '-'}\n\n"
             "Check ONLY these points:\n" + "\n".join(f"- {c}" for c in R["checklist"]) +
             "\n\nAnswer JSON: {\"aprobado\": true|false, \"confianza\": 0..1, \"problemas\": [{\"categoria\": one of "
             f"{R['rechazan'] + ['otro']}, \"detalle\": \"short text\"}}]}}. "
             "Do not invent problems: stylized cut-outs, fast motion blur and repeated faces are NORMAL in this format. "
             "Only mark a problem if you clearly see it.")
    partes = [{"text": texto}] + [{"inlineData": {"mimeType": "image/jpeg", "data": base64.b64encode(c).decode()}} for c in cuadros]
    try:
        r = llamar(partes)
    except Exception as e:
        print("control de calidad: Gemini falló:", e, file=sys.stderr)
        return None
    if isinstance(r, list) and r and isinstance(r[0], dict):
        r = r[0]
    if not isinstance(r, dict) or "aprobado" not in r:
        return None
    try:
        conf = float(r.get("confianza", 0))
    except (TypeError, ValueError):
        conf = 0.0
    probs = [p for p in (r.get("problemas") or []) if isinstance(p, dict)]
    return dict(aprobado=bool(r["aprobado"]), confianza=max(0.0, min(1.0, conf)),
                problemas=[dict(categoria=str(p.get("categoria", "otro")), detalle=str(p.get("detalle", ""))[:200]) for p in probs][:6])


def decidir_vista(v):
    """De la respuesta de Gemini a (rechazos, avisos). Solo rechaza lo grave del libro y con confianza alta."""
    if not v:
        return [], []
    R = reglas.cargar()["control_calidad"]
    rech, avis = [], []
    for p in v["problemas"]:
        txt = f"{p['categoria']}: {p['detalle']}".strip()
        if not v["aprobado"] and v["confianza"] >= R["confianza_min_para_rechazar"] and p["categoria"] in R["rechazan"]:
            rech.append(txt)
        else:
            avis.append(txt)
    return rech, avis


# ---------------------------------------------------------------- todo junto
def revisar(ruta, m, llamar=None, usar_gemini=True):
    """m: el item del manifiesto (titulo, tipo, jugadores, id). Devuelve la lista de FALLAS (vacía = pasa) y lo anota."""
    titulo, tipo = m.get("titulo", ""), m.get("tipo")
    nombres = [x for x in (m.get("jugadores") or []) if isinstance(x, str)]
    info = medir(ruta)
    fallas = [f"video: {x}" for x in reglas.validar_video(info)]
    fallas += [f"título: {x}" for x in reglas.validar_titulo(titulo, nombres, tipo)]
    vista, avisos = None, []
    if not fallas and usar_gemini and info and info.get("cuadros"):         # Gemini solo si lo barato pasó (ahorra cuota)
        vista = preguntar_gemini(info["cuadros"], titulo, tipo, nombres, llamar)
        rech, avisos = decidir_vista(vista)
        fallas += [f"vista: {x}" for x in rech]
    anotar(dict(id=m.get("id") or Path(ruta).stem, tipo=tipo, titulo=titulo, fallas=fallas, avisos=avisos,
                gemini="sin respuesta" if vista is None else ("aprobado" if vista["aprobado"] else f"rechazó ({vista['confianza']:.2f})"),
                medidas={k: v for k, v in (info or {}).items() if k != "cuadros"}))
    return fallas


def anotar(fila):
    try:
        log = json.loads(LOG.read_text()) if LOG.exists() else []
    except Exception:
        log = []
    fila["cuando"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    log.append(fila)
    LOG.write_text(json.dumps(log[-400:], ensure_ascii=False, indent=1))


if __name__ == "__main__":
    ruta, tit, tipo = sys.argv[1], sys.argv[2], sys.argv[3]
    f = revisar(ruta, dict(titulo=tit, tipo=tipo, jugadores=sys.argv[4:]))
    print("PASA" if not f else "NO PASA: " + "; ".join(f))
