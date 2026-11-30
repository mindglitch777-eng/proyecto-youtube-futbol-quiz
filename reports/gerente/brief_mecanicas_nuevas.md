# Encargo del CEO (30/11): 3 mecánicas nuevas, misma lógica, juego distinto

**Pedido del CEO:** "usemos exactamente lo que funciona y hagamos formatos distintos que llamen la misma atención con la misma
lógica, con jugadores virales, o lógica igual pero mecánica distinta de juego".

**Reglas a cumplir (medidas en 7 virales de 6 a 31 M, reports/gerente/30_medicion_virales.md, y en las REGLAS V2 de estrategia.md sección 0):**
- Duración: 6 s, en loop sin costura.
- Arranque: el cuadro 0 ya en movimiento y lejos del acierto.
- Sin carteles de acierto.
- Ventana de acierto de 80 a 160 ms.
- Entre 8 y 11 objetos en pantalla.
- Solo SUPERESTRELLAS y LEYENDAS.
- Nada debajo de Y=1450.
- Que funcione con las dos variantes de la prueba A/B (A = texto fijo + marco + aceleración, B = sin texto, sin marco y a velocidad constante).
  Usá `ritmo.tau`, `ritmo.a_real` y `ritmo.marco`: ya respetan ESTILO_B.

## Las 3 mecánicas (en este orden)
1. **SPLIT FACE (Goal Clash, 21 M):**
   - Pantalla en 4 filas.
   - Cada fila tiene la mitad izquierda de la cara de un crack, fija.
   - La mitad derecha pasa por un carrusel vertical de caras de otros cracks.
   - Hay que parar cuando las 4 mitades coinciden: una sola vez en el loop, y de a una por fila en el tiempo.
   - Título: "Stop when the faces match".
2. **ERAS WHEEL (collage de Ronaldinho, 12,5 M):**
   - Rueda con el MISMO jugador en 8 épocas o camisetas (Messi Barça 2009, PSG, Inter Miami, Argentina 2022...).
   - Hay que parar en la que pide el título ("Stop on Messi 2022").
   - Si faltan fotos por época, sumalas con fotos_wikimedia.
3. **% QUADRANTS (TURBO06, 6,9 M):**
   - 4 cuadrantes, cada uno con una superestrella y un % de dificultad (49 / 69 / 89 / 99 %).
   - Cada uno con su propia mecánica rápida de parar, con velocidad creciente según el %.
   - El espectador elige "cuál pasás".
   - Usá `render_fitall`/`render_cabezas` como base.

**Cómo se entrega:**
- Cada una entra como PROPUESTA con muestra (Issue "propuesta" + `pipeline/propuestas/<id>.json`) y con `"listo": false`.
- El CEO aprueba con un "sí".
- Hacé de a una por turno (máximo 2 tareas). Empezá por la 1 (SPLIT FACE), que es la más distinta de lo que ya tenemos.
