#!/usr/bin/env python3
"""
RITMO V2 (29/11, auditoría cuadro por cuadro de la IA de YouTube + 50 outliers de 5x-100x del nicho "fit / stop challenge").
Se activa con la variable RITMO_V2=1 (la pone la fábrica). Tres reglas para TODOS los retos de parar:
1. El cuadro 0 NUNCA muestra el reto resuelto ("PERFECT!", "JACKPOT!", "ESCAPED!"): el video arranca en el punto del ciclo más
   lejos de cualquier acierto, con todo en movimiento.
2. ACELERA dentro del video: arranca a 1x, sube hasta 2,2x y en el último 20 % vuelve suave a 1x, así la costura del loop no se
   nota (misma posición y misma velocidad en el último y el primer cuadro → lo repiten 2-3 veces sin darse cuenta).
3. Todo dura 6,0 s (lo fija la fábrica: el promedio de los outliers del nicho es 6,06 s).
Uso en un renderer: t_video = ritmo.tau(t_real, dur, eventos) para dibujar; eventos_audio = ritmo.a_real(eventos, dur) para el sonido.
"""
import bisect
import os

N = 2000


def activo():
    return os.environ.get("RITMO_V2") == "1"


def estilo_b():
    """30/11 prueba A/B (CEO): B = "copia de los virales" medidos (6 de 7 sin texto, sin marco, velocidad constante,
    todo a opacidad completa). Mismo arranque lejos del acierto, mismos 6 s, sin carteles de acierto."""
    return activo() and os.environ.get("ESTILO_B") == "1"


def _vel(u):
    """Velocidad relativa en la fracción u del video: 1x → 2,2x (0-80 %) → vuelve a 1x (80-100 %), sin saltos."""
    def suave(x):
        x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)
    return 1.0 + 1.2 * suave(u / 0.8) if u < 0.8 else 2.2 - 1.2 * suave((u - 0.8) / 0.2)


_TABLA = [0.0]
for i in range(1, N + 1):
    _TABLA.append(_TABLA[-1] + (_vel((i - 0.5) / N)) / N)
_TOT = _TABLA[-1]
_TABLA = [x / _TOT for x in _TABLA]                                          # W(u): fracción real → fracción del ciclo (0→0, 1→1)


def _W(u):
    u = min(max(u, 0.0), 1.0); i = min(int(u * N), N - 1); f = u * N - i
    return _TABLA[i] + (_TABLA[i + 1] - _TABLA[i]) * f


def _Winv(y):
    y = min(max(y, 0.0), 1.0); i = max(1, bisect.bisect_left(_TABLA, y)); i = min(i, N)
    a, b = _TABLA[i - 1], _TABLA[i]
    return ((i - 1) + ((y - a) / (b - a) if b > a else 0)) / N


def _tiempo(e):
    return e[0] if isinstance(e, (list, tuple)) else e


def offset(dur, eventos):
    """El punto del ciclo más lejos de cualquier acierto (ahí arranca el cuadro 0)."""
    ts = sorted({_tiempo(e) % dur for e in eventos})
    if not ts:
        return 0.0
    if len(ts) == 1:
        return (ts[0] + dur / 2) % dur
    gaps = [((ts[(i + 1) % len(ts)] - ts[i]) % dur or dur, ts[i]) for i in range(len(ts))]
    g, a = max(gaps)
    return (a + g / 2) % dur


def lejos():
    """09/12 (CEO: "ya suele aparecer medio resuelto"): el cuadro 0 arranca en el punto del ciclo MÁS LEJOS de cualquier acierto
    también en el estilo viejo (antes solo en V2: el CONVEYOR, HEAD SLOT y HEAD FIT viejos mostraban PERFECT! a los 0,45 s)."""
    return os.environ.get("ARRANQUE_LEJOS", "1") == "1"


