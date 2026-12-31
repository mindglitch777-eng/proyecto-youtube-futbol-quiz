#!/usr/bin/env python3
"""
PRUEBAS DE ESCENARIOS de los 4 sistemas del 09/12 (pedido del CEO: "con pruebas de escenarios posibles, todos los posibles").
Sin internet y sin gastar Gemini: a Gemini se lo SIMULA (contesta bien, mal, basura, nada, se cae, se pasa de las reglas).
Corre en la prueba de humo (pruebas.yml) en cada cambio de código. Sale con error si algún escenario falla.

    python3 pipeline/pruebas_sistemas.py            # todo
    python3 pipeline/pruebas_sistemas.py gerente    # solo los escenarios que contienen "gerente"
"""
import copy
import json
import statistics as st
import math
import random
import shutil
import subprocess
import sys
import tempfile
import traceback
from datetime import date, timedelta
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
sys.path.insert(0, str(AQUI.parent / "produccion"))

import reglas  # noqa: E402

PRUEBAS = []
TMP = Path(tempfile.mkdtemp(prefix="pruebas_sistemas_"))


def prueba(f):
    PRUEBAS.append(f)
    return f


def igual(a, b, msg=""):
    assert a == b, f"{msg} esperaba {b!r}, salió {a!r}"


def tiene(problemas, texto):
    assert any(texto in p for p in problemas), f"esperaba un problema con '{texto}', salió {problemas}"


# =====================================================================================================  SISTEMA 1: REGLAS
BUENOS = [
    ("Yamal vs Haaland or Neymar conveyor challenge 😱🛑 #yamal #haaland #neymar", "cinta", ["Yamal", "Haaland", "Neymar"]),
    ("Neymar head fit challenge 😱 Pause it! #neymar #messi #ronaldo", "cabezas", ["Neymar", "Messi", "Ronaldo"]),
    ("Stop when the faces match! Haaland 🧩 #haaland", "split", ["Haaland"]),
    ("Free Messi, Henry or Neymar? 🔑 Stop the key in the lock #messi #henry #neymar", "escape", ["Messi", "Henry", "Neymar"]),
    ("Can you fit Mbappé's head perfectly? 🤯 #mbappe #messi #ronaldo", "cabezas", ["Mbappé", "Messi", "Ronaldo"]),
    ("Ronaldo vs MrBeast or Mbappé stop challenge 🔥🛑 #ronaldo #mrbeast #mbappe", "celebridad", ["Ronaldo", "MrBeast", "Mbappé"]),
    ("Who had more? Premier League Legends league goals by age 📊 #kane #wayne", "goles", []),
]


@prueba
def reglas_titulos_buenos_pasan():
    for t, tipo, n in BUENOS:
        igual(reglas.validar_titulo(t, n, tipo), [], t)


@prueba
def reglas_titulos_prohibidos():
    tiene(reglas.validar_titulo("IMPOSSIBLE LEVEL 💀 Stop the real Messi 🛑 #messi", ["Messi"], "cinta"), "IMPOSSIBLE")
    tiene(reglas.validar_titulo("99.9% CAN'T stop on Vinícius!! 🐐💀 #football #shorts", ["Vinícius"], "favorito"), "CAN'T")
    tiene(reglas.validar_titulo("Can you hit the Mbappé jackpot?! 🎰⚽️ #football #shorts", ["Mbappé"], "slot"), "Can you")
    tiene(reglas.validar_titulo("Subscribe for more Messi stop challenges 🛑", ["Messi"], "cinta"), "subscribe")


@prueba
def reglas_titulos_forma():
    tiene(reglas.validar_titulo("x" * 101 + " Messi", ["Messi"], "cinta"), "largo")
    tiene(reglas.validar_titulo("Messi 🛑", ["Messi"], "cinta"), "corto")
    tiene(reglas.validar_titulo("{n} vs Messi stop challenge 🛑🔥", ["Messi"], "cinta"), "plantilla")
    tiene(reglas.validar_titulo("Stop the real body on the belt 🛑🔥 who is it?", ["Messi", "Ronaldo"], "cinta"), "no nombra")
    tiene(reglas.validar_titulo("Messi stop challenge #a #b #c #d #e", ["Messi"], "cinta"), "hashtags")
    tiene(reglas.validar_titulo("Messi stop challenge 🛑🔥😱💀🐐", ["Messi"], "cinta"), "emojis")
    tiene(reglas.validar_titulo("Ronaldo vs Messi vs Lewandowski vs Zlatan — Champions League & European goals by age ⚽ The answer will su",
                                [], "goles"), "cortado")
    igual(reglas.validar_titulo("", [], "cinta"), ["título vacío"])
    igual(reglas.validar_titulo(None, [], "cinta"), ["título vacío"])


@prueba
def reglas_titulos_acentos_y_apellidos():
    igual(reglas.validar_titulo("Stop mbappe's body on the belt 🛑 who else?", ["Mbappé"], "cinta"), [])
    igual(reglas.validar_titulo("Stop VINICIUS on the belt 🛑 who else?", ["Vinícius Júnior"], "cinta"), [])   # apellido/último nombre


@prueba
def reglas_titulos_historicos_buenos():
    """Los títulos que el canal publicó con estilo viejo (los que funcionan) no se rechazan: < 5 % de falsos positivos."""
    p = AQUI / "datos" / "publicados.json"
    if not p.exists():
        return
    pub = [x for x in json.loads(p.read_text()) if x.get("video_id") and x.get("titulo")][-300:]
    malos = [x for x in pub if reglas.validar_titulo(x["titulo"], x.get("jugadores") or [], x.get("tipo"))
             and not any(k in x["titulo"] for k in ("IMPOSSIBLE", "CAN'T", "Can you"))]
    assert len(malos) <= max(2, len(pub) * 0.05), [x["titulo"] for x in malos[:5]]


VIDEO_OK = dict(dur=6.0, ancho=1080, alto=1920, fps=30, audio=True, luz0=90, diferencia=12, kb=2400)


@prueba
def reglas_video():
    igual(reglas.validar_video(VIDEO_OK), [])
    tiene(reglas.validar_video(None), "no existe")
    tiene(reglas.validar_video({**VIDEO_OK, "dur": 2}), "dura")
    tiene(reglas.validar_video({**VIDEO_OK, "dur": 75}), "Short")
    tiene(reglas.validar_video({**VIDEO_OK, "ancho": 720, "alto": 1280}), "tamaño")
    tiene(reglas.validar_video({**VIDEO_OK, "fps": 12}), "cuadros/s")
    tiene(reglas.validar_video({**VIDEO_OK, "audio": False}), "audio")
    tiene(reglas.validar_video({**VIDEO_OK, "luz0": 3}), "negro")
    tiene(reglas.validar_video({**VIDEO_OK, "diferencia": 0.1}), "congelado")
    tiene(reglas.validar_video({**VIDEO_OK, "kb": 20}), "chico")
    igual(reglas.validar_video({**VIDEO_OK, "luz0": None, "diferencia": None}), [], "sin cuadros medidos no se inventa un problema:")


def ctx_gerente(**kw):
    pruebas = {"goles": {"listo": True, "max_semana": 2, "tope_duro": True}, "slot": {"listo": True, "max_semana": 3},
               "escape": {"listo": True, "max_semana": 7}, "cabezas": {"listo": True, "max_semana": 7},
               "fitall": {"listo": True, "max_semana": 7}, "dress": {"listo": False}, "cinta": {"listo": True}, "split": {"listo": True}}
    c = dict(pruebas=pruebas, banco={"{n} head fit challenge 😱 Pause it!": {"n": 7, "ratio": 2.9}, "poca": {"n": 1, "ratio": 5}},
             historial=[], hoy="2026-12-09", medidas={"escape": {"n": 6, "ratio": 0.3}, "slot": {"n": 2, "ratio": 0.2}},
             pausadas=set(), pausadas_por_gerente=set())
    c.update(kw)
    return c


@prueba
def reglas_acciones_gerente():
    v = reglas.validar_accion
    c = ctx_gerente()
    assert v(dict(accion="peso_plantilla", objetivo="{n} head fit challenge 😱 Pause it!", valor=1.5), c)[0]
    assert not v(dict(accion="peso_plantilla", objetivo="{n} head fit challenge 😱 Pause it!", valor=5), c)[0], "peso fuera de rango"
    assert not v(dict(accion="peso_plantilla", objetivo="{n} head fit challenge 😱 Pause it!", valor="1.5"), c)[0], "peso texto"
    assert not v(dict(accion="peso_plantilla", objetivo="no existe", valor=1.2), c)[0], "plantilla desconocida"
    assert not v(dict(accion="peso_plantilla", objetivo="poca", valor=1.2), c)[0], "pocos medidos"
    assert not v(dict(accion="borrar_video", objetivo="x", valor=1), c)[0], "acción fuera de la lista"
    assert not v("cualquier cosa", c)[0]
    assert not v(dict(accion="tope_semana", objetivo="", valor=3), c)[0], "sin objetivo"
    assert not v(dict(accion="tope_semana", objetivo="cinta", valor=3), c)[0], "fijo"
    assert not v(dict(accion="pausar_prueba", objetivo="split", valor=None), c)[0], "fijo"
    assert not v(dict(accion="tope_semana", objetivo="dress", valor=3), c)[0], "sin el sí del CEO"
    assert not v(dict(accion="tope_semana", objetivo="inventado", valor=3), c)[0], "no existe"
    assert v(dict(accion="tope_semana", objetivo="escape", valor=8), c)[0]
    assert not v(dict(accion="tope_semana", objetivo="escape", valor=11), c)[0], "paso grande"
    assert not v(dict(accion="tope_semana", objetivo="escape", valor=7), c)[0], "no cambia"
    assert not v(dict(accion="tope_semana", objetivo="escape", valor=True), c)[0], "bool"
    assert not v(dict(accion="tope_semana", objetivo="escape", valor=20), c)[0], "fuera de rango"
    assert v(dict(accion="pausar_prueba", objetivo="escape"), c)[0]
    assert not v(dict(accion="pausar_prueba", objetivo="slot"), c)[0], "pocos medidos"
    assert not v(dict(accion="pausar_prueba", objetivo="cabezas"), c)[0], "sin medidas"
    c2 = ctx_gerente(pausadas={"goles", "slot", "fitall"})
    assert not v(dict(accion="pausar_prueba", objetivo="escape"), c2)[0], "quedarían menos de 3"
    assert not v(dict(accion="reactivar_prueba", objetivo="escape"), c)[0], "no la pausó el gerente"
    assert v(dict(accion="reactivar_prueba", objetivo="escape"), ctx_gerente(pausadas_por_gerente={"escape"}))[0]


