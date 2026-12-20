"""Pneumatic chair showdown: slapstick physical comedy with dramatic rage close-up, revenge unpluggings, and king lounge finish."""
import math
import random
from PIL import Image, ImageDraw
import kit as K

NOMBRE = "POP CHAIR SHOWDOWN"
PERILLAS = {"dur": [11.0, 12.0]}
TITULOS = [
    "{n} TAKES REVENGE! 💥💨",
    "{n} vs {a}: The Inflatable Chair War! 😱",
    "Never prank {n} like this! 👑😂",
    "{n} refuses to stay down! 🚀⚽"
]

def guion(rng):
    gente = K.estrellas(rng, 3)
    dur = round(rng.uniform(*PERILLAS["dur"]), 1)
    return {
        "nombre": gente[0][1],
        "otros": [gente[1][1], gente[2][1]],
        "claves": [gente[0][0], gente[1][0], gente[2][0]],
        "dur": dur,
        "fondo": rng.random()
    }

def _dibuja_cilindro(im, cx, base_y, h, color_rgb, shade_rgb, valve_x_off=140, valve_open=False, t_valve=0.0, is_throne=False):
    draw = ImageDraw.Draw(im, "RGBA")
    rx = 185 if is_throne else 140
    ry = 55 if is_throne else 46
    top_y = base_y - h
    x0, x1 = cx - rx, cx + rx
    draw.rectangle([x0, top_y, x1, base_y], fill=shade_rgb + (255,))
    draw.ellipse([x0, base_y - ry, x1, base_y + ry], fill=shade_rgb + (255,))
    grad_steps = 14
    for i in range(grad_steps):
        u = i / float(grad_steps)
        gx0 = cx - rx + u * (2 * rx)
        gx1 = cx - rx + (u + 1.0 / grad_steps) * (2 * rx)
        highlight = math.sin(u * math.pi)
        cr = min(255, int(color_rgb[0] * (0.65 + 0.38 * highlight)))
        cg = min(255, int(color_rgb[1] * (0.65 + 0.38 * highlight)))
        cb = min(255, int(color_rgb[2] * (0.65 + 0.38 * highlight)))
        draw.rectangle([gx0, top_y, gx1, base_y], fill=(cr, cg, cb, 255))
    top_col = (
        min(255, int(color_rgb[0] * 1.25)),
        min(255, int(color_rgb[1] * 1.25)),
        min(255, int(color_rgb[2] * 1.25)),
        255
    )
    draw.ellipse([x0, top_y - ry, x1, top_y + ry], fill=top_col, outline=(255, 255, 255, 180), width=4)
    if is_throne and h > 200:
        back_h = int(h * 0.45)
        draw.ellipse([cx - rx * 0.9, top_y - back_h - 40, cx + rx * 0.9, top_y + 40], fill=color_rgb + (255,), outline=(255, 255, 255, 200), width=5)
    vx = cx + valve_x_off
    vy = top_y + h * 0.5
    draw.rectangle([vx - 14, vy - 14, vx + 14, vy + 14], fill=(35, 35, 40, 255))
    draw.ellipse([vx - 10, vy - 10, vx + 10, vy + 10], fill=(220, 30, 30, 255))
    if valve_open:
        for k in range(6):
            dist = 30 + ((t_valve * 280 + k * 35) % 120)
            ang = -0.5 + k * 0.2 + math.sin(t_valve * 25 + k) * 0.15
            px = vx + (1 if valve_x_off >= 0 else -1) * (math.cos(ang) * dist + 15)
            py = vy + math.sin(ang) * dist
            rad = 8 + (dist / 120.0) * 18
            alpha = int(190 * (1.0 - dist / 120.0))
            draw.ellipse([px - rad, py - rad, px + rad, py + rad], fill=(255, 255, 255, alpha))

