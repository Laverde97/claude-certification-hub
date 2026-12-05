# Revisión de la unidad TS 2.5 — Selección y uso de las herramientas integradas (Read, Write, Edit, Bash, Grep, Glob)

> Todas las revisiones de este documento las hicieron **agentes independientes**, no personas. Ninguna constituye una validación humana. El repositorio en memoria, el selector de herramientas, el simulador de Edit y el explorador incremental (`shared/code/ccar_f/ts_2_5/`) son **modelos didácticos**; los parámetros de la regla de lectura y los conteos de archivos están etiquetados como elecciones didácticas.

**Fuentes:** `SOURCE_REGISTRY.md` y las discrepancias X-14 (Glob y Grep fuera del conjunto por defecto en macOS, Linux y WSL; ampliada el 2026-11-29 con `--tools` frente a `--allowedTools` y los modos de salida de Grep) y X-15 (lectura previa a Edit según el modelo), en recuadros con su etiqueta.

## Ronda 1 — 2026-11-29

- **Rúbrica (agente Opus nuevo):** A1 = 2, B4 = 2 y los demás criterios en 3. Promedio técnico 2,86: **aceptada**, con correcciones obligatorias de exactitud.
  - Grep se describía como si devolviera líneas por defecto; el modo por defecto es `files_with_matches` (solo rutas).
  - `--tools` y `--allowedTools` se trataban igual; `--tools` da exactamente lo listado y nombrar Glob o Grep en `--allowedTools` restituye ambas.
  - «Una lectura parcial no cuenta» iba más allá de la documentación, que solo excluye la lectura cortada con aviso `PARTIAL view`.
  - Una nota del Ejemplo 1 no coincidía con la salida.
  - Pistas por longitud en q-0128 y q-0130; q-0123 con dificultad inflada; distractores débiles en q-0127.
- **Revisión pedagógica y bilingüe (agente Sonnet):** una opción ES de q-0125 con contenido agregado, un calco en q-0130, glosas de primera aparición (*hooks*, *ripgrep*, *ugrep*, *bfs*, *suite*), un término de glosario con paréntesis en inglés y pistas por longitud en q-0122 y q-0123.

Los datos de producto se verificaron contra la documentación antes de corregir.

## Ciclo de corrección 1

Todo se corrigió en una sola intervención: modos de salida de Grep; `selector.py` modela `--tools` y `--allowedTools` por separado, con prueba; la regla de lectura se limita al caso `PARTIAL view` y el rechazo tras leer las líneas 1–4 queda como supuesto didáctico; nota del Ejemplo 1; preguntas reequilibradas, q-0123 intermedia, q-0128 reetiquetada k1–k3; correcciones ES y del glosario. `sync_shared.py` genera salidas solo para módulos `ex<n>`.

## Re-revisión dirigida — 2026-11-29

El mismo agente Opus re-puntuó A1 y B4 y revisó las seis preguntas modificadas: **A1 = 3, B4 = 3**, todas aprobadas; nada de lo puntuado con 3 se rompió.

**Resultado:** unidad aceptada, los 14 criterios en 3. Las 11 preguntas están en `quality-assured`. q-0127 y q-0129 son complementarias y están excluidas del simulador oficial; las otras nueve son exam-core, con elegibilidad confirmada por agentes. Validación humana: ninguna.
