import math
import random
from PIL import ImageDraw
import kit as K

NOMBRE = "BLIND BALL TOUCH"
PERILLAS = {"dur": [6.5, 9.0], "ball_chosen": [1, 5]}
TITULOS = [
    "Which ball hit {n}? 1-5 ⚽",
    "Can {n} guess the ball? 😱",
    "{n} blind touch challenge! ⚽",
    "Which ball hit {n}'s back? ⚽"
]


def guion(rng):
    gente = K.estrellas(rng, 3)
    dur = round(rng.uniform(*PERILLAS["dur"]), 1)
    ball_idx = rng.randint(1, 5)
    return {
        "nombre": gente[0][1],
        "otros": [n for _, n in gente[1:]],
        "dur": dur,
        "clave": gente[0][0],
        "clave_kicker": gente[1][0],
        "ball_chosen": ball_idx,
        "fondo": rng.random()
    }


def render(g, carpeta):
    rng = random.Random(g["fondo"])
    fondo_img = K.fondo(rng)
    dur = g["dur"]
    chosen = g["ball_chosen"]

    head_proto = K.cabeza(g["clave"], 280)
    head_kicker = K.cara_redonda(g["clave_kicker"], 200)

    ball_xs = [180, 360, 540, 720, 900]
    ball_base_y = 1420

    proto_pos = (540, 800)
    kicker_pos = (860, 520)

    t_kick_start = 1.2
    t_impact = 2.4
    t_reveal = 5.2

    eventos = [
        (0.2, "silbato", 0.6),
        (t_kick_start, "whoosh", 0.7),
        (t_impact, "golpe", 1.0),
        (t_impact + 0.1, "boom", 0.5),
        (3.5, "pluck", 0.5),
        (4.3, "pluck", 0.6),
        (t_reveal, "ding", 1.0),
        (t_reveal + 0.2, "tribuna", 0.8)
    ]

    def meollo(t):
        im = fondo_img.copy()
        draw = ImageDraw.Draw(im)

        shake_x, shake_y = 0, 0
        if t_impact <= t < t_impact + 0.4:
            dt = t - t_impact
            decay = 1.0 - (dt / 0.4)
            shake_x = math.sin(dt * 60) * 18 * decay
            shake_y = math.cos(dt * 50) * 18 * decay

        px = proto_pos[0] + shake_x
        py = proto_pos[1] + shake_y

        K.pegar(im, head_kicker, kicker_pos[0], kicker_pos[1])
        K.texto(draw, (kicker_pos[0], kicker_pos[1] + 120), g["otros"][0].upper(), 36, (220, 220, 255))

        proto_angle = 0
        if t_impact <= t < t_impact + 0.6:
            dt = t - t_impact
            proto_angle = math.sin(dt * math.pi * 4) * 12 * (1.0 - dt / 0.6)

        K.pegar(im, head_proto, px, py, ang=proto_angle)
        K.texto(draw, (px, py - 180), g["nombre"].upper(), 52, (255, 215, 0))

        for i in range(1, 6):
            bx = ball_xs[i - 1]
            by = ball_base_y
            num_str = str(i)

            if i == chosen:
                if t < t_kick_start:
                    curr_x, curr_y = bx, by
                elif t_kick_start <= t < t_impact:
                    u = (t - t_kick_start) / (t_impact - t_kick_start)
                    u_s = K.suave(u)
                    curr_x = bx + (px - bx) * u_s
                    curr_y = by + (py - by) * u_s - math.sin(u * math.pi) * 150
                else:
                    dt = t - t_impact
                    curr_x = px + dt * 40 * (1 if chosen > 3 else -1)
                    curr_y = py + dt * 250 - 0.5 * 300 * (dt ** 2)
                    curr_y = min(curr_y, ball_base_y + 100)

                b_img = K.pelota(110, t * 720 if t >= t_kick_start else 0)
                K.pegar(im, b_img, curr_x, curr_y)

                if t < t_kick_start:
                    K.texto(draw, (curr_x, curr_y - 80), num_str, 64, (255, 255, 255))
            else:
                b_img = K.pelota(100, 0)
                K.pegar(im, b_img, bx, by)
                K.texto(draw, (bx, by - 80), num_str, 64, (255, 255, 255))

        if t_impact <= t < t_impact + 0.5:
            dt = t - t_impact
            r = int(20 + dt * 200)
            alpha = int(255 * (1.0 - dt / 0.5))
            draw.ellipse([px - r, py - r, px + r, py + r], outline=(255, 255, 0, alpha), width=8)

        K.texto(draw, (K.W / 2, 160), "BLIND BALL TOUCH", 76, (255, 255, 255))

        if t >= t_impact + 0.5:
            if t < t_reveal:
                K.texto(draw, (K.W / 2, 400), "WHICH BALL HIT?", 68, (255, 230, 0))
                for i in range(1, 6):
                    cx = 180 + (i - 1) * 180
                    cy = 550
                    draw.ellipse([cx - 45, cy - 45, cx + 45, cy + 45], fill=(30, 30, 50, 200), outline=(255, 255, 255), width=4)
                    K.texto(draw, (cx, cy), str(i), 52, (255, 255, 255))
            else:
                K.texto(draw, (K.W / 2, 380), f"BALL #{chosen} HIT!", 82, (50, 255, 100))
                for i in range(1, 6):
                    cx = 180 + (i - 1) * 180
                    cy = 550
                    if i == chosen:
                        draw.ellipse([cx - 55, cy - 55, cx + 55, cy + 55], fill=(50, 220, 100), outline=(255, 255, 255), width=6)
                        K.texto(draw, (cx, cy), str(i), 64, (0, 0, 0))
                    else:
                        draw.ellipse([cx - 40, cy - 40, cx + 40, cy + 40], fill=(50, 50, 60, 160), outline=(100, 100, 100), width=2)
                        K.texto(draw, (cx, cy), str(i), 44, (120, 120, 120))

        return im

    return K.grabar(g, carpeta, dur, meollo, eventos)
