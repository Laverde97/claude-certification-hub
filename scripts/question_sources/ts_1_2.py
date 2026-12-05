"""Authoring source for the original TS 1.2 practice questions (EN/ES).

    python3 scripts/question_sources/ts_1_2.py
Reuses the review-preserving merge from ts_1_1.py (same content_hash and metadata rules).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ts_1_1 import merge_into_bank  # noqa: E402

GUIDE = {"source": "guide", "ref": "CCAR-F Exam Guide v1.1, TS 1.2", "pages": "5–6"}
DOCS_SUBAGENTS = {"source": "docs", "ref": "Subagents in the Agent SDK", "url": "https://code.claude.com/docs/en/agent-sdk/subagents", "consulted": "2026-11-25"}
SCOPE: dict = {}  # all TS 1.2 questions are within the guide's scope (exam-core)


def q(n, scenario, difficulty, ks, stem, options, correct, explanation, distractors, refs, basis="guide"):
    return {
        "question_id": f"q-{n:04d}", "certification_id": "ccar-f", "scenario_id": scenario, "domain_id": "d1",
        "task_statement_ids": ["ts-1.2"], "ks_ids": ks, "difficulty": difficulty,
        "question_type": "multiple" if len(correct) > 1 else "single", "selection_count": len(correct),
        "question_en": stem[0], "question_es": stem[1],
        "options": [{"id": oid, "text_en": en, "text_es": es} for oid, en, es in options],
        "correct_option_ids": correct, "explanation_en": explanation[0], "explanation_es": explanation[1],
        "distractor_explanations": {k: {"en": v[0], "es": v[1]} for k, v in distractors.items()},
        "source_references": refs, "content_basis": basis,
        "scope": SCOPE.get(f"q-{n:04d}", ("exam-core", ""))[0],
        "simulator_eligible": SCOPE.get(f"q-{n:04d}", ("exam-core", ""))[0] == "exam-core",
        "review_status": "draft", "review_log": [], "metadata_log": [],
    }


QUESTIONS = [
    q(15, "sc-3", "basic", ["k1"],
      ("In your research system, the web-search subagent finishes and you consider sending its results straight to the report-writing subagent to save one step. Under the hub-and-spoke pattern, how should the results travel?",
       "En tu sistema de investigación, el subagente de búsqueda web termina y estás considerando enviar sus resultados directamente al subagente que redacta el informe para ahorrar un paso. Con el patrón hub-and-spoke, ¿cómo deben viajar los resultados?"),
      [("a", "Directly from the search subagent to the report subagent, since that removes a hop and the coordinator only needs the final report.", "Directamente del subagente de búsqueda al de informes, porque así se elimina un salto y el coordinador solo necesita el informe final."),
       ("b", "Back to the coordinator, which checks them, logs them and decides what the report subagent receives in its task.", "De vuelta al coordinador, que los revisa, los registra y decide qué recibe el subagente de informes en su tarea."),
       ("c", "Into a shared memory store that every subagent reads automatically at the start of its own run, without involving the coordinator.", "A un almacén de memoria compartida que cada subagente lee automáticamente al iniciar su propia ejecución, sin pasar por el coordinador."),
       ("d", "Through a message queue that subagents subscribe to, so that any subagent can consume results as soon as they are published.", "A través de una cola de mensajes a la que se suscriben los subagentes, para que cualquiera consuma los resultados en cuanto se publican.")],
      ["b"],
      ("In hub-and-spoke, the coordinator manages all communication between subagents. Routing results through it keeps the flow observable, applies one error-handling policy, and lets the coordinator control exactly what each subagent receives.",
       "En hub-and-spoke, el coordinador gestiona toda la comunicación entre subagentes. Enrutar los resultados a través de él mantiene el flujo observable, aplica una única política de manejo de errores y le permite controlar exactamente lo que recibe cada subagente."),
      {"a": ("Peer-to-peer handoffs bypass the coordinator, which loses visibility and control over what passed and cannot handle failures consistently.", "Los traspasos entre pares evitan al coordinador, que pierde visibilidad y control sobre lo que se transmitió y no puede manejar los fallos de forma coherente."),
       "c": ("By default, subagents have isolated contexts and no shared memory that they read automatically; a store read implicitly would also hide the data flow from the coordinator.", "Por defecto, los subagentes tienen contextos aislados y ninguna memoria compartida que lean automáticamente; un almacén leído de forma implícita también ocultaría el flujo de datos al coordinador."),
       "d": ("A publish-subscribe bus is another form of direct communication between subagents; the coordinator no longer decides or observes what each one receives.", "Un bus de publicación y suscripción es otra forma de comunicación directa entre subagentes; el coordinador deja de decidir y observar lo que recibe cada uno.")},
      [GUIDE]),

    q(16, "sc-3", "intermediate", ["k1", "s4"],
      ("A report is missing statistics that the analysis subagent says it produced. The subagents currently pass data to each other directly, and nobody can tell where the numbers were lost. Which change best addresses this class of problem?",
       "A un informe le faltan estadísticas que el subagente de análisis afirma haber producido. Hoy los subagentes se pasan datos directamente entre sí, y nadie puede saber dónde se perdieron las cifras. ¿Qué cambio aborda mejor este tipo de problema?"),
      [("a", "Ask each subagent to append a free-text log of everything it received and sent to the end of its own output for later inspection.", "Pedir a cada subagente que agregue al final de su salida un registro en texto libre de todo lo que recibió y envió, para revisarlo después."),
       ("b", "Increase the context window of the report subagent so that it can hold every intermediate result produced during the complete run.", "Aumentar la ventana de contexto del subagente de informes para que pueda contener todos los resultados intermedios producidos durante la ejecución completa."),
       ("c", "Route every delegation and result through the coordinator and record a structured trace event for each, so the flow is observable in one place.", "Enrutar cada delegación y cada resultado a través del coordinador y registrar un evento de traza estructurado por cada uno, para observar el flujo en un solo lugar."),
       ("d", "Add a validation subagent that every other subagent calls directly before handing its output on to the next agent in the processing chain.", "Agregar un subagente de validación al que todos los demás llamen directamente antes de pasar su salida al siguiente agente de la cadena de procesamiento.")],
      ["c"],
      ("Losing data between agents is an observability problem caused by direct handoffs. Routing all communication through the coordinator gives a single place where every hop is logged and checked, which is what the guide's routing skill describes.",
       "Perder datos entre agentes es un problema de observabilidad causado por los traspasos directos. Enrutar toda la comunicación a través del coordinador ofrece un único lugar donde cada salto se registra y se revisa, que es lo que describe la habilidad de enrutamiento de la guía."),
      {"a": ("Self-reported prose logs are scattered, unstructured and depend on each agent describing itself correctly; they do not restore a single point of control.", "Los registros en prosa autodeclarados quedan dispersos, sin estructura, y dependen de que cada agente se describa correctamente; no restauran un único punto de control."),
       "b": ("A larger context does not show where data was dropped; the data was lost in handoffs, not truncated.", "Un contexto mayor no muestra dónde se perdieron los datos; se perdieron en los traspasos, no por truncamiento."),
       "d": ("Another agent in the peer-to-peer chain adds a hop but keeps the flow decentralised and hard to observe.", "Otro agente en la cadena entre pares agrega un salto, pero mantiene el flujo descentralizado y difícil de observar.")},
      [GUIDE]),

    q(17, "sc-3", "intermediate", ["k2"],
      ("The coordinator delegates to the synthesis subagent with the task \"Combine the findings above into a report.\" The report comes back generic, cites no sources and lists no specific results. What is the most likely cause?",
       "El coordinador delega en el subagente de síntesis la tarea «Combina los hallazgos anteriores en un informe». El informe vuelve genérico, sin fuentes ni resultados concretos. ¿Cuál es la causa más probable?"),
      [("a", "The synthesis subagent's system prompt does not insist strongly enough on citing sources, so it summarises from general knowledge instead.", "El prompt de sistema del subagente de síntesis no insiste lo suficiente en citar fuentes, así que resume a partir de conocimiento general."),
       ("b", "The subagent does not inherit the coordinator's conversation, so \"the findings above\" do not exist in its context; they must be included in the task.", "El subagente no hereda la conversación del coordinador, así que «los hallazgos anteriores» no existen en su contexto; deben incluirse en la tarea."),
       ("c", "The search subagents returned too many findings, and the synthesis subagent's context overflowed before it could read them all.", "Los subagentes de búsqueda devolvieron demasiados hallazgos y el contexto del subagente de síntesis se desbordó antes de poder leerlos todos."),
       ("d", "The synthesis subagent ran in parallel with the searches, so it started before their results were available in the shared conversation.", "El subagente de síntesis se ejecutó en paralelo con las búsquedas, así que empezó antes de que sus resultados estuvieran disponibles en la conversación compartida.")],
      ["b"],
      ("Subagents operate with isolated context: they see only the task the coordinator writes. A reference to \"the findings above\" points at the coordinator's history, which the subagent never receives, so it has nothing specific to synthesise.",
       "Los subagentes operan con contexto aislado: solo ven la tarea que escribe el coordinador. Una referencia a «los hallazgos anteriores» apunta al historial del coordinador, que el subagente nunca recibe, así que no tiene nada concreto que sintetizar."),
      {"a": ("Stronger citation instructions cannot produce sources the subagent was never given.", "Unas instrucciones de citación más estrictas no pueden producir fuentes que nunca se le dieron al subagente."),
       "c": ("An overflow would show truncated or partial use of findings, not the complete absence of specific results; here nothing was passed at all.", "Un desbordamiento mostraría un uso truncado o parcial de los hallazgos, no su ausencia total; aquí no se pasó nada."),
       "d": ("There is no shared conversation for a subagent to read from, whatever the timing; the findings must be in its task.", "No existe una conversación compartida de la que un subagente pueda leer, sea cual sea el momento; los hallazgos deben estar en su tarea.")},
      [GUIDE, DOCS_SUBAGENTS], basis="guide+docs"),

    q(18, "sc-4", "basic", ["k2"],
      ("Which TWO statements about a subagent's context in a coordinator–subagent system are correct? (Select 2.)",
       "¿Qué DOS afirmaciones sobre el contexto de un subagente en un sistema coordinador–subagente son correctas? (Selecciona 2.)"),
      [("a", "A subagent automatically receives the coordinator's full conversation history when it is invoked.", "Un subagente recibe automáticamente todo el historial de conversación del coordinador cuando se le invoca."),
       ("b", "Anything a subagent needs, including earlier findings, must be included explicitly in the task it receives.", "Todo lo que un subagente necesita, incluidos los hallazgos previos, debe incluirse explícitamente en la tarea que recibe."),
       ("c", "By default, two invocations of the same subagent share memory, so the second can rely on what the first one learned.", "Por defecto, dos invocaciones del mismo subagente comparten memoria, así que la segunda puede apoyarse en lo que aprendió la primera."),
       ("d", "A subagent can read the tool results that the coordinator obtained earlier in the run without being given them.", "Un subagente puede leer los resultados de herramientas que el coordinador obtuvo antes en la ejecución sin que se los den."),
       ("e", "By default, a subagent starts from a fresh context whose only conversation content is the task written by the coordinator.", "Por defecto, un subagente parte de un contexto nuevo cuyo único contenido conversacional es la tarea escrita por el coordinador.")],
      ["b", "e"],
      ("Subagents start fresh with only their task, so the coordinator must pass everything they need explicitly. By default, nothing from the coordinator's conversation is inherited or shared implicitly.",
       "Los subagentes empiezan de cero, solo con su tarea, así que el coordinador debe pasarles explícitamente todo lo que necesitan. Por defecto, nada de la conversación del coordinador se hereda ni se comparte de forma implícita."),
      {"a": ("Subagents do not inherit the coordinator's history; that isolation is the defining property tested here.", "Los subagentes no heredan el historial del coordinador; ese aislamiento es la propiedad que se evalúa aquí."),
       "c": ("By default, each invocation is an independent conversation; nothing carries over unless the coordinator passes it in the next task (or a product feature such as resuming a subagent is configured explicitly).", "Por defecto, cada invocación es una conversación independiente; nada se traslada salvo que el coordinador lo pase en la siguiente tarea (o que se configure explícitamente una función del producto, como reanudar un subagente)."),
       "d": ("The coordinator's tool results live in the coordinator's context only; a subagent sees them only if they are copied into its task.", "Los resultados de herramientas del coordinador viven solo en su contexto; un subagente los ve únicamente si se copian en su tarea.")},
      [GUIDE, DOCS_SUBAGENTS], basis="guide+docs"),

    q(19, "sc-4", "intermediate", ["k3", "s1"],
      ("A developer-productivity coordinator has three subagents: code search, test runner and documentation writer. For every request, including \"Where is `retry_policy` defined?\", it runs all three in sequence. Users complain about slow answers. What is the best change?",
       "Un coordinador de productividad para desarrolladores tiene tres subagentes: búsqueda de código, ejecución de pruebas y redacción de documentación. Para cada solicitud, incluida «¿Dónde se define `retry_policy`?», ejecuta los tres en secuencia. Los usuarios se quejan de la lentitud. ¿Cuál es el mejor cambio?"),
      [("a", "Run the three subagents in parallel for every request, so the total latency becomes that of the slowest subagent instead of the sum.", "Ejecutar los tres subagentes en paralelo para cada solicitud, de modo que la latencia total sea la del más lento en lugar de la suma."),
       ("b", "Cache each subagent's last output and reuse it for the next request, refreshing the cache only when a file in the repository changes.", "Guardar en caché la última salida de cada subagente y reutilizarla en la siguiente solicitud, renovándola solo cuando cambie un archivo del repositorio."),
       ("c", "Merge the three subagents into one agent with all the tools, so that a single loop handles every request without delegation overhead.", "Fusionar los tres subagentes en un único agente con todas las herramientas, para que un solo bucle atienda cada solicitud sin el costo de delegar."),
       ("d", "Have the coordinator analyse each request and invoke only the subagents it needs, for example only code search for a location question.", "Hacer que el coordinador analice cada solicitud e invoque solo los subagentes que necesita, por ejemplo solo la búsqueda de código para una pregunta de ubicación.")],
      ["d"],
      ("A good coordinator looks at what the question needs and calls only those subagents; sending every query down the whole pipeline wastes work. A location question needs only code search; running tests and writing documentation add cost and latency without value.",
       "Un buen coordinador mira qué necesita la pregunta y llama solo a esos subagentes; mandar toda consulta por el pipeline completo desperdicia trabajo. Una pregunta de ubicación solo necesita la búsqueda de código; ejecutar pruebas y redactar documentación agregan costo y latencia sin aportar valor."),
      {"a": ("Parallelism reduces latency but still pays for two unnecessary subagents on every request, and it does not fix the selection problem.", "El paralelismo reduce la latencia, pero sigue pagando por dos subagentes innecesarios en cada solicitud y no corrige el problema de selección."),
       "c": ("Merging is a larger redesign than the symptom requires and gives up the specialised, scoped tool sets; the defect is that the coordinator never selects, not that there are several agents.", "Fusionar es un rediseño mayor de lo que exige el síntoma y renuncia a los conjuntos de herramientas especializados y acotados; el defecto es que el coordinador nunca selecciona, no que haya varios agentes."),
       "b": ("Reusing a previous request's output answers a different question; requests differ, so cached results would often be wrong.", "Reutilizar la salida de una solicitud anterior responde a otra pregunta; las solicitudes difieren, así que los resultados en caché serían a menudo incorrectos.")},
      [GUIDE]),

    q(20, "sc-3", "intermediate", ["k4"],
      ("A reviewer says a report on \"How are coastal cities adapting to sea-level rise?\" is silent on insurance, planned relocation and wetland restoration. The run logged no errors, and the coordinator's coverage table reads:\n\n- sea walls: complete, 6 sources\n- levees: complete, 5 sources\n- storm-surge barriers: complete, 4 sources\n\nWhich coordinator check would have caught this before synthesis?",
       "Una persona revisora señala que un informe sobre «¿Cómo se adaptan las ciudades costeras al aumento del nivel del mar?» no dice nada sobre seguros, reubicación planificada ni restauración de humedales. La ejecución no registró errores, y la tabla de cobertura del coordinador dice:\n\n- muros costeros: completo, 6 fuentes\n- diques: completo, 5 fuentes\n- barreras contra marejadas: completo, 4 fuentes\n\n¿Qué comprobación del coordinador habría detectado esto antes de la síntesis?"),
      [("a", "Require each subagent to return a minimum number of sources before its subtask is marked as complete.",
        "Exigir que cada subagente devuelva un número mínimo de fuentes antes de marcar su subtarea como completa."),
       ("b", "Compare the length of the combined findings with a target and ask for more detail if they fall short.",
        "Comparar la extensión de los hallazgos reunidos con una meta y pedir más detalle si no la alcanzan."),
       ("c", "Before delegating, list the dimensions of the question and flag any dimension that has no subtask.",
        "Antes de delegar, enumerar las dimensiones de la pregunta y señalar toda dimensión sin subtarea."),
       ("d", "Run every search a second time and compare both result sets before marking the subtask as complete.",
        "Ejecutar cada búsqueda una segunda vez y comparar ambos resultados antes de marcar la subtarea como completa.")],
      ["c"],
      ("All three rows are engineering defences, and each is complete, so the gap was created at decomposition. Setting the question's dimensions beside the planned subtasks, before any delegation, shows which areas nobody was asked to research.",
       "Las tres filas son defensas de ingeniería y cada una está completa, así que el vacío se creó en la descomposición. Contrastar las dimensiones de la pregunta con las subtareas previstas, antes de delegar, muestra qué áreas no se encargó investigar a nadie."),
      {"a": ("A source minimum measures depth inside the subtasks that exist. All three already have several sources, and no minimum creates a subtask for insurance or wetlands.",
             "Un mínimo de fuentes mide la profundidad dentro de las subtareas existentes. Las tres ya tienen varias fuentes, y ningún mínimo crea una subtarea sobre seguros o humedales."),
       "b": ("Length says nothing about breadth: long findings about three engineering defences would pass the check and still omit the other areas.",
             "La extensión no dice nada sobre la amplitud: unos hallazgos largos sobre tres defensas de ingeniería superarían la comprobación y seguirían omitiendo las demás áreas."),
       "d": ("Repeating the planned searches can confirm what was found about the same three topics; it never searches for a topic that was not planned.",
             "Repetir las búsquedas previstas puede confirmar lo hallado sobre los mismos tres temas; nunca busca un tema que no se planificó.")},
      [GUIDE]),

    q(21, "sc-3", "intermediate", ["s2"],
      ("Three search subagents investigating \"the economics of electric-vehicle adoption\" keep returning largely the same news articles, wasting time and tokens. What is the most effective fix?",
       "Tres subagentes de búsqueda que investigan «la economía de la adopción de vehículos eléctricos» devuelven una y otra vez casi los mismos artículos de prensa, desperdiciando tiempo y tokens. ¿Cuál es la corrección más eficaz?"),
      [("a", "Give each subagent an explicit, distinct slice of the scope, such as a subtopic or a source type, and state in each task what the others cover.", "Dar a cada subagente una porción explícita y distinta del alcance, como un subtema o un tipo de fuente, e indicar en cada tarea lo que cubren los demás."),
       ("b", "Keep the three identical tasks but deduplicate the returned articles in the coordinator before passing them to the synthesis subagent.", "Mantener las tres tareas idénticas, pero eliminar los artículos duplicados en el coordinador antes de pasarlos al subagente de síntesis."),
       ("c", "Run the three subagents one after another, passing each one the articles already found so that it can skip them and look elsewhere.", "Ejecutar los tres subagentes uno tras otro, pasando a cada uno los artículos ya encontrados para que los omita y busque en otra parte."),
       ("d", "Raise the temperature of the search subagents so that each one phrases its queries differently and naturally finds different articles.", "Subir la temperatura de los subagentes de búsqueda para que cada uno formule sus consultas de forma distinta y encuentre artículos diferentes.")],
      ["a"],
      ("Overlap comes from an ambiguous partition. Assigning distinct subtopics or source types, with explicit boundaries in each task, makes parallel subagents complementary instead of redundant.",
       "El solapamiento proviene de un reparto ambiguo. Asignar subtemas o tipos de fuente distintos, con límites explícitos en cada tarea, hace que los subagentes paralelos sean complementarios en lugar de redundantes."),
      {"b": ("Deduplication hides the symptom after the cost has been paid; the subagents still do the same work, and coverage does not improve.", "Eliminar duplicados oculta el síntoma después de pagar el costo; los subagentes siguen haciendo el mismo trabajo y la cobertura no mejora."),
       "c": ("Serialising gives up parallelism, and the scope is still undefined: each subagent only avoids specific articles, so coverage depends on what the previous ones happened to find.", "Serializar renuncia al paralelismo y el alcance sigue sin definirse: cada subagente solo evita artículos concretos, así que la cobertura depende de lo que los anteriores encontraron por casualidad."),
       "d": ("Random variation in wording is not a partition: overlap and gaps both remain a matter of chance.", "La variación aleatoria de la redacción no es un reparto: tanto el solapamiento como los vacíos quedan al azar.")},
      [GUIDE]),

    q(22, "sc-3", "advanced", ["s3"],
      ("The synthesis subagent returns a report together with a list of coverage gaps (two subtopics without findings). How should the coordinator proceed to reach sufficient coverage?",
       "El subagente de síntesis devuelve un informe junto con una lista de vacíos de cobertura (dos subtemas sin hallazgos). ¿Cómo debe proceder el coordinador para lograr una cobertura suficiente?"),
      [("a", "Re-run the decomposition with a broader coordinator prompt, then repeat all the searches and the synthesis from the start.", "Repetir la descomposición con un prompt del coordinador más amplio y luego volver a ejecutar desde el inicio todas las búsquedas y la síntesis."),
       ("b", "Ask the synthesis subagent to fill the two gaps from its own general knowledge, so the report is complete without further searches.", "Pedir al subagente de síntesis que llene los dos vacíos con su propio conocimiento general, para que el informe quede completo sin más búsquedas."),
       ("c", "Ask every search subagent to broaden its queries beyond its assigned slice, then re-run the synthesis on the combined results.", "Pedir a cada subagente de búsqueda que amplíe sus consultas más allá de su porción asignada y luego repetir la síntesis con los resultados combinados."),
       ("d", "Delegate targeted searches for the two gaps, re-synthesise with the new findings, and repeat until no gaps remain or a round limit is hit.", "Delegar búsquedas dirigidas a los dos vacíos, repetir la síntesis con los nuevos hallazgos y seguir hasta que no queden vacíos o se llegue al límite de rondas.")],
      ["d"],
      ('The report already names what is missing, so the coordinator can aim new work at exactly those two subtopics, fold the results into a fresh synthesis and look at the gap list again. The cycle ends when the list is empty or a round budget runs out; in the second case the report says openly what it still lacks.',
       'El informe ya nombra lo que falta, así que el coordinador puede dirigir trabajo nuevo exactamente a esos dos subtemas, incorporar los resultados en una síntesis renovada y mirar otra vez la lista de vacíos. El ciclo termina cuando la lista queda vacía o se agota un presupuesto de rondas; en el segundo caso el informe dice abiertamente lo que aún le falta.'),
      {"a": ("Redoing everything repeats work that already succeeded; the gaps are known precisely, so only they need new work.", "Rehacer todo repite trabajo que ya tuvo éxito; los vacíos se conocen con precisión, así que solo ellos necesitan trabajo nuevo."),
       "b": ("Filling gaps from unsourced general knowledge breaks provenance and risks fabricated claims in a cited report.", "Llenar vacíos con conocimiento general sin fuentes rompe la trazabilidad y arriesga afirmaciones inventadas en un informe con citas."),
       "c": ("Broadening every slice blurs the partition and creates overlap, without guaranteeing that the two specific gaps are searched.", "Ampliar todas las porciones desdibuja el reparto y crea solapamientos, sin garantizar que se busquen los dos vacíos concretos.")},
      [GUIDE]),

    q(23, "sc-1", "intermediate", ["s1"],
      ("A customer-support coordinator delegates to billing, shipping and returns subagents. It currently calls all three for every message, even \"What is my refund status?\", and sometimes receives conflicting answers. Which design is best?",
       "Un coordinador de soporte al cliente delega en subagentes de facturación, envíos y devoluciones. Hoy llama a los tres para cada mensaje, incluso «¿Cuál es el estado de mi reembolso?», y a veces recibe respuestas contradictorias. ¿Qué diseño es el mejor?"),
      [("a", "Have the coordinator identify the concerns in each message and invoke only the matching subagents, in parallel when a message has several concerns.", "Hacer que el coordinador identifique los asuntos de cada mensaje e invoque solo los subagentes correspondientes, en paralelo cuando un mensaje tenga varios asuntos."),
       ("b", "Keep calling all three, and add a voting step that keeps whichever answer the majority of subagents agree on before replying to the customer.", "Seguir llamando a los tres y agregar un paso de votación que conserve la respuesta en la que coincida la mayoría de los subagentes antes de responder."),
       ("c", "Replace the coordinator with a keyword router that sends any message containing \"refund\" to the returns subagent and everything else to billing.", "Sustituir el coordinador por un enrutador de palabras clave que envíe al subagente de devoluciones todo mensaje con «reembolso» y el resto a facturación."),
       ("d", "Let the three subagents talk to each other to reconcile their answers before the coordinator receives a single combined response from them.", "Dejar que los tres subagentes hablen entre sí para conciliar sus respuestas antes de que el coordinador reciba de ellos una única respuesta combinada.")],
      ["a"],
      ("Dynamic selection: the coordinator analyses what the message requires and invokes only the relevant subagents. Multi-concern messages are decomposed and handled in parallel. This reduces cost and latency and avoids asking subagents questions outside their role.",
       "Selección dinámica: el coordinador analiza lo que requiere el mensaje e invoca solo los subagentes pertinentes. Los mensajes con varios asuntos se descomponen y se atienden en paralelo. Así se reducen el costo y la latencia y se evita preguntar a los subagentes sobre temas fuera de su rol."),
      {"b": ("Voting among subagents answering questions outside their roles treats a design flaw as a consensus problem and still pays for every call.", "Votar entre subagentes que responden preguntas fuera de su rol trata un defecto de diseño como un problema de consenso y sigue pagando cada llamada."),
       "c": ("A keyword router hard-codes brittle rules and cannot decompose multi-concern messages; the coordinator's judgement is what is needed.", "Un enrutador por palabras clave codifica reglas frágiles y no puede descomponer mensajes con varios asuntos; lo que se necesita es el criterio del coordinador."),
       "d": ("Direct communication between subagents breaks hub-and-spoke: reconciliation would happen outside the coordinator's view and control.", "La comunicación directa entre subagentes rompe el hub-and-spoke: la conciliación ocurriría fuera de la vista y del control del coordinador.")},
      [GUIDE]),

    q(24, "sc-3", "intermediate", ["k3", "s4"],
      ("A team is designing a due-diligence research system with a coordinator and search, analysis and report subagents. Which TWO design decisions place responsibilities correctly for a hub-and-spoke system? (Select 2.)",
       "Un equipo diseña un sistema de investigación de debida diligencia con un coordinador y subagentes de búsqueda, análisis e informes. ¿Qué DOS decisiones de diseño asignan correctamente las responsabilidades en un sistema hub-and-spoke? (Selecciona 2.)"),
      [("a", "The analysis subagent sends its intermediate tables straight to the report subagent, which keeps the coordinator's context small.", "El subagente de análisis envía sus tablas intermedias directamente al de informes, lo que mantiene pequeño el contexto del coordinador."),
       ("b", "Every subagent receives the full tool set, so any of them can finish the remaining work if another subagent fails.", "Cada subagente recibe el conjunto completo de herramientas, para que cualquiera pueda terminar el trabajo restante si otro falla."),
       ("c", "The coordinator decides which subagents each request needs and writes each one a self-contained task with an explicit scope.", "El coordinador decide qué subagentes necesita cada solicitud y escribe a cada uno una tarea autocontenida con un alcance explícito."),
       ("d", "The coordinator aggregates the structured results, handles subagent errors and decides how to proceed with partial results.", "El coordinador agrega los resultados estructurados, maneja los errores de los subagentes y decide cómo seguir con resultados parciales."),
       ("e", "Subagents write findings to a shared store that the report subagent reads at start-up, so the delegated tasks stay short.", "Los subagentes escriben sus hallazgos en un almacén compartido que el subagente de informes lee al iniciar, para que las tareas delegadas sean breves.")],
      ["c", "d"],
      ("The coordinator decomposes and delegates (choosing subagents and writing self-contained tasks), and it aggregates results and handles errors. Routing every hop through it is what keeps the system observable and its error handling consistent.",
       "El coordinador descompone y delega (elige subagentes y escribe tareas autocontenidas), y además agrega los resultados y maneja los errores. Que cada salto pase por él es lo que mantiene el sistema observable y su manejo de errores coherente."),
      {"a": ("A small coordinator context is a real benefit, but direct handoffs bypass the hub: nobody can observe, check or recover what passed between the two subagents.", "Un contexto pequeño del coordinador es un beneficio real, pero los traspasos directos evitan el centro: nadie puede observar, revisar ni recuperar lo que pasó entre los dos subagentes."),
       "b": ("Resilience belongs to the coordinator's error handling (retry, reassign, proceed with partial results); giving every subagent every tool defeats specialisation and least privilege.", "La resiliencia corresponde al manejo de errores del coordinador (reintentar, reasignar, seguir con resultados parciales); dar todas las herramientas a cada subagente anula la especialización y el mínimo privilegio."),
       "e": ("A store read implicitly moves information outside the coordinator's control; shorter tasks are not worth losing observability and explicit context passing.", "Un almacén leído de forma implícita saca la información del control del coordinador; unas tareas más breves no justifican perder la observabilidad y el paso explícito de contexto.")},
      [GUIDE]),
]


if __name__ == "__main__":
    n = merge_into_bank(QUESTIONS, SCOPE)
    print(f"wrote {n} questions")
