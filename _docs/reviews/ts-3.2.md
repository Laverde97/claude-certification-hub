# Revisión de la unidad TS 3.2 — Creación y configuración de comandos personalizados y skills

> Todas las revisiones de este documento las hicieron **agentes independientes**, no personas. Ninguna constituye una validación humana. El registro de skills y comandos, el analizador de *frontmatter*, el simulador de `context: fork` y el selector entre skill y CLAUDE.md (`shared/code/ccar_f/ts_3_2/`) son **modelos didácticos**.

**Fuentes:** `SOURCE_REGISTRY.md` D-10 (reverificada el 2026-11-29) y las discrepancias X-02 (comandos fusionados en skills; `~/.claude/commands/` sigue sin documentarse) y X-17 (`allowed-tools` preautoriza y no restringe; **confirmada textualmente** el 2026-11-29 por el agente revisor), en recuadros con su etiqueta.

## Ronda 1 — 2026-11-29

- **Rúbrica (agente Opus nuevo):** A1, A6 y B4 = 2; los demás en 3. Promedio técnico 2,71: **aceptada**, con correcciones obligatorias.
  - La unidad decía que, sin marcador, la entrada del usuario se pierde; la documentación indica que Claude Code agrega `ARGUMENTS: <valor>`. `$0`/`$1` (base 0) figuraban como elección didáctica aunque están documentados. La tabla de síntomas se apoyaba en ese error.
  - q-0147 era de memoria («según la guía…»); pistas por longitud en q-0144 y q-0150.
  - El revisor encontró la cita textual de `allowed-tools`; X-17 y D-10 se actualizaron y se cerró el punto pendiente.
- **Revisión pedagógica y bilingüe (agente Sonnet):** orden de `term_es` en tres términos, «opacado» frente a «oculto», cursivas de primera aparición por página (*skill*, *frontmatter*, *prompt*, *plugin*), concordancia y contenido agregado en q-0144, matiz faltante en q-0143 y un calco («instrucción» por *prompt*).

## Ciclo de corrección 1

Todo se corrigió en una sola intervención: `substitute` agrega `ARGUMENTS: <valor>` y el Ejemplo 2 lo muestra; `disallowed-tools` descrito como limitado al turno; `background` por defecto con *fork*; el analizador acepta listas separadas por espacios; seis preguntas cambiaron (q-0143, q-0144, q-0147, q-0148, q-0150, q-0151).

## Re-revisión dirigida — 2026-11-29

El mismo agente Opus re-puntuó A1, A6 y B4: **todos en 3**; las seis preguntas aprobadas; sin regresiones (ejecutó el analizador con listas separadas por espacios y comas).

**Resultado:** unidad aceptada, los 14 criterios en 3. Las 11 preguntas están en `quality-assured`. q-0148, q-0150 y q-0151 son complementarias y están excluidas del simulador oficial; las otras ocho son exam-core, con elegibilidad confirmada por agentes. Validación humana: ninguna.
