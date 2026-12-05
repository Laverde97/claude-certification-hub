# Revisión de la unidad TS 2.3 — Distribución de herramientas entre agentes y configuración de tool_choice

> Todas las revisiones de este documento las hicieron **agentes independientes**, no personas. Ninguna constituye una validación humana. El catálogo, los manifiestos por rol y el «modelo» simulado que respeta `tool_choice` (`shared/code/ccar_f/ts_2_3/`) son **modelos didácticos**. La curva de degradación de la selección es un supuesto ilustrativo, no una medición, y así se indica en cinco lugares.

**Fuentes:**
- `SOURCE_REGISTRY.md` D-17 y D-23;
- la discrepancia X-08 (restricciones de `tool_choice` forzado en los modelos más recientes y con *thinking* manual), en un recuadro con su etiqueta;
- la discrepancia X-11 (`allowed_tools` preautoriza, no restringe).

## Ronda 1 — 2026-11-28

- **Rúbrica (agente Opus nuevo):** A1–A7 = 3; B4 = 2 y los demás criterios B = 3. Promedio técnico 3,0 y pedagógico 2,86: **aceptada**.
  - q-0107 b era defendible, porque el TS 2.1 recomienda fusionar herramientas que hacen el mismo trabajo.
  - q-0108 dependía de X-11 y tenía una pista por longitud.
  - El texto decía «el paso es determinista» en contra de los ejercicios.
  - Faltaban enlaces desde el TS 1.3 y el TS 2.1.
- **Revisión pedagógica y bilingüe (agente Sonnet):**
  - Hallazgo alto: un control de la interfaz mal nombrado en ES («Mostrar español»).
  - Una inconsistencia entre el texto y la tabla del documento 1.
  - El motivo poco claro del rechazo por `..`.
  - Repeticiones.
  - Una flashcard duplicada.
  - En las preguntas, q-0101 (pista), q-0105 (copiaba un ejemplo), q-0108 y q-0109 (el enunciado revelaba la respuesta).

## Ciclo de corrección 1

Todo se corrigió en una sola intervención:
- `run_shell` pasó a tener como rol de origen «none»;
- el `..` se rechaza como recorrido de rutas;
- se eliminó `fc-23-constrained`.

Por mi parte, el TS 1.3 ahora remite a los manifiestos por rol del TS 2.3 y dice que omitir `tools` hereda las herramientas disponibles. El TS 2.1 enlaza con el TS 2.3 desde `#overlap`. `scripts/terminology.py` detecta ahora «Mostrar español».

## Re-revisión dirigida — 2026-11-28

Un agente Opus independiente revisó las 6 preguntas modificadas, en lo técnico y en la equivalencia ES, los criterios afectados, los cambios de código con su salida real y los enlaces nuevos.

- **Resultado:** B4 sube a 3, y quedan los 14 criterios en 3.
- Las seis preguntas se aprobaron, sin pistas por longitud.

**Resultado:** unidad aceptada. Las 10 preguntas están en `quality-assured`. q-0106 es complementaria y está excluida del simulador oficial; las otras nueve son exam-core, con elegibilidad confirmada por agentes. Validación humana: ninguna.
