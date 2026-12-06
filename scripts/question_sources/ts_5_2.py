"""Authoring source for the original TS 5.2 practice questions (EN/ES).

    python3 scripts/question_sources/ts_5_2.py
Reuses the review-preserving merge from ts_1_1.py (same content_hash and metadata rules).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ts_1_1 import merge_into_bank  # noqa: E402

GUIDE = {"source": "guide", "ref": "CCAR-F Exam Guide v1.1, TS 5.2", "pages": "21"}
DOCS = {"source": "docs", "ref": "Handle approvals and user input (Agent SDK)", "url": "https://code.claude.com/docs/en/agent-sdk/user-input"}
SCOPE: dict = {"q-0293": ("complementary", "Applies the guide's clarification idea to the Agent SDK's clarifying-question tool and its limits in subagents, which come from the product documentation.")}


_EN_TERMS = __import__("re").compile(r"(?<![*\w`-])(prompts?|pipeline|fixtures|null|retry|enum|commit|release|push|diff|handler)(?![*\w`-])")


def it(text: str) -> str:
    """Spanish prose keeps these English technical terms in italics."""
    return _EN_TERMS.sub(lambda m: f"*{m.group(1)}*", text)


def q(n, scenario, difficulty, ks, stem, options, correct, explanation, distractors, refs, basis="guide"):
    return {
        "question_id": f"q-{n:04d}", "certification_id": "ccar-f", "scenario_id": scenario, "domain_id": "d5",
        "task_statement_ids": ["ts-5.2"], "ks_ids": ks, "difficulty": difficulty,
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

    q(284, "sc-1", "basic", ["k1"],
      ("A support agent for a regional gym chain can look up memberships, book classes and process freezes. Which of these situations is the clearest reason to hand the member to a person?",
       "Un agente de soporte de una cadena regional de gimnasios puede consultar membresías, reservar clases y tramitar congelaciones. ¿Cuál de estas situaciones es el motivo más claro para pasar al socio con una persona?"),
      [("a", "A member asks to transfer a membership to a relative, and the terms say nothing on transfers.",
        "Un socio pide traspasar su membresía a un familiar y los términos no dicen nada sobre traspasar membresías."),
       ("b", "A member needs a freeze and a plan change together, which takes four tool calls to complete.",
        "Un socio necesita una congelación y un cambio de plan a la vez, lo que exige cuatro llamadas a herramientas."),
       ("c", "A member writes in capitals about a double charge that the terms say is reversed on request.",
        "Un socio escribe en mayúsculas sobre un cobro doble que los términos dicen que se revierte a solicitud."),
       ("d", "A member asks about a class format the agent has not met before, though the timetable lists it.",
        "Un socio pregunta por un formato de clase que el agente no conocía, aunque el horario lo incluye.")],
      ["a"],
      ("A gap in the written rules is something the agent cannot settle by trying harder, so a person must decide; the other situations are long, loud or unfamiliar but covered.",
       "Un vacío en las reglas escritas no se resuelve intentándolo con más esfuerzo, así que debe decidir una persona; las otras situaciones son largas, ruidosas o poco habituales, pero están cubiertas."),
      {"b": ("The number of calls measures effort, not authority; the request is covered and can be finished by the agent.", "El número de llamadas mide esfuerzo, no autoridad; la solicitud está cubierta y el agente puede terminarla."),
       "c": ("Tone does not change what the terms allow; the reversal is within the agent's reach, so the right move is to acknowledge and fix it.", "El tono no cambia lo que permiten los términos; la reversión está al alcance del agente, así que lo correcto es reconocer el enojo y resolverlo."),
       "d": ("Being unfamiliar to the agent is not a gap in the policy; the timetable answers the question.", "Que algo sea nuevo para el agente no es un vacío en la política; el horario responde la pregunta.")},
      [GUIDE]),

    q(285, "sc-1", "intermediate", ["k3"],
      ("A team routes conversations to people when a sentiment score drops below a threshold, or when the agent reports under 0.6 confidence in its own answer. After a month, reviewers find many needless transfers and several requests outside the written rules that the agent answered itself. What best explains this?",
       "Un equipo deriva las conversaciones a personas cuando una puntuación de sentimiento baja de un umbral, o cuando el agente informa una confianza menor de 0.6 en su propia respuesta. Tras un mes, los revisores encuentran muchos traspasos innecesarios y varias solicitudes fuera de las reglas escritas que el agente respondió por su cuenta. ¿Qué lo explica mejor?"),
      [("a", "Neither signal shows whether the rules allow the action: one tracks tone, the other the model's own certainty.",
        "Ninguna señal indica si las reglas permiten la acción: una mide el tono y la otra la seguridad que declara el modelo."),
       ("b", "The thresholds are set badly, and moving both would catch the missed requests without adding needless transfers.",
        "Los umbrales están mal fijados, y moverlos ambos captaría las solicitudes omitidas sin agregar traspasos innecesarios."),
       ("c", "The sentiment score should be computed over the whole conversation instead of the newest message.",
        "La puntuación de sentimiento debería calcularse sobre toda la conversación y no sobre el mensaje más reciente."),
       ("d", "The confidence report is sound, and the missed requests come from too few examples in the prompt.",
        "El informe de confianza es sólido, y las solicitudes omitidas se deben a pocos ejemplos en el *prompt*.")],
      ["a"],
      ("Both numbers describe something other than coverage by the rules, so a request outside them can arrive calm and sure, and a covered one can arrive angry.",
       "Ambas cifras describen algo distinto de la cobertura de las reglas, así que una solicitud fuera de ellas puede llegar tranquila y segura, y una cubierta puede llegar enojada."),
      {"b": ("No threshold links either signal to coverage, so moving it only trades one kind of miss for another.", "Ningún umbral vincula una señal con la cobertura, así que moverlo solo cambia un tipo de fallo por otro."),
       "c": ("A better-averaged score still measures tone, and a calm customer with an uncovered request still scores calm.", "Una puntuación mejor promediada sigue midiendo el tono, y un cliente tranquilo con una solicitud no cubierta sigue puntuando como tranquilo."),
       "d": ("More examples might help the decisions, but the confidence number would stay the model's own report and would still not show coverage by the rules.", "Más ejemplos podrían ayudar a las decisiones, pero la cifra de confianza seguiría siendo el informe del propio modelo y seguiría sin mostrar la cobertura de las reglas.")},
      [GUIDE]),

    q(286, "sc-1", "intermediate", ["k2", "s2"],
      ("A support agent for an online language school can fix a student's course-access problem in two tool calls. The student writes: \"Please transfer me to a person.\" What should the agent do?",
       "Un agente de soporte de una escuela de idiomas en línea puede arreglar en dos llamadas a herramientas el problema de acceso de una estudiante. La estudiante escribe: «Por favor, pásame con una persona.» ¿Qué debe hacer el agente?"),
      [("a", "Hand over at once, passing on whatever is already known about the case so far.",
        "Pasar el caso de inmediato, entregando todo lo que ya se sabe de él hasta ese momento."),
       ("b", "Finish the two-call fix first, since that is quicker than waiting for a person.",
        "Terminar primero el arreglo de dos llamadas, que lleva menos que esperar a una persona."),
       ("c", "Ask why a person is wanted, handing over only if the reason is beyond the agent.",
        "Preguntar por qué quiere una persona y traspasar solo si el motivo excede al agente."),
       ("d", "Run the account lookups first so that the person receives a full picture.",
        "Hacer primero las consultas de la cuenta, para que la persona reciba un panorama completo.")],
      ["a"],
      ("A clear request for a person is honoured immediately; what is known so far travels with the case, so no investigation is needed first.",
       "Una petición clara de una persona se atiende de inmediato; lo ya sabido viaja con el caso, así que no hace falta investigar antes."),
      {"b": ("It is the right action at the wrong moment: the student has already chosen, and finishing first overrides that choice.", "Es la acción correcta en el momento equivocado: la estudiante ya eligió, y terminar primero anula esa elección."),
       "c": ("Questioning the request turns it into a negotiation and delays what was clearly asked for.", "Cuestionar la petición la convierte en una negociación y retrasa lo que se pidió con claridad."),
       "d": ("The lookups delay the transfer, and the person can read the account on arrival; what the agent already knows is enough to pass on.", "Las consultas retrasan el traspaso, y la persona puede leer la cuenta al llegar; lo que el agente ya sabe basta para entregarlo.")},
      [GUIDE]),

    q(287, "sc-1", "intermediate", ["k2", "s3"],
      ("A customer of an online course platform writes: \"This is the second time my certificate link has broken. Unbelievable.\" She does not ask for anyone, and the agent can regenerate the link with one tool call. Under the unit's policy of offering the fix itself, which response fits best?",
       "Una clienta de una plataforma de cursos en línea escribe: «Es la segunda vez que se rompe el enlace de mi certificado. Increíble.» No pide hablar con nadie, y el agente puede regenerar el enlace con una llamada a una herramienta. Según la política de la unidad de ofrecer el arreglo mismo, ¿qué respuesta encaja mejor?"),
      [("a", "Acknowledge the frustration and offer to regenerate the link now; move to a person only if she asks.",
        "Reconocer la frustración y ofrecer regenerar el enlace ahora; pasar a una persona solo si ella la pide."),
       ("b", "Move her to a person at once, because a customer who has failed twice is unlikely to accept an automated fix.",
        "Pasarla de inmediato a una persona, porque una clienta que ya falló dos veces difícilmente aceptará un arreglo automático."),
       ("c", "Regenerate the link without comment, since a fast result is the best apology.",
        "Regenerar el enlace sin comentarios, porque un resultado rápido es la mejor disculpa."),
       ("d", "Offer to regenerate the link, but first ask whether she would prefer to speak to a person instead.",
        "Ofrecer regenerar el enlace, pero antes preguntarle si prefiere hablar con una persona.")],
      ["a"],
      ("Frustration alone is not a request for a person; acknowledging it and offering the fix serves her, and her own words decide whether to hand over.",
       "La frustración por sí sola no es una petición de una persona; reconocerla y ofrecer el arreglo la atiende, y sus propias palabras deciden si se pasa el caso."),
      {"b": ("It treats a mood as a request and assumes what she would accept, which no one asked.", "Trata un estado de ánimo como una petición y supone lo que ella aceptaría, algo que nadie preguntó."),
       "c": ("The fix is right but silence about the failure reads as not having listened; acknowledging it costs one sentence.", "El arreglo es correcto, pero callar sobre el fallo parece no haber escuchado; reconocerlo cuesta una frase."),
       "d": ("It hands the decision to her before trying the fix, although she did not ask for anyone; the offer should be the fix.", "Le entrega la decisión antes de intentar el arreglo, aunque no pidió a nadie; la oferta debe ser el arreglo.")},
      [GUIDE]),

    q(288, "sc-1", "advanced", ["k2", "s3"],
      ("A support agent's prompt says to offer the fix once to a frustrated customer and to transfer if the customer repeats a preference to speak to someone; it treats a first mild remark such as \"I would rather talk to someone\" as a preference, not a demand. In testing, a customer makes that remark in three consecutive messages and gets the offer each time. The log shows that each request holds the system prompt and only the newest customer message. Which change addresses the cause?",
       "El *prompt* de un agente de soporte indica ofrecer el arreglo una vez a un cliente frustrado y traspasar si el cliente repite su preferencia por hablar con alguien; trata un primer comentario leve como «preferiría hablar con alguien» como una preferencia, no como una petición. En una prueba, un cliente hace ese comentario en tres mensajes seguidos y recibe la oferta cada vez. El registro muestra que cada petición contiene el *system prompt* y solo el mensaje más reciente del cliente. ¿Qué cambio aborda la causa?"),
      [("a", "Send the earlier turns with each request, or at least a record of the offer already made.",
        "Enviar los turnos anteriores en cada petición, o al menos un registro de la oferta ya hecha."),
       ("b", "Add a line to the prompt saying that the agent must never offer the same fix twice in a row.",
        "Agregar al *prompt* una línea que diga que el agente nunca debe ofrecer dos veces seguidas el mismo arreglo."),
       ("c", "Change the rule so that every mild remark about a person triggers a transfer.",
        "Cambiar la regla para que todo comentario leve sobre una persona active un traspaso."),
       ("d", "Add another worked example of a transfer after a repeated request to the prompt.",
        "Agregar al *prompt* otro ejemplo resuelto de traspaso tras una petición repetida.")],
      ["a"],
      ("The rule depends on knowing what was already offered, and a request that holds only the newest message cannot show that; the fix is to carry it.",
       "La regla depende de saber qué se ofreció ya, y una petición que solo contiene el mensaje más reciente no puede mostrarlo; la solución es llevarlo."),
      {"b": ("The line cannot be followed if the request does not show that an offer was made.", "La línea no puede cumplirse si la petición no muestra que se hizo una oferta."),
       "c": ("It makes every mild remark a transfer, removing the offer-first behaviour: it treats the symptom and changes the policy instead of fixing the missing state.", "Convierte todo comentario leve en un traspaso y elimina el comportamiento de ofrecer primero: trata el síntoma y cambia la política en lugar de arreglar el estado que falta."),
       "d": ("An example helps the model apply the rule, but it still has nothing in the request to tell it that the offer was made.", "Un ejemplo ayuda al modelo a aplicar la regla, pero sigue sin tener nada en la petición que le diga que la oferta se hizo.")},
      [GUIDE]),

    q(289, "sc-1", "intermediate", ["k1", "s4"],
      ("A telehealth scheduling agent's written policy covers cancelling and rebooking visits up to 24 hours ahead. A patient asks whether a relative may join the video visit as an interpreter. The policy does not mention interpreters or other attendees. What should the agent do?",
       "La política escrita de un agente de citas de telemedicina cubre cancelar y reprogramar visitas con hasta 24 horas de antelación. Un paciente pregunta si un familiar puede unirse a la videoconsulta como intérprete. La política no menciona intérpretes ni otros asistentes. ¿Qué debe hacer el agente?"),
      [("a", "Hand the case to a person, with the request and the policy sections already checked.",
        "Pasar el caso a una persona, con la solicitud y las secciones de la política que ya se revisaron."),
       ("b", "Say it is fine, because nothing in the policy forbids another attendee.",
        "Decir que es posible, porque nada en la política prohíbe a otro asistente."),
       ("c", "Say it is not allowed, because the policy lists only the actions that are permitted.",
        "Decir que no está permitido, porque la política solo enumera las acciones permitidas."),
       ("d", "Say it is probably fine, and note the case so that staff can reverse the answer if needed.",
        "Decir que probablemente no hay problema y anotar el caso para que el personal pueda revertir la respuesta si hace falta.")],
      ["a"],
      ("Silence in the policy is neither permission nor prohibition, so the decision belongs to someone with the authority to make it.",
       "El silencio de la política no es ni permiso ni prohibición, así que la decisión corresponde a quien tiene autoridad para tomarla."),
      {"b": ("Silence is not permission; the answer would create a commitment that nobody with authority made.", "El silencio no es permiso; la respuesta crearía un compromiso que nadie con autoridad asumió."),
       "c": ("Silence is not prohibition either; refusing invents a rule the policy does not contain.", "El silencio tampoco es prohibición; negarse inventa una regla que la política no contiene."),
       "d": ("A hedged answer still sets the patient's expectation, and reversing it later costs more than asking now.", "Una respuesta con reservas igual crea una expectativa en el paciente, y revertirla después cuesta más que preguntar ahora.")},
      [GUIDE]),

    q(290, "sc-1", "advanced", ["s1"],
      ("A prompt for a support agent says only: \"Escalate difficult cases.\" Reviewers find that near-identical requests are sometimes transferred and sometimes resolved, and nobody can say which outcome was intended. Which revision is most likely to make decisions consistent?",
       "Un *prompt* para un agente de soporte dice solamente: «Escala los casos difíciles.» Los revisores comprueban que solicitudes casi idénticas unas veces se traspasan y otras se resuelven, y nadie sabe cuál era el resultado previsto. ¿Qué revisión tiene más probabilidad de hacer coherentes sus decisiones?"),
      [("a", "Write out when to hand over and when to resolve, with worked cases that sit just either side of each line.",
        "Redactar cuándo se traspasa y cuándo se resuelve, con casos resueltos justo a uno y otro lado de cada frontera."),
       ("b", "Define \"difficult\" as a list of the topics the team finds hardest and transfer any case that mentions them.",
        "Definir «difícil» como una lista de los temas que el equipo considera más duros y traspasar todo caso que los mencione."),
       ("c", "Have the agent label each case 'routine' or 'complex' before replying and transfer the complex ones.",
        "Hacer que el agente etiquete cada caso como «rutinario» o «complejo» antes de responder y traspase los complejos."),
       ("d", "Add a second pass in which another model reviews every resolved case before the reply is sent.",
        "Agregar una segunda pasada en la que otro modelo revise cada caso resuelto antes de enviar la respuesta.")],
      ["a"],
      ("Criteria with examples show the model where the line sits, including the cases that look alike but fall on opposite sides.",
       "Los criterios con ejemplos muestran al modelo dónde está la línea, incluidos los casos que se parecen pero caen en lados opuestos."),
      {"b": ("A hard topic is not the same as a gap in the rules, so covered requests on those topics would still be transferred.", "Un tema duro no es lo mismo que un vacío en las reglas, así que las solicitudes cubiertas sobre esos temas se seguirían traspasando."),
       "c": ("The label is the agent's own reading of 'difficult' again, so the ambiguity moves into the label without being defined.", "La etiqueta es de nuevo la lectura que hace el propio agente de «difícil», así que la ambigüedad se traslada a la etiqueta sin quedar definida."),
       "d": ("A reviewer can catch some mistakes, at the cost of a second call on every case, but it does not tell the agent the criteria it is missing.", "Un revisor puede detectar algunos errores, a costa de una segunda llamada en cada caso, pero no le dice al agente los criterios que le faltan.")},
      [GUIDE]),

    q(291, "sc-1", "basic", ["k4", "s5"],
      ("A library helpdesk agent searches for a member by surname and receives three records. The member wants to extend a loan. What should the agent do?",
       "Un agente de atención de una biblioteca busca a un socio por apellido y recibe tres registros. El socio quiere ampliar un préstamo. ¿Qué debe hacer el agente?"),
      [("a", "Ask for one more identifier, such as the card number, that tells the three records apart.",
        "Pedir un dato más de identificación, como el número de carné, que distinga los tres registros."),
       ("b", "Read out the first names and towns in the three records and ask which one is the member.",
        "Leer los nombres y las ciudades de los tres registros y preguntar cuál es el del socio."),
       ("c", "Use the record with the most recent loan, since that member is the likeliest to be asking.",
        "Usar el registro con el préstamo más reciente, porque ese socio es el más probable de estar preguntando."),
       ("d", "Pass the member to a person, because the agent cannot be sure who is asking.",
        "Pasar al socio con una persona, porque el agente no puede estar seguro de quién pregunta.")],
      ["a"],
      ("Several matches need one more fact from the member, and asking for it settles the doubt without guessing or disclosing anything.",
       "Varias coincidencias necesitan un dato más del socio, y pedirlo resuelve la duda sin adivinar ni revelar nada."),
      {"b": ("It discloses other members' details to someone who may not be one of them.", "Revela datos de otros socios a alguien que quizá no sea ninguno de ellos."),
       "c": ("The most recent loan is a guess about identity, and a wrong guess changes someone else's loan.", "El préstamo más reciente es una suposición sobre la identidad, y una suposición errónea modifica el préstamo de otra persona."),
       "d": ("The agent can settle this by asking, so handing over uses a person for a question the member can answer in one line.", "El agente puede resolverlo preguntando, así que traspasar usa a una persona para algo que el socio responde en una línea.")},
      [GUIDE]),

    q(292, "sc-4", "intermediate", ["k4", "s5"],
      ("A developer asks an exploration agent, built with the Agent SDK and its Grep and Read tools, to make `render_invoice` skip zero-value lines. Grep finds a function of that name in `pdf/layout.py` and another in `email/layout.py`. How should the agent proceed?",
       "Un desarrollador pide a un agente de exploración, construido con el Agent SDK y sus herramientas Grep y Read, que haga que `render_invoice` omita las líneas de valor cero. Grep encuentra una función con ese nombre en `pdf/layout.py` y otra en `email/layout.py`. ¿Cómo debe proceder el agente?"),
      [("a", "Ask the developer which file is meant, and name both paths in the question.",
        "Preguntar al desarrollador qué archivo quiere, nombrando ambas rutas en la pregunta."),
       ("b", "Edit the file with more callers, since it is probably the main version.",
        "Editar el archivo con más llamadas, por ser probablemente la versión principal."),
       ("c", "Edit both files, so that behaviour stays consistent whichever one was meant.",
        "Editar ambos archivos, para que el comportamiento sea coherente sea cual sea el que se quería."),
       ("d", "Edit the file touched in the latest commit, where the developer is probably working.",
        "Editar el archivo tocado en la última confirmación, por ser donde probablemente trabaja el desarrollador.")],
      ["a"],
      ("Two valid targets mean the request is ambiguous, and one question names the choice; any rule for picking is a guess about what the developer meant.",
       "Dos destinos válidos significan que la petición es ambigua, y una pregunta nombra la elección; cualquier regla para elegir es una suposición sobre lo que quiso el desarrollador."),
      {"b": ("Caller counts say which file is popular, not which one the developer asked about.", "El número de llamadas dice qué archivo es popular, no cuál pidió el desarrollador."),
       "c": ("Changing both makes an unrequested edit in the file that was not meant, and the developer must find and undo it.", "Cambiar ambos hace una edición no pedida en el archivo que no era, y el desarrollador debe encontrarla y deshacerla."),
       "d": ("The latest commit shows activity, not intent; the developer may be asking about the older file.", "La última confirmación muestra actividad, no intención; el desarrollador puede estar preguntando por el archivo más antiguo.")},
      [GUIDE]),

    q(293, "sc-3", "advanced", ["k4", "s5"],
      ("In a multi-agent research system built with the Agent SDK, the coordinator asks the document-analysis subagent for last quarter's churn figure for a cited report. The subagent finds two tables, `churn_monthly` and `churn_by_cohort`, that could each be meant, and cannot tell which. According to current SDK documentation, how should the question reach the user?",
       "En un sistema de investigación multiagente construido con el Agent SDK, el coordinador pide al subagente de análisis de documentos la cifra de abandono del último trimestre para un informe con citas. El subagente encuentra dos tablas, `churn_monthly` y `churn_by_cohort`, que podrían ser cada una la buscada, y no sabe cuál. Según la documentación actual del SDK, ¿cómo debe llegar la pregunta al usuario?"),
      [("a", "The subagent returns both tables and what tells them apart; the coordinator asks the user.",
        "El subagente devuelve ambas tablas y lo que las distingue; el coordinador pregunta al usuario."),
       ("b", "The subagent calls the SDK's clarifying-question tool itself, so that the user answers directly.",
        "El subagente llama por sí mismo a la herramienta de preguntas aclaratorias del SDK, para que el usuario responda directamente."),
       ("c", "The subagent picks the table with more rows and notes the choice in its report.",
        "El subagente elige la tabla con más filas y anota la elección en su informe."),
       ("d", "The coordinator repeats the request with broader wording until only one table matches.",
        "El coordinador repite la petición con una redacción más amplia hasta que solo coincida una tabla.")],
      ["a"],
      ("The documentation says the clarifying-question tool is not currently available inside subagents, so the ambiguity travels up with what distinguishes the candidates and the coordinator asks.",
       "La documentación indica que la herramienta de preguntas aclaratorias no está disponible por ahora dentro de los subagentes, así que la ambigüedad sube con lo que distingue a las candidatas y el coordinador pregunta."),
      {"b": ("The documentation lists this as a current limitation: the tool is not available in subagents started with the Agent tool.", "La documentación lo señala como una limitación actual: la herramienta no está disponible en los subagentes lanzados con la herramienta Agent."),
       "c": ("A row count says which table is larger, not which one the user means, and a note does not stop the wrong figure.", "Un conteo de filas dice qué tabla es mayor, no cuál quiere el usuario, y una nota no evita la cifra equivocada."),
       "d": ("Broader wording rarely narrows what is meant; it changes the matches, not the user's meaning.", "Una redacción más amplia rara vez acota lo que se quiere decir; cambia las coincidencias, no lo que el usuario quiere decir.")},
      [DOCS, GUIDE], basis="docs"),

    q(294, "sc-6", "advanced", ["k1"],
      ("An extraction system validates each document against a JSON schema and, when validation fails, sends the error back to the model for another attempt. One document fails with the same error after each of three attempts. The team wants a rule for routing documents to a human review queue. Which rule fits best?",
       "Un sistema de extracción valida cada documento contra un esquema JSON y, cuando la validación falla, devuelve el error al modelo para otro intento. Un documento falla con el mismo error tras cada uno de tres intentos. El equipo quiere una regla para enviar documentos a una cola de revisión humana. ¿Qué regla encaja mejor?"),
      [("a", "The same validation error keeps repeating, and the next attempt has nothing to change.",
        "El mismo error de validación se repite y el siguiente intento no tiene nada que cambiar."),
       ("b", "The document comes from a supplier whose earlier documents also failed validation.",
        "El documento procede de un proveedor cuyos documentos anteriores también fallaron la validación."),
       ("c", "The model reports that it is under 80 % sure of its extraction for that document.",
        "El modelo informa que está menos de 80 % seguro de su extracción para ese documento."),
       ("d", "The time spent on the document has passed a fixed limit, whatever happened in between.",
        "El tiempo dedicado al documento ha superado un límite fijo, pase lo que pase entretanto.")],
      ["a"],
      ("Repeated identical failure with nothing left to change is direct evidence that further attempts will not help, so a person must decide; this is the same stalled-case logic as in a conversation.",
       "Un fallo idéntico repetido sin nada que cambiar es evidencia directa de que más intentos no ayudarán, así que debe decidir una persona; es la misma lógica de caso atascado que en una conversación."),
      {"b": ("A supplier's history says nothing about whether attempts on this document can still change; it routes by source, not by progress.", "El historial de un proveedor no dice si los intentos con este documento aún pueden cambiar; enruta por origen, no por avance."),
       "c": ("A self-reported certainty is the unreliable proxy again; it can stay high through repeated failure.", "Una certeza autodeclarada es de nuevo el indicador poco fiable; puede seguir alta pese a fallos repetidos."),
       "d": ("Elapsed time also covers slow documents that are making progress, so it flags healthy cases as well as stuck ones.", "El tiempo transcurrido también cubre documentos lentos que avanzan, así que señala casos sanos además de atascados.")},
      [GUIDE]),

    q(295, "sc-1", "advanced", ["k3"],
      ("A team wants to know whether transferring a conversation when a sentiment score falls below a threshold is a sound rule. Which check is most informative?",
       "Un equipo quiere saber si traspasar una conversación cuando una puntuación de sentimiento cae por debajo de un umbral es una regla sensata. ¿Qué comprobación es más informativa?"),
      [("a", "Compare the rule's decisions with reviewers' labels on calm out-of-rule and angry in-rule cases.",
        "Comparar la regla con etiquetas de revisores en casos tranquilos fuera de las reglas y enojados dentro."),
       ("b", "Confirm that the rule fires on nearly every transcript in which a customer sounds angry or upset.",
        "Confirmar que la regla se activa en casi todas las transcripciones en las que un cliente suena enojado o molesto."),
       ("c", "Check that transferred customers rate their experience higher than customers who were not transferred.",
        "Comprobar que los clientes traspasados califican su experiencia mejor que los clientes que no fueron traspasados."),
       ("d", "Check that the score tends to be lower in long conversations, which are usually the harder ones.",
        "Comprobar que la puntuación tiende a ser más baja en conversaciones largas, que suelen ser las más difíciles.")],
      ["a"],
      ("A proxy is judged against the correct action, so the test set must contain the cases where tone and the right decision disagree.",
       "Un indicador se juzga frente a la acción correcta, así que el conjunto de prueba debe contener los casos en que el tono y la decisión acertada discrepan."),
      {"b": ("Catching angry transcripts says nothing about transfers that should not have happened or the calm cases it never flags.", "Captar transcripciones enojadas no dice nada de traspasos que no debieron ocurrir ni de los casos tranquilos que nunca señala."),
       "c": ("Satisfaction after a transfer reflects the quality of the handoff, not whether the right cases were chosen.", "La satisfacción tras un traspaso refleja la calidad del traspaso, no si se eligieron los casos correctos."),
       "d": ("Tone tracking difficulty would not show that the right cases were transferred; the check still needs the correct action.", "Que el tono siga la dificultad no demostraría que se traspasaron los casos correctos; la comprobación sigue necesitando la acción correcta.")},
      [GUIDE]),

]


# Stable option IDs follow the final order; the correct option is moved so keys do not cluster on "a".
_KEY_POSITION = {284: 2, 285: 0, 286: 3, 287: 1, 288: 2, 289: 0, 290: 3, 291: 1, 292: 3, 293: 2, 294: 1, 295: 0}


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
