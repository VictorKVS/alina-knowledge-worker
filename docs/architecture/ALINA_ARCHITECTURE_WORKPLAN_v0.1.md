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
7. Без первичных лекций OTUS U21–U30 не придумывать их темы. Уроки U01–U20 трассируются к нашей авторской сводной матрице 04.11.2026; сверка оригиналов остаётся обязательной.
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
- [ ] Validated lesson coverage 01–20 and open U21–U30 evidence register.
- [ ] Approval: owner, architect, independent reviewer/IB where relevant; no false APPROVED.

## 7. First practical deliverable
Start with **AR-00 / AR-01**: `SYSTEM_CHARTER.md` + `CAPABILITY_MAP.md` + **C4 Level 1 FULL** and its **MVP overlay**. Existing PR #8 is input, not automatically accepted; link exact docs and review open contradictions. Only then C4 L2 and ADR-001.

**Approval gate:** This plan is a proposal, not owner-signed architecture or certification evidence.
