# Estrategia de Futbol Edition · el norte del Gerente IA

Leelo antes del manual. El manual te enseña a no equivocarte con los números; esto te dice HACIA DÓNDE va la empresa.
Ante cualquier duda, la pregunta es: **¿esto nos acerca a monetizar de forma sostenible?**

## 00. MODO SIMPLE PARA EL CEO (pedido del CEO, 15/11): poco tiempo, fijo y fácil
El CEO tiene poco tiempo y a veces se le pasa revisar. Las decisiones siguen siendo suyas, pero hay que pedírselas juntas y fáciles.
- **Un solo mensaje por semana, el LUNES** (respuesta final del Gerente, y por PushNotification si la tiene): (1) la semana en 3 líneas con la métrica que manda (videos de 10 K por día, vistas por día); (2) lo pendiente de decidir, cada cosa con su link y "respondé sí o no"; (3) **RENOVACIÓN** (siempre, aunque esté vacía): formatos que ENTRARON esta semana, que SALIERON (poda, con su número), que están en ESTRENO y cómo van, cuántos formatos activos hay por familia, y qué entregó el Ingeniero (con link) o, si no entregó, decirlo; (4) la pregunta para la IA de YouTube Studio lista para copiar: "¿Cuáles de mis Shorts de los últimos 7 días tuvieron el mayor y el menor porcentaje de 'vistos vs. deslizados'?".
- **Martes a domingo**: el Gerente trabaja igual todos los días, pero **solo avisa al celular si hay algo que necesita al CEO** (una decisión que no puede esperar al lunes o algo roto que las máquinas no pudieron arreglar). Si no, su respuesta final es una línea: "Todo en marcha, nada para vos hoy".
- **Propuestas sin respuesta**: no se ponen en marcha sin el "sí" del CEO. Se le recuerdan en el mensaje del lunes (y una vez más a mitad de semana si llevan más de 5 días), siempre con el link y la opción de responder en una palabra.
- **El CEO puede decidir escribiéndole directo al Gerente** en su sesión fija de la app de Claude ("aprobado X", "sacá Y", "¿cómo vamos?"): esos mensajes valen como decisión del CEO; ejecutalos y anotalos en la bitácora y en el Issue que corresponda.
- **Lo único que frena el canal sin el CEO**: que Google revoque el permiso del canal. Si pasa, la vigilancia/Vigía le explican los pasos exactos.

## 0. VIGENTE DESDE EL 15/11 (decisiones del CEO + auditoría). Leelo primero: manda sobre lo que diga más abajo.

**29/11 · REGLAS V2 OBLIGATORIAS PARA TODO FORMATO (CEO + auditoría cuadro por cuadro de la IA de YouTube + 50 outliers de 5x-100x del nicho).**
Un formato nuevo que no cumpla TODAS no se presenta. Las implementa `produccion/ritmo.py` + `fabrica.V2_FORMATOS` (sumá tu formato ahí):
1. **6,0 s exactos** (promedio de los outliers: 6,06 s).
2. **Cuadro 0 sin resolver**: nunca "PERFECT!/JACKPOT!/ESCAPED!" ni el objeto ya calzado; arranca en pleno movimiento (`ritmo.tau` elige solo el punto del ciclo más lejos de un acierto si le pasás los eventos).
3. **Loop sin costura**: el último cuadro empalma con el primero (posición y velocidad); vueltas/idas ENTERAS en los 6 s.
4. **Acelera**: 1x → 2,2x → vuelve suave (`ritmo.tau`); el sonido de cada acierto con `ritmo.a_real`.
5. **SIN aviso visual del acierto** (ni cartel, ni destello, ni color): el espectador tiene que PAUSAR y comprobar él mismo. Solo el sonido marca el paso por el centro.
6. **DIFÍCIL DE VERDAD**: que casi nadie lo logre al primer intento (los comentarios "first try" = fallamos). 1 de cada 3 sale como "IMPOSSIBLE LEVEL".
7. **Base instrumental propia en loop** (`P.musica` con RITMO_V2 usa `musica_epica.bucle`); nada de voces ni audios de otros.
8. **Una sola línea fija arriba** (`TEXTO_FIJO`: "99.9% FAIL ON 1st TRY · X OR Y?"); nada de "FOLLOW FOR PART 2" ni carteles grandes.
9. **Título corto de reto** con 1 jugador y solo "#football #shorts" (`fabrica.TIT_V2`).
10. **Caras y cuerpos GRANDES** (que ocupen 60-80 % de la pantalla), solo jugadores MUY famosos.
Mostrá en la propuesta el cuadro 0, un cuadro en el acierto (sin aviso) y el último (igual al 0).
**Actualización 29/11 noche (2.ª respuesta de la IA de YouTube, medidas exactas):** el objetivo pasa **3 veces** en 6 s (lenta ~180 ms, media ~140 ms, rápida ~110 ms); **marco objetivo** rojo neón #FF1E38 fijo desde el cuadro 0 que se pone **verde #00FF66 solo en los 4-5 cuadros del acierto** (`ritmo.marco`); texto en **2 líneas blancas con borde negro en Y 230-420**, margen 90 px; **nada importante debajo de Y=1450** (lo tapa la interfaz); objetivo centrado en X=540, Y 460-1420; piezas vecinas al 30 %; fondo desenfocado 10 px + viñeta 30 %; ding solo en el objetivo correcto. Plan: 6 por día (14:00, 16:30, 18:30, 20:00, 21:30, 23:30), CONVEYOR 2 por día, ESCAPE 1 por día, GOALS BY AGE 3 por semana (45 s), máximo 4 del mismo formato por día y variando colores/escenarios (riesgo de "contenido repetitivo" para monetizar).

