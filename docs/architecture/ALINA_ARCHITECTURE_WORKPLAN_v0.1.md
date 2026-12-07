# ALC-ARCH-PLAN-001 — План архитектурного проектирования ALINA-Аналитик
**Версия:** 0.1 · **Дата:** 2026-12-06 · **Статус:** DRAFT FOR OWNER REVIEW · **Связь:** ARCH-REVIEW-001 (#9), PR #8 (business analysis), PR #10 (architecture baseline).  
**Предмет:** полная защищённая платформа мультимодального анализа и доказательной модели знаний (TO-BE); реальный MVP — вертикальный срез по заданию OTUS с GraphRAG.

## 0. Правила архитектурного блока
1. Проектируем полный продукт; реализуем только оговорённый срез MVP. C4 и контракты FULL; deployment и тесты MVP отдельно, с различимыми статусами.
2. Источники — по месту (footnote у каждого утверждения/схемы/алгоритма/формулы). Применимость, статус прочтения, точный фрагмент, оригинальная короткая цитата при наличии, ограничения, ADR, тест. Не приписывать авторам наши решения.
3. Архитектурный выбор нельзя считать завершённым без альтернативы, критериев, измерений/оснований, рисков и review владельца. Статусы DRAFT/PROPOSED/APPROVED и NOT_STARTED/IMPLEMENTED/QUALIFIED независимы.
4. Отдельный evidence trail: SOURCE → REQ → BP/SA → CAP → C4/ADR → CONTRACT → TEST → EVIDENCE → HUMAN APPROVAL.
5. OTUS является обязательным baseline: локальный автономный GraphRAG, мультимодальность, stateful orchestration, Security-by-Design, Control/Data Planes, все требуемые C4/Deployment/Sequence/ER/DFD, локальная LLM, traces, нагрузка, видео. Профессиональные пакеты и Expert Factory относятся к целевой FULL, но не подменяют MVP.
6. ГИС/КИИ/ПДн: отдельный applicability profile и варианты deployment; учебный MVP не объявляется аттестованным.
7. Есть проверенная **авторская сводная карта OTUS 01–31** (5 страниц) и фрагмент первичного PDF занятия 30; это не равнозначно проверке исходных лекций/ДЗ 01–31. Темы зарегистрированы в ALINA_OTUS_01_31_SOURCE_TRACE_v0.1.md, статус PRIMARY_SOURCE_REQUIRED до фактической сверки.
8. Новые архитектурные артефакты не вносить в main без review; не смешивать PR #8 (альбом BA) и PR #10 (архитектурный baseline) без контроля версий и связей.

## 1. План-граф работ, зависимостей и gate
| ID / порядок | Архитектурная работа | Основные выходы | Обязательная проверка / gate |
|---|---|---|---|
| AR-00 | Исходные требования, аудит AS-IS | OTUS REQ register; AS-IS inventory; scope; stakeholder map; assumptions; RTM v0.1 | Пробелы/внутренние конфликты явно отмечены; G0 |
| AR-01 | Контекст FULL и назначение | Concept of Operations; use cases; бизнес-архитектура; C4 L1; trust boundary; capability map FULL/MVP/FUTURE | Связь всех Capabilities с потребителями, данными и требованиями |
| AR-02 | Quality attributes & architecture drivers | QAS: security, provenance, accuracy, availability, latency, cost, maintainability, offline, auditability; NFR budget | Измеримый response и test oracle для каждого QAS |
| AR-03 | Архитектурный стиль и контейнеры FULL | C4 L2; Control/Data Planes; API Gateway, ingest, graph, RAG, model serving, ACL, memory, expert review, observability; ADR-001 | Trade-offs: logical/physical vs MVP, failure/security domains |
| AR-04 | Функциональные компоненты и процессы | C4 L3–L4 targeted; component contracts; BPMN/DMN reconciled; Sequence success/fail/deny; state machine | Нет «висячих» акторов/узлов; errors & approvals explicit |
| AR-05 | Данные и доказательства | Conceptual/logical/physical data; ER; graph ontology FULL vs MVP 3–4 types; source/edition/fragment/claim/evidence; lifecycle; provenance | Referential, editioning, source locators and revocation tests defined |
| AR-06 | Мультимодальный ingestion | OCR/layout/table/image architecture, page/bbox mapping, parsing fallback, provenance, content quality profile; ADR | Dataset, baseline, supported/unsupported cases and controls |
| AR-07 | Retrieval & GraphRAG | Query planner; lexical/vector/hybrid/graph/re-rank; graph traversal; index lifecycle, context budget; evaluation protocol; ADR | Graph actually changes test result; baseline Vector RAG established |
| AR-08 | Cognitive/agent architecture | LangGraph or stateful alternative; Planner, Memory, Tools, Review, prompts, tool policy; C4 L3; workflows; Sequence | Checkpointer/retry, max steps, tools, memory safety, human approval |
| AR-09 | Security & regulatory applicability | DFD trust boundaries; STRIDE/AI-specific threats; ACL on source/chunks/nodes/edges/derived facts; guardrails; PII; audit/secret management; GIS register | User B denial, no egress, poisoning/prompt injection and fail-closed plans |
| AR-10 | Model and infrastructure architecture | Inference engine/model/quantization/KV-cache ADR; Deployment FULL vs Compose MVP; GPU/CPU/RAM/network; DMZ/Internal/Vault; topology | Resource capacity assumptions and measured benchmark design |
| AR-11 | Reliability, operations and delivery | Observability, backup/recovery, lifecycle, immutable evidence, CI/CD DevSecOps, SBOM, rollback/canary target, IaC plan | Trace end-to-end, incident recovery/replay and release gates |
| AR-12 | AI qualification, safety, load and economics | PМИ; gold-set separation, citation/hallucination and ACL oracles; load test; TCO formulas and sensitivity; roadmap | No fabricated percentages, loads, ROI or human sign-off; signed test protocol |
| AR-13 | Architecture review and freeze | Architecture Description / ADD; ADR register+decision matrix; verified reference audit; bidirectional RTM; deviations; model inventory | Independent review, blocking findings closed or approved waivers; G3 architecture baseline |
| AR-14 | MVP handoff and evolution | MVP deployment/implementation contracts; sprint breakdown; acceptance checklist; versioned roadmap to FULL | Each MVP contract is an approved slice of FULL, not separate architecture |

## 2. Полная модель ALINA — подсистемы FULL
- Access/identity/tenant, policy decision & enforcement, audit.
- Knowledge Librarian: source acquisition, identity, editions, deduplication, scheduling and classification.
- Multimodal recovery: PDF/OCR, table/formula/diagram/image, language/translation alignment.
- Knowledge evidence engine: claim/evidence/argument/contradiction/context/validity and controlled publication.
- GraphRAG and retrieval strategies: keyword/vector/hybrid/graph, rerank, provenance-aware inference.
- Stateful AI agent: planner, tools, memory, prompts, workflow policies, supervised execution.
- Domain profiles: regulation, scientific literature, tech docs, OSINT/CTI, narrative, code, configurable methodology.
- Expert commissions: replaceable roles/schools, mandates, conflict-of-interest, independent qualification.
- Scientific comparison, method registry, experiments, hypotheses, predictions & backtesting.
- Knowledge/Prompt/RAG packages for specialized agents (FUTURE).
- AI evaluation/test governance, observability, incident response, secure supply chain.
- Platform operations: serving, storage, DR, scaling, secrets, enterprise integration.

## 3. Mandatory minimum diagrams and documents
| Type | FULL target | MVP overlay |
|---|---|---|
| C4 Context L1 | All actors/external systems and data/trust zones | supported current actors |
| C4 Container L2 | logical microservices and storage boundaries | actual Compose containers (no false service claims) |
| C4 Component L3 | stateful agent, knowledge processing, GraphRAG, access | implemented components and contracts |
| C4 Code L4 | important typed interfaces/state/data and policy controls | actual implemented modules + links to tests |
| Deployment | target DMZ/internal/GPU/multi-tenant, secrets, backups, K8s evolution | exact local host/GPU, ports, volume, egress; Compose |
| Sequence | approved/denied/failure flows | runnable query with traces |
| DFD | sources → transformations → graph/vector → user; policy boundaries | trust/security checks at each store, search and output |
| ER/Graph | domain-wide knowledge and evidence model | simple graph schema + ACL/provenance |
| BPMN/DMN | controlled ingestion, expert qualification, publication, scenarios | E2E workflow and rejection paths |
| ADRs | architecture and 16+ significant decisions | high-impact decisions experimentally validated |

## 4. Initial ADR review order
1. ADR-001 — target container/microservice decomposition vs MVP modularity and Compose; why.
2. ADR-003 — LangGraph vs LlamaIndex Workflows, stateful execution and checkpointer.
3. ADR-004 — multimodal OCR/layout/table extraction pipeline.
4. ADR-006 — graph ontology, graph db and graph traversal proof.
5. ADR-009 — deny-by-default and derived-knowledge ACL.
6. ADR-007 — local serving, weights/quantization, GPU capacity/KV-cache.
7. ADR-012 — RAG/GraphRAG evaluation protocol, gold dataset, acceptance.
8. Remaining ADRs — integration, memory/lifecycle, secrets, quality, economics, delivery, GIS.

## 5. Literature protocol
Authoritative source and edition + exact checked page/section + permitted short original quotation + in-place footnote + applicability + project decision + test. Use existing `ALINA_ARCHITECTURE_SOURCES_REGISTER_v0.1.md` and `ALINA_CITATION_POLICY_v0.1.md`; review current project `SOURCE_CITATION_AUDIT.md` from PR #8. Core: C4 (Brown), architecture description (ISO 42010), quality/architecture (Bass/Clements/Kazman, ISO 25010), requirements (ISO 29148), ADR (Nygard), data (W3C PROV-DM / DDIA), GraphRAG (Edge), RAG (Lewis), evaluation (RAGAS), secure software (ГОСТ Р 56939-2024 / NIST SSDF), business/process OMG BPMN/DMN; applicable Russian GIS legislation kept in separate norm register. No unverifiable quotes.

## 6. Architecture review checklists
- [ ] One clear ALINA product definition (no agent-factory substitution).
- [ ] Each capability has a user, function, inputs, outputs, security boundary, data contract and owner.
- [ ] FULL architecture includes all conceived capabilities, but MVP allocation and roadmap are explicit.
- [ ] Every OTUS hard fail condition has a test or modelled acceptance condition.
- [ ] GraphRAG uses actual graph traversal, not decorative Neo4j; citation links to exact source location.
- [ ] ACL on derived knowledge, graph, chunks, summaries, caching and trace logs is defined before implementation.
- [ ] Every ADR explains alternative, decision, risks, assumptions, applicability, evidence and change trigger.
- [ ] Diagram source files and rendered views match; BPMN/DMN semantic validation explicit.
- [ ] No invented measurements or completion statuses.
- [ ] Coverage **всех 31 занятий** по первичным лекциям/ДЗ и сверка с авторской картой 01–31; непроверенные занятия остаются PRIMARY_SOURCE_REQUIRED.
- [ ] Approval: owner, architect, independent reviewer/IB where relevant; no false APPROVED.

## 7. First practical deliverable
Start with **AR-00 / AR-01**: `SYSTEM_CHARTER.md` + `CAPABILITY_MAP.md` + **C4 Level 1 FULL** and its **MVP overlay**. Existing PR #8 is input, not automatically accepted; link exact docs and review open contradictions. Only then C4 L2 and ADR-001.

**Approval gate:** This plan is a proposal, not owner-signed architecture or certification evidence.


## 7A. Обязательная профильная литература по C4 и критерии ревью схем

**На каждом из этапов AR-01, AR-03, AR-04, AR-10 и AR-13** используем не только ссылку на сайт C4, но и верифицированные книжные первоисточники с короткими цитатами непосредственно возле архитектурных решений. Подробные локаторы/цитаты/ограничения и тесты см. [ALINA-C4-001](ALINA_C4_LITERATURE_AND_QUALITY_v0.1.md).

| Этап | Источник и точный проверенный фрагмент | Архитектурное решение и тест |
|---|---|---|
| **AR-01 C4 L1** | Brown S., *The C4 Model*, O'Reilly, 2026, Chapter 2 *The Basics*, открытый фрагмент [^C4P1]; Gough/Bryant/Auburn, *Mastering API Architecture*, Chapter 1, PDF пользователя стр. 15–16, Fig. 1-1 [^C4P2] | Системный контекст как самостоятельное представление; TEST C4-T01 |
| **AR-03 C4 L2** | Gough et al., Chapter 1, PDF стр. 16–17, Fig. 1-2 [^C4P3]; Brown, Chapter 2 [^C4P1] | Контейнер как выполняемый сервис или хранилище (не синоним Docker), FULL vs MVP; C4-T02/T04 |
| **AR-04 C4 L3–L4** | Gough et al., PDF стр. 18–20, Fig. 1-3 [^C4P4]; Brown, главы 5–6 только TOC [^C4P5] | Границы компонентов и связь с кодом; C4-T03/T05 |
| **AR-10 Deployment/Dynamic** | Structurizr, official *Deployment view* и *Dynamic view* [^C4P6] | Узлы физического развёртывания и взаимодействия отдельно от статичной C4; C4-T07/T08 |
| **AR-13 экспертиза** | Brown, оглавление *Diagram Review Checklist* [^C4P5]; Structurizr DSL [^C4P6] | Соответствие межвидовой модели, локальных сносок, IDEF0/REQ и контракта; C4-T09/T10 |

[^C4P1]: Simon Brown. *The C4 Model: Visualizing Software Architecture*. O'Reilly, июнь 2026, ISBN 9798341660113, Chapter 2 *The Basics*, [официальный открытый фрагмент](https://www.oreilly.com/library/view/the-c4-model/9798341660113/ch02.html), старт раздела. Цитата (оригинал): “the set of hierarchical abstractions”. Статус: прочитан доступный фрагмент, не полная книга.
[^C4P2]: Gough J., Bryant D., Auburn M. *Mastering API Architecture*, ранний PDF пользователя, Chapter 1, PDF стр. 15–16, Fig. 1-1, [издание O'Reilly](https://www.oreilly.com/library/view/mastering-api-architecture/9781492090625/). Проверенная цитата: “set context for both a technical and non technical audience”. Статус: раздел прочитан.
[^C4P3]: Там же, PDF стр. 16–17, Fig. 1-2, цитата: “something that needs to be running”. Это граница контейнера C4, а не требование развёртывать отдельный Docker.
[^C4P4]: Там же, Chapter 1, PDF стр. 18–20, Fig. 1-3, объяснение компонентной диаграммы. Статус SECTION_READ (ранняя редакция PDF).
[^C4P5]: Brown S., *The C4 Model*, [оглавление издателя](https://www.oreilly.com/library/view/the-c4-model/9798341660113/), главы 5/6 и приложение *Diagram Review Checklist*. Статус PUBLISHER_TOC_ONLY; полного текста ещё нет, цитаты из глав не добавлять.
[^C4P6]: Официальная документация Structurizr: [DSL](https://docs.structurizr.com/dsl), [Dynamic](https://docs.structurizr.com/dsl/cookbook/dynamic-view/), [Deployment](https://docs.structurizr.com/dsl/cookbook/deployment-view/), просмотр 2026-12-06. Статус DOC_READ; это инструментальная методика, не стандарт и не доказательство deployment ALINA.

## 8. Обязательные схемы для каждой ступени AR-00–AR-14 (расширение плана)

Схемы входят в **результат соответствующей ступени**, а не являются необязательным оформлением. Файлы исходных моделей, их визуализации, версии, ID, связи с требованиями и тестами входят в комплект сдачи.

| Ступень | Обязательные схемы / нотация | Охват | Как проверяем |
|---|---|---|---|
| AR-00 | Карта заинтересованных сторон, AS-IS контекст, контекст источников и требований, начальная RTM | FULL, текущее состояние отдельно | Источник каждого требования, граница обследования |
| AR-01 | C4 L1, Use Case, Capability Map FULL/MVP/FUTURE, IDEF0 A-0/A0 | FULL + MVP overlay | Полнота акторов и ICOM, покрытие функций |
| AR-02 | Quality Attribute Scenario diagrams, контекст trust boundaries, матрица качественных атрибутов к компонентам | FULL + MVP | Стимул–среда–реакция–измеримая мера и test oracle |
| AR-03 | C4 L2, Component responsibility map, Control/Data Plane, DFD L0 | FULL + MVP | Соответствие функциям, угрозам и областям ответственности |
| AR-04 | C4 L3/L4, UML Component, Sequence, Activity/State Machine, схемы I/O каждого блока | FULL; подробно MVP | Нет входов/выходов без producer/consumer; контракт типов |
| AR-05 | Conceptual/Logical/Physical ER, Graph Schema, provenance/lineage, lifecycle/state | FULL; схема MVP отдельно | Версии, локаторы, политики, связи и каскад отзыва |
| AR-06 | IDEF0 A2.x, BPMN/UML Activity OCR pipeline, Sequence document ingestion, DFD обработки | FULL + MVP | Страница/область/таблица и обработка дефектов |
| AR-07 | IDEF0 A4.x, Graph traversal, query Sequence, retrieval state/decision DMN, data flow | FULL + MVP | Реальное использование рёбер графа, ACL, тестовые вопросы |
| AR-08 | C4 L3/L4 Agent, UML State, Sequence с tool calls, Memory lifecycle, BPMN HITL | FULL + MVP | Checkpoint, timeout, retry, bounds, approval |
| AR-09 | DFD с границами доверия, threat tree/STRIDE, ACL decision flow, deployment segmentation | FULL + MVP, ГИС — профиль | Запретный User B; fail closed; негативные испытания |
| AR-10 | UML Deployment FULL/MVP, network/data zones, GPU/model-serving topology, capacity flow | FULL + MVP | Реальные VRAM/CPU/RAM; отсутствие внешних API |
| AR-11 | CI/CD pipeline, runtime observability/trace flow, backup/recovery state, rollback Sequence | FULL + MVP | Reproducibility, SLO, integrity, incident path |
| AR-12 | Test coverage graph, E2E test Sequence, benchmark scenarios, economics dependency/data flow | MVP evidence; FULL qualification design | Оракулы, независимый TEST, фактические замеры |
| AR-13 | Architecture review map, dependency/RTM graph, ADR decision graph, model-validation status | FULL + MVP | Нет неподтверждённых APPROVED, критические findings |
| AR-14 | MVP implementation allocation, API contracts, integration Sequence, roadmap dependency graph | MVP + evolution to FULL | Девелопер способен реализовать функции по спецификациям |

**Контроль документации:** для каждого чертежа обязательны Model ID, имя исходного файла, версия/нотация, ссылка на REQ/CAP/ADR, статус валидации, ответственный и связанные TEST. Mermaid допустим для просмотра, но не выдаётся за формальную IDEF0/BPMN/UML-модель. Для формальных BPMN/DMN нужны XML-схемы и проверка исполнимой семантики. Метод C4: Simon Brown, https://c4model.com/; BPMN/DMN: OMG BPMN 2.0.2 и DMN с версией, соответствующей исходному XML; источники и ограничения описываются в [правилах цитирования](ALINA_CITATION_POLICY_v0.1.md).

## 9. Полное покрытие A1–A8 отдельными комплектами схем

Каждому A-блоку требуется: чёрный ящик ICOM, функциональная декомпозиция A*.x, поведение и исключения, диаграмма обмена, схема данных/графовых отношений, схема угроз и доступов, машинопроверяемый контракт, тесты. Разделение FULL vs MVP указывается в паспорте, но блок не исключается из полной архитектуры.

| Блок | Функциональные схемы | Обязательные структурные и поведенческие схемы | Контракты / тесты |
|---|---|---|---|
| A1 Приём/учёт | IDEF0 A1.1–A1.3 | BPMN admission, UML Sequence регистрации, DFD intake | SourcePassport, IntakeReceipt; rights/dedup/race/retry |
| A2 Мультимодальность | IDEF0 A2.1–A2.3 | Activity OCR/layout/table, Sequence parser, DFD untrusted content | StructuredDocument, ContentBlock, ExtractionDefect; scan/table |
| A3 Доказательная модель | IDEF0 A3.1–A3.4 | Activity extraction, ER/Graph claim/evidence, Sequence index handoff | ClaimCandidate, EvidenceLink, GraphDelta; locator/contradiction/ACL |
| A4 GraphRAG | IDEF0 A4.1–A4.4 | Query Sequence, Graph traversal, DFD retrieval, DMN routing | RetrievalResult, EvidenceContext; graph influence/ACL/recall |
| A5 Stateful-агент | IDEF0 A5.1–A5.4 | C4 L3/L4, UML State, agent-tool Sequence, memory lifecycle | AgentRun, ToolCall, DraftAnswer; checkpoints/denials |
| A6 Экспертная проверка | IDEF0 A6.1–A6.4 | BPMN approval, DMN decision, Sequence controlled release | ReviewDecision, ReleaseReceipt; citation/abstain |
| A7 Профили и исследования | IDEF0 A7.1–A7.4 | UML activity research, expert commission BPMN, hypothesis/experiment model | DomainProfile, ExpertMandate, MethodEvidence; FULL-only |
| A8 Контроль и эксплуатация | IDEF0 A8.1–A8.4 | ACL decision flow, DFD trust, Deployment, CI/CD & incident state | PolicyDecision, AuditEvent, QualityMetric; fail closed |

**Начальный обзор восьми блоков со входами и выходами:** [ALINA_BLOCK_DIAGRAMS_A1_A8_v0.1.md](ALINA_BLOCK_DIAGRAMS_A1_A8_v0.1.md). Это *исходные семантические схемы*, не готовые сертифицированные формальные диаграммы.

## 10. Контроль полноты при выпуске каждой ступени

Ступень AR-xx не получает статус REVIEWED/APPROVED без сверки: 1) схем с описанием; 2) всех входящих/исходящих стрелок с I/O контрак­тами; 3) версий данных и прав; 4) хотя бы одного негативного пути; 5) сносок по месту для нормативных и алгоритмических тезисов; 6) критериев испытаний и связей RTM; 7) невыполненных TBD, оформленных как открытые риски. Готовый рисунок без схемы данных, алгоритма и oracle — не комплект для реализации.


