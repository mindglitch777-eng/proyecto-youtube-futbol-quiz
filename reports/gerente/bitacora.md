# Bitácora del Gerente IA · Futbol Edition

Cada día el Gerente anota acá lo que vio, lo que decidió (y por qué, con números) y qué tiene que revisar después.
Antes de decidir, lee las últimas entradas: así no repite decisiones, sigue lo que dejó pendiente y mide si sus cambios funcionaron.

Formato de cada entrada:
## AAAA-MM-DD
- **Vi:** (3-5 hechos con números; aclarar la confianza de cada uno y las ADVERTENCIAS del día)
- **Decidí e hice:** (cambio · motivo · las 6 preguntas del manual: n datos / dato sano / otra explicación / peor caso y cómo se deshace / cómo se mide / mío o del CEO)
- **No toqué (a propósito):** (lo que esperé por falta de datos o porque un cambio anterior todavía está en evaluación)
- **Revisar el AAAA-MM-DD:** (qué y con qué número se confirma o se revierte)
- **Para el CEO:** (solo lo que necesita su decisión; si no hay nada, "nada")

## 2026-11-11 (entrada inicial, armada con el CEO)
- **Vi:** canal +85 % en la mediana a las 48 h (1.938 → 3.590). HEAD FIT y WHEEL son las estrellas (5,1x y 3,4x el canal; WHEEL +140 %).
  STOP cae (-33 %, 0,8x). FIT ALL: 1.088-2.541 vistas en sus 3 primeros (WHEEL/HEAD FIT 15-23k los mismos días).
- **Decidí e hice:** FIT ALL deja de ser promovido (vuelve a prueba). Extras de los 3 formatos de 20 s: mié 11, jue 12 y vie 13 a las 18:30.
  Vigía: se corrigió la falsa alarma de "no subidos" en horarios ya cubiertos por videos viejos.
- **Revisar el 2026-11-14:** FIT ALL con ≥4 videos medidos (si < 0,5x del STOP, la poda lo saca). Los 3 de 20 s a las 48 h: ¿superan 3.000?
  STOP: si sigue < 0,7x del canal una semana más, proponer al CEO bajar de 2 a 1 por día y darle el lugar a WHEEL/HEAD FIT.
- **Para el CEO:** nada.