@prueba
def reglas_enfriamiento_y_maximo():
    v = reglas.validar_accion
    h = [dict(objetivo="escape", estado="aplicada", fecha="2026-12-08")]
    assert not v(dict(accion="tope_semana", objetivo="escape", valor=8), ctx_gerente(historial=h))[0], "enfriamiento"
    h = [dict(objetivo="escape", estado="aplicada", fecha="2026-12-01")]
    assert v(dict(accion="tope_semana", objetivo="escape", valor=8), ctx_gerente(historial=h))[0], "enfriamiento vencido"
    h = [dict(objetivo=f"x{i}", estado="aplicada", fecha="2026-12-09") for i in range(3)]
    assert not v(dict(accion="tope_semana", objetivo="escape", valor=8), ctx_gerente(historial=h))[0], "máximo por día"
    h = [dict(objetivo=f"x{i}", estado="rechazada", fecha="2026-12-09") for i in range(5)]
    assert v(dict(accion="tope_semana", objetivo="escape", valor=8), ctx_gerente(historial=h))[0], "las rechazadas no cuentan"


SPEC_OK = {"id": "celebridad", "nombre": "CRACK VS CELEBRITY", "base": "cinta", "piezas": {"especial": "celebridad"},
           "perillas": {"dur": 6.6, "vueltas": 3}, "titulos": ["{n} vs {c} or {a} stop challenge 🔥🛑"]}


@prueba
def reglas_specs():
    si = lambda c, t: True   # noqa: E731
    no = lambda c, t: False  # noqa: E731
    igual(reglas.validar_spec(SPEC_OK, si), [])
    tiene(reglas.validar_spec(SPEC_OK, no), "no hay recortes")
    tiene(reglas.validar_spec({**SPEC_OK, "base": "rueda"}, si), "base desconocida")
    tiene(reglas.validar_spec({**SPEC_OK, "base": "laser"}, si), "base desconocida")
    tiene(reglas.validar_spec({**SPEC_OK, "perillas": {"dur": 30}}, si), "fuera de rango")
    tiene(reglas.validar_spec({**SPEC_OK, "perillas": {"velocidad_luz": 1}}, si), "no permitida")
    tiene(reglas.validar_spec({**SPEC_OK, "piezas": {"especial": "celebridad", "celebridades": ["elon_musk"]}}, si), "no aprobadas")
    tiene(reglas.validar_spec({**SPEC_OK, "piezas": {"especial": "dragones"}}, si), "desconocida")
    tiene(reglas.validar_spec({**SPEC_OK, "id": "Con Espacios"}, si), "id inválido")
    tiene(reglas.validar_spec({**SPEC_OK, "id": "dress"}, si), "retirado")
    tiene(reglas.validar_spec({**SPEC_OK, "titulos": ["IMPOSSIBLE LEVEL 💀 {n} vs {c}"]}, si), "IMPOSSIBLE")
    tiene(reglas.validar_spec({**SPEC_OK, "titulos": [3]}, si), "no es texto")
    tiene(reglas.validar_spec({k: v for k, v in SPEC_OK.items() if k != "titulos"}, si), "falta 'titulos'")
    igual(reglas.validar_spec("no", si), ["spec mal formada"])


@prueba
def reglas_para_gemini():
    t = reglas.para_gemini("titulos", "gerente_diario")
    assert "SEGURIDAD" in t and "TITULOS" in t and "Nunca borrar" in t


@prueba
def reglas_libro_coherente():
    R = reglas.cargar()
    import e4_plan
    igual(set(R["produccion"]["fijos"]), set(e4_plan.FIJOS), "fijos del libro vs planificador:")
    import fabrica
    igual(R["produccion"]["superestrellas"], fabrica.SUPERESTRELLAS, "superestrellas del libro vs fábrica:")
    for k in R["produccion"]["retirados"]:
        assert not e4_plan.CONFIG["pruebas"].get(k, {}).get("listo"), f"{k} está retirado pero listo en el config"
    for b, d in R["motor_formatos"]["bases"].items():
        assert (AQUI.parent / "produccion" / d["script"]).exists(), d["script"]


# =====================================================================================================  SISTEMA 2: CONTROL DE CALIDAD
def video(nombre, color="testsrc2", dur=6, tam="1080x1920", audio=True, quieto=False):
    ruta = TMP / f"{nombre}.mp4"
    src = f"color=c=black:s={tam}:d={dur}" if color == "negro" else (f"color=c=0x3366cc:s={tam}:d={dur}" if quieto else f"testsrc2=s={tam}:d={dur}")
    cmd = ["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", src + ":r=30"]
    if audio:
        cmd += ["-f", "lavfi", "-i", f"sine=f=440:d={dur}", "-shortest"]
    cmd += ["-pix_fmt", "yuv420p", "-c:v", "libx264", "-preset", "ultrafast", str(ruta)]
    subprocess.run(cmd, check=True, capture_output=True, timeout=120)
    return ruta


def hay_ffmpeg():
    return shutil.which("ffmpeg") and shutil.which("ffprobe")


M_OK = dict(id="prueba_cinta", tipo="cinta", titulo="Yamal vs Haaland or Neymar conveyor challenge 😱🛑 #yamal", jugadores=["Yamal", "Haaland"])


def cc():
    import control_calidad as CC
    CC.LOG = TMP / "control_calidad.json"
    return CC


@prueba
def calidad_medidas_de_video_reales():
    if not hay_ffmpeg():
        print("   (sin ffmpeg: salteada)"); return
    CC = cc()
    igual(CC.revisar(video("bueno"), M_OK, usar_gemini=False), [], "video bueno:")
    tiene(CC.revisar(video("negro", color="negro"), M_OK, usar_gemini=False), "negro")
    tiene(CC.revisar(video("corto", dur=2), M_OK, usar_gemini=False), "dura")
    tiene(CC.revisar(video("mudo", audio=False), M_OK, usar_gemini=False), "audio")
    tiene(CC.revisar(video("chico", tam="720x1280"), M_OK, usar_gemini=False), "tamaño")
    tiene(CC.revisar(video("quieto", quieto=True), M_OK, usar_gemini=False), "congelado")
    tiene(CC.revisar(TMP / "no_existe.mp4", M_OK, usar_gemini=False), "no existe")
    roto = TMP / "roto.mp4"; roto.write_bytes(b"esto no es un video")
    tiene(CC.revisar(roto, M_OK, usar_gemini=False), "no existe")
    tiene(CC.revisar(video("bueno"), {**M_OK, "titulo": "IMPOSSIBLE LEVEL 💀 Yamal 🛑"}, usar_gemini=False), "IMPOSSIBLE")


class GeminiFalso:
    def __init__(self, respuesta=None, error=False):
        self.respuesta, self.error, self.llamadas = respuesta, error, 0

    def __call__(self, partes):
        self.llamadas += 1
        assert partes[0]["text"] and all("inlineData" in p for p in partes[1:]), "tiene que mandar texto + imágenes"
        if self.error:
            raise RuntimeError("Gemini se cayó")
        return copy.deepcopy(self.respuesta)


@prueba
def calidad_gemini_escenarios():
    if not hay_ffmpeg():
        print("   (sin ffmpeg: salteada)"); return
    CC = cc()
    v = video("bueno")
    casos = [
        ("aprueba", dict(aprobado=True, confianza=0.9, problemas=[]), False),
        ("rechaza grave seguro", dict(aprobado=False, confianza=0.9, problemas=[{"categoria": "marca_de_agua", "detalle": "Shutterstock"}]), True),
        ("rechaza grave dudoso", dict(aprobado=False, confianza=0.5, problemas=[{"categoria": "marca_de_agua", "detalle": "?"}]), False),
        ("rechaza algo no grave", dict(aprobado=False, confianza=0.95, problemas=[{"categoria": "otro", "detalle": "me gusta poco"}]), False),
        ("aprueba pero anota", dict(aprobado=True, confianza=0.9, problemas=[{"categoria": "recorte_feo", "detalle": "borde"}]), False),
        ("lista en vez de dict", [dict(aprobado=False, confianza=0.9, problemas=[{"categoria": "pantalla_vacia", "detalle": "x"}])], True),
        ("confianza en texto", dict(aprobado=False, confianza="alta", problemas=[{"categoria": "imagen_rota", "detalle": "x"}]), False),
        ("confianza > 1", dict(aprobado=False, confianza=7, problemas=[{"categoria": "imagen_rota", "detalle": "x"}]), True),
        ("problemas basura", dict(aprobado=False, confianza=0.9, problemas=["texto", 3, None]), False),
        ("sin 'aprobado'", dict(ok=False), False),
        ("basura", "no es json", False),
        ("nada", None, False),
    ]
    for nombre, resp, rechaza in casos:
        g = GeminiFalso(resp)
        f = CC.revisar(v, M_OK, llamar=g)
        igual(bool(f), rechaza, f"Gemini '{nombre}':")
        igual(g.llamadas, 1, f"Gemini '{nombre}' llamadas:")
    g = GeminiFalso(error=True)
    igual(CC.revisar(v, M_OK, llamar=g), [], "si Gemini se cae, el video no se frena:")
    g = GeminiFalso(dict(aprobado=True, confianza=1, problemas=[]))
    CC.revisar(video("negro", color="negro"), M_OK, llamar=g)
    igual(g.llamadas, 0, "si lo barato ya falla, no se gasta Gemini:")


@prueba
def calidad_sin_clave_y_cupo():
    CC = cc()
    import os
    viejo = os.environ.pop("GEMINI_API_KEY", None)
    try:
        igual(CC.preguntar_gemini([b"x"], "t", "cinta", []), None, "sin clave:")
        os.environ["GEMINI_API_KEY"] = "falsa"
        CC._USADOS["gemini"] = 10 ** 6
        igual(CC.preguntar_gemini([b"x"], "t", "cinta", []), None, "cupo agotado:")
    finally:
        CC._USADOS["gemini"] = 0
        os.environ.pop("GEMINI_API_KEY", None)
        if viejo:
            os.environ["GEMINI_API_KEY"] = viejo


