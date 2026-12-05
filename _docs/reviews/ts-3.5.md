# Revisión de la unidad TS 3.5 — Técnicas de refinamiento iterativo para la mejora progresiva

> Todas las revisiones de este documento las hicieron **agentes independientes**, no personas. Ninguna constituye una validación humana. La especificación de transformación, el ciclo de pruebas primero, el generador de entrevistas y el planificador de agrupación de problemas (`shared/code/ccar_f/ts_3_5/`) son **modelos didácticos**; los conteos de iteraciones y las probabilidades son elecciones didácticas y así se indican.

**Fuentes:** `SOURCE_REGISTRY.md` D-25 (buenas prácticas y flujos comunes de Claude Code, solo partes textuales; ampliada el 2026-11-29 con el *prompt* que primero escribe una prueba que falla para corregir un *bug*) y D-24. La mayor parte de esta TS es técnica, no producto: las técnicas de la guía se etiquetan como respaldadas por la guía; la documentación no las contradice, aunque no describe escribir primero una suite completa, ni una regla para agrupar problemas que interactúan, ni los ejemplos de entrada y salida como técnica general.

## Ronda 1 — 2026-11-29

- **Rúbrica (agente Opus nuevo):** A1, B4 y B7 = 2; los demás en 3. Promedio técnico 2,86: **aceptada**, con correcciones obligatorias.
  - La página 1 decía que el primer intento del Ejemplo 2 pasa tres de ocho pruebas; la salida muestra cuatro.
  - La afirmación «la documentación no describe escribir las pruebas primero» era excesiva: la tabla de *prompts* incluye escribir una prueba que falla y luego corregir.
  - El distractor d de q-0180 contradecía lo que la página 1 presenta como opción eficiente.
  - El ES repetía el error del número.
- **Revisión pedagógica y bilingüe (agente Sonnet):** el mismo número, un calco en q-0176 («volver consistentes») y una frase sin oración principal en una solución.

## Ciclo de corrección 1

Todo se corrigió en una sola intervención; cambiaron q-0176, q-0180, q-0185 y q-0186. Por mi parte, amplié D-25.

## Re-revisión dirigida — 2026-11-29

El mismo agente Opus re-puntuó A1, B4 y B7: **todos en 3**; las cuatro preguntas aprobadas. Quedaban una cláusula repetida en `index.qmd` (EN) y un ajuste léxico opcional en q-0180 ES («salida exacta»), que apliqué.

**Resultado:** unidad aceptada, los 14 criterios en 3. Las 12 preguntas están en `quality-assured`. q-0185 es complementaria y está excluida del simulador oficial; las otras once son exam-core, con elegibilidad confirmada por agentes. Validación humana: ninguna.
