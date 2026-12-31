import math
import random
from PIL import Image, ImageDraw
import kit as K

NOMBRE = "STAR MAKEOVER"
PERILLAS = {"dur": [11.5, 13.0]}
TITULOS = [
    "{n} & {a} Extreme Glow Up! 🧼💪",
    "Who got the best makeover? {n} vs {a} ✨",
    "{n} transformation is insane! 😱🕶️",
    "{n} vs {a}: Ultimate Glow Up Battle! 🔥",
]


def guion(rng):
    gente = K.estrellas(rng, 2)
    dur = round(rng.uniform(*PERILLAS["dur"]), 1)
    cuerpos_info = K.cuerpos(rng, 2)
    return {
        "nombre": gente[0][1],
        "otros": [gente[1][1]],
        "dur": dur,
        "c_prota": gente[0][0],
        "c_rival": gente[1][0],
        "b_prota": cuerpos_info[0][0],
        "b_rival": cuerpos_info[1][0],
        "seed": rng.random(),
    }


def _crear_jabon():
    im = Image.new("RGBA", (220, 110), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, 210, 100], radius=35, fill=(255, 65, 145, 255), outline=(255, 210, 235, 255), width=6)
    d.rounded_rectangle([25, 20, 195, 55], radius=16, fill=(255, 125, 185, 200))
    K.texto(d, (110, 56), "SOAP", 42, color=(255, 255, 255), borde=4, borde_col=(180, 20, 90))
    return im