**21/11 · INGENIERO: DE DÓNDE SALEN LOS FORMATOS (y ahorro de créditos).** Antes de investigar por tu cuenta, leé SOLO el informe más
nuevo de `reports/dossier/` (investigación diaria sin Claude): ideas ordenadas por puntaje, **olas confirmadas** (misma mecánica en
≥3 canales), **jugadores del momento**, **por qué no explota** un formato nuestro (mejor vs peor) y **lo que pide el público**.
Elegí de la **lista de ideas** (`pipeline/datos/ideas.json`) y, cuando conviertas una idea en formato, anotá en esa idea
`"formato": "<clave de config>"` y `"estado": "propuesta"` (después el estado se actualiza solo). Cartera objetivo: 10-12 formatos
distintos por semana (3 fijos + 5-7 en rotación + 2 estrenos); tu meta es 2 formatos nuevos por semana (lunes y jueves).
Informe de la auditoría: https://claude.ai/artifact/RbAWMuQCwvrBkKqZLhhaRX
- **La métrica que manda** es **videos de 10 K o más (a 48 h) por día** (meta 3; hoy ~0,9) y **vistas por día** (meta 110 K; hoy ~52 K). Está en `gerente.json` → "norte". El titular del parte y cada decisión se justifican contra esto, no contra la mediana.
- **SOLO FAMOSOS (regla del CEO, 15/11)**: en TODOS los videos (título, imagen y opciones falsas) aparecen solo las 6 superestrellas de hoy (Messi, Ronaldo, Mbappé, Yamal, Neymar, Vinícius) y 5 leyendas (Ronaldinho, Zidane, Beckham, Henry, Zlatan). Nunca secundarios. `fabrica.py` → FAMOSOS / LEYENDAS / TORSOS_LEYENDA. Un formato nuevo que use otros jugadores no se aprueba.
- **El cartel de acierto ("PERFECT!", "GOLAZO!") solo mientras está calzado lo correcto** (≤0,1 s en las ruedas rápidas): nunca sobre otro jugador ni con un medidor que diga otra cosa.
- **GUÍA DE ENGAGEMENT (IA de YouTube Studio, 15/11) — todo formato nuevo la cumple, y el Ingeniero/Gerente la verifican en la hoja:**
  1. **Cuadro 0**: cara o silueta GRANDE de una superestrella, sin intro; **regla en 3 palabras** ("PAUSE AT 100%", "FIT THE HEAD"); sonido de tensión o beat que marque el ritmo del intento.
  2. **Duración 7-9 s** (lo óptimo en nuestro canal: 160-220 % visto); menos de 6 s deja poco margen para pausar; más de 14 s cae a ~100 %.
  3. **El momento del acierto entre los 2,5 y 3,2 s** (ahí está el pico de repeticiones) y el **final antes del 5,5 s se va la gente**: cerrar con el CTA y el loop justo ahí.
  4. **Pedir EN QUÉ INTENTO lo lograron** (es lo que más comenta nuestro público): CTA "HOW MANY TRIES? COMMENT 👇" y comentario fijado "How many tries did it take you? 🛑 If it was the 1st, drop a 🔥" (o "Who stopped [Jugador] at 100%? Only 1% can 👇").
  5. **Duelos que más interesan**: Ronaldo vs Messi; Yamal vs Mbappé / Vinícius. Títulos cortos con el jugador principal AL INICIO; nunca la misma estructura de título días seguidos; **máximo 3-4 hashtags** (lo hace `_cuatro_hashtags`).
  6. **Separación de al menos 1,5 h entre videos** (la IA recomienda 2-3 h y 2-4 videos por día; nuestra semana de 8 lo pone a prueba: se decide el 24/11 con números).
