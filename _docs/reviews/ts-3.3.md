# Revisión de la unidad TS 3.3 — Reglas con alcance por ruta para cargar convenciones de forma condicional

> Todas las revisiones de este documento las hicieron **agentes independientes**, no personas. Ninguna constituye una validación humana. El comparador de *globs*, el cargador de reglas, la comparación con archivos CLAUDE.md por directorio y el diagnóstico (`shared/code/ccar_f/ts_3_3/`) son **modelos didácticos**; el detector de YAML que no se puede analizar es una aproximación y así se indica.

**Fuentes:** `SOURCE_REGISTRY.md` D-12 y las discrepancias X-05 (semántica de los *globs*, citada textualmente el 2026-11-29) y X-18 (la guía dice «al editar»; la documentación, Read, Write, Edit o lectura por Bash), en recuadros con su etiqueta.

## Ronda 1 — 2026-11-29

- **Rúbrica (agente Opus nuevo):** A1 = 1; A2, A6 y B4 = 2. Promedio técnico 2,43: **no aceptada**.
  - El modelo trataba un patrón sin barra (`*.md`) como limitado a la raíz y una `/` inicial como fallo; la documentación dice que `*.md` coincide en cualquier nivel bajo el directorio base y que `/*.md` se limita a él.
  - La unidad afirmaba que la documentación no fija la base de los patrones; la fija (el directorio que contiene la carpeta `.claude`, o el directorio de trabajo para reglas de usuario).
  - Faltaban `paths` como cadena separada por comas, la carga del frontmatter que no se puede analizar como regla sin alcance y la lectura por Bash como disparador.
  - Pista por longitud en q-0158; el distractor d de q-0161 se apoyaba en una afirmación contraria a la documentación.
- **Revisión pedagógica y bilingüe (agente Sonnet):** término central sin unificar («regla con alcance por ruta»), negritas en lugar de cursivas en primeras apariciones y glosas faltantes, y un comentario con el nombre de archivo equivocado.

## Ciclo de corrección 1

Todo se corrigió en una sola intervención (comparador, cargador, diagnóstico, cinco páginas EN/ES, 49 pruebas). Por mi parte, registré las citas textuales en X-05, X-18 y D-12. Cambiaron q-0153, q-0158, q-0159, q-0160 y q-0161.

## Re-revisión dirigida — 2026-11-29

El mismo agente Opus re-puntuó A1, A2, A6, B4 y B7: A1, A2, A6 y B7 en 3; B4 en 2 por dos detalles (la clave de q-0153 era la opción más larga y la explicación de d en q-0161 afirmaba algo no documentado). Los corregí yo y el agente los aprobó: **B4 = 3**.

**Resultado:** unidad aceptada, los 14 criterios en 3. Las 11 preguntas están en `quality-assured`. q-0159 y q-0161 son complementarias y están excluidas del simulador oficial; las otras nueve son exam-core, con elegibilidad confirmada por agentes. Validación humana: ninguna.
