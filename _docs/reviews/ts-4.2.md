# Revisión de la unidad TS 4.2 — *Few-shot prompting* para mejorar la consistencia y la calidad de la salida

> Todas las revisiones de este documento las hicieron **agentes independientes**, no personas. Ninguna constituye una validación humana. El revisor simulado, las tablas de ranuras y lapsos, el conjunto de herramientas y señales, el umbral de superposición y los documentos de extracción (`shared/code/ccar_f/ts_4_2/`) son **modelos didácticos**; sus cifras son elecciones didácticas y así se indican. La unidad no hace afirmaciones de producto: es técnica de *prompting* respaldada por la guía.

## Ronda 1 — 2026-12-01

- **Rúbrica técnica (agente nuevo):** A1 = 2; A2–A7 = 3. Promedio técnico 2,86: **aceptada**, con correcciones obligatorias.
  - El bloque de salida del Ejemplo 2 atribuía a la instrucción cuatro preguntas aclaratorias donde el lector por razonamiento hace tres.
  - El cuarto ejemplo de `ambiguity.py` parafraseaba la petición de prueba 6 («Where is my parcel? It was bought on ACC-90»), de modo que la demostración y la prueba compartían vocabulario.
  - La ocupación de ranuras del 0,80 y el 0,85 no se explicaba; el 0,68 sin ejemplos no tenía aserción en las pruebas.
  - La afirmación de transitividad con tres ejemplos contradecía la salida del código.
  - `ex1_format.py` imprimía «1 examples».
- **Revisión pedagógica y bilingüe (agente):** B4 = 2, B7 = 2; B1–B3, B5 y B6 = 3. Promedio 2,71.
  - BL-1: q-0215 reciclaba el autoexamen de la página 02.
  - BL-2: q-0221 reciclaba el autoexamen 2 y el ejercicio intermedio 3.
  - BL-3: «tragar/tragada/tragado» como calco de *swallow*.
  - BL-4: los tokens de severidad aparecían traducidos en ES cuando el código solo acepta `low`/`medium`/`high`/`critical`.
  - BL-5: la página de práctica en ES no usaba la etiqueta de la interfaz «Ver en inglés».
  - BL-6: la definición ES de `fabricated-value` decía que el modelo «no podía decir que no», en vez de que se le quitó la manera honesta de informar la ausencia.

## Ciclo de corrección 1

Se corrigieron los defectos anteriores en una sola intervención: el bloque del Ejemplo 2 pasó a cuatro preguntas (tres equivocadas y una correcta); el cuarto ejemplo de ambigüedad se separó de la petición 6; se explicaron las ranuras 12/60 y 9/60 y el 0,68; se agregó la aserción del 0,68; se corrigió la transitividad; `ex1_format.py` imprime «1 example»; se sustituyó «tragar» por «silenciar»; los tokens de severidad quedaron en código; se usó «Ver en inglés»; se corrigió la definición del glosario; se reescribieron q-0215, q-0217, q-0221 y q-0222 y se pulieron q-0212, q-0213, q-0214, q-0216, q-0218, q-0220 y q-0223.

## Re-revisión dirigida — ciclo 2

- **Técnica:** A1 volvió a quedar en 2; A2–A7 en 3 (2,86). Los siete arreglos se confirmaron, pero quedaban dos defectos de exactitud:
  - el titular «10 bien, 0 mal, 0 preguntas» era un ajuste a las mismas diez peticiones y no llevaba la advertencia de que no era un pronóstico;
  - `03-implementation.qmd:79` decía que el lector literal solo acertaba en las dos peticiones casi copiadas, cuando acierta en cinco (dos copias y tres valores por defecto).
- **Pedagógica y bilingüe:** B7 subió a 3; B4 siguió en 2. La media de los siete criterios es **2,86** (B4 = 2, B7 = 3 y los demás 3); el informe del revisor decía 2,71 por un error aritmético, corregido aquí. Tres enunciados reciclaban material de la unidad:
  - q-0212 repetía el ejercicio básico 2(b) (trabajo de CI, cuatro campos, cuatro formas);
  - q-0216 reutilizaba el escenario del agente de soporte de `01:73` y el remedio del autoexamen 3;
  - q-0223 repetía el ejercicio avanzado 2(5) y además enunciaba su propia respuesta.

## Ciclo de corrección 2

Se agregó la advertencia de ajuste frente a pronóstico en las tres páginas y en ambos idiomas; se corrigió el 5 de 10 del lector literal; se reescribieron q-0212 (fechas ISO en un *changelog*), q-0216 (razones que no nombran la señal) y q-0223 (ajuste frente a transferencia con *backlog* y auditoría externa); se corrigió la presuposición de dos herramientas en q-0214; q-0220 pasó a dificultad intermedia; se reequilibraron las claves (a = 3, b = 4, c = 3, d = 2); se estandarizó «campos que admiten nulos» y se corrigieron los ocho detalles de terminología ES.

## Confirmación dirigida final — 2026-12-01

- **Técnica:** A1 = 3; A2–A7 = 3. **Promedio 3,0.** Las dos advertencias están en EN y ES, todas las cifras citadas se reproducen del código (24/60, 41/60, 0,68, 0,13, 0,80, 0,85, 0,78/0,67, 5/10, 7/0/3, 10/0/0) y el cuarto ejemplo ya no comparte número de cuenta ni sustantivo con la petición 6 (superposición 0,11). Sin defectos bloqueantes.
- **Pedagógica y bilingüe:** B4 = 3; B7 = 3. **Promedio 3,0.** Los tres reciclajes desaparecieron; las tres preguntas nuevas tienen escenario propio, contenido ES idéntico al EN opción por opción, todos los distractores explicados, clave que no es la más larga en ambos idiomas y dificultad honesta. Sin defectos bloqueantes.

Tras la confirmación se aplicaron solo correcciones no bloqueantes señaladas por los revisores: distractores de q-0216 distintos de los de q-0214, q-0223 reclasificada de S2 a K3 y marcada como complementaria en el índice, opción c de q-0212 sin ambigüedad, tres claves recortadas un carácter para eliminar la pista de longitud y la estandarización ES de «campos que admiten nulos». Estas correcciones se validaron con las pruebas y el validador estructural; no cambiaron las puntuaciones.

**Resultado:** unidad aceptada, los 14 criterios en 3. Las 12 preguntas están en `quality-assured`. Once son `exam-core` y elegibles para el simulador; q-0223 es **complementaria** (ajuste frente a transferencia, una explicación original sobre diseño de evaluación) y está excluida. Validación humana: ninguna.

## Revisión dirigida de las ediciones posteriores a la confirmación — 2026-12-04

Las correcciones no bloqueantes aplicadas tras la confirmación final solo se habían validado de forma estructural. Un agente independiente nuevo (modelo superior, solo lectura) las revisó: q-0212, q-0216, q-0223, la clave de las 12 preguntas y la terminología de «campos que admiten nulos».

- **Bloqueante:** la explicación del distractor b de q-0223 usaba la cantidad de ejemplos, que el enunciado no daba. Se agregó que el *prompt* tiene cuatro ejemplos.
- **No bloqueantes:** q-0216 no decía que el par de señales fuera nuevo, y la explicación de su distractor d describía un fallo que el enunciado no informaba; quedaba un «campos anulables» en los datos de la unidad. Los tres se corrigieron.
- **Confirmación dirigida del mismo agente:** q-0216 y q-0223 aprobadas. q-0212 y las 12 claves, sin defectos.

Las puntuaciones de la rúbrica no cambian. Validación humana: ninguna.
