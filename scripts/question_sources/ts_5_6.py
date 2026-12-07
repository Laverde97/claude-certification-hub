"""Authoring source for the original TS 5.6 practice questions (EN/ES).

    python3 scripts/question_sources/ts_5_5.py
Reuses the review-preserving merge from ts_1_1.py (same content_hash and metadata rules).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ts_1_1 import merge_into_bank  # noqa: E402

GUIDE = {"source": "guide", "ref": "CCAR-F Exam Guide v1.1, TS 5.6", "pages": "23-24"}
DOCS = {"source": "docs", "ref": "Claude API citations: incompatibility with structured outputs; citation fields (document_title, cited_text, locations)", "url": "https://platform.claude.com/docs/en/build-with-claude/citations", "consulted": "2026-12-06"}
SCOPE: dict = {"q-0341": ("complementary", "Asks what the Claude API does when citations and a structured-output schema are requested together, which comes from the product documentation and is not in the guide.")}


_EN_TERMS = __import__("re").compile(r"(?<![*\w`-])(prompts?|pipeline|schema|template|templates|null|retry|enum|commit|release|push|diff|handler|timeout|log)(?![*\w`-])")


def it(text: str) -> str:
    """Spanish prose keeps these English technical terms in italics."""
    return _EN_TERMS.sub(lambda m: f"*{m.group(1)}*", text)


def q(n, scenario, difficulty, ks, stem, options, correct, explanation, distractors, refs, basis="guide"):
    return {
        "question_id": f"q-{n:04d}", "certification_id": "ccar-f", "scenario_id": scenario, "domain_id": "d5",
        "task_statement_ids": ["ts-5.6"], "ks_ids": ks, "difficulty": difficulty,
        "question_type": "multiple" if len(correct) > 1 else "single", "selection_count": len(correct),
        "question_en": stem[0], "question_es": it(stem[1]),
        "options": [{"id": oid, "text_en": en, "text_es": it(es)} for oid, en, es in options],
        "correct_option_ids": correct, "explanation_en": explanation[0], "explanation_es": it(explanation[1]),
        "distractor_explanations": {k: {"en": v[0], "es": it(v[1])} for k, v in distractors.items()},
        "source_references": refs, "content_basis": basis,
        "scope": SCOPE.get(f"q-{n:04d}", ("exam-core", ""))[0],
        "simulator_eligible": SCOPE.get(f"q-{n:04d}", ("exam-core", ""))[0] == "exam-core",
        "review_status": "draft", "review_log": [], "metadata_log": [],
    }




QUESTIONS = [

    q(332, "sc-3", "basic", ["k1", "k2"],
      ("A research system sends three subagents to gather findings, and a coordinator condenses their prose summaries into one briefing. A director asks where the briefing's statement about customer churn comes from, and nobody can say: the briefing gives the figure with no reference to any document. What is the underlying design flaw?",
       "Un sistema de investigación envía tres subagentes a reunir hallazgos, y un coordinador condensa sus resúmenes en prosa en un único informe. Una directora pregunta de dónde sale la afirmación del informe sobre la pérdida de clientes y nadie puede decirlo: el informe da la cifra sin referencia a ningún documento. ¿Cuál es el fallo de diseño de fondo?"),
      [("a", "Sources lived only in free text, so nothing required the condensing step to carry each claim's origin forward into the briefing.",
        "Las fuentes vivían solo en texto libre, de modo que nada exigía al paso de condensación llevar el origen de cada afirmación hasta el informe emitido."),
       ("b", "The subagents' summaries were too short, so a longer summary from each one would have kept the sources beside the findings.",
        "Los resúmenes de los subagentes eran demasiado cortos, así que un resumen más largo de cada uno habría mantenido las fuentes junto a los hallazgos."),
       ("c", "The coordinator ran with too little room in its context window, so a larger window would have kept the source names intact.",
        "El coordinador trabajó con muy poco espacio en su ventana de contexto, así que una ventana mayor habría conservado intactos los nombres de las fuentes."),
       ("d", "The briefing lacks a verification stage where a second subagent reads the condensed text and writes down the source it judges each statement to come from.",
        "Al informe le falta una etapa de verificación en la que un segundo subagente lea el texto condensado y anote la fuente de la que juzga que procede cada afirmación.")],
      ["a"],
      ("Attribution survives a summarising step only when it is data that travels with each claim. Prose that names a source in passing is rewritten, merged or cut the next time the text is condensed, so the link between claim and source has to be a record the condensing step must carry forward.",
       "La atribución sobrevive a un paso de resumen solo cuando es un dato que viaja con cada afirmación. La prosa que nombra una fuente de pasada se reescribe, se funde o se recorta la próxima vez que se condensa el texto, así que el vínculo entre afirmación y fuente tiene que ser un registro que el paso de condensación esté obligado a llevar adelante."),
      {"b": ("Length does not create a link: a longer summary that names sources in the flow of the text loses them the same way when it is condensed again, because nothing marks which claim each name belongs to.", "La longitud no crea un vínculo: un resumen más largo que nombra fuentes dentro del texto las pierde igual cuando se condensa de nuevo, porque nada marca a qué afirmación pertenece cada nombre."),
       "c": ("The loss is a matter of what the condensing step is told to keep, not of memory: with a larger window the same text would still be condensed into figures without their sources.", "La pérdida depende de lo que se le pide conservar al paso de condensación, no de la memoria: con una ventana mayor el mismo texto seguiría condensándose en cifras sin sus fuentes."),
       "d": ("Reading attribution off the condensed text is guessing: where the link is already gone, the verifier can only attach a plausible source that is not necessarily the document the claim came from, and the original gap is hidden.", "Deducir la atribución del texto condensado es adivinar: donde el vínculo ya se perdió, el verificador solo puede unir una fuente verosímil que no es necesariamente el documento del que salió la afirmación, y el vacío original queda oculto.")},
      [GUIDE]),

    q(333, "sc-3", "basic", ["k3"],
      ("Two reputable agencies publish the share of rural households with fibre broadband for the same year: 22 % and 27 %. Each report states its method: one counts households that can order the service, the other counts households where it is installed. A subagent must hand both figures to the coordinator, which writes the final report. What should the subagent return?",
       "Dos agencias de buena reputación publican la proporción de hogares rurales con banda ancha de fibra para el mismo año: 22 % y 27 %. Cada informe declara su método: una cuenta los hogares que pueden contratar el servicio, la otra los hogares donde está instalado. Un subagente debe entregar ambas cifras al coordinador, que redacta el informe final. ¿Qué debe devolver el subagente?"),
      [("a", "Both figures, each with its agency, document and method, marked as differing, so that the coordinator can reconcile them or present both.",
        "Ambas cifras, cada una con su agencia, documento y método, marcadas como distintas, para que el coordinador las concilie o muestre ambas."),
       ("b", "The 27 % figure alone, because a method that counts more households is the more complete count of the two, and the report can then say so.",
        "Solo la cifra del 27 %, porque un método que cuenta más hogares es el recuento más completo de los dos, y el informe puede entonces decirlo."),
       ("c", "A single figure of 24.5 %, the midpoint, since neither agency is more credible than the other and a report reads better with one number.",
        "Una sola cifra del 24,5 %, el punto medio, ya que ninguna agencia es más creíble que la otra y un informe se lee mejor con un solo número."),
       ("d", "The 22 % figure alone, because the lower number is the safer one to use when the sources disagree, and a planner is least surprised by it.",
        "Solo la cifra del 22 %, porque el número menor es el más seguro cuando las fuentes discrepan, y a quien planifica lo sorprende menos.")],
      ["a"],
      ("Credible sources that disagree are information in themselves, and the difference here is a difference of definition. Returning both values with their attribution and method keeps what the coordinator needs to reconcile them for the question the report answers, or to show both.",
       "Las fuentes creíbles que discrepan son información en sí mismas, y aquí la diferencia es de definición. Devolver ambos valores con su atribución y método conserva lo que el coordinador necesita para conciliarlos según la pregunta que responde el informe, o para mostrar los dos."),
      {"b": ("Taking the larger figure is an arbitrary rule: the two methods answer different questions (can order against is installed), and the choice is the coordinator's to make with both values in front of it.", "Quedarse con la cifra mayor es una regla arbitraria: los dos métodos responden preguntas distintas (puede contratar frente a tiene instalado) y la elección le corresponde al coordinador con ambos valores a la vista."),
       "c": ("A midpoint is a number that no agency published and that measures nothing; it also removes the methods, so the reader cannot tell what the figure counts.", "Un punto medio es un número que ninguna agencia publicó y que no mide nada; además borra los métodos, así que el lector no puede saber qué cuenta la cifra."),
       "d": ("Taking the lower figure is another silent rule. It hides the second agency, and the report then states a number as settled when credible sources differ.", "Quedarse con la cifra menor es otra regla silenciosa. Oculta a la segunda agencia, y el informe presenta como establecido un número cuando fuentes creíbles difieren.")},
      [GUIDE]),

    q(334, "sc-3", "basic", ["k4", "s4"],
      ("A subagent reads a pharmacy chain's public stock page for one antiviral medicine and returns the headline count with the page's URL. The run on 3 March returns 220 packs and the run on 10 March returns 175. The synthesis step reports that two sources give different stock levels. Which field in the record would have made the two values interpretable?",
       "Un subagente lee la página pública de existencias de una cadena de farmacias para un antiviral y devuelve el recuento principal con la URL de la página. La ejecución del 3 de marzo devuelve 220 envases y la del 10 de marzo, 175. El paso de síntesis informa que dos fuentes dan niveles de existencias distintos. ¿Qué campo del registro habría hecho interpretables los dos valores?"),
      [("a", "The date each count refers to, recorded in its own field, so the two values read as one source observed on two different days.",
        "La fecha a la que se refiere cada recuento, registrada en un campo propio, de modo que los dos valores se lean como una misma fuente observada en dos días."),
       ("b", "A confidence score from the subagent for each reading, so the coordinator can set the less certain count aside as unreliable.",
        "Una puntuación de confianza del subagente para cada lectura, de modo que el coordinador pueda apartar como poco fiable el recuento menos seguro."),
       ("c", "The supporting excerpt copied word for word from each page, so the coordinator can compare the sentences that gave 220 and 175.",
        "El extracto de respaldo copiado palabra por palabra de cada página, de modo que el coordinador pueda comparar las frases que dieron 220 y 175."),
       ("d", "A method field naming how the chain counts packs, so the coordinator can check whether the two counts used different definitions.",
        "Un campo de método que indique cómo cuenta los envases la cadena, de modo que el coordinador pueda comprobar si los dos recuentos usaron definiciones distintas.")],
      ["a"],
      ("Both counts were true, at different times. A date field in each record lets the synthesis step read them as an observation series, a fall of 45 packs in a week, instead of two statements that disagree. This is the purpose of carrying dates in structured output.",
       "Los dos recuentos eran ciertos, en momentos distintos. Un campo de fecha en cada registro permite al paso de síntesis leerlos como una serie de observaciones, una caída de 45 envases en una semana, y no como dos afirmaciones que discrepan. Es el propósito de llevar fechas en la salida estructurada."),
      {"b": ("A confidence score says nothing about when a count was taken, and setting aside the lower count as unreliable would discard a real observation and keep a stale one.", "Una puntuación de confianza no dice nada de cuándo se tomó un recuento, y apartar el recuento menor como poco fiable descartaría una observación real y conservaría una desactualizada."),
       "c": ("The two excerpts would read the same apart from the number, so comparing the sentences shows what the figures are, not that they were taken a week apart.", "Los dos extractos dirían lo mismo salvo el número, así que comparar las frases muestra cuáles son las cifras, no que se tomaron con una semana de diferencia."),
       "d": ("Both readings come from the same page and the same way of counting; the difference between them is time, which a method field does not record.", "Ambas lecturas salen de la misma página y de la misma forma de contar; la diferencia entre ellas es el tiempo, que un campo de método no registra.")},
      [GUIDE]),

    q(335, "sc-3", "intermediate", ["s1", "k2"],
      ("Three subagents research the recall history of a product line. The coordinator will merge their output, remove duplicates and write the report. The team has to choose the format the subagents return. Which format best supports the merge?",
       "Tres subagentes investigan el historial de retiradas de una línea de productos. El coordinador fusionará su salida, eliminará duplicados y redactará el informe. El equipo debe elegir el formato que devuelven los subagentes. ¿Qué formato respalda mejor la fusión?"),
      [("a", "One record per finding, with the claim, source URL, document name and supporting excerpt as separate fields, so duplicates and sources can be matched.",
        "Un registro por hallazgo, con afirmación, URL de la fuente, nombre del documento y extracto de respaldo como campos separados, de modo que se puedan emparejar los duplicados."),
       ("b", "A narrative summary per subagent that ends with a numbered list of the URLs consulted, with matching numbers in the text, so each claim points to a source.",
        "Un resumen narrativo por subagente que termina con una lista numerada de las URL consultadas, con los números correspondientes en el texto, de modo que cada afirmación apunte a una fuente."),
       ("c", "One record per finding with the claim and its URL, and the document name and excerpt kept in a separate appendix, so the records stay compact.",
        "Un registro por hallazgo con la afirmación y su URL, y el nombre del documento y el extracto en un apéndice aparte, de modo que los registros sean compactos."),
       ("d", "One record per finding with the claim, a self-reported confidence from 0 to 1 and the name of the website, so weak findings can be dropped.",
        "Un registro por hallazgo con la afirmación, una confianza autoinformada de 0 a 1 y el nombre del sitio web, de modo que se puedan descartar los hallazgos débiles.")],
      ["a"],
      ("Merging needs to match claims, compare their sources and keep each source with the claim it supports. That is possible only when the claim and its source details are separate, structured fields in a record, which later steps can carry through unchanged.",
       "Fusionar exige emparejar afirmaciones, comparar sus fuentes y mantener cada fuente con la afirmación que respalda. Eso solo es posible cuando la afirmación y los datos de su fuente son campos separados y estructurados de un registro, que los pasos posteriores pueden llevar adelante sin cambios."),
      {"b": ("Numbered references in prose tie a claim to a source only through numbers that a rewrite can renumber, move or drop, and a merge cannot compare two summaries' numbers with each other.", "Las referencias numeradas en prosa unen una afirmación con una fuente solo mediante números que una reescritura puede renumerar, mover o suprimir, y una fusión no puede comparar entre sí los números de dos resúmenes."),
       "c": ("Moving the document name and excerpt to an appendix detaches them from the claim: the merge has to look in two places, and a step that drops or reorders the appendix leaves a bare URL with nothing to check it against.", "Mover el nombre del documento y el extracto a un apéndice los separa de la afirmación: la fusión tiene que mirar en dos sitios, y un paso que suprima o reordene el apéndice deja una URL desnuda sin nada con que comprobarla."),
       "d": ("A site name is too coarse and a confidence number is not evidence: the merge could not tell two documents of one site apart or find duplicates, and a reader could not check a claim against its origin.", "El nombre de un sitio es demasiado grueso y un número de confianza no es evidencia: la fusión no podría distinguir dos documentos de un mismo sitio ni encontrar duplicados, y un lector no podría contrastar una afirmación con su origen.")},
      [GUIDE]),

    q(336, "sc-3", "intermediate", ["s3"],
      ("A subagent analysing a yearbook finds the same metric for 2023 twice: 5.2 % in the chapter table and 5.9 % in a note on the last page, which reads \"revised after a recount of returns\". Its output goes to a coordinator. What should the subagent return?",
       "Un subagente que analiza un anuario encuentra dos veces la misma métrica para 2023: 5,2 % en la tabla del capítulo y 5,9 % en una nota de la última página, que dice «revisado tras un recuento de las declaraciones». Su salida va a un coordinador. ¿Qué debe devolver el subagente?"),
      [("a", "Both values with their locations, annotated with the correction as the yearbook states it, so the coordinator sees which figure is revised and why.",
        "Ambos valores con su ubicación, anotados con la corrección tal como la declara el anuario, para que el coordinador vea cuál es la cifra revisada y por qué."),
       ("b", "Both values flagged for recheck as an unresolved inconsistency in the yearbook, so that someone reads the document again before synthesis begins.",
        "Ambos valores marcados para revisión como una incoherencia sin resolver del anuario, de modo que alguien vuelva a leer el documento antes de que empiece la síntesis."),
       ("c", "Only the corrected value, 5.9 %, since the note supersedes the table, with the earlier figure left out so that the record stays clean and unambiguous.",
        "Solo el valor corregido, 5,9 %, ya que la nota sustituye a la tabla, dejando fuera la cifra anterior para que el registro quede limpio y sin ambigüedad."),
       ("d", "Both values as a conflict between two sources, each tagged with the yearbook, so the coordinator can decide which of the two to use in the report.",
        "Ambos valores como un conflicto entre dos fuentes, cada uno etiquetado con el anuario, para que el coordinador decida cuál de los dos usar en el informe.")],
      ["a"],
      ("The document itself explains the difference: one figure was revised after a recount. That is neither an unresolved inconsistency nor a disagreement between sources. Passing both values on, annotated with the correction as the document states it, lets the coordinator use the revised figure and still show that it was revised.",
       "El propio documento explica la diferencia: una cifra se revisó tras un recuento. Eso no es ni una incoherencia sin resolver ni un desacuerdo entre fuentes. Pasar ambos valores, anotados con la corrección tal como la declara el documento, permite al coordinador usar la cifra revisada y mostrar a la vez que fue revisada."),
      {"b": ("A recheck is for a gap that nothing explains; here the yearbook already says why the values differ, so a second read repeats work the document has done and delays the finding.", "Una revisión sirve para una brecha que nada explica; aquí el anuario ya dice por qué difieren los valores, así que una segunda lectura repite un trabajo que el documento ya hizo y retrasa el hallazgo."),
       "c": ("Keeping only the corrected value is a silent choice: the revision disappears from the record, and a reader who finds 5.2 % elsewhere cannot tell that it was superseded.", "Quedarse solo con el valor corregido es una elección silenciosa: la revisión desaparece del registro, y un lector que encuentre el 5,2 % en otro sitio no puede saber que fue sustituido."),
       "d": ("Two values from one yearbook, one of them explained by the yearbook, are not two sources in disagreement; calling it a conflict invents a second source and hides the explanation.", "Dos valores de un mismo anuario, uno de ellos explicado por el propio anuario, no son dos fuentes en desacuerdo; llamarlo conflicto inventa una segunda fuente y esconde la explicación.")},
      [GUIDE]),

    q(337, "sc-3", "intermediate", ["s5"],
      ("A coordinator's findings, which mix monthly cost figures, a regulator's announcement and conditional limits, are checked by a validation script. They must also be filed through a regulator's online form that accepts only plain text of at most 2,000 characters. Which design fits?",
       "Los hallazgos de un coordinador, que mezclan cifras de coste mensuales, un anuncio de un regulador y límites condicionales, los comprueba un script de validación. Además deben presentarse en un formulario en línea de un regulador que solo admite texto plano de como máximo 2000 caracteres. ¿Qué diseño conviene?"),
      [("a", "Keep the structured findings as the source and generate the filing text from them by rule, leaving out what does not fit and saying so.",
        "Conservar los hallazgos estructurados como fuente y generar de ellos el texto de la presentación por regla, dejando fuera lo que no cabe y avisándolo."),
       ("b", "Drop the structure and keep the 2,000-character text as the only version, so the script and the form read exactly the same thing.",
        "Abandonar la estructura y conservar el texto de 2000 caracteres como única versión, de modo que el script y el formulario lean exactamente lo mismo."),
       ("c", "Keep the structured data for the script and write the filing text by hand each time, so that its wording can be adjusted to fit the limit.",
        "Conservar los datos estructurados para el script y redactar a mano el texto de la presentación cada vez, de modo que su redacción pueda ajustarse al límite."),
       ("d", "Compress the structured data itself until it fits in 2,000 characters, so that one and the same record serves the script and the form.",
        "Comprimir los propios datos estructurados hasta que quepan en 2000 caracteres, de modo que un mismo registro sirva al script y al formulario.")],
      ["a"],
      ("A constraint on one output does not change what the source should be. The structured findings stay as the single source, the script checks them, and the plain-text filing is generated from them by a stated rule that also records what was left out. The constrained form never becomes the data.",
       "Una restricción sobre una salida no cambia cuál debe ser la fuente. Los hallazgos estructurados siguen siendo la fuente única, el script los comprueba, y el texto plano de la presentación se genera a partir de ellos con una regla declarada que además registra lo que se dejó fuera. La forma restringida nunca se convierte en los datos."),
      {"b": ("Keeping only the 2,000-character text throws away fields the script needs to validate, and everything that did not fit is gone from the record.", "Conservar solo el texto de 2000 caracteres tira campos que el script necesita para validar, y todo lo que no cupo desaparece del registro."),
       "c": ("Two independently maintained copies drift apart: nothing guarantees that the hand-written filing says what the validated data says.", "Dos copias mantenidas por separado divergen: nada garantiza que la presentación redactada a mano diga lo que dicen los datos validados."),
       "d": ("Compressing the data to the form's limit cuts fields and conditions out of the very record the script checks, so the limit of one output degrades the source for every reader.", "Comprimir los datos hasta el límite del formulario recorta campos y condiciones del propio registro que comprueba el script, así que el límite de una salida degrada la fuente para todos los lectores.")},
      [GUIDE]),

    q(338, "sc-3", "intermediate", ["k4"],
      ("Report X, published in 2025, states that 41 % of surveyed firms use a given tool; the survey behind it was run in 2022. Report Y, published in 2024, states 38 %, from a survey run in 2024. A subagent returns both figures, each labelled with its report's year of publication. The synthesis agent writes that use rose from 38 % to 41 %. What is wrong, and what fixes it?",
       "El informe X, publicado en 2025, afirma que el 41 % de las empresas encuestadas usa cierta herramienta; la encuesta que lo respalda se realizó en 2022. El informe Y, publicado en 2024, afirma el 38 %, a partir de una encuesta de 2024. Un subagente devuelve ambas cifras, cada una etiquetada con el año de publicación de su informe. El agente de síntesis escribe que el uso subió del 38 % al 41 %. ¿Qué falla y cómo se corrige?"),
      [("a", "The figures were ordered by publication year; each record needs the period its figure describes, which puts 41 % (2022) first.",
        "Las cifras se ordenaron por año de edición; cada registro necesita el periodo que describe su cifra, así el 41 % (2022) va primero."),
       ("b", "The figures are right but should be presented as the 2024 and 2025 figures, since publication years date the data, so the rise from 38 % to 41 % reads correctly.",
        "Las cifras son correctas pero deben presentarse como las de 2024 y 2025, ya que los años de publicación fechan los datos, de modo que la subida del 38 % al 41 % se lea bien."),
       ("c", "The two figures contradict each other, so the coordinator should keep the one from the more recent report and remove the other.",
        "Las dos cifras se contradicen, así que el coordinador debe quedarse con la del informe más reciente y eliminar la otra."),
       ("d", "The records are adequate; the synthesis agent should state a range of 38 % to 41 % and avoid saying anything about a trend.",
        "Los registros son adecuados; el agente de síntesis debe indicar un intervalo del 38 % al 41 % y evitar decir nada sobre una tendencia.")],
      ["a"],
      ("A publication date says when a document appeared, not when its figure was true. With publication years alone the synthesis agent reversed the order of the observations. A period field restores it, so the data read as a fall from 2022 to 2024 (if the two surveys are comparable).",
       "La fecha de publicación dice cuándo apareció un documento, no cuándo era cierta su cifra. Con solo años de publicación, el agente de síntesis invirtió el orden de las observaciones. Un campo de periodo lo restablece, de modo que los datos se leen como una caída de 2022 a 2024 (si las dos encuestas son comparables)."),
      {"b": ("Publication years do not date the data: report X appeared later but describes 2022, so presenting it as the 2025 figure is what produces the wrong direction.", "Los años de publicación no fechan los datos: el informe X apareció después pero describe 2022, así que presentarlo como la cifra de 2025 es lo que produce la dirección equivocada."),
       "c": ("The figures describe different years, so they do not contradict each other; removing one throws away an observation and the whole trend with it.", "Las cifras describen años distintos, así que no se contradicen; eliminar una descarta una observación y con ella toda la tendencia."),
       "d": ("A range conceals that the values belong to different years, and withholding the trend discards what the dated records could show once the period is recorded.", "Un intervalo oculta que los valores pertenecen a años distintos, y callar la tendencia descarta lo que los registros fechados podrían mostrar una vez registrado el periodo.")},
      [GUIDE]),

    q(339, "sc-3", "intermediate", ["k2"],
      ("Two subagents investigate water losses in a city's network. One returns \"23 % of treated water is lost\", from the municipal utility's annual report. The other returns an excerpt from a newspaper article: \"The utility's annual report puts network losses at 23 %. Our own meter readings in the Eastside district in May suggest 29 %.\" How should the coordinator's merge step record the article's content?",
       "Dos subagentes investigan las pérdidas de agua de la red de una ciudad. Uno devuelve «se pierde el 23 % del agua tratada», de la memoria anual de la empresa municipal. El otro devuelve un extracto de un artículo de prensa: «La memoria anual de la empresa sitúa las pérdidas de la red en el 23 %. Nuestras propias lecturas de contadores en el distrito Este en mayo sugieren el 29 %». ¿Cómo debe registrar el paso de fusión del coordinador el contenido del artículo?"),
      [("a", "The 23 % stays one claim from the report; the 29 % is a separate claim from the article, with its own scope, method and date, kept separate.",
        "El 23 % sigue siendo una afirmación de la memoria; el 29 % es una afirmación distinta del artículo, con su propio alcance, método y fecha, sin mezclarlas."),
       ("b", "The whole article is derived from the report, so only the 23 % is recorded, credited to the report, and the article is dropped as a repeat.",
        "Todo el artículo deriva de la memoria, así que solo se registra el 23 %, atribuido a la memoria, y el artículo se descarta por repetirla."),
       ("c", "A conflict between the report and the article, 23 % against 29 %, each annotated with its document, so the coordinator can reconcile them.",
        "Un conflicto entre la memoria y el artículo, 23 % frente a 29 %, cada uno anotado con su documento, para que el coordinador pueda conciliarlos."),
       ("d", "One claim with the article as its only source, holding both figures, since the article is the document the subagent read and it mentions the report.",
        "Una sola afirmación con el artículo como única fuente, que contenga ambas cifras, ya que el artículo es el documento que leyó el subagente y menciona la memoria.")],
      ["a"],
      ("The article's 23 % repeats the report, so it adds no second source for that figure. The 29 % is different: it is the article's own measurement, in one district and one month, with its own method. It is new information and needs its own attributed record; treating the whole article as derived would discard it.",
       "El 23 % del artículo repite la memoria, así que no agrega una segunda fuente para esa cifra. El 29 % es distinto: es la medición propia del artículo, en un distrito y un mes, con su propio método. Es información nueva y necesita su propio registro atribuido; tratar todo el artículo como derivado la descartaría."),
      {"b": ("Only part of the article is derived: its own meter readings are new information, so dropping the article loses a measurement that no other document has.", "Solo una parte del artículo es derivada: sus propias lecturas de contadores son información nueva, así que descartar el artículo pierde una medición que ningún otro documento tiene."),
       "c": ("The figures are not like for like: one is a network figure from the report, the other a district reading in one month with a different method, so annotating a conflict treats two different things as rival answers.", "Las cifras no son comparables: una es un dato de red de la memoria, la otra una lectura de un distrito en un mes con otro método, así que anotar un conflicto trata dos cosas distintas como respuestas rivales."),
       "d": ("Crediting the report's figure to the article loses its origin, and two figures with different scope and method cannot share one record without one of them misdescribing the other.", "Atribuir al artículo la cifra de la memoria pierde su origen, y dos cifras con alcance y método distintos no pueden compartir un registro sin que una describa mal a la otra.")},
      [GUIDE]),

    q(340, "sc-3", "intermediate", ["s2", "k3"],
      ("A coordinator holds fourteen findings: eight confirmed by independent documents, four where credible documents give different figures because they measure differently, and two that each rest on one document. Some of the documents attach caveats to their own figures. Which structure for the final report keeps the most for the reader?",
       "Un coordinador tiene catorce hallazgos: ocho confirmados por documentos independientes, cuatro en que documentos creíbles dan cifras distintas porque miden de forma diferente y dos que descansan cada uno en un solo documento. Algunos de los documentos agregan salvedades a sus propias cifras. ¿Qué estructura del informe final conserva más para el lector?"),
      [("a", "Separate sections for firm and contested findings, each contested value beside its source and method, and each source's own caveat, such as \"preliminary\", kept as is.",
        "Secciones separadas para hallazgos firmes y discutidos, cada valor discutido junto a su fuente y método, y la salvedad propia de cada fuente, como «preliminar», conservada."),
       ("b", "Firm findings first; for each contested topic, the figure backed by the most documents, with a footnote that names the other figures, their sources and any caveats.",
        "Primero los hallazgos firmes; para cada tema discutido, la cifra respaldada por más documentos, con una nota al pie que nombre las otras cifras, sus fuentes y las salvedades."),
       ("c", "Firm findings in the body; contested and single-document findings in an appendix that lists their figures and caveats but not their sources or methods, to keep the body short.",
        "Los hallazgos firmes en el cuerpo; los discutidos y los de un solo documento en un apéndice que liste sus cifras y salvedades, pero no sus fuentes ni métodos, para acortar el cuerpo."),
       ("d", "Two sections, firm and uncertain, where each uncertain topic gets one reconciled value from the coordinator and the sources' own caveats are dropped as clutter.",
        "Dos secciones, firme e incierta, donde cada tema incierto recibe un valor conciliado por el coordinador y las salvedades propias de las fuentes se suprimen por ser ruido.")],
      ["a"],
      ("Reliability differs between findings, and the reader needs to see which is which. Separate sections do that; listing each contested value with its source and method, and keeping a source's own caveat such as preliminary, gives the reader what they need to weigh the figures themselves.",
       "La fiabilidad difiere entre hallazgos y el lector necesita ver cuál es cuál. Secciones separadas lo logran; listar cada valor discutido con su fuente y método, y conservar la salvedad propia de una fuente como preliminar, da al lector lo que necesita para sopesar las cifras por sí mismo."),
      {"b": ("Backing by the most documents ranks by quantity, not independence or method; it presents the contested topic as settled in the body and demotes the other figures to a footnote.", "Que lo respalden más documentos clasifica por cantidad y no por independencia ni método; presenta el tema discutido como resuelto en el cuerpo y relega las otras cifras a una nota al pie."),
       "c": ("Figures without sources or methods cannot be weighed: the appendix keeps the numbers but removes exactly what the reader needs to judge a contested or single-document finding.", "Unas cifras sin fuentes ni métodos no pueden sopesarse: el apéndice conserva los números pero retira justo lo que el lector necesita para juzgar un hallazgo discutido o de un solo documento."),
       "d": ("A single reconciled value is a choice with no stated ground, and dropping a source's own caveat removes a warning the reader should see.", "Un único valor conciliado es una elección sin fundamento declarado, y suprimir la salvedad propia de una fuente retira una advertencia que el lector debería ver.")},
      [GUIDE]),

    q(341, "sc-3", "basic", ["k2", "s1"],
      ("In a research pipeline, the last stage must output one JSON record per claim, with the statement, the document title and a supporting excerpt. The team plans to enable the API's document citations and constrain the output with a JSON schema in the same request. According to the current API documentation, which design should the team choose?",
       "En un *pipeline* de investigación, la última etapa debe producir un registro JSON por afirmación, con el enunciado, el título del documento y un extracto de respaldo. El equipo planea activar las citaciones de documento de la API y restringir la salida con un *schema* JSON en la misma solicitud. Según la documentación actual de la API, ¿qué diseño debe elegir el equipo?"),
      [("a", "Never both in one request (a 400 error): use citations and build records in code from the cited text, ask for one cited \"field: value\" line per field and parse it, or use the schema and check excerpts yourself.",
        "Nunca ambas en una solicitud (error 400): usar citaciones y construir los registros en código a partir del texto citado, pedir una línea citada «campo: valor» por campo y analizarla, o usar el *schema* y comprobar los extractos por tu cuenta."),
       ("b", "Keep the single request and let the API place each citation inside the string fields of the records that the schema defines, which the documentation describes as the supported way to combine the two features in a single call.",
        "Mantener la solicitud única y dejar que la API coloque cada citación dentro de los campos de texto de los registros que define el *schema*, que la documentación describe como la forma admitida de combinar las dos funciones en una sola llamada."),
       ("c", "Keep the single request, because with citations enabled the API quietly ignores the schema and returns ordinary text blocks, and have the code read the citations out of those blocks to complete each record.",
        "Mantener la solicitud única, porque con las citaciones activadas la API ignora el *schema* en silencio y devuelve bloques de texto corrientes, y hacer que el código lea las citaciones de esos bloques para completar cada registro."),
       ("d", "Declare the citation fields as required properties of the schema, so that the API accepts the request and fills those fields in from the documents it was given, for each claim record it returns.",
        "Declarar los campos de citación como propiedades obligatorias del *schema*, de modo que la API acepte la solicitud y rellene esos campos a partir de los documentos que recibió, para cada registro de afirmación que devuelva.")],
      ["a"],
      ("The citations documentation says citations cannot be combined with structured outputs: enabling citations on a document or search result and also setting an output format returns a 400 error, because citations interleave with text output. It also documents how to get structured data with citations: ask for one \"field: value\" line per field, cite each line, and parse the lines in code. Docs-backed material beyond the guide.",
       "La documentación de las citaciones dice que no pueden combinarse con *structured outputs*: activar citaciones en un documento o resultado de búsqueda y fijar además un formato de salida devuelve un error 400, porque las citaciones se intercalan con el texto de salida. También documenta cómo obtener datos estructurados con citaciones: pedir una línea «campo: valor» por campo, citar cada línea y analizar las líneas en código. Es material respaldado por la documentación y ajeno a la guía."),
      {"b": ("The documentation describes no such combination; it says the API returns a 400 error when both are set, so there is no request in which the schema and the citations coexist.", "La documentación no describe tal combinación; dice que la API devuelve un error 400 cuando se fijan ambas, así que no existe una solicitud en que el *schema* y las citaciones convivan."),
       "c": ("The API does not silently drop the schema: the documented behaviour is an error response, which is safer than quiet degradation but must be handled by the design.", "La API no descarta el *schema* en silencio: el comportamiento documentado es una respuesta de error, que es más seguro que una degradación silenciosa pero debe resolverse en el diseño."),
       "d": ("The documentation does not describe citation fields that a schema can request and the API fills in; it describes a rejection when both features are enabled.", "La documentación no describe campos de citación que un *schema* pueda pedir y la API rellene; describe un rechazo cuando ambas funciones están activadas.")},
      [GUIDE, DOCS], basis="docs"),

    q(342, "sc-3", "intermediate", ["k2", "s1"],
      ("A pipeline's digest step receives claim records from three subagents, each with URL, document and excerpt. To save space it groups the records by topic and writes one line per topic with a combined figure and the note \"3 sources\". The final report must show which document each figure comes from, and it cannot. Which change addresses the cause?",
       "El paso de resumen de un *pipeline* recibe registros de afirmaciones de tres subagentes, cada uno con URL, documento y extracto. Para ahorrar espacio los agrupa por tema y escribe una línea por tema con una cifra combinada y la nota «3 fuentes». El informe final debe mostrar de qué documento sale cada cifra y no puede. ¿Qué cambio ataca la causa?"),
      [("a", "Have the digest keep one entry per claim inside each topic group, with its own URL, document and excerpt, and shorten only the wording.",
        "Hacer que el resumen conserve una entrada por afirmación dentro de cada grupo de tema, con su propia URL, documento y extracto, y acorte solo la redacción."),
       ("b", "Have the digest write the names of the three subagents beside each topic line, so that a reader can ask them where each figure came from.",
        "Hacer que el resumen escriba los nombres de los tres subagentes junto a cada línea de tema, para que un lector pueda preguntarles de dónde salió cada cifra."),
       ("c", "Have the synthesis agent re-read the pages for each topic and attach the best-matching document to each combined figure it reports.",
        "Hacer que el agente de síntesis relea las páginas de cada tema y adjunte el documento que mejor encaje a cada cifra combinada que informe."),
       ("d", "Raise the digest's length limit so that each topic line can hold the combined figure and a longer sentence describing where it comes from.",
        "Subir el límite de longitud del resumen para que cada línea de tema pueda contener la cifra combinada y una frase más larga que describa de dónde sale.")],
      ["a"],
      ("The records were kept, but the grouping collapsed them: a combined figure and a count of sources no longer say which document each claim came from. Provenance has to survive grouping as one entry per claim, each with its own document, so that a later step can still cite it.",
       "Los registros se conservaron, pero la agrupación los colapsó: una cifra combinada y un recuento de fuentes ya no dicen de qué documento salió cada afirmación. La procedencia tiene que sobrevivir a la agrupación como una entrada por afirmación, cada una con su propio documento, para que un paso posterior aún pueda citarla."),
      {"b": ("Subagent names say who read the pages, not which document each figure came from, and sending a reader to ask three agents is not a record.", "Los nombres de los subagentes dicen quién leyó las páginas, no de qué documento salió cada cifra, y mandar a un lector a preguntar a tres agentes no es un registro."),
       "c": ("A search after the fact finds a document that fits a figure, not the one it came from, so it produces attributions that look right and may be wrong.", "Una búsqueda a posteriori halla un documento que encaja con una cifra, no el de donde salió, así que produce atribuciones que parecen correctas y pueden ser falsas."),
       "d": ("A longer sentence is still prose: it can still be rewritten or trimmed in the next step, and it does not tie each figure to its own document.", "Una frase más larga sigue siendo prosa: puede reescribirse o recortarse en el paso siguiente, y no ata cada cifra a su propio documento.")},
      [GUIDE]),

    q(343, "sc-3", "advanced", ["k3", "k4", "s4"],
      ("A subagent returns four records on the same metric, each with source, method and period. Agency, 2022: 8.0. Trade body, 2022: 9.5. Agency, 2024: 9.9. Trade body, 2024: 9.6. Each body measured the same way in both years. The team treats values within 5 % of each other as the same figure. Which statement do the records support?",
       "Un subagente devuelve cuatro registros sobre la misma métrica, cada uno con fuente, método y periodo. Agencia, 2022: 8,0. Gremio, 2022: 9,5. Agencia, 2024: 9,9. Gremio, 2024: 9,6. Cada entidad midió igual en ambos años. El equipo trata como la misma cifra los valores que difieren menos de un 5 %. ¿Qué afirmación respaldan los registros?"),
      [("a", "The sources differ for 2022, agree for 2024, and disagree about the change: the agency's series rises 1.9, the trade body's 0.1.",
        "Las fuentes difieren en 2022, coinciden en 2024 y discrepan sobre el cambio: la serie de la agencia sube 1,9 y la del gremio 0,1."),
       ("b", "The sources contradict each other in both years, so all four figures should be annotated as contested in the final report.",
        "Las fuentes se contradicen en ambos años, así que las cuatro cifras deben anotarse como discutidas en el informe final."),
       ("c", "The sources agree on both the level and the trend, because their 2024 figures are within 5 % of each other and so match.",
        "Las fuentes coinciden tanto en el nivel como en la tendencia, porque sus cifras de 2024 difieren menos de un 5 % y por tanto coinciden."),
       ("d", "The disagreement has been resolved, since the two bodies converge by 2024, so the report can give a single 2024 value and leave the earlier years out.",
        "La discrepancia está resuelta, ya que las dos entidades convergen en 2024, así que el informe puede dar un único valor de 2024 y omitir los años anteriores.")],
      ["a"],
      ("Within each year, compare only values for that year: 8.0 against 9.5 differ by about 16 %, so 2022 is contested; 9.9 against 9.6 differ by about 3 %, so 2024 agrees. Because each body is internally consistent, the change within each series is meaningful, and the two changes differ, so the sources do not agree on growth.",
       "Dentro de cada año se comparan solo los valores de ese año: 8,0 frente a 9,5 difieren cerca de un 16 %, así que 2022 es discutido; 9,9 frente a 9,6 difieren cerca de un 3 %, así que 2024 coincide. Como cada entidad es coherente consigo misma, el cambio dentro de cada serie es significativo, y los dos cambios difieren, así que las fuentes no coinciden en el crecimiento."),
      {"b": ("In 2024 the two values are within the stated tolerance, so by the team's own rule they are one figure; annotating them as contested would invent a disagreement.", "En 2024 los dos valores están dentro de la tolerancia indicada, así que por la regla del propio equipo son una misma cifra; anotarlos como discutidos inventaría una discrepancia."),
       "c": ("Agreement on the 2024 level says nothing about the change since 2022: the agency's series moved 1.9 and the trade body's 0.1, so the trends differ.", "Coincidir en el nivel de 2024 no dice nada del cambio desde 2022: la serie de la agencia se movió 1,9 y la del gremio 0,1, así que las tendencias difieren."),
       "d": ("Convergence in 2024 does not undo the 2022 disagreement or the different changes: the later agreement is one more observation, and dropping the earlier years hides the diverging trends.", "Converger en 2024 no deshace la discrepancia de 2022 ni los cambios distintos: el acuerdo posterior es una observación más, y omitir los años anteriores oculta las tendencias divergentes.")},
      [GUIDE]),

]


# Stable option IDs follow the final order; the correct option is moved so keys do not cluster on "a".
_KEY_POSITION = {332: 1, 333: 3, 334: 0, 335: 2, 336: 3, 337: 0, 338: 2, 339: 1, 340: 0, 341: 3, 342: 1, 343: 2}


def _arrange(question: dict) -> dict:
    n = int(question["question_id"][2:])
    old = question["options"]
    key = question["correct_option_ids"][0]
    keyed = [o for o in old if o["id"] == key][0]
    rest = [o for o in old if o["id"] != key]
    order = rest[:_KEY_POSITION[n]] + [keyed] + rest[_KEY_POSITION[n]:]
    ids = "abcd"
    remap = {o["id"]: ids[i] for i, o in enumerate(order)}
    question["options"] = [{**o, "id": remap[o["id"]]} for o in order]
    question["correct_option_ids"] = [remap[key]]
    question["distractor_explanations"] = {remap[k]: v for k, v in question["distractor_explanations"].items()}
    return question


QUESTIONS = [_arrange(x) for x in QUESTIONS]


if __name__ == "__main__":
    n = merge_into_bank(QUESTIONS, SCOPE)
    print(f"wrote {n} questions")
