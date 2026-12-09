#!/usr/bin/env python3
"""
SEMÁFORO HONESTO (09/12, bloque C punto 11, sí del CEO). Antes se ponía rojo por cualquier error técnico pasajero y asustaba de más.
Ahora ROJO es solo lo que de verdad pega en el canal:
  1. hoy o mañana no tienen sus 6 videos programados en YouTube;
  2. las vistas por día cayeron más de 30 % (promedio de los últimos 2 días completos contra los 7 anteriores);
  3. el control de calidad frenó un video de hoy o mañana (y todavía no hay reemplazo).
AMARILLO: lo técnico (un workflow falló, la vigilancia encontró algo) y lo que espera una decisión del CEO. Eso lo agrega la página.
VERDE: el resto.
Escribe pipeline/datos/semaforo.json; lo lee el tablero (pipeline/tablero/app.html). Corre en cada publicación.
"""
import sys
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

ART = timezone(timedelta(hours=-3))
CAIDA = 0.70


def calcular(hoy, publicados, vd, por_dia=6, bloqueados=()):
    rojo, info = [], {}
    for d in (hoy, hoy + timedelta(days=1)):
        n = sum(1 for p in publicados if p.get("fecha") == d.isoformat() and p.get("video_id")
                and not p.get("cancelado") and not p.get("reemplazado"))
        info[d.isoformat()] = n
        if n < por_dia:
            rojo.append(f"{'Hoy' if d == hoy else 'Mañana'} ({d.strftime('%d/%m')}) tiene {n} de {por_dia} videos programados en YouTube")
    ult = [vd[x] for x in ((hoy - timedelta(days=i)).isoformat() for i in (1, 2)) if x in vd]
    prev = [vd[x] for x in ((hoy - timedelta(days=i)).isoformat() for i in range(3, 10)) if x in vd]
    if len(ult) == 2 and len(prev) >= 4:
        a, b = sum(ult) / 2, sum(prev) / len(prev)
        info["vistas"] = dict(ultimos_2=int(a), semana_anterior=int(b))
        if a < b * CAIDA:
            rojo.append(f"Las vistas cayeron {100 - 100 * a / b:.0f} %: {int(a):,} por día contra {int(b):,} la semana anterior".replace(",", "."))
    for m in bloqueados:
        if m.get("fecha") in (hoy.isoformat(), (hoy + timedelta(days=1)).isoformat()):
            rojo.append(f"El control de calidad frenó {m['fecha'][8:]}/{m['fecha'][5:7]} {m.get('hora', '')} ({m.get('tipo')}): {str(m.get('bloqueado'))[:120]}")
    return dict(color="rojo" if rojo else "verde", rojo=rojo, info=info,
                hora=datetime.now(ART).isoformat(timespec="minutes"))


def bloqueados_publicables(publicados):
    import json
    from comun import RAIZ
    hechos = {p["id"] for p in publicados if p.get("video_id")}
    out = []
    for vj in list((RAIZ / "produccion").glob("semana_*/videos.json")) + [RAIZ / "pipeline" / "datos" / "semana_actual.json"]:
        try:
            d = json.loads(vj.read_text())
        except Exception:
            continue
        for m in (d.get("videos", []) if isinstance(d, dict) else d):
            if m.get("bloqueado") and m.get("id") not in hechos:
                out.append(m)
    return out


def main():
    from comun import cargar, guardar
    import gerente_diario as G
    pub = cargar("publicados.json", [])
    s = calcular(datetime.now(ART).date(), pub, G.vistas_diarias(), bloqueados=bloqueados_publicables(pub))
    guardar("semaforo.json", s)
    print("SEMÁFORO:", s["color"].upper(), *("\n- " + x for x in s["rojo"]))


if __name__ == "__main__":
    main()