def _dibuja_cuerpo_sentado(draw, cx, cy, kit_col, is_begging=False, leg_kick=0.0):
    draw.rectangle([cx - 55, cy - 10, cx + 55, cy + 85], fill=kit_col + (255,))
    draw.line([cx - 55, cy + 5, cx - 20, cy + 30], fill=(255, 255, 255, 255), width=10)
    draw.rectangle([cx - 50, cy + 80, cx + 50, cy + 120], fill=(240, 240, 240, 255))
    k_off = math.sin(leg_kick * 10) * 15
    draw.line([cx - 30, cy + 115, cx - 40 + k_off, cy + 175], fill=(30, 40, 110, 255), width=20)
    draw.line([cx + 30, cy + 115, cx + 40 - k_off, cy + 175], fill=(30, 40, 110, 255), width=20)
    draw.ellipse([cx - 55 + k_off, cy + 165, cx - 25 + k_off, cy + 190], fill=(255, 255, 255, 255))
    draw.ellipse([cx + 25 - k_off, cy + 165, cx + 55 - k_off, cy + 190], fill=(255, 255, 255, 255))
    if is_begging:
        wave = math.sin(leg_kick * 18) * 20
        draw.line([cx - 45, cy + 20, cx - 90 + wave, cy - 50], fill=kit_col + (255,), width=20)
        draw.line([cx + 45, cy + 20, cx + 90 - wave, cy - 50], fill=kit_col + (255,), width=20)
        draw.ellipse([cx - 105 + wave, cy - 70, cx - 75 + wave, cy - 40], fill=(235, 185, 150, 255))
        draw.ellipse([cx + 75 - wave, cy - 70, cx + 105 - wave, cy - 40], fill=(235, 185, 150, 255))
    else:
        draw.line([cx - 45, cy + 20, cx - 70, cy + 75], fill=kit_col + (255,), width=18)
        draw.line([cx + 45, cy + 20, cx + 70, cy + 75], fill=kit_col + (255,), width=18)
        draw.ellipse([cx - 80, cy + 65, cx - 60, cy + 85], fill=(235, 185, 150, 255))
        draw.ellipse([cx + 60, cy + 65, cx + 80, cy + 85], fill=(235, 185, 150, 255))

def _dibuja_cuerpo_patas_arriba(draw, cx, cy, kit_col, t_kick=0.0):
    draw.ellipse([cx - 65, cy + 10, cx + 65, cy + 70], fill=kit_col + (255,))
    draw.rectangle([cx - 45, cy - 25, cx + 45, cy + 15], fill=(240, 240, 240, 255))
    kick_l = math.sin(t_kick * 14) * 22
    kick_r = math.cos(t_kick * 14) * 22
    draw.line([cx - 30, cy - 20, cx - 45 + kick_l, cy - 140], fill=(25, 30, 95, 255), width=24)
    draw.line([cx + 30, cy - 20, cx + 45 + kick_r, cy - 140], fill=(25, 30, 95, 255), width=24)
    draw.ellipse([cx - 62 + kick_l, cy - 165, cx - 28 + kick_l, cy - 135], fill=(255, 255, 255, 255))
    draw.ellipse([cx + 28 + kick_r, cy - 165, cx + 62 + kick_r, cy - 135], fill=(255, 255, 255, 255))
    draw.line([cx - 60, cy + 40, cx - 110, cy + 60], fill=kit_col + (255,), width=18)
    draw.line([cx + 60, cy + 40, cx + 110, cy + 60], fill=kit_col + (255,), width=18)

def _dibuja_cuerpo_caminando(draw, cx, cy, kit_col, t_walk, facing_left=True):
    sign = -1 if facing_left else 1
    draw.rectangle([cx - 45, cy - 10, cx + 45, cy + 80], fill=kit_col + (255,))
    draw.rectangle([cx - 40, cy + 75, cx + 40, cy + 110], fill=(240, 240, 240, 255))
    stride = math.sin(t_walk * 12) * 45
    draw.line([cx - 15, cy + 105, cx + stride * sign, cy + 185], fill=(25, 30, 95, 255), width=22)
    draw.line([cx + 15, cy + 105, cx - stride * sign, cy + 185], fill=(25, 30, 95, 255), width=22)
    draw.ellipse([cx + stride * sign - 18, cy + 175, cx + stride * sign + 18, cy + 195], fill=(255, 255, 255, 255))
    draw.ellipse([cx - stride * sign - 18, cy + 175, cx - stride * sign + 18, cy + 195], fill=(255, 255, 255, 255))
    arm_sw = math.sin(t_walk * 12) * 35
    draw.line([cx + 35 * sign, cy + 15, cx + (50 + arm_sw) * sign, cy + 70], fill=kit_col + (255,), width=18)
    draw.line([cx - 35 * sign, cy + 15, cx - (50 - arm_sw) * sign, cy + 70], fill=kit_col + (255,), width=18)

