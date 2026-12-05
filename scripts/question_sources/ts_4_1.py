"""Authoring source for the original TS 4.1 practice questions (EN/ES).

    python3 scripts/question_sources/ts_4_1.py
Reuses the review-preserving merge from ts_1_1.py (same content_hash and metadata rules).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ts_1_1 import merge_into_bank  # noqa: E402

GUIDE = {"source": "guide", "ref": "CCAR-F Exam Guide v1.1, TS 4.1", "pages": "16"}
SCOPE: dict = {
    "q-0210": ("complementary", "The unit's judgement that a one-off exploratory audit should use a wide prompt, because recall matters more than precision there, is an original explanation beyond the guide, which teaches explicit criteria for review precision."),
}


_EN_TERMS = __import__("re").compile(r"(?<![*\w`-])(diffs?|commits?|prompts?|pipelines?|pull requests?|recall|alert fatigue|shadow)(?![*\w`-])")


def it(text: str) -> str:
    """Spanish prose keeps these English technical terms in italics."""
    return _EN_TERMS.sub(lambda m: f"*{m.group(1)}*", text)


def q(n, scenario, difficulty, ks, stem, options, correct, explanation, distractors, refs, basis="guide"):
    return {
        "question_id": f"q-{n:04d}", "certification_id": "ccar-f", "scenario_id": scenario, "domain_id": "d4",
        "task_statement_ids": ["ts-4.1"], "ks_ids": ks, "difficulty": difficulty,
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
    q(200, "sc-5", "basic", ["k1"],
      ("A pull request review job uses the prompt \"Check the docstrings are fine.\" Each run posts many remarks about the tone and wording of docstrings, while the team only cares about parameter lists that no longer match their functions. Which rewrite of the instruction is most likely to cut those remarks without hiding that problem?",
       "Un trabajo de revisión de *pull requests* usa el *prompt* «Comprueba que los *docstrings* estén bien». Cada ejecución publica muchas observaciones sobre el tono y la redacción, cuando al equipo solo le importan las listas de parámetros que ya no coinciden con sus funciones. ¿Qué reescritura de la instrucción tiene más probabilidades de reducir esas observaciones sin ocultar ese problema?"),
      [("a", "Check very carefully that every docstring is fine, and reason through each one before you answer.",
        "Comprueba con mucho cuidado que cada *docstring* esté bien y razona sobre cada uno antes de responder."),
       ("b", "Flag a docstring only if it names a parameter the function lacks or omits one it has.",
        "Señala un *docstring* solo si nombra un parámetro que la función no tiene u omite uno que sí tiene."),
       ("c", "Check that docstrings are fine, complete and clearly written, and note each place that falls short.",
        "Comprueba que los *docstrings* estén bien, completos y claros, y anota cada lugar en que no lo estén."),
       ("d", "Check that the docstrings are fine, and mention one only if you are very sure something is wrong.",
        "Comprueba que los *docstrings* estén bien y menciona uno solo si estás muy seguro de que algo está mal.")],
      ["b"],
      ("The instruction names a condition that can be checked by setting the docstring beside the function's parameters. A reviewer that applies it has no reason to remark on tone, and a real mismatch still qualifies.",
       "La instrucción nombra una condición que se puede comprobar contrastando el *docstring* con los parámetros de la función. Un revisor que la aplica no tiene motivo para observar el tono, y una discrepancia real sigue cumpliéndola."),
      {"a": ("More care and reasoning do not define \"fine\". The reviewer still decides for itself whether tone counts, so the same remarks can come back.",
             "Más cuidado y razonamiento no definen qué es estar «bien». El revisor sigue decidiendo si el tono cuenta, así que las mismas observaciones pueden volver."),
       "c": ("Adding completeness and clarity widens what can be remarked on, so it would increase the wording remarks that were the problem.",
             "Agregar completitud y claridad amplía lo que se puede observar, así que aumentaría las observaciones de redacción que eran el problema."),
       "d": ("A confidence condition is not a category. The reviewer can be very sure that a sentence is awkward, so such remarks still appear.",
             "Una condición de confianza no es una categoría. El revisor puede estar muy seguro de que una frase es torpe, así que esas observaciones siguen apareciendo.")},
      [GUIDE]),

    q(201, "sc-5", "basic", ["k2"],
      ("A team tells its automated reviewer to \"only report findings you are highly confident about\". Most of the remarks that annoy developers survive. Why does this instruction fail to fix a category that is mostly false positives?",
       "Un equipo le dice a su revisor automático que «informe solo hallazgos de los que estés muy seguro». La mayoría de las observaciones que molestan a los desarrolladores sobreviven. ¿Por qué esta instrucción no arregla una categoría compuesta sobre todo por falsos positivos?"),
      [("a", "The threshold removes wanted and unwanted findings in equal proportion, so the share of correct findings stays the same by arithmetic.",
        "El umbral elimina hallazgos deseados y no deseados exactamente en la misma proporción, así que la proporción de hallazgos correctos queda igual por pura aritmética."),
       ("b", "Confidence shows how sure the reviewer is of what it observed, not whether that kind of finding is wanted, so confident unwanted findings stay.",
        "La confianza muestra qué tan seguro está el revisor de lo observado, no si ese tipo de hallazgo se desea, así que los no deseados pero seguros se quedan."),
       ("c", "A reviewer states confidence in words, which a program cannot compare with a number, so a threshold cannot be applied to its output.",
        "Un revisor expresa la confianza con palabras, que un programa no puede comparar con un número, así que no se puede aplicar ningún umbral a su salida."),
       ("d", "Precision can only be raised by adding another review pass, so no change to the instruction can improve it.",
        "La precisión solo puede mejorarse agregando otra pasada de revisión, así que ningún cambio en la instrucción puede mejorarla.")],
      ["b"],
      ("Confidence is about the observation (\"this wording is imprecise\"), and the unwanted category is defined by the kind of observation. A reviewer can be certain of something nobody wants to read, so a threshold cannot separate that category from the wanted ones.",
       "La confianza se refiere a la observación («esta redacción es imprecisa»), y la categoría no deseada se define por el tipo de observación. Un revisor puede estar seguro de algo que nadie quiere leer, así que un umbral no puede separar esa categoría de las deseadas."),
      {"a": ("Nothing forces the removal to be proportional. What a threshold removes depends on how confidence relates to each category, and here it spares the unwanted kind; the cause is the category, not arithmetic.",
             "Nada obliga a que la eliminación sea proporcional. Lo que quita un umbral depende de cómo se relaciona la confianza con cada categoría, y aquí respeta el tipo no deseado; la causa es la categoría, no la aritmética."),
       "c": ("A confidence value can be requested as a number in a structured field, so a program can compare it. The instruction fails for a conceptual reason, not a technical one.",
             "Un valor de confianza se puede pedir como número en un campo estructurado, así que un programa puede compararlo. La instrucción falla por una razón conceptual, no técnica."),
       "d": ("An instruction can raise precision when it names the categories to report and to skip. The claim that only an extra pass helps ignores that lever.",
             "Una instrucción puede elevar la precisión cuando nombra las categorías que se informan y las que se omiten. Decir que solo ayuda una pasada adicional ignora esa palanca.")},
      [GUIDE]),

    q(202, "sc-5", "basic", ["k3"],
      ("A review bot's security findings are right nearly every time, yet developers dismiss a growing share of them. The same bot's remarks on naming are mostly wrong. Which explanation fits the guide's account of false positives?",
       "Los hallazgos de seguridad de un bot de revisión casi siempre son correctos, pero los desarrolladores descartan una proporción creciente. Las observaciones del mismo bot sobre nombres son en su mayoría erróneas. ¿Qué explicación encaja con lo que dice la guía sobre los falsos positivos?"),
      [("a", "Developers judge the bot as a whole, so the false positives in naming lower the weight they give to the accurate security findings.",
        "Los desarrolladores juzgan al bot en conjunto, así que los falsos positivos en nombres reducen el peso que dan a los hallazgos de seguridad que sí son precisos."),
       ("b", "Developers trust any tool less as it gets older, so the dismissal rate of security findings would have grown even without the naming remarks.",
        "Los desarrolladores confían menos en cualquier herramienta a medida que envejece, así que la tasa de descarte de los hallazgos de seguridad habría crecido incluso sin las observaciones de nombres."),
       ("c", "A precision of 95 % is too low for developers to rely on in any category, so they need security findings to be right every time.",
        "Una precisión del 95 % es demasiado baja para que los desarrolladores confíen en cualquier categoría, así que necesitan que los hallazgos de seguridad acierten siempre."),
       ("d", "Security findings are posted too rarely for developers to learn that the category is reliable, which has nothing to do with naming.",
        "Los hallazgos de seguridad se publican con demasiada poca frecuencia para que los desarrolladores aprendan que la categoría es fiable, lo cual nada tiene que ver con los nombres.")],
      ["a"],
      ("Developers form one opinion of the reviewer from the comments they meet. A category full of wrong remarks teaches them to skim, and the skimming applies to the accurate categories as well, which is the guide's point about confidence in accurate categories.",
       "Los desarrolladores se forman una sola opinión del revisor a partir de los comentarios que encuentran. Una categoría llena de observaciones erróneas les enseña a leer por encima, y esa lectura rápida se aplica también a las categorías precisas, que es lo que dice la guía sobre la credibilidad del revisor ante las categorías precisas."),
      {"b": ("Nothing in the account points to age, and the scenario names a specific noisy category. The explanation that fits the facts is the neighbouring category, not an unrelated decay.",
             "Nada en el relato apunta a la antigüedad, y el escenario nombra una categoría ruidosa concreta. La explicación que encaja con los hechos es la categoría vecina, no un deterioro sin relación."),
       "c": ("The scenario says the findings are right nearly every time, and the dismissals grew while precision stayed. A demand for perfection would have shown from the start, not after the naming remarks.",
             "El escenario dice que los hallazgos casi siempre son correctos, y los descartes crecieron mientras la precisión se mantenía. Una exigencia de perfección se habría notado desde el principio, no después de las observaciones de nombres."),
       "d": ("Frequency is not what the scenario describes. The findings are accurate and the dismissals grew, which points to what surrounds them, not to how seldom they appear.",
             "La frecuencia no es lo que describe el escenario. Los hallazgos son precisos y los descartes crecieron, lo que apunta a lo que los rodea, no a lo poco que aparecen.")},
      [GUIDE]),

    q(203, "sc-5", "basic", ["s1"],
      ("A team wants its CI reviewer to stop reporting matters of formatting, naming and the habits of a single file, and to keep reporting bugs and security problems. Which instruction does this without relying on confidence?",
       "Un equipo quiere que su revisor de CI deje de informar cuestiones de formato, nombres y costumbres de un solo archivo, y que siga informando errores y problemas de seguridad. ¿Qué instrucción lo logra sin apoyarse en la confianza?"),
      [("a", "Report any issue you notice, rate your confidence in each, and keep the more confident half of the list.",
        "Informa cualquier problema que notes, califica tu confianza en cada uno y conserva la mitad más segura de la lista."),
       ("b", "Report only the three most important issues in each file, ranked by how much they matter.",
        "Informa solo los tres problemas más importantes de cada archivo, ordenados según cuánto importan."),
       ("c", "Report defects that change behaviour or expose data; skip formatting, naming and one-file habits.",
        "Informa defectos que cambien el comportamiento o expongan datos; omite formato, nombres y costumbres de un solo archivo."),
       ("d", "Report everything you find, tag each finding with a category, and let developers filter out whatever they do not need.",
        "Informa todo lo que encuentres, etiqueta cada hallazgo con una categoría y deja que los desarrolladores filtren lo que no necesiten.")],
      ["c"],
      ("The instruction lists the categories to report and the categories to skip, so the reviewer does not have to guess where the line is. It states the team's policy directly, which is what a confidence score cannot do.",
       "La instrucción enumera las categorías que se informan y las que se omiten, así que el revisor no tiene que adivinar dónde está el límite. Expresa directamente la política del equipo, algo que una puntuación de confianza no puede hacer."),
      {"a": ("This is a confidence filter dressed as a ranking. The half it keeps is chosen by how sure the reviewer is, which does not separate bugs from formatting.",
             "Esto es un filtro de confianza disfrazado de clasificación. La mitad que conserva se elige por lo seguro que está el revisor, lo cual no separa los errores del formato."),
       "b": ("A cap on the count limits volume and does not name a category. If formatting issues rank high for a file, they still fill the three slots.",
             "Un tope de cantidad limita el volumen y no nombra una categoría. Si los problemas de formato se clasifican alto en un archivo, igualmente llenan los tres lugares."),
       "d": ("Tags only help readers sort the noise after it is posted. The cost of filtering falls on developers, and the remarks still lower trust in the findings that matter.",
             "Las etiquetas solo ayudan a ordenar el ruido una vez publicado. El costo de filtrar recae en los desarrolladores, y las observaciones siguen reduciendo la credibilidad del revisor ante los hallazgos que importan.")},
      [GUIDE]),

    q(204, "sc-5", "basic", ["s2"],
      ("A CI reviewer's remarks about test conventions are wrong about 70 % of the time, and developers have started to dismiss all of its comments. The team will improve that category's prompt over the next two weeks. What should it do in the meantime?",
       "Las observaciones de un revisor de CI sobre convenciones de pruebas son erróneas cerca del 70 % de las veces, y los desarrolladores han empezado a descartar todos sus comentarios. El equipo mejorará el *prompt* de esa categoría durante las próximas dos semanas. ¿Qué debe hacer mientras tanto?"),
      [("a", "Lower the severity label on every category so that comments look less important to readers.",
        "Bajar la etiqueta de severidad de todas las categorías para que los comentarios parezcan menos importantes a quien los lee."),
       ("b", "Tell developers to ignore the comments about test conventions until the prompt is improved.",
        "Decir a los desarrolladores que ignoren los comentarios sobre convenciones de pruebas hasta que se mejore el *prompt*."),
       ("c", "Add a confidence threshold to every category, so that only the more certain remarks are posted.",
        "Agregar un umbral de confianza a todas las categorías, para que solo se publiquen las observaciones más seguras."),
       ("d", "Stop posting the test-convention category for now, and keep the other categories running as before.",
        "Dejar de publicar de momento la categoría de convenciones de pruebas y mantener en marcha las demás categorías.")],
      ["d"],
      ("Temporarily disabling the category with many false positives removes the source of the lost trust while its prompt is improved, and the accurate categories keep working and can regain developers' confidence.",
       "Desactivar de forma temporal la categoría con muchos falsos positivos elimina la fuente de la credibilidad perdida mientras se mejora su *prompt*, y las categorías precisas siguen funcionando y pueden recuperar la credibilidad ante los desarrolladores."),
      {"a": ("Severity labels describe how bad a finding is, not whether it is right. A wrong comment with a low label is still a wrong comment and still costs a reader's time.",
             "Las etiquetas de severidad describen cuán grave es un hallazgo, no si es correcto. Un comentario erróneo con una etiqueta baja sigue siendo erróneo y sigue costando tiempo al lector."),
       "b": ("Asking people to ignore part of the output keeps the noise in front of them, and it teaches them to ignore the bot in general. The comments should not be posted at all.",
             "Pedir a las personas que ignoren parte de la salida mantiene el ruido ante ellas y les enseña a ignorar al bot en general. Los comentarios no deberían publicarse."),
       "c": ("A confidence threshold on every category is a general caution. It does not address the one noisy category and it can drop accurate findings from the others.",
             "Un umbral de confianza en cada categoría es una cautela general. No resuelve la categoría ruidosa y puede eliminar hallazgos precisos de las otras.")},
      [GUIDE]),

    q(205, "sc-5", "basic", ["s3"],
      ("A reviewer classifies the same unvalidated-input finding as high on one run and as medium on the next. The severity levels are defined only by short descriptions such as \"high: serious\". Which change most directly improves the consistency of the classification?",
       "Un revisor clasifica el mismo hallazgo de entrada sin validar como alto en una ejecución y como medio en la siguiente. Los niveles de severidad solo se definen con descripciones breves como «alto: grave». ¿Qué cambio mejora más directamente la consistencia de la clasificación?"),
      [("a", "Rename the levels from high, medium and low to 1, 2 and 3 so that the labels are less ambiguous.",
        "Cambiar el nombre de los niveles de alto, medio y bajo a 1, 2 y 3 para que las etiquetas sean menos ambiguas."),
       ("b", "Classify each finding twice in the same run and keep the higher of the two levels.",
        "Clasificar cada hallazgo dos veces en la misma ejecución y quedarse con el más alto de los dos niveles."),
       ("c", "Add a concrete code example for each severity level, with a note on what makes it that level.",
        "Agregar un ejemplo de código concreto para cada nivel de severidad, con una nota sobre qué lo hace de ese nivel."),
       ("d", "Replace each short description with a longer one about how urgent a fix of that level is.",
        "Reemplazar cada descripción breve por otra más larga sobre qué tan urgente es corregir un hallazgo de ese nivel.")],
      ["c"],
      ("A concrete example gives the reviewer a shared anchor: a finding is placed with the example it most resembles. That narrows the line between levels that adjectives leave to each run.",
       "Un ejemplo concreto da al revisor un ancla compartida: un hallazgo se coloca junto al ejemplo al que más se parece. Eso estrecha la línea entre niveles que los adjetivos dejan a cada ejecución."),
      {"a": ("Numbers still have no definition. The reviewer must decide what makes a finding a 2 rather than a 3, which is the same uncertainty under a different label.",
             "Los números siguen sin definición. El revisor debe decidir qué hace que un hallazgo sea un 2 y no un 3, que es la misma incertidumbre con otra etiqueta."),
       "b": ("Keeping the higher of two answers makes the results drift upwards. It does not make the two answers agree, and it raises the share of findings labelled high.",
             "Quedarse con la más alta de dos respuestas hace que los resultados suban. No hace que las dos respuestas coincidan, y aumenta la proporción de hallazgos etiquetados como altos."),
       "d": ("A longer description of urgency is still an adjective. Where the line between \"serious\" and \"very serious\" falls is left to each run, so the inconsistency remains.",
             "Una descripción más larga de la urgencia sigue siendo un adjetivo. Dónde cae la línea entre «grave» y «muy grave» queda en manos de cada ejecución, así que la inconsistencia permanece.")},
      [GUIDE]),

    q(206, "sc-5", "intermediate", ["k1", "s1"],
      ("A team's pull request reviewer currently has the prompt \"Review the change for quality issues.\" Developers complain about remarks on variable names and on comment phrasing, while a missing authorisation check slipped through last month. The team wants fewer remarks and no loss of serious findings. Which revised prompt best fits?",
       "El revisor de *pull requests* de un equipo tiene hoy el *prompt* «Revisa el cambio en busca de problemas de calidad». Los desarrolladores se quejan de observaciones sobre nombres de variables y redacción de comentarios, mientras que el mes pasado se escapó la falta de una comprobación de autorización. El equipo quiere menos observaciones sin perder hallazgos graves. ¿Qué *prompt* revisado encaja mejor?"),
      [("a", "Report any issue in comments, code or style that might be a problem, and tag each one with a category so that developers can filter the remarks they see.",
        "Informa cualquier problema en comentarios, código o estilo que pueda ser un problema y etiqueta cada uno con una categoría para que los desarrolladores puedan filtrar las observaciones."),
       ("b", "Report only what you are certain is a problem, and be conservative about anything that might be a matter of taste or of personal preference.",
        "Informa solo lo que estés seguro de que es un problema y sé conservador con todo lo que pueda ser cuestión de gusto."),
       ("c", "Report contradictions between comments and code, bugs, and security gaps such as a missing permission check; leave cosmetic matters out.",
        "Informa contradicciones entre comentarios y código, errores y fallos de seguridad como la falta de una comprobación de permisos; deja fuera lo cosmético."),
       ("d", "Report quality issues in order of importance, stopping at the first five, so that the most serious ones are always read before the others.",
        "Informa los problemas de calidad por orden de importancia, deteniéndote en los cinco primeros, para que los más graves se lean siempre antes que los demás.")],
      ["c"],
      ("It lists what to report, each with a checkable condition, and what to skip, naming exactly the noise developers complained about, while naming the kind of defect that slipped through. That gives fewer remarks without removing the serious category.",
       "Enumera qué informar, cada cosa con una condición comprobable, y qué omitir, nombrando justo el ruido del que se quejaron los desarrolladores, y nombra el tipo de defecto que se escapó. Eso da menos observaciones sin eliminar la categoría grave."),
      {"a": ("Categories as tags do not change what is posted. Developers would still receive every remark and would have to filter the noise themselves.",
             "Las categorías como etiquetas no cambian lo que se publica. Los desarrolladores seguirían recibiendo todas las observaciones y tendrían que filtrar ellos el ruido."),
       "b": ("This relies on certainty and a notion of \"taste\" that the reviewer must judge alone. A missing authorisation check the reviewer is less sure about would be lost, and confident remarks on naming would stay.",
             "Esto se apoya en la certeza y en una noción de «gusto» que el revisor debe juzgar solo. Se perdería una falta de autorización de la que el revisor esté menos seguro, y las observaciones seguras sobre nombres se quedarían."),
       "d": ("A cap and a ranking limit the count and leave \"importance\" undefined. Remarks on names can still rank into the five, and a serious defect can rank sixth.",
             "Un tope y una clasificación limitan la cantidad y dejan «importancia» sin definir. Las observaciones sobre nombres pueden entrar en los cinco, y un defecto grave puede quedar en el sexto lugar.")},
      [GUIDE]),

    q(207, "sc-5", "intermediate", ["k2"],
      ("A reviewer reports 50 findings, of which 20 are real. After the prompt gains \"only report high-confidence findings\", it reports 35 findings, of which 15 are real. What is the right reading of this result?",
       "Un revisor informa 50 hallazgos, de los cuales 20 son reales. Después de que el *prompt* incorpora «informa solo hallazgos de alta confianza», informa 35 hallazgos, de los cuales 15 son reales. ¿Cuál es la lectura correcta de este resultado?"),
      [("a", "The instruction worked, because false positives fell from 30 to 20, so the threshold should be raised until no false positives remain.",
        "La instrucción funcionó, porque los falsos positivos bajaron de 30 a 20, así que el umbral debe subirse hasta que ya no quede ningún falso positivo."),
       ("b", "The result is inconclusive, because precision cannot be judged reliably on fewer than a hundred findings, so the team should wait for more runs.",
        "El resultado no es concluyente, porque la precisión no puede juzgarse con fiabilidad con menos de cien hallazgos, así que el equipo debe esperar a tener más ejecuciones."),
       ("c", "The reviewer ignored the instruction, and running the same prompt again until the volume falls further will fix the problem.",
        "El revisor ignoró la instrucción, y volver a ejecutar el mismo *prompt* una y otra vez hasta que el volumen baje más resolverá el problema."),
       ("d", "Volume fell by 30 % and precision barely moved (0.40 to 0.43) while five real findings were lost, so a categorical criterion is needed.",
        "El volumen bajó un 30 % y la precisión casi no se movió (0,40 a 0,43) mientras se perdieron cinco hallazgos reales, así que hace falta un criterio categórico.")],
      ["d"],
      ("Precision went from 20/50 = 0.40 to 15/35 = 0.43, a negligible change, and five of the twenty real findings disappeared, so recall fell by a quarter. The general caution cut volume and cost real findings; naming the noisy category is the guide's remedy.",
       "La precisión pasó de 20/50 = 0,40 a 15/35 = 0,43, un cambio despreciable, y cinco de los veinte hallazgos reales desaparecieron, así que el *recall* bajó una cuarta parte. La cautela general recortó el volumen y costó hallazgos reales; nombrar la categoría ruidosa es el remedio que da la guía."),
      {"a": ("Fewer false positives were bought with real findings: raising the threshold further would shrink recall towards zero. A lower false-positive count alone is not an improvement.",
             "Se compraron menos falsos positivos con hallazgos reales: subir más el umbral reduciría el *recall* hacia cero. Un menor número de falsos positivos por sí solo no es una mejora."),
       "b": ("The two precision figures are enough to see that the change is small, and the five lost real findings are visible without any large sample. Waiting for a hundred findings does not alter the reading.",
             "Las dos cifras de precisión bastan para ver que el cambio es pequeño, y los cinco hallazgos reales perdidos se ven sin necesidad de una muestra grande. Esperar a cien hallazgos no cambia la lectura."),
       "c": ("The volume did fall, so the instruction had an effect. The problem is what it removed, not that it was ignored, and repeating it would remove more of the same.",
             "El volumen sí bajó, así que la instrucción tuvo efecto. El problema es lo que eliminó, no que se ignorara, y repetirla eliminaría más de lo mismo.")},
      [GUIDE]),

    q(208, "sc-5", "intermediate", ["k3", "s2"],
      ("A CI reviewer posts security findings with a precision near 0.90 and test-convention remarks with a precision near 0.30. Developers now dismiss 60 % of the security findings too. Which plan fits the guide?",
       "Un revisor de CI publica hallazgos de seguridad con una precisión cercana a 0,90 y observaciones de convenciones de pruebas con una precisión cercana a 0,30. Ahora los desarrolladores descartan también el 60 % de los hallazgos de seguridad. ¿Qué plan encaja con la guía?"),
      [("a", "Pause the security category, since it is the one being dismissed, until developers trust the bot again, and keep the other categories running.",
        "Pausar la categoría de seguridad hasta que los desarrolladores vuelvan a confiar en el bot y mantener en marcha las observaciones de convenciones de pruebas."),
       ("b", "Tell the reviewer to be conservative in every category, so that the weaker test-convention remarks gradually fade out.",
        "Decirle al revisor que sea conservador en todas las categorías, para que las observaciones más débiles de convenciones de pruebas se apaguen."),
       ("c", "Remove the test-convention category for good, since a category with such low precision cannot be improved by a better prompt.",
        "Eliminar para siempre la categoría de convenciones de pruebas, ya que una categoría con poca precisión no puede mejorarse."),
       ("d", "Stop posting the test-convention category while its prompt is improved, and return it once it meets a stated precision bar.",
        "Dejar de publicar la categoría de convenciones de pruebas mientras se mejora su *prompt* y devolverla cuando cumpla una barra de precisión declarada.")],
      ["d"],
      ("The noisy category is the cause of the lost trust, so it is the one to pause, with the exit condition that its improved prompt reaches a precision bar. The accurate security category keeps its findings in front of developers while trust recovers.",
       "La categoría ruidosa es la causa de la credibilidad perdida, así que es la que se pausa, con la condición de salida de que su *prompt* mejorado alcance un umbral mínimo de precisión. La categoría de seguridad, que es precisa, mantiene sus hallazgos ante los desarrolladores mientras la credibilidad se recupera."),
      {"a": ("This pauses the wrong category. The security findings are the accurate ones, and removing them loses real findings without removing the noise that caused the distrust.",
             "Esto pausa la categoría equivocada. Los hallazgos de seguridad son los precisos, y quitarlos pierde hallazgos reales sin quitar el ruido que causó la desconfianza."),
       "b": ("A general caution applies to every category and does not separate the noisy one. It can drop the less certain security findings while the confident wrong remarks stay.",
             "Una cautela general se aplica a todas las categorías y no separa la ruidosa. Puede eliminar los hallazgos de seguridad menos seguros mientras las observaciones erróneas pero seguras se quedan."),
       "c": ("Low precision under one prompt does not mean the category cannot be improved. A sharper criterion often lifts it, and the category may catch defects the team wants.",
             "Una precisión baja con un *prompt* no significa que la categoría no pueda mejorarse. Un criterio más afinado suele elevarla, y la categoría puede detectar defectos que el equipo quiere.")},
      [GUIDE]),

    q(209, "sc-5", "intermediate", ["s3"],
      ("A team's severity rubric reads \"critical: major damage; high: serious; medium: moderate; low: minor\", and two reviewer runs disagree on 40 % of findings. The team adds one concrete code example per level, and disagreement falls to 15 %, but a few borderline findings still change level between runs. What is the best reading?",
       "La rúbrica de severidad de un equipo dice «crítico: daño mayor; alto: grave; medio: moderado; bajo: menor», y dos ejecuciones del revisor discrepan en el 40 % de los hallazgos. El equipo agrega un ejemplo de código concreto por nivel, y la discrepancia baja al 15 %, pero algunos hallazgos límite siguen cambiando de nivel entre ejecuciones. ¿Cuál es la mejor lectura?"),
      [("a", "The examples failed, because any remaining disagreement means the reviewer ignores them, so the team should go back to the adjectives.",
        "Los ejemplos fallaron, porque cualquier discrepancia restante significa que el revisor los ignora, así que el equipo debería volver a los adjetivos."),
       ("b", "The team should add more severity levels, so that every finding sits closer to an example.",
        "El equipo debería agregar más niveles de severidad, para que cada hallazgo quede más cerca de un ejemplo."),
       ("c", "Examples gave shared anchors and the remaining flips are borderline findings, so choose examples near the lines and keep measuring.",
        "Los ejemplos dieron anclas compartidas y los cambios restantes son hallazgos límite, así que conviene elegir ejemplos cerca de las líneas y seguir midiendo."),
       ("d", "Any flip is a defect of the reviewer, so the team should report it and wait for perfect consistency.",
        "Cualquier cambio es un defecto del revisor, así que el equipo debería informarlo y esperar una consistencia perfecta.")],
      ["c"],
      ("Going from 40 % to 15 % disagreement shows the anchors work, and the rest is expected where a finding sits between two levels. Examples chosen near the boundaries cover exactly those cases, and measuring agreement shows whether they help.",
       "Pasar del 40 % al 15 % de discrepancia muestra que las anclas funcionan, y el resto es esperable donde un hallazgo queda entre dos niveles. Los ejemplos elegidos cerca de los límites cubren justo esos casos, y medir la concordancia muestra si ayudan."),
      {"a": ("Disagreement fell sharply, which is evidence the examples are used. Residual disagreement on borderline findings is not evidence that they are ignored.",
             "La discrepancia bajó de forma marcada, lo que prueba que los ejemplos se usan. La discrepancia restante en hallazgos límite no prueba que se ignoren."),
       "b": ("More levels add more boundaries, and every boundary has borderline findings. It would create more places to flip, not fewer.",
             "Más niveles agregan más límites, y cada límite tiene hallazgos límite. Crearía más lugares donde cambiar, no menos."),
       "d": ("A classification that depends on judgement at the boundary will vary somewhat; expecting none treats a design limit as a fault. The remedy is closer examples and measurement.",
             "Una clasificación que depende del criterio en el límite variará algo; esperar que no varíe trata un límite del diseño como un fallo. El remedio son ejemplos más cercanos y medir.")},
      [GUIDE]),

    q(210, "sc-4", "intermediate", ["s1"],
      ("A developer inherits a large module nobody fully understands and wants a list of anything that might be wrong before refactoring it. The team's CI reviewer prompt reports only contradicting comments, bugs and security issues. Which approach fits this one-off job?",
       "Un desarrollador hereda un módulo grande que nadie entiende por completo y quiere una lista de todo lo que pueda estar mal antes de refactorizarlo. El *prompt* del revisor de CI del equipo informa solo comentarios que contradicen el código, errores y problemas de seguridad. ¿Qué enfoque encaja con este trabajo puntual?"),
      [("a", "Run the CI prompt unchanged, since explicit criteria give the better review and the narrow categories are the ones that matter.",
        "Ejecutar el *prompt* de CI sin cambios, ya que los criterios explícitos dan la mejor revisión y las categorías estrechas son las que importan."),
       ("b", "Run the CI prompt and add \"be thorough\" to it, so that the three narrow categories are covered more deeply than on a normal pull request.",
        "Ejecutar el *prompt* de CI y agregar «sé minucioso», para que las tres categorías estrechas se cubran con más profundidad que en un *pull request* normal."),
       ("c", "Use a wide prompt asking for anything suspicious with a category and a reason, triage the list once, and leave the CI prompt as it is.",
        "Usar un *prompt* amplio que pida todo lo sospechoso con categoría y motivo, clasificar la lista una vez y dejar el *prompt* de CI como está."),
       ("d", "Replace the CI prompt with the wide one for every pull request, so that nothing is missed on any change the team reviews.",
        "Reemplazar el *prompt* de CI por el amplio en todos los *pull requests*, para que no se escape nada en ningún cambio que el equipo revise.")],
      ["c"],
      ("A one-off audit values recall: a missed problem costs more than a false alarm, and a person reads the list once. A wide prompt with categories and reasons serves that, while the narrow CI prompt stays in place for the daily gate where noise costs trust.",
       "Una auditoría puntual valora el *recall*: un problema que se escapa cuesta más que una falsa alarma, y una persona lee la lista una vez. Un *prompt* amplio con categorías y motivos sirve para eso, mientras el *prompt* estrecho de CI se mantiene para el filtro de calidad diario, donde el ruido cuesta credibilidad."),
      {"a": ("Explicit criteria raise precision by giving up recall, and for this job recall is the goal. Defects outside the three named categories would never be reported.",
             "Los criterios explícitos elevan la precisión renunciando al *recall*, y para este trabajo el *recall* es el objetivo. Los defectos fuera de las tres categorías nombradas nunca se informarían."),
       "b": ("\"Be thorough\" is a general instruction, and it leaves the categories narrow. The reviewer would look harder at the same three kinds of issue.",
             "«Sé minucioso» es una instrucción general y deja las categorías estrechas. El revisor miraría con más atención los mismos tres tipos de problema."),
       "d": ("This moves the audit's low precision into the daily gate, so every pull request would collect noise and developers would lose trust in it.",
             "Esto traslada la baja precisión de la auditoría al filtro de calidad diario, así que cada *pull request* acumularía ruido y el revisor perdería credibilidad ante los desarrolladores.")},
      [GUIDE]),

    q(211, "sc-5", "advanced", ["s2", "s3"],
      ("A CI reviewer's measured precision is about 0.90 for bugs, 0.85 for security, 0.25 for comment wording and 0.30 for naming. Developers complain about noise, and the same issue is labelled high on one run and medium on another. The team has two weeks and only a labelled set of past findings. Which plan fits?",
       "La precisión medida de un revisor de CI es cercana a 0,90 en errores, 0,85 en seguridad, 0,25 en redacción de comentarios y 0,30 en nombres. Los desarrolladores se quejan del ruido, y el mismo problema se etiqueta como alto en una ejecución y como medio en otra. El equipo tiene dos semanas y solo un conjunto etiquetado de hallazgos pasados. ¿Qué plan encaja?"),
      [("a", "Add a confidence threshold to every category so that less certain remarks are not posted, and give each severity level an example near its boundary.",
        "Agregar un umbral de confianza a todas las categorías para que no se publiquen las observaciones menos seguras, y dar a cada nivel de severidad un ejemplo cerca de su límite."),
       ("b", "Pause wording and naming while their prompts are repaired on the labelled set, bring each back at a stated bar, and give each level a boundary example.",
        "Pausar redacción y nombres mientras se reparan sus *prompts* con el conjunto etiquetado, devolver cada una al superar un umbral mínimo declarado, y dar a cada nivel un ejemplo límite."),
       ("c", "Disable the whole reviewer until every category passes 0.80 precision, then re-enable all four, and give each level an example near its boundary.",
        "Desactivar todo el revisor hasta que cada categoría supere 0,80 de precisión, reactivar las cuatro juntas y dar a cada nivel de severidad un ejemplo cerca de su límite."),
       ("d", "Keep all four categories posting as they are, and give each severity level an example near its boundary, so that the labels stay consistent.",
        "Mantener publicando las cuatro categorías tal como están y dar a cada nivel de severidad un ejemplo cerca de su límite, para que las etiquetas sean consistentes.")],
      ["b"],
      ("The two noisy categories are paused and repaired against labelled cases with a bar to return, so the accurate bug and security findings keep flowing. Examples near each severity boundary make the labels consistent, and the labelled set measures both changes.",
       "Las dos categorías ruidosas se pausan y se reparan con casos etiquetados y un umbral mínimo para volver, de modo que los hallazgos precisos de errores y seguridad siguen llegando. Los ejemplos cercanos a cada límite de severidad hacen consistentes las etiquetas, y el conjunto etiquetado mide ambos cambios."),
      {"a": ("A confidence threshold is the general caution the guide says fails: it removes less certain remarks of every kind and leaves the confident wrong ones. The severity examples are sound; the noise handling is not.",
             "Un umbral de confianza es la cautela general que, según la guía, falla: quita observaciones menos seguras de todo tipo y deja las erróneas seguras. Los ejemplos de severidad son correctos; el manejo del ruido no."),
       "c": ("Disabling everything throws away the bug and security findings that are accurate, and waiting for all categories at once delays the return of trust. Only the noisy categories need pausing.",
             "Desactivarlo todo desecha los hallazgos precisos de errores y seguridad, y esperar a todas las categorías a la vez retrasa el regreso de la credibilidad del revisor. Solo hay que pausar las categorías ruidosas."),
       "d": ("Consistent severity labels do not remove the noise. With the two noisy categories still posting, developers keep skimming, and the accurate findings stay discounted.",
             "Las etiquetas de severidad consistentes no quitan el ruido. Con las dos categorías ruidosas aún publicando, los desarrolladores siguen leyendo por encima y los hallazgos precisos siguen descontados.")},
      [GUIDE]),
]


def _swap(n, x, y):
    """Reorder options x and y of question n (keeps each text with its own explanation) to balance the key positions."""
    qq = next(item for item in QUESTIONS if item["question_id"] == f"q-{n:04d}")
    opts = {o["id"]: o for o in qq["options"]}
    for lang in ("text_en", "text_es"):
        opts[x][lang], opts[y][lang] = opts[y][lang], opts[x][lang]
    d = qq["distractor_explanations"]
    ex, ey = d.pop(x, None), d.pop(y, None)
    if ex is not None:
        d[y] = ex
    if ey is not None:
        d[x] = ey
    qq["correct_option_ids"] = [x if c == y else y if c == x else c for c in qq["correct_option_ids"]]


for _n in (209, 210):
    _swap(_n, "a", "c")


if __name__ == "__main__":
    n = merge_into_bank(QUESTIONS, SCOPE)
    print(f"wrote {n} questions")
