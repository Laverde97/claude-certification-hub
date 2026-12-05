# Revisión de la unidad TS 3.1 — Configuración de archivos CLAUDE.md con jerarquía, alcance y organización modular

> Todas las revisiones de este documento las hicieron **agentes independientes**, no personas. Ninguna constituye una validación humana. El árbol de archivos en memoria, el cargador de memoria, la expansión de `@import`, el informe al estilo de `/memory` y el divisor de archivos (`shared/code/ccar_f/ts_3_1/`) son **modelos didácticos**.

**Fuentes:** `SOURCE_REGISTRY.md` D-12 (reverificada el 2026-11-29) y las discrepancias X-05 y X-06 (ampliadas el 2026-11-29: `CLAUDE.local.md` no se ignora automáticamente; `/memory` lista ubicaciones de archivos de memoria), en recuadros con su etiqueta.

## Ronda 1 — 2026-11-29

- **Rúbrica (agente Opus nuevo):** A1, A2, B4 y B7 = 2; los demás en 3. Promedio técnico 2,71: **no aceptada** hasta corregir errores de exactitud.
  - `CLAUDE.local.md` se describía como ignorado por git automáticamente; la documentación pide agregarlo a `.gitignore`. El error venía del encargo al constructor (autor principal), no de la unidad.
  - La carga del directorio de trabajo y de sus superiores, y el orden de `CLAUDE.local.md` tras `CLAUDE.md`, figuraban como elecciones didácticas aunque están documentados.
  - `/memory` se presentaba como informe de lo cargado en la sesión; la documentación lo describe como lista de ubicaciones que abre archivos y alterna la memoria automática.
  - Citas a X-05 y X-06 que no registraban lo citado; pistas por longitud en q-0131 y q-0135; distractor implausible en q-0134; el ES repetía el primer error.
- **Revisión pedagógica y bilingüe (agente Sonnet):** «Manténla», calcos («guía» por *guidance*, «cableado», «diferencia» por *diff*), *prompt* traducido como «instrucción», una frase agramatical en q-0139, cursivas de primera aparición, una suma de líneas incorrecta (246, no 280), glosas del glosario y autoevaluaciones de memoria.

## Ciclo de corrección 1

Todo se corrigió en una sola intervención. Por mi parte, corregí D-12 y amplié X-05 y X-06. Siete preguntas cambiaron (q-0131, q-0132, q-0134, q-0135, q-0137, q-0139, q-0141); q-0131 y q-0141 pasaron a sc-2. Se agregaron el término «Política administrada (managed policy)», un recuadro X-06 sobre `/memory` y una autoevaluación de escenario nuevo en las páginas 1 y 2.

## Re-revisión dirigida — 2026-11-29

El mismo agente Opus re-puntuó A1, A2, B4 y B7: **todos en 3**; las siete preguntas aprobadas; nada de lo puntuado con 3 se rompió. Quedaba una precisión menor (la afirmación de que un clon nunca contiene `CLAUDE.local.md` se calificó como supuesto del modelo), que apliqué en EN y ES.

**Resultado:** unidad aceptada, los 14 criterios en 3. Las 11 preguntas están en `quality-assured`. q-0133, q-0134 y q-0138 son complementarias y están excluidas del simulador oficial; las otras ocho son exam-core, con elegibilidad confirmada por agentes. Validación humana: ninguna.
