"""Authoring source for the original TS 1.1 practice questions (EN/ES).

Generates the TS 1.1 entries of shared/data/ccar-f/questions.json:
    python3 scripts/question_sources/ts_1_1.py
Review fields (review_status, review_log) are preserved from the existing JSON, so
regenerating never resets a review. The JSON file is the published artefact; this file
is the human-editable source.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "shared" / "data" / "ccar-f" / "questions.json"

GUIDE = {"source": "guide", "ref": "CCAR-F Exam Guide v1.1, TS 1.1", "pages": "5"}
DOCS_STOP = {"source": "docs", "ref": "Handling stop reasons", "url": "https://platform.claude.com/docs/en/build-with-claude/handling-stop-reasons", "consulted": "2026-11-25"}
DOCS_TOOLS = {"source": "docs", "ref": "Handle tool calls", "url": "https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls", "consulted": "2026-11-25"}
DOCS_MESSAGES = {"source": "docs", "ref": "Messages API reference (consecutive turns are combined)", "url": "https://platform.claude.com/docs/en/api/messages/create", "consulted": "2026-11-25"}
DOCS_PARALLEL = {"source": "docs", "ref": "Parallel tool use", "url": "https://platform.claude.com/docs/en/agents-and-tools/tool-use/parallel-tool-use", "consulted": "2026-11-25"}


# Administrative metadata (not academic content, not part of content_hash):
#   scope: "exam-core" (within the guide's TS scope) or "complementary" (beyond the guide, e.g.
#   docs-only production knowledge). Complementary items are never eligible for the
#   official-format simulator; they remain available in advanced study mode.
SCOPE = {
    "q-0010": ("complementary", "Handling of stop_reason max_tokens with a truncated tool_use is documented "
                                "production behaviour; the guide's TS 1.1 focuses on tool_use and end_turn."),
    "q-0008": ("complementary", "Independent eligibility check: preferring one user message over consecutive "
                                "messages relies on the docs' parallel-tool-use rule; the guide only says to return results."),
    "q-0013": ("complementary", "Independent eligibility check: the key differs from a distractor mainly by "
                                "preserving thinking blocks, a docs requirement (extended thinking is not in the guide)."),
}


def q(n, scenario, difficulty, ks, stem, options, correct, explanation, distractors, refs, basis="guide", extra_ts=()):
    return {
        "question_id": f"q-{n:04d}", "certification_id": "ccar-f", "scenario_id": scenario, "domain_id": "d1",
        "task_statement_ids": ["ts-1.1", *extra_ts], "ks_ids": ks, "difficulty": difficulty,
        "question_type": "multiple" if len(correct) > 1 else "single", "selection_count": len(correct),
        "question_en": stem[0], "question_es": stem[1],
        "options": [{"id": oid, "text_en": en, "text_es": es} for oid, en, es in options],
        "correct_option_ids": correct,
        "explanation_en": explanation[0], "explanation_es": explanation[1],
        "distractor_explanations": {k: {"en": v[0], "es": v[1]} for k, v in distractors.items()},
        "source_references": refs, "content_basis": basis,
        "scope": SCOPE.get(f"q-{n:04d}", ("exam-core", ""))[0],
        "simulator_eligible": SCOPE.get(f"q-{n:04d}", ("exam-core", ""))[0] == "exam-core",
        "review_status": "draft", "review_log": [], "metadata_log": [],
    }


QUESTIONS = [
    q(1, "sc-1", "basic", ["s1", "s3"],
      ("Your support agent's loop returns to the customer as soon as a response contains a text block. In production, customers often receive only \"Let me look that up for you.\" and nothing else. What is the most effective fix?",
       "El bucle de tu agente de soporte responde al cliente en cuanto una respuesta contiene un bloque de texto. En producción, los clientes reciben a menudo solo «Déjame consultarlo.» y nada más. ¿Cuál es la corrección más eficaz?"),
      [("a", "Add a system-prompt rule telling the model never to write any text before calling a tool, so that every text block it produces is a final answer.", "Agregar una regla al prompt de sistema que prohíba al modelo escribir texto antes de llamar a una herramienta, para que todo bloque de texto que produzca sea una respuesta final."),
       ("b", "Drive the loop with stop_reason: run the tools and continue while it is \"tool_use\", and return only when it is \"end_turn\".", "Controlar el bucle con stop_reason: ejecutar las herramientas y continuar mientras sea \"tool_use\", y responder solo cuando sea \"end_turn\"."),
       ("c", "Increase max_tokens substantially so the model has enough room to write the complete answer in the same response as its preamble.", "Aumentar considerablemente max_tokens para que el modelo tenga espacio para escribir la respuesta completa en la misma respuesta que su preámbulo."),
       ("d", "Treat a text block as final only when it ends with a full stop rather than a colon or an ellipsis, which usually signal that more is coming.", "Considerar final un bloque de texto solo cuando termine en punto y no en dos puntos o puntos suspensivos, que suelen indicar que viene algo más.")],
      ["b"],
      ("A response can contain a short preamble and a tool_use block at the same time. The presence of text says nothing about whether the model has finished; stop_reason does. Continuing on \"tool_use\" and stopping on \"end_turn\" fixes the root cause deterministically.",
       "Una respuesta puede contener a la vez un breve preámbulo y un bloque tool_use. La presencia de texto no indica si el modelo terminó; eso lo indica stop_reason. Continuar con \"tool_use\" y detenerse con \"end_turn\" corrige la causa raíz de forma determinista."),
      {"a": ("It relies on the model obeying a prompt rule to compensate for a control-flow bug; preambles are legitimate and the loop would still be wrong.", "Depende de que el modelo obedezca una regla del prompt para compensar un error de control de flujo; los preámbulos son legítimos y el bucle seguiría siendo incorrecto."),
       "c": ("The response was not truncated: it stopped because the model requested a tool. More tokens do not change that.", "La respuesta no se truncó: se detuvo porque el modelo solicitó una herramienta. Más tokens no cambian eso."),
       "d": ("Punctuation heuristics are another way of parsing natural language to decide termination, the anti-pattern behind the bug.", "Las heurísticas de puntuación son otra forma de interpretar lenguaje natural para decidir la terminación, el antipatrón que causa el error.")},
      [GUIDE, DOCS_STOP]),

    q(2, "sc-3", "intermediate", ["k2", "s2"],
      ("In your research agent, every iteration builds the request as `messages=[{\"role\": \"user\", \"content\": question}]`. The tool logs show that each web search runs and returns relevant results, yet the agent keeps issuing the same search. What is the root cause?",
       "En tu agente de investigación, cada iteración construye la solicitud como `messages=[{\"role\": \"user\", \"content\": question}]`. Los registros muestran que cada búsqueda web se ejecuta y devuelve resultados pertinentes, pero el agente repite una y otra vez la misma búsqueda. ¿Cuál es la causa raíz?"),
      [("a", "The search tool's description does not explain what it returns or how recent its results are, so the model does not trust them and keeps searching to confirm.", "La descripción de la herramienta de búsqueda no explica qué devuelve ni lo recientes que son sus resultados, por lo que el modelo no confía en ellos y sigue buscando para confirmarlos."),
       ("b", "The system prompt does not list the searches already performed, so the model has no instruction telling it to avoid repeating them.", "El prompt de sistema no enumera las búsquedas ya realizadas, así que el modelo no tiene ninguna instrucción que le indique no repetirlas."),
       ("c", "The API is stateless and the loop never appends the assistant's tool_use turn and the matching tool_result, so the model never sees what the search returned.", "La API no guarda estado y el bucle nunca agrega el turno del asistente con el tool_use ni el tool_result correspondiente, así que el modelo nunca ve lo que devolvió la búsqueda."),
       ("d", "The loop is missing prompt caching, which is what keeps the results of earlier tool calls available to the model across separate requests.", "Al bucle le falta prompt caching, que es lo que mantiene disponibles para el modelo los resultados de llamadas anteriores entre solicitudes distintas.")],
      ["c"],
      ("The model only knows what is in the request. Each iteration must resend the full history: the assistant turn with its tool_use blocks and a user turn with the tool_result blocks. Otherwise the model reasons from the original question alone and naturally asks for the same search again.",
       "El modelo solo conoce lo que contiene la solicitud. Cada iteración debe reenviar el historial completo: el turno del asistente con sus bloques tool_use y un turno de usuario con los bloques tool_result. De lo contrario, el modelo razona solo a partir de la pregunta original y, lógicamente, vuelve a pedir la misma búsqueda."),
      {"a": ("A vague description affects which tool is chosen, not whether its output reaches the model; here the output is never sent.", "Una descripción vaga afecta a qué herramienta se elige, no a si su salida llega al modelo; aquí la salida nunca se envía."),
       "b": ("A list of past searches would treat the symptom; the model still would not see any results, so it could not use them to answer.", "Una lista de búsquedas anteriores trataría el síntoma; el modelo seguiría sin ver los resultados, así que no podría usarlos para responder."),
       "d": ("Caching reuses a prefix you send; it does not add content you never sent. The results must be in the messages.", "El caching reutiliza un prefijo que envías; no agrega contenido que nunca enviaste. Los resultados deben estar en los mensajes.")},
      [GUIDE, DOCS_TOOLS]),

    q(3, "sc-1", "basic", ["k1", "s1"],
      ("For a support agent that uses only your own client-side tools, which TWO statements correctly describe how the loop must react to stop_reason? (Select 2.)",
       "En un agente de soporte que usa solo tus propias herramientas del lado del cliente, ¿qué DOS afirmaciones describen correctamente cómo debe reaccionar el bucle ante stop_reason? (Selecciona 2.)"),
      [("a", "\"max_tokens\": treat the response as the completed answer, because the model used all of the budget it was given.", "\"max_tokens\": tratar la respuesta como la respuesta completa, porque el modelo agotó el presupuesto que se le dio."),
       ("b", "\"tool_use\": execute every requested tool and send all the results back in the next request.", "\"tool_use\": ejecutar cada herramienta solicitada y devolver todos los resultados en la siguiente solicitud."),
       ("c", "\"stop_sequence\": the model is requesting a tool call by emitting a custom delimiter in its text.", "\"stop_sequence\": el modelo solicita una llamada a herramienta emitiendo un delimitador personalizado en su texto."),
       ("d", "\"pause_turn\": the customer must confirm the proposed action before the agent may continue.", "\"pause_turn\": el cliente debe confirmar la acción propuesta antes de que el agente pueda continuar."),
       ("e", "\"end_turn\": the model has finished; return its final answer and leave the loop.", "\"end_turn\": el modelo terminó; devolver su respuesta final y salir del bucle.")],
      ["b", "e"],
      ("\"tool_use\" and \"end_turn\" are the two control signals of a client-tool loop: continue by executing tools and returning results, or stop because the model finished.",
       "\"tool_use\" y \"end_turn\" son las dos señales de control de un bucle con herramientas del cliente: continuar ejecutando herramientas y devolviendo resultados, o detenerse porque el modelo terminó."),
      {"a": ("max_tokens means the output was cut off by your limit; the answer, or a tool_use block, may be incomplete.", "max_tokens significa que tu límite cortó la salida; la respuesta, o un bloque tool_use, puede estar incompleta."),
       "c": ("stop_sequence means the model emitted one of the stop sequences you configured; tool calls are signalled by tool_use blocks.", "stop_sequence significa que el modelo emitió una de las secuencias de parada que configuraste; las llamadas a herramientas se indican con bloques tool_use."),
       "d": ("pause_turn relates to server-side tools reaching their iteration limit; it is not a user-confirmation signal and does not occur when only client tools are used.", "pause_turn corresponde a herramientas del lado del servidor que alcanzan su límite de iteraciones; no es una señal de confirmación del usuario y no se produce cuando solo se usan herramientas del cliente.")},
      [GUIDE, DOCS_STOP]),

    q(4, "sc-4", "intermediate", ["k3"],
      ("You are building an assistant that answers engineers' open-ended questions about an unfamiliar legacy codebase (\"Where is the retry policy configured, and who calls it?\"). A colleague proposes a fixed pipeline: always Grep, then Read the first match, then answer. What is the best design?",
       "Estás construyendo un asistente que responde preguntas abiertas de ingenieros sobre una base de código heredada y desconocida («¿Dónde se configura la política de reintentos y quién la invoca?»). Un colega propone un pipeline fijo: siempre Grep, después Read de la primera coincidencia y después responder. ¿Cuál es el mejor diseño?"),
      [("a", "Keep the fixed pipeline, because a predictable sequence of tool calls is easier to test and is therefore more reliable than letting the model choose.", "Mantener el pipeline fijo, porque una secuencia predecible de llamadas es más fácil de probar y, por tanto, más fiable que dejar que el modelo elija."),
       ("b", "Use a decision tree that maps keywords found in the question to a predefined list of files or directories that the agent should read first.", "Usar un árbol de decisión que asigne las palabras clave de la pregunta a una lista predefinida de archivos o directorios que el agente debe leer en primer lugar."),
       ("c", "Run Grep, Glob and Read in parallel on every iteration, so that the model always has complete information before it decides anything.", "Ejecutar Grep, Glob y Read en paralelo en cada iteración, para que el modelo tenga siempre información completa antes de decidir nada."),
       ("d", "Use a model-driven loop: give the agent search and read tools with clear descriptions, and let it choose each next step from what it has found.", "Usar un bucle dirigido por el modelo: dar al agente herramientas de búsqueda y lectura con descripciones claras y dejar que elija cada paso según lo que encuentre.")],
      ["d"],
      ("The path through an unfamiliar codebase depends on intermediate findings: the first match may be a test, and the code that calls the function lives in other files. Model-driven decision-making lets the agent adapt each step to the results, which a fixed sequence cannot do.",
       "El recorrido por una base de código desconocida depende de los hallazgos intermedios: la primera coincidencia puede ser una prueba, y el código que invoca la función está en otros archivos. La decisión dirigida por el modelo permite adaptar cada paso a los resultados, algo que una secuencia fija no puede hacer."),
      {"a": ("Predictability is valuable when the steps are known in advance; here they are not, so the fixed path often reads the wrong file and answers from it.", "La previsibilidad es valiosa cuando los pasos se conocen de antemano; aquí no es así, y la ruta fija suele leer el archivo equivocado y responder a partir de él."),
       "b": ("A keyword decision tree hard-codes guesses about where things live; it breaks on any question its author did not anticipate.", "Un árbol de decisión por palabras clave codifica suposiciones sobre dónde está cada cosa; falla ante cualquier pregunta que su autor no previó."),
       "c": ("Running every tool on every turn is still a fixed sequence: it wastes tokens and floods the context with irrelevant output instead of adapting to findings.", "Ejecutar todas las herramientas en cada turno sigue siendo una secuencia fija: desperdicia tokens y llena el contexto de salidas irrelevantes en lugar de adaptarse a los hallazgos.")},
      [GUIDE]),

    q(5, "sc-1", "intermediate", ["k3"],
      ("Every night your support platform must process refund confirmations in exactly the same order for auditors: extract the fields, validate them against policy, then write an audit record. The steps never change. Which approach fits best?",
       "Cada noche tu plataforma de soporte debe procesar confirmaciones de reembolso exactamente en el mismo orden para los auditores: extraer los campos, validarlos frente a la política y después escribir un registro de auditoría. Los pasos nunca cambian. ¿Qué enfoque encaja mejor?"),
      [("a", "A fixed, code-defined sequence, using the model inside individual steps (for example, extraction) where judgement is needed.", "Una secuencia fija definida en el código, usando el modelo dentro de pasos concretos (por ejemplo, la extracción) donde se necesita criterio."),
       ("b", "An autonomous agentic loop with the three tools, whose system prompt instructs it, with examples, to always call them in this exact order.", "Un bucle agéntico autónomo con las tres herramientas, cuyo prompt de sistema le indica, con ejemplos, llamarlas siempre en este orden exacto."),
       ("c", "An autonomous loop with an iteration limit of three, so that it can make exactly three tool calls and then stop.", "Un bucle autónomo con un límite de tres iteraciones, para que haga exactamente tres llamadas a herramientas y se detenga."),
       ("d", "An autonomous loop that logs whichever order the model chooses, so that auditors can review the sequence afterwards.", "Un bucle autónomo que registre el orden que elija el modelo, para que los auditores revisen la secuencia después.")],
      ["a"],
      ("When the path is known and must be guaranteed, a pre-configured workflow is the proportionate design: the code fixes the order deterministically and the model adds value inside the steps. Model-driven loops pay off when the next step depends on what is discovered.",
       "Cuando la ruta se conoce y debe garantizarse, un flujo preconfigurado es el diseño proporcionado: el código fija el orden de forma determinista y el modelo aporta valor dentro de los pasos. Los bucles dirigidos por el modelo compensan cuando el siguiente paso depende de lo que se descubre."),
      {"b": ("A prompt instruction is probabilistic; when the order is a hard requirement, it should be enforced in code rather than requested.", "Una instrucción en el prompt es probabilística; cuando el orden es un requisito estricto, debe imponerse en el código en lugar de solicitarse."),
       "c": ("An iteration limit restricts how many calls happen, not which ones or in what order; it does not guarantee the sequence.", "Un límite de iteraciones restringe cuántas llamadas ocurren, no cuáles ni en qué orden; no garantiza la secuencia."),
       "d": ("Logging detects deviations after the fact; the requirement is to prevent them.", "Registrar detecta las desviaciones a posteriori; el requisito es evitarlas.")},
      [GUIDE]),

    q(6, "sc-3", "advanced", ["s3"],
      ("A teammate's research coordinator runs `while \"FINAL ANSWER\" not in text and i < 5:` and returns `text` after the loop. Which TWO statements identify real problems with this design? (Select 2.)",
       "El coordinador de investigación de un compañero ejecuta `while \"FINAL ANSWER\" not in text and i < 5:` y devuelve `text` al salir del bucle. ¿Qué DOS afirmaciones identifican problemas reales de este diseño? (Selecciona 2.)"),
      [("a", "Termination depends on a natural-language marker, which the model may omit, paraphrase or write in the middle of the task.", "La terminación depende de un marcador en lenguaje natural, que el modelo puede omitir, parafrasear o escribir a mitad de la tarea."),
       ("b", "The marker check is too strict: it should be case-insensitive and also accept common variants such as \"Final answer:\".", "La comprobación del marcador es demasiado estricta: debería ignorar mayúsculas y aceptar variantes habituales como «Final answer:»."),
       ("c", "The limit of 5 is too low for research tasks; raising it to 50 would let long investigations finish normally.", "El límite de 5 es demasiado bajo para tareas de investigación; subirlo a 50 permitiría que las investigaciones largas terminaran con normalidad."),
       ("d", "The limit acts as the primary stopping rule: when it is reached, partial text is returned as if it were the finished answer.", "El límite actúa como regla principal de parada: cuando se alcanza, el texto parcial se devuelve como si fuera la respuesta terminada."),
       ("e", "The coordinator should configure \"FINAL ANSWER\" as a stop_sequence and end the loop when stop_reason is \"stop_sequence\".", "El coordinador debería configurar «FINAL ANSWER» como stop_sequence y terminar el bucle cuando stop_reason sea \"stop_sequence\".")],
      ["a", "d"],
      ("Both conditions replace the real termination signal. The loop should continue on \"tool_use\" and stop on \"end_turn\". A ceiling may still exist as a safeguard, but reaching it must produce an explicit non-success outcome (for example, escalation), never a silently partial answer.",
       "Ambas condiciones sustituyen a la señal real de terminación. El bucle debería continuar con \"tool_use\" y detenerse con \"end_turn\". Puede seguir existiendo un tope como salvaguarda, pero alcanzarlo debe producir un resultado explícito de no éxito (por ejemplo, escalamiento), nunca una respuesta parcial silenciosa."),
      {"b": ("Making the text match more tolerant keeps the same anti-pattern: termination still depends on how the model happens to phrase things.", "Hacer más tolerante la coincidencia de texto mantiene el mismo antipatrón: la terminación sigue dependiendo de cómo redacte el modelo."),
       "c": ("Any fixed number is either too low for some task or, when reached, still returns mid-task text as an answer; the size of the cap is not the problem.", "Cualquier número fijo es demasiado bajo para alguna tarea o, al alcanzarse, sigue devolviendo texto a mitad de tarea como respuesta; el problema no es el tamaño del tope."),
       "e": ("A stop sequence is still a textual convention: it cuts generation when the phrase appears, possibly before the work is done, and it does not express that the task is complete.", "Una secuencia de parada sigue siendo una convención textual: corta la generación cuando aparece la frase, quizá antes de terminar el trabajo, y no expresa que la tarea esté completa.")},
      [GUIDE]),

    q(7, "sc-4", "advanced", ["s3"],
      ("Finance asks your platform team to make sure no developer-productivity agent can run up unbounded cost if a run goes wrong. Which design best meets this without harming correct runs?",
       "Finanzas pide al equipo de plataforma asegurar que ningún agente de productividad para desarrolladores pueda generar un costo ilimitado si una ejecución falla. ¿Qué diseño lo consigue mejor sin perjudicar las ejecuciones correctas?"),
      [("a", "Replace the stop_reason check with a fixed limit of 10 iterations for every task, so that no run can ever exceed a known maximum number of model calls.", "Sustituir la comprobación de stop_reason por un límite fijo de 10 iteraciones para todas las tareas, de modo que ninguna ejecución supere un número máximo conocido de llamadas al modelo."),
       ("b", "Instruct the model in the system prompt to finish within ten tool calls and to summarise its progress if it cannot, and trust it to respect that budget.", "Indicar al modelo en el prompt de sistema que termine en un máximo de diez llamadas a herramientas y que resuma su avance si no puede, y confiar en que respete ese presupuesto."),
       ("c", "Keep \"end_turn\" as the termination condition and add call, token and time budgets that, when exceeded, end the run with an explicit escalation status.", "Mantener \"end_turn\" como condición de terminación y agregar presupuestos de llamadas, tokens y tiempo que, al superarse, terminen la ejecución con un estado explícito de escalamiento."),
       ("d", "Add call, token and time budgets and, when one is exceeded, return the most recent assistant text to the developer as the final result of the run.", "Agregar presupuestos de llamadas, tokens y tiempo y, cuando se supere alguno, devolver al desarrollador el texto más reciente del asistente como resultado final de la ejecución.")],
      ["c"],
      ("Safeguards and termination are different concerns. Healthy runs still end on \"end_turn\"; budgets act as a circuit breaker that guarantees cost control and surfaces the failure explicitly, with the transcript kept, so a person or system can take over.",
       "Las salvaguardas y la terminación son responsabilidades distintas. Las ejecuciones sanas siguen terminando con \"end_turn\"; los presupuestos actúan como disyuntor (circuit breaker) que garantiza el control del costo y hace visible el fallo, conservando la transcripción, para que una persona o un sistema tome el relevo."),
      {"a": ("A fixed cap as the primary stop truncates legitimate long tasks and lets short broken ones look successful.", "Un tope fijo como parada principal trunca tareas largas legítimas y hace que tareas cortas con errores parezcan exitosas."),
       "b": ("A prompt instruction is probabilistic; finance needs a guarantee, which only code can provide.", "Una instrucción en el prompt es probabilística; finanzas necesita una garantía, y solo el código puede darla."),
       "d": ("Presenting partial work as a result hides the failure; the safeguard must produce a distinct, visible outcome.", "Presentar trabajo parcial como resultado oculta el fallo; la salvaguarda debe producir un resultado distinto y visible.")},
      [GUIDE]),

    q(8, "sc-1", "intermediate", ["s2"],
      ("One response from your support agent contains two tool_use blocks, `get_customer` and `lookup_order`, with stop_reason \"tool_use\". How should the loop send the results back?",
       "Una respuesta de tu agente de soporte contiene dos bloques tool_use, `get_customer` y `lookup_order`, con stop_reason \"tool_use\". ¿Cómo debe devolver el bucle los resultados?"),
      [("a", "Execute only the first tool and return its result; the model will request the second tool again in its next turn if it still needs it.", "Ejecutar solo la primera herramienta y devolver su resultado; el modelo volverá a pedir la segunda en su siguiente turno si todavía la necesita."),
       ("b", "Send two consecutive user messages, one per tool result, in the order in which the tools finished executing.", "Enviar dos mensajes de usuario consecutivos, uno por resultado, en el orden en que terminaron de ejecutarse las herramientas."),
       ("c", "Concatenate both outputs into a single text block that describes what each tool returned, so the model reads one summary.", "Concatenar ambas salidas en un único bloque de texto que describa lo que devolvió cada herramienta, para que el modelo lea un solo resumen."),
       ("d", "Send one user message with two tool_result blocks, each carrying the tool_use_id of its call, before any other content.", "Enviar un único mensaje de usuario con dos bloques tool_result, cada uno con el tool_use_id de su llamada, antes de cualquier otro contenido.")],
      ["d"],
      ("Parallel tool calls are answered together: one tool_result per tool_use, paired by tool_use_id, all in the next user message and placed first in its content. This is the documented pattern.",
       "Las llamadas paralelas se responden juntas: un tool_result por cada tool_use, emparejados por tool_use_id, todos en el siguiente mensaje de usuario y colocados al principio de su contenido. Es el patrón documentado."),
      {"a": ("Every tool_use requires a matching tool_result in the next turn; leaving one unanswered makes the request invalid.", "Cada tool_use requiere un tool_result correspondiente en el siguiente turno; dejar uno sin respuesta hace que la solicitud sea inválida."),
       "b": ("The API merges consecutive user turns, so this may be accepted, but the documentation warns that splitting results across messages teaches the model to avoid parallel calls. Returning them together is the documented pattern.", "La API combina los turnos de usuario consecutivos, así que puede aceptarse, pero la documentación advierte que repartir los resultados en varios mensajes enseña al modelo a evitar las llamadas paralelas. Devolverlos juntos es el patrón documentado."),
       "c": ("Plain text without tool_result blocks leaves both tool_use blocks unanswered, which the API rejects, and it loses the link between each call and its output.", "Un texto plano sin bloques tool_result deja sin respuesta ambos tool_use, lo que la API rechaza, y pierde el vínculo entre cada llamada y su salida.")},
      [GUIDE, DOCS_PARALLEL, DOCS_TOOLS, DOCS_MESSAGES], basis="guide+docs"),

    q(9, "sc-3", "intermediate", ["s2"],
      ("In your research system, a document-analysis subagent calls a parse_pdf tool. On some damaged files the parser raises an exception that nothing catches, and the whole run crashes. Within the agentic loop, what is the best way to handle it?",
       "En tu sistema de investigación, un subagente de análisis de documentos llama a una herramienta parse_pdf. Con algunos archivos dañados el parser lanza una excepción que nadie captura, y toda la ejecución falla. Dentro del bucle agéntico, ¿cuál es la mejor manera de gestionarlo?"),
      [("a", "Catch the exception and return a tool_result with is_error set to true and a message saying which file failed and why, so the model can decide how to proceed.", "Capturar la excepción y devolver un tool_result con is_error en true y un mensaje que diga qué archivo falló y por qué, para que el modelo decida cómo seguir."),
       ("b", "Catch the exception and retry silently up to ten times inside the loop, adding nothing to the conversation unless one of the attempts succeeds.", "Capturar la excepción y reintentar en silencio hasta diez veces dentro del bucle, sin agregar nada a la conversación salvo que alguno de los intentos tenga éxito."),
       ("c", "Skip the tool_result for the failed call and send results only for the calls that succeeded, so the model is not distracted by files that cannot be read.", "Omitir el tool_result de la llamada fallida y enviar solo los resultados de las llamadas exitosas, para no distraer al modelo con archivos ilegibles."),
       ("d", "End the loop at the first parser exception and ask the user to supply clean copies of all the documents before the research is started again.", "Terminar el bucle ante la primera excepción del parser y pedir al usuario copias sanas de todos los documentos antes de volver a iniciar la investigación.")],
      ["a"],
      ("A failing tool does not have to end the run. Communicating the failure as a tool_result with is_error keeps the request valid and gives the model the information it needs to try another way of reading the file, continue with other documents or report the gap.",
       "Un fallo de una herramienta no tiene por qué terminar la ejecución. Comunicarlo como tool_result con is_error mantiene la solicitud válida y da al modelo la información necesaria para probar otra forma de leer el archivo, seguir con otros documentos o informar la carencia."),
      {"b": ("A damaged file is likely to fail the same way every time. Silent retries spend time, hide the failure from the model and still leave the last exception to be handled.", "Es probable que un archivo dañado falle igual cada vez. Los reintentos silenciosos gastan tiempo, ocultan el fallo al modelo y dejan sin resolver la última excepción."),
       "c": ("Every tool_use needs a matching tool_result, including failed ones; omitting it makes the next request invalid.", "Cada tool_use necesita su tool_result, también los fallidos; omitirlo invalida la siguiente solicitud."),
       "d": ("Ending the whole run on one recoverable failure discards the possibility of recovery and all progress so far.", "Terminar toda la ejecución por un fallo recuperable descarta la posibilidad de recuperarse y todo el avance logrado.")},
      [GUIDE, DOCS_TOOLS], basis="guide+docs"),

    q(10, "sc-1", "advanced", ["k1"],
       ("Logs show rare responses with stop_reason \"max_tokens\" whose last block is an incomplete tool_use. Your loop treats every stop_reason other than \"end_turn\" as a tool request and executes it, which occasionally sends malformed refund calls. What should the loop do?",
        "Los registros muestran respuestas poco frecuentes con stop_reason \"max_tokens\" cuyo último bloque es un tool_use incompleto. Tu bucle trata cualquier stop_reason distinto de \"end_turn\" como una solicitud de herramienta y la ejecuta, lo que ocasionalmente envía llamadas de reembolso mal formadas. ¿Qué debe hacer el bucle?"),
       [("a", "Treat \"max_tokens\" like \"end_turn\" and return whatever text the response contains, logging the truncation for later analysis.", "Tratar \"max_tokens\" como \"end_turn\" y devolver el texto que contenga la respuesta, registrando el truncamiento para analizarlo después."),
        ("b", "Handle \"max_tokens\" explicitly: never execute the truncated call; retry the request with a higher max_tokens, or escalate at a ceiling.", "Gestionar \"max_tokens\" de forma explícita: no ejecutar nunca la llamada truncada; reintentar con un max_tokens mayor, o escalar al llegar a un tope."),
        ("c", "Repair the partial JSON input by filling the missing fields with safe default values taken from the order record, then execute the call as usual.", "Reparar la entrada JSON parcial completando los campos que faltan con valores predeterminados seguros tomados del pedido y después ejecutar la llamada como siempre."),
        ("d", "Execute the call only if its truncated JSON input still parses and passes the tool's schema validation; otherwise drop it.", "Ejecutar la llamada solo si su entrada JSON truncada todavía se puede interpretar y supera la validación del esquema de la herramienta; si no, descartarla.")],
       ["b"],
       ("Only \"tool_use\" means that tool calls are complete and ready to run. A \"max_tokens\" stop means the output was cut off; the documented remedy for a truncated tool_use is to retry with more room. A production loop handles each stop_reason deliberately instead of using a catch-all branch.",
        "Solo \"tool_use\" significa que las llamadas están completas y listas para ejecutarse. Una parada por \"max_tokens\" significa que la salida se cortó; el remedio documentado para un tool_use truncado es reintentar con más espacio. Un bucle de producción gestiona cada stop_reason de forma deliberada, en lugar de usar una rama genérica."),
       {"a": ("The response is incomplete; returning it as an answer hides the truncation and loses the pending action.", "La respuesta está incompleta; devolverla como respuesta oculta el truncamiento y pierde la acción pendiente."),
        "c": ("Inventing missing arguments for a financial operation is dangerous; truncated input must never be executed.", "Inventar argumentos faltantes para una operación financiera es peligroso; una entrada truncada nunca debe ejecutarse."),
        "d": ("A truncated input can be syntactically valid yet incomplete (for example, a missing optional field or a shortened amount string); validity does not prove it is what the model intended, so it must not run.", "Una entrada truncada puede ser sintácticamente válida y aun así incompleta (por ejemplo, sin un campo opcional o con un monto recortado); que sea válida no prueba que sea lo que el modelo pretendía, así que no debe ejecutarse.")},
       [GUIDE, DOCS_STOP], basis="docs"),

    q(11, "sc-4", "basic", ["k1"],
       ("Your agent is built on the Messages API with a custom `run_tests` tool. A response arrives with stop_reason \"tool_use\" and a tool_use block for `run_tests`. Who executes the tests?",
        "Tu agente está construido sobre la Messages API con una herramienta personalizada `run_tests`. Llega una respuesta con stop_reason \"tool_use\" y un bloque tool_use para `run_tests`. ¿Quién ejecuta las pruebas?"),
       [("a", "Claude, which ran the tests in a sandbox on Anthropic's servers and included their output in the tool_use block of the response.", "Claude, que ejecutó las pruebas en un entorno aislado de los servidores de Anthropic e incluyó su salida en el bloque tool_use de la respuesta."),
        ("b", "The Messages API, which runs registered tools automatically and appends their output to the conversation before the next response.", "La Messages API, que ejecuta automáticamente las herramientas registradas y agrega su salida a la conversación antes de la siguiente respuesta."),
        ("c", "Your application, which runs `run_tests` with the given input and sends the output back as a tool_result in the next request.", "Tu aplicación, que ejecuta `run_tests` con la entrada indicada y devuelve la salida como tool_result en la siguiente solicitud."),
        ("d", "Nobody yet: the model has predicted the likely test output, and your code only needs to confirm it before continuing.", "Nadie todavía: el modelo predijo la salida probable de las pruebas, y tu código solo tiene que confirmarla antes de continuar.")],
       ["c"],
       ("With user-defined (client) tools, the model only requests the call. Your code executes it and returns the result; that round trip is exactly what the agentic loop implements.",
        "Con herramientas definidas por el usuario (del cliente), el modelo solo solicita la llamada. Tu código la ejecuta y devuelve el resultado; ese viaje de ida y vuelta es exactamente lo que implementa el bucle agéntico."),
       {"a": ("Client tools are never executed by the model; only Anthropic-hosted server tools run on Anthropic's side, and a tool_use block carries the request, not a result.", "El modelo nunca ejecuta las herramientas del cliente; solo las herramientas de servidor alojadas por Anthropic se ejecutan de su lado, y un bloque tool_use contiene la solicitud, no un resultado."),
        "b": ("The Messages API does not run your functions; it only returns the request for a call.", "La Messages API no ejecuta tus funciones; solo devuelve la solicitud de llamada."),
        "d": ("A tool_use block contains the tool name and input, not its result. Treating a guess as output would be a hallucination.", "Un bloque tool_use contiene el nombre y la entrada de la herramienta, no su resultado. Tratar una suposición como salida sería una alucinación.")},
       [GUIDE, DOCS_TOOLS], basis="guide+docs"),

    q(12, "sc-3", "advanced", ["s2"],
       ("After a refactor that trims the oldest messages to save tokens, your research agent occasionally gets HTTP 400 errors saying some tool_use ids have no tool_result. Which TWO changes address this? (Select 2.)",
        "Tras una refactorización que recorta los mensajes más antiguos para ahorrar tokens, tu agente de investigación recibe ocasionalmente errores HTTP 400 que indican que algunos ids de tool_use no tienen tool_result. ¿Qué DOS cambios lo resuelven? (Selecciona 2.)"),
       [("a", "Trim by token count but always keep the most recent N messages, so that the latest context and tool results always survive.", "Recortar por número de tokens pero conservar siempre los N mensajes más recientes, para que el contexto y los resultados más recientes sobrevivan."),
        ("b", "Delete tool_result blocks from the history once the model has seen them, keeping only the tool_use blocks as a record.", "Eliminar del historial los bloques tool_result una vez que el modelo los ha visto, conservando solo los bloques tool_use como registro."),
        ("c", "Trim only at exchange boundaries, so each assistant tool_use turn is kept or removed together with its tool_result turn.", "Recortar solo en los límites de cada intercambio, de modo que cada turno con tool_use se conserve o elimine junto con su turno tool_result."),
        ("d", "Add a pre-send check, covered by tests, that every tool_use has a matching tool_result in the next user turn.", "Agregar una comprobación previa al envío, cubierta por pruebas, de que cada tool_use tiene su tool_result en el siguiente turno de usuario."),
        ("e", "Catch the 400 and retry the same request once, because trimming happens at slightly different points on each attempt.", "Capturar el 400 y reintentar una vez la misma solicitud, porque el recorte ocurre en puntos ligeramente distintos en cada intento.")],
       ["c", "d"],
       ("The error means trimming broke the tool_use/tool_result pairing. Trimming whole exchanges preserves the contract, and a validated invariant (with tests) catches any future history-editing bug before it reaches the API.",
        "El error indica que el recorte rompió el emparejamiento entre tool_use y tool_result. Recortar intercambios completos preserva el contrato, y un invariante validado (con pruebas) detecta cualquier error futuro de edición del historial antes de llegar a la API."),
       {"a": ("A boundary set by message count can still fall between an assistant tool_use turn and its tool_result turn, so the error remains.", "Un límite fijado por número de mensajes puede seguir cayendo entre un turno con tool_use y su turno tool_result, así que el error persiste."),
        "b": ("Removing results while keeping their tool_use blocks creates exactly the unpaired ids that cause the error.", "Eliminar los resultados conservando sus tool_use crea precisamente los ids sin pareja que provocan el error."),
        "e": ("The trimming is deterministic for the same history; retrying the identical request produces the identical error and only hides the bug.", "El recorte es determinista para un mismo historial; reintentar la misma solicitud produce el mismo error y solo oculta el fallo.")},
       [GUIDE, DOCS_TOOLS], basis="guide+docs"),

    q(13, "sc-4", "intermediate", ["k2", "s2"],
       ("To keep the history short, a teammate now appends the assistant turn as `{\"role\": \"assistant\", \"content\": \"\".join(b.text for b in response.content if b.type == \"text\")}` before sending the tool results. Since the change, every request that follows a tool call is rejected with HTTP 400. What is the correct fix?",
        "Para acortar el historial, un compañero ahora agrega el turno del asistente como `{\"role\": \"assistant\", \"content\": \"\".join(b.text for b in response.content if b.type == \"text\")}` antes de enviar los resultados de las herramientas. Desde el cambio, toda solicitud posterior a una llamada a herramienta se rechaza con HTTP 400. ¿Cuál es la corrección adecuada?"),
       [("a", "Append `response.content` unchanged, with every block in order (text, tool_use and any thinking blocks), and then the user turn with the results.", "Agregar `response.content` sin cambios, con todos los bloques en orden (texto, tool_use y cualquier bloque thinking), y después el turno de usuario con los resultados."),
        ("b", "Keep the text-only assistant turn, but send the tool outputs as plain text in the next user turn, so that no tool_use reference is needed at all.", "Mantener el turno del asistente solo con texto, pero enviar las salidas como texto plano en el siguiente turno de usuario, para que no haga falta ninguna referencia a tool_use."),
        ("c", "Append only the tool_use blocks of the response and drop its text and thinking blocks, which are not needed for the next step.", "Agregar solo los bloques tool_use de la respuesta y descartar sus bloques de texto y thinking, que no son necesarios para el siguiente paso."),
        ("d", "Move the tool results into the system prompt of the next request, where they do not need to be paired with any assistant turn.", "Trasladar los resultados al prompt de sistema de la siguiente solicitud, donde no necesitan emparejarse con ningún turno del asistente.")],
       ["a"],
       ("Each tool_result must refer to a tool_use in the preceding assistant turn, and the model reasons from its own previous turn. Appending the response content exactly as returned keeps the pairing valid and preserves blocks, such as thinking, that current models expect to receive back unchanged.",
        "Cada tool_result debe referirse a un tool_use del turno anterior del asistente, y el modelo razona a partir de su propio turno previo. Agregar el contenido de la respuesta tal como se recibió mantiene válido el emparejamiento y conserva bloques, como thinking, que los modelos actuales esperan recibir de vuelta sin cambios."),
       {"b": ("Plain text avoids the error but breaks the tool protocol: the model loses the structured link between its calls and their results, and the conversation no longer reflects what happened.", "El texto plano evita el error pero rompe el protocolo de herramientas: el modelo pierde el vínculo estructurado entre sus llamadas y los resultados, y la conversación deja de reflejar lo que ocurrió."),
        "c": ("Dropping blocks edits the model's turn: thinking blocks must be passed back unchanged, and removing text loses context the model relied on.", "Descartar bloques edita el turno del modelo: los bloques thinking deben reenviarse sin cambios, y eliminar el texto pierde contexto en el que se apoyaba el modelo."),
        "d": ("The system prompt is not where tool results belong; it breaks the tool_use/tool_result pairing and changes the cached prefix on every iteration.", "El prompt de sistema no es el lugar de los resultados; rompe el emparejamiento entre tool_use y tool_result y cambia el prefijo en caché en cada iteración.")},
       [GUIDE, DOCS_TOOLS], basis="guide+docs"),

    q(14, "sc-1", "advanced", ["k3"],
       ("Your support agent must handle very varied customer requests, but a refund may never be issued without a verified customer ID, and refunds above $500 always need a human. Which architecture best fits these requirements?",
        "Tu agente de soporte debe atender solicitudes de clientes muy variadas, pero nunca puede emitirse un reembolso sin un id de cliente verificado, y los reembolsos de más de 500 USD siempre requieren a una persona. ¿Qué arquitectura se ajusta mejor a estos requisitos?"),
       [("a", "A fully pre-configured decision tree that maps each request category to a fixed sequence of tool calls, so the refund rules are always applied.", "Un árbol de decisión totalmente preconfigurado que asigne cada categoría de solicitud a una secuencia fija de llamadas, para que las reglas de reembolso se apliquen siempre."),
        ("b", "A model-driven loop for every request, plus a nightly audit that reverses any refund issued without verification or the required human.", "Un bucle dirigido por el modelo para toda solicitud, más una auditoría nocturna que revierta los reembolsos emitidos sin verificación o sin la persona requerida."),
        ("c", "A model-driven loop for investigating requests, plus code that blocks the refund tool until identity is verified and routes refunds over $500 to a human.", "Un bucle dirigido por el modelo para investigar las solicitudes, más código que bloquee la herramienta de reembolso hasta verificar la identidad y derive a una persona los de más de 500 USD."),
        ("d", "A larger model run at a lower temperature, with both refund rules in its system prompt, so that it departs from them far less often.", "Un modelo más grande ejecutado con una temperatura más baja y con ambas reglas de reembolso en su prompt de sistema, para que se aparte de esas reglas con mucha menos frecuencia.")],
       ["c"],
       ("The requests are open-ended, which calls for model-driven decisions, while the two rules are hard requirements, which call for deterministic enforcement. A hybrid gives both: the loop adapts to each case, and code guarantees the order and the threshold (patterns developed in TS 1.4 and 1.5).",
        "Las solicitudes son abiertas, lo que pide decisiones dirigidas por el modelo, mientras que las dos reglas son requisitos estrictos, lo que pide una imposición determinista. Un híbrido ofrece ambas cosas: el bucle se adapta a cada caso y el código garantiza el orden y el umbral (patrones que se desarrollan en los TS 1.4 y 1.5)."),
       {"a": ("A fixed tree enforces the rules but cannot handle the variety of requests; anything its designers did not anticipate falls through.", "Un árbol fijo impone las reglas, pero no puede manejar la variedad de solicitudes; todo lo que sus diseñadores no previeron queda sin cubrir."),
        "b": ("An audit acts after the money has moved: the unverified refund is still issued, and reversing it may fail or harm the customer. The rule has to block the call.", "Una auditoría actúa cuando el dinero ya se movió: el reembolso sin verificar se emite igual, y revertirlo puede fallar o perjudicar al cliente. La regla debe bloquear la llamada."),
        "d": ("A larger model and a lower temperature may lower how often it deviates, but the rules still rest on the model following its prompt, with no guarantee.", "Un modelo más grande y una temperatura más baja pueden reducir la frecuencia de las desviaciones, pero las reglas siguen dependiendo de que el modelo obedezca su prompt, sin garantía.")},
       [GUIDE, {"source": "guide", "ref": "CCAR-F Exam Guide v1.1, TS 1.4 (enforcement, related)", "pages": "7"}],
       extra_ts=("ts-1.4",)),
]


def new_hash(item: dict) -> str:
    """Hash of the reviewable content; any edit invalidates earlier reviews."""
    import hashlib
    keys = ("question_en", "question_es", "options", "correct_option_ids", "explanation_en", "explanation_es",
            "distractor_explanations", "scenario_id", "task_statement_ids", "ks_ids", "difficulty")
    return hashlib.sha256(json.dumps({k: item[k] for k in keys}, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]


def merge_into_bank(questions: list[dict], scope: dict) -> int:
    """Merge one unit's questions into questions.json, preserving reviews (if content is
    unchanged) and appending a metadata_log entry for every scope change."""
    existing = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {"schema_version": 1, "questions": []}
    keep = {x["question_id"]: x for x in existing["questions"]}
    ours = {x["question_id"] for x in questions}
    merged = [x for x in existing["questions"] if x["question_id"] not in ours]
    today = __import__("datetime").date.today().isoformat()
    for new in questions:
        new["content_hash"] = new_hash(new)
        old = keep.get(new["question_id"])
        if old and old.get("content_hash") == new_hash(new):  # preserve review progress only if unchanged
            new["review_status"], new["review_log"] = old["review_status"], old["review_log"]
        new["metadata_log"] = list(old.get("metadata_log", [])) if old else []
        before = {k: (old or {}).get(k) for k in ("scope", "simulator_eligible")}
        after = {k: new[k] for k in ("scope", "simulator_eligible")}
        if before != after:
            new["metadata_log"].append({
                "date": today, "change": {k: [before[k], after[k]] for k in after if before[k] != after[k]},
                "reason": scope.get(new["question_id"], ("exam-core", ""))[1] or "Initial classification: within the guide's TS scope.",
                "checks": {"automated": "pending", "agent": "pending"}})
        merged.append(new)
    merged.sort(key=lambda x: x["question_id"])
    OUT.write_text(json.dumps({"schema_version": 1, "questions": merged}, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return len(merged)


def main() -> None:
    n = merge_into_bank(QUESTIONS, SCOPE)
    print(f"wrote {n} questions to {OUT.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
