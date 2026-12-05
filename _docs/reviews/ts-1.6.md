# Revisión de la unidad TS 1.6 — Estrategias de descomposición de tareas

> Todas las revisiones de este documento las hicieron **agentes independientes**, no personas. Ninguna constituye una validación humana. Los ejemplos son **modelos didácticos deterministas** que no hacen llamadas a modelos; no hay pruebas contra la API real.

**Producción, según la política de eficiencia del autor:**
- El autor principal escribió el código, los datos y la unidad JSON.
- Sonnet redactó las páginas EN, las preguntas, el glosario y las flashcards, e hizo la traducción al español.
- Las revisiones técnicas críticas y la calificación de aceptación las hace el modelo de mayor capacidad.

**Tamaño.** La unidad tiene 3 requisitos de conocimiento y 3 habilidades, así que se dimensionó en 4 secciones, 4 ejemplos y 5 ejercicios. Tiene 10 preguntas, el mínimo que exige el validador para una unidad redactada.

## Ronda 1 — revisión técnica independiente (2026-11-25)

**Puntajes:** A1 2, A2 3, A3 2, A4 3, A5 3, A6 2, A7 2. El promedio es **2,43**, por debajo del umbral, así que la unidad **no se aceptó**.

Hallazgos mayores:
1. Se afirmaba como un hecho un efecto de posición en la atención del modelo.
2. La pasada de integración recibía los archivos completos, en contra de lo que decían las páginas.
3. Las compuertas (*gates*) se enseñaban, pero no estaban implementadas.
4. Dos salidas presentadas como «ejecución real» eran cadenas fijas.

Hallazgos menores:
- `choose()` ignoraba uno de sus dos criterios;
- algunas pruebas eran tautológicas;
- el modelo tenía una posible colisión de nombres y un `StopIteration`;
- había contenido complementario sin marcar;
- a q-0042 le faltaba contexto;
- q-0041 se parecía demasiado a la pregunta de ejemplo de la guía.

**Elegibilidad:** las 10 preguntas son `exam-core`. Se pidió ajustar q-0041 y q-0042.

### Ciclo de corrección 1 de 3

**Código:**
- `prompt_chain` ahora acepta compuertas.
- La pasada de integración recibe solo `interface_listing` (exportaciones e importaciones con su aridad).
- Las salidas de los Ejemplos 2 y 4 se calculan; el caso B ejecuta `adaptive_review`.
- `choose()` usa los dos criterios.
- La aridad se lee de los datos, con claves por módulo.
- Se agregó una protección cuando el presupuesto supera el número de módulos.
- Hay 3 pruebas nuevas y otras más estrictas: 14 en total.

**Contenido (EN/ES):**
- se matizó la afirmación sobre la atención;
- se marcó como «Más allá de la guía» el contenido complementario (diseños híbridos y fórmula de impacto);
- se reescribió q-0041 y se dio contexto a q-0042.

## Ronda 1 — revisión pedagógica y bilingüe independiente (2026-11-25, Sonnet)

**Puntajes:** B1 2, B2 3, B3 2, **B4 1**, B5 2, B6 3, B7 2. B4 queda por debajo de 2, así que la unidad **no se aceptó**.

Hallazgos mayores:
- Tres preguntas contradecían las páginas sobre lo que recibe la pasada de integración.
- K2 estaba asignado a un ejercicio que no lo practicaba.
- Básico 2 acoplaba pasos que deben ser independientes.
- Había dificultades infladas (q-0039 y q-0043).
- La terminología en español era inconsistente.

**Decisión.** La pasada de integración recibe solo los listados de interfaces, como hace el código; las preguntas se ajustaron a eso.

**Sugerencias no adoptadas**, para conservar la consistencia del sitio:
- «Lista de comprobación de dominio» se mantiene, porque es la etiqueta de todas las unidades.
- «Creación en paralelo» se mantiene, como en el TS 1.3.
- Se usa «pipeline», como en el TS 1.2, en lugar de «canalización».

**Corrección (dentro del ciclo 1):**
- se diferenciaron las preguntas duplicadas;
- se ajustaron las dificultades y se redujeron las pistas;
- K2 se asignó a Básico 2 e Intermedio 1;
- Básico 2 ahora tiene pasos independientes y un paso final de fusión;
- se agregó la sección de ideas equivocadas frecuentes;
- se corrigieron los calcos y la terminología del español.

## Ronda 2 — re-calificación 1 con un agente nuevo (2026-11-25, modelo de mayor capacidad)

**Puntajes:** A1 2, A2 3, A3 3, A4 3, A5 3, A6 2, A7 2 (promedio técnico 2,57); todos los B en 3. Los umbrales se cumplen, pero quedaba **un hallazgo mayor abierto**: el glosario, una flashcard y dos docstrings contradecían lo que recibe la pasada de integración. Por eso la unidad **no se aceptó**.

### Ciclo de corrección 2 de 3

- Se corrigió la contradicción en el glosario, la flashcard y los dos docstrings.
- La regla de que la pasada de integración recibe solo los listados de interfaces se presenta como el diseño de esta unidad, no como una regla de la guía.
- El conteo de la pasada única se deriva de que no hay paso de interfaces.
- Se reformuló la opción b de q-0036.
- Las compuertas quedan rotuladas como ayuda de diseño ajena a la guía. En consecuencia, **q-0038 pasa a `complementary`** (`simulator_eligible: false`), con su entrada en `metadata_log`.
- Se agregó una tabla síntoma → causa → diagnóstico (A6).

## Ronda 3 — re-calificación 2 con otro agente nuevo (2026-11-25, modelo de mayor capacidad)

| Criterio | R1 | Re-cal. 1 | Re-cal. 2 | Criterio | R1 | Re-cal. 1 | Re-cal. 2 |
|---|---|---|---|---|---|---|---|
| A1 | 2 | 2 | 3 | B1 | 2 | 3 | 3 |
| A2 | 3 | 3 | 3 | B2 | 3 | 3 | 3 |
| A3 | 2 | 3 | 3 | B3 | 2 | 3 | 3 |
| A4 | 3 | 3 | 3 | B4 | 1 | 3 | 3 |
| A5 | 3 | 3 | 3 | B5 | 2 | 3 | 3 |
| A6 | 2 | 2 | 3 | B6 | 3 | 3 | 3 |
| A7 | 2 | 2 | 2 | B7 | 2 | 3 | 2 |

El promedio técnico es **2,86** y no queda ningún hallazgo crítico ni mayor. **Resultado: unidad aceptada**, tras 2 de los 3 ciclos de corrección permitidos.

**Elegibilidad.**
- 9 preguntas son `exam-core`.
- q-0038 es `complementary`: el agente la confirmó y quedó excluida del simulador oficial.
- La clave de cada pregunta es correcta y la mejor única opción.

**Pulido posterior a la aceptación.** Se aplicaron los menores recomendados:
- en q-0045, la explicación aclara que se trata del diseño de la unidad;
- se ajustó la redacción del conteo derivado;
- concordancia de género en el índice ES;
- título del ejercicio Básico 1 y término del glosario alineados con las páginas;
- docstring reflujado.

