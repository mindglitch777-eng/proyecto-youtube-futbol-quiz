import math
import random
from PIL import ImageDraw
import kit as K

NOMBRE = "CANDY PULL MYSTERY"
PERILLAS = {"dur": [6.5, 9.0]}
TITULOS = [
    "Who pulls the giant candy? {n} vs {a} 🍬",
    "Mystery candy pull challenge: {n}, {a} or {b}? 🍭",
    "{n} pulled the ultimate sweet reward! 😱"
]

def guion(rng):
    gente = K.estrellas(rng, 3)
    dur = round(rng.uniform(*PERILLAS["dur"]), 1)
    return {
        "nombre": gente[0][1],
        "otros": [n for _, n in gente[1:]],
        "dur": dur,
        "claves": [c for c, _ in gente],
        "fondo_seed": rng.random()
    }

def draw_candy_string(draw, p1, p2, color, thickness=16, stretch=0.0):
    x1, y1 = p1
    x2, y2 = p2
    mid_x = (x1 + x2) / 2 + math.sin(stretch * math.pi * 4) * (25 * stretch)
    mid_y = (y1 + y2) / 2
    pts = []
    steps = 20
    for i in range(steps + 1):
        t = i / steps
        bx = (1 - t)**2 * x1 + 2 * (1 - t) * t * mid_x + t**2 * x2
        by = (1 - t)**2 * y1 + 2 * (1 - t) * t * mid_y + t**2 * y2
        pts.append((bx, by))
    for i in range(len(pts) - 1):
        draw.line([pts[i], pts[i+1]], fill=color, width=thickness)

def render(g, carpeta):
    rng = random.Random(g["fondo_seed"])
    bg = K.fondo(rng)
    dur = g["dur"]
    claves = g["claves"]
    caras = [K.cabeza(c, 270) for c in claves]
    
    pos_x = [260, 820, 540]
    slot_x = [280, 800, 540]
    box_top_y = 1250
    box_rect = (140, box_top_y, 940, 1860)
    
    t1 = dur / 3.0
    t2 = 2.0 * dur / 3.0
    
    eventos = [
        (0.1, "pluck", 0.7),
        (t1 * 0.75, "ding", 0.8),
        (t1 + 0.1, "pluck", 0.7),
        (t2 * 0.85, "ding", 0.8),
        (t2 + 0.1, "pluck", 0.9),
        (dur - 0.8, "boom", 1.0),
        (dur - 0.7, "tribuna", 0.9)
    ]
    
    def cuadro(t):
        im = bg.copy()
        draw = ImageDraw.Draw(im)
        
        draw.rectangle(box_rect, fill=(180, 100, 40), outline=(240, 200, 80), width=12)
        draw.rectangle((box_rect[0]+20, box_rect[1]+20, box_rect[2]-20, box_rect[3]-20), outline=(220, 140, 60), width=6)
        K.texto(draw, (K.W / 2, box_top_y + 180), "MYSTERY CANDY", 68, (255, 235, 100), borde=8)
        
        for sx in slot_x:
            draw.ellipse((sx - 35, box_top_y - 15, sx + 35, box_top_y + 15), fill=(40, 20, 10))
            
        pulls = [0.0, 0.0, 0.0]
        if t < t1:
            pulls[0] = K.suave(min(1.0, t / (t1 * 0.8)))
        else:
            pulls[0] = 1.0
            
        if t >= t1 and t < t2:
            pulls[1] = K.suave(min(1.0, (t - t1) / ((t2 - t1) * 0.8)))
        elif t >= t2:
            pulls[1] = 1.0
            
        if t >= t2:
            pulls[2] = K.suave(min(1.0, (t - t2) / ((dur - t2) * 0.8)))
            
        string_cols = [(255, 80, 120), (80, 200, 255), (255, 215, 0)]
        
        for i in range(3):
            px = slot_x[i]
            py_start = box_top_y
            max_h = 420 if i != 2 else 720
            h = pulls[i] * max_h
            py_end = py_start - h
            
            stretch = (1.0 - pulls[i]) * 0.6 if 0.0 < pulls[i] < 1.0 else 0.0
            draw_candy_string(draw, (px, py_start), (px, py_end), string_cols[i], thickness=18, stretch=stretch)
            
            if pulls[i] > 0.05:
                item_scale = pulls[i]
                if i == 0:
                    cd_y = py_end - 40
                    draw.ellipse((px - 35 * item_scale, cd_y - 35 * item_scale, px + 35 * item_scale, cd_y + 35 * item_scale), fill=(255, 90, 90), outline=(255, 255, 255), width=4)
                elif i == 1:
                    cd_y = py_end - 50
                    draw.ellipse((px - 55 * item_scale, cd_y - 55 * item_scale, px + 55 * item_scale, cd_y + 55 * item_scale), fill=(100, 220, 255), outline=(255, 255, 255), width=6)
                else:
                    cd_y = py_end - 100
                    r = 130 * item_scale
                    draw.ellipse((px - r, cd_y - r, px + r, cd_y + r), fill=(255, 215, 0), outline=(255, 255, 255), width=10)
                    K.texto(draw, (px, cd_y), "JACKPOT!", int(45 * item_scale), (255, 255, 255), borde=6)
                    
        head_y = 650
        for i, (hx, c_img) in enumerate(zip(pos_x, caras)):
            scale = 1.0
            y_off = 0
            if pulls[i] > 0:
                y_off = -30 * math.sin(pulls[i] * math.pi)
                if i == 2 and pulls[2] >= 0.8:
                    scale = 1.15 + 0.05 * math.sin(t * 15)
            K.pegar(im, c_img, hx, head_y + y_off, escala=scale)
            
        K.texto(draw, (K.W / 2, 180), "CANDY PULL MYSTERY", 76, (255, 255, 255), borde=10)
        
        if t > dur - 1.2:
            K.texto(draw, (K.W / 2, 450), g["nombre"].upper() + " WINS! 🍬", 88, (255, 215, 0), borde=12)
            
        return im
        
    return K.grabar(g, carpeta, dur, cuadro, eventos)
