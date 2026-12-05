# Revisión de la unidad TS 2.1 — Interfaces de herramientas con descripciones y límites claros

> Todas las revisiones de este documento las hicieron **agentes independientes**, no personas. Ninguna constituye una validación humana. `router.py` es un **modelo didáctico**, no el mecanismo real con el que Claude elige herramientas. Sus parámetros (margen del 20 %, bonificación de +8,0 y solapamiento de 0,5) son supuestos y se declaran como tales en las páginas.

**Fuentes verificadas** (2026-11-28, agente de documentación): *Define tools* de la documentación de Claude (`SOURCE_REGISTRY.md` D-17). Se confirmaron los campos `name`, `description` e `input_schema`, la recomendación de escribir «al menos 3–4 frases», `input_examples`, `strict` y las opciones de `tool_choice`. No hubo discrepancias nuevas con la guía.

**Producción:** un agente constructor Sonnet escribió el código, los datos, las páginas EN/ES, las preguntas, el glosario y las flashcards.

## Ronda 1 — 2026-11-28

- **Rúbrica (agente Opus nuevo):** A1–A7 = 3 y B1–B7 = 3, con un promedio técnico de 3,0. **Aceptada.**
  - Hallazgo medio: el texto de `knowledge_skills` en `ts-2.1.json` copiaba casi literalmente la guía, lo que incumple la regla de fuentes.
  - Hallazgos bajos: una afirmación sobre la salida de V1, falta de pruebas para las soluciones de los ejercicios, etiquetas de contenido y el estado de la página del dominio.
  - Preguntas: q-0082 debía remitir al TS 1.4.
- **Revisión pedagógica y bilingüe (agente Sonnet):** 13 hallazgos, ninguno alto.
  - Un botón de la interfaz mal nombrado en ES.
  - La solución de Básico 2 no pasaba su propio verificador.
  - Pistas en las respuestas de q-0078 y q-0079.
  - Diferencias entre opciones EN y ES en q-0080 y q-0082.
  - Calcos en ES.
  - Ítems de autoevaluación que preguntaban de memoria por la salida de los ejemplos.

## Ciclo de corrección 1

Las 18 correcciones se aplicaron en una sola intervención. Además:
- Se parafrasearon los conocimientos y habilidades; `paraphrase_check` da un solapamiento de 0,00 con la guía.
- Se agregaron q-0084 y q-0085, porque el validador exige 10 preguntas por unidad.
- Se agregaron 2 pruebas de las soluciones de los ejercicios.

## Re-revisión dirigida — 2026-11-28

Solo se verificó lo que tocaron las correcciones, con agentes independientes.

- **Opus (técnica):**
  - q-0078 a q-0083 aprobadas.
  - q-0084 copiaba el enunciado del ejercicio Básico 2; se cambió el par de herramientas.
  - Paráfrasis fieles.
  - `#rename` coincide con la salida real.
  - La solución de Básico 2 pasa el verificador.
  - A1, A2 y B4 se mantienen en 3.
- **Sonnet (pedagógica y bilingüe):** q-0078 a q-0081 aprobadas. Se corrigieron q-0082 a q-0085: contenido agregado en ES, la clave de q-0083 como opción más larga y la dificultad de q-0085, que pasó a intermedio.
- **Opus (q-0082 a q-0085 tras las correcciones):**
  - Unificado «escalamiento».
  - Precisión del distractor a de q-0084 y del distractor d de q-0085.
  - Se aplicó al pie de la letra el texto dado por el revisor (`pass-after-fix`).
- **Recorte de la clave ES de q-0082:** la eliminación de las colas en c y d la había dejado más larga y aparecía como pista por longitud. Lo verificó un agente independiente.

**Resultado:** unidad aceptada. Las 10 preguntas están en `quality-assured` y su elegibilidad como exam-core la confirmaron agentes. Validación humana: ninguna.
