#!/usr/bin/env python3
"""
GERENTE DIARIO (09/12, sistema 3 de 4, pedido del CEO). Decide cosas CHICAS todos los días, sin Claude, dentro de barandas fijas:

  1. EVALÚA lo que hizo antes: cada acción se mide a los 3 días contra las vistas diarias del canal de los 3 días previos.
     Si el canal cayó más de 15 % → la acción se DESHACE sola ("revertida"). Si no → "confirmada".
  2. FRENO DE MANO: si los últimos 2 días el canal cae más de 25 % contra la semana anterior, deshace TODO lo de los últimos 7 días
     y ese día no toca nada.
  3. PROPONE: arma candidatos con reglas fijas (plantillas que rinden x2 salen más, las de x0,5 menos; topes de pruebas que rinden)
     y Gemini elige entre ellos con el libro de reglas (reglas_canal.json) y los números. Sin Gemini usa los candidatos de reglas.
  4. BARANDA: cada acción pasa por reglas.validar_accion (lista cerrada de acciones, rangos, enfriamiento de 3 días por objetivo,
     máx 3 por día, nunca los fijos, nunca formatos sin el sí del CEO). Lo que no pasa no se aplica y queda anotado por qué.

Lo que cambia vive en pipeline/datos/gerente_diario.json → "ajustes" (lo leen variedad.py para los títulos y e4_plan.py para
los topes y pausas). Nada se borra ni se publica: solo pesos y topes.
"""
import json
import statistics as st
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reglas  # noqa: E402

ART = timezone(timedelta(hours=-3))
ARCHIVO = "gerente_diario.json"


def _cargar(n, d):
    from comun import cargar
    return cargar(n, d)


def _guardar(n, obj):
    from comun import guardar
    guardar(n, obj)


def estado_vacio():
    return dict(historial=[], ajustes=dict(pesos_plantilla={}, topes={}, pausadas=[]), partes=[])


# ---------------------------------------------------------------- datos
def vistas_diarias(serie=None):
    """{fecha: vistas de ese día} desde vivo.json (rama datos-vivos): canal_serie = [[hora, total_vistas, subs], ...]."""
    if serie is None:
        try:
            r = subprocess.run(["git", "show", "origin/datos-vivos:vivo.json"], capture_output=True, text=True, timeout=60)
            serie = json.loads(r.stdout).get("canal_serie", []) if r.returncode == 0 else []
        except Exception:
            serie = []
    ult = {}
    for t, total, *_ in serie:
        if isinstance(total, (int, float)):
            ult[t[:10]] = total                                                # el último total de cada día
    dias = sorted(ult)
    return {d: ult[d] - ult[a] for a, d in zip(dias, dias[1:])
            if (date.fromisoformat(d) - date.fromisoformat(a)).days == 1 and ult[d] >= ult[a]}


def promedio(vd, desde, hasta):
    xs = [v for d, v in vd.items() if desde <= d <= hasta]
    return (sum(xs) / len(xs), len(xs)) if xs else (None, 0)


def medidas_pruebas(publicados, rend, hoy):
    """{tipo: {n, ratio}}: mediana de sus últimos 6 a 48 h contra la mediana del canal de los últimos 14 días."""
    por, canal = {}, []
    for x in sorted(publicados, key=lambda x: x.get("fecha", "")):
        r = rend.get(x.get("video_id"))
        if not r or r.get("horas", 0) < 48 or r.get("vistas_48h") is None or x.get("reemplazado"):
            continue
        por.setdefault(x["tipo"], []).append(r["vistas_48h"])
        if (hoy - date.fromisoformat(x["fecha"])).days <= 14:
            canal.append(r["vistas_48h"])
    med = st.median(canal) if canal else None
    if not med:
        return {}
    return {k: dict(n=len(xs[-6:]), ratio=round(st.median(xs[-6:]) / med, 2)) for k, xs in por.items()}


# ---------------------------------------------------------------- aplicar / deshacer
def aplicar(est, a, config):
    aj = est["ajustes"]
    t, obj, val = a["accion"], a["objetivo"], a.get("valor")
    if t == "peso_plantilla":
        a["antes"] = aj["pesos_plantilla"].get(obj, 1.0); aj["pesos_plantilla"][obj] = float(val)
    elif t == "tope_semana":
        a["antes"] = aj["topes"].get(obj, config["pruebas"][obj].get("max_semana", 7)); aj["topes"][obj] = int(val)
    elif t == "pausar_prueba":
        a["antes"] = False
        if obj not in aj["pausadas"]:
            aj["pausadas"].append(obj)
    elif t == "reactivar_prueba":
        a["antes"] = True
        aj["pausadas"] = [x for x in aj["pausadas"] if x != obj]