def _crear_ducha():
    im = Image.new("RGBA", (220, 220), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.line([(170, 0), (170, 70), (110, 70)], fill=(185, 195, 210, 255), width=26)
    d.polygon([(60, 70), (160, 70), (190, 135), (30, 135)], fill=(215, 225, 240, 255), outline=(130, 145, 165, 255))
    d.ellipse([30, 122, 190, 145], fill=(160, 175, 195, 255), outline=(110, 125, 145, 255), width=4)
    return im


def _crear_mancuerna():
    im = Image.new("RGBA", (240, 130), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([40, 55, 200, 75], fill=(205, 210, 220, 255), outline=(120, 125, 135, 255), width=3)
    d.rounded_rectangle([10, 15, 60, 115], radius=14, fill=(35, 38, 45, 255), outline=(90, 95, 110, 255), width=5)
    d.rounded_rectangle([22, 25, 48, 105], radius=8, fill=(55, 60, 70, 255))
    d.rounded_rectangle([180, 15, 230, 115], radius=14, fill=(35, 38, 45, 255), outline=(90, 95, 110, 255), width=5)
    d.rounded_rectangle([192, 25, 218, 105], radius=8, fill=(55, 60, 70, 255))
    K.texto(d, (120, 65), "25KG", 26, color=(255, 255, 255), borde=3, borde_col=(20, 20, 25))
    return im


def _crear_tijeras():
    im = Image.new("RGBA", (200, 260), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.line([(85, 120), (55, 230)], fill=(210, 215, 225, 255), width=14)
    d.line([(115, 120), (145, 230)], fill=(190, 195, 205, 255), width=14)
    d.ellipse([50, 20, 95, 90], fill=(0, 0, 0, 0), outline=(255, 195, 20, 255), width=16)
    d.ellipse([105, 20, 150, 90], fill=(0, 0, 0, 0), outline=(255, 195, 20, 255), width=16)
    d.ellipse([92, 112, 108, 128], fill=(80, 85, 95, 255))
    return im


def _crear_cadena():
    im = Image.new("RGBA", (320, 220), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    n_links = 20
    for i in range(n_links):
        ang = math.pi * (0.05 + 0.9 * i / (n_links - 1))
        cx = 160 + 125 * math.cos(ang)
        cy = 30 + 145 * math.sin(ang)
        d.ellipse([cx - 18, cy - 14, cx + 18, cy + 14], fill=(255, 215, 0, 255), outline=(180, 130, 0, 255), width=4)
        d.ellipse([cx - 9, cy - 7, cx + 9, cy + 7], fill=(255, 245, 150, 255))
    return im


def _crear_lentes():
    im = Image.new("RGBA", (280, 100), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.line([(115, 38), (165, 38)], fill=(30, 30, 35, 255), width=8)
    d.rounded_rectangle([20, 20, 120, 80], radius=16, fill=(18, 18, 22, 255), outline=(60, 60, 70, 255), width=5)
    d.line([(35, 30), (65, 30)], fill=(255, 255, 255, 180), width=3)
    d.rounded_rectangle([160, 20, 260, 80], radius=16, fill=(18, 18, 22, 255), outline=(60, 60, 70, 255), width=5)
    d.line([(175, 30), (205, 30)], fill=(255, 255, 255, 180), width=3)
    return im


def _crear_peluca_rizada():
    im = Image.new("RGBA", (360, 240), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    rng_w = random.Random(999)
    for _ in range(85):
        cx = rng_w.uniform(40, 320)
        cy = rng_w.uniform(30, 200)
        dist_top = math.hypot((cx - 180) / 130, (cy - 120) / 90)
        if dist_top < 1.05:
            r = rng_w.uniform(18, 30)
            col_base = rng_w.choice([(25, 20, 20, 255), (35, 28, 26, 255), (15, 12, 12, 255)])
            d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col_base)
            d.arc([cx - r * 0.7, cy - r * 0.7, cx + r * 0.7, cy + r * 0.7], 30, 200, fill=(70, 58, 55, 255), width=3)
    return im


def render(g, carpeta):
    rng = random.Random(g["seed"])
    fondo_base = K.fondo_color((135, 115, 245, 255), (255, 185, 140, 255))
    dur = g["dur"]

    xs = [285, 795]
    head_y = 690
    body_y = 1360

    head1 = K.cabeza(g["c_prota"], alto=350)
    head2 = K.cabeza(g["c_rival"], alto=350)
    body1, neck_x1 = K.cuerpo_sin_cabeza(g["b_prota"], alto=940)
    body2, neck_x2 = K.cuerpo_sin_cabeza(g["b_rival"], alto=940)

    offset1 = body1.width / 2.0 - neck_x1
    offset2 = body2.width / 2.0 - neck_x2

    soap_img = _crear_jabon()
    shower_img = _crear_ducha()
    dumbbell_img = _crear_mancuerna()
    scissors_img = _crear_tijeras()
    chain_img = _crear_cadena()
    sunglasses_img = _crear_lentes()
    wig_img = _crear_peluca_rizada()

    mud_spots = [
        (rng.uniform(-160, 160), rng.uniform(600, 1550), rng.uniform(25, 55), rng.uniform(0.7, 1.0))
        for _ in range(38)
    ]

    bubbles = [
        (rng.uniform(-160, 160), rng.uniform(620, 1500), rng.uniform(16, 42))
        for _ in range(50)
    ]

    # Beat-synchronized event timeline matching 'trankity kankin' energy
    eventos = [
        (0.0, "whoosh", 0.7),
        (0.4, "golpe", 0.8),
        (1.5, "whoosh", 0.7),
        (1.8, "golpe", 0.9),
        (3.0, "whoosh", 0.8),
        (3.6, "boom", 1.0),
        (3.6, "golpe", 1.0),
        (4.7, "whoosh", 0.7),
        (5.4, "pluck", 0.9),
        (6.5, "whoosh", 0.7),
        (7.2, "ding", 1.0),
        (8.0, "whoosh", 0.7),
        (8.7, "ding", 0.9),
        (9.3, "whoosh", 0.8),
        (10.0, "boom", 0.9),
        (10.0, "tribuna", 0.9),
    ]

    def caida_suave(t_ini, dur_caida, y_fin, t):
        if t < t_ini:
            return -250
        u = min(1.0, (t - t_ini) / dur_caida)
        u_curva = math.sin(u * math.pi * 0.5)
        return -250 + u_curva * (y_fin - (-250))

    def cuadro(t):
        im = fondo_base.copy()
        draw = ImageDraw.Draw(im)

        prog_soap = min(1.0, max(0.0, (t - 0.2) / 1.3))
        prog_rinse = min(1.0, max(0.0, (t - 1.5) / 1.3))
        is_muscular = t >= 3.6
        prog_muscle_pop = min(1.0, max(0.0, (t - 3.6) / 0.35))
        is_bald = t >= 5.4
        has_chain = t >= 7.2
        has_glasses = t >= 8.7
        has_wig = t >= 10.0

        shake_y = math.sin((t - 3.6) * 35.0) * 14 * max(0.0, 1.0 - (t - 3.6) / 0.4) if (3.6 <= t < 4.1) else 0.0

        for k, x in enumerate(xs):
            body = body1 if k == 0 else body2
            head = head1 if k == 0 else head2
            off = offset1 if k == 0 else offset2

            scale_fit = 1.0 + 0.14 * K.suave(prog_muscle_pop) if is_muscular else 0.96
            K.pegar(im, body, x + off, body_y + shake_y, escala=scale_fit)
            K.pegar(im, head, x, head_y + shake_y)

            if not is_muscular:
                # Heavy/fat exaggerated overlay for the initial state
                belly_w, belly_h = 410, 340
                belly_top = body_y - 350
                draw.ellipse([x - belly_w / 2, belly_top, x + belly_w / 2, belly_top + belly_h],
                             fill=(210, 160, 125, 255), outline=(170, 120, 90, 255), width=6)
                draw.arc([x - belly_w / 2 + 25, belly_top + 40, x + belly_w / 2 - 25, belly_top + belly_h - 10],
                         30, 150, fill=(150, 105, 75, 255), width=8)
                draw.ellipse([x - 16, belly_top + belly_h * 0.52 - 8, x + 16, belly_top + belly_h * 0.52 + 10],
                             fill=(130, 85, 55, 255))
                draw.ellipse([x - 180, body_y - 500, x - 10, body_y - 360], fill=(210, 160, 125, 255))
                draw.ellipse([x + 10, body_y - 500, x + 180, body_y - 360], fill=(210, 160, 125, 255))

            if is_muscular:
                muscle_alpha = int(240 * K.suave(prog_muscle_pop))
                chest_y = body_y - 430 + shake_y
                draw.arc([x - 150, chest_y - 50, x - 10, chest_y + 40], 0, 180, fill=(120, 75, 45, muscle_alpha), width=6)
                draw.arc([x + 10, chest_y - 50, x + 150, chest_y + 40], 0, 180, fill=(120, 75, 45, muscle_alpha), width=6)
                for row in range(3):
                    abs_y = chest_y + 60 + row * 45
                    draw.rounded_rectangle([x - 70, abs_y, x - 10, abs_y + 36], radius=8,
                                           fill=(235, 180, 140, muscle_alpha), outline=(130, 80, 50, muscle_alpha), width=4)
                    draw.rounded_rectangle([x + 10, abs_y, x + 70, abs_y + 36], radius=8,
                                           fill=(235, 180, 140, muscle_alpha), outline=(130, 80, 50, muscle_alpha), width=4)
                draw.line([(x - 85, chest_y + 195), (x - 20, chest_y + 245)], fill=(130, 80, 50, muscle_alpha), width=5)
                draw.line([(x + 85, chest_y + 195), (x + 20, chest_y + 245)], fill=(130, 80, 50, muscle_alpha), width=5)

            if prog_rinse < 1.0:
                soap_y_limit = 580 + prog_soap * 950
                for bx, by, br, balpha in mud_spots:
                    mud_a = 1.0 if by >= soap_y_limit else max(0.0, 1.0 - (soap_y_limit - by) / 160.0)
                    mud_a *= (1.0 - prog_rinse)
                    if mud_a > 0.05:
                        alpha_val = int(230 * mud_a * balpha)
                        draw.ellipse([x + bx - br, by - br * 0.7, x + bx + br, by + br * 0.7],
                                     fill=(65, 38, 18, alpha_val))

            if 0.2 < t < 3.0:
                foam_alpha = min(1.0, (t - 0.2) / 0.7) * max(0.0, 1.0 - prog_rinse)
                if foam_alpha > 0.02:
                    water_push_y = prog_rinse * 420
                    for bx, by, br in bubbles:
                        cur_y = by + water_push_y
                        if cur_y < 1650 and by < 580 + prog_soap * 950:
                            draw.ellipse([x + bx - br, cur_y - br, x + bx + br, cur_y + br],
                                         fill=(255, 255, 255, int(225 * foam_alpha)),
                                         outline=(210, 230, 255, int(240 * foam_alpha)), width=3)

            if is_bald and not has_wig:
                scalp_y = head_y - 150 + shake_y
                draw.ellipse([x - 135, scalp_y, x + 135, scalp_y + 210],
                             fill=(225, 175, 140, 255), outline=(190, 140, 105, 255), width=4)
                draw.arc([x - 90, scalp_y + 15, x + 40, scalp_y + 110], 210, 310, fill=(255, 240, 225, 230), width=8)

            if has_chain:
                chain_settle_y = head_y + 165 + shake_y
                K.pegar(im, chain_img, x, chain_settle_y)

            if has_glasses:
                glasses_settle_y = head_y - 12 + shake_y
                K.pegar(im, sunglasses_img, x, glasses_settle_y)

            if has_wig:
                wig_settle_y = head_y - 95 + shake_y
                K.pegar(im, wig_img, x, wig_settle_y)

        if 0.0 <= t < 1.6:
            soap_drop_y = caida_suave(0.0, 0.4, 620, t)
            scrub_y = soap_drop_y + (t - 0.4) * 450 if t >= 0.4 else soap_drop_y
            scrub_x = math.sin(t * 20.0) * 80 if t >= 0.4 else 0
            for x in xs:
                K.pegar(im, soap_img, x + scrub_x, scrub_y, ang=math.sin(t * 18.0) * 15)

        if 1.3 <= t < 3.0:
            shower_drop_y = caida_suave(1.3, 0.35, 460, t)
            retract = K.suave(max(0.0, (t - 2.6) / 0.4)) * 600
            for x in xs:
                K.pegar(im, shower_img, x, shower_drop_y - retract)
                if 1.7 <= t < 2.8:
                    for s_i in range(8):
                        stream_x = x - 50 + s_i * 14
                        sy_start = shower_drop_y + 60
                        sy_end = sy_start + 750
                        draw.line([(stream_x, sy_start), (stream_x + (s_i - 3.5) * 4, sy_end)],
                                  fill=(140, 215, 255, 190), width=3)

        if 2.8 <= t < 4.0:
            db_drop_y = caida_suave(2.8, 0.8, head_y + 110, t)
            bounce = math.sin(max(0.0, t - 3.6) * 22.0) * 25 * max(0.0, 1.0 - (t - 3.6) / 0.4)
            for x in xs:
                K.pegar(im, dumbbell_img, x, db_drop_y + bounce)

        if 4.6 <= t < 5.6:
            sc_drop_y = caida_suave(4.6, 0.5, head_y - 40, t)
            snip_ang = math.sin(t * 30.0) * 12
            for x in xs:
                K.pegar(im, scissors_img, x, sc_drop_y, ang=snip_ang)
                if t >= 5.1:
                    for h_i in range(8):
                        hx = x + math.cos(t * 20.0 + h_i) * 110
                        hy = sc_drop_y + 80 + math.sin(t * 20.0 + h_i) * 60
                        draw.line([(hx, hy), (hx + 12, hy + 8)], fill=(30, 25, 25, 255), width=3)

        if 6.4 <= t < 7.4:
            chain_drop_y = caida_suave(6.4, 0.8, head_y + 165, t)
            for x in xs:
                K.pegar(im, chain_img, x, chain_drop_y)

        if 7.9 <= t < 8.9:
            glasses_drop_y = caida_suave(7.9, 0.8, head_y - 12, t)
            for x in xs:
                K.pegar(im, sunglasses_img, x, glasses_drop_y)

        if 9.1 <= t < 10.1:
            wig_drop_y = caida_suave(9.1, 0.8, head_y - 95, t)
            for x in xs:
                K.pegar(im, wig_img, x, wig_drop_y)

        if t < 1.3:
            K.texto(draw, (K.W / 2, 140), "GLOW UP CHALLENGE!", 68, color=(255, 255, 255))
        elif t >= 10.0:
            pulse = 1.0 + 0.08 * math.sin((t - 10.0) * 12.0)
            K.texto(draw, (K.W / 2, 160), "100% GLOW UP! 🔥", int(82 * pulse), color=(255, 225, 60))
            conf_rng = random.Random(int(t * 20))
            for _ in range(25):
                cx = conf_rng.uniform(60, K.W - 60)
                cy = conf_rng.uniform(220, 1600)
                sz = conf_rng.uniform(10, 22)
                col = conf_rng.choice([(255, 215, 0), (255, 80, 140), (80, 230, 255), (255, 255, 255)])
                draw.ellipse([cx - sz, cy - sz, cx + sz, cy + sz], fill=col)

        return im

    return K.grabar(g, carpeta, dur, cuadro, eventos)