def _dibuja_cuerpo_boss(draw, cx, cy, kit_col, t_boss):
    draw.ellipse([cx - 65, cy - 20, cx + 65, cy + 75], fill=kit_col + (255,))
    draw.line([cx - 50, cy + 5, cx - 100, cy - 40], fill=kit_col + (255,), width=22)
    draw.line([cx - 100, cy - 40, cx - 40, cy - 75], fill=(235, 185, 150, 255), width=18)
    draw.line([cx + 50, cy + 5, cx + 100, cy - 40], fill=kit_col + (255,), width=22)
    draw.line([cx + 100, cy - 40, cx + 40, cy - 75], fill=(235, 185, 150, 255), width=18)
    draw.rectangle([cx - 50, cy + 65, cx + 50, cy + 100], fill=(240, 240, 240, 255))
    draw.line([cx - 25, cy + 95, cx - 45, cy + 165], fill=(25, 30, 95, 255), width=22)
    draw.line([cx + 25, cy + 95, cx - 10, cy + 150], fill=(25, 30, 95, 255), width=22)
    draw.ellipse([cx - 60, cy + 155, cx - 30, cy + 175], fill=(255, 255, 255, 255))
    draw.ellipse([cx - 25, cy + 140, cx + 5, cy + 160], fill=(255, 255, 255, 255))

