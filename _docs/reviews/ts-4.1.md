# Revisión de la unidad TS 4.1 — Prompts con criterios explícitos para mejorar la precisión y reducir los falsos positivos

> Todas las revisiones de este documento las hicieron **agentes independientes**, no personas. Ninguna constituye una validación humana. El revisor simulado, el modelo de credibilidad, el triaje por categorías y el clasificador de severidad (`shared/code/ccar_f/ts_4_1/`) son **modelos didácticos**; las cifras de precisión, recall y credibilidad son elecciones didácticas y así se indican. La unidad no hace afirmaciones de producto: es técnica de *prompting* respaldada por la guía.

## Ronda 1 — 2026-11-30

- **Rúbrica (agente Opus nuevo):** A1 y B4 = 2; los demás en 3. Promedio técnico 2,86: **aceptada**, con correcciones obligatorias.
  - Tras la salida del Ejemplo 3, el texto decía que la semana 1 había partido de más confianza; partió de 0,80 frente a 0,90 en la semana 7.
  - Pistas por longitud en q-0200, q-0204 y q-0206 (que además repetía el enunciado); claves concentradas en la posición c.
  - Confirmó que «sé conservador» baja el volumen (20 → 15) sin mejorar la precisión de la categoría ruidosa (0,40 → 0,40).
- **Revisión pedagógica y bilingüe (agente Sonnet):** «confianza» usada en ES tanto para *trust* como para *confidence*; contenido agregado en las opciones ES de q-0206; calcos («traga», «puerta diaria», «barra»); términos sin cursiva ni glosa; faltaban *precision*, *recall* y *trust* en el glosario.

## Ciclo de corrección 1

Todo se corrigió en una sola intervención: *trust* pasó a «credibilidad del revisor»; diez preguntas cambiaron y las claves quedaron en tres por posición; se agregaron tres términos de glosario. En el mismo ciclo se corrigió un defecto de diseño detectado por el constructor en unidades ya aceptadas: las tablas de los índices de los Dominios 1, 2 y 3 se desbordaban entre 15 y 34 px a 375 px; ahora van dentro de `.table-responsive`.

## Re-revisión dirigida — 2026-11-30

El mismo agente Opus ejecutó los cuatro ejemplos y re-puntuó A1, B4 y B7: A1 y B4 en 3; B7 en 2 porque quedaban en ES la frase errónea de la semana 1 y dos títulos con «confianza». Los corregí yo (título de la página 2, encabezado del Ejemplo 2, índice y JSON de la unidad): **B7 = 3**. Las diez preguntas aprobadas; en q-0209 y q-0210, reordenadas, la clave y las explicaciones siguen coincidiendo.

**Resultado:** unidad aceptada, los 14 criterios en 3. Las 12 preguntas están en `quality-assured`. q-0210 es complementaria (sc-4) y está excluida del simulador oficial; las otras once son exam-core (sc-5), con elegibilidad confirmada por agentes. Validación humana: ninguna.