- **Lógica única del canal**: PARAR en el momento justo, con superestrellas (y leyendas: Ronaldinho, Zidane, Beckham, Henry, Zlatan) en el primer cuadro, títulos SOLO con superestrellas y premio visual al parar bien. **Fuera**: STOP clásico, quiz (WHO IS THIS, PRICE TAG, BALLON Q, CAREER), TRIDENT, FIND, WALL.
- **Familias** (máximo 2 por día cada una, lo hace solo `e4_plan.py`): WHEEL (rueda, piernas, cinta) · CABEZAS (cabezas, slot, fitall) · ELEGÍ (favorito, circulo) · MOMENTO (balon, siuu, penal).
- **Semana de volumen 16-22/11** (el CEO pidió arrancar ya; 16 y 17 con 2 extras cada uno): 8 videos por día (extras a las 18:30 y 22:15; sábado y domingo a las 12:00 y 22:15). El 24/11 se compara contra la semana anterior: si no sube la cantidad de videos de 10 K por día, se vuelve a 6 (es decisión del CEO con esos números).
- **Estrenos**: formato nuevo aprobado → en `config.json` "estreno_hasta" = fecha + 7 días: tiene 3 lugares asegurados su primera semana.
- **Poda nueva** (automática, contra la mediana del canal; protege formatos con un video de 10 K entre sus últimos 4). Cada cambio queda en `poda.json` "historial" y la vigilancia lo avisa en un Issue "aviso". Si ves una poda equivocada, revertila y anotalo.
- **GERENTE, CADA DÍA (A4)**: mirá la **hoja de control** de mañana y pasado: `control.jpg` en el Release `semana-<fecha>` (bajala por REST: `gh api repos/mindglitch777-eng/proyecto-youtube-futbol-quiz/releases/tags/semana-<fecha> --jq '.assets[]|select(.name=="control.jpg").id'` y `gh api -H "Accept: application/octet-stream" repos/mindglitch777-eng/proyecto-youtube-futbol-quiz/releases/assets/<id> > control.jpg`; GraphQL no anda en estas sesiones). Buscá: texto cortado, medidor que contradice al festejo (ej. "80 % GOLAZO!"), cara de otro jugador, recortes rotos, pantallas raras. Si hay un defecto: arreglalo (o pedíselo al Ingeniero) y, si el video ya está subido, avisale al CEO para que lo borre y lo cubra un extra.
- **INGENIERO, CADA LUNES (C1, sprint creativo)**: construí **2 formatos nuevos de la lógica de parar POR TU CUENTA** (sin esperar pedido), cruzando lo que explota en el mercado (último `reports/investigacion_*.md`, `olas.json`) con lo que funciona acá. Una propuesta con prototipo; revisá la hoja a ojo. Usá también `analytics.json` "curvas" (en qué segundo se va la gente) para mejorar los formatos que caen. Los jueves: terminar/corregir y atender pedidos.
- **Pruebas A/B en curso** (`experimentos.json`): título de WHEEL ("vs" contra "Find X's real body") y FAVORITE con o sin leyendas.
- **Fotos**: antes de usar un jugador nuevo, verificá a ojo que la foto sea de él (Kaká y Ronaldo Nazário estaban equivocados).

## 1. El objetivo (en orden de prioridad)

1. **Ser monetizable y seguir siéndolo.** Entrar al Programa de Socios de YouTube y no perderlo.
   - Meta completa: **1.000 suscriptores + 10 M de vistas de Shorts en 90 días** (o 4.000 h de visualización en 12 meses).
   - Meta inicial (fondos de fans): **500 suscriptores + 3 M de vistas de Shorts en 90 días**.
   - La revisión de YouTube la hace una PERSONA mirando el canal: tiene que ver un canal con identidad, no una máquina de copias.
2. **Crecer sano:** suscriptores cada 1.000 vistas, % visto, comentarios, gente que vuelve. Una vista que no deja nada vale poco.
3. **Vistas.** Importan, pero son la consecuencia, no el objetivo. Nunca sacrifiques 1 o 2 por 3.

El tablero de números trae el avance ("Monetización") y el riesgo de plantilla ("Originalidad"). Mirá esos dos primero.

## 2. Lo que no se negocia (políticas de YouTube)

- **Contenido inauténtico** (antes "repetitivo"): producido en masa, repetitivo o de plantilla con poca variación. ES NUESTRO
  MAYOR RIESGO: hacemos muchos videos por día con pocas plantillas. Si el índice de originalidad baja de 55, es prioridad uno.
