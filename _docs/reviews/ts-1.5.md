# Revisión de la unidad TS 1.5 — Hooks del Agent SDK

> Todas las revisiones de este documento las hicieron **agentes independientes**, no personas. Ninguna constituye una validación humana. `hooks.py` es un **modelo didáctico** cuya forma imita la del SDK; no es el SDK. Los turnos del modelo están programados, y no hay pruebas contra la API real.

**Fuentes verificadas** (2026-11-26, con un agente de documentación): las páginas de hooks del Agent SDK y de Claude Code. El resultado quedó registrado como la discrepancia **X-13**, que matiza la «garantía determinista» de la guía:
- un callback que lanza una excepción deja pasar la acción por defecto, salvo que el matcher tenga `on_failure="block"`;
- un hook que agota su tiempo no bloquea.

**Producción, según la política de eficiencia:**
- El autor principal escribió el código, los datos y la unidad JSON.
- Sonnet redactó las páginas EN, las preguntas, el glosario y las flashcards, e hizo la traducción.
- La revisión técnica y la calificación de aceptación las hace el modelo de mayor capacidad.

## Ronda 1 — revisión técnica independiente (2026-11-26)

**Puntajes:** A1 2, A2 3, A3 2, A4 3, A5 3, A6 3, A7 3 (promedio 2,71).

Hallazgos mayores abiertos:
1. El ejemplo de matcher se contradecía con la regla de caracteres simples.
2. La solución de Intermedio 2 no funcionaba como se afirmaba: dividía todo número entre 1000 y usaba la zona horaria local con las fechas ISO sin desfase.

Por eso **no se registra la aceptación**.

Hallazgos menores:
- Intermedio 1 dejaba pasar `bool` y `NaN`.
- El hook que se distribuye fallaba de forma abierta cuando faltaba `amount`.
- Faltaba la precedencia completa y la ejecución en paralelo de los hooks.
- `defer` no se explicaba.
- Se usaba «resultado de error» para los hooks del SDK.
- Faltaba el contexto de la recomendación del sistema de permisos.
- q-0060 decía «customer» en un escenario de desarrollo.
- q-0065 tenía la pista de la opción correcta más larga.
- En el índice, q-0065 no aparecía marcada como complementaria.

**Elegibilidad:** 9 preguntas son `exam-core`. q-0065 es `complementary`, clasificación confirmada.

### Ciclo de corrección 1 de 3

**Código:**
- `block_large_refunds` ahora falla de forma cerrada ante un monto ausente o no numérico, con su prueba (12 en total).
- El docstring documenta la regla de matchers, `defer` y la precedencia.

**Contenido (EN/ES), preguntas y soluciones de ejercicios:** se corrigió todo lo anterior. Las soluciones se ejecutaron con sus pruebas antes de publicarlas.

## Ronda 1 — revisión pedagógica y bilingüe independiente (2026-11-26, Sonnet)

**Puntajes:** B1 3; B2 a B7 en 2. Ningún criterio queda por debajo de 2, pero había hallazgos mayores:
- ninguna pregunta evaluaba la falla silenciosa central (un matcher que no coincide con nada) ni la trampa de `updatedInput`;
- había preguntas redundantes y dificultades infladas;
- había distractores débiles y una pista en las cláusulas «porque» de q-0059;
- Intermedio 2 contradecía el contrato de las herramientas del Ejemplo 1;
- S3 estaba mal asignado;
- en el español había inconsistencias de «razón/motivo» y «escalada».

**Corrección (dentro del ciclo 1):**
- q-0064 se reemplazó por una pregunta **complementaria** sobre el matcher `mcp__payments`, porque depende de la sintaxis del producto actual;
- q-0060 y q-0061 se diferenciaron;
- se reetiquetaron las dificultades y se reforzaron los distractores;
- se agregó una nota sobre las comprobaciones con estado (q-0063);
- el antes y el después de `updatedInput` quedó en la página, no en otra pregunta complementaria;
- Intermedio 2 ahora usa herramientas propias y captura las excepciones;
- S3 se asignó a Básico 2 y Avanzado 1;
- se agregaron dos términos al glosario (`fail-closed` y `deterministic-guarantee`);
- se corrigió el español.

## Ronda 2 — re-calificación con un agente nuevo (2026-11-26, modelo de mayor capacidad)

| Criterio | Ronda 1 | Ronda 2 | Criterio | Ronda 1 | Ronda 2 |
|---|---|---|---|---|---|
| A1 | 2 | 3 | B1 | 3 | 3 |
| A2 | 3 | 3 | B2 | 2 | 3 |
| A3 | 2 | 3 | B3 | 2 | 3 |
| A4 | 3 | 3 | B4 | 2 | 3 |
| A5 | 3 | 3 | B5 | 2 | 3 |
| A6 | 3 | 3 | B6 | 2 | 2 |
| A7 | 3 | 3 | B7 | 2 | 3 |

El promedio técnico es **3,0** y no queda ningún hallazgo crítico ni mayor. **Resultado: unidad aceptada**, tras 1 de los 3 ciclos de corrección permitidos.

El agente nuevo hizo estas comprobaciones:
- ejecutó los ejemplos; las salidas coinciden byte a byte;
- las pruebas pasan (48);
- extrajo y ejecutó las soluciones de Intermedio 1 y 2 (12 pruebas aprobadas);
- verificó en la documentación la regla de matchers, la ejecución en paralelo y la precedencia.

**Elegibilidad:** 8 preguntas son `exam-core`. **q-0064 y q-0065 son `complementary`** (sintaxis de matchers y comportamiento *fail-open* del producto actual): el agente las confirmó, quedan excluidas del simulador oficial y su clave es correcta.

**Pulido posterior a la aceptación:**
- el subtítulo pasa a «tres modos de fallo ejecutables»;
- se retiró una frase sobre la CLI que estaba fuera de lugar;
- se agregó la regla de que `"*"`, la cadena vacía o un matcher omitido coinciden con todo;
- el hook de reembolsos también deniega montos no finitos o no positivos (con su prueba).

**Fuera del contenido.** `scripts/sync_shared.py` ahora reemplaza `_shared` de forma atómica: dos sincronizaciones concurrentes habían roto un render.

