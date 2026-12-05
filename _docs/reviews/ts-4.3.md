# Revisión de la unidad TS 4.3 — Salida estructurada con *tool use* y esquemas JSON

> Todas las revisiones de este documento las hicieron **agentes independientes**, no personas. Ninguna constituye una validación humana. Los simuladores, documentos y cifras de `shared/code/ccar_f/ts_4_3/` son un **modelo didáctico**.

**Origen:** un trabajo parcial hecho con OpenCode (3 páginas EN, código y datos de la unidad) se conservó y se verificó; el resto se completó después.

**Defectos corregidos del trabajo parcial** (informe del constructor): cifras fijas en `ex4`; carga útil no conforme al forzar `extract_metadata` sobre una nota; la garantía de esquema presentada sin condiciones; faltaban bloques de estado de sección; «cuatro» frente a tres modelos; afirmaciones sin respaldo; S1–S3 no pasaban la verificación de paráfrasis; un autoexamen débil.

## Ronda 1 — 2026-12-04

- **Técnica (modelo superior):** A1 = 2, A6 = 2; los demás 3. Promedio 2,71. Sin defectos bloqueantes; cinco no bloqueantes.
- **Pedagógica y bilingüe:** B1, B2 y B5 = 3; B3, B4, B6 y B7 = 2. Promedio 2,43: **no aceptada**. Preguntas y autoexámenes que reciclaban material; la clave era la opción más corta en 9 de 12; dos afirmaciones erróneas; una traducción equivocada.

## Corrección y re-revisión

Se reescribieron q-0224, q-0229, q-0231, q-0232 y q-0234, se reequilibraron las longitudes, se reemplazaron dos autoexámenes, se agregaron casos nuevos a dos ejercicios, se corrigieron las afirmaciones técnicas y la terminología ES (*pipeline*).

- **Técnica:** 3,0.
- **Pedagógica y bilingüe:** 2,86 (B7 = 2).
- **Confirmación final:** B = 3,0, sin defectos bloqueantes. Quedaba la clave de q-0230 claramente más corta; se aplicó la redacción propuesta por el revisor (sin nueva revisión).

**Alcance:** las 12 preguntas son `exam-core`, confirmadas por el revisor técnico. Escenarios: sc-1 ×2, sc-6 ×10. Posiciones de la clave: {'a': 2, 'b': 4, 'c': 2, 'd': 4}.

**Discrepancias:** X-08 (`any` y selección forzada) y X-21 (`strict: true`). Al cierre de la unidad no se había verificado el uso de nulos en modo estricto (ver el cierre abajo).

**Resultado:** unidad aceptada. Validación humana: ninguna.

## Cierre posterior — 2026-12-04

- **q-0230 (redacción final):** un agente nuevo, solo lectura, la aprobó (una sola clave, distractores correctos, sin pista de longitud, equivalencia EN/ES). Observación no bloqueante, sin cambios: solo la clave repite `tool_use` del enunciado.
- **Nulos en modo estricto:** verificado contra el texto de la documentación oficial (ver X-21). Admite el tipo `null` y los arreglos de tipos; opcional (fuera de `required`) y admitir nulos son cosas distintas. El recuadro de la página 1 se actualizó. No se ejecutó contra la API.
