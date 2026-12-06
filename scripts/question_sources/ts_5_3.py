"""Authoring source for the original TS 5.3 practice questions (EN/ES).

    python3 scripts/question_sources/ts_5_2.py
Reuses the review-preserving merge from ts_1_1.py (same content_hash and metadata rules).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ts_1_1 import merge_into_bank  # noqa: E402

GUIDE = {"source": "guide", "ref": "CCAR-F Exam Guide v1.1, TS 5.3", "pages": "21-22"}
DOCS = {"source": "docs", "ref": "Claude Code subagents: API errors in subagents", "url": "https://code.claude.com/docs/en/sub-agents"}
SCOPE: dict = {"q-0306": ("complementary", "Asks what a parent receives when a platform error ends a subagent early, which comes from the product documentation and is not in the guide.")}


_EN_TERMS = __import__("re").compile(r"(?<![*\w`-])(prompts?|pipeline|fixtures|null|retry|enum|commit|release|push|diff|handler|timeout|log)(?![*\w`-])")


def it(text: str) -> str:
    """Spanish prose keeps these English technical terms in italics."""
    return _EN_TERMS.sub(lambda m: f"*{m.group(1)}*", text)


def q(n, scenario, difficulty, ks, stem, options, correct, explanation, distractors, refs, basis="guide"):
    return {
        "question_id": f"q-{n:04d}", "certification_id": "ccar-f", "scenario_id": scenario, "domain_id": "d5",
        "task_statement_ids": ["ts-5.3"], "ks_ids": ks, "difficulty": difficulty,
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

    q(296, "sc-3", "intermediate", ["k1", "s1"],
      ("A coordinator compiling a standards-landscape report for a client delegates to a subagent that reads a standards-body archive. The subagent's report arrives: failure type rate-limited, retry after 40 s, request \"ballot comments 2024-25\", 3 of 8 pages read, one alternative (a public mirror, updated monthly). Two other subagents are still running and about 90 s of the run's budget remain. Policy: rest the report on the live archive where possible, and never let one topic hold up the others. What should the coordinator do?",
       "Un coordinador que compila un informe del panorama de normas para un cliente delega en un subagente que lee el archivo de un organismo de normalización. Llega el informe del subagente: tipo de fallo límite de tasa, reintentar tras 40 s, petición «comentarios de votación 2024-25», 3 de 8 páginas leídas, una alternativa (un espejo público, actualizado cada mes). Otros dos subagentes siguen trabajando y quedan unos 90 s del presupuesto de la ejecución. Política: apoyar el informe en el archivo en vivo cuando sea posible, y no dejar que un tema detenga a los demás. ¿Qué debe hacer el coordinador?"),
      [("a", "Retry once after the 40 s wait while others finish, keep the three pages, and mark it partial if it fails too.",
        "Reintentar una vez tras la espera de 40 s mientras otros terminan, conservar las tres páginas y marcar parcial si falla."),
       ("b", "Switch to the public mirror now and drop the three live pages, so that the topic rests on one consistent source.",
        "Pasar ya al espejo público y descartar las tres páginas en vivo, para que el tema se apoye en una única fuente coherente."),
       ("c", "Record the topic as a gap at once, since the limit shows that the archive cannot be relied on during this run.",
        "Registrar el tema de inmediato como una laguna, porque el límite demuestra que no se puede contar con el archivo en esta ejecución."),
       ("d", "Retry straight away and keep retrying until the limit lifts, since the live archive is the preferred source.",
        "Reintentar de inmediato y seguir hasta que el límite se levante, porque el archivo en vivo es la fuente preferida.")],
      ["a"],
      ("The report says the failure is temporary, how long to wait, what was already read and what else exists; one timed retry fits inside the budget, protects the policy and leaves the other topics unblocked, with a labelled fallback if it fails.",
       "El informe dice que el fallo es temporal, cuánto esperar, qué se leyó ya y qué más existe; un reintento con espera cabe en el presupuesto, protege la política y deja libres los demás temas, con una salida rotulada si falla."),
      {"b": ("The mirror is a real alternative, but using it now abandons the preferred source while a 40 s retry still fits, and it discards three pages that were read correctly.", "El espejo es una alternativa real, pero usarlo ya abandona la fuente preferida cuando aún cabe un reintento de 40 s, y descarta tres páginas leídas correctamente."),
       "c": ("A rate limit says to wait, not that the source is unusable; a gap now gives up evidence that a timed retry is likely to obtain within the budget.", "Un límite de tasa dice que hay que esperar, no que la fuente sea inservible; una laguna ahora renuncia a evidencia que un reintento con espera probablemente obtenga dentro del presupuesto."),
       "d": ("Repeating at once ignores the stated wait, tends to prolong the limit and ties up the coordinator, which breaks the rule that no topic holds up the others.", "Repetir de inmediato ignora la espera indicada, tiende a prolongar el límite y ocupa al coordinador, lo que rompe la regla de que ningún tema detenga a los demás.")},
      [GUIDE]),

    q(297, "sc-3", "intermediate", ["k2", "s2"],
      ("A coordinator preparing a zoning summary for planners delegates a search of a council's meeting minutes. The subagent reports that the search completed and that no meeting mentions the parcel. The summary lists a status for each source. How should the minutes be shown?",
       "Un coordinador que prepara un resumen de zonificación para urbanistas delega la búsqueda en las actas de un concejo. El subagente informa que la búsqueda terminó y que ninguna reunión menciona el predio. El resumen lista un estado por cada fuente. ¿Cómo deben mostrarse las actas?"),
      [("a", "As searched, with no mentions found; the search itself ran without any error at all.",
        "Como buscadas, sin menciones encontradas y con la búsqueda terminada sin errores."),
       ("b", "As unconfirmed until the search has been run a second time with the identical query.",
        "Como sin confirmar hasta repetir la búsqueda una segunda vez con la misma consulta."),
       ("c", "As a gap, because a search that returns no evidence cannot support the summary.",
        "Como una laguna, porque una búsqueda que no devuelve pruebas no puede respaldar el resumen."),
       ("d", "Left out of the summary, since a source with no findings adds nothing for the reader.",
        "Omitidas del resumen, porque una fuente sin hallazgos no aporta nada al lector.")],
      ["a"],
      ("The source was read and had nothing, which is a finding; showing it as searched lets planners rely on the negative.",
       "La fuente se leyó y no tenía nada, lo cual es un hallazgo; mostrarla como buscada permite a los urbanistas confiar en el resultado negativo."),
      {"b": ("The query completed, so a repeat of the same query would return the same answer; spending a call on it adds delay and no information.", "La consulta terminó, así que repetir la misma consulta devolvería lo mismo; gastar una llamada solo suma demora, no información."),
       "c": ("A gap means the source did not answer. This one did, and calling it a gap would send people to chase an absence that is already confirmed.", "Una laguna significa que la fuente no respondió. Esta sí respondió, y llamarla laguna enviaría a buscar una ausencia que ya está confirmada."),
       "d": ("Dropping it hides that the minutes were checked, so a reader cannot tell this source from one nobody asked.", "Quitarla oculta que se revisaron las actas, y el lector no distingue esta fuente de una que nadie consultó.")},
      [GUIDE]),

    q(298, "sc-3", "intermediate", ["k3"],
      ("In a research system, every subagent reports any failure as \"source unavailable\". The coordinator retries each one up to its limit, and its budget keeps running out on sources that never recover. Which change should come first?",
       "En un sistema de investigación, todos los subagentes informan cualquier fallo como «fuente no disponible». El coordinador reintenta cada uno hasta su límite, y su presupuesto se agota en fuentes que nunca se recuperan. ¿Qué cambio debe ir primero?"),
      [("a", "Have subagents report the kind of failure and whether repeating the same request could succeed.",
        "Hacer que los subagentes informen el tipo de fallo y si repetir la misma petición serviría de algo útil."),
       ("b", "Raise the coordinator's retry limit so that slow sources get more chances before it stops.",
        "Subir el límite de reintentos del coordinador para que las fuentes lentas tengan más oportunidades."),
       ("c", "Add a growing pause between the coordinator's retries so that sources have time to recover.",
        "Agregar una pausa creciente entre los reintentos del coordinador para que las fuentes se recuperen."),
       ("d", "Ask the coordinator's model to judge from the wording of each message whether a retry is worthwhile.",
        "Pedir al modelo del coordinador que juzgue por la redacción de cada mensaje si vale la pena reintentar ya.")],
      ["a"],
      ("The budget is wasted because the message hides which failures can pass; once the kind and retry advice travel with it, the coordinator spends retries only where they can work.",
       "El presupuesto se desperdicia porque el mensaje oculta qué fallos pueden pasar; si el tipo y el consejo de reintento viajan con él, el coordinador gasta reintentos solo donde pueden servir."),
      {"b": ("More retries only extend the waste on sources that never recover, and the slow ones that would have recovered were already covered by the existing limit.", "Más reintentos solo prolongan el desperdicio en fuentes que no se recuperan, y las lentas que sí se recuperarían ya estaban cubiertas por el límite actual."),
       "c": ("A pause helps a source that is overloaded, but it does nothing for a refusal, and the coordinator still would not know which case it faces.", "Una pausa ayuda a una fuente sobrecargada, pero no hace nada ante un rechazo, y el coordinador seguiría sin saber a cuál caso se enfrenta."),
       "d": ("Wording that says only \"unavailable\" holds no signal to read, so the model would be guessing, and a guess is the problem being removed.", "Una redacción que solo dice «no disponible» no contiene ninguna señal que leer, así que el modelo estaría adivinando, y adivinar es justo el problema que se quiere eliminar.")},
      [GUIDE]),

    q(299, "sc-3", "intermediate", ["k4"],
      ("A subagent reads a vendor-pricing source for a coordinator's market report. The source closes the connection after 4 of 11 pages, both times the subagent re-reads it. The subagent returns the offers from those four pages marked complete, and the draft says \"three vendors offer this part\". Policy: the report must state how much of each source was read. Which change fixes the cause?",
       "Un subagente lee una fuente de precios de proveedores para el informe de mercado de un coordinador. La fuente cierra la conexión tras 4 de 11 páginas, en las dos veces que el subagente la relee. El subagente devuelve las ofertas de esas cuatro páginas marcadas como completas, y el borrador dice «tres proveedores ofrecen esta pieza». Política: el informe debe indicar qué parte de cada fuente se leyó. ¿Qué cambio corrige la causa?"),
      [("a", "Report it as partial: keep the four pages' offers and say that seven pages are missing and why.",
        "Informarlo como parcial: conservar las ofertas de las cuatro páginas y decir que faltan siete páginas y por qué."),
       ("b", "Keep the complete flag but have the draft say \"at least three vendors offer this part\".",
        "Mantener la marca de completo, pero hacer que el borrador diga «al menos tres proveedores ofrecen esta pieza»."),
       ("c", "Make the subagent re-read the source until all eleven pages arrive, and report complete only then.",
        "Hacer que el subagente relea la fuente hasta que lleguen las once páginas, y que informe completo solo entonces."),
       ("d", "Have the coordinator discard the four pages' offers, since a half-read source is not reliable evidence.",
        "Hacer que el coordinador descarte las ofertas de las cuatro páginas, ya que una fuente a medio leer no es evidencia fiable.")],
      ["a"],
      ("A cut-off was sent as a finished read, so the draft claims more than was read; the report has to carry it as partial, with the kept offers and the size of what is missing, to satisfy the policy.",
       "Un corte se envió como lectura terminada, así que el borrador afirma más de lo que se leyó; el informe debe llevarlo como parcial, con las ofertas conservadas y el tamaño de lo que falta, para cumplir la política."),
      {"b": ("\"At least\" is true, but the complete flag still tells the reader that the whole source was read, and the draft still does not say that seven pages were never seen.", "«Al menos» es cierto, pero la marca de completo sigue diciendo al lector que se leyó toda la fuente, y el borrador sigue sin decir que siete páginas nunca se vieron."),
       "c": ("Both re-reads ended at the same page, so another loop is likely to end there as well; the cut is not a blip that persistence would clear, and the report would stall or stay wrong.", "Las dos relecturas terminaron en la misma página, así que otro ciclo probablemente termine ahí también; el corte no es un tropiezo que la insistencia vaya a resolver, y el informe se detendría o seguiría mal."),
       "d": ("Four pages of real offers are usable evidence, and discarding them turns a partial answer into a gap; labelled as partial they still support the three-vendor finding as a minimum.", "Cuatro páginas de ofertas reales son evidencia utilizable, y descartarlas convierte una respuesta parcial en una laguna; rotuladas como parciales siguen respaldando el hallazgo de tres proveedores como mínimo.")},
      [GUIDE]),

    q(300, "sc-3", "advanced", ["k4"],
      ("A coordinator builds a market-sizing brief for a research client from four regional subagents. Clients read each region on its own and accept a clearly labelled missing region. Today a single regional failure discards the whole run, which happens in about one run out of four. Which redesign fits this policy?",
       "Un coordinador arma un informe de dimensionamiento de mercado para un cliente de investigación con cuatro subagentes regionales. Los clientes leen cada región por separado y aceptan una región faltante claramente rotulada. Hoy un solo fallo regional descarta toda la ejecución, lo que ocurre en cerca de una ejecución de cada cuatro. ¿Qué rediseño encaja con esta política?"),
      [("a", "Keep the finished regions, label the failed one with its reason, and issue the brief on time.",
        "Conservar las regiones terminadas, rotular la fallida con su motivo y emitir a tiempo el informe resultante."),
       ("b", "Keep the abort, but retry the failed region up to three times before discarding the run.",
        "Mantener el aborto, pero reintentar la región fallida hasta tres veces antes de descartar la ejecución."),
       ("c", "Make every region mandatory, saving the finished ones so that a rerun repeats only the failed region.",
        "Hacer obligatoria cada región y guardar las terminadas para que una nueva ejecución repita solo la región fallida."),
       ("d", "Continue past a failed region only if it is a small market, leaving the brief unmarked in that case.",
        "Continuar tras una región fallida solo si es un mercado pequeño, dejando el informe sin marcas en ese caso.")],
      ["a"],
      ("Regions stand alone and labelled gaps are accepted, so one failure should cost one region; the brief is issued on time and says exactly what is missing.",
       "Las regiones se sostienen solas y las lagunas rotuladas se aceptan, así que un fallo debe costar una región; el informe sale a tiempo y dice con exactitud qué falta."),
      {"b": ("Extra retries can rescue some failures, but a refusal or a persistent cut-off still discards three good regions at the end, which the policy says is unnecessary.", "Los reintentos adicionales pueden salvar algunos fallos, pero un rechazo o un corte persistente sigue descartando tres regiones buenas al final, lo que la política considera innecesario."),
       "c": ("Saving the finished regions avoids rework, but the brief is still not issued until the failed region is fixed, although clients would accept it with a label.", "Guardar las regiones terminadas evita repetir trabajo, pero el informe sigue sin emitirse hasta arreglar la región fallida, aunque los clientes lo aceptarían con una marca."),
       "d": ("Continuing is right, but doing it silently for small markets hides the missing region from readers, and the policy requires that the gap be labelled.", "Continuar es correcto, pero hacerlo en silencio con los mercados pequeños oculta la región faltante a los lectores, y la política exige que la laguna esté rotulada.")},
      [GUIDE]),

    q(301, "sc-3", "intermediate", ["s3"],
      ("A research subagent reads a metrics service to gather figures for a coordinator's report. Its calls are read-only and safe to repeat, and the run has a limited time budget. About one call in twenty times out and then succeeds on a second try. Where should the retry be handled?",
       "Un subagente de investigación lee un servicio de métricas para reunir cifras para el informe de un coordinador. Sus llamadas son de solo lectura y se pueden repetir sin riesgo, y la ejecución tiene un presupuesto de tiempo limitado. Cerca de una llamada de cada veinte agota el tiempo y luego funciona en un segundo intento. ¿Dónde debe manejarse el reintento?"),
      [("a", "In the subagent, with a small cap, reporting attempts and passing up a failure only at the cap.",
        "En el subagente, con un tope pequeño, informando intentos y subiendo un fallo solo al llegar al tope."),
       ("b", "In the coordinator, for every failure, so that one place sees all sources' failures and can compare them.",
        "En el coordinador, para cada fallo, de modo que un solo lugar vea los fallos de todas las fuentes y pueda compararlos."),
       ("c", "In the subagent, repeating the call with no cap until the service answers.",
        "En el subagente, repitiendo la llamada sin tope hasta que el servicio responda."),
       ("d", "Nowhere: report each timeout at once with a note to try later, which keeps the subagent simple.",
        "En ningún lugar: informar cada *timeout* de inmediato con una nota para intentar más tarde, lo que mantiene simple al subagente.")],
      ["a"],
      ("The subagent sees the failure first and can repeat a safe call for free; the cap protects the time budget, and the reported attempts keep the recovery visible.",
       "El subagente ve el fallo primero y puede repetir sin costo una llamada segura; el tope protege el presupuesto de tiempo, y los intentos informados mantienen visible la recuperación."),
      {"b": ("Seeing every failure in one place has value, but the same view comes from the attempt counts in reports; handling each blip at the top still costs the coordinator a decision per timeout, multiplied by the number of subagents.", "Ver todos los fallos en un solo lugar tiene valor, pero la misma vista sale de los conteos de intentos de los informes; atender cada tropiezo arriba sigue costando al coordinador una decisión por *timeout*, multiplicada por el número de subagentes."),
       "c": ("With no cap, a source that is truly down consumes the whole time budget, and the other topics are never gathered.", "Sin tope, una fuente que de verdad está caída consume todo el presupuesto de tiempo, y los demás temas nunca se reúnen."),
       "d": ("This is simple, but one failure in twenty would then reach the coordinator, although a second call would have fixed it at no cost.", "Es simple, pero entonces uno de cada veinte fallos llegaría al coordinador, aunque una segunda llamada lo habría arreglado sin costo.")},
      [GUIDE]),

    q(302, "sc-3", "advanced", ["s4"],
      ("A coordinator sends findings to a synthesis subagent as plain bullet lists per topic. Failed lookups were dropped on the way, so the synthesised report reads as if every source was fully read, although one was refused and another was cut off. Which change fixes this?",
       "Un coordinador envía los hallazgos a un subagente de síntesis como listas simples por tema. Los intentos fallidos se quedaron en el camino, así que el informe sintetizado parece indicar que todas las fuentes se leyeron por completo, aunque una fue rechazada y otra se cortó. ¿Qué cambio lo corrige?"),
      [("a", "Pass each topic's status and reason with its findings, and require the synthesis to carry them into the report.",
        "Pasar con los hallazgos el estado y el motivo de cada tema, y exigir que la síntesis los lleve al informe."),
       ("b", "Tell the synthesis subagent to write in a cautious tone, so that its claims sound appropriately tentative and hedged.",
        "Indicar al subagente de síntesis que escriba en un tono cauteloso, para que sus afirmaciones suenen provisionales."),
       ("c", "Let the synthesis run as it is, and have the coordinator add a general disclaimer to the finished report.",
        "Dejar la síntesis como está, y hacer que el coordinador agregue un descargo general al informe terminado."),
       ("d", "Pass only the topics that were fully read, so the report contains nothing that rests on missing evidence.",
        "Pasar solo los temas leídos por completo, para que el informe no contenga nada que descanse en evidencia faltante.")],
      ["a"],
      ("A synthesis step knows only what it receives; if the input carries status and reason per topic it can reflect them, and they survive into the final result.",
       "Un paso de síntesis solo conoce lo que recibe; si la entrada lleva estado y motivo por tema, puede reflejarlos, y llegan al resultado final."),
      {"b": ("A cautious tone is vague: it cannot say which topics are affected or why, because the synthesis still does not know about the failures.", "Un tono cauteloso es vago: no puede decir qué temas se ven afectados ni por qué, porque la síntesis sigue sin saber de los fallos."),
       "c": ("A general disclaimer is added after the fact and names no topic, so readers cannot tell which findings stand on full evidence.", "Un descargo general se agrega después y no nombra ningún tema, así que los lectores no pueden saber qué hallazgos tienen evidencia completa."),
       "d": ("Leaving out the partial topic discards useful records and hides the refused source entirely, so the report looks complete about fewer topics.", "Dejar fuera el tema parcial descarta registros útiles y oculta del todo la fuente rechazada, así que el informe parece completo sobre menos temas.")},
      [GUIDE]),

    q(303, "sc-1", "advanced", ["k1"],
      ("A support agent uses lookup_order to answer a customer. The tool returns four orders and a marker saying the list was cut off, with seven in total. The customer asks whether an order from March exists, and none of the four is from March. Policy: a cut-off lookup is retried once before a person is involved, and the customer is told what is known. What should the agent say?",
       "Un agente de soporte usa lookup_order para atender a una clienta. La herramienta devuelve cuatro pedidos y una marca que indica que la lista se cortó, con siete en total. La clienta pregunta si existe un pedido de marzo, y ninguno de los cuatro es de marzo. Política: una consulta cortada se reintenta una vez antes de involucrar a una persona, y se informa a la clienta de lo que se sabe. ¿Qué debe decir el agente?"),
      [("a", "That none of the four orders read is from March, but three are missing, so it will retry once.",
        "Que ninguno de los cuatro pedidos leídos es de marzo, pero faltan tres; reintentará una vez."),
       ("b", "That no March order exists, because the orders it did retrieve do not include any from that month.",
        "Que no existe ningún pedido de marzo, porque los pedidos que sí recuperó no incluyen ninguno de ese mes."),
       ("c", "That it found four of seven orders and is passing her to a person to look for the rest.",
        "Que encontró cuatro de siete pedidos y la pasa con una persona para buscar el resto."),
       ("d", "Nothing about the cut-off: it silently repeats the lookup once and answers from whatever comes back.",
        "Nada sobre el corte: repite en silencio la consulta una vez y responde con lo que llegue.")],
      ["a"],
      ("A partial result supports only what it contains; the agent says what it saw, names what is unknown, and takes the retry that the policy calls for first.",
       "Un resultado parcial respalda solo lo que contiene; el agente dice lo que vio, nombra lo que se desconoce y hace primero el reintento que pide la política."),
      {"b": ("Three orders were never seen, so a March order may be among them; the statement turns missing data into a negative.", "Tres pedidos no se vieron, así que uno de marzo puede estar entre ellos; la afirmación convierte datos faltantes en un negativo."),
       "c": ("Telling her what was found is right, but involving a person before the retry the policy requires spends a person's time on something the agent may settle itself.", "Decirle lo hallado es correcto, pero involucrar a una persona antes del reintento que exige la política gasta tiempo humano en algo que el agente quizá resuelva solo."),
       "d": ("Retrying once is part of the policy, but answering without mentioning the cut-off hides that the data were incomplete if the repeat is cut off as well.", "Reintentar una vez forma parte de la política, pero responder sin mencionar el corte oculta que los datos estaban incompletos si el reintento también se corta.")},
      [GUIDE]),

    q(304, "sc-1", "intermediate", ["k1", "s1"],
      ("A support agent calls get_customer, which depends on a billing service. The service times out. As the tool's author, which result do you return?",
       "Un agente de soporte llama a get_customer, que depende de un servicio de facturación. El servicio agota el tiempo. Como autor de la herramienta, ¿qué resultado devuelves?"),
      [("a", "An error result naming the timeout, the lookup made, that a repeat may help and what to do if not.",
        "Un error que nombre el *timeout*, la consulta hecha, si repetir puede servir y qué hacer si no."),
       ("b", "A normal result with \"customer: not found\", so that the agent carries on with the rest of the conversation.",
        "Un resultado normal con «cliente: no encontrado», para que el agente continúe con la conversación."),
       ("c", "An error result containing only the word \"error\", since the agent will decide what to do.",
        "Un resultado de error que contenga solo la palabra «error», pues el agente decidirá qué hacer."),
       ("d", "Nothing special: let the exception escape the handler and rely on the SDK to pass it to the model.",
        "Nada especial: dejar escapar la excepción del manejador y confiar en que el SDK se la pase al modelo.")],
      ["a"],
      ("The result is marked as an error and carries the facts the agent needs to retry sensibly or explain the problem to the customer.",
       "El resultado se marca como error y lleva los datos que el agente necesita para reintentar con criterio o explicar el problema a la clienta."),
      {"b": ("A normal result claiming the customer does not exist turns a service failure into a false negative, and the agent may tell a real customer they have no account.", "Un resultado normal que afirma que el cliente no existe convierte un fallo del servicio en un falso negativo, y el agente podría decirle a un cliente real que no tiene cuenta."),
       "c": ("The flag is right but one word gives no cause, no request and no advice, so the agent can only guess between retrying and giving up.", "La marca es correcta, pero una palabra no da causa, petición ni consejo, y el agente solo puede adivinar entre reintentar y rendirse."),
       "d": ("The SDK does turn an uncaught exception into an error result and the loop continues, but the model then sees the raw exception text, without the context only the tool's author can add.", "El SDK sí convierte una excepción no capturada en un resultado de error y el ciclo continúa, pero el modelo ve entonces el texto crudo de la excepción, sin el contexto que solo el autor de la herramienta puede agregar.")},
      [GUIDE]),

    q(305, "sc-6", "intermediate", ["k2", "s2"],
      ("A pipeline extracts a customs reference from shipping manifests, validates each result against a JSON schema and sends it downstream, where null means that the manifest was read and holds no reference. For one manifest the model call times out twice and the pipeline stops trying. What should it emit for that manifest?",
       "Un *pipeline* extrae una referencia aduanera de manifiestos de embarque, valida cada resultado con un esquema JSON y lo envía a la etapa siguiente, donde *null* significa que el manifiesto se leyó y no trae referencia. Con un manifiesto, la llamada al modelo agota el tiempo dos veces y el *pipeline* deja de intentarlo. ¿Qué debe emitir para ese manifiesto?"),
      [("a", "A failure record with the document, failure kind and attempts, sent to review or a later run.",
        "Un registro de fallo con documento, tipo e intentos, enviado a revisión o a otra ejecución."),
       ("b", "A record with null in every field, since nothing at all could be extracted from the manifest.",
        "Un registro con *null* en cada campo, ya que no se pudo extraer nada del manifiesto."),
       ("c", "The values from the same supplier's previous manifest, which are likely to be unchanged this time.",
        "Los valores del manifiesto anterior del mismo proveedor, que probablemente no han cambiado."),
       ("d", "A record with the reference set to the text \"UNKNOWN\", which the schema accepts as a string.",
        "Un registro con la referencia fijada en el texto «UNKNOWN», que el esquema acepta como cadena.")],
      ["a"],
      ("A manifest that was never read must not look like one that was read and had no reference; only a failure record keeps the two apart.",
       "Un manifiesto que nunca se leyó no debe parecerse a uno que se leyó y no traía referencia; solo un registro de fallo mantiene separados ambos casos."),
      {"b": ("Under the stated policy, null says the field was absent after a successful read, so this would assert something that was never checked.", "Según la política indicada, *null* dice que el campo estaba ausente tras una lectura exitosa, así que esto afirmaría algo que nunca se comprobó."),
       "c": ("A previous manifest is a different document; its values would pass the schema and be presented as this manifest's data.", "Un manifiesto anterior es otro documento; sus valores pasarían el esquema y se presentarían como datos de este manifiesto."),
       "d": ("A sentinel string passes validation, so downstream steps would treat it as a real reference or must be taught to special-case it.", "Una cadena centinela pasa la validación, así que las etapas siguientes la tratarían como una referencia real o habría que enseñarles a tratarla aparte.")},
      [GUIDE]),

    q(306, "sc-3", "intermediate", ["k1"],
      ("As of the documentation consulted on 2026-12-06: a research coordinator in a Claude Code setup runs a subagent in the foreground to analyse sources. The subagent has already written part of its analysis when a provider rate limit ends its run. What does the parent receive?",
       "Según la documentación consultada el 2026-12-06: un coordinador de investigación, en una configuración de Claude Code, ejecuta en primer plano un subagente que analiza fuentes. El subagente ya escribió parte de su análisis cuando un límite de tasa del proveedor termina su ejecución. ¿Qué recibe el agente padre?"),
      [("a", "The partial output, with a note that the subagent was cut off and did not finish its task.",
        "La salida parcial, con una nota de que el subagente se cortó y no llegó a terminar su tarea asignada."),
       ("b", "Nothing yet: the parent waits and the subagent resumes by itself once the limit has cleared.",
        "Nada por ahora: el padre espera y el subagente se reanuda por sí solo cuando el límite se haya levantado."),
       ("c", "A structured failure report in the format that your own subagent instructions asked for.",
        "Un informe de fallo estructurado en el formato que pidieron tus propias instrucciones del subagente."),
       ("d", "The partial text as an ordinary successful result, with no sign that the run was interrupted.",
        "El texto parcial como un resultado exitoso común, sin ninguna señal de que la ejecución se interrumpió.")],
      ["a"],
      ("The documentation says a foreground subagent that had already produced text returns that partial output with a note that it was cut off; the note is the platform's wording.",
       "La documentación dice que un subagente en primer plano que ya produjo texto devuelve esa salida parcial con una nota de que se cortó; la nota es redacción de la plataforma."),
      {"b": ("The documentation describes the cut-off being reported to the parent; it does not describe an automatic resume, and resuming is something you or Claude must ask for.", "La documentación describe que el corte se informa al padre; no describe una reanudación automática, y reanudar es algo que tú o Claude deben pedir."),
       "c": ("Your instructions can ask for a structured report on normal completion, but a platform cut-off ends the run before the subagent can write one.", "Tus instrucciones pueden pedir un informe estructurado al terminar con normalidad, pero un corte de la plataforma termina la ejecución antes de que el subagente pueda escribirlo."),
       "d": ("The note exists precisely so that the parent can tell an interrupted run from a finished one; a plain success would hide the cut-off.", "La nota existe justamente para que el padre distinga una ejecución interrumpida de una terminada; un éxito simple ocultaría el corte.")},
      [GUIDE, DOCS], basis="docs"),

    q(307, "sc-3", "advanced", ["s3"],
      ("A research subagent's pricing source needs a second attempt in six runs out of ten and always succeeds then, so the coordinator's report shows a 100 % success rate for the source. The team wants a measure that would have shown trouble earlier. Which one fits?",
       "La fuente de precios de un subagente de investigación necesita un segundo intento en seis de cada diez ejecuciones y siempre funciona entonces, así que el informe del coordinador muestra un 100 % de éxito para esa fuente. El equipo quiere una medida que habría mostrado el problema antes. ¿Cuál encaja?"),
      [("a", "The share of runs needing more than one attempt, taken from the attempt count in every report run.",
        "La proporción de ejecuciones con más de un intento, según el número de intentos de cada informe."),
       ("b", "The success rate after retries, since that is the outcome that the report's readers actually receive.",
        "La tasa de éxito tras los reintentos, porque es el resultado que los lectores del informe reciben realmente."),
       ("c", "The number of failures that reached the coordinator, since those are the ones that cost it a decision.",
        "El número de fallos que llegaron al coordinador, porque son los que le cuestan una decisión."),
       ("d", "The average time the subagent takes per source, since retries make slow sources slower overall.",
        "El tiempo medio que el subagente tarda por fuente, porque los reintentos hacen más lentas a las fuentes lentas.")],
      ["a"],
      ("Retries hide the first failure from every outcome measure; only the attempt count exposes how often the source needs help, and its trend shows decline before outright failure.",
       "Los reintentos ocultan el primer fallo de toda medida de resultado; solo el número de intentos muestra con qué frecuencia la fuente necesita ayuda, y su tendencia revela el deterioro antes del fallo total."),
      {"b": ("It is what readers experience, but after retries it stays at 100 % while the source worsens, which is exactly the blind spot being fixed.", "Es lo que viven los lectores, pero tras los reintentos se mantiene en 100 % mientras la fuente empeora, que es justo el punto ciego que se quiere corregir."),
       "c": ("Local recovery stops these failures from reaching the coordinator, so the count would stay at zero until recovery itself fails.", "La recuperación local evita que estos fallos lleguen al coordinador, así que la cifra seguiría en cero hasta que la propia recuperación falle."),
       "d": ("Time rises with retries but also with load, source size and network conditions, so it cannot say how often a second attempt was needed.", "El tiempo sube con los reintentos, pero también con la carga, el tamaño de la fuente y la red, así que no puede decir con qué frecuencia hizo falta un segundo intento.")},
      [GUIDE]),

]


# Stable option IDs follow the final order; the correct option is moved so keys do not cluster on "a".
_KEY_POSITION = {296: 1, 297: 0, 298: 3, 299: 2, 300: 3, 301: 3, 302: 1, 303: 0, 304: 2, 305: 1, 306: 3, 307: 2}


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
