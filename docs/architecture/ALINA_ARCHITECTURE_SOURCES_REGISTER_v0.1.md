# ALINA-ARCH-SOURCES-001 — Реестр литературы и первоисточников для архитектурного проектирования

**Редакция:** 0.1 · **Дата:** 2026-12-06 · **Статус:** DRAFT / SOURCES REGISTER · **Назначение:** полная целевая архитектура ALINA + реализуемый срез MVP GraphRAG по OTUS.

> **Главное правило:** источник — не украшение списка литературы. Каждая запись должна обосновывать конкретный проектный тезис, альтернативу, критерий или метод проверки. Обязательная цепочка: **SOURCE → конкретный тезис и локатор → ARCH/ADR/REQ → TEST/EVIDENCE → экспертное решение**. Ссылка на карточку книги подтверждает библиографию и общую тему, но **не доказывает содержание непрочитанной главы**, не даёт права придумывать цитаты/страницы. Короткие цитаты в других документах — только после проверки оригинала с изданием и локатором.

Этот реестр дополняет, но **не заменяет** `docs/architecture/album/SOURCE_CITATION_AUDIT.md` в PR #8. Дубли нужно согласовать после review, сохранив историческую provenance.

## 1. Библиографический регистр: источники, применимость, ограничения

| ID | Библиографическая запись | Тип/предмет | Ссылка на первоисточник/издателя | Применение к ALINA | ADR/артефакт | Статус просмотра | Ограничение |
|---|---|---|---|---|---|---|---|
| ARC-01 | ISO/IEC/IEEE 42010:2022 | Architecture description / viewpoints | [Источник](https://www.iso.org/standard/74393.html) | C4, architecture views, stakeholders | ADR-001, ADR-014 | OFFICIAL_METADATA_VERIFIED | Full text/clauses require licensed copy |
| ARC-02 | Len Bass, Paul Clements, Rick Kazman — Software Architecture in Practice, 4th ed., Addison-Wesley, 2021/2022 | Architecture quality attributes & trade-offs | [Источник](https://www.sei.cmu.edu/library/software-architecture-in-practice-fourth-edition/) | Quality scenarios, design evaluation, architecture reviews | ADR-001, ADR-014 | PUBLISHER_RECORD_VERIFIED | Chapter/page citation only after reading owned edition |
| ARC-03 | Mark Richards, Neal Ford — Fundamentals of Software Architecture, 2nd ed., O'Reilly, 2025 | Architecture styles, modularity, architecture decisions | [Источник](https://www.oreilly.com/library/view/fundamentals-of-software/9781098175504/) | Microservices vs modular, decision risks, diagramming | ADR-001, ADR-016 | PUBLISHER_TOC_VERIFIED | Do not claim chapter content not inspected |
| ARC-04 | Simon Brown — C4 model (original author website) | C4 context/container/component/code and supporting diagrams | [Источник](https://c4model.com/) | Define consistent diagram levels for FULL and MVP overlays | ADR-001 | PRIMARY_AUTHOR_WEBSITE_VERIFIED | C4 is communication method, not deployment certification |
| ARC-05 | Michael Nygard — Documenting Architecture Decisions (2011) | ADR method | [Источник](https://www.cognitect.com/blog/2011/11/15/documenting-architecture-decisions) | ADR headings: context, decision, status, consequences | ADR REGISTER | PRIMARY_AUTHOR_ARTICLE_VERIFIED | Architecture decisions still require project evidence |
| REQ-01 | ISO/IEC/IEEE 29148:2018 | Requirements engineering | [Источник](https://www.iso.org/standard/72089.html) | Stakeholder needs, requirements quality, RTM | SRS/RTM | OFFICIAL_METADATA_VERIFIED | Exact clauses require full licensed text |
| QUAL-01 | ISO/IEC 25010:2023 | Product quality model | [Источник](https://www.iso.org/standard/78176.html) | Architecture quality attribute taxonomy, tests | ADR-012, QUAL | OFFICIAL_METADATA_VERIFIED | No claim of conformity |
| DATA-01 | Martin Kleppmann, Chris Riccomini — Designing Data-Intensive Applications, 2nd ed., O'Reilly, 2026 | Reliable scalable data systems | [Источник](https://www.oreilly.com/library/view/designing-data-intensive-applications/9781098119058/) | Storage/consistency/indexing and operational design | ADR-005, ADR-006, ADR-008 | PUBLISHER_RECORD_VERIFIED | Exact method/page requires chapter verification |
| AI-01 | Chip Huyen — AI Engineering: Building Applications with Foundation Models, O'Reilly, 2025 | AI engineering lifecycle | [Источник](https://www.oreilly.com/library/view/ai-engineering/9781098166298/ch01.html) | Model/agent design, evaluation, iteration | ADR-007, ADR-012, ADR-016 | PUBLISHER_CHAPTER_INDEX_VERIFIED | Only publisher content and earlier fragments reviewed; not entire book |
| RAG-01 | Patrick Lewis et al. — Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks, NeurIPS 2020 | Foundational RAG research | [Источник](https://papers.nips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html) | Specify retrieval + generation baseline | ADR-005, ADR-012 | PAPER_ABSTRACT_VERIFIED | Not an argument that GraphRAG always wins |
| GRAPH-01 | Darren Edge et al. — From Local to Global: A Graph RAG Approach to Query-Focused Summarization, 2024 | GraphRAG research | [Источник](https://arxiv.org/abs/2404.16130) | Compare local graph/global summaries with vector baseline | ADR-006, ADR-012 | PAPER_ABSTRACT_VERIFIED | Reported improvement is task/corpus dependent |
| GRAPH-02 | Microsoft Research — GraphRAG project | Reference implementation | [Источник](https://github.com/microsoft/graphrag) | Review extraction/graph/index/search patterns as alternatives | ADR-006 | OFFICIAL_PROJECT_REPO_VERIFIED | Default configurations may depend on external API; offline integration must be proven |
| EVAL-01 | Shahul Es et al. — RAGAS: Automated Evaluation of Retrieval Augmented Generation, 2023 | RAG evaluation research | [Источник](https://arxiv.org/abs/2309.15217) | Select metrics and triangulate with human references | ADR-012, QUAL | PAPER_ABSTRACT_VERIFIED | LLM judges are not independent ground truth |
| SEC-01 | NIST AI 600-1 — AI RMF Generative AI Profile, 2024 | GenAI risks and risk management | [Источник](https://doi.org/10.6028/NIST.AI.600-1) | Model/hallucination/indirect injection/sensitive-data risk register | ADR-009, ADR-010, QUAL | OFFICIAL_RECORD_VERIFIED | Voluntary risk guidance; not Russian legal compliance |
| SEC-02 | NIST SP 800-218 — SSDF v1.1, 2022 | Secure software lifecycle | [Источник](https://csrc.nist.gov/pubs/sp/800/218/final) | DevSecOps, CI, SBOM, release gates | ADR-013 | OFFICIAL_RECORD_VERIFIED | Check subsequent revisions/drafts before compliance claims |
| SEC-03 | ГОСТ Р 56939-2024 — Защита информации. Разработка безопасного ПО | Secure development in RF | [Источник](https://protect.gost.ru/gost/details/f3818925-a96f-4f55-96e9-46b44720ee64) | Secure SDLC, vulnerability handling, testing | ADR-010, ADR-013 | OFFICIAL_CARD_VERIFIED | Applicability and detailed clauses subject to review |
| DOC-01 | Docling project (IBM / Docling contributors) | Open-source PDF layout/table extraction reference | [Источник](https://github.com/docling-project/docling) | Candidate OCR/layout/table pipeline, benchmark against alternatives | ADR-004 | OFFICIAL_REPO_VERIFIED | Offline model assets and licenses need test, engineering tool not normative document |
| BPMN-01 | OMG BPMN 2.0.2 | Formal process notation | [Источник](https://www.omg.org/spec/BPMN/2.0.2) | Validate business flow XML and semantics | BPMN, BA-GATE | OFFICIAL_SPEC_VERIFIED | Schema validation alone does not prove semantic correctness |
| DMN-01 | OMG DMN 1.5 | Decision logic and FEEL | [Источник](https://www.omg.org/spec/DMN/1.5/) | Validate decision tables and FEEL interpretation | DMN, BA-GATE | OFFICIAL_SPEC_VERIFIED | Check actual XML version before applying 1.5 schema |
| GIS-01 | ФСТЭК России — приказ №117 от 11.04.2025, изменения 2026 | GIS protection requirements | [Источник](https://www.consultant.ru/document/cons_doc_LAW_507869/) | Future GIS applicability register, access/threat requirements | ADR-014, SEC | REQUIREMENTS_SCOPE_PRELIMINARY | Only after operator, system class, protected information and legal applicability determined |

## 2. Обязательное место научного основания в архитектуре

**Референс на книге, статье или стандарте не означает принятие технологии.**

| Проектный вопрос | Литературная опора | Применяемая методика (наш дизайн, не цитата) | Требуемая независимая проверка |
|---|---|---|---|
| Architecture FULL vs MVP | ARC-01–05, REQ-01 | Views, quality scenarios, trade-off и ADR | C4 walkthrough, реализационный срез, RTM |
| Ingestion сложных PDF | DOC-01, REQ-01 | Контракт сохраняет page/region и сырой файл | Тест scan, 2-column PDF, таблицы, locator accuracy |
| GraphRAG vs Vector RAG | RAG-01, GRAPH-01, GRAPH-02 | Реальный графовый обход; сравнение на общих задачах и корпусах | Проверка multi-hop, offline network egress, regression |
| Доказательная KB | DATA-01, RAG-01, SEC-01 | Различать источник, claim, expert inference, contradiction, evidence | Размеченный эталон, проверки источника и редакции |
| Security/ACL | SEC-01–03, GIS-01 | Распространить ACL/политику на derived artifacts и graph traversals; fail closed | Negative User A/B, graph side channels, poisoning |
| AI evaluation | EVAL-01, QUAL-01, AI-01 | Separate retrieval, citation, factual and task completion scores | Human reviewed gold TEST, no leakage |
| Production/GPU/Cost | ARC-02/03, DATA-01, AI-01 | Benchmark exact engine/model/quantization/GPU, budget VRAM including KV-cache, TCO | Raw measurements, ADR, sensitivity |
| BPMN/DMN decisions | BPMN-01, DMN-01 | Formal XML + human walkthrough | XSD + FEEL + exception coverage |

## 3. Поэтапное чтение, извлечение и трансформация в проектные решения

**P0 — до фиксации контекста / C4 / ADR:** ARC-01, ARC-02, ARC-03, ARC-04, ARC-05, REQ-01, SEC-03. Извлекаем viewpoints, decision records, architecture quality scenarios и регламент безопасной разработки; точные параграфы — после доступа к первотексту.

**P1 — информационная модель / GraphRAG / мультимодальность:** DATA-01, RAG-01, GRAPH-01, GRAPH-02, DOC-01. Строим 3–4 типа узлов *для MVP*, полноразмерную модель сущностей/evidence *для target*, сравниваем альтернативы, оформляем ADR-004/005/006/008.

**P2 — LLM, агент, eval, безопасность:** AI-01, EVAL-01, SEC-01/02, QUAL-01. Разделяем качество retrieval, answer и citation, проектируем guardrails и independent test. Не использовать оценку модели самой собой как достаточное доказательство.

**P3 — реализационная квалификация:** BPMN-01, DMN-01, SRS/RTM, ГОСТ РФ, тестовый и нагрузочный отчёты. Для ГОСТы/НПА отдельно добавляем применимый пункт и редакцию. Изменение законодательства или требований влечёт impact analysis.

## 4. Шаблон доказательной карточки на каждый значимый тезис
```yaml
evidence_id: ALINA-EVID-ARCH-0001
claim: "Краткий проверяемый инженерный тезис"
claim_type: source_statement | derived_assumption | project_hypothesis | observed_measurement
source_id: GRAPH-01
edition_or_revision: "версия/год"
locator: "глава/страница/раздел/рисунок/URL"
verified_excerpt: "только проверенная короткая цитата либо null"
paraphrase: "собственное обобщение, отличное от цитаты"
applicability: "для каких нагрузок/документов/моделей справедливо"
limitations: ["..."]
alternatives: ["..."]
decision_id: ADR-006
requirement_id: OTUS-I01
test_id: T-02
evidence_status: PROPOSED | SOURCE_READ | EXPERIMENT_PLANNED | VERIFIED | REJECTED
reviewed_by: null
```

## 5. Критерии допуска литературы в архитектурный baseline
1. Источник идентифицирован по первоиздателю/официальному сайту, сохранены авторы, год, издание, URL, дата сверки.
2. Для цитаты/алгоритма/формулы прочитан именно релевантный раздел и известен точный локатор; иначе `SOURCE_SECTION_REQUIRED`.
3. Отдельно указаны нормативный статус, юридическая применимость (для РФ), уровень научной доказательности и область переносимости результатов.
4. Выбор альтернативы опирается также на реальные условия ALINA и сравнение с baseline. Для научной статьи результат на чужом датасете не заменяет тест на нашем.
5. Связаны ADR, RTM, ПМИ, критерий и evidence. Никаких «на основании книги, значит принято».
6. Не размещать в публичном GitHub полный текст книг и документы ограниченного доступа; только легальные библиографические данные, короткие разрешённые цитаты и локаторы.

## 6. Открытые вопросы
- Полный текст ряда платных книг/стандартов ещё не прочитан; точные страницы и главы не утверждены.
- Перечень книг/ГОСТ из PR #8 нуждается в сверке на дубли и в сопоставлении тезисов с проверенными первотекстами.
- Требования уроков 21–30 OTUS пока `SOURCE_REQUIRED`; привязку литературы к ним нельзя выдавать за подлинные лекции.
- По ГИС требуется отдельный register applicability. Учебный MVP не имеет статуса аттестованной ГИС.

## 7. Матрица обновления в GitHub
`source_id + edition + local fragment + citation` → `requirement_id` → `adr_id` → `architecture_view` → `test_id` → `evidence_bundle_sha256` → `human_approval`.

**Решение на сегодня:** сформирован библиографический shortlist по официальным записям и первичным публикациям; **не заявляем прочтение полных книг, нормативную сертификацию или завершённую проверку ADR**.


## 8. Дополнение: профильная литература для C4 — проверенные фрагменты (06.12.2026)

| ID | Точный источник | Проверенный фрагмент / статус | Применение в ALINA |
|---|---|---|---|
| C4-BOOK-01 | **Simon Brown. The C4 Model: Visualizing Software Architecture.** O'Reilly Media, июнь 2026, ISBN 9798341660113. [Издатель](https://www.oreilly.com/library/view/the-c4-model/9798341660113/). | **SECTION_READ:** Preface и открытый фрагмент Chapter 2: *The Basics*; названия Chapter 3–8 и Appendix известны по издательскому TOC, но содержание соответствующих глав **не прочитано полностью**. | Принципы «карта архитектуры», уровни L1–L4; дополнительные Dynamic и Deployment; входной чек-лист ревью. |
| C4-BOOK-02 | **James Gough, Daniel Bryant, Matthew Auburn. Mastering API Architecture: Design, Operate, and Evolve API-Based Systems.** O'Reilly Media, 2022, ISBN 9781492090625. [Издатель](https://www.oreilly.com/library/view/mastering-api-architecture/9781492090625/). | **SECTION_READ (пользовательский PDF, early release):** Chapter 1, *API Architecture Case Study* и *A Brief Introduction to APIs*, PDF стр. 15–18 и 20; Figure 1-1 (Context), 1-2 (Container), 1-3 (Component). Поскольку early-release и книжная редакция могут различаться, локаторы **не переносить автоматически** в печатную 2022. | Реальный пример C4 от контекста к контейнерам и компонентам, граница API, связь схем и тестируемых интерфейсов. |
| C4-TOOLS-01 | **Structurizr. DSL Documentation**, https://docs.structurizr.com/dsl; разделы *Basics*, *Cookbook*, *Dynamic view*, *Deployment view*. | **OFFICIAL_DOCUMENTATION_READ**: DSL описывает модель и разные представления; средство моделирования, не самостоятельный стандарт C4. | Единый исходный workspace для C4 L1–L3 + dynamic/deployment; не плодить несовместимые рисунки. |
| C4-PRIMARY-01 | **Simon Brown. C4 Model for Visualising Software Architecture.** https://c4model.com/faq | **PRIMARY_AUTHOR_SITE_READ**: цели C4 — коммуникация и снижение разрыва между моделью и кодом. | Независимое определение Container vs deployment; риски ложного микросервисного дробления. |

**Обязательная оговорка:** C4-BOOK-02 реально найден в библиотеке пользователя; мы проверили конкретные страницы Chapter 1. C4-BOOK-01 проверен по доступным фрагментам сайта издателя, **не** полным платным текстом. Сноски и короткие цитаты по месту находятся в [C4 методической модели](ALINA_C4_LITERATURE_AND_QUALITY_v0.1.md).
