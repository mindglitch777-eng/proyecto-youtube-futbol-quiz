#!/usr/bin/env python3
"""
VARIEDAD: memoria permanente para que ningún video se repita y todos los formatos roten con criterio.
Se guarda en pipeline/datos/variedad.json y la usa la fábrica cada semana.

Reglas:
- Grupo de jugadores: la misma combinación nunca se repite dentro de un formato (para siempre).
- Protagonista: el mismo jugador no protagoniza dos videos seguidos ni más de 2 veces por día.
- Ganador (PLINKO / HOYO): sale el que menos veces ganó (con empate al azar); nunca el mismo dos veces seguidas.
- Música: rota entre las pistas de moda; la que menos se usó y nunca una de las últimas 3.
- Títulos: plantilla menos usada de su formato; nunca la misma que el video anterior de ese formato.
- Semilla de física/escena: única para siempre (el resultado visual nunca es igual).
"""
import json
from collections import Counter
from pathlib import Path

RUTA = Path(__file__).resolve().parents[1] / "pipeline" / "datos" / "variedad.json"
MUSICAS = ["trallallero_2", "bombardiro_0", "tung_tung_0", "patapim_0", "chipi_chapa_0", "trallallero_1"]


def _tupla(x):
    """JSON guarda tuplas como listas (también las anidadas): se vuelven a tuplas para poder usarlas en conjuntos."""
    return tuple(_tupla(i) if isinstance(i, list) else i for i in x)


_BANCO = None


_GERENTE = None


def _peso_gerente(plantilla):
    """09/12 sistema 3: peso que puso el GERENTE DIARIO a la plantilla (0,3-2,0; 1 = normal). Se deshace solo si el canal cae."""
    global _GERENTE
    if _GERENTE is None:
        try:
            p = RUTA.parent / "gerente_diario.json"
            _GERENTE = json.loads(p.read_text()).get("ajustes", {}).get("pesos_plantilla", {}) if p.exists() else {}
        except Exception:
            _GERENTE = {}
    v = _GERENTE.get(plantilla, 1.0)
    return min(2.0, max(0.3, v)) if isinstance(v, (int, float)) else 1.0


def _banco():
    global _BANCO
    if _BANCO is None:
        try:
            _BANCO = json.loads((Path(__file__).resolve().parent.parent / "pipeline" / "datos" / "titulos_banco.json").read_text())
        except Exception:
            _BANCO = {}
    return _BANCO


class Variedad:
    def __init__(self, datos=None):
        d = datos or {}
        self.grupos = {k: set(_tupla(x) for x in v) for k, v in d.get("grupos", {}).items()}
        self.protas = d.get("protagonistas", [])                     # [[fecha, jugador], ...]
        self.ganadores = Counter(d.get("ganadores", {}))
        self.ult_ganador = d.get("ult_ganador")
        self.musicas = d.get("musicas", [])
        self.titulos = {k: v for k, v in d.get("titulos", {}).items()}
        self.semillas = set(d.get("semillas", []))
        self.contadores = d.get("contadores", {})

    @classmethod
    def cargar(cls):
        return cls(json.loads(RUTA.read_text()) if RUTA.exists() else None)

    def guardar(self):
        RUTA.parent.mkdir(parents=True, exist_ok=True)
        RUTA.write_text(json.dumps(dict(grupos={k: sorted(map(list, v)) for k, v in self.grupos.items()}, protagonistas=self.protas[-400:],
                                        ganadores=dict(self.ganadores), ult_ganador=self.ult_ganador, musicas=self.musicas[-200:],
                                        titulos=self.titulos, semillas=sorted(self.semillas)[-5000:], contadores=self.contadores), ensure_ascii=False, indent=1))

    # ---------------------------------------------------------------- jugadores
    def grupo(self, formato, k, rng, jugadores, fecha=None):
        """k jugadores (tuplas (nombre, clave, peso)) sin repetir combinación en el formato; el primero es el protagonista."""
        usados = self.grupos.setdefault(formato, set())
        ult = self.protas[-1][1] if self.protas else None
        hoy = Counter(p for f, p in self.protas if f == fecha)
        for intento in range(400):
            pool = list(jugadores); out = []
            while len(out) < k:
                j = rng.choices(pool, [w for *_, w in pool])[0]
                pool.remove(j); out.append(j)
            clave = tuple(sorted(n for n, *_ in out))
            prota = out[0][0]
            if clave in usados:
                continue
            if intento < 300 and (prota == ult or hoy[prota] >= 2):
                continue
            usados.add(clave)
            self.protas.append([fecha, prota])
            return out
        raise RuntimeError(f"sin combinaciones nuevas para {formato}")

    def ganador(self, nombres, rng):
        """Índice del ganador: el que menos ganó, nunca el mismo que el video anterior."""
        cand = [i for i, n in enumerate(nombres) if n != self.ult_ganador] or list(range(len(nombres)))
        minimo = min(self.ganadores[nombres[i]] for i in cand)
        i = rng.choice([i for i in cand if self.ganadores[nombres[i]] == minimo])
        self.ganadores[nombres[i]] += 1; self.ult_ganador = nombres[i]
        return i

    def anotar_ganador(self, nombre):
        self.ganadores[nombre] += 1; self.ult_ganador = nombre

    # ---------------------------------------------------------------- música, títulos, semillas
    def musica(self, rng, opciones=MUSICAS):
        uso = Counter(self.musicas)
        cand = [m for m in opciones if m not in self.musicas[-3:]] or list(opciones)
        minimo = min(uso[m] for m in cand)
        m = rng.choice([m for m in cand if uso[m] == minimo])
        self.musicas.append(m)
        return m

    def titulo(self, formato, plantillas, rng):
        """09/12 (plan B pieza 4): elige con peso según el BANCO DE TÍTULOS (pipeline/titulos_banco.py, datos/titulos_banco.json):
        la plantilla que rinde x2 sale más seguido, la que rinde x0,5 casi no sale; con menos de 3 videos medidos, peso normal.
        Nunca la misma dos veces seguidas y cada uso reciente le resta peso (variedad)."""
        uso = self.titulos.setdefault(formato, [])
        cand = [i for i in range(len(plantillas)) if not uso or i != uso[-1]] or list(range(len(plantillas)))
        banco = _banco()
        recientes = Counter(uso[-6:])
        def peso(i):
            b = banco.get(plantillas[i]) or {}
            r = min(3.0, max(0.25, b["ratio"])) if b.get("n", 0) >= 3 else 1.0
            return r * _peso_gerente(plantillas[i]) * (0.6 ** recientes[i])
        ws = [peso(i) for i in cand]
        x = rng.random() * sum(ws)
        for i, w in zip(cand, ws):
            x -= w
            if x <= 0:
                break
        uso.append(i); self.titulos[formato] = uso[-100:]
        return plantillas[i]

    def siguiente(self, nombre, inicio=1):
        """Contador permanente (número de nivel de una serie)."""
        c = getattr(self, "contadores", None)
        if c is None:
            self.contadores = c = {}
        c[nombre] = c.get(nombre, inicio - 1) + 1
        return c[nombre]

    def semilla(self, rng):
        while True:
            s = rng.randint(1, 10 ** 6)
            if s not in self.semillas:
                self.semillas.add(s); return s
