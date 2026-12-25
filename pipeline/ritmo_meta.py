#!/usr/bin/env python3
"""
MEDIDOR DE RITMO REAL HACIA LA MONETIZACIÓN (13/12, hueco 5 de la auditoría).

El gerente sumaba las vistas de TODA la vida de los videos subidos en los últimos 90 días. YouTube cuenta otra cosa: las vistas de
Shorts GANADAS en los últimos 90 días (una ventana móvil: lo viejo se cae). Además, desde el 01/02/2027 la meta para quien se postula
pasa de 10 M a 20 M en 90 días. Este medidor usa las vistas por día del canal (analytics.json → canal.por_dia) y responde:
  - cuántas vistas lleva la ventana de 90 días hoy;
  - qué ritmo diario hace falta para llegar a 10 M antes del 01/02/2027 y a 20 M después;
  - a cuántas veces el ritmo actual (últimos 7 días) equivale cada meta.
No toca nada: solo mide. El gerente lo muestra en su parte.

    python3 pipeline/ritmo_meta.py
"""
from datetime import date, timedelta

from comun import cargar

CAMBIO_REGLA = date(2027, 2, 1)
META_VIEJA, META_NUEVA = 10_000_000, 20_000_000


def calcular(por_dia=None, hoy=None, campo="views"):
    if por_dia is None:
        por_dia = (cargar("analytics.json", {}).get("canal") or {}).get("por_dia", [])
    vistas = {d["day"]: int(d.get(campo) or 0) for d in por_dia if d.get("day")}
    if not vistas:
        return None
    ultimo = max(date.fromisoformat(k) for k in vistas)
    hoy = hoy or ultimo
    def suma(desde, hasta):
        return sum(v for k, v in vistas.items() if desde <= date.fromisoformat(k) <= hasta)
    v90 = suma(ultimo - timedelta(days=89), ultimo)
    v7 = suma(ultimo - timedelta(days=6), ultimo)
    ritmo = v7 / 7 if v7 else 0
    def necesario(meta, fecha_limite):
        """Ritmo diario constante que hace falta para que la ventana de 90 días llegue a `meta` el día `fecha_limite`.
        Ventana en esa fecha = lo que queda adentro de lo ya ganado + días nuevos × ritmo."""
        dias_nuevos = max(1, (fecha_limite - ultimo).days)
        if dias_nuevos >= 90:
            return round(meta / 90)
        queda = suma(fecha_limite - timedelta(days=89), ultimo)
        return max(0, round((meta - queda) / dias_nuevos))
    n10 = necesario(META_VIEJA, CAMBIO_REGLA - timedelta(days=1))
    n20 = round(META_NUEVA / 90)
    return dict(ultimo_dia=ultimo.isoformat(), vistas_90d=v90, ritmo_diario=round(ritmo),
                para_10M_antes_del_1_2=dict(ritmo_diario=n10, veces_el_actual=round(n10 / ritmo, 1) if ritmo else None),
                para_20M_despues=dict(ritmo_diario=n20, veces_el_actual=round(n20 / ritmo, 1) if ritmo else None),
                nota="Ventana móvil de 90 días con las vistas por día del canal (todas las fuentes; los Shorts son ~95%).")


def calcular_interesadas(por_dia_interesadas=None, hoy=None):
    """25/12: el mismo cálculo con las VISTAS INTERESADAS (engagedViews), que es lo que YouTube cuenta para entrar al
    Programa de Socios ("YPP eligibility ... will be based on Engaged Shorts views", support.google.com/youtube/answer/10059070).
    None si todavía no hay datos (el pedido por día de engagedViews se suma a analytics.json el 25/12)."""
    if por_dia_interesadas is None:
        por_dia_interesadas = (cargar("analytics.json", {}).get("canal") or {}).get("por_dia_interesadas", [])
    r = calcular(por_dia_interesadas, hoy, campo="engagedViews") if por_dia_interesadas else None
    if r:
        r["nota"] = "Vistas interesadas por día (lo que cuenta YouTube para monetizar Shorts)."
    return r


def texto(r):
    if not r:
        return "ritmo: sin datos de vistas por día"
    a, b = r["para_10M_antes_del_1_2"], r["para_20M_despues"]
    return (f"Ventana de 90 días: {r['vistas_90d']:,} · ritmo actual {r['ritmo_diario']:,}/día · "
            f"10 M antes del 1/2 pide {a['ritmo_diario']:,}/día (x{a['veces_el_actual']}) · "
            f"20 M después pide {b['ritmo_diario']:,}/día (x{b['veces_el_actual']})")


if __name__ == "__main__":
    print("Vistas:", texto(calcular()))
    ri = calcular_interesadas()
    print("Vistas interesadas (las que cuentan para monetizar):", texto(ri) if ri else "todavía sin datos")
