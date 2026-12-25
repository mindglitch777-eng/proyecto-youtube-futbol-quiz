import colorsys
import math
import random
from PIL import Image, ImageDraw
import kit as K

NOMBRE = "ASSIST THE GOAL"
PERILLAS = {"dur": [7.8, 8.8]}
TITULOS = [
    "Can you assist {n}'s 1,000th goal? ⚽👑",
    "Assist {n}'s milestone goal or score? 🤯",
    "Precision pass through defenders to {n}! 🎯",
    "The historic 1,000th goal assist to {n}! 🐐",
]


def guion(rng):
    gente = K.estrellas(rng, 4)
    dur = round(rng.uniform(*PERILLAS["dur"]), 1)
    return {
        "nombre": gente[0][1],
        "protagonista_clave": gente[0][0],
        "otros": [n for _, n in gente[1:]],
        "defensor1_clave": gente[1][0],
        "defensor2_clave": gente[2][0],
        "portero_clave": gente[3][0],
        "dur": dur,
        "seed": rng.randint(100, 999999),
    }


def render(g, carpeta):
    rng = random.Random(g["seed"])
    bg = K.fondo(rng)
    dur = g["dur"]

    cr_head = K.cabeza(g["protagonista_clave"], alto=250)
    d1_head = K.cabeza(g["defensor1_clave"], alto=210)
    d2_head = K.cabeza(g["defensor2_clave"], alto=210)
    gk_head = K.cabeza(g["portero_clave"], alto=190)

    confetti_data = []
    for _ in range(70):
        confetti_data.append({
            "x": 540 + rng.uniform(-100, 100),
            "y": 400 + rng.uniform(-60, 60),
            "vx": rng.uniform(-500, 500),
            "vy": rng.uniform(-750, -150),
            "size": rng.randint(12, 26),
            "col": (rng.randint(200, 255), rng.randint(160, 255), rng.randint(0, 100)),
            "rot_speed": rng.uniform(-10, 10),
        })

    eventos = [
        (0.0, "silbato", 0.6),
        (2.0, "pluck", 0.5),
        (3.5, "pluck", 0.6),
        (4.7, "golpe", 1.0),
        (5.3, "ding", 0.9),
        (6.3, "whoosh", 0.7),
        (6.6, "golpe", 1.0),
        (6.9, "boom", 1.0),
        (7.0, "tribuna", 0.95),
    ]

    def get_defender_positions(t):
        w_span = 240
        phase = t * 3.4
        x1 = 340 + math.sin(phase) * w_span
        x2 = 740 - math.sin(phase + 0.5) * w_span
        return (x1, 1030), (x2, 1070)

    def get_striker_pos(t):
        if t < 2.0:
            u = t / 2.0
            return 280 + u * 120, 680 - u * 60
        elif t < 4.7:
            u = (t - 2.0) / 2.7
            return 400 + math.sin(u * 6.28) * 35, 620 + math.cos(u * 6.28) * 20
        elif t < 6.6:
            u = K.suave((t - 4.7) / 1.9)
            return 400 + u * 130, 620 - u * 30
        else:
            return 530, 590

    def get_ball_pos(t):
        p_start = (540, 1580)
        if t < 4.7:
            return p_start
        elif t < 6.6:
            u = K.suave((t - 4.7) / (6.6 - 4.7))
            px, py = get_striker_pos(t)
            bx = p_start[0] + (px - p_start[0]) * u + math.sin(u * math.pi) * 80
            by = p_start[1] + (py - p_start[1]) * u
            return (bx, by)
        elif t < 7.0:
            u = (t - 6.6) / 0.4
            u_fast = u * u
            bx = 530 + (820 - 530) * u_fast
            by = 590 + (350 - 590) * u_fast
            return (bx, by)
        else:
            shake = math.sin((t - 7.0) * 45) * math.exp(-(t - 7.0) * 4) * 15
            return (820 + shake, 350 + shake * 0.5)

    def cuadro(t):
        im = bg.copy()
        overlay = Image.new("RGBA", (K.W, K.H), (0, 0, 0, 0))
        od = ImageDraw.Draw(overlay)

        od.polygon([(180, 1920), (900, 1920), (740, 750), (340, 750)], fill=(20, 90, 30, 90))
        od.line([(340, 750), (740, 750)], fill=(255, 255, 255, 120), width=6)
        od.line([(240, 520), (840, 520)], fill=(255, 255, 255, 140), width=7)
        od.line([(240, 520), (240, 320)], fill=(255, 255, 255, 140), width=6)
        od.line([(840, 520), (840, 320)], fill=(255, 255, 255, 140), width=6)
        od.ellipse([515, 620, 565, 670], fill=(255, 255, 255, 170))

        gx1, gx2, gy1, gy2 = 290, 790, 310, 440
        net_col = (230, 230, 230, 130)
        for nx in range(gx1, gx2 + 1, 35):
            od.line([(nx, gy1), (nx, gy2)], fill=net_col, width=2)
        for ny in range(gy1, gy2 + 1, 20):
            od.line([(gx1, ny), (gx2, ny)], fill=net_col, width=2)

        od.line([(gx1, gy1), (gx2, gy1)], fill=(255, 255, 255, 230), width=10)
        od.line([(gx1, gy1), (gx1, gy2)], fill=(255, 255, 255, 230), width=10)
        od.line([(gx2, gy1), (gx2, gy2)], fill=(255, 255, 255, 230), width=10)
        im.alpha_composite(overlay)

        gk_x = 540 + math.sin(t * 5.0) * 60 if t < 6.6 else 540 - (t - 6.6) * 150
        K.pegar(im, gk_head, gk_x, 395)

        d_pos1, d_pos2 = get_defender_positions(t)
        st_pos = get_striker_pos(t)
        ball_pos = get_ball_pos(t)

        st_scale = 1.0
        if t >= 6.6 and t < 7.0:
            st_scale = 1.15
        elif t >= 7.0:
            st_scale = 1.25 + math.sin((t - 7.0) * 12) * 0.12

        K.pegar(im, cr_head, st_pos[0], st_pos[1], escala=st_scale)

        K.pegar(im, d1_head, d_pos1[0], d_pos1[1])
        K.pegar(im, d2_head, d_pos2[0], d_pos2[1])

        draw = ImageDraw.Draw(im)

        if t < 4.7:
            mid_gap = (d_pos1[0] + d_pos2[0]) / 2.0
            gap_width = abs(d_pos2[0] - d_pos1[0])
            aim_color = (0, 255, 120, 200) if gap_width > 220 else (255, 60, 60, 200)

            dash_n = 14
            for i in range(dash_n):
                u_dash = i / dash_n
                lx = 540 + (st_pos[0] - 540) * u_dash
                ly = 1580 + (st_pos[1] - 1580) * u_dash
                draw.ellipse([lx - 5, ly - 5, lx + 5, ly + 5], fill=aim_color)

            draw.rectangle([mid_gap - 40, 1040, mid_gap + 40, 1060], outline=(255, 255, 0), width=4)
            K.texto(draw, (K.W / 2, 1370), "TIMING WINDOW", 52, (255, 255, 255))

        if 4.7 <= t < 6.0:
            K.texto(draw, (K.W / 2, 1020), "NUTMEG PASS! 🔥", 72, (255, 230, 0))

        ball_rot = t * 720
        b_diam = 90 if t < 6.6 else max(50, int(90 - (t - 6.6) * 75))
        K.pegar(im, K.pelota(b_diam, ang=ball_rot, skin="dorada"), ball_pos[0], ball_pos[1])

        if t >= 7.0:
            dt_goal = t - 7.0
            for c in confetti_data:
                cur_x = c["x"] + c["vx"] * dt_goal
                cur_y = c["y"] + c["vy"] * dt_goal + 450 * (dt_goal ** 2)
                sz = c["size"]
                draw.rectangle([cur_x - sz / 2, cur_y - sz / 2, cur_x + sz / 2, cur_y + sz / 2], fill=c["col"])

        milestone_box_y = 170
        box_w, box_h = 580, 130
        bx0, by0 = (K.W - box_w) / 2, milestone_box_y - box_h / 2
        draw.rounded_rectangle([bx0, by0, bx0 + box_w, by0 + box_h], radius=24, fill=(10, 14, 26, 235), outline=(255, 215, 0), width=6)

        if t < 6.9:
            K.texto(draw, (K.W / 2, milestone_box_y - 20), "999 CAREER GOALS", 42, (220, 220, 220))
            K.texto(draw, (K.W / 2, milestone_box_y + 26), "1 GOAL TO 1,000!", 56, (255, 215, 0))
        else:
            pulse = 1.0 + 0.08 * math.sin((t - 6.9) * 14)
            K.texto(draw, (K.W / 2, milestone_box_y - 22), "HISTORIC MOMENT!", 42, (255, 255, 255))
            K.texto(draw, (K.W / 2, milestone_box_y + 26), "1,000 GOALS! 🐐👑", int(60 * pulse), (255, 220, 30))

        if t < 2.2:
            K.texto(draw, (K.W / 2, 790), f"ASSIST {g['nombre'].upper()}!", 76, (255, 255, 255))
            K.texto(draw, (K.W / 2, 870), "DON'T MISS THE RUN! 🏃‍♂️", 50, (255, 220, 0))
        elif t < 4.7:
            K.texto(draw, (K.W / 2, 810), "THREAD THE NEEDLE! 🎯", 68, (255, 255, 255))
        elif t < 6.6:
            K.texto(draw, (K.W / 2, 800), "PERFECT CROSS! ⚡", 76, (0, 255, 200))
        else:
            K.texto(draw, (K.W / 2, 780), "GOOOAAAAL! 💥", 98, (255, 255, 255))
            K.texto(draw, (K.W / 2, 900), "SIUUUUUUU! 🐐", 105, (255, 215, 0))
            K.texto(draw, (K.W / 2, 1020), "ASSIST: YOU! 🎯", 64, (50, 255, 120))

        return im

    return K.grabar(g, carpeta, dur, cuadro, eventos)
