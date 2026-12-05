# Revisión de la unidad TS 3.6 — Integración de Claude Code en pipelines de CI/CD

> Todas las revisiones de este documento las hicieron **agentes independientes**, no personas. Ninguna constituye una validación humana. El ejecutor simulado de `claude -p`, el *pipeline* de hallazgos, la eliminación de duplicados entre *commits* y el modelo de aislamiento de sesiones (`shared/code/ccar_f/ts_3_6/`) son **modelos didácticos**; el código de salida 0 ante una llamada denegada es una elección didáctica y el modelo de aislamiento es un supuesto ilustrativo, y así se indican. No se llama a ninguna CLI ni API real.

**Fuentes:** `SOURCE_REGISTRY.md` D-26 (modo sin interfaz, referencia de la CLI y GitHub Actions, citas textuales, 2026-11-29) y D-11; las discrepancias X-04 y X-20 (la guía presenta CLAUDE.md como el contexto de las ejecuciones en CI; la documentación recomienda `--bare` para llamadas que no necesitan *hooks*, y `--bare` omite CLAUDE.md y los *hooks*), en un recuadro con su etiqueta. El aislamiento de sesiones para la revisión, los hallazgos previos en contexto y las pruebas existentes en contexto están respaldados por la guía; la documentación no los describe.

## Ronda 1 — 2026-11-29

- **Rúbrica (agente Opus nuevo):** A1, A3 y B4 = 2; los demás en 3. Promedio técnico 2,71.
  - La unidad omitía la condición «para llamadas que no necesitan *hooks*» de la recomendación de `--bare`; por eso la solución del Avanzado 1 sugería `--bare` en un repositorio cuyo *hook* de rutas protegidas dejaría de ejecutarse sin aviso.
  - Dos afirmaciones no se veían en las salidas (todos los hallazgos «nuevos» sin hallazgos previos; la clave `is_error`).
  - Pistas por longitud en q-0189, q-0190 y q-0198; q-0191 con distractores absolutos y sin contexto de CI.
- **Revisión pedagógica y bilingüe (agente Sonnet):** *pipeline*, *pull request* y *schema* sin cursiva ni glosa; término de glosario de `--bare` fuera del patrón; una frase agramatical; traducción inconsistente de *hang*; registro coloquial.

## Ciclo de corrección 1

Todo se corrigió en una sola intervención, salvo `--permission-prompts none`, que no se agregó porque no figura en el registro verificado. Por mi parte, agregué la condición a X-20 y D-26. Cambiaron q-0189, q-0190, q-0191, q-0196 (ES) y q-0198; el cambio del ayudante `it()` alteró cursivas ES en otras preguntas, sin cambio de significado.

## Re-revisión dirigida — 2026-11-29

El mismo agente Opus ejecutó los cuatro ejemplos y re-puntuó A1, A3 y B4: **todos en 3**; las cinco preguntas aprobadas; las cursivas de las demás preguntas no cambian su significado.

**Resultado:** unidad aceptada, los 14 criterios en 3. Las 12 preguntas están en `quality-assured`, todas en sc-5. q-0195, q-0196 y q-0197 son complementarias y están excluidas del simulador oficial; las otras nueve son exam-core, con elegibilidad confirmada por agentes. Validación humana: ninguna.