def deshacer(est, a, config):
    aj = est["ajustes"]
    t, obj = a["accion"], a["objetivo"]
    if t == "peso_plantilla":
        if a.get("antes", 1.0) == 1.0:
            aj["pesos_plantilla"].pop(obj, None)
        else:
            aj["pesos_plantilla"][obj] = a["antes"]
    elif t == "tope_semana":
        if a.get("antes") == config["pruebas"].get(obj, {}).get("max_semana", 7):
            aj["topes"].pop(obj, None)
        else:
            aj["topes"][obj] = a["antes"]
    elif t == "pausar_prueba":
        aj["pausadas"] = [x for x in aj["pausadas"] if x != obj]
    elif t == "reactivar_prueba":
        if obj not in aj["pausadas"]:
            aj["pausadas"].append(obj)


# ---------------------------------------------------------------- evaluar lo anterior
def evaluar(est, vd, hoy, config):
    G = reglas.cargar()["gerente_diario"]
    notas = []
    for a in est["historial"]:
        if a.get("estado") != "aplicada":
            continue
        f = date.fromisoformat(a["fecha"])
        despues_hasta = (f + timedelta(days=G["evaluar_a_los_dias"])).isoformat()
        if despues_hasta > (hoy - timedelta(days=1)).isoformat():
            continue                                                           # todavía no hay 3 días completos después
        base, nb = promedio(vd, (f - timedelta(days=3)).isoformat(), (f - timedelta(days=1)).isoformat())
        desp, nd = promedio(vd, (f + timedelta(days=1)).isoformat(), despues_hasta)
        if not base or nd < 2 or nb < 2:
            a["estado"] = "confirmada"; a["evaluacion"] = "sin datos de vistas suficientes: queda"; continue
        cambio = desp / base
        a["evaluacion"] = f"canal {int(base):,}/día antes → {int(desp):,}/día después (x{cambio:.2f})"
        if cambio < G["revertir_si_cae"]:
            deshacer(est, a, config); a["estado"] = "revertida"; a["revertida_el"] = hoy.isoformat()
            notas.append(f"DESHECHA {a['accion']} {a['objetivo']}: {a['evaluacion']}")
        else:
            a["estado"] = "confirmada"
            notas.append(f"confirmada {a['accion']} {a['objetivo']}: {a['evaluacion']}")
    return notas


def freno_de_mano(est, vd, hoy, config):
    """True si el canal se cayó fuerte: deshace lo de los últimos 7 días."""
    G = reglas.cargar()["gerente_diario"]
    ult, n1 = promedio(vd, (hoy - timedelta(days=2)).isoformat(), (hoy - timedelta(days=1)).isoformat())
    prev, n2 = promedio(vd, (hoy - timedelta(days=9)).isoformat(), (hoy - timedelta(days=3)).isoformat())
    if not ult or not prev or n1 < 2 or n2 < 4 or ult >= prev * G["freno_de_mano_si_canal_cae"]:
        return False, None
    desde = (hoy - timedelta(days=7)).isoformat()
    for a in est["historial"]:
        if a.get("estado") in ("aplicada", "confirmada") and a["fecha"] >= desde:
            deshacer(est, a, config); a["estado"] = "revertida"; a["revertida_el"] = hoy.isoformat()
            a["evaluacion"] = f"freno de mano: canal {int(ult):,}/día vs {int(prev):,}/día la semana anterior"
    return True, f"FRENO DE MANO: el canal hace {int(ult):,}/día contra {int(prev):,}/día (-{100 - 100 * ult / prev:.0f} %): deshice lo de la semana"


# ---------------------------------------------------------------- proponer
def candidatos(banco, medidas, config, ajustes):
    """Propuestas con reglas fijas (lo que haría un gerente prudente). Gemini elige entre estas y puede sumar otras."""
    c = []
    for tpl, b in banco.items():
        n, r = b.get("n", 0), b.get("ratio", 1.0)
        actual = ajustes["pesos_plantilla"].get(tpl, 1.0)
        if n >= 4 and r >= 2.0 and actual < 1.5:
            c.append(dict(accion="peso_plantilla", objetivo=tpl, valor=1.5, motivo=f"rinde x{r} con {n} videos"))
        elif n >= 4 and r <= 0.5 and actual > 0.5:
            c.append(dict(accion="peso_plantilla", objetivo=tpl, valor=0.5, motivo=f"rinde x{r} con {n} videos"))
    for k, v in config["pruebas"].items():
        if not v.get("listo") or k in reglas.cargar()["produccion"]["fijos"]:
            continue
        m = medidas.get(k, {})
        tope = ajustes["topes"].get(k, v.get("max_semana", 7))
        if m.get("n", 0) >= 4 and m.get("ratio", 0) >= 1.3 and tope < 14 and not v.get("tope_duro"):
            c.append(dict(accion="tope_semana", objetivo=k, valor=min(14, tope + 1), motivo=f"rinde x{m['ratio']} (n={m['n']})"))
        elif m.get("n", 0) >= 4 and m.get("ratio", 1) < 0.6 and tope > 1:
            c.append(dict(accion="tope_semana", objetivo=k, valor=max(1, tope - 1), motivo=f"rinde x{m['ratio']} (n={m['n']})"))
    return c


