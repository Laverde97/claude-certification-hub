# Revisión de la unidad TS 2.2 — Respuestas de error estructuradas para herramientas MCP

> Todas las revisiones de este documento las hicieron **agentes independientes**, no personas. Ninguna constituye una validación humana. El servidor MCP simulado y la política del agente (`shared/code/ccar_f/ts_2_2/`) son **modelos didácticos**. `errorCategory`, `isRetryable` y `customerMessage` son una convención de aplicación que enseña la guía. No forman parte de la especificación MCP, y las páginas lo indican.

**Fuentes verificadas** (2026-11-28, agente de documentación; `SOURCE_REGISTRY.md` D-18 y D-19):
- `is_error` en `tool_result` (API de Messages);
- en la especificación MCP 2026-07-28, los errores de protocolo son errores JSON-RPC y los errores de ejecución usan `isError: true`.

La unidad no hace afirmaciones sobre `structuredContent`.

## Ronda 1 — 2026-11-28

- **Rúbrica (agente Opus nuevo):** A1 2, A2 2, A3–A7 3 y B1–B7 3. Promedio técnico 2,71: **cumple**.
  - Hallazgo alto: `knowledge_skills` en `ts-2.2.json` repetía casi literalmente la guía.
  - Hallazgo medio: el texto sobre idempotencia contradecía a `errors.py` y al Ejemplo 2.
  - Hallazgo medio: el Ejemplo 3 propagaba un error de validación normalizable que el texto decía resolver localmente.
  - En las preguntas, había que reescribir el enunciado de q-0094 y recortar la clave de q-0098.
- **Revisión pedagógica y bilingüe (agente Sonnet):**
  - «falla» usada como sustantivo en q-0090;
  - opciones ES con contenido omitido (q-0093, q-0096, q-0098);
  - pistas por longitud y distractores de paja en 5 preguntas;
  - etiquetas de dificultad infladas;
  - autoevaluaciones que preguntaban de memoria por la salida;
  - calcos en ES («amable», «tique», «brecha»).

## Ciclo de corrección 1

Todo se corrigió en una sola intervención:
- paráfrasis con `paraphrase_check` en exit 0;
- la idempotencia quedó como error transitorio con «puede haberse procesado»;
- en el Ejemplo 3, «mi último pedido» no es normalizable;
- se agregó q-0099, porque el validador exige 10 preguntas.

Además, `scripts/terminology.py` ahora detecta «la falla» como sustantivo.

## Re-revisión dirigida — 2026-11-28

Solo se revisó lo que tocaron las correcciones.

- **Opus (técnica):** A1 3 y A2 3; promedio técnico 3,0, **aceptada**.
  - Verificó la idempotencia y la salida real del Ejemplo 3, que es 2 de 5 con 8 llamadas.
  - Pidió correcciones en q-0097 (distractores de paja), q-0098 (el enunciado no decía que el motivo es visible) y q-0099 (la clave era la opción más larga).
- **Sonnet (pedagógica y bilingüe):**
  - Las preguntas aprobadas.
  - En q-0099 ES pidió «plataforma de código» y *pull requests*.
  - Las páginas corregidas aprobadas.
  - B4, B6 y B7 se mantienen en 3.
- **Aplicación de las correcciones:** se usó tal cual el texto de los revisores en EN. Las traducciones ES las verificó un agente independiente, y se aplicó su ajuste («no trae categoría»).

**Resultado:** unidad aceptada. Las 10 preguntas están en `quality-assured` y su elegibilidad como exam-core la confirmaron agentes. Validación humana: ninguna.