def render(g, carpeta):
    rng = random.Random(g["fondo"])
    bg = K.fondo(rng)
    dur = g["dur"]
    cyl_colors = [
        ((255, 20, 130), (180, 10, 85)),
        ((25, 210, 80), (15, 140, 45)),
        ((15, 145, 255), (8, 95, 185))
    ]
    kit_colors = [(190, 25, 25), (25, 35, 140), (20, 20, 25)]
    cabezas = [K.cabeza(c, 240) for c in g["claves"]]
    cabeza_zoom = K.cabeza(g["claves"][0], 520)
    H_FULL = 460
    H_FLAT = 60
    H_WIN = 580
    t_jump = 0.8
    t_land = 1.7
    t_rage_start = 2.1
    t_rage_end = 4.0
    t_walk1_start = 4.0
    t_pop1 = 5.4
    t_walk2_start = 6.2
    t_pop2 = 7.7
    t_walk_back = 8.3
    t_boss_sit = 9.2
    t_win_start = 9.8
    eventos = [
        (0.1, "silbato", 0.7),
        (t_jump, "whoosh", 0.9),
        (t_land, "boom", 1.0),
        (t_land + 0.05, "golpe", 1.0),
        (t_rage_start + 0.3, "boom", 0.9),
        (t_pop1, "pluck", 1.0),
        (t_pop1 + 0.05, "whoosh", 0.9),
        (t_pop2, "pluck", 1.0),
        (t_pop2 + 0.05, "whoosh", 0.9),
        (t_win_start, "whoosh", 1.0),
        (t_win_start + 0.6, "boom", 0.8),
        (t_win_start + 0.8, "tribuna", 1.0)
    ]

    def get_h(idx, t):
        if idx == 0:
            if t < t_land:
                return H_FULL
            elif t < t_land + 0.25:
                u = (t - t_land) / 0.25
                return H_FULL + (H_FLAT - H_FULL) * K.suave(u)
            elif t < t_win_start:
                return H_FLAT
            else:
                u = min(1.0, (t - t_win_start) / 1.2)
                bounce = math.sin(u * math.pi * 3.5) * (1.0 - u) * 40
                return H_FLAT + (H_WIN - H_FLAT) * K.suave(u) + bounce
        elif idx == 1:
            if t < t_pop1:
                return H_FULL
            elif t < t_pop1 + 0.28:
                u = (t - t_pop1) / 0.28
                return H_FULL + (H_FLAT - H_FULL) * K.suave(u)
            else:
                return H_FLAT
        else:
            if t < t_pop2:
                return H_FULL
            elif t < t_pop2 + 0.28:
                u = (t - t_pop2) / 0.28
                return H_FULL + (H_FLAT - H_FULL) * K.suave(u)
            else:
                return H_FLAT

    def get_protag_pos(t):
        if t < t_jump:
            return 540, 1420 - H_FULL, "sit"
        elif t < t_land:
            u = (t - t_jump) / (t_land - t_jump)
            arc = math.sin(u * math.pi) * 380
            return 540, 1420 - H_FULL - arc, "jump"
        elif t < t_walk1_start:
            return 540, 1420 - H_FLAT + 20, "down"
        elif t < t_walk2_start:
            u = min(1.0, (t - t_walk1_start) / (t_pop1 - t_walk1_start))
            px = 540 + (380 - 540) * K.suave(u)
            return px, 1260, "walk_left"
        elif t < t_walk_back:
            u = min(1.0, (t - t_walk2_start) / (t_pop2 - t_walk2_start))
            px = 380 + (700 - 380) * K.suave(u)
            return px, 1260, "walk_right"
        elif t < t_boss_sit:
            u = min(1.0, (t - t_walk_back) / (t_boss_sit - t_walk_back))
            px = 700 + (540 - 700) * K.suave(u)
            return px, 1260, "walk_left"
        else:
            h_curr = get_h(0, t)
            return 540, 1420 - h_curr, "boss"

    def cuadro(t):
        im = bg.copy()
        draw = ImageDraw.Draw(im, "RGBA")
        if t_rage_start <= t < t_rage_end:
            dt = t - t_rage_start
            shake_x = math.sin(dt * 65) * 12
            shake_y = math.cos(dt * 65) * 12
            draw.rectangle([0, 0, K.W, K.H], fill=(180, 20, 20, 80))
            for r in range(12):
                ang = r * (math.pi / 6) + dt * 2
                lx = 540 + math.cos(ang) * 900
                ly = 960 + math.sin(ang) * 900
                draw.line([540, 960, lx, ly], fill=(255, 60, 60, 90), width=18)
            K.pegar(im, cabeza_zoom, 540 + shake_x, 900 + shake_y, ang=math.sin(dt * 40) * 6, escala=1.15 + math.sin(dt * 15) * 0.08)
            K.texto(draw, (540, 420), f"{g['nombre'].upper()} IS FURIOUS!", 88, (255, 40, 40))
            K.texto(draw, (540, 530), "🤬 AAAAARRRGH!! 💥", 96, (255, 230, 0))
            return im
        for i in [1, 2]:
            cx = 240 if i == 1 else 840
            h = get_h(i, t)
            col, shade = cyl_colors[i]
            v_open = (i == 1 and t_pop1 <= t < t_pop1 + 1.2) or (i == 2 and t_pop2 <= t < t_pop2 + 1.2)
            tv = (t - t_pop1) if i == 1 else (t - t_pop2)
            v_xoff = 135 if i == 1 else -135
            _dibuja_cilindro(im, cx, 1420, h, col, shade, valve_x_off=v_xoff, valve_open=v_open, t_valve=tv)
            cy = 1420 - h
            head_x, head_y = cx, cy - 35
            if (i == 1 and t >= t_pop1) or (i == 2 and t >= t_pop2):
                t_k = t - (t_pop1 if i == 1 else t_pop2)
                _dibuja_cuerpo_patas_arriba(draw, cx, 1370, kit_colors[i], t_kick=t_k)
                head_x, head_y = cx, 1410
                head_ang = 25 if i == 1 else -25
                K.pegar(im, cabezas[i], head_x, head_y, ang=head_ang, escala=0.88)
                for s_i in range(3):
                    sa = t * 6 + s_i * (math.pi * 2 / 3)
                    draw.ellipse([head_x + math.cos(sa) * 65 - 8, head_y - 80 + math.sin(sa) * 25 - 8, head_x + math.cos(sa) * 65 + 8, head_y - 80 + math.sin(sa) * 25 + 8], fill=(255, 235, 50, 255))
            else:
                is_beg = (i == 2 and 6.0 <= t < t_pop2)
                _dibuja_cuerpo_sentado(draw, cx, cy, kit_colors[i], is_begging=is_beg, leg_kick=t)
                K.pegar(im, cabezas[i], head_x, head_y, ang=math.sin(t * 15) * (8 if is_beg else 2), escala=1.0)
                if is_beg:
                    K.texto(draw, (cx, head_y - 120), "NO PLEASE! 😭", 48, (255, 255, 255))
        p_x, p_y, mode = get_protag_pos(t)
        h_p = get_h(0, t)
        v_open_p = (t_land <= t < t_land + 0.8)
        is_throne = (t >= t_win_start)
        _dibuja_cilindro(im, 540, 1420, h_p, cyl_colors[0][0], cyl_colors[0][1], valve_x_off=140, valve_open=v_open_p, t_valve=(t - t_land), is_throne=is_throne)
        if mode == "sit":
            _dibuja_cuerpo_sentado(draw, p_x, p_y, kit_colors[0], is_begging=False, leg_kick=0.0)
            K.pegar(im, cabezas[0], p_x, p_y - 35, ang=0, escala=1.0)
        elif mode == "jump":
            draw.rectangle([p_x - 50, p_y - 10, p_x + 50, p_y + 80], fill=kit_colors[0] + (255,))
            draw.rectangle([p_x - 45, p_y + 75, p_x + 45, p_y + 110], fill=(240, 240, 240, 255))
            draw.line([p_x - 30, p_y + 105, p_x - 55, p_y + 175], fill=(25, 30, 95, 255), width=22)
            draw.line([p_x + 30, p_y + 105, p_x + 55, p_y + 175], fill=(25, 30, 95, 255), width=22)
            draw.line([p_x - 45, p_y + 20, p_x - 85, p_y - 30], fill=kit_colors[0] + (255,), width=20)
            draw.line([p_x + 45, p_y + 20, p_x + 85, p_y - 30], fill=kit_colors[0] + (255,), width=20)
            K.pegar(im, cabezas[0], p_x, p_y - 45, ang=math.sin(t * 18) * 12, escala=1.12)
        elif mode == "down":
            _dibuja_cuerpo_patas_arriba(draw, p_x, p_y + 20, kit_colors[0], t_kick=t)
            K.pegar(im, cabezas[0], p_x, p_y + 60, ang=15, escala=0.95)
        elif mode in ("walk_left", "walk_right"):
            facing_l = (mode == "walk_left")
            _dibuja_cuerpo_caminando(draw, p_x, p_y, kit_colors[0], t_walk=t, facing_left=facing_l)
            head_rot = -10 if facing_l else 10
            K.pegar(im, cabezas[0], p_x, p_y - 35, ang=head_rot, escala=1.05)
        elif mode == "boss":
            _dibuja_cuerpo_boss(draw, p_x, p_y, kit_colors[0], t_boss=t)
            K.pegar(im, cabezas[0], p_x, p_y - 35, ang=math.sin(t * 4) * 5, escala=1.15)
            if t >= t_win_start + 0.5:
                K.texto(draw, (p_x, p_y - 170), "👑", 120)
        if t < 0.8:
            K.texto(draw, (540, 220), "3... 2... 1... JUMP! 🚀", 82)
        elif t < 2.1:
            K.texto(draw, (540, 220), "BOOOOOOM!! 💥😱", 96, (255, 45, 45))
        elif t < 5.4:
            K.texto(draw, (540, 220), f"PAYBACK TIME FOR {g['otros'][0].upper()}! 😈", 66, (255, 230, 0))
        elif t < 7.7:
            K.texto(draw, (540, 220), f"YOU'RE NEXT {g['otros'][1].upper()}! 😂", 72, (0, 255, 220))
        elif t < 9.8:
            K.texto(draw, (540, 220), "INFLATE THE THRONE! 🚀👑", 76, (255, 240, 50))
        else:
            K.texto(draw, (540, 190), f"{g['nombre'].upper()} IS THE KING! 👑", 92, (255, 215, 0))
            K.texto(draw, (540, 300), "NEVER MESS WITH HIM! 🔥⚽", 68, (255, 255, 255))
        return im

    return K.grabar(g, carpeta, dur, cuadro, eventos)