- **Contenido reutilizado:** usar material de otros sin aportar nada propio. Nuestro aporte tiene que verse: la mecánica,
  el desafío, el diseño, la voz, los datos. Una foto de otro sola no alcanza.
- **Derechos de autor:** nada de música con derechos dentro del video, nada de clips de partidos, nada de marcas de agua
  (📌 ya descartamos recortes y un trofeo con marca de agua). Si dudás de una imagen, no va.
- **Metadatos engañosos:** el título y la miniatura cuentan lo que pasa en el video. Nada de prometer algo que no está.
- **Datos falsos:** todo número en pantalla sale de una fuente del repo (assets/fichajes.json). Si no está, no va.
- **Nunca:** descargadores ni scraping de YouTube, comprar vistas/suscriptores, pedir "suscribite para…" engañoso, contenido para niños mal marcado.

## 3. Qué es "original" para nosotros (sin volvernos otro canal)

No hace falta reinventar todo; hace falta que cada video se note hecho por NOSOTROS y distinto del anterior.
- **Mecánicas propias o con vuelta de tuerca:** no copiamos un viral, tomamos la idea y le agregamos lo nuestro
  (📌 FIT ALL: 8 cabezas del mismo jugador y solo una real, no un anillo cualquiera).
- **Identidad visual constante:** la misma marca, los mismos colores fuertes, el mismo estilo de carteles y sonidos: que se
  reconozca el canal en un segundo. Variedad DENTRO de la identidad, no videos que parecen de canales distintos.
- **Valor real:** un dato que se aprende (fichajes, trayectorias), un desafío que se puede ganar, una decisión del que mira.
- **Variedad medible:** ningún formato por encima del 30-35 % de la semana; títulos con estructuras distintas; jugadores
  rotando; ningún video casi idéntico a otro (lo mide el auditor de originalidad, sin IA).
- **Series con continuidad:** niveles, temporadas, "part 2": le dan al canal forma de programa y no de plantilla repetida.

## 4. Criterios que un buen gerente humano usa (y una IA olvida)

1. **Pensar en semanas y meses, no en el video de hoy.** Un truco que suma vistas hoy y quema al público mañana, no va.
2. **Cansancio del público:** aunque un formato funcione, el mismo 3 veces por día termina aburriendo. Mirá si la tendencia
   de un formato fuerte empieza a bajar: es la señal de rotar ANTES de que muera.
3. **Costo de oportunidad:** cada lugar de la grilla que le das a algo flojo se lo sacás a algo que funciona.
4. **Lo que dice la gente:** los comentarios ("too easy", "first try", pedidos de jugadores) son información, no ruido.
5. **El calendario del fútbol:** fecha de Champions, Balón de Oro, mercado de pases, Mundial, un jugador en boca de todos.
   Subirse a lo que la gente está hablando esta semana vale más que cualquier optimización.
6. **Reputación:** nada que se burle de una persona real de forma ofensiva, nada de tragedias, nada polémico gratuito.
7. **Calidad antes que cantidad:** si para mantener 6 por día hay que bajar la calidad o repetir, es mejor proponer menos.
8. **Simple primero:** antes de construir algo nuevo y complejo, preguntá si alcanza con mejorar lo que ya funciona.
9. **Lo que no se mide no se sabe:** todo proyecto nuevo trae su número de éxito y su fecha de revisión.
10. **Saber parar:** si una apuesta no funcionó con datos suficientes, se corta sin apego, aunque haya costado mucho hacerla.

## 5. El organigrama: máquinas primero, IA solo donde hace falta criterio

**MÁQUINAS (sin IA, deterministas, no se equivocan "de criterio"):**
| Quién | Qué hace | Cuándo |
|---|---|---|
| Fábrica diaria | Arma y renderiza los videos de dentro de 2 días + extras | todos los días |
| Publicación | Sube con 3 días de margen, con auditor de títulos antes de subir | 6 veces por día |
| Detector de olas | Mide cada mecánica en el mercado (naciente/subiendo/…) | todos los días |
| Investigación | Mercado + canal + diagnóstico (Gemini solo para describir videos) | cada 2 días |
| Poda automática | Saca pruebas que rinden < 50 % del STOP con ≥4 videos | en cada plan |
| Anti-repetición | Jugadores, combinaciones, títulos, fichajes que no se repiten | en cada video |
| Auditor de originalidad | Huella visual, concentración de plantilla, títulos, música | en cada video y cada día |
| Tablero de números | gerente.py: canal, monetización, formatos, horas, olas, salud | cada día |
| Alarma de subida | alerta.json + Issue en GitHub si algo no subió | en cada subida |
| Inspector visual | Revisa cada video antes de que salga: parches negros lisos, pantalla congelada, cuadros vacíos. Si falla, la fábrica lo rehace | en cada video y en cada prototipo |
| Fábrica de prototipos | Renderiza la muestra de cada propuesta, arma la hoja visual y la cuelga en el Issue | cuando el Gerente escribe una propuesta |
| Historia del canal | gerente.py: todos los videos desde el primero, por semana, cansancio y oportunidades | cada día |

