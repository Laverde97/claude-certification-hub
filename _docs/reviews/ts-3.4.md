# Revisión de la unidad TS 3.4 — Cuándo usar el modo plan y cuándo la ejecución directa

> Todas las revisiones de este documento las hicieron **agentes independientes**, no personas. Ninguna constituye una validación humana. El clasificador de tareas, el modelo de costo de retrabajo, el simulador de presupuesto de contexto y el flujo combinado (`shared/code/ccar_f/ts_3_4/`) son **modelos didácticos**; sus pesos y umbrales son elecciones didácticas, y los criterios de la guía se etiquetan como tales (la documentación no fija ningún umbral de archivos ni de complejidad).

**Fuentes:** `SOURCE_REGISTRY.md` D-24 (modo plan y subagentes integrados, 2026-11-29) y D-08; la discrepancia X-19 (la guía habla de exploración «segura»; en el modo plan Claude sigue ejecutando comandos de *shell* para explorar y solo se bloquean las ediciones del código), en un recuadro con su etiqueta.

## Ronda 1 — 2026-11-29

- **Rúbrica (agente Opus nuevo):** A1, A3, B4 y B5 = 2; los demás en 3. Promedio técnico 2,71: **aceptada**, con correcciones obligatorias.
  - El clasificador daba al número de archivos un peso igual al umbral, así que una tarea mecánica de 15 archivos iba al modo plan: la misma «regla de los diez archivos» que la unidad rechaza.
  - La unidad decía que el modo plan no saca la lectura de la conversación principal; la documentación indica que la investigación del modo plan se delega al subagente Plan para que su salida quede en un contexto separado.
  - Dos afirmaciones solo se comprobaban en las pruebas, no en las salidas mostradas; pistas por longitud en q-0167, q-0168, q-0169 y q-0174; distractor c de q-0170 parcialmente cierto.
- **Revisión pedagógica y bilingüe (agente Sonnet):** matices agregados o perdidos en opciones ES de q-0164, q-0166, q-0167 y q-0172; «informa de que»; «vuelve» por «devuelve»; cursivas inconsistentes; aclaración sobre el formato de números en las salidas.

## Ciclo de corrección 1

Todo se corrigió en una sola intervención: «muchos archivos» pasó a +2 frente a un umbral de 3; el Ejemplo 1 muestra la tarea mecánica de 15 archivos (ejecución directa) y la de 45 archivos con *stack trace* (modo plan); el subagente Plan y los comandos de *shell* en el modo plan quedaron explicados con su etiqueta; ocho preguntas cambiaron de contenido y tres solo en cursivas ES. Por mi parte, amplié D-24 y registré X-19.

## Re-revisión dirigida — 2026-11-29

El mismo agente Opus ejecutó los cuatro ejemplos y las 36 pruebas, y re-puntuó A1, A3, B4 y B5: **todos en 3**; las ocho preguntas aprobadas; las glosas ES insertadas por *script* están en la prosa, no en bloques de código.

**Resultado:** unidad aceptada, los 14 criterios en 3. Las 12 preguntas están en `quality-assured`. q-0171 y q-0175 son complementarias y están excluidas del simulador oficial; las otras diez son exam-core, con elegibilidad confirmada por agentes. Validación humana: ninguna.

## Corrección posterior al commit — 2026-11-29

Al preparar el alcance del TS 3.5 detecté que mi extracción del TS 3.4 omitió una habilidad situada tras un salto de página (guía p. 15): combinar el modo plan para investigar con la ejecución directa para implementar. La unidad ya la enseñaba (`02-explore-judgement.qmd#workflow`, Ejemplo 4, Intermedio 3, Avanzado 1). Se agregó como **S4** en el JSON de la unidad, en las tablas K&S EN/ES y en el *blueprint* (páginas 14–15), y se etiquetó q-0172 con `s4`. El mismo agente Opus confirmó que S4 se enseña de forma sustantiva, que la etiqueta de q-0172 está justificada y que q-0174 **no** debe llevarla (se quitó), y que A2 sigue en 3. El cambio de `ks_ids` reinició el registro de revisión de q-0172 y q-0174 (su contenido no cambió) y se volvió a registrar con esa nota.
