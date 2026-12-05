# Revisión de la unidad TS 2.4 — Integración de servidores MCP en Claude Code y en flujos de agentes

> Todas las revisiones de este documento las hicieron **agentes independientes**, no personas. Ninguna constituye una validación humana. El resolvedor de configuración, el *lint* de secretos, el evaluador de selección de herramientas y el catálogo de recursos (`shared/code/ccar_f/ts_2_4/`) son **modelos didácticos**; el evaluador por coincidencia de palabras es un supuesto ilustrativo y así se indica.

**Fuentes:**
- `SOURCE_REGISTRY.md` D-20, D-21 (ampliada el 2026-11-28 con la precedencia, las advertencias de configuración, `ENABLE_TOOL_SEARCH`/`alwaysLoad` y la carga sin aviso en `claude -p`/SDK) y D-23;
- la discrepancia X-16 (búsqueda de herramientas que difiere definiciones y ámbito `local`), en un recuadro con su etiqueta.

## Ronda 1 — 2026-11-28

- **Rúbrica (agente Opus nuevo):** A1 = 2, B4 = 2 y los demás criterios en 3. Promedio técnico 2,86: **aceptada**, con correcciones obligatorias de exactitud.
  - La unidad decía que la precedencia entre ámbitos no estaba documentada y que nada avisaba ante un nombre repetido; la documentación fija local > proyecto > usuario sin mezclar campos y avisa en `claude mcp list` y `/mcp`.
  - No indicaba que una `${VAR}` sin valor por defecto produce una advertencia y el servidor carga con el texto sin expandir.
  - Pistas por longitud en q-0111, q-0114, q-0116 y q-0118; q-0114 era de memoria con dificultad intermedia; distractores débiles en q-0110, q-0117 y q-0118.
- **Revisión pedagógica y bilingüe (agente Sonnet):** «tracker» sin traducir (q-0115), calcos en q-0110 y q-0113, terminología inconsistente «incidencias»/«tiquetes», cursivas de primera aparición por página (*lint*, *pull request*, *fixtures*, *commit*) y una flashcard con «hace grep».

Los datos de producto que señaló el revisor se verificaron contra la documentación antes de corregir.

## Ciclo de corrección 1

Todo se corrigió en una sola intervención: precedencia, advertencia de conflicto y variable sin definir respaldadas por la documentación (el resultado «no disponible» del modelo queda como elección didáctica más estricta); ámbito `local`; `ENABLE_TOOL_SEARCH` y `alwaysLoad`; el *lint* marca valores por defecto literales en campos de secreto; el Ejemplo 3 imprime el caso de código fuente; preguntas reequilibradas y distractores reforzados; correcciones ES. Por mi parte, q-0113 cita también la guía (TS 2.4, ámbito de proyecto) además de la documentación.

## Re-revisión dirigida — 2026-11-28

El mismo agente Opus re-puntuó A1 y B4 y revisó las ocho preguntas modificadas: **A1 = 3, B4 = 3**, todas las preguntas aprobadas. Detectó que la página 02 atribuía a la frase de límite un efecto que el evaluador no tiene (el caso de código fuente es un empate que `Grep` gana por desempate); A3 quedó en 2 hasta corregir el texto en EN y ES, y luego volvió a 3.

**Resultado:** unidad aceptada, los 14 criterios en 3. Las 10 preguntas están en `quality-assured`. q-0113 es complementaria y está excluida del simulador oficial; las otras nueve son exam-core, con elegibilidad confirmada por agentes. Validación humana: ninguna.
