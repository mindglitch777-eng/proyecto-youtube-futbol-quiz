#!/usr/bin/env python3
"""
MEDIR LOS VIRALES (29/11, CEO: "sacar más información relevante"). Gemini mira cuadro por cuadro los Shorts más grandes del nicho
"fit / stop challenge" y MIDE (no opina): duración, cuántas veces pasa el objetivo y en qué segundos, cuánto dura la ventana de
acierto, tamaño del objetivo, posición y texto en pantalla, si hay aviso visual del acierto, marco, estrellas, sonido y loop.
Sirve para verificar los números que dio la IA de YouTube Studio. Salida: reports/30_medicion_virales.md + datos/medicion_virales.json
"""
import json

from comun import RAIZ, gemini, guardar

VIRALES = [("uGw41Z67lSc", "Football Challenge HQ", 22078552), ("30npSEm2wUM", "Goal Clash", 21203759),
           ("ybqC7sNLSfM", "Goal Clash", 15198816), ("tIuzAMJljjs", "Football Challenge HQ", 12533397),
           ("DPUgGpfWkoU", "nicho fit", 10936458), ("vSCSgT8so3c", "RyukX", 12614559), ("4k5Zzh5S4Mk", "TURBO06", 6916100)]
PROMPT = """Mirá este YouTube Short viral ({v:,} vistas) CUADRO POR CUADRO y MEDÍ (no opines; si no podés medir algo, poné null).
Respondé SOLO un JSON en español:
{{"duracion_s": n, "mecanica": "1 frase",
 "pasadas_objetivo": n, "segundos_de_cada_pasada": [n, ...], "ventana_acierto_ms": n,
 "velocidad": "constante | acelera | desacelera | cambia", "objetos_en_pantalla_a_la_vez": n,
 "objetivo_alto_pct_pantalla": n, "objetivo_ancho_pct_pantalla": n, "objetivo_centro_y_pct": n,
 "hay_marco_objetivo": true/false, "color_marco": "...", "marco_cambia_de_color_al_acertar": true/false,
 "aviso_visual_del_acierto": "ninguno | cartel | destello | color | otro (cuál)",
 "estrellas_o_niveles": "no | describí cómo se ven y se llenan",
 "texto_en_pantalla": ["textos exactos"], "texto_posicion_y_pct": n, "texto_lineas": n,
 "jugador_borde_blanco": true/false, "fondo": "describí (estadio, liso, desenfocado...)",
 "audio": "describí (música con letra, instrumental, efectos)", "sonido_en_el_acierto": true/false, "bpm_aprox": n,
 "primer_cuadro": "qué se ve exactamente en el cuadro 0", "loop_sin_costura": true/false,
 "que_lo_hace_dificil": "1 frase", "detalle_que_nadie_nota": "el detalle de ejecución más importante que hay que copiar"}}"""


def main():
    out, L = [], ["# 30 · Medición cuadro por cuadro de los virales del nicho (Gemini, 29/11)", ""]
    for vid, canal, v in VIRALES:
        r = gemini([{"file_data": {"file_uri": f"https://www.youtube.com/watch?v={vid}"}}, {"text": PROMPT.format(v=v)}], intentos=2, timeout=300)
        if isinstance(r, list):
            r = next((x for x in r if isinstance(x, dict)), None)
        if not r:
            print("sin respuesta", vid); continue
        out.append(dict(id=vid, canal=canal, vistas=v, **r))
        L += [f"## {canal} · {v:,} vistas · https://www.youtube.com/shorts/{vid}", "", "```", json.dumps(r, ensure_ascii=False, indent=1), "```", ""]
        print(vid, "ok", flush=True)
    guardar("medicion_virales.json", out)
    (RAIZ / "reports" / "30_medicion_virales.md").write_text("\n".join(L) + "\n")


if __name__ == "__main__":
    main()
