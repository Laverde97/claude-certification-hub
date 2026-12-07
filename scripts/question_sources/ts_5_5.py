"""Authoring source for the original TS 5.5 practice questions (EN/ES).

    python3 scripts/question_sources/ts_5_5.py
Reuses the review-preserving merge from ts_1_1.py (same content_hash and metadata rules).
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ts_1_1 import merge_into_bank  # noqa: E402

GUIDE = {"source": "guide", "ref": "CCAR-F Exam Guide v1.1, TS 5.5", "pages": "22-23"}
DOCS = {"source": "docs", "ref": "Claude API citations: incompatibility with structured outputs (note: the link of this question to skill S4 is loose, because it tests a documented product limit plus a quote check; it is complementary and must not be counted as a quota tag for S4)", "url": "https://platform.claude.com/docs/en/build-with-claude/citations", "consulted": "2026-12-06"}
SCOPE: dict = {"q-0330": ("complementary", "Asks whether the API's citations feature can be combined with a JSON schema enforced by structured outputs, which comes from the product documentation and is not in the guide.")}


_EN_TERMS = __import__("re").compile(r"(?<![*\w`-])(prompts?|pipeline|schema|template|templates|null|retry|enum|commit|release|push|diff|handler|timeout|log)(?![*\w`-])")


def it(text: str) -> str:
    """Spanish prose keeps these English technical terms in italics."""
    return _EN_TERMS.sub(lambda m: f"*{m.group(1)}*", text)


def q(n, scenario, difficulty, ks, stem, options, correct, explanation, distractors, refs, basis="guide"):
    return {
        "question_id": f"q-{n:04d}", "certification_id": "ccar-f", "scenario_id": scenario, "domain_id": "d5",
        "task_statement_ids": ["ts-5.5"], "ks_ids": ks, "difficulty": difficulty,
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

    q(320, "sc-6", "basic", ["k1", "k4"],
      ("A customs-brokerage firm extracts fields from scanned declarations into a JSON schema that its clearance system consumes. On the labelled set, 98.2 % of fields are correct overall. Management wants to stop human review of every field with confidence above 0.9 from next week. The firm's policy: review may be reduced only for a segment whose own accuracy has been shown to meet the bar, where a segment is a declaration type together with a field. The firm handles three declaration types with nine fields each. What should the team do first?",
       "Una firma de agentes de aduanas extrae campos de declaraciones escaneadas hacia un schema JSON que consume su sistema de despacho. En el conjunto etiquetado, el 98,2 % de los campos es correcto en conjunto. La dirección quiere dejar de revisar con personas todo campo con confianza superior a 0,9 desde la próxima semana. La política de la firma: la revisión solo puede reducirse para un segmento cuya propia exactitud haya demostrado alcanzar el listón, donde un segmento es un tipo de declaración junto con un campo. La firma maneja tres tipos de declaración con nueve campos cada uno. ¿Qué debe hacer primero el equipo?"),
      [("a", "Compute accuracy for each declaration type and field pair, with record counts, and reduce review only for pairs that meet the bar.",
        "Calcular la exactitud de cada pareja de tipo y campo, con el número de registros, y reducir la revisión solo donde la pareja alcance el listón."),
       ("b", "Approve the change, since 98.2 % is above any reasonable bar, and watch the clearance system's rejection rate for signs of trouble.",
        "Aprobar el cambio, ya que el 98,2 % supera cualquier listón razonable, y vigilar la tasa de rechazo del sistema de despacho por si aparecen señales de problemas."),
       ("c", "Compute accuracy for each of the three declaration types only, and reduce review for the types that clear the bar on all of their fields together.",
        "Calcular la exactitud solo de cada uno de los tres tipos de declaración y reducir la revisión en los tipos que superen el listón con todos sus campos juntos."),
       ("d", "Raise the bar for the overall figure to 99 % and reduce review once the labelled set reaches it.",
        "Subir el listón de la cifra global al 99 % y reducir la revisión cuando el conjunto etiquetado lo alcance.")],
      ["a"],
      ("The policy defines the unit of decision as a type and field pair, and a figure over everything is dominated by the pairs that carry the most records. Only a per-pair accuracy with its record count can show whether a rare or hard pair meets the bar.",
       "La política define la unidad de decisión como una pareja de tipo y campo, y una cifra sobre todo está dominada por las parejas que concentran más registros. Solo una exactitud por pareja, con su número de registros, puede mostrar si una pareja rara o difícil alcanza el listón."),
      {"b": ("A downstream rejection rate sees only what the clearance system can detect, after wrong values have already been accepted; it cannot show which pair is weak, and the policy asks for evidence before the change.", "La tasa de rechazo del sistema de despacho solo ve lo que ese sistema puede detectar, cuando los valores erróneos ya se aceptaron; no muestra qué pareja es débil, y la política pide evidencia antes del cambio."),
       "c": ("Grouping by type is closer than one global figure, but a type's figure averages nine fields, so one weak field can hide inside a type that looks fine; the policy's segment includes the field.", "Agrupar por tipo se acerca más que una cifra global, pero la cifra de un tipo promedia nueve campos, así que un campo débil puede esconderse dentro de un tipo que parece estar bien; el segmento de la política incluye el campo."),
       "d": ("A higher global bar is still a global figure: a weak, rare pair can sit under 99 % overall without moving it, so the policy's per-segment requirement would remain unchecked.", "Un listón global más alto sigue siendo una cifra global: una pareja débil y rara puede quedar bajo el 99 % sin mover el total, así que el requisito por segmento de la política seguiría sin comprobarse.")},
      [GUIDE]),

    q(321, "sc-6", "intermediate", ["s2", "k4"],
      ("An insurer extracts fields from claim forms into a JSON schema. On the labelled set, confident extractions (at or above its cut-off) give these results per segment. A: auto claim, `policy_number`, 596 correct of 600. B: auto claim, `injury_code`, 409 of 420. C: property claim, `policy_number`, 90 of 90. D: property claim, `loss_date`, 279 of 300. The lower ends of the 95 % intervals are 98.3 %, 95.4 %, 95.9 % and 89.5 %. The insurer's policy: a segment may skip review only if the lower end is at least 96 % and it has at least 150 confident labelled records. Which segments may skip review now?",
       "Una aseguradora extrae campos de formularios de reclamación hacia un schema JSON. En el conjunto etiquetado, las extracciones confiadas (en su umbral o por encima) dan estos resultados por segmento. A: reclamación de auto, `policy_number`, 596 correctos de 600. B: reclamación de auto, `injury_code`, 409 de 420. C: reclamación de propiedad, `policy_number`, 90 de 90. D: reclamación de propiedad, `loss_date`, 279 de 300. Los extremos inferiores de los intervalos del 95 % son 98,3 %, 95,4 %, 95,9 % y 89,5 %. La política de la aseguradora: un segmento puede omitir la revisión solo si el extremo inferior es al menos 96 % y tiene al menos 150 registros confiados etiquetados. ¿Qué segmentos pueden omitir la revisión ahora?"),
      [("a", "Only A, because it is the only one whose lower end reaches 96 % with at least 150 records.", "Solo A, porque es el único cuyo extremo inferior llega al 96 % con al menos 150 registros."),
       ("b", "A and B, because both have observed accuracy above 96 % and more than 150 records.",
        "A y B, porque ambos tienen exactitud observada superior al 96 % y más de 150 registros."),
       ("c", "A and C, because C was right every time and its lower end is almost at the line.",
        "A y C, porque C acertó todas las veces y su extremo inferior está casi en la línea."),
       ("d", "A, B and C, because each is above 95 % at the lower end and the missing evidence can be gathered later from the sample.",
        "A, B y C, porque cada uno supera el 95 % en el extremo inferior y la evidencia que falta puede reunirse después con la muestra.")],
      ["a"],
      ("Only A meets both conditions: a lower end of 98.3 % and 600 records. B misses on the lower end (95.4 %), C misses on both the lower end (95.9 %) and the record count (90), and D is far below.",
       "Solo A cumple las dos condiciones: un extremo inferior del 98,3 % y 600 registros. B falla en el extremo inferior (95,4 %), C falla tanto en el extremo inferior (95,9 %) como en el número de registros (90), y D queda muy por debajo."),
      {"b": ("The policy tests the lower end of the interval, not the observed rate; B's observed 97.4 % is compatible with a true rate under 96 %, and its lower end is 95.4 %.", "La política evalúa el extremo inferior del intervalo y no la tasa observada; el 97,4 % observado de B es compatible con una tasa real inferior al 96 %, y su extremo inferior es 95,4 %."),
       "c": ("A perfect record on 90 cases still leaves a lower end of 95.9 %, under the 96 % line, and the segment also has fewer than the 150 records the policy requires.", "Un registro perfecto en 90 casos deja igualmente un extremo inferior de 95,9 %, bajo la línea del 96 %, y además el segmento tiene menos de los 150 registros que exige la política."),
       "d": ("The policy sets the evidence required before skipping review; opening segments on the expectation that a later sample will fill the gap reverses that order, and B and C both fail stated conditions.", "La política fija la evidencia exigida antes de omitir la revisión; abrir segmentos a la espera de que una muestra posterior llene la laguna invierte ese orden, y B y C incumplen condiciones declaradas.")},
      [GUIDE]),

    q(322, "sc-6", "intermediate", ["k3", "s3"],
      ("A facilities company extracts fields from maintenance work orders into a JSON schema in which the model fills a numeric confidence for every field. An engineer proposes sending to a person only the fields below 0.90, because \"the model says 0.9, so it is right nine times in ten\". The company's policy: a review cut-off must be justified by measured outcomes. Technicians have already labelled 400 work orders. What do you recommend?",
       "Una empresa de mantenimiento de instalaciones extrae campos de órdenes de trabajo hacia un schema JSON en el que el modelo rellena una confianza numérica por cada campo. Un ingeniero propone enviar a una persona solo los campos por debajo de 0,90, porque «el modelo dice 0,9, así que acierta nueve de cada diez veces». La política de la empresa: un umbral de revisión debe justificarse con resultados medidos. Los técnicos ya etiquetaron 400 órdenes de trabajo. ¿Qué recomiendas?"),
      [("a", "Compare measured accuracy per field and confidence band with the target, and set each cut-off where it is first met.",
        "Comparar la exactitud medida por campo y banda de confianza con la meta y fijar cada umbral donde se alcance por primera vez."),
       ("b", "Keep 0.90 and add an instruction asking the model to report confidence values that match its true chance of being right.",
        "Mantener 0,90 y agregar una instrucción que pida al modelo informar valores de confianza que coincidan con su probabilidad real de acertar."),
       ("c", "Replace the number with a yes/no \"needs review\" flag filled by the model, which is simpler to act on and needs no cut-off.",
        "Sustituir el número por una marca sí/no de «necesita revisión» que rellene el modelo, más sencilla de aplicar y que no necesita umbral."),
       ("d", "Keep 0.90 for now and lower it later if a reviewer reports a mistake that slipped through the automatic path.",
        "Mantener 0,90 por ahora y bajarlo más adelante si un revisor informa de un error que se coló por la vía automática.")],
      ["a"],
      ("Measured outcomes can come only from comparing the reported confidence with the technicians' labels, band by band and field by field. The labelled orders already exist, and the comparison shows how far each band can be trusted.",
       "Los resultados medidos solo pueden salir de comparar la confianza informada con las etiquetas de los técnicos, banda por banda y campo por campo. Las órdenes etiquetadas ya existen, y la comparación muestra hasta dónde se puede confiar en cada banda."),
      {"b": ("An instruction can change what the model writes, but it does not tell you whether the numbers now match outcomes; the policy asks for that to be measured, not requested.", "Una instrucción puede cambiar lo que el modelo escribe, pero no dice si los números ahora coinciden con los resultados; la política exige que eso se mida, no que se solicite."),
       "c": ("A yes/no flag is still a self-report with no measured link to outcomes, and it removes the graded information that a cut-off search needs; it moves the unverified judgement without checking it.", "Una marca sí/no sigue siendo un autoinforme sin vínculo medido con los resultados, y elimina la información graduada que necesita la búsqueda de un umbral; traslada el juicio no verificado sin comprobarlo."),
       "d": ("Adjusting after reported escapes is driven by the mistakes somebody happened to notice, so it measures nothing and finds only the failures that surface; the policy wants the justification beforehand.", "Ajustar después de errores comunicados depende de los errores que alguien llegó a notar, así que no mide nada y solo encuentra los fallos que salen a la superficie; la política quiere la justificación de antemano.")},
      [GUIDE]),

    q(323, "sc-6", "intermediate", ["s3"],
      ("A pharmacy chain extracts fields from order forms into a JSON schema. Per-field review cut-offs were calibrated on 3,000 labelled forms and have run for months. The team now rewrites the extraction prompt and moves to a newer model version to cut cost. The chain's policy: the accepted stream must keep its stated accuracy target, and the team can label 200 forms a week. What should happen to the cut-offs?",
       "Una cadena de farmacias extrae campos de formularios de pedido hacia un schema JSON. Los umbrales de revisión por campo se calibraron con 3 000 formularios etiquetados y llevan meses funcionando. El equipo ahora reescribe el *prompt* de extracción y pasa a una versión más nueva del modelo para reducir costos. La política de la cadena: el flujo aceptado debe mantener su meta de exactitud declarada, y el equipo puede etiquetar 200 formularios por semana. ¿Qué debe pasar con los umbrales?"),
      [("a", "Treat them as unverified: label fresh forms, redo the cut-off search per field, and meanwhile review more records or sample more.",
        "Tratarlos como no verificados: etiquetar formularios nuevos, repetir la búsqueda de umbral por campo y reforzar la revisión o el muestreo entre tanto."),
       ("b", "Keep them as they are, because the 3,000 labelled forms are a large set and the schema has not changed.",
        "Dejarlos como están, porque los 3 000 formularios etiquetados son un conjunto grande y el schema no cambió."),
       ("c", "Rescale each cut-off by the ratio of the old average confidence to the new one, so that the share of records accepted stays the same.",
        "Reescalar cada umbral por la razón entre la confianza media anterior y la nueva, para que la proporción de registros aceptados siga siendo la de antes."),
       ("d", "Raise every cut-off by 0.05 as a safety margin and keep the result until the next scheduled recalibration.",
        "Subir todos los umbrales 0,05 como margen de seguridad y conservar el resultado hasta la próxima recalibración programada.")],
      ["a"],
      ("A cut-off describes one extractor, one prompt and one mix of documents. After a change in the prompt and the model, the link between reported confidence and accuracy is unknown until fresh labels measure it, so the old numbers cannot be relied on and the accepted stream needs extra protection meanwhile.",
       "Un umbral describe un extractor, un *prompt* y una mezcla de documentos. Tras un cambio de *prompt* y de modelo, el vínculo entre la confianza informada y la exactitud es desconocido hasta que etiquetas nuevas lo midan, así que los números anteriores no son fiables y el flujo aceptado necesita protección adicional entre tanto."),
      {"b": ("The size of the old labelled set says nothing about the new setup; the cut-offs were fitted to a different prompt and model, and an unchanged schema does not make them still apply.", "El tamaño del conjunto etiquetado anterior no dice nada de la nueva configuración; los umbrales se ajustaron a otro *prompt* y otro modelo, y un schema sin cambios no hace que sigan valiendo."),
       "c": ("Matching the share accepted assumes that the relation between reported confidence and accuracy is the same shape as before, which is exactly what the change put in doubt, and the rescaled values would still be unmeasured.", "Igualar la proporción aceptada supone que la relación entre confianza informada y exactitud tiene la misma forma que antes, que es justo lo que el cambio puso en duda, y los valores reescalados seguirían sin medirse."),
       "d": ("A fixed margin is arbitrary: it may be too small for the new setup or needlessly costly, and it never shows whether the accuracy target holds; the policy requires the target to be kept, which needs measurement.", "Un margen fijo es arbitrario: puede ser demasiado pequeño para la nueva configuración o costar de más sin necesidad, y nunca muestra si la meta de exactitud se cumple; la política exige mantener la meta, lo que requiere medición.")},
      [GUIDE]),

    q(324, "sc-6", "intermediate", ["s4"],
      ("A payables service extracts the payable amount from supplier invoices into a JSON schema that feeds a payment system. On about 1.5 % of invoices the amount written in words and the amount written in figures differ, sometimes by a single digit; the extractor picks one and reports confidence 0.96. The finance policy: any invoice whose two amounts disagree, by any gap, must be read by a person before payment. Such invoices come to roughly 35 a day, within the reviewers' daily capacity. What should the routing do?",
       "Un servicio de cuentas por pagar extrae el monto a pagar de facturas de proveedores hacia un schema JSON que alimenta un sistema de pagos. En cerca del 1,5 % de las facturas el monto escrito en letras y el escrito en cifras difieren, a veces en un solo dígito; el extractor elige uno e informa confianza 0,96. La política de finanzas: toda factura cuyos dos montos discrepen, por pequeña que sea la diferencia, debe leerla una persona antes del pago. Esas facturas son unas 35 al día, dentro de la capacidad diaria de los revisores. ¿Qué debe hacer el enrutamiento?"),
      [("a", "Send every invoice whose two amounts disagree to a person, whatever its confidence or gap; apply the cut-off rule to the rest.",
        "Enviar a una persona toda factura cuyos dos montos discrepen, sea cual sea su confianza o el tamaño de la diferencia; aplicar la regla del umbral al resto."),
       ("b", "Send to a person only the invoices whose two amounts differ by more than a stated tolerance, and accept smaller gaps as rounding noise.",
        "Enviar a una persona solo las facturas cuyos dos montos difieran más de una tolerancia fijada y aceptar las diferencias menores como ruido de redondeo."),
       ("c", "Accept the amount in figures whenever its confidence clears the field's cut-off, and keep the amount in words in a side field for later audit.",
        "Aceptar el monto en cifras siempre que su confianza supere el umbral del campo y guardar el monto en letras en un campo auxiliar para una auditoría posterior."),
       ("d", "Ask the model to extract each disagreeing invoice again until the words and the figures match, then accept it automatically.",
        "Pedir al modelo que vuelva a extraer cada factura discrepante hasta que las letras y las cifras coincidan y luego aceptarla automáticamente.")],
      ["a"],
      ("The policy makes any disagreement between the two sources a reason for a person to look, however small the gap and however sure the extractor sounds, and the volume fits the reviewers' capacity. A route that ignores both confidence and gap size satisfies it exactly.",
       "La política convierte cualquier discrepancia entre las dos fuentes en motivo para que una persona mire, por pequeña que sea la diferencia y por seguro que suene el extractor, y el volumen cabe en la capacidad de los revisores. Una ruta que ignora la confianza y el tamaño de la diferencia la cumple exactamente."),
      {"b": ("A tolerance is a reasonable design when small gaps are harmless, but this policy says any gap, and a one-digit slip is exactly the small gap that would pass a tolerance and then be paid.", "Una tolerancia es un diseño razonable cuando las diferencias pequeñas son inocuas, pero esta política dice cualquier diferencia, y un desliz de un dígito es justo la diferencia pequeña que pasaría la tolerancia y luego se pagaría."),
       "c": ("The confidence says how sure the extractor is of the figure it picked, not whether the invoice contradicts itself; the side field is read after payment, so nobody has resolved the conflict when the money moves.", "La confianza dice lo seguro que está el extractor de la cifra que eligió, no si la factura se contradice; el campo auxiliar se lee después del pago, así que nadie ha resuelto la discrepancia cuando se mueve el dinero."),
       "d": ("Repeating the extraction can yield two matching amounts that are both wrong, or a different pick each time, and it replaces the person the policy requires with another automatic step.", "Repetir la extracción puede dar dos montos coincidentes que sean ambos erróneos, o una elección distinta cada vez, y sustituye a la persona que exige la política por otro paso automático.")},
      [GUIDE]),


    q(325, "sc-6", "intermediate", ["k2", "s1"],
      ("A recruiting platform extracts fields from applications that arrive through 40 partner job portals, each with its own layout, into a JSON schema, and accepts confident extractions automatically. The team labels 50 sampled accepted records a week: one guaranteed per portal and the other ten shared by volume. A 41st portal goes live and in its first week supplies 30 of the 9,000 accepted records. The sampling policy: every portal whose records are accepted automatically must be in that week's sample from its first week. How should the plan change?",
       "Una plataforma de selección de personal extrae campos de postulaciones que llegan por 40 portales de empleo asociados, cada uno con su propio diseño, hacia un schema JSON, y acepta automáticamente las extracciones confiadas. El equipo etiqueta 50 registros aceptados de muestra por semana: uno garantizado por portal y los otros diez repartidos según el volumen. Un portal número 41 entra en servicio y en su primera semana aporta 30 de los 9 000 registros aceptados. La política de muestreo: todo portal cuyos registros se acepten automáticamente debe estar en la muestra de esa semana desde su primera semana. ¿Cómo debe cambiar el plan?"),
      [("a", "Make the new portal its own stratum from the first week with the same guaranteed record, taking the slot from the volume-shared ten.",
        "Convertir al portal nuevo en un estrato propio desde la primera semana, con el mismo registro garantizado, tomando el cupo de los diez por volumen."),
       ("b", "Leave the strata unchanged and let the new portal's records take part in the volume-shared ten, since they are accepted like any other.",
        "Dejar los estratos como están y que los registros del portal nuevo entren en los diez repartidos por volumen, ya que se aceptan como cualquier otro."),
       ("c", "Hold the portal out of the sample until it has supplied 100 accepted records, because a smaller count cannot give a usable estimate.",
        "Mantener al portal fuera de la muestra hasta que haya aportado 100 registros aceptados, porque con menos no se obtiene una estimación utilizable."),
       ("d", "Put it in a shared stratum with the five smallest portals and guarantee that stratum two records in total.",
        "Ponerlo en un estrato compartido con los cinco portales más pequeños y dar a ese estrato un único mínimo garantizado de dos registros.")],
      ["a"],
      ("A portal that is not its own stratum is not guaranteed to appear: at 30 of 9,000 records its share of ten draws is a fraction of a record. Giving it the same guaranteed record keeps the policy true from week one, and a layout problem on that portal then shows up as an error tied to it.",
       "Un portal que no es un estrato propio no tiene garantizado aparecer: con 30 de 9 000 registros, su parte de diez sorteos es una fracción de registro. Darle el mismo registro garantizado mantiene cierta la política desde la primera semana, y un problema de diseño en ese portal aparece entonces como un error ligado a él."),
      {"b": ("At 30 of 9,000 records the portal's expected share of ten volume-based draws is about a thirtieth of a record, so most weeks it would be absent, and the policy requires it every week.", "Con 30 de 9 000 registros, la parte esperada del portal en diez sorteos por volumen es cerca de una trigésima parte de un registro, así que casi todas las semanas faltaría, y la política lo exige cada semana."),
       "c": ("A single record cannot give a precise estimate, but the policy asks for presence, and the first weeks of a new portal are exactly when layout or mapping mistakes are most likely; waiting leaves them unwatched.", "Un solo registro no da una estimación precisa, pero la política pide presencia, y las primeras semanas de un portal nuevo son justo cuando los errores de diseño o de correspondencia son más probables; esperar los deja sin vigilar."),
       "d": ("One guaranteed pair for six portals does not guarantee that each of them appears, so the new portal could still be missing, and its errors would be mixed with those of five other portals.", "Un par garantizado para seis portales no asegura que cada uno aparezca, así que el portal nuevo podría seguir ausente, y sus errores se mezclarían con los de otros cinco portales.")},
      [GUIDE]),


    q(326, "sc-6", "advanced", ["k2", "s1"],
      ("A hotel group extracts fields from registration cards into a JSON schema. A weekly stratified sample of accepted extractions finds, for the nationality field, 4 wrong out of 15; the lower end of the 95 % interval for its error rate (about 11 %) is above the group's 3 % tolerance. The four errors share no recorded attribute: they come from different hotels, different card layouts and different confidence bands. The policy: the accepted stream's error rate for any field must stay under 3 %, and reviewers have spare capacity this week. What should the team do?",
       "Un grupo hotelero extrae campos de tarjetas de registro hacia un schema JSON. Una muestra estratificada semanal de las extracciones aceptadas encuentra, en el campo de nacionalidad, 4 errores de 15; el extremo inferior del intervalo del 95 % para su tasa de error (cerca del 11 %) supera la tolerancia del 3 % del grupo. Los cuatro errores no comparten ningún atributo registrado: vienen de hoteles distintos, de diseños de tarjeta distintos y de bandas de confianza distintas. La política: la tasa de error del flujo aceptado en cualquier campo debe mantenerse por debajo del 3 %, y los revisores tienen capacidad libre esta semana. ¿Qué debe hacer el equipo?"),
      [("a", "Return the nationality field to full review now and label more of its records, across hotels and layouts, to find what the errors share.",
        "Devolver el campo de nacionalidad a revisión completa ya y etiquetar más registros, de varios hoteles y diseños, para hallar qué comparten los errores."),
       ("b", "Raise the field's cut-off until the four sampled errors would have gone to a person, and keep accepting everything above the new cut-off.",
        "Subir el umbral del campo hasta que los cuatro errores muestreados habrían ido a una persona y seguir aceptando todo lo que quede por encima del umbral nuevo."),
       ("c", "Keep accepting the field, double its sample next week, and return it to review only if the larger sample confirms the breach.",
        "Seguir aceptando el campo, duplicar su muestra la próxima semana y devolverlo a revisión solo si la muestra mayor confirma el incumplimiento."),
       ("d", "Add the four corrected cards to the extraction prompt as examples and keep accepting the field while next week's sample is read.",
        "Agregar las cuatro tarjetas corregidas al *prompt* de extracción como ejemplos y seguir aceptando el campo mientras se lee la muestra de la próxima semana.")],
      ["a"],
      ("The interval already accounts for the small sample, so the tolerance is breached, and with no shared attribute the cause is unknown. Containing the field with the spare review capacity stops the damage, and the extra labels are how the cause, and then any new cut-off, can be found and checked.",
       "El intervalo ya tiene en cuenta la muestra pequeña, así que la tolerancia está incumplida, y sin atributo común la causa se desconoce. Contener el campo con la capacidad de revisión libre detiene el daño, y las etiquetas adicionales son la forma de encontrar la causa y luego de hallar y comprobar un umbral nuevo."),
      {"b": ("A cut-off fitted to four errors is fitted to noise as much as to a pattern, and it has not been checked on records that were not used to choose it, so nothing shows that the accepted stream is back under 3 %.", "Un umbral ajustado a cuatro errores se ajusta tanto al ruido como a un patrón, y no se ha comprobado con registros que no sirvieron para elegirlo, así que nada muestra que el flujo aceptado vuelva a estar por debajo del 3 %."),
       "c": ("The breach is already established by the interval, and spare reviewers are available, so another week of accepting a field known to exceed the tolerance trades certain errors for a bigger sample.", "El incumplimiento ya lo establece el intervalo y hay revisores libres, así que otra semana aceptando un campo que se sabe que supera la tolerancia cambia errores seguros por una muestra mayor."),
       "d": ("Examples may help, but nobody knows the cause, so nobody knows that they address it; the field keeps accepting wrong values until labels show whether the change worked.", "Los ejemplos pueden ayudar, pero nadie conoce la causa, así que nadie sabe si la atienden; el campo sigue aceptando valores erróneos hasta que las etiquetas muestren si el cambio funcionó.")},
      [GUIDE]),


    q(327, "sc-6", "basic", ["k3"],
      ("A freight forwarder extracts fourteen fields from bills of lading into a JSON schema. The extractor can be asked for one confidence per field or one confidence for the whole bill. The forwarder's policy: reviewer attention must go to the specific values most likely to be wrong, and each field's cut-off must rest on that field's own labelled outcomes. Which design fits?",
       "Un transitario de carga extrae catorce campos de conocimientos de embarque hacia un schema JSON. Se puede pedir al extractor una confianza por campo o una sola confianza para todo el documento. La política del transitario: la atención del revisor debe dirigirse a los valores concretos con más probabilidad de ser erróneos, y el umbral de cada campo debe apoyarse en los resultados etiquetados de ese mismo campo. ¿Qué diseño encaja?"),
      [("a", "One confidence for each field, with each field's own cut-off chosen from the labelled outcomes of that same field alone.",
        "Una confianza por cada campo, con el umbral propio de cada campo elegido únicamente a partir de los resultados etiquetados de ese mismo campo."),
       ("b", "One confidence per field, with a single cut-off chosen on all fields pooled, because the labelled set is large enough.",
        "Una confianza por campo, con un único umbral elegido sobre todos los campos juntos, porque el conjunto etiquetado es lo bastante grande."),
       ("c", "One confidence for the whole bill, with a cut-off per field chosen from how each field fared on bills with a low bill-level score.",
        "Una confianza para todo el documento, con un umbral por campo elegido según cómo le fue a cada campo en los documentos con una puntuación global baja."),
       ("d", "One confidence per field, with cut-offs measured for the four hardest fields and the other ten fixed at 0.90 as a house default.",
        "Una confianza por campo, con umbrales medidos para los cuatro campos más difíciles y los otros diez fijados en 0,90 como valor por defecto de la casa.")],
      ["a"],
      ("A score per field points the reviewer at individual values, and measuring each field's cut-off on its own labelled outcomes is what the policy requires, since fields differ in how often they are wrong at the same stated confidence.",
       "Una puntuación por campo dirige al revisor hacia valores concretos, y medir el umbral de cada campo con sus propios resultados etiquetados es lo que exige la política, ya que los campos difieren en la frecuencia con que fallan con la misma confianza declarada."),
      {"b": ("Pooling the fields lets the easy ones set the cut-off for the hard ones, so a field that is wrong more often at the same stated confidence is accepted on evidence that belongs to other fields, however large the set.", "Juntar los campos deja que los fáciles fijen el umbral de los difíciles, así que un campo que falla más con la misma confianza declarada se acepta con evidencia que pertenece a otros campos, por grande que sea el conjunto."),
       "c": ("A bill-level score cannot tell the reviewer which of the fourteen values to look at, and cut-offs derived from it still do not rest on each field's own score against its own outcomes.", "Una puntuación por documento no dice al revisor cuál de los catorce valores mirar, y los umbrales derivados de ella tampoco se apoyan en la puntuación de cada campo frente a sus propios resultados."),
       "d": ("Ten fields would be accepted on a number nobody measured for them, which the policy rules out; the default may be right for some of them and wrong for others, and nothing in the data says which.", "Diez campos se aceptarían con un número que nadie midió para ellos, algo que la política descarta; el valor por defecto puede acertar en unos y fallar en otros, y nada en los datos dice cuáles.")},
      [GUIDE]),


    q(328, "sc-6", "advanced", ["s3", "s4"],
      ("A bank's extractor reads statements into a JSON schema. On 2,000 labelled statements it reports confidence 0.99 or 1.0 for more than 95 % of values, right or wrong, so the stated confidence cannot separate good values from bad. Measured per segment, nine of twelve segments have a 95 % interval lower end of at least 98 %, and three do not; those three make up about 120 of the 1,200 records that arrive each day. The policy: records skip review only in a segment whose measured accuracy meets 98 %. Reviewers can read 150 records a day. Which plan fits?",
       "El extractor de un banco lee extractos hacia un schema JSON. En 2 000 extractos etiquetados informa confianza 0,99 o 1,0 para más del 95 % de los valores, acierten o no, así que la confianza declarada no separa los valores buenos de los malos. Medido por segmento, nueve de doce segmentos tienen un extremo inferior del intervalo del 95 % de al menos 98 %, y tres no; esos tres suman unos 120 de los 1 200 registros que llegan cada día. La política: los registros omiten la revisión solo en un segmento cuya exactitud medida alcance el 98 %. Los revisores pueden leer 150 registros al día. ¿Qué plan encaja?"),
      [("a", "Send every record of the three below-bar segments to a person, accept the rest, and use the other 30 reads on a stratified sample of what is accepted.",
        "Enviar a una persona todos los registros de los tres segmentos bajo el listón, aceptar el resto y usar las otras 30 lecturas en una muestra estratificada."),
       ("b", "Send the 150 records with the lowest stated confidence to a person each day and accept the other 1,050 without further checks.",
        "Enviar cada día a una persona los 150 registros de menor confianza declarada y aceptar los otros 1 050 sin más comprobaciones."),
       ("c", "Accept every record whose evidence quote is found in the source and whose sources agree, and send the rest, about 150 a day, to a person.",
        "Aceptar todo registro cuya cita de evidencia aparece en la fuente y cuyas fuentes coinciden, y enviar el resto, unos 150 al día, a una persona."),
       ("d", "Ask the model to spread its confidence over the full range, recalibrate on the new values next month, and meanwhile have reviewers read 150 records a day at random.",
        "Pedir al modelo que reparta su confianza por todo el rango, recalibrar con los valores nuevos el mes próximo y, entretanto, que los revisores lean 150 registros al día al azar.")],
      ["a"],
      ("The policy ties skipping review to a segment's measured accuracy, not to the stated score, so the three below-bar segments must be read in full. They use 120 of the 150 daily reads, which fits, and the 30 left over feed a stratified sample that keeps checking the nine segments that were opened.",
       "La política vincula omitir la revisión a la exactitud medida del segmento y no a la puntuación declarada, así que los tres segmentos por debajo del listón deben leerse completos. Usan 120 de las 150 lecturas diarias, lo que cabe, y las 30 sobrantes alimentan una muestra estratificada que sigue comprobando los nueve segmentos que se abrieron."),
      {"b": ("With the stated confidence nearly constant, the 150 lowest are close to an arbitrary pick, so most of the three weak segments' records would be accepted unread, against a policy that keeps them in review.", "Con la confianza declarada casi constante, los 150 más bajos son casi una elección arbitraria, así que la mayoría de los registros de los tres segmentos débiles se aceptaría sin leer, contra una política que los mantiene en revisión."),
       "c": ("These checks catch missing evidence and contradictions, not a weak segment; records from a below-bar segment would be accepted whenever the quote exists and the sources agree, which the policy does not allow.", "Estas comprobaciones detectan evidencia ausente y contradicciones, no un segmento débil; los registros de un segmento por debajo del listón se aceptarían siempre que exista la cita y las fuentes coincidan, algo que la política no permite."),
       "d": ("A wider spread changes what the model writes, not whether the numbers carry information, and a random 150 of 1,200 leaves most records of the weak segments unread for a month.", "Una dispersión mayor cambia lo que el modelo escribe, no si los números llevan información, y 150 al azar de 1 200 dejan sin leer la mayoría de los registros de los segmentos débiles durante un mes.")},
      [GUIDE]),


    q(329, "sc-6", "advanced", ["s2", "k4"],
      ("A vehicle-inspection company extracts fields from garage reports into a JSON schema and will reduce review in stages. Its policy: a segment may enter a stage only if the lower end of its 95 % interval is at least 97 % and it has at least 100 confident labelled records; among the segments that qualify, start with the one that removes the most review work. The segments, with monthly records, lower end and confident labels: `odometer`, 9,000 records, 95.8 %, 400 labels; `plate_number`, 3,000, 98.4 %, 350; `inspection_date`, 5,500, 97.6 %, 220; `mechanic_name`, 700, 99.1 %, 90. Which segment enters the first stage?",
       "Una empresa de inspección de vehículos extrae campos de informes de talleres hacia un schema JSON y reducirá la revisión por etapas. Su política: un segmento puede entrar en una etapa solo si el extremo inferior de su intervalo del 95 % es al menos 97 % y tiene al menos 100 registros confiados etiquetados; entre los segmentos que califican, se empieza por el que quita más trabajo de revisión. Los segmentos, con registros mensuales, extremo inferior y etiquetas confiadas: `odometer`, 9 000 registros, 95,8 %, 400 etiquetas; `plate_number`, 3 000, 98,4 %, 350; `inspection_date`, 5 500, 97,6 %, 220; `mechanic_name`, 700, 99,1 %, 90. ¿Qué segmento entra en la primera etapa?"),
      [("a", "`inspection_date`: it qualifies, and among the qualifying segments it removes the most review work.",
        "`inspection_date`: califica y, entre los segmentos que califican, es el que quita más trabajo de revisión."),
       ("b", "`odometer`: it has by far the most records, so it removes the most review work of all.",
        "`odometer`: es el que tiene más registros con diferencia, así que es el que quita más trabajo de revisión de todos."),
       ("c", "`plate_number`: it has the highest lower end among the segments with enough labels, so it is the safest first step.",
        "`plate_number`: tiene el extremo inferior más alto entre los segmentos con etiquetas suficientes, así que es el primer paso más seguro."),
       ("d", "`mechanic_name`: it has the highest lower end of all four, so it is the safest first step.",
        "`mechanic_name`: tiene el extremo inferior más alto de los cuatro, así que es el primer paso más seguro.")],
      ["a"],
      ("The stated conditions rule out two segments and admit two: `odometer` fails the 97 % line and `mechanic_name` has fewer than 100 labels, while `plate_number` and `inspection_date` both qualify. The policy then picks the one with more records, which is `inspection_date` at 5,500 against 3,000.",
       "Las condiciones declaradas descartan dos segmentos y admiten dos: `odometer` no llega a la línea del 97 % y `mechanic_name` tiene menos de 100 etiquetas, mientras que `plate_number` e `inspection_date` califican ambos. La política elige entonces el de más registros, que es `inspection_date` con 5 500 frente a 3 000."),
      {"b": ("Its lower end of 95.8 % is under the 97 % line, so it does not qualify however many records it has; volume decides only among the qualifying segments.", "Su extremo inferior del 95,8 % queda bajo la línea del 97 %, así que no califica por muchos registros que tenga; el volumen decide solo entre los segmentos que califican."),
       "c": ("It qualifies, but the policy ranks qualifying segments by the review work removed, not by margin of safety, and it removes fewer records than `inspection_date`.", "Califica, pero la política ordena los segmentos que califican por el trabajo de revisión que quitan y no por el margen de seguridad, y quita menos registros que `inspection_date`."),
       "d": ("Only 90 confident labels back it, below the minimum of 100, so its high lower end cannot count yet and the segment does not qualify.", "Solo 90 etiquetas confiadas lo respaldan, por debajo del mínimo de 100, así que su extremo inferior alto aún no cuenta y el segmento no califica.")},
      [GUIDE]),

    q(330, "sc-6", "intermediate", ["s4"],
      ("A trade-compliance team extracts fields from import permits. Its policy: the output must be validated against a JSON schema by the API's structured-output mechanism, and every value must come with a quote from the permit that a reviewer can find word for word. A colleague proposes turning on the API's citations feature for the permit documents while also requesting the schema. What do you advise?",
       "Un equipo de cumplimiento comercial extrae campos de permisos de importación. Su política: la salida debe validarse contra un schema JSON mediante el mecanismo de salida estructurada de la API, y cada valor debe venir con una cita textual del permiso que un revisor pueda encontrar palabra por palabra. Un colega propone activar la función de citaciones (*citations*) de la API para los permisos y solicitar a la vez el schema. ¿Qué aconsejas?"),
      [("a", "Ask for the quote as a string field in the schema; check in your code that it occurs in the permit text, routing misses to a person.",
        "Pedir la cita textual como campo del schema; comprobar con código propio que aparece en el permiso y enviar las que no a una persona."),
       ("b", "Enable both; the API merges the citation blocks into the matching fields of the JSON object returned for each permit, so each value carries its passage.",
        "Activar ambas; la API integra los bloques de citación en los campos correspondientes del objeto JSON que devuelve para cada permiso."),
       ("c", "Enable citations alone and parse the JSON out of the text reply with your own validator, dropping the schema mechanism the API enforces.",
        "Activar solo las citaciones y extraer el JSON de la respuesta de texto con tu propio validador, abandonando el mecanismo de schema que impone la API."),
       ("d", "Enable both, and when the API returns an error, retry the same request without the schema.",
        "Activar ambas y, cuando la API devuelva un error, repetir la misma solicitud sin el schema.")],
      ["a"],
      ("The documentation states that citations and structured outputs cannot be combined, and the policy requires the structured-output schema. A quote field checked by your own code gives the reviewer a passage to find and routes any quote that is not in the permit to a person.",
       "La documentación afirma que las citaciones y las salidas estructuradas no pueden combinarse, y la política exige el schema de salida estructurada. Un campo de cita textual comprobado por tu propio código da al revisor un pasaje que buscar y envía a una persona cualquier cita textual que no esté en el permiso."),
      {"b": ("The documentation says the two features are incompatible and that enabling both returns an error, so there is no merging of citation blocks into schema fields.", "La documentación dice que las dos funciones son incompatibles y que activarlas a la vez devuelve un error, así que no hay integración de bloques de citación en campos del schema."),
       "c": ("It would drop the API-enforced schema that the policy requires, and parsing JSON from free text brings back the malformed-output failures that structured outputs remove.", "Abandonaría el schema impuesto por la API que exige la política, y analizar JSON a partir de texto libre devuelve los fallos de salida mal formada que las salidas estructuradas eliminan."),
       "d": ("The error is a rejection of the combination, so a retry without the schema removes the validation the policy requires, and the retry silently changes the output's contract.", "El error es un rechazo de la combinación, así que reintentar sin el schema elimina la validación que exige la política y el reintento cambia en silencio el contrato de la salida.")},
      [GUIDE, DOCS], basis="docs"),

    q(331, "sc-6", "advanced", ["k2", "s1"],
      ("A scholarship office extracts the grade-average field from applications into a JSON schema and accepts confident extractions automatically. Two weeks ago the office changed its application form. Since then a sample of 40 accepted records for that field has no wrong value, and the 95 % interval for its error rate runs from 0 % to about 8.8 %. The agreed tolerance is 7 %, and a claim of being within tolerance needs the interval's upper end at or below it, using only records from the current form. Last month's sample of 25 clean records came from the old form. The director wants to declare the field within tolerance and stop sampling it. What do you conclude?",
       "Una oficina de becas extrae el campo de promedio de calificaciones de las solicitudes hacia un schema JSON y acepta automáticamente las extracciones confiadas. Hace dos semanas la oficina cambió el formulario de solicitud. Desde entonces una muestra de 40 registros aceptados de ese campo no tiene ningún valor erróneo, y el intervalo del 95 % para su tasa de error va del 0 % a cerca del 8,8 %. La tolerancia acordada es del 7 %, y afirmar que se está dentro de la tolerancia exige que el extremo superior del intervalo quede en ella o por debajo, usando solo registros del formulario actual. La muestra del mes pasado, de 25 registros limpios, venía del formulario antiguo. La directora quiere declarar el campo dentro de la tolerancia y dejar de muestrearlo. ¿Qué concluyes?"),
      [("a", "It shows only an error rate under about 8.8 %; keep sampling the current form until about 52 clean records support 7 %.",
        "Solo muestra una tasa de error inferior a cerca del 8,8 %; seguir muestreando este formulario hasta que 52 registros limpios respalden el 7 %."),
       ("b", "Pool last month's 25 clean records with the 40 for 65 clean ones, which support the 7 % claim, and stop sampling the field.",
        "Juntar los 25 registros limpios del mes pasado con los 40 para tener 65 limpios, que respaldan el 7 %, y dejar de muestrear el campo."),
       ("c", "Accept the claim at 45 clean records, since five more clean records would bring the upper end close enough to 7 %.",
        "Aceptar la afirmación con 45 registros limpios, ya que cinco registros limpios más acercarían lo suficiente el extremo superior al 7 %."),
       ("d", "Declare the field within tolerance, because no wrong value has appeared in 40 records, and revisit it at the start of next quarter.",
        "Declarar el campo dentro de la tolerancia, porque no ha aparecido ningún valor erróneo en 40 registros, y revisarlo al comenzar el próximo trimestre.")],
      ["a"],
      ("Zero errors in 40 records rules out only large error rates: the interval's upper end, about 8.8 %, is above the 7 % tolerance. About 52 clean records from the current form would bring it to the tolerance, so the sampling has to continue, and it should continue afterwards too.",
       "Cero errores en 40 registros descarta solo tasas de error altas: el extremo superior del intervalo, cerca del 8,8 %, está por encima de la tolerancia del 7 %. Unos 52 registros limpios del formulario actual lo llevarían a la tolerancia, así que el muestreo debe continuar, y debe seguir después también."),
      {"b": ("The 25 records come from the old form, which the policy excludes; they say nothing about how the extractor reads the current one, and 65 clean records would support the claim only if they were all drawn from it.", "Los 25 registros vienen del formulario antiguo, que la política excluye; no dicen nada de cómo lee el extractor el actual, y 65 registros limpios respaldarían la afirmación solo si todos vinieran de él."),
       "c": ("At 45 clean records the interval's upper end is still about 7.9 %, above the tolerance, and a claim made by rounding is the kind of conclusion the interval exists to prevent.", "Con 45 registros limpios el extremo superior del intervalo sigue en cerca del 7,9 %, por encima de la tolerancia, y una afirmación hecha por redondeo es justo el tipo de conclusión que el intervalo existe para evitar."),
       "d": ("Not finding an error in 40 records does not show there are none, since the upper end of 8.8 % is how large the rate could still plausibly be, and a quarter without a sample leaves the new form unwatched.", "No encontrar un error en 40 registros no demuestra que no existan, porque el extremo superior de 8,8 % es lo grande que la tasa aún podría ser razonablemente, y un trimestre sin muestra deja sin vigilar el formulario nuevo.")},
      [GUIDE]),


]


# Stable option IDs follow the final order; the correct option is moved so keys do not cluster on "a".
_KEY_POSITION = {320: 2, 321: 0, 322: 3, 323: 1, 324: 3, 325: 1, 326: 2, 327: 1, 328: 2, 329: 0, 330: 3, 331: 1}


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