## Сквозное требование KB Producer — дополнение 07.12.2026

**ALINA как производитель знаний для агента** включена во все ступени AR-00–AR-14: Problem Statement → BRD → BPMN/DMN → SRS/RTM → IDEF0/C4/DFD → JSON Schema/API → source provenance → GraphRAG/Prompt Designer → access/review/release → qualification → handoff.

**Нормативная трассировка проекта (проектная версия, без изменения исходных BR):** BR-21-19, SYS-G19, процессы I03–I10, I11–I16 → предложенные детализации BR-KB-01–09 и SYS-KB-01–09 → C4 logical containers kb/agentdesign/iam/quality/retrieval → KB-T01–KB-T11. Подробный документ: [ALINA-KB-BA-SA-ARCH-001](ALINA_KB_BA_SA_ARCH_TRACE_v0.1.md); первичный документ бизнес/системного альбома — [ALINA-KB-TRACE-001](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/ALINA_KB_REQUIREMENTS_END_TO_END_v0.1.md).

На AR-04/05/07/08/09/12 обязательны отдельные ER/Graph, lifecycle State, Sequence create/publish/revoke и agent retrieval, DFD trust boundaries, C4 L3 block kb и agentdesign, тесты ACL, version/policy, prompt injection, графовых производных и независимого TEST. Без них архитектурный gate не закрывать.


