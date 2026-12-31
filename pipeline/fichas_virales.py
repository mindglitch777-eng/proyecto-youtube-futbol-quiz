#!/usr/bin/env python3
"""
FICHAS DE VIRALES PARA COPIAR FIEL (31/12, pedido del CEO: "no viene de formatos virales que ya funcionaron... cero creatividad").

Gemini mira cada viral entero (link de YouTube) y devuelve una ficha de recreación cuadro por cuadro: qué hay en pantalla en cada
momento, dónde y de qué tamaño, el texto exacto de arriba, colores, ritmo, sonidos, el instante para pausar y qué pasa después.
Con esa ficha el formato se copia igual y recién después se varía. Solo lee; no publica nada.

    python3 pipeline/fichas_virales.py ID1 ID2 ...      → pipeline/datos/fichas_virales.json
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ojos  # noqa: E402

PEDIDO = """You are helping recreate this vertical Short 1:1 with code (Python drawing of photo cut-outs, shapes, text and synthesized sound,
no video footage). Watch the WHOLE video with sound, frame by frame, and describe it precisely enough that a programmer who never saw it
can rebuild it almost identically. Answer JSON with exactly these keys:
- duracion_s: number.
- idea_en_una_frase: what the viewer is asked to do and what they get (Spanish).
- por_que_se_entiende_en_1s: what makes it instantly clear without reading (Spanish).
- fondo: background description with main colours as hex.
- texto_arriba: every on-screen text EXACTLY as written (keep emojis and case), with position (% from top), colour hex, outline, font style, size (% of screen width), and when it appears.
- elementos: list of every visual element: {"que": ..., "quien": real person or object, "tipo": "foto recortada|caricatura|dibujo|icono|emoji|texto|forma", "posicion": "x% y% of screen (centre)", "tamano": "% of screen width", "cuando": "t from-to seconds", "movimiento": exact motion with speed}.
- linea_de_tiempo: list of segments {"t": "a-b s", "que_pasa": very concrete description of everything that changes, including how fast items switch (items per second)}.
- opciones: if items cycle/rotate/fall, the COMPLETE list of the items in the order shown, and how many per second.
- momento_de_pausar: when and where the viewer should pause and what decides if they "win".
- final_y_loop: how it ends and whether it loops back to the start.
- sonido: music style/bpm, every sound effect with its time, voice lines if any (exact words).
- estilo_visual: line weight, shadows, outlines, card frames, glow, saturation, anything that makes it look polished or cheap.
- como_recrearlo: 6-10 numbered steps to rebuild it with code at 1080x1920 30fps, with exact sizes/positions/timings.
- variantes_seguras: 5 ways to vary it for a football channel WITHOUT changing what made it viral (Spanish)."""


def ficha(vid, llamar):
    r = llamar([ojos.parte(vid), {"text": PEDIDO}])
    return r if isinstance(r, dict) else {"error": "sin respuesta"}


if __name__ == "__main__":
    llamar = ojos._llamar_defecto()
    if not llamar:
        sys.exit("falta GEMINI_API_KEY")
    ids = sys.argv[1:] or [x.strip() for x in (Path(__file__).parent / "fichas_virales_ids.txt").read_text().split() if x.strip()]
    out_p = Path(__file__).parent / "datos" / "fichas_virales.json"
    out = json.loads(out_p.read_text()) if out_p.exists() else {}
    for v in ids:
        out[v] = ficha(v, llamar)
        print(v, "ok" if "error" not in out[v] else "error", flush=True)
        out_p.write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n")
