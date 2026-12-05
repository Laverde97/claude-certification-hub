"""Authoring source for the original TS 4.2 practice questions (EN/ES).

    python3 scripts/question_sources/ts_4_2.py
Reuses the review-preserving merge from ts_1_1.py (same content_hash and metadata rules).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ts_1_1 import merge_into_bank  # noqa: E402

GUIDE = {"source": "guide", "ref": "CCAR-F Exam Guide v1.1, TS 4.2", "pages": "17"}
SCOPE: dict = {
    "q-0223": ("complementary", "The unit's claim that examples reused as test inputs inflate a conformance measurement is an original explanation about evaluation design, beyond the guide's TS 4.2 knowledge and skills."),
}


_EN_TERMS = __import__("re").compile(r"(?<![*\w`-])(few-shot|prompts?|null|retry)(?![*\w`-])")


def it(text: str) -> str:
    """Spanish prose keeps these English technical terms in italics."""
    return _EN_TERMS.sub(lambda m: f"*{m.group(1)}*", text)


def q(n, scenario, difficulty, ks, stem, options, correct, explanation, distractors, refs, basis="guide"):
    return {
        "question_id": f"q-{n:04d}", "certification_id": "ccar-f", "scenario_id": scenario, "domain_id": "d4",
        "task_statement_ids": ["ts-4.2"], "ks_ids": ks, "difficulty": difficulty,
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
    q(212, "sc-4", "basic", ["k1"],
      ("A developer assistant writes a changelog entry for each merged pull request. The team requires the date as 2026-03-04 and the instruction says \"use ISO dates\", yet runs still write \"4 March 2026\" and \"03/04/26\". Which change is most likely to make the date format stable?",
       "Un asistente para desarrolladores escribe una entrada de changelog por cada pull request fusionado. El equipo exige la fecha como 2026-03-04 y la instrucción dice «usa fechas ISO», pero las ejecuciones siguen escribiendo «4 March 2026» y «03/04/26». ¿Qué cambio tiene más probabilidades de hacer estable el formato de la fecha?"),
      [("a", "Show one finished entry with the date written in the wanted form.",
        "Mostrar una entrada terminada con la fecha escrita en la forma deseada."),
       ("b", "Repeat \"use ISO 8601 dates\" in capitals at the start and the end of the instruction.",
        "Repetir «usa fechas ISO 8601» en mayúsculas al inicio y al final de la instrucción."),
       ("c", "Add a validation step that rejects any date that is not in the wanted form and retries with the same prompt.",
        "Agregar un paso de validación que rechace cualquier fecha que no esté en la forma deseada y reintente con el mismo prompt."),
       ("d", "Ask the model to explain which date format it chose before it writes the entry.",
        "Pedir al modelo que explique qué formato de fecha eligió antes de escribir la entrada.")],
      ["a"],
      ("The instruction names the value but not the shape; an example is one concrete member of the set. The entry shows the separators, the field order and the exact form, so the next run can copy it.",
       "La instrucción nombra el valor pero no la forma; un ejemplo es un miembro concreto del conjunto. La entrada muestra los separadores, el orden de los campos y la forma exacta, así que la siguiente ejecución puede copiarla."),
      {"b": ("Repeating the name of a standard is still a description; the three shapes all satisfy it, which is the drift being fixed.",
             "Repetir el nombre de un estándar sigue siendo una descripción; las tres formas lo satisfacen, que es la variación que se quiere corregir."),
       "c": ("A rejection with the same prompt catches a bad date but gives no target, so the retry repeats the drift.",
             "Un rechazo con el mismo prompt detecta una fecha mala pero no da un objetivo, así que el reintento repite la variación."),
       "d": ("Explaining the choice changes the narration, not the shape of the value that is written.",
             "Explicar la elección cambia la narración, no la forma del valor que se escribe.")},
      [GUIDE]),

    q(213, "sc-5", "intermediate", ["k2"],
      ("A review job must decide, for a branch that runs only under an unusual combination of flags, whether a missing test is a real coverage gap or an unreachable path. Two runs disagree on the same branch. Which addition to the prompt teaches that decision best?",
       "Un trabajo de revisión debe decidir, para una rama que solo se ejecuta bajo una combinación poco común de indicadores, si una prueba faltante es un vacío real de cobertura o una ruta inalcanzable. Dos ejecuciones no coinciden sobre la misma rama. ¿Qué adición al prompt enseña mejor esa decisión?"),
      [("a", "A quotation from the team's standards that defines coverage and unreachable code.",
        "Una cita de los estándares del equipo que define cobertura y código inalcanzable."),
       ("b", "A rule that every branch needs a test, which removes the need to decide.",
        "Una regla de que toda rama necesita una prueba, lo que elimina la necesidad de decidir."),
       ("c", "A worked case: the branch is reachable, the test is a gap, and why the other reading lost.",
        "Un caso resuelto: la rama es alcanzable, la prueba es un vacío y por qué perdió la otra lectura."),
       ("d", "Ten examples of missing tests, each labelled as a gap, with no unreachable case among them.",
        "Diez ejemplos de pruebas faltantes, cada uno etiquetado como vacío, sin ningún caso inalcanzable entre ellos.")],
      ["c"],
      ("The case carries a ruling and the reason it beat the alternative, so the same reasoning applies to a new branch with the same cues. A definition leaves the choice open exactly where the runs disagreed.",
       "El caso lleva una decisión y la razón por la que venció a la alternativa, así que el mismo razonamiento se aplica a una rama nueva con las mismas señales. Una definición deja abierta la elección justo donde las ejecuciones no coincidieron."),
      {"a": ("A definition describes the terms; it does not say which reading wins when a branch could be either, which is the disagreement.",
             "Una definición describe los términos; no dice qué lectura gana cuando una rama podría ser cualquiera de las dos, que es la discrepancia."),
       "b": ("The rule removes the judgement instead of teaching it, and it would report gaps for branches that can never run.",
             "La regla elimina el criterio en lugar de enseñarlo, e informaría vacíos para ramas que nunca pueden ejecutarse."),
       "d": ("Ten examples of one verdict show volume, not the boundary. They never show what makes a branch unreachable, so the disagreement stays.",
             "Diez ejemplos de un solo veredicto muestran volumen, no el límite. Nunca muestran qué vuelve inalcanzable una rama, así que la discrepancia sigue.")},
      [GUIDE]),

    q(214, "sc-4", "intermediate", ["k3"],
      ("A developer-productivity agent is given four examples, each mapping one request wording to a tool. A new request combines two cues that appeared separately in the examples, and the agent picks a tool that none of the examples used, although one of the examples' tools was the right one. What does this show?",
       "A un agente de productividad del desarrollador se le dan cuatro ejemplos, cada uno asociando una redacción de petición a una herramienta. Una petición nueva combina dos señales que aparecieron por separado en los ejemplos, y el agente elige una herramienta que ningún ejemplo usó, aunque una de las herramientas de los ejemplos era la correcta. ¿Qué muestra esto?"),
      [("a", "Four examples are below the guide's range, so the agent had too little to learn from.",
        "Cuatro ejemplos están por debajo del rango de la guía, así que el agente tuvo demasiado poco de qué aprender."),
       ("b", "They taught wordings to match, not a rule over cues, so the new mix was missed.",
        "Enseñaron redacciones que coinciden, no una regla sobre señales, así que la mezcla nueva se perdió."),
       ("c", "The tool descriptions need more detail before any example can help the agent.",
        "Las descripciones de las herramientas necesitan más detalle antes de que cualquier ejemplo pueda ayudar al agente."),
       ("d", "The new request is outside the agent's scope and should be refused.",
        "La petición nueva está fuera del alcance del agente y debería rechazarse.")],
      ["b"],
      ("The failure is on a new combination of cues the agent already handles one at a time, which is exactly what a lookup cannot reach. Examples that state why a cue won turn the same cases into a rule that covers the combination.",
       "El fallo está en una combinación nueva de señales que el agente ya maneja una por una, que es justo lo que una tabla de consulta no alcanza. Los ejemplos que dicen por qué ganó una señal convierten esos mismos casos en una regla que cubre la combinación."),
      {"a": ("Four is inside the guide's two-to-four range; the problem is what the examples contain, not how many there are.",
             "Cuatro está dentro del rango de dos a cuatro de la guía; el problema es lo que contienen los ejemplos, no cuántos son."),
       "c": ("Better descriptions do not supply the ranking between two cues that both match, which is the part that failed.",
             "Mejores descripciones no aportan la precedencia entre dos señales que coinciden, que es la parte que falló."),
       "d": ("Both cues are ones the agent already handles separately, so refusing the request would hide a gap in the examples.",
             "Ambas señales son de las que el agente ya maneja por separado, así que rechazar la petición escondería un vacío en los ejemplos.")},
      [GUIDE]),

    q(215, "sc-6", "basic", ["k4"],
      ("An extraction job pulls the notice period from contracts. Contracts that say \"30 days\" come back correct; contracts that say \"one calendar month\" come back null. What should be added first?",
       "Un trabajo de extracción obtiene el plazo de preaviso de contratos. Los contratos que dicen «30 days» vuelven correctos; los que dicen «one calendar month» vuelven nulos. ¿Qué debería agregarse primero?"),
      [("a", "An instruction that the notice period is always present and must be returned in days.",
        "Una instrucción de que el plazo de preaviso siempre está presente y debe devolverse en días."),
       ("b", "More contracts that say \"30 days\", to reinforce the format that already works.",
        "Más contratos que dicen «30 days», para reforzar el formato que ya funciona."),
       ("c", "A contract that says \"one calendar month\", with the value the team wants returned.",
        "Un contrato que dice «one calendar month», con el valor que el equipo quiere recuperar."),
       ("d", "A retry on contracts that return null, with the same examples.",
        "Un reintento en los contratos que devuelven null, con los mismos ejemplos.")],
      ["c"],
      ("The value is present in a form the job has never seen, and the team's normalisation is a decision the prompt has to show. A worked contract supplies both the source wording and the value to return.",
       "El valor está presente en una forma que el trabajo nunca vio, y la normalización del equipo es una decisión que el prompt debe mostrar. Un contrato resuelto aporta tanto la redacción de origen como el valor que hay que devolver."),
      {"a": ("An instruction names the field again but leaves the conversion open, so the job can still return null or invent a number of days.",
             "Una instrucción nombra el campo otra vez pero deja abierta la conversión, así que el trabajo puede seguir devolviendo null o inventar un número de días."),
       "b": ("The numeric format already works; more copies of it do nothing for the contract that fails.",
             "El formato numérico ya funciona; más copias de él no hacen nada por el contrato que falla."),
       "d": ("A retry repeats the same prompt on the same unseen form and adds cost without new information.",
             "Un reintento repite el mismo prompt sobre la misma forma no vista y agrega costo sin información nueva.")},
      [GUIDE]),

    q(216, "sc-4", "intermediate", ["k2", "s1"],
      ("A developer assistant chooses between opening a file, running the tests and searching the repository. Its four examples all justify the choice with \"because it is the most useful next step\". A request that names a file and asks whether the tests pass goes to \"open the file\" every time. No example contains both a file name and a question about tests. What is the defect in the examples?",
       "Un asistente para desarrolladores elige entre abrir un archivo, ejecutar las pruebas y buscar en el repositorio. Sus cuatro ejemplos justifican la elección con «porque es el siguiente paso más útil». Una petición que nombra un archivo y pregunta si pasan las pruebas va a «abrir el archivo» siempre. Ningún ejemplo contiene a la vez un nombre de archivo y una pregunta sobre pruebas. ¿Cuál es el defecto de los ejemplos?"),
      [("a", "The examples are too long, so the assistant copies their wording instead of the decision.",
        "Los ejemplos son demasiado largos, así que el asistente copia su redacción en lugar de la decisión."),
       ("b", "The examples should show only the chosen action, so the assistant is not distracted by alternatives.",
        "Los ejemplos deberían mostrar solo la acción elegida, para que el asistente no se distraiga con alternativas."),
       ("c", "The reasons name a preference, not the cue that decided, so they cannot rank a new pair.",
        "Las razones nombran una preferencia, no la señal que decidió, así que no pueden ordenar un par nuevo."),
       ("d", "The instruction should rank the three actions in a fixed priority order.",
        "La instrucción debería ordenar las tres acciones en una prioridad fija.")],
      ["c"],
      ("\"Most useful next step\" applies to every action, so it separates nothing. A reason that names the cue, here a request about test results, gives the assistant a rule for a pair the examples never showed together.",
       "«El siguiente paso más útil» se aplica a todas las acciones, así que no separa nada. Una razón que nombre la señal, aquí una petición sobre resultados de pruebas, le da al asistente una regla para un par que los ejemplos nunca mostraron junto."),
      {"a": ("Length is not what the stem reports, and a longer example would not supply a rule the reason omits.",
             "La longitud no es lo que informa el enunciado, y un ejemplo más largo no aportaría una regla que la razón omite."),
       "b": ("Hiding the alternatives removes the very comparison the reason has to explain.",
             "Ocultar las alternativas elimina justo la comparación que la razón debe explicar."),
       "d": ("A fixed order ignores the cues, so the test-results cue would still lose to whichever action ranks first.",
             "Un orden fijo ignora las señales, así que la señal de resultados de pruebas seguiría perdiendo ante la acción que quede primera.")},
      [GUIDE]),

    q(217, "sc-5", "basic", ["s2"],
      ("A team's three examples all contain the four fields, but one writes severity before the issue and the other two write the issue first. Outputs split the same way. What is the most direct fix?",
       "Los tres ejemplos de un equipo contienen los cuatro campos, pero uno escribe la severidad antes del problema y los otros dos escriben primero el problema. Las salidas se dividen de la misma manera. ¿Cuál es el arreglo más directo?"),
      [("a", "State the field order in the instruction and leave the examples as they are.",
        "Enunciar el orden de los campos en la instrucción y dejar los ejemplos como están."),
       ("b", "Render all three examples from one template with the same order.",
        "Renderizar los tres ejemplos desde una plantilla con el mismo orden."),
       ("c", "Add a fourth example in a third order, so the model sees the alternatives.",
        "Agregar un cuarto ejemplo en un tercer orden, para que el modelo vea las alternativas."),
       ("d", "Ask the model to reorder the fields into a standard order after it writes.",
        "Pedir al modelo que reordene los campos a un orden estándar después de escribir.")],
      ["b"],
      ("The examples disagree, so the output disagrees in the same proportion. One template removes the conflict at its source, and the instruction is not needed once the examples agree.",
       "Los ejemplos no coinciden, así que la salida no coincide en la misma proporción. Una plantilla elimina el conflicto en su origen, y la instrucción no hace falta cuando los ejemplos coinciden."),
      {"a": ("A sentence about order has to fight two examples that show another order, which is how the split began.",
             "Una frase sobre el orden tiene que competir con dos ejemplos que muestran otro orden, que es como empezó la división."),
       "c": ("A third order adds a third pattern and still gives no reason to prefer one.",
             "Un tercer orden agrega un tercer patrón y sigue sin dar una razón para preferir uno."),
       "d": ("Reordering afterwards is a second step that has to parse a shape that was never fixed, and it hides the inconsistent examples.",
             "Reordenar después es un segundo paso que tiene que analizar una forma que nunca se fijó, y esconde los ejemplos inconsistentes.")},
      [GUIDE]),

    q(218, "sc-4", "intermediate", ["s3"],
      ("A code reviewer flags every swallowed exception. In a temporary-file cleanup that is acceptable; in a payment call it is a real problem. Which examples cut the false positives without losing new real problems?",
       "Un revisor de código marca toda excepción silenciada. En una limpieza de archivo temporal eso es aceptable; en una llamada de pago es un problema real. ¿Qué ejemplos reducen los falsos positivos sin perder problemas reales nuevos?"),
      [("a", "An instruction to ignore a swallowed exception when the code looks harmless.",
        "Una instrucción de ignorar una excepción silenciada cuando el código parece inofensivo."),
       ("b", "A cleanup judged acceptable, a payment call judged a problem, with what decided.",
        "Una limpieza juzgada aceptable y una llamada de pago juzgada problema, con lo que decidió."),
       ("c", "Five acceptable cleanups, so that the shape of harmless code is well represented.",
        "Cinco limpiezas aceptables, para que la forma del código inofensivo esté bien representada."),
       ("d", "A list of the exception types that are always acceptable, whatever the body does.",
        "Una lista de los tipos de excepción que siempre son aceptables, sin importar lo que haga el cuerpo.")],
      ["b"],
      ("A pair that shares the surface and differs in one feature shows which feature carries the verdict, so a new snippet with that feature is judged by the same rule.",
       "Un par que comparte la superficie y difiere en una característica muestra qué característica lleva el veredicto, así que un fragmento nuevo con esa característica se juzga con la misma regla."),
      {"a": ("Harmless is the judgement that is failing; the instruction hands the same vague test back to the reviewer.",
             "Inofensivo es el juicio que está fallando; la instrucción le devuelve al revisor la misma prueba vaga."),
       "c": ("Five of one verdict teach the acceptable family well and leave the genuine one unrepresented, so a write inside the same exception is still excused.",
             "Cinco de un mismo veredicto enseñan bien la familia aceptable y dejan la genuina sin representar, así que una escritura dentro de la misma excepción se sigue excusando."),
       "d": ("The exception type is the shared surface, not the difference: a specific exception around a write is still a problem.",
             "El tipo de excepción es la superficie compartida, no la diferencia: una excepción específica alrededor de una escritura sigue siendo un problema.")},
      [GUIDE]),

    q(219, "sc-6", "intermediate", ["k4", "s4"],
      ("Research notes cite in two ways: an inline citation that carries the year, and a numbered reference such as [2] whose year is only in the bibliography. The extractor returns null for the year whenever a note uses numbered references. Which example addresses that?",
       "Las notas de investigación citan de dos maneras: una cita en el texto que lleva el año, y una referencia numerada como [2] cuyo año solo está en la bibliografía. El extractor devuelve null para el año siempre que una nota usa referencias numeradas. ¿Qué ejemplo atiende eso?"),
      [("a", "A note with an inline citation and its year, since that is the format that already works.",
        "Una nota con una cita en el texto y su año, ya que ese es el formato que ya funciona."),
       ("b", "A note with a numbered reference, its bibliography entry and the extracted year.",
        "Una nota con una referencia numerada, su entrada de bibliografía y el año extraído."),
       ("c", "A note with two inline citations, to show that the year can appear more than once.",
        "Una nota con dos citas en el texto, para mostrar que el año puede aparecer más de una vez."),
       ("d", "An instruction that states the year is always present somewhere in the note.",
        "Una instrucción que afirma que el año siempre está presente en alguna parte de la nota.")],
      ["b"],
      ("The example shows the second structure end to end: the reference in the text, the entry that holds the year and the value to return. That is the structure the job has never seen.",
       "El ejemplo muestra la segunda estructura de principio a fin: la referencia en el texto, la entrada que contiene el año y el valor que hay que devolver. Esa es la estructura que el trabajo nunca vio."),
      {"a": ("The inline format is already handled; another example of it leaves the numbered case exactly as it was.",
             "El formato en el texto ya está manejado; otro ejemplo de él deja el caso numerado exactamente igual."),
       "c": ("Two inline citations are still the same structure, so the numbered case stays unseen.",
             "Dos citas en el texto siguen siendo la misma estructura, así que el caso numerado sigue sin verse."),
       "d": ("The instruction asserts where the value is but not how to reach it through a reference, which is the missing step.",
             "La instrucción afirma dónde está el valor pero no cómo llegar a él mediante una referencia, que es el paso faltante.")},
      [GUIDE]),

    q(220, "sc-6", "intermediate", ["s5"],
      ("A schema marks three extraction fields as required. On notes that do not state one of them, the output now contains a plausible value instead of null. Which change fixes the invented values?",
       "Un esquema marca tres campos de extracción como obligatorios. En las notas que no declaran uno de ellos, la salida ahora contiene un valor plausible en lugar de null. ¿Qué cambio corrige los valores inventados?"),
      [("a", "State in the instructions that a required field must never be left empty.",
        "Afirmar en las instrucciones que un campo obligatorio nunca debe quedar vacío."),
       ("b", "Add more examples of notes that do state all three values.",
        "Agregar más ejemplos de notas que sí declaran los tres valores."),
       ("c", "Allow null in the schema and show an example whose answer is null.",
        "Permitir null en el esquema y mostrar un ejemplo cuya respuesta sea null."),
       ("d", "Add a retry that runs the extraction again when a value looks unusual.",
        "Agregar un reintento que ejecute la extracción otra vez cuando un valor parezca poco común.")],
      ["c"],
      ("The invention comes from having no honest way to report absence. Permitting null restores it, and the example shows that null is an accepted answer rather than a failure.",
       "La invención viene de no tener una manera honesta de informar la ausencia. Permitir null la restaura, y el ejemplo muestra que null es una respuesta aceptada y no un fallo."),
      {"a": ("That is the instruction already in force; it is what pushed the job to fill the field.",
             "Esa es la instrucción que ya está vigente; es la que empujó al trabajo a rellenar el campo."),
       "b": ("More complete notes do not show what to do with an incomplete one, so the filling continues.",
             "Más notas completas no muestran qué hacer con una incompleta, así que el relleno continúa."),
       "d": ("A retry repeats the same pressure to produce a value and adds cost without changing the answer.",
             "Un reintento repite la misma presión de producir un valor y agrega costo sin cambiar la respuesta.")},
      [GUIDE]),

    q(221, "sc-5", "advanced", ["k3", "s3"],
      ("A reviewer's examples pair acceptable and genuine swallowed exceptions. A fourth example marks a swallowed OSError in a test helper acceptable, with the reason \"test code does not need error handling\". The reviewer now also accepts swallowed write errors in a deployment script. What is the right repair?",
       "Los ejemplos de un revisor emparejan excepciones silenciadas aceptables y genuinas. Un cuarto ejemplo marca como aceptable un OSError silenciado en una función auxiliar de pruebas, con la razón «el código de prueba no necesita manejo de errores». El revisor ahora también acepta errores de escritura silenciados en un script de despliegue. ¿Cuál es el arreglo correcto?"),
      [("a", "Correct the example's reason to name why the failure matters.",
        "Corregir la razón de ese ejemplo para que nombre por qué importa el fallo."),
       ("b", "Remove the test-helper example, since it caused the miss.",
        "Quitar el ejemplo de la función auxiliar de pruebas, ya que causó la pérdida."),
       ("c", "Add three more test-helper examples so the category is clear.",
        "Agregar tres ejemplos más de funciones auxiliares de pruebas para que la categoría sea clara."),
       ("d", "Add an instruction to be careful with deployment scripts.",
        "Agregar una instrucción de tener cuidado con los scripts de despliegue.")],
      ["a"],
      ("The example is useful; its stated reason is too broad, so the model carries \"no error handling needed\" into any context it maps to test code. A reason that names the real feature keeps the case and narrows the rule.",
       "El ejemplo es útil; su razón declarada es demasiado amplia, así que el modelo traslada «no hace falta manejo de errores» a cualquier contexto que asocie con código de prueba. Una razón que nombre la característica real conserva el caso y estrecha la regla."),
      {"b": ("Removing it brings back the noise it removed and leaves the wider reading of its reason in place.",
             "Quitarlo trae de vuelta el ruido que eliminó y deja en pie la lectura amplia de su razón."),
       "c": ("More examples of the same family widen the over-generalisation instead of correcting the reason.",
             "Más ejemplos de la misma familia amplían el sobreajuste en lugar de corregir la razón."),
       "d": ("A caution is not a ruling; the reason that produced the miss stays in the prompt.",
             "Una cautela no es una decisión; la razón que produjo la pérdida sigue en el prompt.")},
      [GUIDE]),

    q(222, "sc-1", "advanced", ["s1"],
      ("A team writes four examples for a ticket agent that must escalate or answer. Each example names the action taken, the action rejected and the cue that decided, but in all four the rejected action is \"answer\". A new ticket could plausibly be escalated or answered from the policy page, and the agent answers it. What does this show?",
       "Un equipo escribe cuatro ejemplos para un agente de tiquetes que debe escalar o responder. Cada ejemplo nombra la acción tomada, la acción rechazada y la señal que decidió, pero en los cuatro la acción rechazada es «responder». Un tiquete nuevo podría escalarse o responderse según la página de política, y el agente lo responde. ¿Qué muestra esto?"),
      [("a", "The examples left out the reasons, so the agent had nothing but a list of actions to copy.",
        "Los ejemplos omitieron las razones, así que el agente no tenía más que una lista de acciones que copiar."),
       ("b", "Four examples are too few for a policy document of that length.",
        "Cuatro ejemplos son demasiado pocos para un documento de política de esa longitud."),
       ("c", "The agent needs the policy document reproduced in the prompt.",
        "El agente necesita el documento de política reproducido en el prompt."),
       ("d", "The examples ranked only one pair, so a contest they never show is undecided.",
        "Los ejemplos solo ordenaron un par, así que una competencia que nunca muestran queda sin decidir.")],
      ["d"],
      ("A reason ranks the pair it names. Every example compares escalation with answering and always in the same direction, so the other comparison, escalation against the policy page, has no rule and the default wins.",
       "Una razón ordena el par que nombra. Todos los ejemplos comparan escalar con responder y siempre en la misma dirección, así que la otra comparación, escalar frente a la página de política, no tiene regla y gana el valor por defecto."),
      {"a": ("The reasons are present; the gap is which pair they rank, not whether they exist.",
             "Las razones están presentes; el vacío es qué par ordenan, no si existen."),
       "b": ("Four is inside the guide's range, and length is not what the stem reports.",
             "Cuatro está dentro del rango de la guía, y la longitud no es lo que informa el enunciado."),
       "c": ("The policy page is already the cue in the failing request; reproducing it adds background, not a ranking.",
             "La página de política ya es la señal en la petición que falla; reproducirla agrega contexto, no una precedencia.")},
      [GUIDE]),

    q(223, "sc-5", "intermediate", ["k3"],
      ("A reviewer prompt scores 0.90 on 40 findings from the team's own backlog and 0.50 on 40 findings from an external audit. The prompt has four examples. The backlog findings were written by the same reviewers who wrote those examples. What most likely explains the gap?",
       "Un prompt de revisión obtiene 0,90 en 40 hallazgos del backlog del propio equipo y 0,50 en 40 hallazgos de una auditoría externa. El prompt tiene cuatro ejemplos. Los hallazgos del backlog los escribieron los mismos revisores que escribieron esos ejemplos. ¿Qué explica más probablemente la brecha?"),
      [("a", "The backlog set shares the examples' source, so it measures fit rather than transfer.",
        "El backlog comparte la fuente de los ejemplos: mide ajuste, no transferencia."),
       ("b", "The examples were too few for the effect to carry over to findings from another team.",
        "Los ejemplos fueron demasiado pocos para que el efecto se trasladara a hallazgos de otro equipo."),
       ("c", "The audit findings are longer than the examples and exceed the available context.",
        "Los hallazgos de la auditoría son más largos que los ejemplos y exceden el contexto disponible."),
       ("d", "The severities in the examples were outside the four values the instruction allows.",
        "Las severidades de los ejemplos estaban fuera de los cuatro valores que permite la instrucción.")],
      ["a"],
      ("A set drawn from the same reviewers shares the examples' style and vocabulary, so a high score there shows fit to that style, not that the prompt generalises to another team's findings.",
       "Un conjunto escrito por los mismos revisores comparte el estilo y el vocabulario de los ejemplos, así que una puntuación alta allí muestra ajuste a ese estilo, no que el prompt generalice a los hallazgos de otro equipo."),
      {"b": ("The count is inside the guide's range; the gap follows the change of source, not the number.",
             "La cantidad está dentro del rango de la guía; la brecha sigue al cambio de fuente, no al número."),
       "c": ("Length is an invented explanation here: nothing in the stem reports truncation or a context limit.",
             "La longitud es una explicación inventada aquí: nada en el enunciado informa truncamiento ni un límite de contexto."),
       "d": ("An invalid severity would break the shape in the backlog set too, so it cannot explain a gap that appears only in the audit.",
             "Una severidad inválida rompería la forma también en el conjunto del backlog, así que no puede explicar una brecha que aparece solo en la auditoría.")},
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


for _n, _x, _y in ((218, "b", "d"), (220, "b", "c")):
    _swap(_n, _x, _y)


if __name__ == "__main__":
    n = merge_into_bank(QUESTIONS, SCOPE)
    print(f"wrote {n} questions")
