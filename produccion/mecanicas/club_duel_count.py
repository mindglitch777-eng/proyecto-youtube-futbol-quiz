import math
import random
from PIL import ImageDraw
import kit as K

NOMBRE = "CLUB DUEL COUNTER"
PERILLAS = {"dur": [6.0, 10.0], "jugadores": [6, 8]}
TITULOS = [
    "{n} vs {a}: Who scored more goals? ⚽",
    "Ultimate Club Duel: {n} vs {a}! ⚡",
    "Goal Counter Battle: {n} vs {a} 🏆"
]

def guion(rng):
    gente = K.estrellas(rng, 10)
    dur = round(rng.uniform(*PERILLAS["dur"]), 1)
    n_avail = len(gente)
    num_p = min(rng.randint(*PERILLAS["jugadores"]), n_avail)
    if num_p % 2 != 0:
        num_p -= 1
    if num_p < 4:
        num_p = 4
    
    items = []
    for i in range(num_p):
        is_team_a = (i % 2 == 0)
        p = gente[i]
        val = rng.randint(1, 10) if i < num_p - 2 else rng.randint(15, 35)
        items.append({
            "clave": p[0],
            "nombre": p[1],
            "team": "A" if is_team_a else "B",
            "val": val
        })
        
    return {
        "nombre": gente[0][1],
        "otros": [n for _, n in gente[1:num_p]],
        "dur": dur,
        "items": items,
        "team_a_name": "REAL MADRID",
        "team_b_name": "BARCELONA",
        "fondo_seed": rng.random()
    }

def render(g, carpeta):
    rng = random.Random(g["fondo_seed"])
    dur = g["dur"]
    items = g["items"]
    n_items = len(items)
    
    t_start = 0.0
    t_end = dur - 1.2
    step_dur = (t_end - t_start) / n_items
    
    heads = {it["clave"]: K.cara_redonda(it["clave"], 280) for it in items}
    
    eventos = [(0.0, "silbato", 0.5)]
    for i in range(n_items):
        t_app = t_start + i * step_dur
        eventos.append((round(t_app, 2), "golpe", 0.9))
        eventos.append((round(t_app + 0.05, 2), "ding", 0.7))
        
    eventos.append((round(dur - 1.0, 2), "boom", 1.0))
    eventos.append((round(dur - 1.0, 2), "tribuna", 0.8))
    
    c_a = (15, 35, 90)
    c_b = (110, 20, 45)
    
    def cuadro(t):
        im = K.fondo_color((10, 10, 25), (25, 25, 50))
        d = ImageDraw.Draw(im)
        
        d.rectangle([0, 0, K.W // 2, K.H], fill=c_a)
        d.rectangle([K.W // 2, 0, K.W, K.H], fill=c_b)
        d.line([(K.W // 2, 0), (K.W // 2, K.H)], fill=(255, 255, 255), width=6)
        
        active_idx = int((t - t_start) / step_dur)
        active_idx = max(0, min(active_idx, n_items - 1))
        
        score_a = 0
        score_b = 0
        for i in range(active_idx + 1):
            it = items[i]
            t_item = t_start + i * step_dur
            u = K.suave(min(1.0, max(0.0, (t - t_item) / (step_dur * 0.7))))
            add_val = int(it["val"] * u)
            if it["team"] == "A":
                score_a += add_val
            else:
                score_b += add_val
                
        d.rectangle([30, 60, K.W // 2 - 20, 230], fill=(0, 0, 0, 190), outline=(255, 215, 0), width=4)
        K.texto(d, (K.W // 4 + 5, 100), g["team_a_name"], 34, (255, 255, 255))
        K.texto(d, (K.W // 4 + 5, 165), str(score_a), 76, (255, 215, 0))
        
        d.rectangle([K.W // 2 + 20, 60, K.W - 30, 230], fill=(0, 0, 0, 190), outline=(255, 215, 0), width=4)
        K.texto(d, (K.W // 2 + K.W // 4 - 5, 100), g["team_b_name"], 34, (255, 255, 255))
        K.texto(d, (K.W // 2 + K.W // 4 - 5, 165), str(score_b), 76, (255, 215, 0))
        
        K.texto(d, (K.W // 2, 285), "HAT-TRICKS COUNTER", 54, (255, 255, 255))
        
        it = items[active_idx]
        t_item = t_start + active_idx * step_dur
        u_in = K.suave(min(1.0, max(0.0, (t - t_item) / (step_dur * 0.4))))
        
        is_a = (it["team"] == "A")
        target_x = K.W // 4 if is_a else 3 * K.W // 4
        
        if active_idx == 0:
            x = target_x
        else:
            start_x = -150 if is_a else K.W + 150
            x = start_x + (target_x - start_x) * u_in
            
        y = 950
        scale = 1.0 + 0.1 * math.sin(u_in * math.pi)
        
        K.pegar(im, heads[it["clave"]], x, y, escala=scale)
        
        badge_y = y + 230
        d.rectangle([x - 210, badge_y - 45, x + 210, badge_y + 115], fill=(0, 0, 0, 210), outline=(255, 255, 255), width=4)
        K.texto(d, (x, badge_y - 10), it["nombre"].upper(), 36, (255, 255, 255))
        K.texto(d, (x, badge_y + 60), f"+{it['val']} TRICKS", 50, (50, 255, 120))
        
        if t > dur - 1.2:
            win_text = f"{g['team_a_name']} WINS!" if score_a >= score_b else f"{g['team_b_name']} WINS!"
            win_color = (255, 215, 0)
            d.rectangle([40, K.H - 340, K.W - 40, K.H - 180], fill=(0, 0, 0, 240), outline=win_color, width=6)
            K.texto(d, (K.W // 2, K.H - 260), win_text, 68, win_color)
            
        return im
        
    return K.grabar(g, carpeta, dur, cuadro, eventos)
