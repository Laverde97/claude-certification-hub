# Revisión de la unidad TS 1.3 — Invocación de subagentes, paso de contexto y creación

> Todas las revisiones de este documento las hicieron **agentes independientes**, no personas. Ninguna constituye una validación humana. Las pruebas se ejecutan con **clientes simulados (mocks)**; no hay pruebas contra la API real.

**Producción, según la política de eficiencia del autor (2026-11-25):**
- Sonnet redactó las páginas EN, las preguntas, el glosario y las flashcards, e hizo la traducción al español.
- El autor principal escribió el código y la unidad JSON.
- Las revisiones técnicas críticas y la calificación de aceptación las hace el modelo de mayor capacidad.

## Ronda 1 — revisión técnica independiente (2026-11-25)

**Puntajes:** A1 2, A2 2, A3 2, A4 3, A5 2, A6 2, A7 3. El promedio es **2,29**, por debajo del umbral de 2,5, así que la unidad **no se aceptó**.

Hallazgos mayores:
1. Se afirmaba un orden de resultados paralelos que la documentación no describe, y además contradecía el modo en segundo plano.
2. El diagrama y los números del Ejemplo 3 (130 s y 40 s) no coincidían con el código: el último turno no era una síntesis.

Hallazgos menores:
- la redacción sobre bifurcaciones («sin cambios» solo está documentado para `/branch`);
- el alias `Task(...)` en el glosario;
- los valores por defecto de `model`;
- `tools=[]`;
- lo que recibe un subagente en Claude Code;
- el caso A del Ejemplo 2 estaba codificado a mano;
- una prueba de concurrencia que no probaba la concurrencia;
- las comprobaciones del Ejemplo 5;
- las versiones en las referencias;
- duplicaciones con el TS 1.2;
- en q-0032, dos opciones correctas casi equivalentes.

**Elegibilidad:** las 10 preguntas son `exam-core`. Se recomendó revisar q-0032.

### Ciclo de corrección 1 de 3

**Código:**
- El Ejemplo 3 ahora incluye una delegación de síntesis real. Las cifras quedan en 50 s y 3 llamadas frente a 140 s y 6 llamadas, calculadas a partir de la traza.
- Una prueba nueva con `threading.Barrier(4)` demuestra que las cuatro llamadas se ejecutan a la vez.
- Se añadieron comentarios en los Ejemplos 2 y 5.

**Contenido (EN/ES):** se corrigieron todos los hallazgos.

**Secciones nuevas:**
- costos y límites de la creación en paralelo (A5);
- diagnóstico de un coordinador que no delega (A6).

**Otros cambios:** q-0032 se reescribió; se corrigieron dos términos del glosario.

## Ronda 1 — revisión pedagógica y bilingüe independiente (2026-11-25, Sonnet)

**Puntajes:** B1 2, B2 3, B3 2, **B4 1**, B5 3, B6 2, B7 2. B4 queda por debajo de 2, así que la unidad **no se aceptó**.

Hallazgos mayores:
- **Preguntas:** q-0027 y q-0031 eran casi duplicadas; había pistas de longitud y palabras absolutas (q-0026, q-0030, q-0033, q-0034); algunas etiquetas de dificultad estaban infladas; no había ninguna pregunta sobre la decisión entre una bifurcación y un subagente nuevo.
- **Práctica:** S3 y K4 solo se practicaban con ejercicios de diagnóstico o clasificación, sin producir nada.
- **Español:** deslices de registro es-CO y terminología inconsistente con el TS 1.2.

**Corrección (dentro del ciclo 1):**
- q-0025 a q-0034 se reescribieron o se reetiquetaron.
- Se agregó **q-0035** (K4: un subagente nuevo frente a una bifurcación); el conjunto pasa a 11 preguntas.
- Se ampliaron los ejercicios Intermedio 1 (`tools` omitido, anidamiento y elección de `model`), Intermedio 3 (escribir el turno con las cuatro llamadas) y Avanzado 2 (llamadas `resume` y `fork_session`).
- Se corrigieron todos los deslices de español.

## Ronda 2 — re-calificación con un agente nuevo (2026-11-25, modelo de mayor capacidad)

Un agente nuevo, sin participación previa y sin conocer los puntajes anteriores, aplicó la rúbrica sin cambios. Ejecutó los cinco ejemplos y las pruebas (32 aprobadas) y comparó las salidas con las páginas. También contrastó con la documentación oficial una afirmación que no cubrían X-01, X-11 ni X-12.

| Criterio | Ronda 1 | Ronda 2 | Criterio | Ronda 1 | Ronda 2 |
|---|---|---|---|---|---|
| A1 | 2 | 2 | B1 | 2 | 3 |
| A2 | 2 | 3 | B2 | 3 | 3 |
| A3 | 2 | 3 | B3 | 2 | 3 |
| A4 | 3 | 3 | B4 | 1 | 3 |
| A5 | 2 | 3 | B5 | 3 | 3 |
| A6 | 2 | 3 | B6 | 2 | 3 |
| A7 | 3 | 3 | B7 | 2 | 2 |

El promedio técnico pasó de 2,29 a **2,86**, y no quedan hallazgos críticos ni mayores. **Resultado: unidad aceptada**, tras 1 de los 3 ciclos de corrección permitidos.

**Elegibilidad.** Las 11 preguntas (q-0025 a q-0035) son `exam-core`; lo confirmaron dos agentes independientes. La clave de cada pregunta es correcta y la mejor única opción. El control quedó registrado en `metadata_log`.

**Pulido posterior a la aceptación.** Se aplicaron los 4 hallazgos menores, que no condicionaban la aceptación:
- docstrings de bifurcación coherentes con X-12;
- comentarios y cadenas de código en inglés en la página ES;
- enunciado de q-0032;
- `k2` agregado a q-0035.

