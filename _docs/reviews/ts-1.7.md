# Revisión de la unidad TS 1.7 — Estado de sesión, reanudación y bifurcación

> Todas las revisiones de este documento las hicieron **agentes independientes**, no personas. Ninguna constituye una validación humana. `sessions.py` es un **modelo didáctico**, construido sobre el `SessionStore` del TS 1.3; no es Claude Code ni el SDK, y no hay pruebas contra servicios reales.

**Fuentes verificadas** (2026-11-26, con un agente de documentación): las páginas de sesiones y la referencia de la CLI de Claude Code, y las sesiones del Agent SDK. El resultado quedó en la discrepancia **X-03**, actualizada:
- el SDK reanuda por ID; la reanudación por nombre es una función de la CLI;
- «las sesiones conservan la conversación, no el sistema de archivos»;
- no se encontró una indicación explícita de avisar los archivos cambiados; en la unidad se presenta como la posición de la guía.

**Producción, según la política de eficiencia:**
- El autor principal escribió el código, los datos y la unidad JSON.
- Sonnet redactó las páginas EN, las preguntas, el glosario y las flashcards, e hizo la traducción.
- La revisión técnica y la calificación de aceptación las hace el modelo de mayor capacidad.

## Ronda 1 — revisión técnica independiente (2026-11-26)

**Puntajes:** A1 2; A2 a A7 en 3 (promedio 2,86).

Había un **hallazgo alto abierto**: la unidad daba dos reglas distintas sobre el contenido del aviso de cambios. Las páginas dicen que no se parafrasea; la clave de q-0075, el glosario y una flashcard incluían «lo que cambió». Por eso **no se registra la aceptación**.

Hallazgos medios:
- se afirmaba que la sesión original queda intacta al bifurcar (q-0067 y una flashcard);
- el código escribía las conclusiones del resumen como hechos;
- el glosario hablaba de «hallazgos confirmados»;
- al enunciado de q-0073 le faltaba un dato.

Hallazgos bajos: una etiqueta de Intermedio 1, un conteo fijo en el Ejemplo 3 y pistas de longitud en cuatro claves.

**Verificación.** Las soluciones de Intermedio 1 y Avanzado 1 se ejecutaron y funcionan.

**Elegibilidad:** las 10 preguntas son `exam-core`.

### Ciclo de corrección 1 de 3

**Decisión.** El aviso de cambios **nombra** los archivos (puede adjuntar el diff sin procesar) y **no parafrasea** el cambio. Se aplica en todo el material.

**Código:**
- `structured_summary` antepone «Hypothesis: » a cada conclusión, con su prueba;
- el Ejemplo 3 calcula el conteo de mensajes.

**Contenido:** se corrigieron todos los hallazgos.

## Ronda 1 — revisión pedagógica y bilingüe independiente (2026-11-26, Sonnet)

**Puntajes:** B1 2, B2 3, B3 2, B4 2, B5 2, B6 3, B7 2. Ningún criterio queda por debajo de 2, pero había hallazgos mayores:
- el enunciado de q-0075 era ambiguo;
- la opción a de q-0074 chocaba con la decisión de permitir el diff sin procesar;
- en español, «resumen del diff» chocaba con «resumen estructurado»;
- el aviso de Intermedio 1 mezclaba idiomas dentro de un bloque de código y estaba incompleto;
- había distractores poco plausibles en q-0066 a q-0068, y solapamiento entre q-0066 y q-0070;
- las dificultades estaban infladas (q-0073 y otras).

**Corrección (dentro del ciclo 1):** se corrigieron todos los hallazgos, incluidos los recomendados:
- terminología («confiable», «resultado de herramienta», «biblioteca»);
- citas traducidas en la prosa;
- una sección de ideas equivocadas en 02;
- el campo `notes` en el resumen de Intermedio 2;
- tabla K&S coherente con los `ks_ids`;
- objetivos alineados con la unidad JSON.

## Ronda 2 — re-calificación 1 con un agente nuevo (2026-11-26, modelo de mayor capacidad)

**Puntajes:** A3 2, los demás en 3 (promedio técnico 2,86; pedagógico 3,0). Quedaba **un hallazgo mayor abierto**: la función de referencia `change_notice()` contradecía la regla que enseña la unidad. No decía que no se confiara en los resultados anteriores, y llamaba «nuevos» a archivos cambiados que la sesión no había leído. Por eso la unidad **no se aceptó**.

### Ciclo de corrección 2 de 3

- `change_notice()` agrega la línea «Do not rely on your earlier results for those files.», y la etiqueta pasa a «Changed files you have not read». Hay una prueba nueva.
- El Ejemplo 2 imprime el aviso.
- El ejemplo de resumen de la página coincide con la salida del código.
- El glosario y las flashcards se alinearon con la regla.
- Se quitó un import sin uso.

## Ronda 3 — re-calificación 2 con otro agente nuevo (2026-11-26, modelo de mayor capacidad)

**Puntajes:** los 14 criterios en 3. El promedio técnico es **3,0** y no queda ningún hallazgo crítico ni mayor. **Resultado: unidad aceptada**, tras 2 de los 3 ciclos de corrección permitidos.

El agente nuevo hizo estas comprobaciones:
- ejecutó los ejemplos; las salidas coinciden;
- las pruebas pasan (52);
- ejecutó la solución de Avanzado 1;
- comparó el escenario de Intermedio 1 con `change_notice()`.

**Elegibilidad:** las 10 preguntas son `exam-core`, con claves correctas y la mejor única opción.

**Pulido posterior a la aceptación:**
- el orden de las líneas del aviso es el mismo en el código y en la página;
- las explicaciones de q-0067 ya no afirman que la sesión original queda sin cambios al usar `fork_session`;
- Intermedio 1 nombra los dos archivos cambiados que no se leyeron.

**Opcional no aplicado (m4):** el resumen lista los archivos borrados como cambiados, sin su estado. Es aceptable para un modelo didáctico.

**Fuera del contenido:** los directorios temporales de `sync_shared.py` se movieron a `.sync-tmp/`, fuera de los proyectos Quarto. Quarto los detectaba durante el render y fallaba.