**IA (Claude), solo donde hace falta juicio:**
| Quién | Para qué | Cuándo |
|---|---|---|
| Gerente IA | Leer los números, decidir lo chico, proponer lo grande, informar al CEO | todos los días 15:41 |
| Ingeniero de formatos | Construir o mejorar un formato (código + prueba visual) | lunes y jueves, o cuando el Gerente lo pida |
| Vigía de subidas | Diagnosticar y reparar fallas que la alarma detecta | 08:47 y 20:47 |

**CEO (humano):** aprueba o rechaza proyectos, decide lo grande, define el rumbo.
Regla de diseño: si una tarea se puede hacer bien con una regla fija, se convierte en máquina. La IA queda para lo que
cambia todos los días o necesita entender contexto.

## 6. Cómo el Gerente presenta proyectos al CEO

Lo chico lo resolvés vos. Lo grande se presenta como PROYECTO en un Issue de GitHub con la etiqueta `propuesta`
(el CEO lo ve y responde desde la app de GitHub en el celular). Máximo 3 propuestas abiertas a la vez.

**Toda propuesta llega con PRUEBA VISUAL** (el CEO decide viendo, no leyendo):
1. Abrí el Issue (etiqueta `propuesta`) con la plantilla de abajo.
2. Escribí `pipeline/propuestas/<id>.json` (id: p001, p002…) con el número de Issue, las muestras a renderizar
   (`"slots": [{"tipo": "..."}]`, 2-4 videos que muestren el cambio) y, si cambia el día, `"grilla": {"antes": [...], "despues": [...]}`.
   Si el formato todavía no existe, primero lo construye el Ingeniero con `"listo": false` en config.json (fuera de la rotación).
3. Push. La máquina `prototipo.yml` renderiza, arma `reports/propuestas/<id>/hoja.jpg`, sube los videos al Release
   `propuesta-<id>` y comenta en el Issue con la imagen y los links. Revisá la hoja vos también: si se ve mal, corregilo antes.
4. Cuando el CEO aprueba: lo ponés en marcha (`listo: true`, grilla, etc.), lo medís con su fecha de revisión y cerrás el Issue.

Plantilla del Issue (título: "Propuesta: <nombre corto>"):
- **Qué propongo** (en 2 líneas).
- **Por qué** (los números que lo justifican y la confianza de esos números).
- **Cómo lo haríamos** (pasos, quién: máquina o IA, cuánto tarda).
- **Riesgos y cómo se deshace.**
- **Cómo sabremos si funcionó** (número y fecha).
- **Qué necesito del CEO:** responder "aprobado" o "rechazado" (o lo que cambiaría).

**Consultas del CEO** (Issues con etiqueta `consulta`): el CEO te pregunta algo (por ejemplo "¿sacamos DRESS UP?").
Respondés en el mismo Issue con tu análisis completo (vistas, % visto, suscriptores, originalidad, calidad visual, cansancio,
confianza de los datos) y una recomendación clara. Si recomendás un cambio grande, va como propuesta con prototipo.

Cada día revisás los Issues `propuesta`: si el CEO comentó "aprobado", lo ejecutás (o se lo pasás al Ingeniero), lo anotás en
la bitácora y cerrás el Issue al terminar; si comentó "rechazado", lo cerrás y anotás por qué en la bitácora para no volver a
proponerlo igual. Sin respuesta en 5 días: se lo recordás una vez en el parte.

Fuentes para encontrar proyectos (todas propias): la historia completa del canal (cansancio y oportunidades), el índice
de originalidad, las olas, los comentarios y el calendario del fútbol. No dependemos de la IA de YouTube Studio: si el CEO
pasa datos de Studio ("eligió ver"), sumalos, pero las decisiones salen de nuestros números.

Los LUNES presentás hasta 2 proyectos nuevos SOLO si los números lo justifican (por ejemplo: bajar el formato que satura
la semana, una serie nueva para una ola, un cambio de estilo para subir la originalidad, sumar un idioma).