## AR-00-SRC — ОБЯЗАТЕЛЬНЫЙ СКВОЗНОЙ ЭТАП: источники OTUS, литература, ГОСТ, ГИС/КИИ/ПДн (07.12.2026)

**Уточнение заказчика:** этап создания и проверки инженерной базы источников теперь выполняется **до утверждения любой архитектурной ступени**, параллельно с бизнес- и системным анализом. Не путать с KB самой ALINA для агентов: здесь создаётся **источниковая доказательная база архитектуры продукта**, содержащая требования OTUS, литературу и нормативно-правовые требования.

**Четыре первичных трека:**
1. [OTUS U01–U31](ALINA_OTUS_01_31_SOURCE_TRACE_v0.1.md) — входные лекции/ДЗ, карта архитектурных результатов, первичные ссылки и проверка точного содержания.
2. [Книги, алгоритмы и научные работы](ALINA_LITERATURE_ALGORITHM_TRACE_v0.1.md) + [библиографический реестр](ALINA_ARCHITECTURE_SOURCES_REGISTER_v0.1.md) — конкретные методы/альтернативы по месту, verified citations и ограничения.
3. [ГОСТ и стандарты инженерии ПО](ALINA_RU_GIS_KII_PDN_GOST_REQUIREMENTS_v0.1.md) — ТЗ, этапы, ПМИ, безопасная разработка, требования к процессам.
4. [НПА и меры для ГИС, КИИ, ПДн](ALINA_RU_GIS_KII_PDN_GOST_REQUIREMENTS_v0.1.md) — корректные редакции и даты действия, отдельная юридическая применимость по фактам системы и контексту оператора.

