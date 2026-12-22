import math
import random
import colorsys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps
import kit as K

NOMBRE = "OUTFIT GLOW UP"
PERILLAS = {"dur": [7.0, 9.5]}
TITULOS = [
    "Beggar to King Glow Up: {n} vs {a}! 😱👑",
    "Can {n} and {a} reach max drip? 🧼🔥",
    "Help {n} transform into a Legend! ✨⚽",
    "Poor to Rich Drip Check: {n}! 👔🚀"
]

def guion(rng):
    gente = K.estrellas(rng, 2)
    cuerpos_list = K.cuerpos(rng, 2)
    dur = round(rng.uniform(*PERILLAS["dur"]), 1)
    return {
        "nombre": gente[0][1],
        "otros": [gente[1][1]],
        "dur": dur,
        "claves": [gente[0][0], gente[1][0]],
        "cuerpos": [c[0] for c in cuerpos_list],
        "seed": rng.random()
    }

def make_dirty(img):
    enhancer = ImageEnhance.Color(img)
    dirty = enhancer.enhance(0.25)
    enhancer_b = ImageEnhance.Brightness(dirty)
    return enhancer_b.enhance(0.6)

def draw_sunburst(draw, cx, cy, radius, num_rays=12, angle_offset=0.0):
    for i in range(num_rays):
        ang1 = angle_offset + i * (2 * math.pi / num_rays)
        ang2 = angle_offset + (i + 0.5) * (2 * math.pi / num_rays)
        p1 = (cx, cy)
        p2 = (cx + radius * math.cos(ang1), cy + radius * math.sin(ang1))
        p3 = (cx + radius * math.cos(ang2), cy + radius * math.sin(ang2))
        draw.polygon([p1, p2, p3], fill=(255, 215, 0, 40))

def draw_crown(draw, x, y, size=90):
    w, h = size, int(size * 0.7)
    pts = [
        (x - w // 2, y + h // 2),
        (x - w // 2, y - h // 3),
        (x - w // 4, y + h // 6),
        (x, y - h // 2),
        (x + w // 4, y + h // 6),
        (x + w // 2, y - h // 3),
        (x + w // 2, y + h // 2)
    ]
    draw.polygon(pts, fill=(255, 215, 0), outline=(230, 140, 0))
    for px, py in [(x - w // 2, y - h // 3), (x, y - h // 2), (x + w // 2, y - h // 3)]:
        draw.ellipse((px - 8, py - 8, px + 8, py + 8), fill=(255, 50, 50))

def render(g, carpeta):
    rng = random.Random(g["seed"])
    bg = K.fondo(rng)
    dur = g["dur"]
    
    cabeza_a = K.cabeza(g["claves"][0], alto=280)
    cabeza_b = K.cabeza(g["claves"][1], alto=280)
    
    body_key_a = g["cuerpos"][0]
    body_key_b = g["cuerpos"][1]
    
    body_clean_a, _ = K.cuerpo_sin_cabeza(body_key_a, alto=800)
    body_clean_b, _ = K.cuerpo_sin_cabeza(body_key_b, alto=800)
    
    body_dirty_a = make_dirty(body_clean_a)
    body_dirty_b = make_dirty(body_clean_b)
    
    t_soap = 2.0
    t_suit = 4.5
    
    eventos = [
        (0.0, "silbato", 0.6),
        (t_soap, "pluck", 0.9),
        (t_soap + 0.2, "ding", 0.9),
        (t_suit, "whoosh", 0.9),
        (t_suit + 0.3, "boom", 1.0),
        (t_suit + 0.3, "tribuna", 0.8)
    ]
    
    def cuadro(t):
        im = bg.copy()
        draw = ImageDraw.Draw(im)
        
        stage = 0 if t < t_soap else (1 if t < t_suit else 2)
        
        pos_a_x, pos_b_x = 300, 780
        
        if stage == 2:
            sunburst_layer = Image.new("RGBA", (K.W, K.H), (0, 0, 0, 0))
            sd = ImageDraw.Draw(sunburst_layer)
            draw_sunburst(sd, K.W // 2, 900, 1200, num_rays=16, angle_offset=t * 0.8)
            im = Image.alpha_composite(im, sunburst_layer)
            draw = ImageDraw.Draw(im)
        
        shake = math.sin(t * 20) * 6 if stage == 0 else 0
        bounce = abs(math.sin(t * 8)) * 30 if stage == 2 else 0
        base_y = 1100 - shake - bounce
        
        if stage == 0:
            curr_body_a, curr_body_b = body_dirty_a, body_dirty_b
        elif stage == 1:
            curr_body_a, curr_body_b = body_clean_a, body_clean_b
        else:
            curr_body_a, curr_body_b = body_clean_a, body_clean_b
            
        K.pegar(im, curr_body_a, pos_a_x, base_y)
        K.pegar(im, curr_body_b, pos_b_x, base_y)
        
        head_y = base_y - 340
        rot_a = math.sin(t * 5) * (8 if stage == 0 else 4)
        rot_b = -math.sin(t * 5) * (8 if stage == 0 else 4)
        
        K.pegar(im, cabeza_a, pos_a_x, head_y, ang=rot_a)
        K.pegar(im, cabeza_b, pos_b_x, head_y, ang=rot_b)
        
        if stage == 1:
            for i in range(12):
                bx = pos_a_x + math.sin(t * 6 + i) * 120
                by = head_y + 100 + math.cos(t * 4 + i) * 200
                draw.ellipse((bx - 15, by - 15, bx + 15, by + 15), fill=(255, 255, 255, 180), outline=(200, 230, 255))
                bx2 = pos_b_x + math.sin(t * 7 + i) * 120
                by2 = head_y + 100 + math.cos(t * 5 + i) * 200
                draw.ellipse((bx2 - 15, by2 - 15, bx2 + 15, by2 + 15), fill=(255, 255, 255, 180), outline=(200, 230, 255))
        
        if stage == 2:
            draw_crown(draw, pos_a_x, head_y - 150, size=100)
            draw_crown(draw, pos_b_x, head_y - 150, size=100)
            
            for i in range(8):
                sx = K.W // 2 + math.cos(t * 3 + i) * 350
                sy = 700 + math.sin(t * 4 + i) * 350
                K.pegar(im, K.pelota(70, ang=t * 100, skin="champions"), sx, sy)
        
        K.texto(draw, (K.W // 2, 160), "GLOW UP CHALLENGE", 72, color=(255, 230, 0))
        
        steps = ["1. CLEAN 🧼", "2. DRIP 👔", "3. KING 👑"]
        for idx, st in enumerate(steps):
            cx = 240 + idx * 300
            cy = 270
            active = (stage >= idx)
            col = (50, 255, 50) if active else (180, 180, 180)
            K.texto(draw, (cx, cy), st, 36, color=col)
            if active:
                K.texto(draw, (cx, cy + 45), "✅", 35)
        
        if stage == 0:
            K.texto(draw, (K.W // 2, 450), "PLEASE HELP US! 😭", 75, color=(255, 80, 80))
            K.pegar(im, K.pelota(100, ang=t * 50), K.W // 2, 600)
        elif stage == 1:
            K.texto(draw, (K.W // 2, 450), "WASHING... 🧼✨", 80, color=(100, 220, 255))
        else:
            K.texto(draw, (K.W // 2, 450), "MAXIMUM DRIP! 👑🔥", 88, color=(255, 215, 0))
            
        return im

    return K.grabar(g, carpeta, dur, cuadro, eventos)
