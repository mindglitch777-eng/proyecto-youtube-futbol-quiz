# Arquitecto v2: medición por fases (26/12)

Examen fijo (pipeline/arquitecto_v2/examen.py), calibrado con 14 videos publicados y los 18 rechazados.
Criterios: C se construyó · N nuevo (distancia >= 0,55 a lo publicado) · M se mueve >= 90 % del tiempo y >= 10 % de pantalla ·
G primer segundo >= 10 % · D 5,5-12 s · L limpio (<= 35 % de pantalla en movimiento).

| Fase | Qué cambió | Aprueban | Nota media |
|---|---|---|---|
| Antes | arquitecto viejo, sus 18 formatos reales (16-25/12) | 0/18 | 68,2 |
| 2 | motor STOP con recortes reales + catálogo + puntaje | 7/12 | 74,1 |
| 3 | cabezas más grandes, caída más tupida, lluvia de señuelos, filtro de recortes malos | 12/12 | 88,9 |
| 4 | criterio L (no amontonado) agregado; sin lluvia de torsos | 12/12 | 85,7 |

Banco de 12 casos: los virales de "pausar" de más vistas del catálogo, uno por mecánica (arquitecto.py casos_banco).
Detalle: banco_fase2.json, banco_fase3.json, banco_fase4.json, examen_arquitecto_viejo.json.