**Единый маршрут:** `source original/revision → verified excerpt & locator → applicability → REQ/NFR/SEC → BA/SRS/RTM → AR/C4/DFD/ER/ADR → code/data contract → TEST/PMI → EVIDENCE`.

**Source gate:** для каждого существенного решения 1) источники реально проверены; 2) определена область применимости и статус mandatory/recommended; 3) указаны архитектурные узлы/контракты; 4) есть негативные/положительные испытания; 5) статус решения подтверждён владельцем и экспертом. Если пункт недоступен, ставим SOURCE_REQUIRED и не присваиваем APPROVED.

**Важное нормативное изменение:** для текущего профиля ГИС использовать ФСТЭК № 117 от 11.04.2025, действующий с 01.03.2026, с разнесением изменений №137 от 08.05.2026 по датам 01.09.2026 и 01.03.2027. Исторический №17 не является общей действующей базой на 07.12.2026. Конкретный перечень мер согласуется по verified clauses и фактам применимости. Источник: [действующий приказ](https://base.garant.ru/483426442/), [изменения №137](https://base.garant.ru/414739103/). Проекты поправок к другим приказам отделять от действующих норм.

**Результат текущей итерации:** реестры источников и первичная карта трассировки созданы, не являются полным извлечением всех лекций, ГОСТ и норм. До завершения первичной проверки статусы AR-01/AR-03 остаются DRAFT; следующим процессом является **SOURCE→REQ matrix extraction**, а не утверждение C4 как готового архитектурного baseline.



## AR-FTH-PRODUCTION-PLAN — Инженерные тома, программные блоки и экономика роста (07.12.2026)

**Следующий приоритет в AR-00–14:** не только «нарисовать C4», а выпустить полный комплект для опытного архитектора: [мастер-план FATHER](FATHER_ALINA_ENGINEERING_MASTER_PLAN_v0.1.md) → [22 программных блока и интерфейсные обязанности](ALINA_PROGRAM_BLOCKS_AND_BUILD_PLAN_v0.1.md) → [расчёт нагрузки/масштабирования/размещения/TCO](ALINA_CAPACITY_ECONOMICS_v0.1.md) → [калькулятор assumptions-only](../../tools/architecture/capacity_model.py) и [4 сценария](models/capacity_scenarios_v0.1.json) → реальные benchmark/ПМИ/evidence.

Каждый AR-этап должен иметь: входные проверенные источники; архитектуру FULL+MVP; source-backed алгоритмы; параметры sizing/placement в выбранном окружении; вариант масштабирования; CAPEX/OPEX с экономикой принятого результата; критерии испытаний и риски. Для экономической и ресурсной части числа без замеров — явно ASSUMPTIONS, не BOM или коммерческое предложение. При изменении класса объекта ГИС/КИИ/ПДн — отдельная проверка применимости, нормативных мер и угроз.

**Новая контрольная точка G-CAP:** подать измеренный профиль (реальный GPU/модель/квантизация, OCR pdf mix, graph traversal p95, user peak), заполнить стоимость оборудования/электроэнергии/людей, сравнить DEP-0…DEP-4 по cost/qualified answer, отказам и безопасности. До неё сведения о 10k RPS — только учебный WL-API сценарий, не LLM runtime SLO. `AR-13 APPROVED` и `AR-14 READY` запрещены до traceable gates.


## FTH-DOC-HIST-001 — История аргументированного выбора обязательна на AR-00–AR-14 (07.12.2026)

Для ВСЕХ архитектурных и реализационных материалов применять [FATHER-ARCH-DESIGN-HISTORY-001](FATHER_ARCHITECTURE_HISTORY_AND_EVIDENCE_STANDARD_v0.1.md) и [FATHER-ADR-CALC-001, пример OTUS](FATHER_ARCHITECT_DECISION_CALC_EXAMPLE_v0.1.md). Документ должен вести читателя через постановку/историю, источники и дословные короткие проверенные цитаты, альтернативы, аргументацию автора, вывод формул с размерностями, вычислительную подстановку, размещение/рост, экономические последствия, тесты и независимый review.

**Обязательное изменение gate:** ARCH/ADR/CMP без локального HISTORY, source claims, CALC-ID (либо аргументированного N/A), comparison of alternatives, security, placement, TCO и qualification не может быть APPROVED. Исторические документы получают `HISTORY_MISSING/REVIEW_REQUIRED` до заполнения. Не выдавать наличие нового правила за автоматическое ретроспективное исправление всех материалов.


### Конкретная поставка FATHER Architect Dossiers 07.12.2026

Подготовлены четыре отдельных архитектурных решения: [IAM](FATHER_CMP02_IAM_POLICY_ARCHITECT_DECISION_v0.1.md), [KB Lifecycle](FATHER_CMP14_KB_LIFECYCLE_ARCHITECT_DECISION_v0.1.md), [GraphRAG](FATHER_CMP08_09_GRAPHRAG_ARCHITECT_DECISION_v0.1.md), [Prompt/RAG Designer](FATHER_CMP11_12_PROMPT_RAG_DESIGNER_ARCHITECT_DECISION_v0.1.md), плюс [детальные задания для всех 22 CMP](FATHER_ALL_22_COMPONENTS_DETAILED_EXECUTION_v0.1.md). Они включают историю, варианты, алгоритм, CALC-ID, безопасность, размещение, экономику и сценарии испытаний. **Это аргументированные проектные предложения, не проверенные реализованные блоки**. Продолжение по всем CMP привязано к обязательной матрице DOC-HIST, источник/пункт→REQ→CMP→CALC→TEST. 