def tau(t, dur, eventos, base=None):
    """Tiempo 'del ciclo' que hay que dibujar en el segundo real t. `base`: eventos para elegir el arranque (por defecto los mismos)."""
    base = eventos if base is None else base
    if not activo():
        return (offset(dur, base) + t) % dur if lejos() else t                # velocidad constante, arranque lejos del acierto
    eventos = base
    if estilo_b():
        return (offset(dur, eventos) + t) % dur                               # B: velocidad constante
    return (offset(dur, eventos) + dur * _W(t / dur)) % dur


def a_real(eventos, dur, base=None):
    """Pasa los eventos (aciertos, en tiempo del ciclo) a segundos reales del video, para que el sonido caiga donde se ve.
    `base`: los mismos eventos que se usaron en tau para elegir el arranque (si no, el sonido se corre)."""
    if not activo() and not lejos():
        return eventos
    o = offset(dur, eventos if base is None else base)
    out = []
    for e in eventos:
        tr = ((_tiempo(e) - o) % dur) if (estilo_b() or not activo()) else dur * _Winv(((_tiempo(e) - o) % dur) / dur)
        out.append((tr,) + tuple(e[1:]) if isinstance(e, (list, tuple)) else tr)
    return sorted(out, key=_tiempo)


def marco(im, caja, acierto):
    """29/11 (IA de YouTube, virales de +10 M): marco objetivo fijo desde el cuadro 0 alrededor de la zona de encaje.
    Rojo neón (#FF1E38) cuando no calza; VERDE neón (#00FF66) solo en los 4-5 cuadros del acierto (recompensa al pausar).
    Grosor 9 px con brillo exterior suave; esquinas redondeadas 24 px."""
    if estilo_b():
        return im                                                             # B: sin marco (como los virales)
    from PIL import Image, ImageDraw, ImageFilter
    col = (0, 255, 102) if acierto else (255, 30, 56)
    x0, y0, x1, y1 = [int(v) for v in caja]
    m = 40                                                                    # el brillo se calcula solo alrededor del marco (rápido)
    bx0, by0 = max(0, x0 - m), max(0, y0 - m)
    bx1, by1 = min(im.width, x1 + m), min(im.height, y1 + m)
    glow = Image.new("RGBA", (bx1 - bx0, by1 - by0), (0, 0, 0, 0))
    ImageDraw.Draw(glow).rounded_rectangle([x0 - bx0, y0 - by0, x1 - bx0, y1 - by0], 24, outline=col + (200,), width=22)
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(12)), (bx0, by0))
    ImageDraw.Draw(im).rounded_rectangle([x0, y0, x1, y1], 24, outline=col + (255,), width=9)
    return im


def borde(img, px=5, arriba=True):
    """30/11 (IA de YouTube): borde blanco de 4-5 px + sombra suave alrededor de cada jugador recortado (se despega del fondo).
    Agrega margen a los costados (y arriba si arriba=True), nunca abajo (las piezas se apoyan por abajo).
    Devuelve (imagen, corrimiento_x, corrimiento_y)."""
    if not activo():
        return img, 0, 0
    from PIL import Image, ImageFilter
    pad = px + 10; py = pad if arriba else 0
    w, h = img.width + 2 * pad, img.height + py
    a = Image.new("L", (w, h), 0); a.paste(img.split()[3], (pad, py))
    dil = a.filter(ImageFilter.MaxFilter(2 * px + 1))
    som = Image.new("L", (w, h), 0); som.paste(dil.filter(ImageFilter.GaussianBlur(7)), (4, 7))
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    capa = Image.new("RGBA", (w, h), (0, 0, 0, 0)); capa.putalpha(som.point(lambda v: int(v * 0.55))); out.alpha_composite(capa)
    capa = Image.new("RGBA", (w, h), (255, 255, 255, 0)); capa.putalpha(dil); out.alpha_composite(capa)
    out.alpha_composite(img, (pad, py))
    return out, pad, py