## 2026-11-11 (tarde) · primera propuesta con prototipo
- **Vi:** la fábrica de prototipos funciona de punta a punta (Issue #3, hoja en reports/propuestas/p001/hoja.jpg).
  En las muestras se ven 2 defectos visuales de formatos viejos: DRESS UP tiene un rectángulo negro sobre el pecho del
  jugador de la izquierda, y BALLON D'OR 100 % deja un hueco transparente en las manos del jugador antes de que llegue el trofeo.
- **Decidí e hice:** nada en la grilla (la propuesta espera al CEO).
- **Revisar el 2026-11-12:** pedirle al Ingeniero (jueves) que arregle esos 2 defectos antes de que DRESS o BALLON D'OR vuelvan a salir.
- **Para el CEO:** Issue #3 (bajar el STOP a 1 por día) con su prueba visual.

## 2026-11-13 · Ingeniero
- **Ingeniero:** 2 formatos de prueba nuevos con `"listo": false`: **CONVEYOR STOP** (`cinta`, variante de WHEEL: torsos de 6 superestrellas
  colgados de una cinta aérea sobre las piernas de una estrella) y **HEAD SLOT** (`slot`, variante de HEAD FIT: tragamonedas de cabezas de
  6 superestrellas que desemboca en el cuello; JACKPOT + monedas). Solo superestrellas, con una estrella en el cuadro 0. Avanzan a saltos y
  el PERFECT!/JACKPOT! se ve solo mientras la pieza correcta está calzada. Propuesta p002 con 3 muestras de cada uno (Issue #7).
  La prueba de humo con --render dio TODO OK. No toqué render_balon.py ni DRESS: los tiene la sesión principal.
- **Para el CEO:** Issue #7 (aprobar o no CONVEYOR STOP y HEAD SLOT; si entran, que alternen con WHEEL/HEAD FIT, sin sumarse como extras).

## 2026-11-13 · Gerente IA (turno diario)
- **Vi:** 821 suscriptores; 699 K de 10 M vistas de Shorts en 90 días (7 %). Últimas 24 h ~58 K vistas y ~48 subs (11-12/11: ~45 K y ~30; confianza baja, 1 día).
  Mediana del canal a las 48 h esta semana 2.490 (antes 6.044, -59 %): efecto de los 9-15 videos por día. WHEEL 8.117 (alta) pero cansado (últimos 4 = 36 % de los anteriores).
  HEAD FIT 15.207 (3 medidos, baja). Originalidad 86, inspector 0 defectos, sin advertencias, todos los workflows OK. 14/11: 7 videos con HEAD FIT 2 veces (subidos antes del arreglo).
- **Decidí e hice:** (1) CEO aprobó #6 y #7 → `piernas`, `cinta`, `slot` con `listo: true` (máx. 3/semana) + freno nuevo en e4_plan.py: máx. 1 variante de WHEEL/HEAD FIT por día.
  6 preguntas: n = 0 videos propios (son pruebas, no promoción) / dato sano, sin advertencias / la aprobación es del CEO; el freno sale de la lección del 13/11 / peor caso: 3 formatos flojos ocupan lugares de prueba → la poda los saca, o se vuelve a `listo: false` / se mide con 4 videos de cada uno a las 48 h / del CEO (aprobado), el freno es mío.
  (2) Respondí la consulta #4 (DRESS UP): sigue pausado; arreglar + acortar; 2 pruebas con propuesta; si < 120 % visto, se saca. Le pedí el arreglo al Ingeniero.
  (3) Cerré #3 según la decisión del CEO (STOP 2 por día).
- **No toqué (a propósito):** WHEEL 1 por día (cambio del 13/11 en evaluación); el doble HEAD FIT del 14/11 (ya subido; borrar/editar es del CEO); FIT ALL (el cerebro ya casi no lo elige); A/B del arranque del STOP (sin ganador: 44/56 %).
- **Revisar el 2026-11-16:** WHEEL a 1 por día: ¿vuelve a pasar 5 K a las 48 h? ¿Vistas diarias vuelven a ~70 K? Primeras variantes nuevas en la grilla.
- **Revisar el 2026-11-18:** 2.º STOP del día contra el 1.º (hoy ~2.350 vs ~10.500): si sigue igual, volver a presentar 1 por día.
- **Revisar el 2026-11-24:** piernas/cinta/slot con 4 videos: poda o sigue.
- **Para el CEO:** respuesta de DRESS UP en el Issue #4.

## 2026-11-14 · Gerente IA (turno diario)
- **Vi:** 874 suscriptores (+53 en un día); 758 K de 10 M vistas (8 %). Mediana de la semana a 48 h 2.143 (-63 %), todavía arrastra los días de 9-15 subidas.
  HEAD FIT llegó a 4 medidos: 9.459 (confianza media), pero sus últimos vienen bajando (-71 %, baja). WHEEL 6.842 (alta), cansado (24 %). STOP +28 %.
  Originalidad 88, inspector 41 sin defectos, reserva 12/12, todos los workflows OK, sin advertencias. 15/11 con sus 6 (1 WHEEL, 1 HEAD FIT); 16/11 trae el primer LEGS WHEEL.
- **Decidí e hice:** CEO decidió en #4 (DRESS): arreglo el lunes 16/11, 2 pruebas antes del 20/11, fecha límite 22/11; si no está o queda < 120 % visto o < mediana, se saca para siempre. Le pasé el pedido al Ingeniero.
  6 preguntas: n = 1 video (por eso se prueba, no se decide) / dato sano / ola "dress" subiendo a favor / peor caso: 2 lugares de prueba flojos, se saca el 22/11 / se mide % visto y vistas 48 h / del CEO (decidido).
  En la grilla, nada: el cambio del 13/11 está en evaluación.
- **No toqué (a propósito):** WHEEL 1 por día y las variantes (recién arrancan); HEAD FIT 2 veces hoy (ya subido); WHO IS THIS (1 video, 96 % visto: el cerebro casi no lo elige).
- **Revisar el 2026-11-16:** WHEEL ≥ 5 K a 48 h con 1 por día; propuesta DRESS si el Ingeniero lo terminó.
- **Revisar el 2026-11-18:** 2.º STOP vs 1.º; tendencia de HEAD FIT con 1 por día.
- **Revisar el 2026-11-22:** DRESS (fecha límite del CEO). **2026-11-24:** piernas/cinta/slot con 4 videos.
- **Para el CEO:** nada.

## 2026-11-15 · DECISIÓN DEL CEO (cargada por Claude, sesión principal)
- **Sale el STOP clásico** de la grilla (desde el 07/11: mediana 1.650 a 48 h, mejor 4.043, 0 videos de 10 K en 10 medidos; ocupaba 2 de 6 lugares).
- **Salen los quiz**: WHO IS THIS, PRICE TAG, BALLON Q y CAREER (listo:false; 182-1.251 vistas, 92 % visto).
- **Enfoque**: la mecánica que funciona (PARAR en el momento justo) con otras lógicas y mucha variedad. Grilla: WHEEL y HEAD FIT fijos + 4 lugares de prueba que reparte el cerebro entre LEGS WHEEL, CONVEYOR STOP, HEAD SLOT (hasta 2 variantes distintas por día), BALLON D'OR, FIT ALL, SIUUU, PENALTY y GOAT CIRCLE. Prueba ≤4 por semana; nunca un formato repetido en el día.
- Reserva: sin STOP (4 retirados); se repone con WHEEL y HEAD FIT.
- Pendiente de explicarle al CEO y decidir: WALL, TRIDENT y FIND (no son de la lógica de parar).
- **Revisar el 20/11**: vistas por día y videos de 10 K por día contra la semana anterior (~60 K y ~1,5).
- 15/11 (madrugada) CEO: también salen TRIDENT y FIND (no son de la lógica de parar; WALL ya no estaba en rotación). El CEO borra en YouTube Studio los 5 programados que no van (STOP 15/11 13:00 y 23:00, BALLON Q 15/11 17:00, STOP 16/11 13:00 y 21:30; marcados "reemplazado" en publicados.json) y la fábrica los cubre con extras de la lógica nueva: 15/11 13:00 HEAD SLOT, 17:00 CONVEYOR STOP, 23:00 GOAT CIRCLE · 16/11 13:00 FIT ALL, 21:30 CONVEYOR STOP.

## 2026-11-15 · PEDIDO DEL CEO PARA EL INGENIERO (lunes 16/11) · 3 formatos nuevos con la lógica de PARAR
El CEO aprobó probar las 3 ideas (todas con superestrellas en el cuadro 0, títulos solo con estrellas, premio visual al parar bien):
1. **STOP ON YOUR FAVORITE** (lo arma Claude, sesión principal, hoy 15/11): la pelota rebota entre 6 superestrellas; parás en tu favorito. Mercado: "CAN YOU STOP THE BALL ON YOUR FAVORITE PLAYER?" 1,3 M en 3 días.
2. **STOP TO ESCAPE** (Ingeniero): estrellas encerradas (laberinto/jaula); parar en el momento justo abre la puerta de tu estrella; tensión de "quién se salva". Mercado: "DISC SPEED CHALLENGE · WHO will GET OUT?" 1,1 M; "Ronaldo & Yamal vs MONSTER in the SECRET MAZE" 3,5 M.
3. **SKILL STOP** (Ingeniero): duelo "Ronaldo x Yamal" de habilidades (recortes animados, sin descargar videos de YouTube); hay que parar justo en el caño/gol. Mercado: "Ronaldo x Yamal Skills" 4 M (lo más visto de la semana).
Además del lunes: el arreglo de DRESS (rectángulo negro + más corto) con fecha límite 22/11 (#4).
Cada uno: produccion/render_<nombre>.py, en fabrica.py y config.json con "listo": false, propuesta con prototipo. **Al aprobarse**, poné en config "estreno_hasta": fecha +7 días: el planificador les asegura 3 lugares en su primera semana (mecanismo nuevo del 15/11) y después compiten en el cerebro.
- 15/11 Claude: **STOP ON YOUR FAVORITE en rotación** (idea aprobada por el CEO): 6 caras grandes (3 estrellas de hoy + 3 leyendas: Ronaldinho, Zidane, Beckham, Henry, Zlatan; aro dorado "LEGEND"), la pelota salta y hay que pausar en tu favorito. Estreno hasta el 24/11 (3 lugares asegurados). Kaká queda afuera: su foto es de otra persona (revisar assets/fotos/kak_*). Pedido del CEO: sumar leyendas también en los otros formatos cuando haya recortes buenos.

## 2026-11-15 · AUDITORÍA (Claude, sesión principal) · puntos aplicados por pedido del CEO ("haz los puntos necesarios")
Informe: https://claude.ai/artifact/RbAWMuQCwvrBkKqZLhhaRX
- **A1 Medición**: 24 horarios fijos (antes "cada hora" corría 3-4 veces por día) + una medición extra después de cada publicación y cada vigilancia.
- **A2 Poda nueva**: contra la mediana del canal (antes contra STOP); protege formatos con un video de 10 K entre sus últimos 4; poda si los últimos 3 quedan debajo de la mediana; cada cambio queda en poda.json "historial". **FIT ALL vuelve** (la poda vieja lo había sacado el 14/11 sin avisar).
- **A3 Vigilancia**: 12 horarios fijos; además mira pasos que fallan dentro de una corrida, si cada robot corrió lo que tiene que correr (desde el 17/11), medición fresca (máx. 3 h), si el Gerente/Ingeniero guardaron su trabajo, y avisa podas/promociones en un Issue con etiqueta "aviso".
- **A4 Hoja de control diaria**: la fábrica sube control.jpg al Release del día (4 cuadros por video). El Gerente la mira cada día. 1.ª revisión (17/11): PENALTY mostraba "80 % GOLAZO!" y el nombre cortado → arreglado.
- **B1 Semana de volumen 19-25/11**: 8 por día; los 2 extra (18:30 y 22:15) solo para familias WHEEL, CABEZAS y ELEGÍ. Se compara contra la semana de 6.
- **B2 Familias**: máximo 2 por familia por día (WHEEL: rueda/piernas/cinta · CABEZAS: cabezas/slot/fitall · ELEGÍ: favorito/circulo · MOMENTO: balon/siuu/penal).
- **B3 Métrica que manda**: videos de 10 K o más por día (hoy 0,86 en los últimos 7 días medidos) y vistas por día (~52 K). Meta: 3 y 110 K. En gerente.json "norte" y en la página.
- **C2 Pruebas A/B**: se cancelan las de STOP; nuevas: título de WHEEL ("vs" contra "Find X's real body") y FAVORITE con o sin leyendas.
- **D1**: fábrica semanal archivada.
- **Revisar el 23/11**: semana de volumen (fuertes por día y vistas por día) y si la vigilancia nueva detectó algo.

## 2026-11-15 · DATOS DE LA IA DE YOUTUBE STUDIO (los pidió el CEO) · lo que no da la API
- Vistos vs. deslizados (14 días): mejores WHEEL "X vs Y or Z" 66,2 %, DRESS 66,0 %, "Find Yamal's real body" 64,8 %, FIND 70-72 % (pero se van antes del final: 1-2,5 K). Peores: STOP clásico 36-42 %, un FIT ALL 37,5 %.
- Nuestro público mira en otros canales: desafíos de pausa (caras, siluetas, cuerpos), comparativas cara a cara (CR7 vs Messi, Haaland vs Lewandowski) y jugadas virales (Yamal, CR7, Neymar, Bellingham).
- Horarios: sábado pico 11-15 h, domingo 12-15 h; semana parejo 11-00 h, jueves y viernes fuerte después de las 21 h. → En la semana de volumen el lugar extra del fin de semana pasa a las 12:00.
- Vistas diarias del feed de Shorts: 9/11 35.678 · 10/11 63.851 · 11/11 28.390 (el peor: muchos deslizamientos) · 12/11 43.098 · 13/11 65.826 · 14/11 52.893.
- **PEDIDO PARA EL INGENIERO (lunes 16/11)**: además de STOP TO ESCAPE y SKILL STOP, un **VS STOP** (comparativa cara a cara con la lógica de parar: dos estrellas, parás y gana el que elegiste / el medidor decide). Es el 2.º interés de nuestro público.
- **GERENTE, cada lunes**: pedile al CEO que le pregunte a la IA de YouTube Studio los "vistos vs. deslizados" de la semana (no hay API para eso) y sumalo al análisis.

## 2026-11-15 · MODO SIMPLE PARA EL CEO (pedido del CEO)
Ver estrategia.md sección 00: un solo mensaje el lunes con todo lo pendiente; martes a domingo avisar solo si hace falta el CEO; el CEO puede decidir escribiéndole directo al Gerente en su sesión fija. Las propuestas siguen necesitando su "sí".

## 2026-11-15 · TRANQUILIDAD PARA EL CEO (3 máquinas nuevas, pedidas por el CEO)
- **Permiso de Google**: la vigilancia prueba en cada corrida que Google siga aceptando el permiso del canal; si lo rechaza, alarma con los pasos exactos (README sección 3.5 → secreto YT_REFRESH_TOKEN).
- **Semáforo** en la página (Resumen): verde = no hay que hacer nada · amarillo = algo para decidir · rojo = algo roto.
- **Balance quincenal** (balance.yml, el 1 y el 15 de cada mes, sin IA): últimas 2 semanas contra las 2 anteriores (vistas y suscriptores por día, videos de 10 K por día, semanas para 10 M), veredicto y recomendaciones; Issue "aviso". Gerente: leelo y actuá sobre sus recomendaciones.

## 2026-11-15 · ENGAGEMENT (respuestas de la IA de YouTube Studio a las 10 preguntas del CEO) · aplicado por Claude
- Hallazgos: >15 K vistas = 55-66 % vistos y 170-220 % visto (se repite 2 veces); <3 K = 36-45 % vistos. Caída fuerte a los 5,5-6 s (videos de 7 s); pico de repeticiones a los 2,5-3,2 s. Más suscriptores: WHEEL con Messi/Ronaldo/Yamal/Mbappé (2,2-2,6 cada 1.000). El público comenta EN QUÉ INTENTO lo logró. Duración óptima 7-9 s. Duelos: Ronaldo vs Messi, Yamal vs Mbappé/Vinícius. Recomienda 2-4 por día con 2-3 h de separación y 3-4 hashtags.
- Hice: CTA "HOW MANY TRIES? COMMENT 👇" y comentario fijado de intentos en todos los formatos de parar; descripción con la misma pregunta; máximo 4 hashtags; separación ≥1,5 h en la semana de 8 (extras a las 11:00 y 18:30; afuera 22:15); prueba A/B nueva: HEAD FIT 6,4 s contra 8 s; guía de engagement en estrategia.md para todo formato nuevo.
- Pendiente del CEO: la IA recomienda 2-4 videos por día; nuestra prueba de 8 sigue hasta el 22/11 y el 24/11 se decide con números (videos de 10 K por día y vistas por día).

## 2026-11-15 · DECISIÓN DEL CEO: cantidad de videos por día
Se termina la prueba de 8 por día (16-22/11) y el **24/11** se decide con números: videos de 10 K por día y vistas por día contra la semana anterior. Si 8 no mejora → 6. Si 6 tampoco mejora → probar 4 por día con 2-3 h de separación (lo que recomienda la IA de YouTube). Gerente: el 24/11 presentale al CEO la comparación en tu mensaje y esperá su "sí".

## 2026-11-15 · Gerente IA (turno diario)
- **Vi:** métrica que manda: 1,0 video de 10 K por día (meta 3) y ~47 K vistas por día (meta 110 K). 887 suscriptores (+11 en el día; el anterior +58).
  HEAD FIT 13.115 (5 medidos, media); WHEEL 7.471 (15, alta) ya sin cansancio. Originalidad 88 → 77 (bien). Inspector 58 sin defectos, reserva 12/12, workflows OK
  (TABLERO falló 1 vez a las 06:22 al publicar la página; la corrida anterior y las siguientes del sistema andan). Advertencia: el 17/11 sin videos subidos todavía: es el tope de ~10 subidas cada 24 h, no una falla.
  Hoja de control del 16-17/11 armada a mano (esos lotes son anteriores a la máquina): 4 videos del 17/11 con defectos.
- **Decidí e hice:** cancelé (sin subir) PENALTY 15:00 ("80 % GOLAZO!"), GOAT CIRCLE 17:00 (Pedri, "Antoine"), HEAD FIT 21:30 y WHEEL 23:00 (secundarios) del 17/11 y lancé la fábrica con esos 4 como extras rehechos (mismos formatos y horas).
  6 preguntas: n = 4 videos revisados cuadro por cuadro / dato sano (lo vi) / no hay otra explicación: se fabricaron antes de los arreglos (05:20 UTC vs 05:54 y 15:54) / peor caso: la fábrica falla y el 17/11 queda con 4 huecos → la reserva (12) los cubre; se deshace borrando "cancelado" / se mide: mañana el 17/11 tiene sus 8 y los nuevos se ven bien / mío (arreglar fallas, A4).
- **No toqué (a propósito):** 16/11 con 3 de la familia WHEEL y un extra a las 22:15 (el CONVEYOR de las 21:30 lo eligió el CEO); el extra de PIERNAS a las 22:15 del 17/11 (45 min de los vecinos, se ve bien; regla nueva aplica desde el 18/11).
- **Revisar el 2026-11-16:** los 4 rehechos del 17/11 (a ojo) y que el 17/11 tenga sus 8 subidos; WHEEL a 1 por día a las 48 h; entrega del Ingeniero.
- **Revisar el 2026-11-20/22/24:** vistas y videos de 10 K por día (20/11), DRESS (22/11), cantidad por día para el CEO (24/11).
- **Para el CEO:** nada.

## 2026-11-16 (tarde) · Gerente IA · DRESS UP
- El Ingeniero terminó el arreglo de DRESS (commit 24f99d2): sin rectángulos negros, 6,8 s (antes 11,4 s), solo superestrellas. Propuesta p004 con 2 muestras: Issue #13. Sigue `listo: false` hasta el "sí" del CEO.
- **Revisar el 2026-11-22:** si aprobado, los 2 videos a las 48 h (≥120 % visto y ≥ mediana del canal); si no, DRESS sale para siempre.

## 2026-11-16 · Ingeniero
- **Ingeniero:** (1) DRESS UP (#4) arreglado: el rectángulo negro venía de pelado.busto (el relleno fuera de la foto se tomaba como
  camiseta); ahora es fondo, revisado a ojo en los 15 bustos. Versión corta de 6,8 s (antes 11,4 s): 4 accesorios a 1,55 s y el loop
  empalma antes; solo superestrellas; sin tonos amarillos. Sigue listo:false; avisado al Gerente para su propuesta.
  (2) Formato nuevo **VS STOP** (`vs`, listo:false), pedido del 15/11: 2 superestrellas cara a cara + medidor de duelo; pausar con la
  pelota en la zona dorada corona a tu estrella (la corona se ve solo mientras está en la zona). Propuesta p005 (Issue #14).
  (3) Arreglo para todos los formatos: el 👇 del CTA (cambio del 15/11) salía como un cuadradito vacío porque la fuente de los carteles
  no tiene emojis; gancho.py ahora los saca al dibujar. Hoja de p005 regenerada (sin el cuadradito y con torsos de ancho parejo).
  Para el jueves 19/11 (pedido del Gerente, prioridad alta): 3-4 variantes visuales al azar en BALLON D'OR, PENALTY y HEAD SLOT
  (originalidad 68; distancia > 10 dentro del mismo formato), y también 3 variantes en VS STOP (estadio/paleta, lugar del medidor);
  después STOP TO ESCAPE y SKILL STOP. Ojo: los videos ya fabricados y no subidos siguen con el cuadradito del CTA.
- **Para el CEO:** Issue #14 (VS STOP).

## 2026-11-16 · Gerente IA · REVISIÓN SEMANAL (lunes)
- **La semana (9 → 16/11):** +307 K vistas (~44 K por día) y +259 suscriptores (~37 por día); la anterior: ~+390 K y ~+550. Videos de 10 K: 1,0 por día (meta 3); vistas por día ~58 K (meta 110 K). 903 suscriptores.
  Qué pasó: 9-15 subidas por día y WHEEL 2 veces por día (corregido el 14/11); el 15/11 el CEO dejó solo la lógica de parar con famosos (fuera STOP clásico, quiz, TRIDENT y FIND).
- **Vi hoy:** originalidad 88 → 77 → 68 ("se empieza a ver repetitivo", 11 de 60 casi idénticos): BALLON D'OR, PENALTY y HEAD SLOT a distancia 0-6 entre sí. CONVEYOR STOP debutó con 12.152 en ~14 h (baja: 1 video); HEAD SLOT 1.843.
  WHEEL 7.866 (16, alta), HEAD FIT 8.139 (6, media). Inspector 80 sin defectos; reserva 12/12. El 17/11 tiene 5 de 8 subidos (los 3 que faltan están fabricados y esperan el tope de subidas). Imagen de #14 perdida por choque de prototipos.
- **Decidí e hice:** (1) BALLON D'OR y PENALTY a máx. 2 por semana + pedido al Ingeniero de 3-4 variantes visuales (también HEAD SLOT; el jueves, antes que ESCAPE y SKILL).
  6 preguntas: n = 11 pares casi idénticos medidos por huella / dato sano (huellas de cada video) / otra explicación: los reintentos (r0/r1) inflan un poco el conteo, pero también hay pares entre videos distintos subidos / peor caso: 2-3 lugares de prueba menos para MOMENTO; se deshace sacando max_semana / se mide: índice > 80 el 23/11 / mío (pesos de las pruebas, pedido al Ingeniero).
  (2) Máquina de prototipos: el guardado ya no se pierde por un choque y falla si no guarda; relancé la de VS STOP (#14). Mío (arreglar fallas).
- **No toqué (a propósito):** HEAD SLOT (está en estreno hasta el 22/11); la semana de 8 (decisión del CEO, se mide el 24/11); los avisos duplicados de balance (#10 y #12).
- **PLAN DE LA SEMANA (16-22/11):** 8 videos por día con la lógica de parar y solo famosos. WHEEL y HEAD FIT fijos; estrenos de CONVEYOR, LEGS WHEEL, HEAD SLOT y FAVORITE (3 lugares asegurados cada uno).
  El Ingeniero (jueves) hace las variantes visuales y después STOP TO ESCAPE y SKILL STOP. DRESS: 2 pruebas si el CEO dice sí (#13).
- **Revisar el 2026-11-19:** entrega del Ingeniero (variantes) · **20/11** vistas y videos de 10 K por día · **22/11** DRESS · **23/11** originalidad (> 80) y fin de estrenos · **24/11** comparación de la semana de 8 para el CEO.
- **Para el CEO:** #13 (DRESS) y #14 (VS STOP), sí o no. Pregunta de YouTube Studio de "vistos vs. deslizados".
- 16/11 (tarde): el Ingeniero arregló el cuadradito del CTA (el 👇 no se dibujaba en casi todos los formatos de parar; commit ef01f30). Los videos del 17 y el 18/11 ya fabricados lo traen.
  **Decidí no rehacerlos**: es un detalle chico en el texto del final, y rehacer ~12 videos gasta el tope de subidas y arriesga dejar horarios vacíos. Desde el lote del 19/11 sale bien. Revisar en la hoja de control del 19/11.

## 2026-11-17 · Ingeniero (anotación)
- **Ingeniero:** pedido del Gerente para el jueves 19/11 (CEO en #14): VS STOP más difícil (pelota más rápida y zona dorada más chica,
  con la corona siempre honesta) y regenerar la hoja de #14; 3 variantes visuales en VS, BALLON D'OR, PENALTY y HEAD SLOT
  (originalidad 57, alarma en 55); estructuras de título nuevas para WHEEL, HEAD FIT y sus variantes (títulos 66 % parecidos), con superestrellas al inicio.

## 2026-11-17 · Gerente IA (turno diario)
- **Vi:** 919 suscriptores (+16). Métrica que manda: 1,0 video de 10 K por día y ~44 K vistas por día (bajando). Originalidad 57 (límite 55): 16 de 60 casi idénticos y títulos 66 % parecidos.
  Estrenos: CONVEYOR 23.494 (1.º) y 3.476 (2.º, 10 h), FAVORITE 10.443 en 13 h, HEAD SLOT 4.046 (baja). HEAD FIT cansado (59 %, mediana 4.418, alta). WHEEL 6.539 (alta).
  Máquinas OK (solo mediciones canceladas por pisarse, normal). Inspector 104 sin defectos. Hoja de control 19/11: WHEEL 23:00 "Mbappé vs Vinícius or Vinícius".
  CEO: "Aprobado" en #13 (DRESS); en #14 pidió VS STOP "más difícil, con velocidad mayor".
- **Decidí e hice:** (1) DRESS: extras 19/11 20:00 (cancelé el BALLON D'OR de esa hora, que pasaba su tope de 2) y 20/11 20:00. El 18/11 estaba todo subido salvo HEAD FIT (fijo), así que el 2.º va el 20/11; los dos se miden el 22/11.
  6 preguntas: n = 1 video previo (por eso son pruebas) / dato sano / otra explicación: ola "dress" subiendo / peor caso: 2 lugares flojos, sale el 22/11 / se mide % visto ≥ 120 y ≥ mediana a 48 h / del CEO (aprobado).
  (2) Arreglé la causa del título con nombre repetido en WHEEL y mandé a rehacer el del 19/11 23:00. Mío (arreglar fallas).
  (3) VS STOP: pedido del CEO pasado al Ingeniero (jueves); #14 queda abierta.
- **No toqué (a propósito):** HEAD FIT (es fijo; se mira el 20/11); los videos del 17-18/11 con el cuadradito en el CTA (decidido ayer).
- **Revisar el 2026-11-18:** cancelar el video que el plan ponga el 20/11 a las 20:00 (ahí va DRESS). (Los 2 DRESS y el WHEEL rehecho ya los revisé a ojo: bien. #13 cerrada.)
- **Revisar el 2026-11-19:** entrega del Ingeniero (variantes, títulos, VS STOP). **20/11:** HEAD FIT y vistas por día. **22/11** DRESS. **23/11** originalidad. **24/11** comparación para el CEO.
- **Para el CEO:** nada.

## 2026-11-18 · Gerente IA (turno diario)
- **Vi:** 942 suscriptores (+23). Vistas del canal por día: 16/11 +35 K y 17/11 +28 K (13-14/11 ~60 K): baja desde la semana de 8 (baja: 2 días). 10 K por día: 1,0.
  CONVEYOR 23.540 y 23.111 (baja, 2 videos); FAVORITE 17.008; LEGS WHEEL 1.555; HEAD FIT cansado (54 %, 3.798). Originalidad 49 en el tablero: falsa alarma (con lo subido, 76).
  Hoja de control 20/11: HEAD SLOT 15:00 y HEAD FIT 23:00, los dos "Fit Mbappé's head" con el mismo cuerpo. 19/11: 5 subidos + 3 pendientes (DRESS, HEAD FIT, WHEEL rehecho): bien.
- **Decidí e hice:** (1) Originalidad mide solo lo subido (falla de medición). (2) Tope semanal cuenta los 6 días anteriores. (3) HEAD FIT y HEAD SLOT rotan jugador juntos; rehíce el HEAD SLOT del 20/11. (4) DRESS 20/11 20:00 (cancelé el PENALTY de esa hora).
  6 preguntas (para 1-3, son arreglos de fallas): n = 60 huellas / 4 BALLON D'OR / 3 Mbappé en 2 días · dato sano: verificado contra publicados.json · otra explicación: no, el código lo muestra · peor caso: el índice nuevo subestima repetición de lo que viene → igual se ve en la hoja de control diaria; se deshace con git · se mide: índice el 23/11, BALLON D'OR ≤ 2 por semana, sin el mismo jugador en HEAD FIT/HEAD SLOT 2 días seguidos · mío (arreglar fallas).
- **No toqué (a propósito):** la cantidad por día (decisión del CEO el 24/11); HEAD FIT (es fijo).
- **Para el 24/11 (al CEO):** con 8 por día los topes no alcanzan (~42 lugares de prueba por semana contra ~29 de topes), así que los formatos se repiten por fuerza. Llevar ese dato junto con las vistas por día.
- **Revisar el 2026-11-19:** entrega del Ingeniero y hoja de VS STOP (#14) · **21/11** HEAD FIT · **22/11** DRESS · **23/11** originalidad > 80 · **24/11** comparación para el CEO.
- **Para el CEO:** nada.

## 2026-11-18 · DECISIÓN DEL CEO (cargada por Claude, sesión principal): fin de la semana de 8, vuelta a 6 SOLO con lo que rinde
- Datos: vistas por día 65 K (14/11) → 49 K → 35 K (16, arranca 8/día) → 28 K → ~21 K (18, parcial); suscriptores por día de ~50 a ~20. Se corta la prueba de 8: el 19 y el 20/11 ya están subidos; desde el 21/11, 6 por día.
- Hallazgo: LO NUEVO PEGA MÁS y después se gasta: CONVEYOR 19-23 K en sus 2 primeros, FAVORITE 17 K en el primero, HEAD FIT 11,8 K y 10,6 K al debut y ~3,3 K después. WHEEL es el que mejor aguanta (mediana 7,3 K después del debut).
- Grilla nueva (e4_plan.py): fijos todos los días CONVEYOR (21:30), WHEEL (20:00) y FAVORITE (15:00); 3 lugares de prueba (HEAD FIT pasa a prueba por cansancio). En pausa: GOAT CIRCLE, LEGS WHEEL y SIUUU (listo:false; pueden volver rehechos más difíciles). PENALTY y BALLON D'OR: tope duro de 2 por semana (videos casi iguales). Nunca un formato 2 veces en el día.
- **Falta de formatos**: con esos topes, esta semana faltan ~7 videos para cubrir 6 por día sin repetir. PEDIDO URGENTE PARA EL INGENIERO (jueves 19/11, prioridad 1): formatos nuevos con la lógica de parar, en la piel de lo que pega (CONVEYOR/WHEEL/FAVORITE), MÁS DIFÍCILES (más rápidos, zona de acierto más chica, "modo imposible"), con la guía de engagement: VS STOP más difícil (#14), STOP TO ESCAPE, SKILL STOP, y 1-2 variantes visuales de CONVEYOR (otra "piel": cinta doble, ascensor, carrusel) que se puedan alternar.

- 18/11 Claude: **STOP TO ESCAPE** construido y en rotación como estreno (hasta el 25/11): 3 estrellas (2 de hoy + 1 leyenda) en jaulas, llave rápida (3 idas en 7,5 s), cerradura chica; "X ESCAPED!" solo mientras la llave está en la cerradura. Familia nueva ESCAPE. **VS STOP** más difícil (4 idas, zona 0,94) también en rotación como estreno. Al Ingeniero le quedan: SKILL STOP y una jugada MOMENTO nueva (no BALLON ni PENALTY), más las variantes de títulos.

## 2026-11-19 · Ingeniero
- **Ingeniero:** (1) Formato nuevo **SKILL STOP** (`cano`, listo:false, familia nueva): defensor superestrella enorme, la pelota corre por
  detrás de sus piernas; pausar con la pelota entre los pies (cámara lenta 4x en el hueco; NUTMEG! solo mientras está ahí). Hueco medido
  en cada recorte; defensores con hueco limpio: Mbappé 11/13, Messi 3, Ronaldo 10 (la pelota suelta del recorte se saca). Propuesta p006 (Issue #15).
  (2) Títulos: estructuras nuevas en WHEEL (+3), HEAD FIT (+3) y CONVEYOR (+2), siempre con la superestrella al inicio; la prueba A/B de WHEEL no cambia.
  (3) Originalidad: BALLON D'OR, PENALTY, HEAD SLOT, VS y SKILL STOP eligen fondo al azar entre los 4 estadios SIN marca de agua
  (0, 1, 5, 6) con espejo y tono cálido/frío, sin repetir los últimos 4. Medido con originalidad.py en 3 videos de cada uno:
  distancia de huella 55-79 (BALLON), 56-83 (PENALTY), 50-63 (HEAD SLOT); antes 0-6. WHEEL y CONVEYOR sin tocar (fijos que rinden).
  (4) STOP TO ESCAPE y VS más difícil los hizo la sesión principal (18/11). Pendiente: jugada MOMENTO nueva.
  (5) Pedido del Gerente sobre #15: pelota hasta 2x más grande (Mbappé r 84-100; Messi r 40, el máximo que entra en su hueco), estela dorada y
  brillo que late; mancha rosa del short de Ronaldo pintada de blanco; Ronaldo_10 sale como defensor (hueco chico, pelota r 30). Hoja regenerada.
- **Para el CEO:** Issue #15 (SKILL STOP).

## 2026-11-19 · Gerente IA (turno diario)
- **Vi:** 955 suscriptores. Vistas por día: 18/11 +21 K y +10 suscriptores (el peor); 19/11 +35 K y +25 hasta las 15:43. CEO (18/11): fin de la semana de 8 → 6 por día desde el 21/11 con CONVEYOR, WHEEL y FAVORITE fijos.
  CONVEYOR 19.378 (2 medidos), FAVORITE 15.327 (1), HEAD FIT cansado (51 %). Originalidad 69 (títulos 69 %). Máquinas OK. Entrega del Ingeniero: fondos variados, títulos nuevos, SKILL STOP (#15).
  Hoja de control 21/11: ESCAPE 20:00 con "RONALDINHO ESCAPED!" cortado; el resto bien.
- **Decidí e hice:** (1) ESCAPE y VS ajustan el cartel al ancho; rehíce el ESCAPE del 21/11. 6 preguntas: 1 video visto / medido 1.126 px vs 1.080 / sin otra explicación / peor caso: texto más chico, se deshace con git / se ve en la hoja de control / mío (arreglar fallas).
  (2) SKILL STOP (#15): le recomendé al CEO que sí, con la pelota 2-3 veces más grande; ese arreglo ya se lo pedí al Ingeniero.
- **No toqué:** la grilla nueva del CEO (arranca el 21/11).
- **Revisar el 2026-11-20:** el ESCAPE rehecho a ojo. **21/11** HEAD FIT · **22/11** DRESS · **23/11** originalidad > 80 y mensaje semanal.
- **Para el CEO:** #15 (SKILL STOP), sí o no.
- 19/11 (tarde): revisando la hoja nueva de SKILL STOP encontré la marca de agua "Magnific" en el fondo. Venía de estadio_1 y estadio_5, que entraron hoy como "fondos sin marca" en BALLON D'OR, PENALTY, HEAD SLOT, VS y SKILL STOP.
  No llegó a ningún video (el cambio era de las 15:26 y después solo se fabricó el ESCAPE, que no usa esos fondos). Los saqué y el cargador solo acepta estadios revisados (0 y 6). Regeneré la hoja de #15.

## 2026-11-19 · Ingeniero (anotación)
- **Ingeniero:** acordado con el Gerente: Messi sigue como defensor de SKILL STOP (con brillo) hasta tener otra foto con más hueco.
  Para el lunes 23/11: más fondos propios revisados a 1080x1920 (sin marcas de agua) y una foto de Messi con más hueco entre los pies.

## 19/11 · SKILL STOP aprobado por el CEO (#15) y activado
- Arreglos: pelota GRANDE (radio 124 px; antes 40 con Messi) y solo defensores con piernas muy abiertas: Mbappé (kylian_mbapp_13) y Yamal (lamine_yamal_3).
- Fuera como defensor: Messi_3 (manos en la cintura, hueco chico), Vinícius_10 (piernas juntas), Neymar_1 (su cara queda tapada por el aro del atacante), Zlatan_1 (la foto trae su propia pelota). Atacante: rota entre las 6 superestrellas y las 5 leyendas.
- Estreno hasta 26/11 (3 lugares asegurados), máx. 4 por semana, familia nueva SKILL. Inspector: PASA (Yamal, Mbappé). Prueba de humo: TODO OK.
- Pendiente para el Ingeniero (lunes 23/11): más recortes de superestrellas con las piernas MUY abiertas (Ronaldo, Messi, Neymar, Vinícius) para rotar el defensor.

## 19/11 · Investigación 2.0 y parte automático (CEO: "arrancá"; menos Claude, más específico)
- **Investigación 2.0** (pipeline/investigar_canales.py, corre dentro de investigar.yml cada 2 días): sigue canales de Shorts de fútbol (se descubren solos), marca los videos FUERA DE SERIE (≥5x la mediana de SU canal), Gemini mira los mejores y dice si encajan con nuestra lógica y si se hacen con código. Sale un informe de 1 página: reports/dossier/dossier_AAAA-MM-DD.md + datos/dossier.json.
- **Regla corregida**: la investigación decía "BAJAR" a WHEEL y HEAD FIT (comparaba mercado contra nosotros) y el plan les bajaba el peso a la mitad. Ahora cada formato se compara contra la mediana del canal de los últimos 14 días; el mercado solo puede sugerir PROBAR.
- **Parte diario sin IA** (pipeline/parte_auto.py, lo llama gerente.py): titular, qué funciona, qué no, qué hicieron las máquinas y qué tiene que decidir el CEO. Si el agente IA escribe el parte ese día, se respeta el suyo.
- Siguiente paso (con el sí del CEO, después de revisar el primer informe): apagar Gerente diario y Vigía; queda un agente lunes y jueves que lee el informe y construye.
- **Cambio de diseño (CEO: "más autónomo, no recortar")**: en vez de un agente solo lunes y jueves → investigación 2.0 TODOS los días (radar_canales.yml, 12:07) + **despertador** sin IA cada 2 h (pipeline/despertador.py → datos/tareas_ia.json: alarmas, respuestas del CEO, olas fuertes, recambio de formatos, mensaje semanal) + un agente IA que pasa 2 veces por día y solo trabaja si hay tareas (instrucciones en reports/gerente/agente.md, editables desde el repo). Falta el sí del CEO para cambiar los agentes.

## 19/11 · GOALS BY AGE activado (CEO: "creá el sistema para que haga estos formatos de forma dinámica, que nunca se repitan")
- Datos reales de Wikipedia (17 jugadores): goles por temporada separados en liga, copas, torneos europeos, club y selección (produccion/goles_edad.py; verificado: Messi 129 y Ronaldo 143 en copas europeas, Messi 937 y Ronaldo 985 en total).
- Video (render_goles.py, motor profesional 60 fps): cada año entra una línea con las burbujas "+N" de cada jugador, chocan con su cara y suman (arpegio), barras con colores del club (o del país si es de selección), música original por código.
- Sistema dinámico (goles_catalogo.py): 60 escenarios = 13 grupos coherentes (GOAT, Big 4, mejores 9, Brasil, Francia, Madrid, Barça, Premier, PSG, leyendas, nueva era) × 5 estadísticas (total, selección, liga, copas europeas, club) + "a la misma edad que Yamal / Mbappé / Haaland / Vinícius". Nunca repite un escenario hasta agotar el catálogo, ni el mismo grupo o estadística dos veces seguidas; cambia paleta (6), música (semilla) y ritmo.
- Estreno hasta 26/11 (3 lugares asegurados), máx. 4 por semana, familia STATS. Se mide como cualquier formato: la poda decide.

## 2026-11-20 · Gerente IA (turno diario) · 1.000 SUSCRIPTORES
- **Vi:** 1.010 suscriptores (meta de 1.000 cumplida) y 1,002 M de vistas de Shorts en 90 días. Vistas por día: 18/11 +21 K, 19/11 +35 K y 20/11 +65 K (parcial). 10 K por día: 1,14.
  CONVEYOR 16.694 (2 medidos), FAVORITE 11.372, HEAD SLOT rehecho (Ronaldo) 15.441, HEAD FIT cansado (43 %). Originalidad 68 (títulos 70 %). Máquinas OK.
  Inspector: GOALS BY AGE (22/11 20:00) "pantalla congelada" 3 veces: medido, 1,7 s quieto al inicio y 3,4 s al final; dura 69,6 s. Hoja de control del 22/11: el resto bien.
- **Decidí e hice:** pedido al Ingeniero (lunes): GOALS BY AGE con movimiento desde el cuadro 0 y el inspector avisado de la pausa final. No lo frené: es un formato que pidió el CEO, la falla es de retención (no de calidad) y se mide.
- **No toqué:** la grilla nueva del CEO; DRESS (su 1.er video tiene <48 h).
- **Revisar el 2026-11-22:** DRESS a 48 h (los 2). **23/11:** mensaje semanal: semana de 8 contra la vuelta a 6, originalidad, renovación.
- **Para el CEO:** nada urgente. Pregunta suave: ¿GOALS BY AGE puede usar goleadores fuera de "solo famosos" (Lewandowski)?
## 2026-11-20 · Ingeniero (anotación)
- **Ingeniero:** pedido del Gerente para el lunes 23/11, GOALS BY AGE: (1) movimiento desde el cuadro 0 (hoy 1,7 s quietos);
  (2) pausa final de 3,4 s: o se marca como pausa legítima en el inspector (para que no rehaga 3 veces) o se acorta a ≤1,5 s.
- 20/11 (yo, por el aviso del Gerente): GOALS BY AGE ya no arranca quieto (barras y caras crecen desde el cuadro 0, la 1.ª línea entra en <1 s) ni termina quieto (el líder late); inspector PASA. Vigilancia relanza la investigación diaria si GitHub se la saltea (hoy no corrió a las 12:07). Lewandowski en GOALS BY AGE: excepción a 'solo famosos' por ser formato de goleadores históricos (el CEO pidió 'los mejores, con histórico').

## 21/11 · Investigación mejorada (CEO: "las investigaciones son básicas") · sin Claude
- pipeline/investigacion_plus.py (todos los días, después de la investigación 2.0): 1) olas CONFIRMADAS = misma mecánica en ≥3 canales en 7 días (Gemini agrupa); 2) por qué no explota = Gemini compara nuestro mejor vs peor video de un formato (con su retención), uno por día; 3) jugadores del momento (vistas por hora en los canales seguidos); 4) lo que pide el público (comentarios de la semana resumidos); 5) lista de ideas con estado (idea → propuesta → estreno → fijo/rotación/retirado) en datos/ideas.json, visible en la página (pestaña Análisis).
- Cartera objetivo: 10-12 formatos distintos por semana (3 fijos + 5-7 en rotación + 2 estrenos); el Ingeniero (se queda lunes y jueves) apunta a 2 formatos nuevos por semana sacados de la lista de ideas.
- Agentes: sin cambios. El lunes 23/11 se compara el Gerente Gemini con el Gerente de Claude antes de decidir recortes.

## 2026-11-21 · Gerente IA (turno diario)
- **Vi:** 1.030 suscriptores; 1,08 M de vistas en 90 días. Vistas por día: 20/11 +65 K, 21/11 +68 K (parcial). Mediana de la semana +74 %; 10 K por día 1,57.
  CONVEYOR 36.946 (mediana 15.137, 3 medidos), HEAD SLOT 9.059 (4, media), FAVORITE 7.444 (4), WHEEL 5.190 (+70 %), HEAD FIT 2.661 (−56 %). DRESS: 5.285 y 643 (19 h).
  El Ingeniero arregló GOALS BY AGE (rehizo el del 22/11) y Lewandowski quedó como excepción. Extra automático BALLON D'OR el 21/11 a las 22:15 (5.º de la semana, tope 2).
- **Decidí e hice:** refuerzo_ola.py con la lección del 13/11 en el código (≥4 propios, ≥1,5x, tope semanal) y la hora a las 18:30.
  6 preguntas: n = 5 BALLON D'OR en 7 días / dato sano (publicados.json) / otra explicación: el plan también lo elige cuando faltan formatos (anotado para el lunes) / peor caso: menos extras de ola, que de todos modos no rendían (los de 22:15: mediana 1.412); se deshace con git / se mide: ningún extra que rompa un tope · mío (arreglar fallas).
- **No toqué:** el plan que usa BALLON D'OR cuando faltan formatos (lo resuelven los formatos nuevos del lunes); la cantidad por día.
- **Revisar el 2026-11-22:** DRESS (los 2 a 48 h). **23/11:** mensaje semanal (comparar con el Gerente Gemini del #16).
- **Para el CEO:** nada.
- 21/11 (CEO): Haaland suma como SUPERESTRELLA (el más visto por hora en la investigación). Entra en WHEEL (piernas erling_haaland_3), CONVEYOR/ESCAPE (torso erling_haaland_1), SKILL STOP (defensor, pelota radio 124), títulos y GOALS BY AGE. NO en VS (foto con brazos abiertos: queda chico y cortado). Inspector PASA.

## 22/11 · CAMBIO DE RUMBO (CEO): ejecución de los canales que explotan, sin cambiar la estrategia (6 por día)
Fuentes: IA de YouTube Studio (capturas del CEO), comparación cuadro por cuadro con Gemini (reports/29_comparacion_virales.md) y la historia de 24 canales virales (reports/28_competencia_historia.md).
- Datos de YouTube: 6 por día = 74,6 K vistas por día (12,4 K por video) vs 8+ = 51 K y 3-5 = 34 K → SE QUEDAN 6 POR DÍA. La gente se va entre 5,5 y 6,0 s (justo el cartel final). Para pasar 40 K hace falta 180-200 % visto (que lo vuelvan a ver); desde el 16/11 cada repetición cuenta como vista. Los mejores superan 64 % de "eligió verlo"; los peores 37-46 %. 82 % del público es nuevo.
- HECHO: prueba A/B "VERSIÓN LIMPIA" en 13 formatos (fabrica.LIMPIO_PRUEBA, alterna por formato): sin carteles grandes ni cartel final, solo el gancho chico el primer segundo, el video vuelve a empezar sin corte. Medición: pipeline/prueba_limpio.py (relativo a la mediana del formato), decide sola con ≥4 por lado y ≥25 % de diferencia; sale en el parte diario.
- HECHO: CONVEYOR usa más el título "Find X's real body" (los 2 mejores del canal). FIT ALL protegido de la poda hasta el 30/11.

### PEDIDO DEL CEO PARA EL INGENIERO (lunes 23/11, prioridad en este orden)
1. **Caras y cuerpos MÁS GRANDES** en FIT ALL, HEAD FIT, HEAD SLOT y DRESS (que ocupen 60-80 % de la pantalla, como RyukX 12,6 M y Muzam 31 M): hoy son chicos con mucho fondo vacío. Hacelo como parámetro `escala` del guion (no cambies el comportamiento por defecto) y sumalo a la prueba limpia.
2. **FIT ALL al estilo RyukX** (12,6 M, 6 s): giro más rápido y continuo, la cara gigante, sin pantallas de nivel intermedias, corta de golpe y vuelve a empezar. Comparación completa en reports/29_comparacion_virales.md.
3. **Formato nuevo "caras que giran y encajan"** (número 1 de la lista de ideas, pipeline/datos/ideas.json; ejemplo https://www.youtube.com/shorts/vSCSgT8so3c) con nuestra vuelta propia, como PROPUESTA con muestra.
4. **Formato nuevo "comparación de equipos"**: "Real Madrid vs Barcelona — Who wins?" (Footypoints hizo 38 M; la IA de YouTube dice que nuestro público mira comparaciones de equipos), con la lógica de parar en el momento justo, como PROPUESTA con muestra.
5. Música propia con más ritmo (estilo phonk/trap) para los formatos cortos: produccion/musica_epica.py ya genera pistas por código; adaptala a 6-9 s con golpe en el loop.
Reglas: nada de cambiar 6 por día ni los fijos; todo como prueba o propuesta; inspector y prueba de humo antes de subir.
- 22/11 (CEO: 'desde que arranque la semana'): versión limpia con caras más grandes en HEAD FIT (+15 %) y HEAD SLOT (+23 %); FIT ALL queda para el rediseño del Ingeniero. Se rehace la fábrica del 24/11 (no estaba subida) para que los primeros limpios salgan el martes.

## 2026-11-22 · Gerente IA (turno diario) · decisión DRESS
- **Vi:** 1.070 suscriptores; 1,16 M en 90 días; ritmo semanal 351 K (25 semanas para 10 M; eran 33). Vistas por día +68 K (21/11), +62 K (22/11 parcial). Mediana semana 2.418 (+81 %). 10 K por día 1,0.
  CONVEYOR 13.635 (4, media), HEAD SLOT 6.409 (5), FAVORITE 5.324 (−58 %), WHEEL 4.978 cansado (52 %). Hoja de control 24/11 (versión limpia): bien.
- **DRESS (fecha límite del CEO):** prueba 1 (19/11) 5.259 a 48 h y 162 % visto ✅; prueba 2 (20/11) 1.002 a 43 h ❌. La regla del CEO saca a DRESS si fallan los 2 → NO se saca. Volverlo a la rotación es del CEO: lo pregunté en #4 (recomiendo sí, prueba con máx. 2 por semana). Queda listo:false hasta su respuesta.
- **No toqué:** WHEEL (fijo, decisión del CEO); la prueba de versión limpia (recién arranca el 24/11).
- **Revisar el 2026-11-23:** mensaje semanal (WHEEL cansado, DRESS, cartera de formatos, comparación con el Gerente Gemini).
- **Para el CEO:** #4 (DRESS sí o no).
- 22/11 MODO SERIE (CEO "sí"): pipeline/serie.py. Si un video tiene ≥3 veces la mediana del canal dentro de sus primeras 72 h, su formato sale 1 vez por día durante 5 días con el MISMO título base (cambian los jugadores); máx. 2 series a la vez; se renueva si vuelve a pegar. Lo aplica e4_plan (lugar diario, antes que estrenos) y la fábrica (título). Al activarse detectó WHEEL (24,7 K, 11,5x) y CONVEYOR (13,8 K, 6,4x). Nota: en WHEEL la serie manda sobre la prueba A/B de títulos (e3) mientras dure.
- PARA EL INGENIERO (sumado al pedido del CEO del 22/11): 6) DRESS UP al estilo Muzam (31 M): caídas el doble de rápidas, caras 25 % más grandes, solo la lista 1-2-3-4 al costado, sin carteles ni CTA final; volver a activarlo como estreno con la versión nueva. 7) FAVORITE: en la versión limpia (GANCHO_LIMPIO=1) sacar el cartel final propio "WHO DID YOU GET?".
- 22/11 (CEO: 'comentan first try → 100 % visto; la meta es 200 %'): todos los retos más rápidos: WHEEL 4→5 vueltas, CONVEYOR 2→3, HEAD SLOT 2→3, HEAD FIT 4→5, FIT ALL 3→4, PENALTY y BALLON 5→6 (ventana PERFECT 0,22→0,18 s), FAVORITE 26→34 saltos, ESCAPE 3→4 idas y cerradura 26→22, VS 4→5 idas (umbral 0,95), SKILL STOP 4→5 pasadas y cámara lenta 4x→3x. Inspector PASA en los 6 probados. Revisar el 27-28/11: % visto (meta >180 %) y comentarios 'first try' vs 'impossible'.
- 22/11 (CEO: 'si dice imposible, que sea imposible de verdad'): NIVEL IMPOSIBLE automático. Si el título o los textos prometen imposible / 1 % / 99 % fail, el guion se endurece además de la velocidad nueva (+1 vuelta/ida/pasada, cerradura -20 %, umbral +0,01, menos cámara lenta, +30 % saltos). Queda marcado 'imposible' en publicados para comparar % visto y comentarios contra los normales.

## 2026-11-23 · Ingeniero
- **Ingeniero:** pedidos del CEO del 22/11 y del Gerente: (1) **FAVORITE** limpio sin "WHO DID YOU GET?". (2) **DRESS estilo Muzam**: 6 accesorios a
  1 s, caras +25 % (param escala), solo la lista 1-4 que se llena, sin carteles ni CTA, corte seco al loop (6,3 s); sigue listo:false (#4).
  (3) **FIT ALL**: params escala/estilo/n_cabezas; la mitad limpia de la prueba A/B usa estilo RyukX (caras +70 %, 6 cabezas, +1 vuelta, sin
  contador ni PERFECT!); afuera una mano que se colaba en una cabeza de Mbappé. (4) Formato nuevo **FACE SPIN** (`anillos`, listo:false): cara
  gigante en 3 anillos que giran; pausar cuando queda armada (7 cuadros por pasada; el cuadro 0 arranca casi armado, cara reconocible).
  Propuesta p007 (Issue #17).
  Inspector sin defectos en DRESS, FIT ALL x2 y FACE SPIN x2. Pendiente (jueves 26/11): comparación de equipos, música phonk, fondos propios
  revisados a 1080x1920, foto de Messi con más hueco; mancha oscura junto a la cabeza de Neymar en DRESS (viene del recorte de pelo).
- **Para el CEO:** Issue #17 (FACE SPIN) y #4 (DRESS nuevo).

## 2026-11-23 · Gerente IA · REVISIÓN SEMANAL (lunes)
- **La semana (15 → 22/11):** +313 K vistas y +192 suscriptores (la anterior ~+300 K y ~+243). 1.100 suscriptores; 1,21 M en 90 días; ritmo 375 K por semana → 23,5 semanas para 10 M (eran 33).
  Se probó 8 por día (16-18/11): las vistas por día cayeron a +21 K. El CEO volvió a 6 con CONVEYOR, WHEEL y FAVORITE fijos: 20-22/11, +62-68 K por día. Mediana de la semana +95 %.
  10 K por día: 1,0 (meta 3). Originalidad 76 (bien). 13 formatos activos en 8 familias; 5 en estreno (FAVORITE hasta el 24, VS y ESCAPE el 25, SKILL STOP y GOALS el 26).
- **Lo que pasó en la semana:** semana de 8 cortada; fondos con marca de agua frenados a tiempo; extras de ola y topes semanales en el código; DRESS aprobó la regla; 1.000 suscriptores el 20/11.
- **Comparación con el Gerente Gemini (#16):** su mensaje está bien en números y formatos, pero dice "nada para vos" (no vio que DRESS y SKILL STOP esperaban decisión). Describe la idea viral como "rueda con trofeos" (el viral es una cara en anillos). No revisa hojas de control ni encuentra fallas: esta semana se frenaron 7 videos con defectos y 2 fondos con marca de agua gracias a la revisión a ojo. Recomendación: Gemini puede escribir el resumen de números; la revisión visual y los arreglos siguen necesitando a Claude.
- **PLAN DE LA SEMANA (23-29/11):** 6 por día. Medir la prueba de versión limpia (desde el 24/11) y el "nivel imposible". Decidir los estrenos que terminan (24-26/11) con 4 videos.
  FACE SPIN y DRESS si el CEO dice sí. Ingeniero, jueves 26/11: comparación de equipos, música phonk, fondos propios y foto de Messi.
- **Decidí e hice:** nada en la grilla (todo sano y con cambios recientes en evaluación).
- **Revisar el 2026-11-26:** entrega del Ingeniero. **27/11:** primeras mediciones de la versión limpia. **30/11:** semana.
- **Para el CEO:** #4 (DRESS) y #17 (FACE SPIN), sí o no.

## 2026-11-24 · Gerente IA (turno diario)
- **Vi:** 1.140 suscriptores; 1,26 M en 90 días (22,9 semanas). Vistas por día +73 K (23/11) y +88 K (24/11 parcial). Mediana de la semana 3.282 (+180 %). 10 K por día 1,29.
  ESCAPE 18.520 (1), CONVEYOR 12.027 (5), VS 6.813 (1), HEAD SLOT 5.960 (5); FIT ALL 883 (protegido hasta 30/11), BALLON D'OR 1.860, HEAD FIT 2.179. CEO: "Aprobado" en #17 (FACE SPIN). #4 (DRESS) sin respuesta.
- **Decidí e hice:** (1) FACE SPIN en rotación (estreno hasta 01/12, máx. 4); primer video el 26/11 15:00 en el lugar de un BALLON D'OR que pasaba su tope. #17 cerrada.
  (2) Poda: el promovido respeta el tope y baja si deja de rendir (BALLON D'OR salía casi todos los días).
  6 preguntas: n = 4 BALLON D'OR en 5 días · dato sano (publicados.json) · otra explicación: no, es el código · peor caso: un promovido bueno sale menos; se deshace con git · se mide: ningún formato sobre su tope · mío (arreglar fallas).
- **No toqué:** FIT ALL (protegido por el CEO hasta el 30/11).
- **Revisar el 2026-11-26:** el primer FACE SPIN a ojo y la entrega del Ingeniero. **27/11:** primeras mediciones de la versión limpia. **30/11:** FIT ALL.
- **Para el CEO:** #4 (DRESS).

## 2026-11-25 · Gerente IA (turno diario)
- **Vi:** 1.160 suscriptores; 1,33 M en 90 días; ritmo 403 K por semana (21,5 semanas). Vistas por día +88 K (24/11), +66 K (25/11 parcial). 10 K por día 1,43. Originalidad 77.
  ESCAPE 16.020 (2), CONVEYOR 13.786 (6), VS 5.949, HEAD SLOT 5.447; debajo del canal: HEAD FIT 1.976, BALLON D'OR 2.025, DRESS 2.216, PENALTY 2.160, SKILL STOP 1.619 (1). WHEEL 2.913 (0,9x, fijo). Máquinas OK.
  Hojas del 26 y del 27/11 (FACE SPIN Haaland y Zidane; HEAD FIT/HEAD SLOT con jugadores distintos): bien.
- **Decidí e hice:** nada (día sano; cambios del 24/11 en evaluación).
- **No toqué:** WHEEL (fijo; si sigue < 1x el 30/11, se lo presento al CEO); FIT ALL (protegido hasta el 30/11).
- **Revisar el 2026-11-26:** entrega del Ingeniero. **27/11:** recordatorio de #4 al CEO (5 días). **30/11:** FIT ALL, WHEEL, versión limpia.
- **Para el CEO:** nada urgente (#4 pendiente).

## 25/11 · CEO: pausa de los agentes de Claude hasta el lunes 30/11 (ahorro de uso semanal)
- Pausados: Gerente diario, Vigía e Ingeniero (jueves 26/11 no corre). Se reactivan el lunes 30/11 a la mañana. Siguen solas las máquinas: fábrica (6 por día), publicación, medición, cerebro, poda, vigilancia, prueba versión limpia, nivel imposible, modo serie, investigación diaria (Gemini), parte automático y Gerente Gemini del lunes. Pendiente del CEO: DRESS (#4).

## 29/11 · RITMO V2 en todos los retos (CEO + auditoría cuadro por cuadro de la IA de YouTube + 50 outliers de 5x-100x)
Por qué: la IA de YouTube auditó nuestros videos: (1) el cuadro 0 muestra el reto RESUELTO ("PERFECT!", "JACKPOT!", "ESCAPED!") → 30-45 % desliza en el 1.er segundo; (2) caída brusca a los 5-6 s (188 %→124 %, 217 %→154 %) cuando el loop vuelve al cuadro de victoria; (3) la misma voz en español cortada ("empréstame tu caball-") en todos; (4) "FOLLOW FOR PART 2" no genera comentarios (1 cada 9.070 vistas). Los outliers del nicho (10-22 M) duran 6,06 s, títulos cortos de reto ("99.9% CAN'T fit the Ronaldo!!") con 1-2 hashtags.
Hecho (produccion/ritmo.py + fabrica V2_FORMATOS, 14 formatos): 6,0 s; el cuadro 0 arranca en el punto del ciclo más lejos de cualquier acierto; acelera 1x→2,2x y vuelve suave a 1x (loop sin costura en posición y velocidad); base instrumental propia en loop perfecto (120 BPM, 3 compases) en vez de la voz; UNA línea fija arriba "99.9% FAIL ON 1st TRY · X OR Y?"; títulos cortos de reto + "#football #shorts". Nivel "imposible" (endurecer) apagado en v2: esos videos rindieron 1,6 K vs 13 K. Termina la prueba A/B limpia (limpia 13,3 K vs normal 4,4 K de mediana; relativo 1,24 vs 1,18): todo sale limpio.
Datos de la semana: 1.330 suscriptores, 1,63 M vistas en 90 días, 58-88 K vistas por día; 12 de 35 videos medidos ≥10 K (2 por día). Mejor: GOALS BY AGE R9 vs Messi vs Ronaldo 35,5 K. Por formato: CONVEYOR 14,1 K, HEAD SLOT 13,6 K, HEAD FIT 12,8 K, GOALS 11,4 K, ESCAPE 9,1 K, VS 6,6 K, FAVORITE 4,4 K, FACE SPIN 3,9 K, WHEEL 2,7 K (cayó), SKILL STOP 1,0 K, BALLON D'OR 0,9 K.
- 29/11 (CEO: 'los que no funcionan los vamos sacando' + 'hacé el imposible 1 de cada 3'): SALEN BALLON D'OR (0,33x el canal, 11 videos), SKILL STOP (0,38x, 3) y FIT ALL (0,23x, 10). WHEEL deja de ser fijo (1,24x, se cansó; queda en rotación): su lugar de las 20:00 lo elige el cerebro (hoy rinden más ESCAPE 3,8x, GOALS 4,3x, HEAD SLOT 3,0x). Fijos: CONVEYOR (5,5x) y FAVORITE (1,65x). NIVEL IMPOSIBLE en 1 de cada 3 videos por formato (endurecer + título 'IMPOSSIBLE LEVEL 💀' + línea fija 'IMPOSSIBLE LEVEL'), marcado 'imposible' para medirlo contra los otros 2. Revisar el 04/12.
- 29/11 (CEO: 'tiene que ser más complicado, la resolución a 1,5 s la regala'): en v2 SE SACA todo aviso visual del acierto (PERFECT!, PERFECT FIT!, JACKPOT!, ESCAPED!, PERFECT FACE!, GOLAZO!, destellos y cinta verde): hay que pausar y comprobar; queda solo el sonido. TODOS los videos v2 un nivel más difíciles (endurecer) y 1 de cada 3 dos niveles (IMPOSSIBLE LEVEL). REGLAS V2 OBLIGATORIAS para formatos nuevos del Ingeniero en estrategia.md sección 0.
- 29/11: nivel imposible ahora fijo por día y lugar (2 de 6 por día; antes un contador en memoria dio 3 de 6 al rehacer en paralelo) y sin título duplicado 'IMPOSSIBLE LEVEL… Impossible!'. Se rehace 01/12 (nada subido) para corregir también jugadores repetidos con el 30/11.
- 29/11 noche (2.ª respuesta de la IA de YouTube): 3 pasadas por video (vueltas=3) en vez de endurecer todo; marco rojo→verde neón en el acierto (CONVEYOR y WHEEL); piezas vecinas al 30 % en CONVEYOR; fondo desenfocado + viñeta; texto fijo en 2 líneas blancas en la zona segura; sin nombres ni contadores donde chocan (debajo de Y=1450 o sobre el texto); ESCAPE subido; HEAD SLOT bajado. Plan nuevo: 14:00 CONVEYOR · 16:30 · 18:30 ESCAPE · 20:00 · 21:30 CONVEYOR · 23:30 (rotación: WHEEL, HEAD FIT, HEAD SLOT máx. 3/sem, GOALS BY AGE máx. 3/sem a 45 s). SALEN: FAVORITE, VS, PENALTY y FACE SPIN (ranking de la IA). Comentario fijado sugerido en cada video (hay que fijarlo a mano: la API no permite fijar).

- 30/11 (CEO): **prueba A/B de estilo desde el 02/12.** Mitad A = v2 (texto fijo + marco + aceleración); mitad B = copia de los virales (sin texto, sin marco, velocidad constante y costados a opacidad completa). Se alterna por día y lugar. La mide prueba_limpio.estilo() → datos/prueba_estilo.json → parte diario; decide sola con ≥4 por lado. Encargo al Ingeniero: 3 mecánicas nuevas (reports/gerente/brief_mecanicas_nuevas.md).
- 30/11 (CEO, "que queden las preguntas nada más"): marco objetivo rojo→verde también en ESCAPE (cada cerradura), HEAD FIT (cuello) y HEAD SLOT (casilla); borde blanco 5 px + sombra en jugadores (cinta, rueda, escape; las cabezas ya lo tenían); HEAD SLOT v2 sin luces/palanca/monedas al acertar; música del loop a 130 BPM + melodía pegadiza que ocupa el loop exacto; ESCAPE: arreglado el cuadro 0 que podía arrancar con la jaula del medio abierta (eventos muestreados 10x más fino). Todo respeta la variante B (sin marco). Sistema de 3 estrellas: NO (ningún viral lo usa y choca con la prueba A/B). Queda solo: las 4 preguntas a la IA de YouTube (CEO, 02/12+).

## 2026-11-30 · Ingeniero
- **Ingeniero:** mecánica 1 del encargo del CEO (brief_mecanicas_nuevas.md): **SPLIT FACE** (`split`, listo:false). 4 filas; la mitad
  izquierda de cada cara fija y la derecha en un carrusel de 6 famosos (alineados por los ojos); las 4 coinciden UNA vez por loop.
  Reglas V2: 6 s, loop sin costura, cuadro 0 lejos del acierto, sin aviso (solo el ding), marco rojo→verde solo en la variante A, B sin
  marco ni texto, nada debajo de Y=1450. Ventana de acierto 99 ms (3 cuadros); nivel imposible −20 %. Inspector sin defectos en A y B.
  Propuesta p008 (Issue #20) con lámina de cuadro 0 / acierto / último. Límite: cada cara ≈52 % del ancho (4 filas en 960 px).
  Revisando la hoja: el fondo de algunas fotos (Henry violeta, Zidane blanco) se colaba como bloques → óvalo de cara + costados oscuros; hoja regenerada.
  Pedido del Gerente (bloque chico): ahora 3 filas de 320 px, bloque al 90 % del ancho y caras ≈70 % (cejas → boca); Henry afuera de este formato
  (fondo violeta). Acierto sigue en 99 ms sin aviso en A y B. Lámina y hoja regeneradas.
  Próximo turno: ERAS WHEEL (mecánica 2).
- **Para el CEO:** Issue #20 (SPLIT FACE).

## 2026-11-30 · Gerente IA · REVISIÓN SEMANAL (lunes; primer turno después de la pausa 25-29/11)
- **La semana (22 → 29/11):** +505 K vistas y +250 suscriptores (la anterior +313 K y +192). 1.350 suscriptores; 1,66 M en 90 días (17 %, 21 semanas). 10 K por día 1,86 (3 por día el 25, 26 y 27/11). Mediana 6.196 (+261 %). Originalidad 87.
  Formatos: GOALS 22.097 (2), CONVEYOR 12.555 (10, alta), ESCAPE 9.477, HEAD SLOT 9.036; WHEEL 3.098, FACE SPIN 3.609; ya fuera (CEO 29/11): BALLON D'OR, SKILL STOP, FIT ALL, FAVORITE, VS, PENALTY y FACE SPIN.
- **ALERTA #19:** el 30/11 tiene 4 de 6 videos y el 01/12, 0 de 6. Causa: los 12 videos viejos se subieron el 28 y el 29/11 y se cancelaron el 29/11 (V2), y agotaron el cupo (10 en 24 h, se libera hoy a las ~15:47). Los nuevos se suben solos en las próximas corridas.
  Riesgo: no hay registro de que los 12 viejos se hayan borrado de YouTube → posibles duplicados. Es decisión del CEO (borrar videos del canal): le dejé los IDs en #19 y le avisé al celular. No lancé reemplazar.yml sin su sí.
- **Decidí e hice:** diagnóstico de #19; revisión de SPLIT FACE (#20: sí, con caras más grandes, pedido al Ingeniero); DRESS (#4): ya no lo recomiendo (0,3x).
- **No toqué:** la grilla V2 y la prueba A/B de estilo (decisiones del CEO del 29-30/11).
- **PLAN DE LA SEMANA (30/11-06/12):** 6 por día V2 (CONVEYOR x2, ESCAPE y rotación); prueba A/B de estilo desde el 02/12; nivel imposible medido el 04/12; Ingeniero: SPLIT FACE arreglado, ERAS WHEEL y % QUADRANTS.
- **Revisar el 2026-12-01:** que el 01/12 salga con 6 y no con 12 (respuesta del CEO en #19) y que se hayan subido los nuevos. **02/12:** arranca la prueba de estilo. **04/12:** nivel imposible.
- **Para el CEO:** URGENTE #19; #20 (SPLIT FACE).

## 2026-12-01 · Gerente IA (turno diario)
- **Vi:** 1.360 suscriptores; 1,69 M en 90 días. Vistas por día +57 K (30/11) y +29 K (01/12 parcial), contra 65-88 K la semana pasada. Sin duplicados: los 12 viejos no salieron. El CEO no respondió #19 (la vigilancia lo cerró sola).
  El técnico de guardia vio que 3 videos V2 tenían el mismo id que un viejo cancelado. Yo encontré que la reserva usaba la grilla vieja y metía 2 videos viejos por día (01/12: WHEEL con Salah a las 15:00 y HEAD FIT a las 13:00).
- **Decidí e hice:** (1) reserva.py lee la grilla viva y solo usa videos V2 (desde el 29/11; quedan 3, la fábrica repone). (2) fabrica.py: si el id ya existe, agrega _v2.
  6 preguntas: n = 2 días con huecos falsos / dato sano (publicados + vivo.json) / otra explicación: no, el código lo muestra / peor caso: un hueco real sin reserva (quedan 3 V2 y se repone de a 4) / se mide: 02-03/12 con 6 exactos y sin videos viejos / mío (arreglar fallas).
- **No toqué:** los 2 V2 del 01/12 (20:00 y 21:30) que no se suben: el día ya tiene 6. HEAD FIT 2 veces hoy (ya programado).
- **Revisar el 2026-12-02:** 6 exactos, nada de la reserva vieja, primeras mediciones de V2 y la prueba de estilo. **04/12:** nivel imposible.
- **Para el CEO:** #20 (SPLIT FACE).

## 2026-12-02 · Gerente IA (turno diario) · ALERTA de vistas
- **Vi:** vistas por día 86 K (28/11) → 73 K → 57 K → 30 K (01/12) → 14 K (02/12 parcial). 1.390 suscriptores. A las 20 h: CONVEYOR V2 3.088 contra 10-21 K del estilo viejo; ESCAPE V2 8.520 contra 3-6 K; HEAD SLOT V2 2.023.
  Los 4 V2 del 30/11 (13-20 h) no figuran publicados en vivo.json (¿borrados con los viejos?). 02 y 03/12: 6 exactos, todo V2, reserva V2 12 (los arreglos de ayer andan). Inspector: falsa alarma en HEAD SLOT (ventana negra de diseño).
- **Decidí e hice:** abrí #25 (consulta) con la comparación y la propuesta de un CONVEYOR de estilo viejo por día como A/B; aviso al celular. Al Ingeniero: que el inspector ignore la ventana de HEAD SLOT.
  No revertí V2 por mi cuenta: es un cambio de estilo y es decisión del CEO (n chico, pero la caída es grande).
- **Revisar el 2026-12-03:** respuesta a #25; vistas por día; CONVEYOR V2 con más videos. **04/12:** nivel imposible y prueba de estilo.
- **Para el CEO:** #25 (urgente), #20.
- 02/12 · PARA EL INGENIERO (jueves 03/12, antes de ERAS WHEEL): que el inspector ignore la ventana negra de la tragamonedas en `slot` (falsa alarma de "rectángulo negro" que rehace HEAD SLOT 2 veces). Si el CEO dice sí en #25: parámetro de estilo por lugar para CONVEYOR (viejo / V2).

## 2026-12-02 · Ingeniero (pedido del Gerente, confirmado por el dueño)
- **Ingeniero:** el inspector ya no marca como "rectángulo negro" la ventana oscura de HEAD SLOT (ni los 2 pedazos en que la parte el marco
  objetivo): solo en `slot` y solo dentro de la ventana (franja central, arriba del cuello). Probado con 3 HEAD SLOT V2 (A y B): pasan; sin el
  tipo, el mismo video sigue marcado (los demás formatos quedan igual de estrictos). La fábrica (e5_produccion) ahora le pasa el formato al
  inspector (sale del id) y lo anota en inspeccion.json.

## 2026-12-03 · CEO aprueba #25 ("sí")
- Vistas por día 86 K → 14 K desde V2. Desde el 06/12: 4 de 6 vuelven al ESTILO VIEJO (24-30/11, versión limpia); V2 solo en ESCAPE (mejoró: 13,2 K), SPLIT y 1 de los 2 CONVEYOR (alterna 14:00/21:30) → A/B directo del motor. TODOS los títulos vuelven al formato viejo con nombres + hashtags de jugadores (los V2 "Can you stop the real X?! #football #shorts" rindieron 1,5-6 K). 05/12: los 4 videos que faltan subir salen con título viejo (datos/titulos_override.json). 04/12 ya estaba subido entero (sale V2).
- Revisar el 08/12 y 09/12: vistas por día (meta volver a 60-80 K) y CONVEYOR viejo vs V2.

## 2026-12-03 · Ingeniero
- **Ingeniero:** (1) **SPLIT FACE** aprobado por el CEO en #20 ("Aprobado", 02/12) → listo:true y estreno hasta el 10/12 (3 lugares asegurados).
  (2) Mecánica 2 del encargo: **ERAS WHEEL** (`eras`, listo:false): el mismo crack en 8 épocas con su año; parar cuando la cara del año
  pedido (grande en el centro) pasa por la casilla de arriba. Reglas V2 (6 s, 3 vueltas, cuadro 0 lejos, sin aviso, marco solo en A).
  Ventana ≈100 ms (B) / 4-3-2 cuadros (A). Messi, Ronaldo y Neymar, 8 fotos cada uno ELEGIDAS A OJO (`fabrica.ERAS`): la verificación
  automática de poses_epoca.csv deja pasar a otras personas (señor de traje = "Messi 2011", fotógrafo = "Ronaldo 2006", otros jugadores en
  Neymar 2011/2012/2019). Inspector sin defectos en A y B. Propuesta p009 (Issue #27). El estilo por lugar de CONVEYOR (#25) ya lo hizo
  la sesión principal. Próximo turno: % QUADRANTS (mecánica 3).
- **Para el CEO:** Issue #27 (ERAS WHEEL).

## 2026-12-03 · Gerente IA (turno diario)
- **Vi:** 1.400 suscriptores; 1,78 M en 90 días (18 %). Vistas por día +30 K (02/12), +38 K (03/12 parcial). CEO: sí en #25 → estilo viejo en 4 de 6 desde el 06/12 (la sesión principal rehízo 03-05/12). SPLIT FACE aprobado (#20) y en estreno.
  Alerta #26: el 03/12 tiene 4 de 6, con el cupo de subidas agotado (10 subidas a las 12:45 y 15:23 UTC, de versiones luego canceladas); se libera el 04/12 a las 12:45 UTC → 03/12 21:30 y 23:30 no llegan; 04 y 05/12 sí. Los ids _v2 funcionan.
  ERAS WHEEL (#27): los años salen del nombre de la foto (búsqueda poco fiable).
- **Decidí e hice:** cerré #20; comenté #27 (sí con años verificados) y se lo pedí al Ingeniero. Nada en la grilla (el CEO acaba de decidir).
- **Revisar el 2026-12-04:** el 04/12 con sus 6 y el cierre de #26. **08-09/12:** vistas por día con el estilo viejo; CONVEYOR viejo vs V2.
- **Para el CEO:** #27.
- 03/12 (pedido del Gerente en #27): los 24 años de ERAS verificados con la fecha real de Wikimedia (produccion/verificar_fechas.py +
  verificar_fechas.yml → fotos_epoca/fechas_verificadas.json): 24/24 coinciden (descripción en las 24, EXIF en 17); la fábrica usa solo
  fotos verificadas. Caras más grandes (270 px) y los años siempre encima. Lámina y hoja de p009 regeneradas.

## 2026-12-04 · Gerente IA (turno diario)
- **Vi:** 1.420 suscriptores; 1,82 M en 90 días (18 %). Vistas por día 30 K (02/12) → 55 K (03/12) → 42 K (04/12 a las 15:30): rebote con los títulos con nombres (CONVEYOR "Find Messi's real body" 10 K en 26 h).
  El 04/12 estuvo **0 de 6** hasta las 15:46: el dueño borró los V2 programados (por #25) y GitHub se salteó 2 de las 4 corridas de PUBLICAR (13:17 y 16:47 UTC). La vigilancia avisaba "0 de 6" desde las 08:40 sin relanzar. Los 2 del 03/12 sin cupo quedaron vencidos (#28).
  Hoja del 06/12: los 2 CONVEYOR salen con look V2 (texto "IMPOSSIBLE LEVEL", marco rojo); el de las 21:30 tenía que ser estilo viejo (#25). GOALS del 05/12: "Premier League Legends" con Kane, Rooney ("Wayne" en el título). CEO en #4: "Saca DRESS".
- **Decidí e hice:** (1) relancé PUBLICAR → 04/12 6 de 6 (el de las 14:00 salió tarde, a las 15:46). (2) vigilancia.py: si un día queda corto y PUBLICAR no corre ni corrió en la última hora, la relanza (el planificador respeta el cupo).
  6 preguntas: n = 1 día perdido casi entero / dato sano (publicados + log de la corrida) / otra explicación: no, las corridas de las 13:17 y 16:47 no existen / peor caso: relanzar de más, sin efecto (cupo y "nunca sube dos veces") / se mide: próximos días sin huecos de horas / mío (arreglar fallas).
  Además (arreglos chicos): título del GOALS 05/12 vía titulos_override; baja de los 2 vencidos del 03/12 (subirlos daría 8 el 04/12); DRESS afuera para siempre (config + respuesta en #4).
  Al Ingeniero: rehacer CONVEYOR 06/12 21:30 con estilo viejo (antes de que se suba) y dejar GOALS solo con famosos.
- **No toqué:** nada de la grilla (el estilo viejo arranca el 06/12). #27 espera al CEO.
- **Revisar el 2026-12-05:** que el CONVEYOR 06/12 21:30 esté rehecho con estilo viejo antes de subirse; 05/12 con sus 6. **08-09/12:** vistas por día con estilo viejo; CONVEYOR viejo vs V2. **10/12:** fin del estreno de SPLIT FACE.
- **Para el CEO:** #27 (ERAS WHEEL). #4 y #25 aplicados: puede cerrarlos.
- 04/12 (después del parte): el Ingeniero le pidió confirmación al dueño para rehacer el CONVEYOR 06/12 21:30. Si no llega a tiempo, sale como está (look V2): no lo freno porque la reserva solo tiene V2 y cancelarlo gastaría cupo sin cambiar el look. Pendiente del Ingeniero: causa del look V2, GOALS solo famosos y reserva con videos de estilo viejo.

## 2026-12-09 · CEO aprueba el BLOQUE A del diagnóstico
- Vistas por día recuperadas: 76-79 K desde el 06/12 (27-30 K con V2). Meta para monetizar: ~110 K/día.
- Grilla nueva: 14:00 CONVEYOR · 16:30 prueba · 18:30 SPLIT FACE · 20:00 prueba · 21:30 SPLIT FACE · 23:30 prueba. FIJOS = CONVEYOR + SPLIT FACE (25,6 / 19,8 / 11,3 K). ESCAPE y HEAD FIT pasan al cerebro.
- WHEEL fuera (1,9 K). GOALS BY AGE máx. 2/semana con tope duro y nunca a la noche (salía 7 de 8 días por un error: la "promovida" no respetaba el tope; arreglado). HEAD SLOT tope duro 3/semana. Si no queda nada que respete los topes, sale HEAD FIT.
- V2 siempre en variante B (ganó: x1,29 vs x0,86). Títulos de GOALS con mayúscula inicial (uno salió "club goals…" y hizo 34 vistas).
- Revisar el 14/12: vistas por día y SPLIT FACE con 2 por día (¿se cansa?).

## 2026-12-09 · Plan B, piezas 1 a 4 automáticas (sin Claude)
1. **Fijos vigilados** (e4_plan.podar): si los últimos 4 de CONVEYOR o SPLIT FACE rinden < 50 % de la mediana del canal, pierden su lugar fijo (lo toma el cerebro) hasta que uno de sus 2 últimos supere la mediana. Queda en poda.json (fijos_caidos + historial).
2. **Formato de la semana** (formato_semana.py, lunes en gerente_gemini.yml): Issue "formato-semana" con 3 candidatos (cola del CEO: DRESSING 20 M, CRACK vs CELEBRIDAD 11,7 M, % QUADRANTS 6,9 M; después ideas.json). El CEO elige; Claude lo construye en UNA sesión cuando se lo pide.
3. **Segunda oportunidad** (segunda_oportunidad.py, en cada publicación): video con 20-30 h y < 2.000 vistas → título nuevo de la fórmula que más rinde para su formato (una vez). Necesita el permiso de edición (scope youtube.force-ssl): si falta, abre UN Issue "permiso-edicion" con el paso a paso y se cierra solo cuando funciona. Medición en datos/segunda_oportunidad.json.
4. **Banco de títulos** (titulos_banco.py, en cada publicación): mide cada plantilla contra la mediana de su formato; Variedad.titulo elige con ese peso (mejores hoy: "99.9% WILL FAIL the FIT challenge" x6,0 · "{n} head fit challenge" x2,9 · "{n} vs {a} or {b} stop challenge" x2,5; peores: "Fit {n}'s head 🎰 Only 1% hit the jackpot" x0,46).

## 2026-12-09 · Los 4 sistemas automáticos (pedido del CEO: "con pruebas de escenarios posibles, todos los posibles") + CRACK VS CELEBRITY
Todos con Gemini o código: Claude no corre en ninguno.
1. **Libro de reglas único** (pipeline/reglas_canal.json + reglas.py): títulos (nombres + hashtags, prohibidos V2/IMPOSSIBLE, cortados), video (1080x1920, 4,5-60 s, audio, sin negro ni congelado), producción (estilo B, superestrellas, fijos, retirados, topes), gerente (acciones permitidas y rangos), motor (bases y perillas), seguridad. Calibrado con los últimos 300 títulos publicados: solo marca los V2 que fallaron y 1 título cortado.
2. **Control de calidad antes de subir** (control_calidad.py, dentro del control de e5_produccion): medidas (ffprobe + 3 cuadros) → título (reglas) → Gemini mira 3 cuadros con la lista del libro. Rechaza solo lo grave con confianza ≥ 0,75; si Gemini no contesta, no frena. Lo que falla se rehace (hasta 2 veces); un video ROTO después de 3 intentos queda "bloqueado" y e6_publicar no lo sube (avisa la vigía). Registro en datos/control_calidad.json. Arreglado de paso: los títulos de GOALS se cortaban a mitad de palabra ("The answer will su").
3. **Gerente diario** (gerente_diario.py, en la publicación, 1 vez por día): evalúa cada acción a los 3 días (canal cae > 15 % → se deshace sola), freno de mano (canal −25 % en 2 días → deshace la semana), propone con reglas y Gemini elige; la baranda (reglas.validar_accion) frena todo lo que no está en la lista (máx 3 por día, enfriamiento 3 días, nunca los fijos, nunca formatos sin el sí del CEO, nada se borra). Ajustes en datos/gerente_diario.json → los leen variedad.py (pesos de títulos) y e4_plan.py (topes y pausas). En seco con datos reales haría hoy: +peso a "{n} vs {a} or {b} stop challenge" (x2,5) y "99.9% WILL FAIL the FIT challenge" (x6,0), HEAD FIT 7 → 8 por semana.
4. **Motor de formatos por spec** (motor_formatos.py, pipeline/formatos/*.json, muestra_formato.yml): un formato = combinación de piezas probadas (base CONVEYOR / HEAD FIT / HEAD SLOT + piezas + perillas en rango + títulos de virales). La fábrica fabrica cualquier spec sola (estilo B). Los lunes Gemini propone specs; las que pasan las reglas se renderizan (2 muestras en Release "muestra-<id>") y abren un Issue para el sí del CEO.
5. **CRACK VS CELEBRITY** (primera spec, elegida por el CEO en lugar de DRESSING): CONVEYOR con MrBeast / IShowSpeed / Khaby Lame en la cinta, títulos "{n} vs {c} or {a} stop challenge 🔥🛑". Pedidos los recortes (recortes.yml) y fotos libres (fotos.yml). listo: false hasta el sí del CEO.
6. **Pruebas de escenarios** (pruebas_sistemas.py, en cada cambio vía pruebas.yml): 38 escenarios con Gemini simulado (contesta bien, mal, basura, nada, se cae, se pasa de las reglas), videos reales de prueba (negro, corto, mudo, chico, congelado, roto), caídas del canal, freno de mano, enfriamiento, máximo por día, specs fuera de reglas, la fábrica armando el día. Encontraron y arreglaron 6 errores antes de subir.

## 2026-12-09 · Bloque C: sistema más simple (sí del CEO: "hacé los tres")
9. **Archivo**: 18 formatos apagados salen del config (pipeline/formatos_archivados.json, tal cual) y 48 archivos de código que ya no usa ningún formato activo van a produccion/archivo/ (calculado con el grafo de imports: nada activo los usa). No se borró nada: la fábrica los sigue encontrando (prueba de escenarios "archivo…recuperables"). La reserva pasa de WHEEL a SPLIT FACE. Una sola prueba A/B a la vez (hoy: NIVEL IMPOSIBLE).
10. Gerente sin Claude: hecho (gerente diario).
11. **Semáforo honesto** (pipeline/semaforo.py → datos/semaforo.json, en cada publicación): ROJO solo si hoy o mañana no tienen sus 6 videos en YouTube, si las vistas caen más de 30 % (2 días contra los 7 anteriores) o si el control de calidad frenó un video de hoy/mañana. Lo técnico pasajero pasa a AMARILLO.
12. **Parte semanal de una página** (pipeline/parte_semanal.py, lunes, sin IA): vistas, cuánto falta para los 10 M, 3 mejores y 3 peores, qué hicieron el gerente y el control de calidad, y UNA decisión. Issue "parte-semanal" (cierra el anterior). El mensaje de Gemini sigue actualizando la página pero ya no abre otro Issue.
Pruebas: 41 escenarios OK + prueba de humo OK.

## 2026-12-09 · CRACK VS CELEBRITY aprobado (CEO, #35: "sí, aprobado") + MrBeast e IShowSpeed
- config: celebridad listo: true, estreno hasta el 14/12 (lugar asegurado; hoy el plan lo pone a las 23:30). Spec en estado "aprobado". La prueba de escenarios ahora exige que todo formato al aire tenga estado "aprobado".
- MrBeast e IShowSpeed: la búsqueda de PNG no encontró nada; nuevo pipeline/recortar_fotos.py hace el recorte desde las fotos LIBRES de Wikimedia (BiRefNet de retratos + silueta de busto + solo la persona de la cara). Quedaron 3 de MrBeast y 1 de IShowSpeed (camiseta roja de Singapur), revisados a ojo; descartadas las fotos de costado o con gente/objetos adelante.
- Crédito: cuando el recorte sale de una foto libre, la descripción del video lleva autor y licencia (CC BY / CC BY-SA) solos.
- render_cinta: un busto corto (foto cortada en el pecho) se agranda hasta la altura de los demás (máx x1,8): la celebridad queda con la cara grande y se reconoce al toque.

## 2026-12-09 · El reto ya no arranca resuelto (CEO: "ya suele aparecer medio resuelto")
- Causa: el "cuadro 0 lejos del acierto" solo existía en V2. Al volver al estilo viejo (03/12), CONVEYOR, HEAD SLOT y HEAD FIT volvieron a mostrar PERFECT! / JACKPOT a los 0,45 s. En SPLIT FACE el arranque se calculaba solo contra el acierto de las 3 filas juntas, y a mitad de ciclo las filas con giros pares coincidían solas (parecía casi resuelto).
- Arreglo (ritmo.py): todos los estilos arrancan en el punto del ciclo más lejos de cualquier acierto, a velocidad constante; el sonido se corre igual. SPLIT FACE y ERAS calculan el arranque contra TODOS los aciertos (también los de una fila sola). Prueba de escenarios nueva: arranque_nunca_resuelto.
- Dificultad: los datos de NIVEL IMPOSIBLE (14 videos) no muestran que más difícil rinda más (mediana 5,4 K vs 4,2 K, mismo % visto 162 vs 163, y por formato va para los dos lados). No se endurece todo: se sigue midiendo con la prueba A/B que ya corre.
- Se rehace el 11/12 (todavía no subido) para que salga con el arreglo.

## 2026-12-09 · Segunda oportunidad de títulos: apagada
- El CEO decidió que no hace falta (no se pide el permiso de edición). Se saca del workflow de publicación; el código queda en pipeline/segunda_oportunidad.py por si se quiere volver. Issue #34 cerrado.

## 2026-12-09 · ERAS WHEEL aprobado (#27)
- CEO: "sí a ERAS". Entra a la rotación con estreno asegurado 1 por día hasta el 16/12 (max 7/semana); se mide junto con CRACK VS CELEBRITY. Ya arranca lejos del acierto (arreglo de hoy). #25 y #4 cerrados por pedido del CEO (ya resueltos).

## 2026-12-10 · Control de calidad: falsa alarma de "congelado" en ESCAPE
- El 11/12 23:30 (ESCAPE) se frenó 3 veces por "video congelado", pero el video estaba bien: en ESCAPE solo se mueve la llave (diferencia 0,5 entre cuadros) y los 3 cuadros caían en la misma fase del loop. Ese día quedó con 5 videos.
- Arreglo: 5 cuadros en tiempos que no coinciden con el loop, y "congelado" solo si la diferencia es < 0,25 (un video realmente congelado da ~0). La IA de control ahora ve 5 cuadros en vez de 3 (menos falsas alarmas tipo "no aparece la celebridad").
- Se fabrica el ESCAPE faltante del 11/12 23:30 como extra.

## 2026-12-10 · HEAD FIT vuelve a ser fijo (16:30)
- Datos 01-08/12 a 48 h: SPLIT 26 K, HEAD FIT 23 K, CONVEYOR 12 K, ESCAPE 6 K, SLOT 5 K, GOALS 3 K. Los videos viven ~2 días (vida total = 1,04x lo de 48 h).
- Con los dos estrenos (CELEBRITY y ERAS) el cerebro dejó a HEAD FIT en 0 el 11 y el 12/12. Ahora es fijo a las 16:30 (su mejor hora); quedan 2 lugares de prueba para estrenos y rotación.