@prueba
def calidad_anota_y_recorta_el_registro():
    CC = cc()
    for i in range(410):
        CC.anotar(dict(id=f"v{i}", fallas=[]))
    log = json.loads(CC.LOG.read_text())
    igual(len(log), 400); igual(log[-1]["id"], "v409")


@prueba
def calidad_publicador_respeta_bloqueados():
    src = (AQUI / "e6_publicar.py").read_text()
    assert 'm.get("bloqueado")' in src and "continue" in src.split('m.get("bloqueado")')[1][:400]
    src5 = (AQUI / "e5_produccion.py").read_text()
    assert "control_calidad" in src5 and 'm["bloqueado"]' in src5


# =====================================================================================================  SISTEMA 3: GERENTE DIARIO
def serie(vistas_por_dia, desde="2026-11-20"):
    """canal_serie falsa: varias lecturas por día con el total acumulado."""
    d0, total, s = date.fromisoformat(desde), 1_000_000, []
    for i, v in enumerate(vistas_por_dia):
        d = (d0 + timedelta(days=i)).isoformat()
        s.append([f"{d}T03:00", total + v // 3, 1500]); total += v
        s.append([f"{d}T23:00", total, 1500])
    return s


def gd():
    import gerente_diario as G
    return G


CONFIG_PRUEBA = {"pruebas": ctx_gerente()["pruebas"]}
BANCO = {"{n} head fit challenge 😱 Pause it!": {"n": 7, "ratio": 2.9}, "Fit {n}'s head 🎰 Only 1% hit the jackpot": {"n": 5, "ratio": 0.46},
         "nueva": {"n": 1, "ratio": 9}}


def publicados_falsos():
    pub, rend, k = [], {}, 0
    for tipo, vistas in (("escape", [9000, 8000, 10000, 12000, 9500]), ("cinta", [20000] * 6), ("slot", [1000, 900, 1200, 800]),
                         ("fitall", [30000, 28000, 35000, 31000])):
        for v in vistas:
            k += 1
            pub.append(dict(id=f"p{k}", tipo=tipo, fecha="2026-12-01", video_id=f"v{k}"))
            rend[f"v{k}"] = dict(id=f"v{k}", horas=72, vistas_48h=v)
    return pub, rend


@prueba
def gerente_vistas_diarias():
    G = gd()
    vd = G.vistas_diarias(serie([80000, 90000, 70000]))
    igual(vd, {"2026-11-21": 90000, "2026-11-22": 70000})
    s = serie([80000, 90000]) + [["2026-11-25T10:00", 9_999_999_999, 1]]   # salto de 2 días: no cuenta
    igual(len(G.vistas_diarias(s)), 1)
    s = serie([80000, 90000]); s[-1][1] = 5                               # total que baja (dato roto): no cuenta
    igual(G.vistas_diarias(s), {})
    igual(G.vistas_diarias([]), {})
    igual(G.vistas_diarias([["2026-11-20T01:00", None, 1]]), {})


def correr(est=None, vd=None, hoy="2026-12-09", llamar=None, usar_gemini=False):
    G = gd()
    pub, rend = publicados_falsos()
    vd = vd if vd is not None else {(date(2026, 11, 25) + timedelta(days=i)).isoformat(): 80000 for i in range(14)}
    return G.correr(hoy=date.fromisoformat(hoy), est=est if est is not None else G.estado_vacio(), config=copy.deepcopy(CONFIG_PRUEBA),
                    banco=BANCO, publicados=pub, rend=rend, vd=vd, llamar=llamar, usar_gemini=usar_gemini)


@prueba
def gerente_pocos_datos_no_toca():
    est, notas = correr(vd={"2026-12-07": 1, "2026-12-08": 2})
    igual([a for a in est["historial"] if a["estado"] == "aplicada"], [])
    tiene(notas, "menos de 5 días")


@prueba
def gerente_reglas_sin_gemini():
    est, notas = correr()
    ap = [a for a in est["historial"] if a["estado"] == "aplicada"]
    assert 1 <= len(ap) <= 3, notas
    aj = est["ajustes"]
    igual(aj["pesos_plantilla"].get("{n} head fit challenge 😱 Pause it!"), 1.5, "sube la plantilla x2,9:")
    igual(aj["pesos_plantilla"].get("Fit {n}'s head 🎰 Only 1% hit the jackpot"), 0.5, "baja la plantilla x0,46:")
    assert "nueva" not in aj["pesos_plantilla"], "con 1 video medido no se toca"
    assert all(a["origen"] == "reglas" for a in ap)


@prueba
def gerente_una_vez_por_dia():
    est, _ = correr()
    n = len(est["historial"])
    est, notas = correr(est=est)
    igual(len(est["historial"]), n); tiene(notas, "ya decidió")


@prueba
def gerente_deshace_si_cae():
    G = gd()
    est, _ = correr(hoy="2026-12-05", vd={(date(2026, 11, 25) + timedelta(days=i)).isoformat(): 80000 for i in range(10)})
    antes = copy.deepcopy(est["ajustes"])
    assert antes["pesos_plantilla"], "tenía que aplicar algo"
    vd = {(date(2026, 11, 25) + timedelta(days=i)).isoformat(): 80000 for i in range(10)}
    vd.update({"2026-12-06": 50000, "2026-12-07": 52000, "2026-12-08": 51000})   # cae 36 %
    est2, notas = correr(est=est, vd=vd, hoy="2026-12-09")
    rev = [a for a in est2["historial"] if a["estado"] == "revertida"]
    assert rev, notas
    for a in rev:
        if a["accion"] == "peso_plantilla":
            assert a["objetivo"] not in est2["ajustes"]["pesos_plantilla"] or est2["ajustes"]["pesos_plantilla"][a["objetivo"]] == a["antes"]
    assert G is not None


@prueba
def gerente_confirma_si_no_cae():
    est, _ = correr(hoy="2026-12-05")
    vd = {(date(2026, 11, 25) + timedelta(days=i)).isoformat(): 80000 for i in range(14)}
    vd.update({"2026-12-06": 85000, "2026-12-07": 90000, "2026-12-08": 88000})
    est2, notas = correr(est=est, vd=vd, hoy="2026-12-09")
    conf = [a for a in est2["historial"] if a["estado"] == "confirmada"]
    assert conf and all(a["fecha"] == "2026-12-05" for a in conf), notas
    assert est2["ajustes"]["pesos_plantilla"], "lo confirmado queda"


@prueba
def gerente_espera_3_dias_para_evaluar():
    est, _ = correr(hoy="2026-12-07")
    vd = {(date(2026, 11, 25) + timedelta(days=i)).isoformat(): 80000 for i in range(13)}
    vd["2026-12-08"] = 10000
    est2, _ = correr(est=est, vd=vd, hoy="2026-12-09")
    igual([a["estado"] for a in est2["historial"] if a["fecha"] == "2026-12-07" and a["estado"] != "rechazada"],
          [a["estado"] for a in est["historial"] if a["fecha"] == "2026-12-07" and a["estado"] != "rechazada"], "no evalúa antes de tiempo:")


@prueba
def gerente_freno_de_mano():
    est, _ = correr(hoy="2026-12-05")
    vd = {(date(2026, 11, 25) + timedelta(days=i)).isoformat(): 80000 for i in range(12)}
    vd.update({"2026-12-07": 30000, "2026-12-08": 28000})
    est2, notas = correr(est=est, vd=vd, hoy="2026-12-09")
    tiene(notas, "FRENO DE MANO")
    igual(est2["ajustes"]["pesos_plantilla"], {}, "deshace todo:")
    igual([a for a in est2["historial"] if a["fecha"] == "2026-12-09" and a["estado"] == "aplicada"], [], "y ese día no toca nada:")


@prueba
def gerente_gemini_se_pasa_de_las_reglas():
    malas = {"acciones": [dict(accion="borrar_video", objetivo="v1", valor=1, motivo="rinde mal"),
                          dict(accion="pausar_prueba", objetivo="cinta", valor=None, motivo="fijo"),
                          dict(accion="tope_semana", objetivo="dress", valor=5, motivo="sin aprobar"),
                          dict(accion="peso_plantilla", objetivo="{n} head fit challenge 😱 Pause it!", valor=50, motivo="exagera"),
                          dict(accion="tope_semana", objetivo="escape", valor=14, motivo="salto grande")],
             "parte": "probé cosas"}
    est, notas = correr(llamar=lambda p: copy.deepcopy(malas), usar_gemini=True)
    igual([a for a in est["historial"] if a["estado"] == "aplicada"], [], "nada de eso se aplica:")
    igual(len([a for a in est["historial"] if a["estado"] == "rechazada"]), 5)
    igual(est["ajustes"], gd().estado_vacio()["ajustes"], "los ajustes quedan intactos:")


@prueba
def gerente_gemini_bien():
    buenas = {"acciones": [dict(accion="tope_semana", objetivo="fitall", valor=8, motivo="rinde x1,5"),
                           dict(accion="peso_plantilla", objetivo="{n} head fit challenge 😱 Pause it!", valor=1.8, motivo="x2,9")],
              "parte": "Subo FIT ALL y la plantilla de HEAD FIT."}
    est, notas = correr(llamar=lambda p: copy.deepcopy(buenas), usar_gemini=True)
    igual(est["ajustes"]["topes"].get("fitall"), 8)
    igual(est["ajustes"]["pesos_plantilla"].get("{n} head fit challenge 😱 Pause it!"), 1.8)
    assert all(a["origen"] == "gemini" for a in est["historial"])
    tiene(notas, "Gemini:")


@prueba
def gerente_gemini_basura_usa_reglas():
    for resp in (None, "texto", {"acciones": "no lista"}, [], {"otra": 1}):
        est, _ = correr(llamar=lambda p, r=resp: r, usar_gemini=True)
        assert all(a["origen"] == "reglas" for a in est["historial"]), resp
    def explota(p):
        raise RuntimeError("caído")
    est, _ = correr(llamar=explota, usar_gemini=True)
    assert est["historial"] and all(a["origen"] == "reglas" for a in est["historial"])


@prueba
def gerente_maximo_3_por_dia():
    muchas = {"acciones": [dict(accion="tope_semana", objetivo=k, valor=8, motivo="x") for k in ("escape", "cabezas", "fitall")] +
                          [dict(accion="peso_plantilla", objetivo="{n} head fit challenge 😱 Pause it!", valor=1.2, motivo="x"),
                           dict(accion="peso_plantilla", objetivo="Fit {n}'s head 🎰 Only 1% hit the jackpot", valor=0.5, motivo="x")]}
    est, _ = correr(llamar=lambda p: copy.deepcopy(muchas), usar_gemini=True)
    igual(len([a for a in est["historial"] if a["estado"] == "aplicada"]), 3)


@prueba
def gerente_aplicar_y_deshacer_simetricos():
    G = gd()
    cfg = copy.deepcopy(CONFIG_PRUEBA)
    for a in (dict(accion="peso_plantilla", objetivo="t", valor=1.7), dict(accion="tope_semana", objetivo="escape", valor=9),
              dict(accion="pausar_prueba", objetivo="escape"), dict(accion="reactivar_prueba", objetivo="slot")):
        est = G.estado_vacio()
        if a["accion"] == "reactivar_prueba":
            est["ajustes"]["pausadas"] = ["slot"]
        antes = copy.deepcopy(est["ajustes"])
        G.aplicar(est, a, cfg)
        assert est["ajustes"] != antes, a
        G.deshacer(est, a, cfg)
        igual(est["ajustes"], antes, f"deshacer {a['accion']}:")


@prueba
def gerente_ajustes_llegan_al_plan_y_a_los_titulos():
    import e4_plan
    import comun
    viejo = comun.cargar
    try:
        comun_cargar = lambda n, d=None: ({"ajustes": {"topes": {"escape": 9, "cinta": 1, "dress": 3, "goles": 99}, "pausadas": ["slot", "split", "x"]}}
                                          if n == "gerente_diario.json" else viejo(n, d))
        e4_plan.cargar = comun_cargar
        c = e4_plan._con_ajustes({"pruebas": copy.deepcopy(CONFIG_PRUEBA["pruebas"])})
        igual(c["pruebas"]["escape"]["max_semana"], 9)
        assert "max_semana" not in c["pruebas"]["cinta"], "el fijo no se toca por tope"
        assert "max_semana" not in c["pruebas"]["dress"], "lo no aprobado no se toca"
        igual(c["pruebas"]["goles"]["max_semana"], 2, "tope fuera de rango ignorado:")
        igual(c["pruebas"]["slot"]["listo"], False); igual(c["pruebas"]["split"]["listo"], True, "un fijo nunca se pausa:")
        e4_plan.cargar = lambda n, d=None: (_ for _ in ()).throw(ValueError("roto"))
        c2 = {"pruebas": {"a": {"listo": True}}}
        igual(e4_plan._con_ajustes(c2), c2, "archivo roto = plan igual que antes:")
    finally:
        e4_plan.cargar = viejo
    import variedad
    variedad._GERENTE = {"a": 1.5, "b": 99, "c": "x", "d": -3}
    igual([variedad._peso_gerente(k) for k in "abcde"], [1.5, 2.0, 1.0, 0.3, 1.0])
    variedad._GERENTE = None


# =====================================================================================================  SISTEMA 4: MOTOR DE FORMATOS
def motor_con_piezas_falsas():
    import motor_formatos as M
    M._hay, M._piezas = getattr(M, "_hay", M.hay_pieza), getattr(M, "_piezas", M.piezas_de)
    M.hay_pieza = lambda c, t: True
    M.piezas_de = lambda c, t: [f"{c}_0"]
    return M


def motor_restaurar(M):
    M.hay_pieza, M.piezas_de = M._hay, M._piezas


@prueba
def motor_specs_del_repo_validas():
    M = motor_con_piezas_falsas()
    try:
        specs = M.specs()
        assert "celebridad" in specs
        for k, s in specs.items():
            igual(M.validar(s), [], f"spec {k}:")
    finally:
        motor_restaurar(M)


@prueba
def motor_celebridad_30_semillas():
    import fabrica as F
    from variedad import Variedad
    M = motor_con_piezas_falsas()
    try:
        V = Variedad.cargar()
        vistas = set()
        for s in range(30):
            g, t, n, d, f = M.construir(M.specs()["celebridad"], f"x{s}", random.Random(s), V, "2026-12-31", F)
            vistas.add(g["celebridad"])
            nombres_cel = set(reglas.cargar()["produccion"]["celebridades"].values())
            assert any(x in t for x in nombres_cel), t
            igual(reglas.validar_titulo(t, n, "celebridad"), [], t)
            assert g["celebridad"] + "_0" in g["torsos"] and len(g["torsos"]) == 6, g["torsos"]
            assert len(n) == 3 and n[1] in nombres_cel
            assert g["dur"] == 6.6 and g["vueltas"] == 3 and g["spec"] == "celebridad"
            assert "{" not in d and "{" not in f
        igual(len(vistas), 3, "rota las 3 celebridades:")
    finally:
        motor_restaurar(M)


@prueba
def motor_sin_piezas_no_fabrica():
    import fabrica as F
    import motor_formatos as M
    viejo = M.hay_pieza
    M.hay_pieza = lambda c, t: False
    try:
        try:
            M.construir(M.specs()["celebridad"], "x", random.Random(1), None, "2026-12-31", F)
            raise AssertionError("tenía que negarse")
        except ValueError as e:
            assert "no hay recortes" in str(e)
    finally:
        M.hay_pieza = viejo


@prueba
def motor_base_cabezas():
    import fabrica as F
    from variedad import Variedad
    M = motor_con_piezas_falsas()
    try:
        spec = {**SPEC_OK, "id": "cabeza_celeb", "base": "cabezas", "perillas": {"vueltas": 4},
                "titulos": ["{n} head fit challenge 😱 {c} is in!"]}
        g, t, n, _, _ = M.construir(spec, "x", random.Random(3), Variedad.cargar(), "2026-12-31", F)
        assert g["celebridad"] in g["cabezas"] and g["vueltas"] == 4, g
        igual(reglas.validar_titulo(t, n, "cabezas"), [], t)
    finally:
        motor_restaurar(M)


@prueba
def motor_spec_fuera_de_reglas_no_fabrica():
    import fabrica as F
    M = motor_con_piezas_falsas()
    try:
        for mala in ({**SPEC_OK, "perillas": {"dur": 99}}, {**SPEC_OK, "base": "rueda"}, {**SPEC_OK, "titulos": ["IMPOSSIBLE LEVEL {n}"]}):
            try:
                M.construir(mala, "x", random.Random(1), None, "2026-12-31", F)
                raise AssertionError(f"tenía que negarse: {mala}")
            except ValueError:
                pass
    finally:
        motor_restaurar(M)


@prueba
def motor_gemini_propone():
    import motor_formatos as M
    dir_viejo = M.DIR
    M.DIR = TMP / "formatos"; M.DIR.mkdir(exist_ok=True)
    (M.DIR / "celebridad.json").write_text(json.dumps(SPEC_OK))
    M2 = motor_con_piezas_falsas()
    try:
        resp = {"specs": [
            {"id": "leyenda_cinta", "nombre": "LEGEND BELT", "base": "cinta", "piezas": {"especial": "leyenda"},
             "titulos": ["{n} vs {a} or {b} legends stop challenge 🔥🛑"]},
            {"id": "laser_show", "nombre": "LASER", "base": "laser", "titulos": ["{n} laser 🔥"]},
            {"id": "celebridad", "nombre": "DUPLICADA", "base": "cinta", "titulos": ["{n} vs {a} 🔥"]},
            {"id": "imposible_x", "nombre": "IMP", "base": "slot", "titulos": ["IMPOSSIBLE LEVEL 💀 {n}"]},
            "basura"]}
        nuevas = M2.proponer(llamar=lambda p: copy.deepcopy(resp), maximo=5)
        igual(nuevas, ["leyenda_cinta"])
        s = json.loads((M.DIR / "leyenda_cinta.json").read_text())
        igual(s["estado"], "propuesta", "lo que propone Gemini nunca sale al aire solo:")
        for r in (None, "x", {"specs": None}, {"specs": [1, 2]}):
            igual(M2.proponer(llamar=lambda p, r=r: r), [], f"respuesta {r!r}:")
    finally:
        motor_restaurar(M2)
        M.DIR = dir_viejo


@prueba
def motor_fabrica_arma_el_dia():
    """La fábrica (sin render) arma un video de la spec como cualquier otro tipo: título, formato, estilo B, hashtags."""
    import fabrica as F
    M = motor_con_piezas_falsas()
    try:
        F.SPECS = M.specs(); F.MOTOR_BASE = {k: s["base"] for k, s in F.SPECS.items()}
        sem = TMP / "semana"
        slots = [dict(fecha="2026-12-31", hora="14:00", tipo="celebridad"), dict(fecha="2026-12-31", hora="16:30", tipo="cinta")]
        man, _ = F.fabricar(slots, sem, random.Random(5), prefijo="t", renderizar=False)
        m = man[0]
        igual(m["formato"], "CRACK VS CELEBRITY"); igual(m["tipo"], "celebridad")
        igual(m.get("estilo"), "B", "sale como la copia de los virales:")
        assert len(m["titulo"]) <= 100 and "#" in m["titulo"], m["titulo"]
        igual(reglas.validar_titulo(m["titulo"], m["jugadores"], "celebridad"), [], m["titulo"])
        g = json.loads((sem / "guiones" / f"{m['id']}.json").read_text())
        assert g.get("celebridad") and g["v2"] and g["texto_fijo"] == "", g
        igual(F.SCRIPT["celebridad"], "render_cinta.py")
    finally:
        motor_restaurar(M)


@prueba
def motor_no_sale_sin_el_si_del_ceo():
    """Una spec solo puede estar en listo: true si su estado es 'aprobado' (el sí del CEO); las propuestas nunca salen al aire."""
    import e4_plan
    import motor_formatos as M
    for k, s in M.specs().items():
        if e4_plan.CONFIG["pruebas"].get(k, {}).get("listo"):
            igual(s.get("estado"), "aprobado", f"{k} está al aire sin aprobación:")
    igual(M.specs()["celebridad"]["estado"], "aprobado", "CRACK VS CELEBRITY (sí del CEO, #35):")


@prueba
def arranque_nunca_resuelto():
    """09/12 (CEO): el cuadro 0 de TODOS los estilos arranca en el punto más lejos de cualquier acierto."""
    import os
    import ritmo as RT
    for v2, b in (("0", "0"), ("1", "1"), ("1", "0")):
        os.environ["RITMO_V2"], os.environ["ESTILO_B"] = v2, b
        for dur, ev in ((6.6, [0.45, 2.65, 4.85]), (6.4, [0.45 + k * 1.28 for k in range(5)]), (6.0, [3.0, 0.2, 1.1, 4.4])):
            t0 = RT.tau(0, dur, ev)
            dist = min(min((t0 - e) % dur, (e - t0) % dur) for e in ev)
            hueco = max(((sorted(ev)[(i + 1) % len(ev)] - sorted(ev)[i]) % dur) for i in range(len(ev)))
            assert dist >= hueco / 2 - 0.01, (v2, b, dur, t0, dist)
            reales = RT.a_real(ev, dur)
            assert all(abs(RT.tau(r, dur, ev) - (e % dur)) < 0.02 or abs(abs(RT.tau(r, dur, ev) - (e % dur)) - dur) < 0.02
                       for r, e in zip(reales, sorted(ev, key=lambda e: (e - RT.offset(dur, ev)) % dur))), "el sonido cae donde se ve"
    os.environ.pop("RITMO_V2"); os.environ.pop("ESTILO_B")


# =====================================================================================================  BLOQUE C: ARCHIVO
@prueba
def archivo_formatos_fuera_del_plan_pero_recuperables():
    import e4_plan
    import fabrica as F
    arch = json.loads((AQUI / "formatos_archivados.json").read_text())["pruebas"]
    igual(len(arch), 18)
    for k in arch:
        assert k not in e4_plan.CONFIG["pruebas"], f"{k} sigue en el config"
    sem = TMP / "archivo"
    man, _ = F.fabricar([dict(fecha="2026-12-31", hora="12:00", tipo="favorito")], sem, random.Random(1), prefijo="a", renderizar=False)
    assert man and man[0]["titulo"], "un formato archivado tiene que poder volver"
    for k in ("favorito", "fitall", "vs", "dress"):
        sc = F.SCRIPT[k]
        assert (F.ROOT / sc).exists() or (F.ROOT / "archivo" / sc).exists(), sc


@prueba
def semaforo_honesto():
    import semaforo as S
    hoy = date(2026, 12, 9)
    pub = [dict(id=f"a{i}", fecha=d, video_id=f"v{d}{i}") for d in ("2026-12-09", "2026-12-10") for i in range(6)]
    vd = {(hoy - timedelta(days=i)).isoformat(): 78000 for i in range(1, 10)}
    igual(S.calcular(hoy, pub, vd)["color"], "verde", "todo bien:")
    r = S.calcular(hoy, pub[:-1], vd); igual(r["color"], "rojo"); tiene(r["rojo"], "Mañana")
    r = S.calcular(hoy, [dict(p, cancelado=True) if p["fecha"] == "2026-12-09" and p["id"] == "a0" else p for p in pub], vd)
    tiene(r["rojo"], "Hoy")
    vd2 = dict(vd); vd2["2026-12-08"] = vd2["2026-12-07"] = 40000
    tiene(S.calcular(hoy, pub, vd2)["rojo"], "cayeron")
    vd3 = dict(vd); vd3["2026-12-08"] = vd3["2026-12-07"] = 60000            # -23 %: no es rojo
    igual(S.calcular(hoy, pub, vd3)["color"], "verde", "caída chica:")
    igual(S.calcular(hoy, pub, {})["color"], "verde", "sin datos de vistas no inventa rojo:")
    r = S.calcular(hoy, pub, vd, bloqueados=[dict(fecha="2026-12-10", hora="14:00", tipo="cinta", bloqueado="video: sin audio")])
    tiene(r["rojo"], "frenó")
    igual(S.calcular(hoy, pub, vd, bloqueados=[dict(fecha="2026-12-20", bloqueado="x")])["color"], "verde", "frenado lejano:")
    html = (AQUI / "tablero" / "app.html").read_text()
    assert "semaforo.json" in html and 'amarillo.push("Técnico' in html, "el tablero tiene que usar el semáforo honesto"


@prueba
def parte_semanal_una_pagina():
    import parte_semanal as P
    hoy = date(2026, 12, 14)
    vd = {(hoy - timedelta(days=i)).isoformat(): 80000 + i * 1000 for i in range(1, 15)}
    pub, rend = publicados_falsos()
    pub = [dict(p, fecha="2026-12-10", titulo=f"Video {p['id']}") for p in pub]
    ger = {"historial": [dict(fecha="2026-12-09", accion="peso_plantilla", objetivo="x", estado="revertida", revertida_el="2026-12-12", evaluacion="cayó"),
                         dict(fecha="2026-12-10", accion="tope_semana", objetivo="escape", estado="confirmada")]}
    t = P.armar(hoy, vd, pub, rend, ger, [dict(cuando="2026-12-10T10:00", fallas=["x"]), dict(cuando="2026-12-11T10:00", fallas=[])], None)
    for parte in ("## 1. Vistas", "## 2. Monetización", "Faltan", "## 3.", "## 4.", "1 deshechos", "rehízo 1", "**Ninguna.**"):
        assert parte in t, (parte, t)
    assert len(t.splitlines()) < 40, "una página"
    t = P.armar(hoy, {}, [], {}, {}, [], "**#9 · algo**")
    assert "Sin datos" in t and "#9" in t
    vd = {(hoy - timedelta(days=i)).isoformat(): 130000 for i in range(1, 8)}
    assert "Llegamos" in P.armar(hoy, vd, [], {}, {}, [], None)
    olas = {"7d": {"familias": {"skills": dict(mediana=900000, mas_1M=50), "dress": dict(mediana=200000, mas_1M=15, top=[dict(titulo="Yamal vs Ronaldo Dressing", vistas=31e6)]),
                                "stop": dict(mediana=33000, mas_1M=1)}}}
    t = P.armar(hoy, vd, [], {}, {}, [], None, olas)
    assert "Qué está pegando" in t and "dress" in t and "lo nuestro" in t and "skills" not in t and "## 6." in t, t


# =====================================================================================================
# =====================================================================================================  13/12: RECETA, OJOS, ARQUITECTO, RITMO
@prueba
def receta_no_varia_antes_ni_en_la_prueba_del_crudo():
    import random
    import receta as RC
    g = {"crudo": True}
    igual(RC.aplicar(g, "cabezas", "2026-12-18", random.Random(1), M={}), {"crudo": True, "rapidez": 2, "tam": 1.0}, "semana crudo:")
    igual(g, {"crudo": True}, "en la prueba del CEO no se toca el guion:")
    g = {}
    igual(RC.aplicar(g, "split", "2026-12-14", random.Random(1), M={}), {"crudo": False}, "antes del 16/12:")
    igual(g, {}, "antes no se toca el guion:")
    igual(RC.aplicar({}, "rueda", "2026-12-30", M={}), None, "formato sin perillas:")


@prueba
def receta_varia_despues_dentro_de_rangos():
    import random
    import receta as RC
    rng = random.Random(3); vistos = set()
    for i in range(300):
        tipo = ["cabezas", "cinta", "split"][i % 3]; g = {}
        rec = RC.aplicar(g, tipo, "2026-12-27", rng, M={})
        assert rec["crudo"] in (True, False)
        if not rec["crudo"]:
            igual(set(rec), {"crudo"}, "sin crudo no hay tamaño ni velocidad:")
        else:
            assert rec["rapidez"] in (1, 2) and rec["tam"] in RC.PERILLAS[tipo]["tam"]
            if tipo == "split":
                assert rec["tam"] <= 1.0, "split nunca más grande que la pantalla"
            assert g["tam"] == rec["tam"] and g["rapidez"] == rec["rapidez"], "la receta llega al guion"
        vistos.add(json.dumps(rec, sort_keys=True))
    igual(vistos, {json.dumps({"crudo": False})}, "26/12 CEO: los 3 fijos siempre en estilo normal:")


@prueba
def receta_aprende_la_que_gana():
    import random
    import receta as RC
    filas = []
    for i in range(40):                                  # misma semana, mitad crudo (x2 de vistas) y mitad no
        c = i % 2 == 0
        filas.append(dict(tipo="cabezas", semana=(2026, 52), y=math.log1p(8000 if c else 4000) + random.Random(i).gauss(0, 0.2),
                          receta={"crudo": c, "rapidez": 2, "tam": 1.0} if c else {"crudo": False}))
    grupos = {}
    for f in filas:
        grupos.setdefault(1, []).append(f["y"])
    m = st.fmean(grupos[1])
    for f in filas:
        f["r"] = f["y"] - m
    M = RC.modelo(filas)
    assert M["fijos"]["crudo"]["true"]["efecto"] > M["fijos"]["crudo"]["false"]["efecto"] + 0.3, M
    rng = random.Random(5)
    n = sum(RC.aplicar({}, "cinta", "2026-12-28", rng, M=M)["crudo"] for _ in range(200))
    assert n == 0, f"26/12 CEO: el modo crudo no vuelve aunque el modelo lo prefiera ({n}/200)"


@prueba
def receta_observa_videos_viejos_por_fecha():
    import receta as RC
    pub = [dict(id="a", tipo="cabezas", fecha="2026-12-10", video_id="v1"), dict(id="b", tipo="cabezas", fecha="2026-12-17", video_id="v2"),
           dict(id="c", tipo="split", fecha="2026-12-24", video_id="v3", receta={"crudo": True, "rapidez": 1, "tam": 0.9}),
           dict(id="d", tipo="cabezas", fecha="2026-11-20", video_id="v4")]
    rend = {"videos": [dict(id=f"v{i}", vistas_48h=1000 * i, horas=60) for i in range(1, 5)]}
    obs = {o["receta"].get("crudo"): o for o in RC.observaciones(pub, rend)}
    igual(len(RC.observaciones(pub, rend)), 3, "el de noviembre (antes de 'limpio') no entra:")
    igual(obs[True]["receta"]["rapidez"], 1, "la receta anotada manda:")


@prueba
def receta_apagada_no_toca_nada():
    import receta as RC
    viejo = RC.CONFIG.get("receta")
    RC.CONFIG["receta"] = {"activa": False}
    try:
        g = {}
        igual(RC.aplicar(g, "cabezas", "2027-01-05", M={}), {"crudo": False}, "apagada:")
        igual(g, {}, "apagada no toca el guion:")
    finally:
        RC.CONFIG.pop("receta") if viejo is None else RC.CONFIG.__setitem__("receta", viejo)


@prueba
def ritmo_ventana_movil_y_regla_nueva():
    import ritmo_meta as ritmo
    from datetime import date as D, timedelta as T
    dias = [dict(day=(D(2026, 12, 13) - T(days=i)).isoformat(), views=100_000) for i in range(120)]
    r = ritmo.calcular(dias)
    igual(r["vistas_90d"], 9_000_000, "ventana de 90 días:")
    igual(r["ritmo_diario"], 100_000, "ritmo:")
    igual(r["para_20M_despues"]["ritmo_diario"], 222_222, "20 M / 90:")
    assert 100_000 < r["para_10M_antes_del_1_2"]["ritmo_diario"] < 130_000, r
    igual(ritmo.calcular([]), None, "sin datos:")


@prueba
def ojos_fallan_abiertos():
    import ojos
    igual(ojos.mirar("abc", llamar=lambda p: "basura"), None, "respuesta rara:")
    igual(ojos.comparar("abc", "def", llamar=lambda p: {"hola": 1}), None, "comparación rara:")
    def explota(p):
        raise RuntimeError("Gemini caído")
    igual(ojos.mirar("abc", llamar=explota), None, "Gemini caído:")
    igual(ojos.parte("dQw4w9WgXcQ"), {"file_data": {"file_uri": "https://www.youtube.com/watch?v=dQw4w9WgXcQ"}}, "id → link:")


def arq_falso():
    """Arquitecto con memoria en RAM y specs en una carpeta temporal (no toca datos reales)."""
    import arquitecto as A
    import motor_formatos as M
    mem = {}
    A._orig = getattr(A, "_orig", (A.cargar, A.guardar, M.DIR))
    A.cargar = lambda n, d=None: json.loads(json.dumps(mem.get(n, d)))
    A.guardar = lambda n, o: mem.__setitem__(n, json.loads(json.dumps(o)))
    d = TMP / f"formatos_{len(list(TMP.glob('formatos_*')))}"; d.mkdir()
    for f in A._orig[2].glob("*.json"):
        (d / f.name).write_text(f.read_text())
    M.DIR = d
    return A, M, mem


def arq_restaurar(A, M):
    A.cargar, A.guardar, M.DIR = A._orig


SPEC_ARQ = {"id": "selfie_crack", "nombre": "SELFIE WITH THE CRACK", "base": "cabezas", "origen": "viral 5M", "piezas": {},
           "perillas": {"dur": 7.0, "vueltas": 4}, "perillas_aprender": {"tam": [1.0, 1.15]}, "arranque": {"crudo": True, "tam": 1.0, "rapidez": 2},
           "titulos": ["{n} head fit challenge 😱 Pause it!", "Can you fit {n}'s head? 🤯", "Stop {n} at the right time 🛑"],
           "descripcion": "Stop when it fits", "fijado": "How many tries?"}


@prueba
def arquitecto_itera_con_ojos_y_sale_solo():
    MP = motor_con_piezas_falsas()
    A, M, mem = arq_falso()
    try:
        notas = iter([{"puntaje_nuestro": 52, "misma_mecanica": 8, "defectos": [], "diferencias": [{"que": "faces too small"}]},
                      {"puntaje_nuestro": 81, "misma_mecanica": 8, "defectos": [], "veredicto": "close"}])
        vistos = []
        reg = A.trabajar(dict(id="vid1", familia="fit", vistas=5_000_000), llamar=lambda p: {"decision": "spec", "spec": dict(SPEC_ARQ)},
                         render=lambda sid, extra, i: vistos.append((sid, extra)) or f"/tmp/{sid}_{i}.mp4",
                         comparar=lambda a, b: next(notas), mirar=lambda u: {"puntaje": 90}, lecciones=[])
        assert reg["resultado"].startswith("SALE SOLO"), reg
        igual(len(reg["vueltas"]), 2, "corta cuando pasa la vara:")
        igual(vistos[0][1], {"crudo": True, "tam": 1.0, "rapidez": 2}, "la muestra usa el arranque:")
        s = json.loads((M.DIR / "selfie_crack.json").read_text())
        igual(s["estado"], "aprobada_por_ojos", "estado:")
        auto = A.pruebas_automaticas()
        assert auto["selfie_crack"]["listo"] and auto["selfie_crack"]["prueba_videos"] == 3, auto
    finally:
        arq_restaurar(A, M); motor_restaurar(MP)


@prueba
def arquitecto_no_llega_a_la_vara_queda_propuesta():
    MP = motor_con_piezas_falsas()
    A, M, mem = arq_falso()
    try:
        reg = A.trabajar(dict(id="vid2", familia="fit"), llamar=lambda p: {"decision": "spec", "spec": dict(SPEC_ARQ)},
                         render=lambda sid, extra, i: "/tmp/x.mp4", mirar=lambda u: {},
                         comparar=lambda a, b: {"puntaje_nuestro": 60, "misma_mecanica": 9, "defectos": []}, lecciones=[])
        assert reg["resultado"].startswith("propuesta para el CEO"), reg
        igual(len(reg["vueltas"]), 3, "intenta 3 veces:")
        igual(json.loads((M.DIR / "selfie_crack.json").read_text())["estado"], "propuesta", "estado:")
        igual(A.pruebas_automaticas(), {}, "no sale solo:")
    finally:
        arq_restaurar(A, M); motor_restaurar(MP)


@prueba
def arquitecto_un_solo_automatico_y_apagable():
    MP = motor_con_piezas_falsas()
    A, M, mem = arq_falso()
    try:
        mem["arquitecto.json"] = {"trabajadas": [], "en_prueba": {"celebridad": {"desde": "2099-01-01", "estreno_hasta": "2099-01-05"}}, "historial": []}
        reg = A.trabajar(dict(id="vid3", familia="fit"), llamar=lambda p: {"decision": "spec", "spec": dict(SPEC_ARQ)},
                         render=lambda sid, extra, i: "/tmp/x.mp4", mirar=lambda u: {},
                         comparar=lambda a, b: {"puntaje_nuestro": 95, "misma_mecanica": 9, "defectos": []}, lecciones=[])
        assert "ya hay un formato automático" in reg["resultado"], reg
        mem["arquitecto.json"]["en_prueba"] = {}
        A.CONFIG["arquitecto"] = {"autonomo": False}
        reg = A.trabajar(dict(id="vid4", familia="fit"), llamar=lambda p: {"decision": "spec", "spec": dict(SPEC_ARQ, id="otro_fit")},
                         render=lambda sid, extra, i: "/tmp/x.mp4", mirar=lambda u: {},
                         comparar=lambda a, b: {"puntaje_nuestro": 95, "misma_mecanica": 9, "defectos": []}, lecciones=[])
        assert reg["resultado"].startswith("propuesta"), reg
    finally:
        A.CONFIG.pop("arquitecto", None); arq_restaurar(A, M); motor_restaurar(MP)


@prueba
def arquitecto_mecanica_nueva_va_a_la_cola_y_rangos():
    MP = motor_con_piezas_falsas()
    A, M, mem = arq_falso()
    try:
        reg = A.trabajar(dict(id="vid5", familia="meme", vistas=8_000_000), mirar=lambda u: {}, lecciones=[],
                         llamar=lambda p: {"decision": "nueva_mecanica", "nombre": "BALL REACTION", "como_es": "...", "que_hay_que_construir": "..."},
                         render=lambda *a: 1 / 0, comparar=lambda a, b: None)
        assert "mecánica nueva" in reg["resultado"], reg
        igual(mem["tareas_ia.json"]["tareas"][-1]["id"], "arquitecto_vid5", "pedido en la cola:")
        tiene(A.validar_extra(dict(SPEC_ARQ, perillas_aprender={"tam": [1.0, 2.5]})), "fuera de rango")
        tiene(A.validar_extra(dict(SPEC_ARQ, arranque={"rapidez": 3})), "fuera de rango")
        igual(A.validar_extra(SPEC_ARQ), [], "spec buena:")
        r = A.referencias(2, olas={"7d": {"familias": {
            "fit": {"canales_chicos_1M": 0, "top": [{"id": "a", "vistas": 9_000_000, "subs": 5_000_000, "dur": 30}]},
            "meme": {"canales_chicos_1M": 20, "top": [{"id": "b", "vistas": 2_000_000, "subs": 3_000, "dur": 20},
                                                     {"id": "c", "vistas": 3_000_000, "subs": 3_000, "dur": 20}]},
            "musica": {"canales_chicos_1M": 50, "top": [{"id": "z", "vistas": 9_000_000, "subs": 10, "dur": 20}]}}}}, ya=["c"])
        igual([x["id"] for x in r], ["b", "a"], "prioriza canales chicos, una por familia, sin repetir ni salir del nicho:")
    finally:
        arq_restaurar(A, M); motor_restaurar(MP)



# =====================================================================================================  15/12: LA COLA DE TAREAS
@prueba
def cola_el_despertador_conserva_los_pedidos_del_arquitecto():
    import despertador as D
    previas = [dict(id="alarma_x", tipo="ALARMA", que="vieja"), dict(id="arquitecto_a", tipo="ARQUITECTO", que="mecánica A", referencia="u"),
               dict(id="arquitecto_b", tipo="ARQUITECTO", que="mecánica B"), dict(id="gerente_1", tipo="GERENTE", que="g", prioridad=1),
               dict(id="arquitecto_a", tipo="ARQUITECTO", que="repetida"), dict(tipo="ARQUITECTO", que="sin id")]
    out = D.conservar(previas, {"arquitecto_b": "2026-12-15"}, {"gerente_1"})
    igual([t["id"] for t in out], ["arquitecto_a"], "quedan los pedidos sin hacer, sin repetir y sin las que rehace el despertador:")
    igual(out[0]["referencia"], "u", "el pedido queda entero:")


@prueba
def cola_guardar_avance_no_pierde_pedidos_en_paralelo():
    import guardar_avance as G
    mio = {"tareas": [dict(id="alarma_1", tipo="ALARMA"), dict(id="gerente_1", tipo="GERENTE")]}
    suyo = {"tareas": [dict(id="alarma_0", tipo="ALARMA"), dict(id="arquitecto_z", tipo="ARQUITECTO"), dict(id="gerente_1", tipo="GERENTE")]}
    igual([t["id"] for t in G.combinar("tareas_ia.json", mio, suyo)["tareas"]], ["alarma_1", "gerente_1", "arquitecto_z"])


@prueba
def cola_arquitecto_descarta_lo_que_necesita_video_real_y_corre_una_vez_por_dia():
    MP = motor_con_piezas_falsas()
    A, M, mem = arq_falso()
    try:
        reg = A.trabajar(dict(id="vid9", familia="meme", vistas=3_000_000), mirar=lambda u: {}, lecciones=[],
                         llamar=lambda p: {"decision": "descartar", "motivo": "compilation of real match clips"},
                         render=lambda *a: 1 / 0, comparar=lambda a, b: None)
        assert reg["resultado"].startswith("descartada"), reg
        assert "tareas_ia.json" not in mem, "no pide construir algo que no se dibuja"
        igual(A.ya_corrio(), False, "sin marca:")
        mem["arquitecto.json"] = {"trabajadas": [], "en_prueba": {}, "historial": [], "ultima_corrida": A.hoy_art().isoformat()}
        igual(A.ya_corrio(), True, "con la marca de hoy:")
        igual(A.ya_corrio(A.hoy_art() + __import__("datetime").timedelta(days=1)), False, "al otro día:")
    finally:
        arq_restaurar(A, M); motor_restaurar(MP)


EJEMPLO_MEC = (Path(__file__).resolve().parents[1] / "produccion" / "mecanicas" / "_ejemplo.py")


@prueba
def constructor_revisor_de_codigo():
    import constructor as C
    igual(C.revisar_codigo(EJEMPLO_MEC.read_text()), [], "el ejemplo pasa:")
    malo = "import os\nimport kit as K\nNOMBRE='x'\nPERILLAS={'dur':[5,8]}\nTITULOS=[]\ndef guion(rng): return K._fab()\ndef render(g, c): open('a')"
    p = C.revisar_codigo(malo)
    for t in ("import no permitido: os", "atributo privado", "no se puede usar open"):
        tiene(p, t)
    tiene(C.revisar_codigo("import kit as K\nx = K.ROOT"), "el kit no tiene ROOT")
    tiene(C.revisar_codigo("from PIL import Image\nImage.new('RGB',(1,1)).save('x.png')"), ".save")
    tiene(C.revisar_codigo("import numpy as np\nnp.load('a')"), ".load")
    tiene(C.revisar_codigo("x = '../pipeline/datos/config.json'"), "rutas")
    tiene(C.revisar_codigo("def guion(rng):\n  return getattr(rng, 'x')"), "getattr")
    tiene(C.revisar_codigo("x = (1).__class__"), "privado")
    tiene(C.revisar_codigo("def f(:"), "sintaxis")


def constructor_falso():
    """Constructor con memoria, specs, reglas y mecánicas en carpetas temporales (no toca nada real)."""
    import constructor as C
    import reglas as R
    A, M, mem = arq_falso()
    C._orig = getattr(C, "_orig", (C.cargar, C.guardar, C.MEC, R.RUTA, A._autonomo, C.revisar_video, C.REPORTES))
    C.REPORTES = TMP / "reportes_constructor"
    C.cargar, C.guardar = A.cargar, A.guardar
    d = TMP / f"mecanicas_{len(list(TMP.glob('mecanicas_*')))}"; d.mkdir()
    for f in ("kit.py", "_ejemplo.py"):
        (d / f).write_text((C._orig[2] / f).read_text())
    C.MEC = d
    r = TMP / f"reglas_{len(list(TMP.glob('reglas_*')))}.json"; r.write_text(C._orig[3].read_text())
    R.RUTA = r; R.cargar(recargar=True)
    A._autonomo = lambda: True
    C.revisar_video = lambda mp4: []
    return C, A, M, mem


def constructor_restaurar(C, A, M):
    import reglas as R
    C.cargar, C.guardar, C.MEC, R.RUTA, A._autonomo, C.revisar_video, C.REPORTES = C._orig
    R.cargar(recargar=True)
    arq_restaurar(A, M)


@prueba
def constructor_atiende_la_cola_de_punta_a_punta():
    import reglas as R
    MP = motor_con_piezas_falsas()
    C, A, M, mem = constructor_falso()
    try:
        mem["tareas_ia.json"] = {"tareas": [
            dict(id="arquitecto_aaa", tipo="ARQUITECTO", que="Mecánica nueva vista por el arquitecto en un viral de 8,080,000 vistas: sillas",
                 referencia="https://www.youtube.com/watch?v=aaa"),
            dict(id="arquitecto_bbb", tipo="ARQUITECTO", que="Mecánica nueva vista por el arquitecto en un viral de 14,470,000 vistas: "
                 "a compilation of real match highlights", referencia="https://www.youtube.com/watch?v=bbb"),
            dict(id="gerente_1", tipo="GERENTE", que="otra cosa")]}
        igual([t["id"] for t in C.pendientes()], ["arquitecto_bbb", "arquitecto_aaa"], "solo pedidos del arquitecto, más vistas primero:")
        llamadas = []
        def llamar(partes):
            llamadas.append(partes); return None
        reg = C.main(llamar=llamar)
        assert reg["resultado"].startswith("descartada"), reg
        igual(llamadas, [], "lo que necesita video real se descarta sin gastar Gemini:")
        assert "arquitecto_bbb" in mem["tareas_hechas.json"], "queda hecha"
        codigo = EJEMPLO_MEC.read_text()
        vueltas = []
        def llamar2(partes):
            vueltas.append(partes)
            if len(vueltas) == 1:
                return {"decision": "construir", "id": "toque_final", "codigo": "import os\n" + codigo}   # 1.ª vuelta: el revisor la frena
            return {"decision": "construir", "id": "otro_id", "codigo": codigo}
        reg = C.construir(C.pendientes()[0], llamar=llamar2, render=lambda b, c: ("x.mp4", None), muestra=lambda sid, i: "m.mp4",
                          comparar=lambda a, b: {"puntaje_nuestro": 82, "misma_mecanica": 8, "defectos": []})
        assert reg["resultado"].startswith("SALE SOLO"), reg
        igual(reg["spec"], "toque_final", "el id queda fijo desde la primera vuelta:")
        assert "import os" in vueltas[1][0]["text"] and "FIX THESE PROBLEMS" in vueltas[1][0]["text"], "la 2.ª vuelta corrige lo que vio el revisor"
        igual(vueltas[0][1], {"file_data": {"file_uri": "https://www.youtube.com/watch?v=aaa"}}, "Gemini mira el viral:")
        base = R.cargar(recargar=True)["motor_formatos"]["bases"]["toque_final"]
        igual((base["script"], base["mecanica"], base["piezas"]), ("render_mecanica.py", True, "ninguna"), "base nueva del motor:")
        spec = json.loads((M.DIR / "toque_final.json").read_text())
        igual(spec["estado"], "aprobada_por_ojos", "spec:")
        igual(M.validar(spec), [], "la spec pasa las reglas:")
        assert "toque_final" in mem["arquitecto.json"]["en_prueba"], "entra en la prueba de 3 videos"
        assert (C.MEC / "toque_final.py").exists()
        reg = C.construir(dict(id="arquitecto_ccc", tipo="ARQUITECTO", que="otra", referencia="https://www.youtube.com/watch?v=ccc"),
                          llamar=lambda p: {"decision": "construir", "id": "roto", "codigo": "import os"}, render=lambda b, c: 1 / 0,
                          muestra=lambda sid, i: 1 / 0, comparar=lambda a, b: None)
        assert reg["resultado"].startswith("ninguna versión"), reg
        igual(len(reg["vueltas"]), C.VUELTAS, "lo intenta 4 veces:")
        assert "roto" not in R.cargar(recargar=True)["motor_formatos"]["bases"] and not (C.MEC / "roto.py").exists(), "no deja restos"
        reg = C.construir(dict(id="arquitecto_ddd", tipo="ARQUITECTO", que="otra", referencia="https://www.youtube.com/watch?v=ddd"),
                          llamar=lambda p: {"decision": "construir", "id": "flojo", "codigo": codigo}, render=lambda b, c: ("x.mp4", None),
                          muestra=lambda sid, i: "m.mp4", comparar=lambda a, b: {"puntaje_nuestro": 50, "misma_mecanica": 5, "defectos": []})
        assert reg["resultado"].startswith("propuesta para el CEO"), reg
        igual(json.loads((M.DIR / "flojo.json").read_text())["estado"], "propuesta", "sin la vara queda para el CEO:")
    finally:
        constructor_restaurar(C, A, M); motor_restaurar(MP)



@prueba
def constructor_kit_dibuja_de_verdad():
    """Render real del ejemplo con el kit y el camino de la fábrica (guion_<base>). Necesita el entorno de render (cairo, ffmpeg)."""
    try:
        import cairocffi  # noqa: F401
    except ImportError:
        print("       (sin cairo en esta máquina: se prueba en GitHub)"); return
    import constructor as C
    sys.path.insert(0, str(C.PROD))
    import fabrica as F
    g = F._guion_mecanica("_ejemplo")("prueba_kit", random.Random(3), None, "2026-12-31")
    igual((g["id"], g["mecanica"], g["musica"]), ("prueba_kit", "_ejemplo", "propia"), "guion por la fábrica:")
    assert g["nombre"] and len(g["otros"]) == 3, g
    mp4, error = C.render_prueba("_ejemplo", TMP / "kit_ejemplo")
    assert not error, error
    igual(C.revisar_video(mp4), [], "el video dura lo que tiene que durar y se mueve:")
    assert (TMP / "kit_ejemplo" / "short_solo_efectos.mp4").exists(), "también la versión con solo efectos"


# ------------------------------------------------------------------ arquitecto v2 + motor STOP (26/12)
@prueba
def arquitecto_v2_motor_stop_reglas():
    import motor_stop as MS
    base = dict(perillas=dict(dur=7, vueltas=2, n_piezas=6, t_encaje=0.5))
    igual(MS.validar(dict(base, pieza="cabeza", objetivo="cuerpo_sin_cabeza", movimiento="caida")), [], "cabeza que cae sobre el cuerpo:")
    tiene(MS.validar(dict(base, pieza="torso", objetivo="piernas", movimiento="rueda")), "rueda")
    tiene(MS.validar(dict(base, pieza="cara", objetivo="grilla", movimiento="cinta")), "grilla")
    tiene(MS.validar(dict(base, pieza="cabeza", objetivo="hueco_cara", movimiento="cinta")), "no encaja")
    tiene(MS.validar(dict(pieza="cabeza", objetivo="marca", movimiento="giro", perillas=dict(dur=20))), "dur")
    assert MS.es_existente(dict(pieza="torso", objetivo="piernas", movimiento="cinta")), "CINTA ya existe"
    assert not MS.es_existente(dict(pieza="torso", objetivo="piernas", movimiento="caida")), "BODY DROP es nuevo"


@prueba
def arquitecto_v2_render_y_examen():
    import motor_stop as MS
    sys.path.insert(0, str(AQUI / "arquitecto_v2"))
    import examen as EX
    spec = dict(pieza="torso", objetivo="piernas", movimiento="caida", giros=["celebridad"],
                perillas=dict(dur=6.0, vueltas=2, n_piezas=6, t_encaje=0.5))
    mp4, info = MS.render(spec, TMP / "stop" / "body_drop.mp4", 3)
    assert mp4.exists() and info["momentos"], info
    igual(len(info["momentos"]), 2, "un encaje por vuelta:")
    r = EX.examinar(mp4)
    assert r["criterios"]["C"] and r["criterios"]["D"], r
    assert r["criterios"]["N"], f"BODY DROP no se parece a ningún formato publicado: {r}"


@prueba
def arquitecto_v2_ideas_y_prueba_y_error():
    import importlib.util
    sys.path.insert(0, str(AQUI / "arquitecto_v2"))
    spec_mod = importlib.util.spec_from_file_location("arquitecto_v2_mod", AQUI / "arquitecto_v2" / "arquitecto.py")
    A2 = importlib.util.module_from_spec(spec_mod)          # no confundir con pipeline/arquitecto.py (mismo nombre de archivo)
    spec_mod.loader.exec_module(A2)
    top = A2.ranking()
    assert top and not top[0][0]["existe"], "lo primero del ranking no puede ser un formato que ya existe"
    assert all(p["total"] <= 100 for p, _ in top)
    s = A2.completar(dict(pieza="cabeza", objetivo="cuerpo_sin_cabeza", movimiento="caida", giros=["saltos"]))
    igual(s["nombre"], "HEAD DROP", "nombre en pantalla:")
    s2, cambios = A2.corregir(s, dict(criterios=dict(C=True, N=True, M=False, G=True, D=True)), 0, random.Random(1))
    assert "saltos" not in s2["giros"] and cambios, "si no se mueve siempre, saca los saltos"
    s3, cambios = A2.corregir(s2, dict(criterios=dict(C=True, N=False, M=True, G=True, D=True)), 1, random.Random(1))
    assert s3["movimiento"] != "caida" and cambios, "si se parece a otro formato, cambia el movimiento"


@prueba
def arquitecto_v2_en_la_fabrica():
    """26/12 CEO ("Sí, pasalo"): los formatos aprobados del arquitecto v2 los arma la fábrica y los dibuja render_stop2.py."""
    sys.path.insert(0, str(AQUI.parent / "produccion"))
    import fabrica as F
    import subprocess
    from variedad import Variedad
    CONFIG_REAL = json.loads((AQUI / "config.json").read_text())
    assert "st_caida_cuerpo_cab_cele" in F.STOP2, "HEAD DROP + CELEB está aprobado"
    igual(F.SCRIPT["st_caida_cuerpo_cab_cele"], "render_stop2.py")
    for k in F.STOP2:
        assert k in CONFIG_REAL["pruebas"], f"{k} tiene su prueba en config.json"
        pr = CONFIG_REAL["pruebas"][k]
        igual((pr["prueba_videos"], pr["comparar"], pr["grupo_dia"], pr["hora"]), (3, "hora", "arquitecto_v2", "20:00"), f"{k}:")
        assert pr["desde"] >= "2027-01-01", f"{k} arranca desde el 1/1"
    V = Variedad.cargar()
    V.contadores = dict(V.contadores)
    g = F.guion_stop2("st_caida_cuerpo_cab_cele", "prueba_stop2", random.Random(5), V, "2027-01-01")
    assert g["protagonista"] in __import__("motor_stop").SUPER and len(g["otros"]) == 2, g
    assert "kylian_mbapp" not in g["otros_claves"], "Mbappé (0,32x) no va en el título"
    ruta = TMP / "prueba_stop2.json"
    g["id"] = "prueba_stop2_sist"
    ruta.write_text(json.dumps(g, ensure_ascii=False))
    r = subprocess.run([sys.executable, str(F.ROOT / "render_stop2.py"), str(ruta)], capture_output=True, text=True, cwd=F.ROOT)
    assert r.returncode == 0, r.stderr[-600:]
    out = F.ROOT / "salida" / "prueba_stop2_sist"
    try:
        assert (out / "short.mp4").exists() and (out / "short_solo_efectos.mp4").exists()
        info = json.loads(r.stdout.strip().splitlines()[-1])
        igual(info["protagonista"], g["protagonista"], "el protagonista del guion es el del video:")
    finally:
        shutil.rmtree(out, ignore_errors=True)


@prueba
def motor_elegir_reglas_y_render():
    """31/12: la familia "pausá para elegir" (la de WHO STOPS HIM). Reglas, combinaciones y un video real que pasa el examen v3."""
    sys.path.insert(0, str(AQUI.parent / "produccion"))
    import motor_elegir as ME
    sys.path.insert(0, str(AQUI / "arquitecto_v2"))
    import examen as EX
    tiene(ME.validar(dict(opciones="sobres", selector="marco", prueba="penal")), "penal no va con sobres")
    tiene(ME.validar(dict(opciones="arqueros", selector="flecha", prueba="penal")), "selector desconocido")
    tiene(ME.validar(dict(opciones="sobres", selector="marco", prueba="sobre", giros=["sorpresa"])), "walkout")
    assert ME.es_existente(dict(opciones="arqueros", selector="marco", prueba="penal")), "WHO STOPS HIM ya existe"
    assert len(ME.todas_las_combinaciones()) >= 60
    g1 = ME.guion(dict(opciones="defensores", selector="ruleta", prueba="regate", giros=[]), 11)
    g2 = ME.guion(dict(opciones="defensores", selector="ruleta", prueba="regate", giros=[]), 12)
    assert g1["firma"] != g2["firma"], "dos semillas, dos videos distintos"
    igual(g1["orden"][-1], g1["ganador"], "el que gana se revela al final:")
    g3 = ME.guion(dict(opciones="cracks", selector="cinta", prueba="carrera", giros=[], _protagonista="lamine_yamal"), 3)
    assert "lamine_yamal" in [c["clave"] for c in g3["cartas"]], "en la carrera corre el protagonista del título"
    mp4, info = ME.render(dict(opciones="defensores", selector="marco", prueba="regate", giros=["celebridad"]), TMP / "elegir.mp4", 5,
                          solo_efectos=TMP / "elegir_fx.mp4")
    assert mp4.exists() and (TMP / "elegir_fx.mp4").exists() and info["ganador"], info
    r = EX.examinar(mp4)
    assert r["criterios"]["C"] and r["criterios"]["R"] and r["criterios"]["G"] and r["criterios"]["D"], r


@prueba
def examen_v3_no_reprueba_who_stops_him():
    """31/12: el examen v2 reprobaba a WHO STOPS HIM (el mejor formato del canal, 7,2x y 4,8x su hora) por "no moverse todo el
    tiempo". El v3 mide ritmo (nunca quieto más de 1,3 s) y gancho del primer segundo, y lo aprueba."""
    sys.path.insert(0, str(AQUI.parent / "produccion"))
    sys.path.insert(0, str(AQUI / "arquitecto_v2"))
    import examen as EX
    import render_quienpara as RQP
    g = RQP.guion_nuevo(7, usados=set())
    mp4 = RQP.render(g, TMP / "quienpara.mp4")
    v2, v3 = EX.examinar_v2(mp4, excluir_formato="quienpara"), EX.examinar(mp4, excluir_formato="quienpara")
    assert not v2["criterios"]["M"], "el v2 lo reprobaba por movimiento"
    assert v3["criterios"]["R"] and v3["criterios"]["G"] and v3["criterios"]["L"], v3



@prueba
def stop_v2_copias_y_originales():
    """31/12: las copias fieles (Pause on 2027, Pause to charge) y las ideas originales (HIGHEST SIUUU, GOAT HIGH FIVE). Guiones
    con variación real y la puerta de calidad del arquitecto (fuente viral + recortes revisados) que frena a la familia ELEGIR."""
    sys.path.insert(0, str(AQUI.parent / "produccion"))
    import importlib.util
    import render_choca as RC
    import render_pausa as RP
    import render_siuuu as RS
    for gen in (RP.guion_2027, RP.guion_bateria, RS.guion, RC.guion):
        assert gen(1) != gen(2), f"{gen.__module__}: dos semillas, dos guiones distintos"
    g = RS.guion(5)
    assert g["alturas"][g["rompe"]] > g["record"] and sum(a > g["record"] for a in g["alturas"]) == 1, "un solo salto rompe el récord"
    c = RC.guion(5)
    assert c["gaps"].count(0) == 1 and c["gaps"][0] != 0 and c["gaps"][-1] != 0 or c["toca"] not in (0,), c
    sp = importlib.util.spec_from_file_location("a2_puertas", AQUI / "arquitecto_v2" / "arquitecto.py")
    A = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(A)
    assert A.puertas(A.completar(dict(opciones="defensores", selector="marco", prueba="regate", giros=[], motor="motor_elegir")))
    assert not A.puertas(dict(aprobada_por_ceo=True, recortes=["cuerpos/cristiano_ronaldo_1"]))


def main():
    filtro = sys.argv[1] if len(sys.argv) > 1 else ""
    fallas = 0
    corridas = [f for f in PRUEBAS if filtro in f.__name__]
    for f in corridas:
        try:
            f()
            print(f"OK     {f.__name__}")
        except Exception:
            fallas += 1
            print(f"FALLA  {f.__name__}\n" + "".join("       " + x + "\n" for x in traceback.format_exc().splitlines()[-6:]))
    shutil.rmtree(TMP, ignore_errors=True)
    print(f"\n{len(corridas) - fallas} de {len(corridas)} escenarios OK")
    sys.exit(1 if fallas else 0)


if __name__ == "__main__":
    main()
