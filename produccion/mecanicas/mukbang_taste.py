import math
import random
from PIL import Image, ImageDraw
import kit as K

NOMBRE = "MUKBANG TASTE TEST"
PERILLAS = {"dur": [9.0, 12.0]}
TITULOS = [
    "{n} TASTES WEIRD COMBOS! 🍫🌶️",
    "MUKBANG TASTE TEST: {n} vs {a} 🤢",
    "WHO SURVIVES THE FOOD CHALLENGE? {n} 🍫"
]

def draw_food_icon(kind):
    im = Image.new("RGBA", (220, 220), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if kind == 0:
        d.rectangle([30, 70, 130, 170], fill=(101, 67, 33), outline=(255, 255, 255), width=4)
        d.rectangle([40, 80, 120, 120], fill=(139, 90, 43))
        d.ellipse([100, 40, 170, 110], fill=(210, 180, 140), outline=(100, 80, 50), width=4)
        d.ellipse([130, 20, 180, 70], fill=(210, 180, 140))
    elif kind == 1:
        d.ellipse([30, 60, 150, 160], fill=(50, 205, 50), outline=(255, 255, 255), width=5)
        d.polygon([(90, 20), (140, 70), (70, 80)], fill=(34, 139, 34))
        d.polygon([(140, 30), (180, 100), (120, 90)], fill=(255, 69, 0))
    else:
        d.ellipse([40, 40, 160, 160], fill=(255, 215, 0), outline=(255, 255, 255), width=6)
        d.polygon([(100, 10), (125, 70), (190, 70), (140, 110), (160, 170), (100, 130), (40, 170), (60, 110), (10, 70), (75, 70)], fill=(255, 240, 150))
    return im

def draw_reaction_badge(is_good):
    im = Image.new("RGBA", (220, 220), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if is_good:
        d.ellipse([10, 10, 210, 210], fill=(46, 204, 113), outline=(255, 255, 255), width=8)
        d.line([(50, 110), (90, 150), (170, 70)], fill=(255, 255, 255), width=24)
    else:
        d.ellipse([10, 10, 210, 210], fill=(231, 76, 60), outline=(255, 255, 255), width=8)
        d.line([(60, 60), (160, 160)], fill=(255, 255, 255), width=24)
        d.line([(160, 60), (60, 160)], fill=(255, 255, 255), width=24)
    return im

def guion(rng):
    gente = K.estrellas(rng, 3)
    dur = float(round(rng.uniform(*PERILLAS["dur"]), 1))
    items = [
        {"name": "CHOCO + GINGER", "good": True, "icon": 0},
        {"name": "CHOCO + WASABI", "good": False, "icon": 1},
        {"name": "GOLDEN MYSTERY", "good": True, "icon": 2}
    ]
    return {
        "nombre": gente[0][1],
        "otros": [n for _, n in gente[1:]],
        "dur": dur,
        "claves": [c for c, _ in gente],
        "nombres": [n for _, n in gente],
        "items": items,
        "fondo_seed": rng.random()
    }

def render(g, carpeta):
    rng = random.Random(g["fondo_seed"])
    bg = K.fondo(rng)
    dur = g["dur"]
    claves = g["claves"]
    nombres = g["nombres"]
    items = g["items"]
    slot_dur = dur / 3.0

    eventos = [(0.0, "silbato", 0.5)]
    for i in range(3):
        t0 = i * slot_dur
        eventos.append((t0 + 0.1, "whoosh", 0.7))
        eventos.append((t0 + 0.8, "pluck", 0.8))
        eventos.append((t0 + 1.1, "golpe", 0.9))
        eventos.append((t0 + 1.4, "pluck", 0.8))
        if items[i]["good"]:
            eventos.append((t0 + 2.0, "ding", 1.0))
            if i == 2:
                eventos.append((t0 + 2.1, "boom", 0.8))
                eventos.append((t0 + 2.1, "tribuna", 0.8))
        else:
            eventos.append((t0 + 2.0, "boom", 1.0))

    heads = [K.cabeza(c, alto=480) for c in claves]
    food_icons = [draw_food_icon(it["icon"]) for it in items]
    good_badge = draw_reaction_badge(True)
    bad_badge = draw_reaction_badge(False)

    def cuadro(t):
        im = bg.copy()
        draw = ImageDraw.Draw(im)

        K.texto(draw, (K.W / 2, 160), "TASTE TEST CHALLENGE", 72, (255, 230, 0))

        idx = min(2, int(t / slot_dur))
        local_t = t - idx * slot_dur
        norm_t = min(1.0, max(0.0, local_t / slot_dur))

        head_img = heads[idx]
        player_name = nombres[idx]
        item_data = items[idx]
        food_img = food_icons[idx]

        hx, hy = K.W / 2, 1150
        chew_offset_y = 0
        head_scale = 1.0
        head_rot = 0
        mouth_open = False

        if norm_t < 0.35:
            u = K.suave(norm_t / 0.35)
            food_x = K.W / 2
            food_y = 400 + (hy - 150 - 400) * u
            food_scale = 1.0
            if norm_t > 0.25:
                mouth_open = True
        elif norm_t < 0.7:
            chew_progress = (norm_t - 0.35) / 0.35
            chew_offset_y = math.sin(chew_progress * math.pi * 12) * 18
            mouth_open = math.sin(chew_progress * math.pi * 12) > 0
            food_x, food_y = K.W / 2, hy - 80
            food_scale = max(0.0, 0.8 - (chew_progress * 0.8))
        else:
            react_progress = (norm_t - 0.7) / 0.3
            food_scale = 0.0
            food_x, food_y = K.W / 2, hy
            if item_data["good"]:
                head_scale = 1.0 + math.sin(react_progress * math.pi * 4) * 0.12
                head_rot = math.sin(react_progress * math.pi * 3) * 6
            else:
                hx += math.sin(react_progress * math.pi * 16) * 25
                head_rot = math.sin(react_progress * math.pi * 8) * 15
                chew_offset_y = 20

        K.pegar(im, head_img, hx, hy + chew_offset_y, ang=head_rot, escala=head_scale)

        if mouth_open and norm_t < 0.7:
            m_im = Image.new("RGBA", (140, 70), (0, 0, 0, 0))
            m_draw = ImageDraw.Draw(m_im)
            m_draw.ellipse([10, 10, 130, 60], fill=(40, 10, 10))
            K.pegar(im, m_im, hx, hy + 80 + chew_offset_y)

        if food_scale > 0.01:
            K.pegar(im, food_img, food_x, food_y, escala=food_scale)

        K.texto(draw, (K.W / 2, 1550), player_name.upper(), 80, (255, 255, 255))
        K.texto(draw, (K.W / 2, 1640), item_data["name"], 54, (255, 215, 0))

        if norm_t >= 0.7:
            badge = good_badge if item_data["good"] else bad_badge
            badge_u = K.suave(min(1.0, (norm_t - 0.7) / 0.15))
            K.pegar(im, badge, K.W / 2 + 260, hy - 180, escala=badge_u * 1.2)

            if not item_data["good"]:
                K.texto(draw, (K.W / 2, 850), "SPIT IT OUT! 🤮", 88, (255, 50, 50))
            else:
                K.texto(draw, (K.W / 2, 850), "DELICIOUS! 😋", 88, (50, 255, 100))

        for i in range(3):
            dot_x = K.W / 2 - 120 + i * 120
            dot_color = (255, 215, 0) if i == idx else (150, 150, 150)
            draw.ellipse([dot_x - 18, 250 - 18, dot_x + 18, 250 + 18], fill=dot_color, outline=(0, 0, 0), width=3)

        return im

    return K.grabar(g, carpeta, dur, cuadro, eventos)
