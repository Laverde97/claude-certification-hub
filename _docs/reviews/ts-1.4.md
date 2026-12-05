# Revisión de la unidad TS 1.4 — Patrones de imposición y traspaso

> Todas las revisiones de este documento las hicieron **agentes independientes**, no personas. Ninguna constituye una validación humana. Los turnos del modelo están programados con el cliente simulado del TS 1.1; no hay pruebas contra la API real.

**Producción, según la política de eficiencia del autor:**
- El autor principal escribió el código, los datos y la unidad JSON.
- Sonnet redactó las páginas EN, las preguntas, el glosario y las flashcards, e hizo la traducción al español.
- La revisión técnica y la calificación de aceptación las hace el modelo de mayor capacidad.

## Ronda 1 — revisión técnica independiente (2026-11-25)

**Puntajes:** A1 2, A2 2, A3 2, A4 3, A5 3, A6 3, A7 3. El promedio es 2,57 y cumple el umbral. Aun así, un hallazgo medio era un error de exactitud sustantivo: las páginas afirmaban que el límite de reembolso se imponía en código, y la compuerta no lo comprobaba. Por eso **no se registra la aceptación** y se abre un ciclo de corrección.

Otros hallazgos:
- una referencia cruzada al TS 1.2 era errónea;
- el resolvedor de solicitudes con varios asuntos no verificaba al cliente ni la propiedad del pedido;
- el resumen del Ejemplo 4 estaba escrito a mano;
- `refund_amount` no era obligatorio;
- una prueba prometía más de lo que comprobaba;
- había redacciones que sonaban a mediciones;
- había pistas en las preguntas: las dos de selección múltiple tenían la clave a+b, y se detectaron ecos y claves más cortas o más largas.

**Elegibilidad:** las 10 preguntas son `exam-core` y sus claves son correctas.

### Ciclo de corrección 1 de 3

**Código:**
- La compuerta comprueba ahora el total del pedido y el límite de 500. Por encima del límite exige escalar.
- El resolvedor exige un cliente verificado y comprueba la propiedad de cada pedido.
- `compile_handoff` construye el resumen a partir de lo que el flujo encontró e hizo.
- `refund_amount` es obligatorio en los casos de reembolso.
- Se agregó un cliente no verificado a los datos.
- Hay pruebas nuevas: 15 en total.

**Contenido (EN/ES):**
- todas las afirmaciones son coherentes con la compuerta;
- se corrigió la referencia cruzada al TS 1.2;
- se eliminaron las redacciones que sonaban a mediciones.

**Preguntas:** se cambiaron las claves (q-0050 a b+d y q-0054 a c+e) y se reescribieron q-0048, q-0049, q-0052 y q-0055.

## Ronda 1 — revisión pedagógica y bilingüe independiente (2026-11-25, Sonnet)

**Puntajes:** B1 3, B2 3, B3 2, B4 2, B5 2, B6 2, B7 2. Ningún criterio queda por debajo de 2, pero había hallazgos mayores:
- las páginas 02 y 03 se contradecían sobre los campos requeridos del traspaso;
- K3 (cuándo escalar) no tenía ningún ejercicio que lo practicara;
- había preguntas redundantes y vacíos de juicio;
- q-0050 tenía la dificultad inflada;
- había pistas en las preguntas de traspaso;
- había calcos en el español.

**Corrección (dentro del ciclo 1):**
- se resolvió la contradicción: `refund_amount` es requerido cuando hay reembolso;
- se agregó el ejercicio **Básico 2** (¿escalar o no?), y K3 ahora apunta a Básico 2 e Intermedio 2;
- q-0046 se reescribió como clasificación de reglas y q-0055 como decisión de escalamiento;
- se ajustaron q-0049, q-0050, q-0053 y q-0054;
- en `#gate-design` se agregó que cero o varias coincidencias cuentan como no verificado;
- se corrigieron Intermedio 1 (el caso límite de `customer_id`) e Intermedio 2 (una afirmación que no estaba en el extracto);
- formato numérico es-CO en la prosa, y calques corregidos.

**Diferido a la auditoría bilingüe del Dominio 1** (son convenciones de todo el sitio, no de esta unidad): «fallo» o «falla», «hand-off» o «handoff», y ortografía británica o estadounidense.

## Ronda 2 — re-calificación con un agente nuevo (2026-11-25, modelo de mayor capacidad)

| Criterio | Ronda 1 | Ronda 2 | Criterio | Ronda 1 | Ronda 2 |
|---|---|---|---|---|---|
| A1 | 2 | 2 | B1 | 3 | 3 |
| A2 | 2 | 3 | B2 | 3 | 3 |
| A3 | 2 | 3 | B3 | 2 | 3 |
| A4 | 3 | 3 | B4 | 2 | 2 |
| A5 | 3 | 3 | B5 | 2 | 3 |
| A6 | 3 | 3 | B6 | 2 | 3 |
| A7 | 3 | 2 | B7 | 2 | 3 |

El promedio técnico es **2,71** y no queda ningún hallazgo crítico ni mayor. **Resultado: unidad aceptada**, tras 1 de los 3 ciclos de corrección permitidos.

El agente nuevo ejecutó los ejemplos y comprobó que las salidas y el código incluido coinciden con las páginas. Las pruebas pasan (45).

**Elegibilidad:** las 10 preguntas son `exam-core`, con claves correctas y la mejor única opción.

**Pulido posterior a la aceptación (2026-11-26):**
- la nota de una línea citada en las páginas ahora coincide con el código;
- se aclaró que detectar un reembolso por la palabra «refund» es una simplificación del código didáctico;
- se indica que los disparadores de escalamiento se desarrollan en el TS 5.2;
- se corrigió una frase duplicada en el índice ES;
- `investigate()` solo propone un reembolso si el pedido consta como dañado (con su prueba);
- formato numérico es-CO en una flashcard;
- q-0052 pasa a nivel básico.


**Regresión visual detectada en e2e (2026-11-26).** A 375 px había desbordamiento horizontal en la página de práctica. Las causas fueron:
- enunciados con registros de llamadas sin espacios (q-0047, q-0051);
- la navegación anterior/siguiente con títulos largos en ES.

**Corrección en el CSS del sitio (`shared/css/site.css`), que beneficia a todas las unidades:**
- `overflow-wrap: anywhere` en los componentes de pregunta;
- columnas flexibles en `nav.page-navigation`.

Además, la tabla de referencias quedó en un contenedor `.table-responsive`, y el conjunto de práctica declara la pregunta compartida q-0014 (TS 1.1). Con esto pasan 97 pruebas e2e.
