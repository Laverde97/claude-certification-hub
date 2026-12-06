"""Authoring source for the original TS 5.4 practice questions (EN/ES).

    python3 scripts/question_sources/ts_5_4.py
Reuses the review-preserving merge from ts_1_1.py (same content_hash and metadata rules).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ts_1_1 import merge_into_bank  # noqa: E402

GUIDE = {"source": "guide", "ref": "CCAR-F Exam Guide v1.1, TS 5.4", "pages": "22"}
DOCS = {"source": "docs", "ref": "Claude Code subagents: transcripts and compaction", "url": "https://code.claude.com/docs/en/sub-agents", "consulted": "2026-12-06"}
SCOPE: dict = {"q-0318": ("complementary", "Asks where a subagent's transcript is kept and whether compacting the main conversation affects it, which comes from the product documentation and is not in the guide.")}


_EN_TERMS = __import__("re").compile(r"(?<![*\w`-])(prompts?|pipeline|fixtures|null|retry|enum|commit|release|push|diff|handler|timeout|log)(?![*\w`-])")


def it(text: str) -> str:
    """Spanish prose keeps these English technical terms in italics."""
    return _EN_TERMS.sub(lambda m: f"*{m.group(1)}*", text)


def q(n, scenario, difficulty, ks, stem, options, correct, explanation, distractors, refs, basis="guide"):
    return {
        "question_id": f"q-{n:04d}", "certification_id": "ccar-f", "scenario_id": scenario, "domain_id": "d5",
        "task_statement_ids": ["ts-5.4"], "ks_ids": ks, "difficulty": difficulty,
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

    q(308, "sc-4", "intermediate", ["k1", "k2", "s2"],
      ("An engineer uses an agent to map an unfamiliar warehouse-management monorepo over several days. On day three the agent proposes writing a new StockRepository class. The team lead points out that the agent itself found inventory/ledger.py::StockLedger on day one, and asks why it was not used. The lead's policy: every claim in the final write-up must be traceable to a place a reviewer can open, and what the agent consults before proposing must be small enough to load in a single read. Which change fits?",
       "Un ingeniero usa un agente para mapear un monorepo desconocido de gestión de almacenes durante varios días. El tercer día el agente propone escribir una clase nueva StockRepository. El líder del equipo señala que el propio agente encontró inventory/ledger.py::StockLedger el primer día y pregunta por qué no se usó. La política del líder: toda afirmación del informe final debe poder rastrearse a un lugar que un revisor pueda abrir, y lo que el agente consulta antes de proponer debe ser lo bastante pequeño para cargarse en una sola lectura. ¿Qué cambio encaja?"),
      [("a", "Have the agent write each finding to a notes file when made, with where in the code it lives, and open that file before proposing.",
        "Hacer que el agente escriba cada hallazgo en un archivo de notas al obtenerlo, con su lugar en el código, y lo abra antes de proponer."),
       ("b", "Ask the agent to restate its earlier findings from memory at the start of each day, so that the window holds them again.",
        "Pedir al agente que repita de memoria sus hallazgos anteriores al empezar cada día, para que la ventana los vuelva a contener todos."),
       ("c", "Move to a model whose window is several times larger, so that the day-one reading is still in the window on day three and can be cited.",
        "Pasar a un modelo con una ventana varias veces mayor, para que la lectura del primer día siga en la ventana el tercer día y pueda citarse."),
       ("d", "Have the agent save the full text of every file it opens, so that nothing it read can be lost between one day and the next.",
        "Hacer que el agente guarde el texto completo de cada archivo que abre, para que nada de lo leído se pierda de un día para otro.")],
      ["a"],
      ("The finding was made and then lost to the window. An entry that says where in the code the finding lives is traceable, small enough to load whole, and opened before the agent decides, so the day-one finding is in front of it on day three.",
       "El hallazgo se hizo y luego se perdió por la ventana. Una entrada que dice en qué lugar del código está el hallazgo es rastreable, lo bastante pequeña para cargarse completa y se abre antes de decidir, así que el hallazgo del primer día está delante del agente el tercero."),
      {"b": ("Restating from memory repeats the very step that drifted: what is not in the window is replaced by plausible detail, and the restatement itself is untraceable.", "Repetir de memoria reproduce el paso que se desvió: lo que no está en la ventana se sustituye por detalle verosímil, y la repetición misma no es rastreable."),
       "c": ("A larger window holds more, but what the agent would then consult is the whole window rather than something small enough to load in one read, and it adds no place a reviewer could open.", "Una ventana mayor contiene más, pero lo que el agente consultaría entonces es la ventana entera y no algo lo bastante pequeño para cargarse en una lectura, y no agrega ningún lugar que un revisor pueda abrir."),
       "d": ("Saving whole files is traceable but not small: the store would grow past what one read can load, so it would not be consulted either.", "Guardar archivos completos es rastreable pero no pequeño: el almacén crecería más allá de lo que cabe en una lectura, así que tampoco se consultaría.")},
      [GUIDE]),

    q(309, "sc-4", "intermediate", ["k3", "s1"],
      ("An agent supports a platform team on a large Java monolith. In the same session the team lead is discussing two designs for splitting the billing module. The lead now asks which of the roughly 300 call sites of InvoiceGateway.send pass a null currency, which can only be decided by reading the code around each site. The lead wants the design discussion to stay in the window and does not need the raw scan afterwards. What should the agent do?",
       "Un agente apoya a un equipo de plataforma en un monolito Java grande. En la misma sesión el líder discute dos diseños para dividir el módulo de facturación. Ahora pregunta cuáles de los unos 300 sitios de llamada de InvoiceGateway.send pasan una moneda null, lo cual solo se decide leyendo el código alrededor de cada sitio. El líder quiere que la discusión del diseño siga en la ventana y no necesita después el resultado crudo del barrido. ¿Qué debe hacer el agente?"),
      [("a", "Delegate the scan to a subagent with the exact question and a reply limited to a count and the file and line of each site found.",
        "Delegar el barrido a un subagente con la pregunta exacta y una respuesta limitada a un recuento y el archivo y la línea de cada sitio hallado."),
       ("b", "Run the scan in the main window and compact the session once the answer is known, to clear the scan output away afterwards.",
        "Ejecutar el barrido en la ventana principal y compactar la sesión cuando se conozca la respuesta, para quitar de en medio la salida del barrido."),
       ("c", "Delegate the scan to a subagent with the question and an instruction to report whatever it finds noteworthy about each call site.",
        "Delegar el barrido a un subagente con la pregunta y la instrucción de informar de lo que considere destacable de cada sitio de llamada."),
       ("d", "Search the call sites in the main window with the tightest pattern available, since a tight pattern keeps the output short.",
        "Buscar los sitios de llamada en la ventana principal con el patrón más ajustado posible, porque un patrón ajustado mantiene corta la salida.")],
      ["a"],
      ("The reading is large and disposable, while the answer is small and checkable; a subagent does the reading in its own window, and a bounded reply leaves the design discussion untouched.",
       "La lectura es grande y desechable, mientras que la respuesta es pequeña y comprobable; un subagente hace la lectura en su propia ventana, y una respuesta acotada deja intacta la discusión del diseño."),
      {"b": ("Compacting summarises the whole conversation, design discussion included, so the lead's detail is what gets compressed; the scan output has still passed through the window.", "Compactar resume toda la conversación, incluida la discusión del diseño, así que lo que se comprime es el detalle del líder; la salida del barrido ya pasó por la ventana."),
       "c": ("A free-form report on about 300 sites carries the volume back into the window the lead wants kept for the design discussion, and what the subagent finds noteworthy may leave out the null currencies.", "Un informe libre sobre unos 300 sitios devuelve el volumen a la ventana que el líder quiere reservar para la discusión del diseño, y lo que el subagente considere destacable puede omitir las monedas null."),
       "d": ("A tight pattern finds the sites but cannot say what each one passes; that needs reading around every site, so the volume enters the window anyway.", "Un patrón ajustado encuentra los sitios pero no dice qué pasa cada uno; eso exige leer alrededor de cada sitio, así que el volumen entra de todos modos en la ventana.")},
      [GUIDE]),

    q(310, "sc-4", "intermediate", ["k3"],
      ("An engineer asks an agent to walk through a 90-line rate-limiter module in a gateway service, and plans to follow up with several questions about particular branches of it, one after another. The session is young and its window is nearly empty. The engineer wants the fewest reading steps overall. How should the agent get the module's contents?",
       "Un ingeniero pide a un agente que recorra un módulo limitador de tasa de 90 líneas de un servicio de pasarela, y planea seguir con varias preguntas sobre ramas concretas de él, una tras otra. La sesión es joven y su ventana está casi vacía. El ingeniero quiere el menor número total de pasos de lectura. ¿Cómo debe obtener el agente el contenido del módulo?"),
      [("a", "Read the file directly in the main session, once, and answer each follow-up from what is then in the window.",
        "Leer el archivo directamente en la sesión principal, una sola vez, y responder cada seguimiento con lo que entonces esté en la ventana."),
       ("b", "Read it directly, then send each follow-up to a subagent that answers from the file, so the main window stays small.",
        "Leerlo directamente y enviar cada pregunta de seguimiento a un subagente que responda a partir del archivo, para que la ventana principal siga pequeña."),
       ("c", "Read only the retry loop with a narrow search first and widen the reading as each question arrives.",
        "Leer primero solo el bucle de reintentos con una búsqueda estrecha y ampliar la lectura según llegue cada pregunta."),
       ("d", "Hand the reading to a subagent once and have it return the whole file, so that the main window can answer the follow-ups.",
        "Encargar la lectura una vez a un subagente y hacer que devuelva el archivo completo, para que la ventana principal pueda responder los seguimientos.")],
      ["a"],
      ("The text is short, the window has room and the follow-ups depend on its details, so one direct read costs the fewest steps and keeps the details where they are needed.",
       "El texto es corto, la ventana tiene espacio y los seguimientos dependen de sus detalles, así que una sola lectura directa cuesta el menor número de pasos y mantiene los detalles donde hacen falta."),
      {"b": ("Every subagent re-reads the same 90 lines the main window already holds, so nothing is saved and each question adds a delegation on top of a reading already paid for.", "Cada subagente relee las mismas 90 líneas que la ventana principal ya contiene, así que no se ahorra nada y cada pregunta agrega una delegación sobre una lectura ya pagada."),
       "c": ("Repeated partial reads cost more steps than one whole read and risk missing the branch that the next question concerns, while 90 lines are cheap to hold once.", "Las lecturas parciales repetidas cuestan más pasos que una lectura completa y arriesgan omitir la rama a la que se refiere la siguiente pregunta, mientras que 90 líneas son baratas de mantener una vez."),
       "d": ("Returning the whole file puts the same text in the main window that a direct read would, after paying for a subagent as well.", "Devolver el archivo completo pone en la ventana principal el mismo texto que una lectura directa, después de pagar además un subagente.")},
      [GUIDE]),

    q(311, "sc-2", "intermediate", ["s5"],
      ("In a Claude Code session a developer has spent three hours finding why a nightly data migration intermittently skips rows. Verbose test and log output has filled the window. The thread has to continue: the next steps must build on the three hypotheses already ruled out and on the reason each was ruled out, and the developer does not want to explain any of it again. What should they do?",
       "En una sesión de Claude Code un desarrollador lleva tres horas buscando por qué una migración nocturna de datos omite filas de forma intermitente. La salida extensa de pruebas y registros ha llenado la ventana. El hilo debe continuar: los siguientes pasos tienen que apoyarse en las tres hipótesis ya descartadas y en el motivo por el que se descartó cada una, y el desarrollador no quiere volver a explicar nada. ¿Qué debe hacer?"),
      [("a", "Run /compact with instructions to keep the three ruled-out hypotheses and the reason each was ruled out.",
        "Ejecutar /compact con instrucciones de conservar las tres hipótesis descartadas y el motivo de cada descarte."),
       ("b", "Run /clear, then write a new prompt that summarises the whole problem from memory, as well as the developer can.",
        "Ejecutar /clear y luego escribir un prompt nuevo que resuma de memoria todo el problema."),
       ("c", "Run /compact with no instructions and trust the summary to retain whatever matters most to the work.",
        "Ejecutar /compact sin instrucciones y confiar en que el resumen conserve lo más importante para continuar el trabajo."),
       ("d", "Open a fresh session and paste in the last hour of output so that the new window begins with the evidence.",
        "Abrir una sesión nueva y pegar la última hora de salida para que la ventana nueva empiece con la evidencia.")],
      ["a"],
      ("The same thread must go on, so the window has to shrink without losing the two things named; /compact accepts instructions about what the summary keeps, and the ruled-out hypotheses with their reasons are exactly what should be named.",
       "Debe continuar el mismo hilo, así que la ventana tiene que reducirse sin perder las dos cosas mencionadas; /compact admite instrucciones sobre qué conserva el resumen, y las hipótesis descartadas con sus motivos son justo lo que hay que nombrar."),
      {"b": ("/clear starts a conversation with an empty window; a recap written from memory after three hours omits what was ruled out and cannot be checked against the evidence that was cleared.", "/clear inicia una conversación con la ventana vacía; un resumen escrito de memoria tras tres horas omite lo descartado y no se puede contrastar con la evidencia que se borró."),
       "c": ("An unfocused summary chooses for itself what mattered, and detail from early in a long session is what tends to go, which includes the earliest ruled-out hypotheses.", "Un resumen sin foco decide por su cuenta qué importó, y el detalle del inicio de una sesión larga es lo que tiende a perderse, incluidas las primeras hipótesis descartadas."),
       "d": ("Pasting an hour of verbose output refills the new window with the volume that caused the problem, and it still does not say which hypotheses were ruled out.", "Pegar una hora de salida extensa vuelve a llenar la ventana nueva con el volumen que causó el problema, y aun así no dice qué hipótesis se descartaron.")},
      [GUIDE]),

    q(312, "sc-3", "advanced", ["s3"],
      ("A research coordinator finishes a first phase in which three subagents surveyed sources on grid-scale battery recycling, and is about to start four analysis subagents. From phase one: two claims were confirmed against source documents (with URLs); one claim came only from a trade-press summary and was not checked; one source turned out to be a copy of another. The coordinator's policy: analysis agents must verify claims against sources, and must not repeat the survey. Which brief should open each analysis agent's prompt?",
       "Un coordinador de investigación termina una primera fase en la que tres subagentes revisaron fuentes sobre el reciclaje de baterías a escala de red, y está por iniciar cuatro subagentes de análisis. De la primera fase: dos afirmaciones se confirmaron con documentos fuente (con sus URL); una afirmación vino solo de un resumen de prensa especializada y no se comprobó; una fuente resultó ser copia de otra. La política del coordinador: los agentes de análisis deben verificar las afirmaciones contra las fuentes y no deben repetir el estudio inicial. ¿Qué resumen de traspaso debe abrir el prompt de cada agente de análisis?"),
      [("a", "The two confirmed claims with URLs, the unchecked claim labelled as such with its origin, and the copied source flagged to skip.",
        "Las dos afirmaciones confirmadas con URL, la afirmación sin comprobar rotulada como tal con su origen y la fuente copiada marcada para omitirla."),
       ("b", "All three claims stated as established findings, which gives the analysis agents a firm base from which to begin their own work.",
        "Las tres afirmaciones expuestas como hallazgos establecidos, lo que da a los agentes de análisis una base firme desde la cual empezar su trabajo."),
       ("c", "Only the two confirmed claims with their URLs, since the unchecked claim and the copied source could mislead the analysis agents.",
        "Solo las dos afirmaciones confirmadas con sus URL, ya que la afirmación sin comprobar y la fuente copiada podrían confundir a los agentes de análisis."),
       ("d", "Only the summaries the three survey agents wrote, unedited.",
        "Solo los resúmenes que escribieron los tres agentes del estudio inicial, sin editar.")],
      ["a"],
      ("The brief separates what was verified, what was only reported and what to skip, so analysis agents can verify the open claim without repeating the survey or building on a guess.",
       "El resumen de traspaso separa lo verificado, lo que solo se informó y lo que se debe omitir, de modo que los agentes de análisis pueden verificar la afirmación abierta sin repetir el estudio ni apoyarse en una conjetura."),
      {"b": ("Passing the unchecked claim as established makes four agents build on something nobody confirmed, and the final report would then state it as fact.", "Pasar la afirmación sin comprobar como establecida hace que cuatro agentes se apoyen en algo que nadie confirmó, y el informe final la presentaría como un hecho."),
       "c": ("Dropping the unchecked claim loses a lead the policy asks the analysis agents to verify, and the next phase may repeat the discovery of the copy.", "Descartar la afirmación sin comprobar pierde una pista que la política pide verificar a los agentes de análisis, y la fase siguiente podría repetir el descubrimiento de la copia."),
       "d": ("Each survey agent wrote in its own wording and the copied source appears in two of them, so the analysis agents cannot tell which claims are verified and may well repeat part of the survey.", "Cada agente del estudio escribió con sus propias palabras y la fuente copiada aparece en dos de ellos, así que los agentes de análisis no pueden distinguir qué afirmaciones están verificadas y podrían repetir parte del estudio.")},
      [GUIDE]),

    q(313, "sc-4", "advanced", ["k4", "s4"],
      ("A coordinator runs fourteen exploration agents in parallel across a services repository, and the job must be restartable after a crash. Agents finish at different times. The progress record is one JSON manifest that is rewritten whole each time it changes, and the agents share no locking. The policy: after a crash, the coordinator must never treat unfinished work as done. Which design satisfies it, given that agents have no coordination between them?",
       "Un coordinador ejecuta catorce agentes de exploración en paralelo sobre un repositorio de servicios, y el trabajo debe poder reiniciarse tras un fallo. Los agentes terminan en momentos distintos. El registro de avance es un único *manifest* JSON que se reescribe completo cada vez que cambia, y los agentes no comparten ningún bloqueo. La política: tras un fallo, el coordinador nunca debe tratar como terminado un trabajo sin terminar. ¿Qué diseño la cumple, dado que los agentes no tienen coordinación entre sí?"),
      [("a", "Each agent writes only its own state file; only the coordinator marks an agent done in the manifest, after that agent reports.",
        "Cada agente escribe solo su archivo de estado; solo el coordinador marca a un agente como terminado en el *manifest*, tras su informe."),
       ("b", "Each agent rewrites the manifest with its own entry as soon as it finishes, so that a finished agent never waits for the coordinator.",
        "Cada agente reescribe el *manifest* con su propia entrada en cuanto termina, de modo que un agente terminado nunca espera al coordinador."),
       ("c", "The coordinator marks an agent done as soon as its last tool call returns, before the state file is written, so the manifest never lags behind the work.",
        "El coordinador marca a un agente como terminado en cuanto vuelve su última llamada a una herramienta, antes de escribir el archivo de estado, para que el *manifest* nunca vaya por detrás del trabajo."),
       ("d", "There is no manifest: on restart the coordinator treats every state file found on disk as finished work by its agent.",
        "No hay *manifest*: al reiniciar, el coordinador trata como trabajo terminado todo archivo de estado que exista en disco.")],
      ["a"],
      ("A single writer that records \"done\" only after an agent has reported keeps the manifest a trustworthy index, so anything not listed is rerun and nothing unfinished is reused.",
       "Un único escritor que registra «terminado» solo después de que un agente informe mantiene el *manifest* como un índice fiable, de modo que lo que no figure se vuelve a ejecutar y nada sin terminar se reutiliza."),
      {"b": ("With no locking, two agents that read the manifest together each write back a version missing the other's entry, so a finished agent can vanish from the index, and a crash in the middle of a rewrite leaves a document that cannot be read.", "Sin bloqueo, dos agentes que leen el *manifest* a la vez escriben cada uno una versión sin la entrada del otro, así que un agente terminado puede desaparecer del índice, y un fallo en mitad de una reescritura deja un documento ilegible."),
       "c": ("A crash between that call and the state write leaves \"done\" with nothing saved; the entry must be written only after the state file is complete, or missing work is reused as if it were done.", "Un fallo entre esa llamada y la escritura del estado deja «terminado» sin nada guardado; la entrada debe escribirse solo cuando el archivo de estado está completo, o el trabajo ausente se reutiliza como si estuviera hecho."),
       "d": ("A file can exist half-written when a crash interrupts the write, so existence says nothing about completeness; nothing lists which files were completed.", "Un archivo puede existir a medio escribir cuando un fallo interrumpe la escritura, así que existir no dice nada de estar completo; nada lista cuáles se completaron.")},
      [GUIDE]),

    q(314, "sc-4", "intermediate", ["k2", "s2"],
      ("An agent has spent a week exploring an insurance-claims codebase and keeps a sound notes file (about forty lines): each entry has a path, a symbol and a one-line description. On Thursday it is asked which module computes the deductible and answers that such logic usually lives in a deductible service class. Monday's entry reads claims/policy.py::DeductibleRule. The team's policy: any answer that depends on earlier findings must be preceded by consulting the notes file. What is the gap, and what closes it?",
       "Un agente ha pasado una semana explorando un código de gestión de siniestros de seguros y mantiene un archivo de notas correcto (unas cuarenta líneas): cada entrada tiene una ruta, un símbolo y una descripción de una línea. El jueves le preguntan qué módulo calcula el deducible y responde que esa lógica suele vivir en una clase de servicio de deducibles. La entrada del lunes dice claims/policy.py::DeductibleRule. La política del equipo: toda respuesta que dependa de hallazgos anteriores debe ir precedida de la consulta del archivo de notas. ¿Cuál es la laguna y qué la cierra?"),
      [("a", "Nothing makes the agent open the notes before it answers; add a step that reads the file before any answer using earlier findings.",
        "Nada obliga al agente a abrir las notas antes de responder; agregar un paso que lea el archivo antes de cualquier respuesta que se apoye en hallazgos anteriores."),
       ("b", "The entries are too thin to answer from; lengthen each into a paragraph of surrounding code so that a lookup returns enough to answer.",
        "Las entradas son demasiado escuetas para responder con ellas; alargar cada una hasta un párrafo de código circundante para que una consulta devuelva lo suficiente."),
       ("c", "The file has grown past what the window can hold; split it into one file per day and keep only the latest day in the window.",
        "El archivo creció más de lo que cabe en la ventana; dividirlo en un archivo por día y mantener en la ventana solo el último día."),
       ("d", "The agent should write each finding twice, once in the notes and once in its own reply, so that the window holds a second copy.",
        "El agente debería escribir cada hallazgo dos veces, una en las notas y otra en su propia respuesta, para que la ventana contenga una segunda copia.")],
      ["a"],
      ("The finding was recorded well but never retrieved: when notes are not consulted, the agent falls back on what such code usually looks like. A read step before each dependent answer puts the entry in front of it.",
       "El hallazgo se registró bien pero nunca se recuperó: cuando las notas no se consultan, el agente recurre a cómo suele ser ese código. Un paso de lectura antes de cada respuesta dependiente pone la entrada delante del agente."),
      {"b": ("The entry already holds what the question needs, a path and a symbol; a longer entry would be no more likely to be opened, and paragraphs of code make the file heavier to load.", "La entrada ya contiene lo que la pregunta necesita, una ruta y un símbolo; una entrada más larga no tendría más probabilidades de abrirse, y los párrafos de código vuelven más pesado el archivo."),
       "c": ("The file here is small, and splitting it by day adds files that still have to be opened; the missing step is the opening, not the size.", "El archivo aquí es pequeño, y dividirlo por día agrega archivos que igualmente hay que abrir; lo que falta es la apertura, no el tamaño."),
       "d": ("A copy in the reply sits in the same window that was lost, so it vanishes the same way, and nothing makes the agent look at it any more than at the notes.", "Una copia en la respuesta está en la misma ventana que se perdió, así que desaparece del mismo modo, y nada hace que el agente la mire más que las notas.")},
      [GUIDE]),

    q(315, "sc-4", "intermediate", ["k1"],
      ("A team's exploration agent began describing modules in generic terms after about two hours of reading, so they moved it to a model whose window is five times larger. That worked for a day. Three days later the same generic answers came back, on an exploration that now reads far more code. What does this show, and what should the team do?",
       "El agente de exploración de un equipo empezó a describir los módulos en términos genéricos tras unas dos horas de lectura, y lo pasaron a un modelo con una ventana cinco veces mayor. Funcionó durante un día. Tres días después volvieron las mismas respuestas genéricas, en una exploración que ahora lee mucho más código. ¿Qué demuestra esto y qué debe hacer el equipo?"),
      [("a", "The effect follows the volume read, so findings go outside the window: notes for them, delegated reading for bulk.",
        "El efecto sigue al volumen leído, así que los hallazgos van fuera de la ventana: notas para lo encontrado y lectura delegada para lo voluminoso."),
       ("b", "Route the work to a model with a one-million-token window and rely on automatic compaction whenever the window fills.",
        "Pasar el trabajo a un modelo con una ventana de un millón de tokens y confiar en la compactación automática cada vez que la ventana se llene."),
       ("c", "Run one session per module with no shared record between them, so that no single window ever holds much.",
        "Hacer una sesión por módulo sin ningún registro compartido entre ellas, para que ninguna ventana contenga mucho."),
       ("d", "The agent needs firmer instructions to cite specifics, and a clearer instruction will stop it from answering generically.",
        "El agente necesita instrucciones más firmes para citar datos concretos, y una instrucción más clara hará que deje de responder de forma genérica.")],
      ["a"],
      ("The effect followed the volume, not the window size; a larger window moved it later, so the durable fix is to stop depending on the window for findings.",
       "El efecto siguió al volumen y no al tamaño de la ventana; una ventana mayor lo desplazó más adelante, así que la solución duradera es dejar de depender de la ventana para los hallazgos."),
      {"b": ("Automatic compaction decides for itself what to keep and leaves no record a reviewer can open, so day-one specifics are the detail most likely to be compressed away; the findings still live inside a window.", "La compactación automática decide por su cuenta qué conservar y no deja ningún registro que un revisor pueda abrir, así que los datos concretos del primer día son el detalle que más probablemente se comprima; los hallazgos siguen viviendo dentro de una ventana."),
       "c": ("Separate sessions start empty, so each one rediscovers what the last one found, and with no record shared between them nothing ties the findings together into one picture.", "Las sesiones separadas empiezan vacías, así que cada una redescubre lo que halló la anterior, y sin un registro compartido nada une los hallazgos en una sola imagen."),
       "d": ("An instruction can ask for specifics but cannot restore a finding that is no longer in front of the agent; with nothing to cite, the agent falls back on generalities.", "Una instrucción puede pedir datos concretos, pero no devuelve un hallazgo que ya no está delante del agente; sin nada que citar, el agente recurre a generalidades.")},
      [GUIDE]),

    q(316, "sc-2", "intermediate", ["s2", "s5"],
      ("During a refactor in Claude Code, the developer has identified fourteen feature-flag names that must all be removed. The list has to be exact: a missed name leaves dead code, and a wrong name deletes live code. The session is about to be compacted. What is the safest practice?",
       "Durante una refactorización en Claude Code, el desarrollador ha identificado catorce nombres de *feature flags* que deben eliminarse todos. La lista tiene que ser exacta: un nombre omitido deja código muerto y un nombre equivocado borra código vivo. La sesión está a punto de compactarse. ¿Cuál es la práctica más segura?"),
      [("a", "Write the list to a file, compact, then read the file back before making any edit.",
        "Escribir la lista en un archivo, compactar y volver a leer el archivo antes de hacer cualquier edición."),
       ("b", "Compact with instructions to keep the list of flag names, and rely on the summary for the list.",
        "Compactar con instrucciones de conservar la lista de nombres de *flags*, y confiar en el resumen para la lista."),
       ("c", "Compact first, then have the agent rebuild the list by searching the code again.",
        "Compactar primero y luego hacer que el agente reconstruya la lista buscando de nuevo en el código."),
       ("d", "Have the agent repeat the list in its last message before compacting, since recent messages are summarised most faithfully.",
        "Hacer que el agente repita la lista en su último mensaje antes de compactar, porque los mensajes recientes se resumen con más fidelidad.")],
      ["a"],
      ("A summary is short prose and cannot guarantee fourteen exact names; a file keeps them exactly, survives the compaction and is reread before the edit that depends on it.",
       "Un resumen es prosa breve y no puede garantizar catorce nombres exactos; un archivo los conserva tal cual, sobrevive a la compactación y se vuelve a leer antes de la edición que depende de él."),
      {"b": ("Instructions improve what the summary keeps but do not make it exact; one altered or dropped name is enough to delete live code.", "Las instrucciones mejoran lo que conserva el resumen pero no lo vuelven exacto; basta un nombre alterado u omitido para borrar código vivo."),
       "c": ("A fresh search reproduces whatever the search finds, which may not be the set the developer had decided on, and it repeats the discovery already paid for.", "Una búsqueda nueva reproduce lo que la búsqueda encuentre, que puede no ser el conjunto que el desarrollador había decidido, y repite un descubrimiento ya pagado."),
       "d": ("Recent messages are still compressed by the summary, and nothing guarantees the repeated list survives it unchanged; it is the same reliance on prose.", "Los mensajes recientes también los comprime el resumen, y nada garantiza que la lista repetida sobreviva sin cambios; es la misma dependencia de la prosa.")},
      [GUIDE]),

    q(317, "sc-4", "advanced", ["k4", "s4"],
      ("A nightly documentation job runs twenty per-package agents, and each package's page links to the packages it imports. After a crash, the coordinator reloads its manifest: fifteen agents finished with valid saved state, three never finished, and two finished but a file they read has changed since. The policy: a rerun agent must not repeat discovery already paid for, and must not be handed anything that is no longer true. What does the coordinator put in the prompt of each of the five agents it reruns?",
       "Un trabajo nocturno de documentación ejecuta veinte agentes, uno por paquete, y la página de cada paquete enlaza los paquetes que importa. Tras un fallo, el coordinador recarga su *manifest*: quince agentes terminaron con estado guardado válido, tres nunca terminaron y dos terminaron pero un archivo que leyeron ha cambiado desde entonces. La política: un agente que se repite no debe repetir un descubrimiento ya pagado ni recibir nada que ya no sea cierto. ¿Qué pone el coordinador en el prompt de cada uno de los cinco agentes que vuelve a ejecutar?"),
      [("a", "For each agent, the one-line saved results of the valid agents whose packages it imports and, for the two changed ones, a note of which file changed.",
        "Para cada agente, los resultados guardados de una línea de los agentes válidos cuyos paquetes importa y, para los dos afectados por un cambio, una nota de qué archivo cambió."),
       ("b", "Only the task itself, so that no finding from a run that crashed midway can carry an error into the new one.",
        "Solo la tarea en sí, para que ningún hallazgo de una ejecución que falló a medias pueda llevar un error a la nueva."),
       ("c", "The one-line saved results of the fifteen valid agents only, and nothing about the two changed ones, since anything stale is then kept out of every prompt.",
        "Los resultados guardados de una línea de los quince agentes válidos únicamente, y nada sobre los dos afectados por un cambio, ya que así se deja fuera de todos los *prompts* cualquier dato obsoleto."),
       ("d", "The full transcripts of the crashed run, so that the rerun agents can resume exactly at the point where the others stopped.",
        "Las transcripciones completas de la ejecución que falló, para que los agentes que se repiten puedan reanudar exactamente donde se detuvieron los demás.")],
      ["a"],
      ("Each rerun agent needs the short results of the neighbours it builds on, and a changed agent needs to know where to look again; that avoids rediscovery and hands over nothing stale.",
       "Cada agente que se repite necesita los resultados breves de los vecinos en los que se apoya, y un agente afectado necesita saber dónde volver a mirar; así se evita redescubrir y no se entrega nada obsoleto."),
      {"b": ("Valid saved findings are not contaminated by the crash, and starting empty makes the rerun agents repeat the discovery that the saved state exists to avoid.", "Los hallazgos guardados válidos no quedan contaminados por el fallo, y empezar de cero obliga a los agentes a repetir el descubrimiento que el estado guardado existe para evitar."),
       "c": ("Leaving the changed agents out of the prompts removes the stale detail, but it also withholds which file moved, so the two changed agents have no pointer and must redo discovery across their whole package, which the policy forbids; the fifteen results are also more than any single rerun agent needs.", "Dejar fuera a los agentes afectados quita el dato obsoleto, pero también oculta qué archivo se movió, así que los dos agentes afectados no tienen ningún puntero y deben repetir el descubrimiento en todo su paquete, lo que la política prohíbe; los quince resultados son además más de lo que necesita cada agente que se repite."),
       "d": ("Transcripts are the evidence, not the findings; they are large, include the unfinished work that cannot be trusted, and do not say which file changed.", "Las transcripciones son la evidencia y no los hallazgos; son grandes, incluyen el trabajo sin terminar en el que no se puede confiar y no dicen qué archivo cambió.")},
      [GUIDE]),

    q(318, "sc-4", "intermediate", ["k3"],
      ("As of the documentation consulted on 2026-12-06: on a large service codebase, a team runs Claude Code with subagents doing the bulk reading, and the main session is compacted several times a day. A reviewer must be able to audit exactly which files the subagents opened, and the audit may not depend on what the agents chose to report. What does the team rely on?",
       "Según la documentación consultada el 2026-12-06: sobre un código de servicios grande, un equipo usa Claude Code con subagentes que hacen la lectura voluminosa, y la sesión principal se compacta varias veces al día. Un revisor debe poder auditar exactamente qué archivos abrieron los subagentes, y la auditoría no puede depender de lo que los agentes decidieron informar. ¿En qué se apoya el equipo?"),
      [("a", "The subagents' separately stored transcripts, which compacting the main session does not alter.",
        "Las transcripciones que los subagentes dejan guardadas aparte, que la compactación de la conversación principal no altera."),
       ("b", "The summary that /compact produces, run with instructions to list every file any subagent opened.",
        "El resumen que produce /compact, ejecutado con instrucciones de listar cada archivo que abrió cualquier subagente."),
       ("c", "The final message of each subagent, with its instructions requiring it to list every file it opened.",
        "El mensaje final de cada subagente, con instrucciones que le exigen listar cada archivo que abrió."),
       ("d", "A notes file in which the main agent copies each subagent's file list as the replies arrive.",
        "Un archivo de notas en el que el agente principal copia la lista de archivos de cada subagente a medida que llegan las respuestas.")],
      ["a"],
      ("The documentation says subagent transcripts are stored in separate files and are unaffected when the main conversation compacts; they record what was opened without relying on anyone's report.",
       "La documentación dice que las transcripciones de los subagentes se guardan en archivos aparte y no les afecta que la conversación principal se compacte; registran lo abierto sin depender del informe de nadie."),
      {"b": ("A summary is prose written by the model about the main conversation, which never saw the subagents' file opens, so it cannot be an audit record and may omit entries.", "Un resumen es prosa escrita por el modelo sobre la conversación principal, que nunca vio las aperturas de archivos de los subagentes, así que no puede ser un registro de auditoría y puede omitir entradas."),
       "c": ("The list is self-reported and reaches the main conversation, where compaction can later compress it; it is exactly the dependence on what the agents report that the audit excludes.", "La lista la informa el propio agente y llega a la conversación principal, donde la compactación puede comprimirla después; es justo la dependencia de lo que los agentes informan que la auditoría excluye."),
       "d": ("The copy depends on the main agent transcribing each list faithfully, and the lists themselves are self-reported, so it adds a second point of failure rather than an independent record.", "La copia depende de que el agente principal transcriba fielmente cada lista, y las listas mismas las informan los agentes, así que agrega un segundo punto de fallo en lugar de un registro independiente.")},
      [GUIDE, DOCS], basis="docs"),

    q(319, "sc-3", "advanced", ["k3", "s1"],
      ("A coordinator for a research report has seven independent sub-questions, one per country, about local regulation. Each needs several long documents to be read. Its rule: each answer must come from specifics read fresh, not from detail that a long window has gradually lost, and the coordinator's own window must stay small. How should it use subagents?",
       "Un coordinador de un informe de investigación tiene siete subpreguntas independientes, una por país, sobre la regulación local. Cada una exige leer varios documentos largos. Su regla: cada respuesta debe salir de datos concretos leídos de nuevo, no de detalle que una ventana larga haya ido perdiendo, y la ventana del propio coordinador debe seguir siendo pequeña. ¿Cómo debe usar los subagentes?"),
      [("a", "One subagent for each sub-question, each with its own prompt and a short, fixed format for its reply.",
        "Un subagente por subpregunta, cada uno con su propio prompt y un formato breve y fijo para su respuesta."),
       ("b", "Two subagents, each working through half of the sub-questions in turn.",
        "Dos subagentes, cada uno con la mitad de las subpreguntas en orden."),
       ("c", "One subagent per sub-question, each asked to return the full text of the passages it relied on.",
        "Un subagente por subpregunta, y a cada uno se le pide devolver el texto completo de los pasajes en que se apoyó."),
       ("d", "No subagents: the coordinator reads the documents of all seven countries in its own window and writes the answers once the last one is read.",
        "Ningún subagente: el coordinador lee en su propia ventana los documentos de los siete países y redacta las respuestas cuando termina de leer el último.")],
      ["a"],
      ("Each sub-question gets a window of its own that holds only its documents, and the coordinator receives seven short replies; the replies are small and every answer was read fresh.",
       "Cada subpregunta recibe una ventana propia que contiene solo sus documentos, y el coordinador recibe siete respuestas breves; las respuestas son pequeñas y cada una se leyó de nuevo."),
      {"b": ("Each window still fills with the documents of three or four countries, so the later answers in each half rest on a window that has already lost the earlier detail.", "Cada ventana se llena igualmente con los documentos de tres o cuatro países, así que las últimas respuestas de cada mitad se apoyan en una ventana que ya perdió el detalle anterior."),
       "c": ("Returning whole passages sends seven sets of documents into the coordinator's window, which removes the isolation that delegation was meant to give.", "Devolver pasajes completos envía siete conjuntos de documentos a la ventana del coordinador, lo que elimina el aislamiento que la delegación debía dar."),
       "d": ("All seven countries' documents share one window, so the detail of the earliest countries is what has been lost by the time the answers are written.", "Los documentos de los siete países comparten una ventana, así que el detalle de los primeros países es lo que se ha perdido cuando se redactan las respuestas.")},
      [GUIDE]),

]


# Stable option IDs follow the final order; the correct option is moved so keys do not cluster on "a".
_KEY_POSITION = {308: 2, 309: 1, 310: 3, 311: 0, 312: 2, 313: 3, 314: 1, 315: 2, 316: 0, 317: 3, 318: 1, 319: 2}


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
