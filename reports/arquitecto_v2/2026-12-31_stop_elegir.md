# STOP "pausá para elegir" + examen v3 (31/12)

Pedido del CEO (31/12): que el arquitecto cree formatos STOP realmente virales, con muchísimas variantes, y ver ejemplos.

## Lo que mostraron los datos
- WHO STOPS HIM (pausás para elegir arquero y mirás si ataja) es el mejor formato del canal: 18.586 y 12.461 vistas a las 48 h en el
  lugar de las 20:00 (mediana de esa hora ~2,6 K) = 7,2x y 4,8x. FIT ALL CELEBS 2,1x-2,4x.
- El examen v2 del arquitecto le ponía 41 y 33 (reprobado por "se mueve 10 % del tiempo").
- Medido sobre 54 videos publicados del 20 al 28/12: ningún número de movimiento predice las vistas (correlación de rangos v2 -0,12,
  v3 -0,01). El examen sirve como piso de calidad, no como adivino: lo que decide es la prueba de 3 videos contra su hora.

## Examen v3 (pipeline/arquitecto_v2/examen.py)
- Cambia M (moverse el 90 % del tiempo) por R (nunca quieto más de 1,3 s y algo cambia en >= 55 % de los cuadros) y G pasa a medir
  el pico del primer segundo (>= 10 % de la pantalla).
- De los 12 videos publicados que rindieron >= 2x su hora: v2 aprobaba 3, v3 aprueba 8 (WHO STOPS HIM, SLOT, FIT ALL CELEBS...).
  Sigue reprobando GLOW UP y ESCAPE (primer segundo quieto). Los que no aprueban por N son publicados parecidos entre sí.
- Banco fijo de 12 casos de encajar (el del 26/12) con el v3: ver banco_encajar_examen_v3_2026-12-31.json.

## Motor nuevo: produccion/motor_elegir.py
opciones (arqueros, defensores, cracks, celebridades, sobres) x selector (marco, ruleta, cinta, luz) x prueba (penal, regate, tiro,
carrera, sobre) x giros (celebridad, sorpresa) = 84 combinaciones válidas; con protagonista, qué 4 opciones y en qué orden, quién gana,
colores, fondo, velocidad, bpm y sonidos, salen más de mil millones de videos distintos.
- Banco ELEGIR (12 combinaciones nuevas, examen v3): ver banco_elegir_examen_v3_2026-12-31.json.
- El arquitecto ya busca en las dos familias (ranking, prueba y error, propuestas). render_stop2.py dibuja las dos.
- 6 propuestas en pipeline/formatos_stop/el_*.json con estado "propuesta": la fábrica no las usa hasta el sí del CEO.
