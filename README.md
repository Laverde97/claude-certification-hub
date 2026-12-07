# Claude Certification Learning Hub

**Learn · Build · Practice · Certify** — [English](#english) · [Español](#español)

> **Independent, unofficial study project. Not affiliated with, sponsored by or endorsed by Anthropic.** Work in progress. No human academic validation yet.

## English

### Purpose

A bilingual (English and Spanish) learning platform for the **CCAR-F · Claude Certified Architect – Foundations** certification, built to teach engineering judgement rather than exam memorisation. It is also an open record of how such material can be produced and checked with AI agents.

### Status

| Domain | Task statements with a unit |
|---|---|
| 1 · Agentic architecture and orchestration | 7 of 7 |
| 2 · Tool design and MCP integration | 5 of 5 |
| 3 · Claude Code configuration and workflows | 6 of 6 |
| 4 · Prompt engineering and structured output | 6 of 6 |
| 5 · Context management and reliability | 6 of 6 |
| **Total** | **30 of 30 (100 %)** |

- **339 original practice questions** (EN and ES), 306 of them eligible for a future exam simulator. By domain: 75, 51, 69, 72 and 72 for domains 1–5.
- 170 glossary terms and 362 flashcards.
- Per-unit detail: [`_docs/CURRICULUM_COVERAGE.md`](_docs/CURRICULUM_COVERAGE.md).

### How content is reviewed

Units and questions are **reviewed by AI agents, not by people**. An author agent builds a unit; separate read-only agents score it against a 14-criterion rubric ([`_docs/REVIEW_RUBRIC.md`](_docs/REVIEW_RUBRIC.md)); findings are fixed and re-reviewed (all 30 units have been through this process). Scripts check structure, bilingual parity, terminology and closeness to the exam guide. **Human-approved questions: 0.** Treat the material as unverified by a human expert.

### Teaching method

Each task statement has a unit with objectives, concepts, examples, graded exercises with explained solutions, self-checks and practice questions. Content is labelled as guide-backed, documentation-backed, original or out of scope. Where the exam guide and current product documentation differ, the difference is recorded in [`_docs/DISCREPANCIES.md`](_docs/DISCREPANCIES.md).

Code examples run offline against **deterministic mocks**. Their costs, latencies, rates and model behaviour are teaching assumptions, not measurements of any API.

### Tools used

- **Claude Code** (Anthropic's CLI) was the main authoring, review and testing tool.
- **OpenCode** contributed a partial draft of one unit (TS 4.3: three English pages, example code and unit data), which Claude Code then verified, corrected and completed.

### Stack and architecture

Quarto (two website projects), plain JavaScript modules, JSON data, Python build scripts, pytest, Node's test runner and Playwright with axe. No backend, account or paid API is needed.

`en/` and `es/` have identical relative paths. `shared/` is the single source of CSS, JavaScript, data and code examples; `scripts/sync_shared.py` copies it into each project and `scripts/build.py` assembles `_site/`. Progress stays in the browser's `localStorage`. See [`_docs/ARCHITECTURE.md`](_docs/ARCHITECTURE.md).

```text
en/, es/    mirrored Quarto projects          schemas/   JSON Schemas
shared/     data, code, CSS, JS, images       tests/     unit, integration, end-to-end
scripts/    build, validation, question bank  _docs/     design, sources, reviews, reports
```

### Install and run

Requires Quarto (tested 1.9.38), Python 3.11 or later (tested 3.14), [uv](https://docs.astral.sh/uv/) and Node.js (tested 24).

```bash
uv sync
npm install
npx playwright install chromium     # only for the end-to-end tests
python3 scripts/build.py --serve    # http://localhost:4321/claude-certification-hub/
cd shared/code && python3 -m ccar_f.ts_1_1.ex1_basic_loop   # one example, offline
```

### Tests

```bash
python3 scripts/build.py
uv run pytest
npm run test:js
npm run test:e2e
```

Latest recorded run: see the first entry of [`_docs/TEST_REPORT.md`](_docs/TEST_REPORT.md).

### Roadmap

1. The exam simulator, the labs, the study planner and the dashboard.
2. Human academic review (no question is human-approved yet).
3. A full audit and, only after that, a final release.

Details: [`_docs/ROADMAP.md`](_docs/ROADMAP.md).

### Known limitations

- The labs, the simulator and the study planner are not built.
- The simulator is not built; 14 of the 15 four-scenario combinations can fill the design domain quotas for a 60-item exam, and scenarios 1, 3, 5 and 6 together are 3 domain-3 questions short; eligible questions for scenarios 1 to 6 are 52, 46, 56, 71, 35 and 46; scenario 5 has the fewest.
- End-to-end tests still time out intermittently under load; the cause is not known.
- The originality screen compares word sequences. It cannot detect translation or close adaptation and is not a legal assessment.
- Product behaviour changes; documentation references carry their consultation date.

### Deployment, sources and rights

The website is published as an **unofficial public preview** at <https://laverde97.github.io/claude-certification-hub/>, with all 30 units. It asks search engines not to index it. It is not a final release: no content has been validated by a person.

The official exam guide defines the scope and is **not** included or redistributed; it is cited by section and page. Domain and scenario names are used only to identify the exam scope; task statements are identified by number and page, with this project's own descriptions. Claude, Claude Code and Anthropic are trademarks of Anthropic.

**No license has been granted.** The author has not yet chosen one, so no permission to reuse or redistribute this content or code is given beyond what GitHub's terms allow for viewing and forking.

## Español

### Propósito

Plataforma de aprendizaje bilingüe (inglés y español) para la certificación **CCAR-F · Claude Certified Architect – Foundations**, pensada para enseñar criterio de ingeniería y no a memorizar un examen. Es además un registro abierto de cómo producir y comprobar este tipo de material con agentes de IA.

> **Proyecto de estudio independiente y no oficial. Sin afiliación, patrocinio ni aval de Anthropic.** En desarrollo. Aún sin validación académica humana.

### Estado

| Dominio | *Task statements* con unidad |
|---|---|
| 1 · Arquitectura y orquestación agéntica | 7 de 7 |
| 2 · Diseño de herramientas e integración MCP | 5 de 5 |
| 3 · Configuración y flujos de Claude Code | 6 de 6 |
| 4 · *Prompt engineering* y salida estructurada | 6 de 6 |
| 5 · Gestión del contexto y fiabilidad | 6 de 6 |
| **Total** | **30 de 30 (100 %)** |

- **339 preguntas de práctica originales** (EN y ES), 306 aptas para un futuro simulador. Por dominio: 75, 51, 69, 72 y 72 en los dominios 1 a 5.
- 170 términos de glosario y 362 *flashcards*.

### Cómo se revisa el contenido

Las unidades y preguntas las **revisan agentes de IA, no personas**. Un agente autor construye la unidad; otros agentes, en modo de solo lectura, la puntúan con una rúbrica de 14 criterios; los hallazgos se corrigen y se vuelven a revisar (las 30 unidades han pasado por este proceso). Hay comprobaciones automáticas de estructura, paridad bilingüe, terminología y cercanía a la guía del examen. **Preguntas aprobadas por una persona: 0.**

### Método

Cada *task statement* tiene una unidad con objetivos, conceptos, ejemplos, ejercicios graduados con soluciones explicadas, autoevaluación y preguntas. Los ejemplos de código funcionan sin conexión con **simulaciones deterministas**: sus costos, latencias, tasas y comportamiento son supuestos didácticos, no mediciones de ninguna API.

### Herramientas, arquitectura y uso

**Claude Code** fue la herramienta principal de redacción, revisión y pruebas. **OpenCode** aportó un borrador parcial de una unidad (TS 4.3: tres páginas en inglés, código de ejemplo y datos de la unidad), que Claude Code verificó, corrigió y completó.

Se usan Quarto, módulos de JavaScript, datos JSON, *scripts* de Python, pytest, el ejecutor de pruebas de Node y Playwright con axe. `en/` y `es/` tienen las mismas rutas; `shared/` es la fuente única. No hace falta servidor, cuenta ni API de pago. Los comandos de instalación y de pruebas son los de la sección en inglés ([Install and run](#install-and-run)).

### Hoja de ruta y limitaciones

- Pendiente: los laboratorios, el simulador, el panel, una auditoría completa y la revisión académica humana.
- El simulador no está construido; 14 de las 15 combinaciones de cuatro escenarios pueden completar las cuotas de diseño por dominio de un examen de 60 ítems, y los escenarios 1, 3, 5 y 6 juntos se quedan cortos en 3 preguntas del dominio 3; las preguntas aptas de los escenarios 1 a 6 son 52, 46, 56, 71, 35 y 46; el escenario 5 es el que menos tiene.
- Las pruebas de extremo a extremo todavía tienen tiempos de espera intermitentes con carga; no se conoce la causa.
- El control de originalidad compara secuencias de palabras: no detecta traducciones ni adaptaciones cercanas y no es una evaluación legal.

### Publicación, fuentes y derechos

El sitio web está publicado como **vista previa pública no oficial** en <https://laverde97.github.io/claude-certification-hub/>, con las 30 unidades. Pide a los buscadores que no lo indexen. No es una versión final: ninguna persona ha validado el contenido.

La guía oficial del examen define el alcance y **no** se incluye ni se redistribuye; se cita por sección y página. Los nombres de dominios y escenarios se usan solo para identificar el alcance; los *task statements* se identifican por número y página, con descripciones propias. Claude, Claude Code y Anthropic son marcas de Anthropic.

**No se ha concedido ninguna licencia.** El autor todavía no ha elegido una, por lo que no se otorga permiso para reutilizar ni redistribuir el contenido o el código más allá de lo que permiten los términos de GitHub para verlo y bifurcarlo.
