"""Mecánica: Goal Line Dilemma.
El balón rueda lentamente hacia la línea de gol para el tanto 1000 de la estrella.
Un compañero se desliza violentamente: ¿tocarla (fuera de juego) o dejarla (gol)? Final en suspenso sobre la línea."""
import math
import random
from PIL import Image, ImageDraw, ImageFilter
import kit as K

NOMBRE = "GOAL LINE DILEMMA"
PERILLAS = {"dur": [7.0, 10.0]}
TITULOS = [
    "Would you steal {n}'s 1,000th goal? 😱",
    "TOUCH OR LEAVE IT? {n} vs {a}! ⚽",
    "{n}'s historic 1,000th goal on the line! 🤯",
]

def guion(rng):
    gente = K.estrellas(rng, 3)
    dur = round(rng.uniform(*PERILLAS["dur"]), 1)
    return {
        "nombre": gente[0][1],
        "otros": [n for _, n in gente[1:]],
        "dur": dur,
        "claves": [c for c, _ in gente],
        "fondo_seed": rng.random(),
    }

def render(g, carpeta):
    dur = g["dur"]
    rng = random.Random(g["fondo_seed"])
    bg_pitch = K.fondo(rng)

    cabeza_cr7 = K.cabeza(g["claves"][0], alto=280)
    cabeza_challenger = K.cabeza(g["claves"][1], alto=250)

    eventos = [
        (0.0, "golpe", 0.8),
        (dur * 0.30, "whoosh", 0.9),
        (dur * 0.55, "silbato", 1.0),
        (dur * 0.60, "boom", 0.7),
        (dur * 0.82, "ding", 1.0),
        (dur * 0.85, "tribuna", 0.8),
    ]

    def draw_field_overlays(im):
        d = ImageDraw.Draw(im)
        net_poly = [(220, 420), (860, 420), (940, 680), (140, 680)]
        d.polygon(net_poly, fill=(15, 30, 15, 180))
        for x in range(220, 880, 50):
            d.line([(x, 420), (140 + (x - 220) * 1.15, 680)], fill=(200, 200, 200, 120), width=2)
        for y in range(420, 685, 35):
            ratio = (y - 420) / 260.0
            x1 = 220 - ratio * 80
            x2 = 860 + ratio * 80
            d.line([(x1, y), (x2, y)], fill=(200, 200, 200, 120), width=2)

        d.line([(220, 420), (220, 680)], fill=(255, 255, 255), width=18)
        d.line([(860, 420), (860, 680)], fill=(255, 255, 255), width=18)
        d.line([(210, 420), (870, 420)], fill=(255, 255, 255), width=20)

        d.line([(80, 1120), (1000, 1120)], fill=(255, 255, 255), width=36)
        d.line([(80, 1102), (1000, 1102)], fill=(210, 210, 210), width=4)

    def cuadro(t):
        im = bg_pitch.copy()
        draw_field_overlays(im)

        bounce_cr7 = abs(math.sin(t * 8)) * 20
        cr7_x = 340
        cr7_y = 560 - bounce_cr7
        K.pegar(im, cabeza_cr7, cr7_x, cr7_y, ang=math.sin(t * 6) * 4)

        t_ball = min(1.0, t / (dur * 0.85))
        u = K.suave(t_ball)
        ball_y = 1750 - u * (1750 - 1120)
        ball_rot = t * 450
        ball_img = K.pelota(d=150, ang=ball_rot, skin="dorada")
        K.pegar(im, ball_img, K.W / 2, ball_y)

        if t >= dur * 0.25:
            t_slide = min(1.0, (t - dur * 0.25) / (dur * 0.35))
            u_slide = K.suave(t_slide)
            challenger_x = -200 + u_slide * (K.W / 2 + 50)
            challenger_y = 1220
            angle_slide = -40 + math.sin(t * 15) * 8
            K.pegar(im, cabeza_challenger, challenger_x, challenger_y, ang=angle_slide)

        d = ImageDraw.Draw(im)
        
        if dur * 0.52 <= t <= dur * 0.72:
            laser_y = 1115
            d.line([(0, laser_y), (K.W, laser_y)], fill=(255, 20, 20), width=10)
            for lx in range(0, K.W, 45):
                d.ellipse([lx - 6, laser_y - 6, lx + 6, laser_y + 6], fill=(255, 230, 0))

        d.rectangle([K.W / 2 - 310, 70, K.W / 2 + 310, 190], fill=(15, 23, 42, 240), outline=(255, 215, 0), width=6)
        K.texto(d, (K.W / 2, 105), f"{g['nombre'].upper()} 1,000TH GOAL", 40, (255, 215, 0))
        K.texto(d, (K.W / 2, 155), "GOAL COUNT: 999", 34, (255, 255, 255))

        if dur * 0.28 <= t <= dur * 0.72:
            d.rectangle([50, 280, K.W / 2 - 15, 410], fill=(220, 38, 38, 235), outline=(255, 255, 255), width=4)
            K.texto(d, (K.W / 4 + 10, 320), "TOUCH! ❌", 38, (255, 255, 255))
            K.texto(d, (K.W / 4 + 10, 370), "(OFFSIDE!)", 28, (255, 200, 200))

            d.rectangle([K.W / 2 + 15, 280, K.W - 50, 410], fill=(22, 163, 74, 235), outline=(255, 255, 255), width=4)
            K.texto(d, (3 * K.W / 4 - 10, 320), "LEAVE IT! 🐐", 38, (255, 255, 255))
            K.texto(d, (3 * K.W / 4 - 10, 370), "(GOAL!)", 28, (220, 255, 220))

        if t > dur * 0.72:
            d.rectangle([80, 1450, K.W - 80, 1570], fill=(0, 0, 0, 220), outline=(255, 215, 0), width=6)
            K.texto(d, (K.W / 2, 1510), "STUCK ON THE LINE! 😱", 50, (255, 215, 0))
        elif t < dur * 0.28:
            K.texto(d, (K.W / 2, 1510), "WOULD YOU TOUCH IT?", 52, (255, 255, 255))

        return im

    return K.grabar(g, carpeta, dur, cuadro, eventos)
