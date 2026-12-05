# Revisión de la unidad TS 1.2 — Orquestación coordinador–subagente

> Todas las revisiones de este documento las hicieron **agentes independientes**, no personas. Ninguna constituye una validación humana. Las pruebas se ejecutan con **clientes simulados (mocks)**; no hay pruebas contra la API real.

## Ronda 1 — revisiones independientes (2026-11-25)

Dos agentes nuevos revisaron la unidad en modo de solo lectura:
- un agente técnico, que además hizo el control de elegibilidad curricular;
- un agente pedagógico y bilingüe.

Ninguno reportó hallazgos críticos.

| Criterio | Puntaje ronda 1 | Criterio | Puntaje ronda 1 |
|---|---|---|---|
| A1 Exactitud | 2 | B1 Objetivos | 2 |
| A2 Trazabilidad | 3 | B2 Progresión | 3 |
| A3 Implementación | 2 | B3 Ejercicios | 2 |
| A4 Razonamiento arquitectónico | 3 | B4 Preguntas | 2 |
| A5 Trade-offs | 3 | B5 Antipatrones | 3 |
| A6 Fallos y depuración | 3 | B6 Claridad | 3 |
| A7 Disciplina de alcance | 2 | B7 Equivalencia bilingüe | 2 |

El promedio técnico fue 2,57. Aunque ningún criterio quedó por debajo de 2, había hallazgos mayores, así que la unidad **no se aceptó** en esta ronda.

### Hallazgos mayores y corrección (ciclo de corrección 1 de 3)

| # | Hallazgo | Corrección |
|---|---|---|
| T1 | La orden de pruebas de la página 3 nombraba un archivo inexistente | Ahora apunta a `test_ts12_code.py test_units.py` (EN/ES) |
| T2 | La agregación no se ejercitaba: la tarea de síntesis se construía desde el corpus, no desde los `tool_result` recibidos | Se añadió `Decide(fn)`: el coordinador simulado decide a partir de su propio historial. `hub_findings()` agrega lo que llegó por el centro. Una prueba demuestra que, si el centro pierde los resultados, la síntesis reporta que faltan hallazgos |
| T3 | La prueba de aislamiento era circular | El mock registra las solicitudes. La prueba verifica que la primera solicitud del subagente contiene solo su tarea, mientras que el historial del coordinador ya era más largo |
| P1 | La solución de Avanzado 1 tenía un error por uno (*off-by-one*) y perdía `findings` en el resultado parcial | Se corrigió el código (EN/ES) |
| P2 | K1 y S4 estaban asignados a ejercicios que no los practicaban | Se añadió el ejercicio Intermedio 3 (contrato de error y traza) y se reasignaron K1 y S4 |
| P3 | Las etiquetas de dificultad no se correspondían con la dificultad real | q-0020 pasó a intermedia. q-0024 se reescribió como escenario y quedó en intermedia |
| P4 | Algunos distractores delataban la respuesta y había un patrón en la clave | Se reescribieron q-0021 c y q-0022 a/c. Las claves de q-0019 y q-0022 pasaron a d; las claves de una sola respuesta quedaron repartidas 2/2/2/2 |
| P5 | La explicación de q-0019 c contradecía la propia unidad | Se reescribió la explicación |

### Hallazgos menores corregidos

- **Matices de producto.** «Por defecto» en el aislamiento y la memoria. Se añadieron los subagentes anidados y la mensajería entre agentes, impuestos o evitados por configuración. Las bifurcaciones (*forks*) y la reanudación se presentan como configuraciones explícitas. Esto se aplicó en las páginas, el glosario, q-0015, q-0018 y q-0024.
- **Runtime.** Ahora tiene:
  - un límite de turnos del subagente;
  - errores estructurados para herramientas no permitidas, JSON inválido y `stop_reason` inesperado;
  - `_context_messages` fuera del contexto del modelo (solo queda en la traza);
  - el coordinador ya no trata `max_tokens` ni otros `stop_reason` como llamadas a herramientas.

  Hay 5 pruebas nuevas.
- **Ejemplo 3.** Ahora está guiado por los vacíos: vuelve a delegar exactamente los vacíos reportados. Hay una prueba del límite de rondas que indica los vacíos restantes.
- **`partial_results`.** Se aclaró que está vacío en el Ejemplo 4.
- **Referencias al TS 1.3.** Se marcaron en el texto sobre redacción de prompts del coordinador y en la ejecución paralela.
- **Avanzado 2 (c).** Se sustituyó por un caso límite, para no repetir el TS 1.1.
- **Redacción del Intermedio 2.** Se corrigió.
- **Introducción de los objetivos.** Ahora es coherente con el TS 1.1.
- **Español.** Usos es-CO: «estás considerando», «financiamiento», «tasas de vacancia», «afectar los doctests», «un cuello de botella por eliminar», «excede el tiempo de espera». Se eliminó el relleno que alteraba el sentido en q-0020 y q-0022, y se restauraron las comillas invertidas de código en los encabezados.

### Pendiente para la auditoría bilingüe del dominio

- **«reportar» frente a «informar».** Ambos son válidos en es-CO; el TS 1.1 usa «informar». Se unificará en la auditoría bilingüe del Dominio 1 para no introducir cambios parciales.

## Ronda 2 — re-calificación con un agente nuevo (2026-11-25)

Un agente nuevo, que no participó en la redacción ni en la ronda 1 y no conoció los puntajes anteriores, aplicó la rúbrica sin cambios a la versión corregida. Ejecutó los cinco ejemplos y las pruebas (31 aprobadas). También comparó las salidas mostradas con las ejecuciones reales y contrastó las afirmaciones de producto con la documentación oficial de subagentes.

| Criterio | Ronda 1 | Ronda 2 | Criterio | Ronda 1 | Ronda 2 |
|---|---|---|---|---|---|
| A1 | 2 | 3 | B1 | 2 | 3 |
| A2 | 3 | 3 | B2 | 3 | 3 |
| A3 | 2 | 3 | B3 | 2 | 3 |
| A4 | 3 | 3 | B4 | 2 | 3 |
| A5 | 3 | 3 | B5 | 3 | 3 |
| A6 | 3 | 3 | B6 | 3 | 3 |
| A7 | 2 | 3 | B7 | 2 | 3 |

El promedio técnico pasó de 2,57 a **3,00**, y no quedan hallazgos críticos ni mayores. **Resultado: unidad aceptada** según la regla de la rúbrica, tras 1 de los 3 ciclos de corrección permitidos.

**Elegibilidad curricular.** Las 10 preguntas son `exam-core`. Lo confirmaron dos agentes independientes: el técnico de la ronda 1 y el calificador de la ronda 2, este último sobre la versión vigente. La clave de cada pregunta es correcta y la mejor única opción. El control quedó registrado en `metadata_log`.

**Pulido posterior a la aceptación.** Se aplicaron los 5 hallazgos menores de la ronda 2, que no condicionaban la aceptación:
- redacción del Intermedio 2;
- puntuación de la lista de comprobación;
- «por defecto» en q-0018 (sin cambio de alcance; es la redacción que propuso el propio agente);
- un camino real de `partial_results` no vacío (`fail_after_tool`), con su prueba;
- un comentario en el diseño A del Ejemplo 5.
