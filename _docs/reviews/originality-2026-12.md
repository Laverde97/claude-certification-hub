# Revisión de originalidad frente a la guía del examen — 2026-12-04

> Trabajo y revisiones de **agentes**, no de personas. No es una validación humana ni una evaluación legal.

## Motivo

Una auditoría previa a hacer público el código encontró redacción casi literal de la guía en elementos de conocimiento y habilidad del Dominio 1. El control automático de paráfrasis solo se había aplicado desde el Dominio 2.

## Correcciones (EN/ES)

- 43 elementos de TS 1.1–1.7 reescritos como resultados de aprendizaje propios, con los mismos identificadores y correspondencias; filas de las tablas de los índices alineadas.
- Frases que repetían la guía en páginas, glosario, *flashcards*, comentarios de código, registro de discrepancias y algunos elementos de TS 2.1, 4.2, 4.3 y 4.4.
- Material que adaptaba preguntas de muestra de la guía: preguntas q-0009, q-0020, q-0041, q-0047, q-0076, q-0102 y q-0164; la historia didáctica de TS 1.2/1.3 (nuevo tema: agricultura) y las descripciones breves de herramientas de TS 2.1.
- q-0030, q-0033, q-0069 y q-0178 cambiaron de redacción.

## Revisiones

- **Originalidad (modelo superior):** leyó las preguntas de muestra y las comparó con el banco y las unidades; las sustituciones se volvieron a revisar.
- **Académica y bilingüe:** cinco defectos bloqueantes en la primera pasada, todos resueltos. Después rechazó q-0076 y q-0102 por reciclar páginas, y q-0102 y q-0047 por originalidad y explicación; corregidos y confirmados.
- Las 11 preguntas editadas se revisaron de nuevo. Las puntuaciones de la rúbrica de las unidades no se recalcularon; los revisores indicaron que los cambios no las alteran.

## Control automático

`python3 scripts/paraphrase_check.py --all`: elementos de las unidades (solapamiento de 4 palabras < 0,30) y secuencias de 10 o más palabras en todos los archivos de texto, salvo títulos identificadores, nombres de productos y el título de la guía. Es un filtro, no una prueba.

## Límites

- No se compararon una por una las 243 preguntas en español ni toda la prosa en español.
- Quedan filas de requisitos que restablecen el alcance del examen con atribución, y se reproducen títulos de *task statements*, dominios y escenarios como identificadores.
- q-0041 conserva una forma cercana a una pregunta de muestra (revisada y aceptada tras cambiar un distractor).

## Segunda pasada — material en español y traducciones

- Un agente de modelo superior leyó los 243 enunciados y opciones en español y los comparó con las preguntas de muestra y los objetivos de la guía. De la prosa en español leyó las filas de requisitos y las frases que citan la guía, **no** las páginas completas, los ejercicios ni la mayoría de las explicaciones.
- Cambios: preguntas q-0014, 0020, 0041, 0043, 0077, 0079, 0084, 0094, 0101, 0135, 0136, 0142, 0200 y 0203; varios elementos y objetivos de unidades, dos términos de glosario y una autoevaluación de TS 3.2.
- Los encabezados de los 30 *task statements* y de los 4 laboratorios se sustituyeron por descripciones propias, y se reescribieron 28 elementos de requisitos de TS 2.4–4.3.
- Un agente académico reevaluó **solo A1, A2, B1 y B7** de las unidades cuyo texto cambió (3 en todas tras las correcciones). Los demás criterios conservan su fecha original y no se verificaron de nuevo. Detalle por unidad en `coverage.json`.
- q-0102: se confirmó que el cambio de «hand-offs» a «handoffs» no altera el sentido.

## Tercera pasada — prosa en español no leída (2026-12-05)

- Cuatro agentes independientes, uno por dominio (1–4), leyeron las páginas en español sin los bloques de código, los ejercicios, las explicaciones de preguntas y distractores, el glosario y las *flashcards*, y los compararon con la guía. No leyeron el código, las salidas generadas ni las páginas en inglés completas. Las opciones de respuesta se habían leído en la segunda pasada.
- Se reescribieron en EN y ES los hallazgos obligatorios y la lista pendiente de redacciones cercanas (explicaciones, preguntas y elementos de requisitos). Un hallazgo sobre la lista de temas fuera de alcance era erróneo (la guía sí menciona la tokenización) y se revirtió.
- Dos agentes más revisaron lo reescrito (académico y originalidad). Los casos que consideraron «aceptables con atribución» o de la misma familia que una pregunta de muestra (q-0047, q-0109, q-0153, q-0157, q-0188) se mantienen con situación y distractores propios.
- Nada de esto es una evaluación legal ni validación humana.

## Cuarta pasada — inglés, código y salidas (antes de la vista previa)

- Criba del texto renderizado en inglés (secuencias de 8 palabras y solapamiento por oración) y lectura de las entradas por un agente, que además revisó comentarios, cadenas y datos del código de ejemplo, las salidas generadas y los pasajes «For the exam»/«The guide». No leyó toda la prosa en inglés ni la lógica ejecutable.
- Se aplicaron todos los cambios obligatorios (incluidas cinco coincidencias con preguntas de muestra) y se revisaron de nuevo. Sigue sin haber evaluación legal ni validación humana.