def elegir_con_gemini(cands, contexto, llamar=None):
    """Gemini elige hasta 3 acciones (de los candidatos u otras de la lista cerrada). None si no contesta bien."""
    import os
    if llamar is None:
        if not os.environ.get("GEMINI_API_KEY"):
            return None
        from comun import gemini
        llamar = lambda partes: gemini(partes, json_out=True, intentos=2, timeout=180)  # noqa: E731
    texto = ("You are the daily manager of a football YouTube Shorts channel. You can only make SMALL, reversible changes. "
             "Every action is checked by code and auto-reverted if channel views drop. Be conservative: 0 to 3 actions; "
             "prefer actions backed by more measured videos. Rules book:\n" + reglas.para_gemini("titulos", "produccion", "gerente_diario") +
             "\n\nData (JSON):\n" + json.dumps(contexto, ensure_ascii=False)[:24000] +
             "\n\nRule-based candidates:\n" + json.dumps(cands, ensure_ascii=False) +
             "\n\nAnswer JSON: {\"acciones\": [{\"accion\": one of " + json.dumps(list(reglas.cargar()["gerente_diario"]["acciones"])) +
             ", \"objetivo\": \"exact template text or format key\", \"valor\": number, \"motivo\": \"short reason in Spanish\"}], "
             "\"parte\": \"2-line summary in Rioplatense Spanish for the CEO\"}")
    try:
        r = llamar([{"text": texto}])
    except Exception:
        return None
    if not isinstance(r, dict) or not isinstance(r.get("acciones"), list):
        return None
    return r


# ---------------------------------------------------------------- todo
def correr(hoy=None, est=None, config=None, banco=None, publicados=None, rend=None, vd=None, llamar=None, usar_gemini=True):
    from comun import CONFIG
    hoy = hoy or datetime.now(ART).date()
    config = config or CONFIG
    est = est if est is not None else _cargar(ARCHIVO, estado_vacio())
    for k, v in estado_vacio().items():
        est.setdefault(k, v)
    for k, v in estado_vacio()["ajustes"].items():
        est["ajustes"].setdefault(k, v)
    banco = banco if banco is not None else _cargar("titulos_banco.json", {})
    publicados = publicados if publicados is not None else _cargar("publicados.json", [])
    rend = rend if rend is not None else {v["id"]: v for v in _cargar("rendimiento.json", {}).get("videos", [])}
    vd = vd if vd is not None else vistas_diarias()
    if any(p.get("fecha") == hoy.isoformat() for p in est["partes"]):
        return est, ["el gerente ya decidió hoy"]                              # corre 6 veces por día con la publicación: decide 1 vez
    notas = evaluar(est, vd, hoy, config)
    frenado, motivo = freno_de_mano(est, vd, hoy, config)
    if frenado:
        notas.append(motivo)
    elif len(vd) < 5:
        notas.append("menos de 5 días de vistas medidas: hoy solo evalúo, no toco nada")
    else:
        medidas = medidas_pruebas(publicados, rend, hoy)
        cands = candidatos(banco, medidas, config, est["ajustes"])
        ctx = dict(vistas_diarias={d: vd[d] for d in sorted(vd)[-14:]}, plantillas=banco, formatos=medidas,
                   pruebas={k: dict(listo=v.get("listo"), max_semana=v.get("max_semana"), tope_duro=v.get("tope_duro"))
                            for k, v in config["pruebas"].items()},
                   ajustes=est["ajustes"], ultimas_acciones=est["historial"][-12:])
        g = elegir_con_gemini(cands, ctx, llamar) if usar_gemini else None
        propuestas = (g["acciones"] if g else cands)[:5]
        if g and g.get("parte"):
            notas.append("Gemini: " + str(g["parte"])[:400])
        vctx = dict(pruebas=config["pruebas"], banco=banco, historial=est["historial"], hoy=hoy.isoformat(), medidas=medidas,
                    pausadas=set(est["ajustes"]["pausadas"]),
                    pausadas_por_gerente={a["objetivo"] for a in est["historial"] if a["accion"] == "pausar_prueba" and a["estado"] in ("aplicada", "confirmada")})
        for a in propuestas:
            a = {k: a.get(k) for k in ("accion", "objetivo", "valor", "motivo")}
            ok, por = reglas.validar_accion(a, vctx)
            a.update(fecha=hoy.isoformat(), origen="gemini" if g else "reglas", base_vistas=promedio(vd, (hoy - timedelta(days=3)).isoformat(),
                                                                                                       (hoy - timedelta(days=1)).isoformat())[0])
            if ok:
                aplicar(est, a, config); a["estado"] = "aplicada"
                notas.append(f"APLICADA {a['accion']} {a['objetivo']} → {a.get('valor')} ({a.get('motivo')})")
            else:
                a["estado"] = "rechazada"; a["rechazo"] = por
                notas.append(f"rechazada {a['accion']} {a['objetivo']}: {por}")
            est["historial"].append(a)
    est["historial"] = est["historial"][-300:]
    est["partes"] = (est["partes"] + [dict(fecha=hoy.isoformat(), notas=notas)])[-60:]
    return est, notas


def main():
    est, notas = correr()
    _guardar(ARCHIVO, est)
    print("GERENTE DIARIO:\n- " + "\n- ".join(notas or ["nada para hacer hoy"]))


if __name__ == "__main__":
    main()
