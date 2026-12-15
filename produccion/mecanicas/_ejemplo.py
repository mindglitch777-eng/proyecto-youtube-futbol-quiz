"""Ejemplo de mecánica para el constructor (no es un formato): la pelota rebota entre las caras y la última que toca gana.
Muestra el contrato completo: NOMBRE, PERILLAS, TITULOS, guion(rng) y render(g, carpeta) usando solo el kit."""
import math
import kit as K

NOMBRE = "LAST TOUCH WINS"
PERILLAS = {"dur": [7.0, 10.0], "rebotes": [5, 9]}
TITULOS = ["Who touches the ball last? {n} vs {a} 😱", "Last touch wins: {n}, {a} or {b}? ⚽", "{n} needed one touch 🤯"]


def guion(rng):
    gente = K.estrellas(rng, 4)
    dur = round(rng.uniform(*PERILLAS["dur"]), 1)
    rebotes = rng.randint(*PERILLAS["rebotes"])
    orden = [rng.randrange(1, 4) for _ in range(rebotes - 1)] + [0]          # el último toque es del protagonista
    return {"nombre": gente[0][1], "otros": [n for _, n in gente[1:]], "dur": dur, "claves": [c for c, _ in gente],
            "orden": orden, "fondo": rng.random()}


def render(g, carpeta):
    import random
    rng = random.Random(g["fondo"])
    fondo = K.fondo(rng)
    pos = [(K.W / 2, 560), (240, 1150), (840, 1150), (K.W / 2, 1520)]
    caras = [K.cara_redonda(c, 230) for c in g["claves"]]
    dur, orden = g["dur"], g["orden"]
    tramo = (dur - 1.5) / len(orden)
    eventos = [(0.0, "silbato", 0.6)] + [((i + 1) * tramo, "golpe", 1.0) for i in range(len(orden))] + [(dur - 1.4, "boom", 0.9),
                                                                                                         (dur - 1.4, "tribuna", 0.7)]

    def donde(t):
        i = min(int(t / tramo), len(orden) - 1)
        a = pos[orden[i - 1]] if i else (K.W / 2, 1000)
        b = pos[orden[i]]
        u = K.suave(min(1.0, (t - i * tramo) / tramo))
        return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u - math.sin(u * math.pi) * 180

    def cuadro(t):
        im = fondo.copy()
        for k, (x, y) in enumerate(pos):
            gana = t > dur - 1.4 and k == 0
            K.pegar(im, caras[k], x, y, escala=1.0 + (0.25 * math.sin(t * 9) if gana else 0))
        x, y = donde(min(t, dur - 1.5))
        K.pegar(im, K.pelota(110, t * 360), x, y)
        from PIL import ImageDraw
        d = ImageDraw.Draw(im)
        K.texto(d, (K.W / 2, 220), "LAST TOUCH WINS", 84)
        if t > dur - 1.4:
            K.texto(d, (K.W / 2, 860), g["nombre"].upper() + " WINS!", 96, (255, 215, 0))
        return im

    return K.grabar(g, carpeta, dur, cuadro, eventos)
