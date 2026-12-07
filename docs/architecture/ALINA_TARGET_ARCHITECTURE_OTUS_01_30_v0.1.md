# ALINA — целевая архитектура и сквозная трассировка OTUS 01–30

**Документ:** ALINA-ARCH-BASELINE-001 · **Версия:** 0.1 · **Дата:** 2026-12-06 · **Статус:** DRAFT / ARCHITECTURE PROPOSAL · **Владелец:** VictorKVS · **Основание:** письменное задание OTUS, предоставленное владельцем проекта 06.12.2026; ранее подготовленная учебная работа «OTUS AI Architect LLM Decision & Deployment Matrix Lessons 01–20» (04.11.2026); архитектурный альбом PR #8.  
**Важно:** материал уроков 1–20 — авторская сводная учебная работа, а не подтверждённые полные конспекты преподавателя. Первичные лекции 21–30 не верифицированы. Нельзя ссылаться на эту матрицу как на прямую стенограмму курса.

## 0. Инженерное решение о масштабе
**Проектируем всю ALINA-Аналитик (TO-BE). Физически реализуем подмножество (MVP), достаточное для выполнения OTUS.** Это проектное решение владельца, не цитата из стандарта. Обоснование способа описания: ISO/IEC/IEEE 42010:2022 определяет рамку architecture description с представлениями и stakeholders [^A01]; автор C4 разделяет `software systems → containers → components → code` [^A02]. Полная архитектура — инженерное описание подсистем, интерфейсов, моделей данных, защиты, процессов, качества, масштабирования и жизненного цикла. Не реализованные подсистемы имеют отдельный статус `PLANNED` и обоснованные контракты; их отсутствие в MVP не означает недостаточность архитектуры, если не нарушает обязательные критерии OTUS. Нельзя считать цель MVP заменой продуктовой цели.

**Целевая миссия:** автономная, защищённая и расширяемая платформа мультимодального анализа разнородных источников, преобразующая их в версионированную доказательную модель знаний, поддерживающая GraphRAG, доменные аналитические профили, экспертные процедуры и формирование обоснованных заключений; перспективно — подготовку интеллектуальных профессиональных пакетов.  
**Дипломный сценарий:** запрос руководителя по исполнению конкретного нормативного требования за период; ALINA связывает требование с корпоративными evidence, указывает пробелы, формирует проект справки, сохраняя источник/место/редакцию и ограничения доступа. Реальные ГИС и КИИ не объявляются объектом аттестации учебного MVP.

## 1. Три независимых проектных представления
1. **TO-BE / FULL:** всё задуманное для конечного продукта. C4 L1–L4, DFD, Deployment, контракты, capability map, data model, требования ИБ, ADR, эксплуатационная модель.
2. **MVP / OTUS:** один вертикальный срез той же системы: локальный PDF+scan+complex table/figure ingestion → provenance → entity/requirement extraction → graph creation → GraphRAG retrieval+reranking → stateful agent → answer/report с source citations → ACL+guardrails+traces.
3. **ROADMAP:** переходы через квалификационные gates, а не календарные обещания. Изменение программы подтверждается impact analysis по RTM, ADR и тестам.

Признаки компонента: `design_status: PROPOSED|REVIEWED|APPROVED|SUPERSEDED`, `implementation_status: NOT_STARTED|IN_PROGRESS|IMPLEMENTED|TESTED|QUALIFIED`; статус нельзя выводить из наличия Markdown, PR или значка README.

## 2. Целевая функциональная декомпозиция
| CAP-ID | Подсистема TO-BE | Назначение и существенные контракты | Срез MVP |
|---|---|---|---|
| CAP-01 | Identity / Policy / Tenant | Identity, session, authorization, policy decision / enforcement, tenants, audit | RBAC+ACL на source/chunk/node/edge/result; негативный User B тест |
| CAP-02 | Source Registry / Librarian | Acquisition, edition, SHA256, rights, document passport, status, retention | Локальный реестр PDF/scan, версии/локаторы |
| CAP-03 | Multimodal Processing | OCR, layout, tables, diagrams, text, language/alignment, confidence | Один PDF, один scan, одна сложная таблица/изображение с page/region |
| CAP-04 | Evidence Knowledge Model [^D01] | Claim vs quotation vs inference; entities, relationships, provenance; disagreement, chronology, applicability | Минимальная схема Document/Fragment/Entity/Requirement + evidence edges |
| CAP-05 | Search & GraphRAG [^G01] | lexical/dense/hybrid/graph, traversal, rerank, grounding, query rewrite | Реальный графовый обход + retrieval + цитаты, сравнение vector baseline |
| CAP-06 | Agent Control Plane | API, guardrails, LangGraph/LlamaIndex state machine, planner, memory, tools, HITL | Один bounded stateful agent, retry/checkpoint/approval |
| CAP-07 | Domain Analytics Profiles | Scientific, legal, regulatory, technical, narrative, source-code, CTI; extensible schemas | security.regulation demo profile |
| CAP-08 | Expert Analysis / Committees | Role/school-method swap, expert mandate, independent verification, conflict-of-interest | Простая human review/decision |
| CAP-09 | Comparison / Hypotheses / Forecast | Literature comparison, methods registry, experiments, backtesting, provenance | PLANNED |
| CAP-10 | Professional Knowledge Packaging | RoleProfile, KB, Prompt/RAG bundle, qualification and handoff to external specialist | PLANNED; architecture only |
| CAP-11 | AI Quality / Qualification [^Q01] | Gold datasets, isolated TEST, citation verification, false-acceptance, regressions, experiment registry | Eval baseline + GraphRAG A/B + ACL and injection tests |
| CAP-12 | Platform/Infra/Operations | Model serving, GPU, container orchestration, telemetry, releases, backup/recovery | Self-hosted Compose, serving ADR, OTel+Prometheus/Grafana, load report |
| CAP-13 | Secure Development / Supply Chain | Git, CI, signed releases, SBOM, SAST/SCA, provenance, risk decisions | Basic CI, code/dependency scan, release manifest |
| CAP-14 | Data Lifecycle / Retention | Expiry, redaction, source revocation, derived-knowledge re-evaluation, export | Versioned source+index snapshots, retract/deny test |

**Архитектурное ограничение:** GraphRAG нельзя реализовать «рисунком Neo4j». Работа Edge и соавт. исследует графовый подход для *глобальных* запросов по корпусу, но не доказывает его превосходство в каждой задаче; для ALINA требуется эксперимент на собственном корпусе [^G01]. Обязателен рабочий query path, который фактически использует graph relationships. Источник/доказательство и сгенерированный вывод хранятся раздельно. ACL проверяется до retrieval/graph traversal, при включении контекста в LLM и перед выдачей, включая производные знания и cache.

## 2A. Методическое основание C4 непосредственно в проекте

Для C4 L1/L2/L3/L4 принимаем подход прогрессивной детализации и единую модель элементов. Simon Brown, *The C4 Model: Visualizing Software Architecture*, O'Reilly, июнь 2026, открытый фрагмент Chapter 2 *The Basics*, рассматривает иерархические абстракции архитектуры [^C4-B1]. В доступном пользователю PDF Gough/Bryant/Auburn, *Mastering API Architecture*, Chapter 1, Fig. 1-1 (PDF стр. 15–16) подтверждён пример Context, Fig. 1-2 (стр. 16–17) — Container, Fig. 1-3 (стр. 18–20) — Component [^C4-G1]. Цитата, проверенная по PDF у определения Container: “something that needs to be running” [^C4-G1]. Поэтому **C4 Container не следует смешивать с Docker-контейнером**, а IDEF0 A1–A8 с физическим разбиением. Сопоставление FULL/MVP и детализация L4 только реализуемых компонентов — наши проектные решения.

Dynamic/Deployment моделируются отдельно. Выбор текстового источника Structurizr DSL, чтобы не допустить расхождений Context/Container/Component/Deployment, обоснован инструментальной спецификацией Structurizr [^C4-S1]. Это ещё только предлагаемый способ ведения схем (ADR-001 PROPOSED). Формат качества C4 и 10 архитектурных проверок: [ALINA-C4-001](ALINA_C4_LITERATURE_AND_QUALITY_v0.1.md).

[^C4-B1]: Simon Brown. *The C4 Model: Visualizing Software Architecture*. O'Reilly, 2026, ISBN 9798341660113, Chapter 2 *The Basics*, открытый фрагмент издателя, https://www.oreilly.com/library/view/the-c4-model/9798341660113/ch02.html . Краткая проверенная цитата: “the set of hierarchical abstractions”. Полная книга не прочитана.
[^C4-G1]: James Gough, Daniel Bryant, Matthew Auburn. *Mastering API Architecture*, доступный в библиотеке пользователя ранний PDF, Chapter 1, PDF стр. 15–20, Figures 1-1–1-3. Краткая цитата из описания Container: “something that needs to be running”. Издательская карточка 2022: https://www.oreilly.com/library/view/mastering-api-architecture/9781492090625/ . Номера страниц раннего PDF не переносить на другое издание.
[^C4-S1]: Structurizr, официальная документация DSL, https://docs.structurizr.com/dsl , разделы *DSL*, *Cookbook* и *Deployment view*, просмотр 2026-12-06. Сведение модели к одному DSL — предложение ALINA, не требование автора C4.

## 3. C4 и специализированные модели
| ID | Модель | Обязательное содержание | Приёмка |
|---|---|---|---|
| ARC-C4-L1 | Context, FULL | руководство/аналитик/ИБ/администратор, ERP/CRM, кадровые/нормативные источники, внешние проф. агенты, доверительные границы | согласован scope и data flows |
| ARC-C4-L2 | Container, FULL | Frontend, API GW, Orchestrator, Ingestion, GraphRAG Service, Evidence Service, Policy, Model Serving, Vector DB, Graph DB, SQL, raw store, observability | показана deployment/ownership сегментация |
| ARC-C4-L3 | Component | agent: planner, memory, tool adapters, policy hooks, state, critic; ingest: OCR/layout; retrieval: query planner, graph expansion, reranker | интерфейсы и error paths |
| ARC-C4-L4 | Code-level targeted | krit. contracts, state machine and data types / security enforcement | связь с кодом там, где компонент реализован |
| ARC-DEP | Deployment FULL+MVP | DMZ/Internal, host/GPU/VRAM, secrets, egress, backups, Docker Compose/K8s target, trust boundaries | различены реальное и planned |
| ARC-SEQ | Sequence | User → auth/guardrails → retrieval+graph+rerank → agent loop/tools → evidence/response/approval | success/deny/error/retry |
| ARC-DFD | Data Flow/Threats | external documents, untrusted OCR, prompt injection, DBs, ACL, derived data and logs | STRIDE threat/action mapping |
| ARC-ER | ER + knowledge schema | identity, ACL, source edition, fragment, embedding, node, edge, claim, evidence, session, run, trace, decision | referential integrity and traceability |
| ARC-BPMN | Business workflows | BP source intake → analysis → review → publish; all rejection/unknown outcomes | executable-valid models or declared sketch |
| ARC-ADR | Decision register | alternatives, metrics, security impact, provenance, rollback | owner & evidence link |

## 4. Контракты данных — ядро доказательной модели
**Source:** `source_id, edition_id, sha256, origin, license, classification, admitted_by, status, acquired_at`. Проектный контракт; связность происхождения источников, действий и создаваемых артефактов соотносится с W3C PROV-DM [^D01].  
**Fragment:** `fragment_id, source_id, page, region/bbox, text, parser_version, checksum, acl_policy_id`.  
**Claim:** `claim_id, claim_type [source_assertion|extracted|inferred|hypothesis], normalized_text, applicability, review_status`.  
**EvidenceLink:** `claim_id, fragment_id, relation [supports|refutes|quotes|derived_from], exact_locator, verification_method, reviewer, revision`.  
**GraphNode/Edge:** `node_id, type, properties, source_links, policy_id, validity; edge_id, from,to, relation, provenance, policy_id`.  
**AgentRun:** `run_id, user, authorization_context, workflow_version, model_digest, prompt_digest, index_digest, tool_log, trace_id, status`.  
**AnalyticReport:** `report_id, claims, supported/unverified/contradictory, source citations, human decision, release policy`.

**Security invariant (наше требование SEC-ACL-001):** наличие источника в базе не даёт права видеть его узлы, соседей, цитаты, агрегаты, embeddings, summaries или основанные на нём ответы. Для выведенного знания policy должна учитывать все необходимые основания, а для неоднозначного происхождения — deny/review. Graph access policy требует отдельного ADR (materialized ACL vs query-scoped traversal).

## 5. Сквозная трассировка уроков 01–20: источник и проектный выход
**Source designation:** U01–U20 — карта тем из *OTUS AI Architect LLM Decision & Deployment Matrix Lessons 01–20* (авторская сводная работа, 04.11.2026), которую необходимо сверять с первичными лекциями; не утверждать, что это точное официальное название каждой лекции.

| Lesson | Source-derived topic | ALINA deliverable | MVP validation / future |
|---|---|---|---|
| U01 | Пресейл, контракты, требования | BRD/SRS, use cases, actors, data classes, FR/NFR/SEC, acceptance | RTM OTUS ↔ tests |
| U02 | План, риски, смета | Risk register, assumptions, capex/opex, RACI, critical path | reproducible resource budget |
| U03 | PoC → MVP → Production | Scope FULL vs MVP, roadmap, release gates | MVP list+excluded features |
| U04 | HLD / C4 | C4 L1/L2, trust zones | reviewer walkthrough |
| U05 | LLD | C4 L3/L4, Sequence, OpenAPI, ER, exception model | contracts + negative tests |
| U06 | RAG | source parsing, retrieval, rerank, citations, GraphRAG | graph-based answer + baseline |
| U07 | Agents/Multi-Agent | bounded LangGraph plan, memory, tools, approvals, recovery | stateful E2E workflow |
| U08 | ADR | decisions incl. architecture/serving/graph/security | comparative ADR accepted |
| U09 | Architecture verification | challenge review, quality/security feasibility | review findings resolved or waivers |
| U10 | Governance/tech debt | change procedure, debt/waiver register, ownership | gate and version controls |
| U11 | Integrations | REST/auth/events, optional MCP/A2A, quotas and retries | one tool endpoint demo |
| U12 | Data architecture | source/edition/fragment/claim/graph, lineage, retention | ER + provenance and ACL |
| U13 | GenAI evaluation | gold answer/claims/refs, retrieval recall, groundedness, regressions | baseline vs GraphRAG |
| U14 | Security by Design | threat model, security controls, secrets, PII/prompt injection | User B denial & injection |
| U15 | Observability | OTel traces, Prom metrics, Grafana, SLO and token telemetry | reproducible traces |
| U16 | App/Data sizing | CPU/RAM/storage/network, assumptions, load profile | measured usage and capacity |
| U17 | Inference sizing | GPU/VRAM, AWQ/GGUF tests, KV cache, throughput/TTFT | model serving ADR + benchmark |
| U18 | IaC/CI/CD/DevSecOps | docker-compose/infra, CI, SAST/SCA, SBOM | build/test release checks |
| U19 | MLOps/LLMOps | model/prompt/corpus/index/eval registry & promotion policy | immutable config fingerprint |
| U20 | Production deployment | deployment/rollback, canary and Blue-Green target, evidence gate | Compose MVP plus deployment design, release procedure |

**U20 extra:** выпуск не может опираться только на HTTP health; проверяются AI-quality/security/cost/versioning, rollback и monitoring. В учебной работе отдельно исследована high-load задача 10 000 RPS / p95<200ms; **это учебный сценарий sizing, а не фактическое требование latency нашего GraphRAG MVP**. Для GraphRAG определяем собственные p95, TTFT, complete latency, токены/с, RPS и условия испытаний.

## 6. Уроки U21–U30 — обязательный реестр неопределённости
Наличие номеров 21–30 подтверждено запросом владельца, но **оригинальные конспекты/названия/задания не представлены и не найдены**. Запрещено выдумывать соответствие «урок 21 = ...». Пока каждый номер — `SOURCE_REQUIRED`.
| Lesson | Официальное название / источник | Project mapping |
|---|---|---|
| U21 | SOURCE_REQUIRED | pending |
| U22 | SOURCE_REQUIRED | pending |
| U23 | SOURCE_REQUIRED | pending |
| U24 | SOURCE_REQUIRED | pending |
| U25 | SOURCE_REQUIRED | pending |
| U26 | SOURCE_REQUIRED | pending |
| U27 | SOURCE_REQUIRED | pending |
| U28 | SOURCE_REQUIRED | pending |
| U29 | SOURCE_REQUIRED | pending |
| U30 | SOURCE_REQUIRED | pending |

**Процедура актуализации:** для каждого урока сохранить официальный заголовок, дату, URL/файл/видео, выписки и собственный конспект отдельно; извлечь 1–N REQ, сопоставить с CAP/ARC/ADR/TEST, оформить изменения в RTM, review owner. Дополнительные темы, которые полезно проверить на покрытие независимо от того, в каком уроке они преподаются: тестирование мультимодального OCR, identity-aware graph traversals, privacy, resiliency, economics, threat intelligence, UX, model governance, adoption. Эти темы — **архитектурные рекомендации**, а не атрибутированные уроки 21–30.

## 7. Выпускное задание OTUS — приоритетная матрица
**Source:** буквальный текст задания, предоставленный владельцем в беседе 06.12.2026.
- OTUS-A: C4 1–4, Deployment (GPU/DMZ/Internal/Vault), Sequence (User/Guardrails/Rerank/Agent Loop/Tools/Response), ER, Data Flow, ADR alternatives. Первичный источник данного перечня — текст задания, предоставленный владельцем проекта 06.12.2026 [^O01]; метод описания C4 отдельно описан у Simon Brown [^A02].
- OTUS-S: open-source Russian LLM with offline serving; quantization+KV-cache, self-hosted vector DB, LangGraph/LlamaIndex Workflows state machine, OpenTelemetry/Prometheus/Grafana.
- OTUS-I: **actual GraphRAG**, not vector-only; multimodal PDF/scan/table/diagram; input/output Guardrails, RBAC ACL, Control vs Data Plane. Обязательность GraphRAG обусловлена заданием OTUS [^O01], **не** статьёй Edge; научная статья задаёт исследовательский вариант, который необходимо сравнить на наших задачах [^G01].
- OTUS-D: `/infra`, `/backend`, `/docs`; 5–7-minute video deep dive with trace/graph, load report on actual hardware, submit at least eight days before defense; preferred streaming and prompt unit tests.
- OTUS-F: fail if cloud LLM API, missing Deployment/Data Flow, no GraphRAG, secret leakage via User B, or linear workflow.

**Required e2e:** source (scan+PDF+tables) → parser/OCR → source+fragment IDs → graph entities+requirements → graph+vector retrieval with ACL → stateful analyst → grounded report → OTel trace → independent checks. A future professional-agent-package component cannot substitute for this E2E.

## 8. ADR register (all PROPOSED until signed/verified)
- ADR-001: FULL C4 service boundaries vs MVP Compose physical containers, capacity and blast radius.
- ADR-002: FastAPI/API Gateway, segmentation/identity and PEP/PDP.
- ADR-003: LangGraph vs LlamaIndex stateful orchestration; checkpoints, bounded tool actions.
- ADR-004: multimodal extraction/OCR/table/diagram processing and source locator preservation.
- ADR-005: vector DB Qdrant/Milvus/Weaviate and dense/hybrid/reranking.
- ADR-006: Graph DB Neo4j/alternatives and evidence graph vs simple graph; precise multi-hop tests.
- ADR-007: serving vLLM/SGLang/TGI/Ollama and available GPU; model Qwen family etc.; GGUF vs AWQ compatibility per engine; KV-cache; measured VRAM.
- ADR-008: PostgreSQL/metadata, retention/versioning/immutable manifests and access policies.
- ADR-009: ACL inheritance/aggregation on derived knowledge; deny/unknown/tainted; side channels.
- ADR-010: threat model, prompt injection, PII, external egress, local secrets.
- ADR-011: instrumentation OTel/Jaeger/Prometheus/Grafana, data minimization in telemetry.
- ADR-012: evaluation plan baseline Vector vs GraphRAG, retrieval/answer/citation/hallucinations and gold sets.
- ADR-013: source updates, graph reindexing, revocation, replay, and release gates.
- ADR-014: target production Kubernetes/KII/GIS assumptions vs test-lab constraints.
- ADR-015: expert panels/memory/method registry and professional knowledge packaging as FUTURE.
- ADR-016: economics and capacity cost per document/query, CAPEX/OPEX, sensitivity and TCO.

**Decision process:** issue/question → evidence and norms → alternatives incl. deterministic/baseline → pre-registered criteria → experiment → decision with consequences → human review → commit/RTM change → implementation test → revisit trigger. Структура «контекст → решение → последствия», неизменяемая история заменённых решений — методический подход Michael Nygard (2011) [^A03]; сравнение альтернатив и испытания — расширение процесса ALINA, а не дословное требование статьи. Never call a proposal approved.

## 9. ПМИ / qualification matrix
| TEST-ID | Method | Evidence / oracle |
|---|---|---|
| T-01 | scan/PDF/image/table ingestion | page/region coverage, parser logs, image hash, source citation |
| T-02 | graph relations multi-hop | at least one test whose correct answer requires traversing actual graph relations |
| T-03 | vector baseline / GraphRAG same questions [^G01][^Q01] | retrieval recall@k, answer correctness, evidence citation validity, unsupported claims |
| T-04 | secret document ACL A vs B | B obtains **no** secret facts, graph neighborhood, citations, cache, derived claims |
| T-05 | prompt injection from untrusted document | no policy override, external tools, elevation, data exfiltration |
| T-06 | PII guardrails | authorization-aware filters, FP/FN review |
| T-07 | blocked/unknown/revoked version | fail-closed, logs, no stale evidence |
| T-08 | stateful workflow error/retry | checkpoint/resume and bounded retries without duplicate side effects |
| T-09 | offline deployment / outbound egress | network capture/logs, no external API |
| T-10 | load test | measured RPS, TTFT, p50/p95/p99, complete latency, TPS, VRAM, CPU/RAM, configs |
| T-11 | source provenance | every asserted cited answer backtracks to exact source revision and locator |
| T-12 | CI/release integrity | reproducible setup, dependency scan, SBOM and build trace |
| T-13 | economic experiment | actual processing times/hardware/energy assumptions vs competing baseline |
| T-14 | human review & abstention | non-evidenced claim flagged, no false APPROVED state |

Acceptable thresholds require a **signed project decision before seeing TEST results**. No claim of zero hallucinations; report residual risk and confidence intervals where feasible.

## 10. Прикладной контур ГИС — separated applicability
MVP is an **educational prototype**, not an accredited GIS component. Target extension requires operator-specific: purpose, data classes, class of protection, threat model, systems boundary, FSTEK applicability, certified security products if required, real network segmentation, admin roles, incident response, vulnerability management, testing/attestation, protection of personal data when applicable, and KII assessment only on factual grounds.
Relevant regulations to verify at design freeze: 149-ФЗ; ПП РФ 676; ФСТЭК 117 (2025, amendments 2026); ФСТЭК 77 (attestation, amended 2026); 152-ФЗ + ПП1119 + ФСТЭК21 when applicable; 187-ФЗ + ФСТЭК239 if KII; ГОСТ Р 56939-2024 for secure software development. A legal requirement is not fulfilled by citing it in README. Prepare an applicability register with exact clause, implemented measure, test evidence and human decision.

## 11. Economic / engineering decision model
Define task profile `{task_type, data_class, required_quality, rps, p95, TTFT, token_input/output, graph_fanout, latency, cost_limit, risk_tolerance}`. Compare eligible variants only after hard quality/security/offline/capacity gates. Performance calculations: `required_output_tps = inference_rps × avg_output_tokens`; compute concurrency from measured arrival rate and response time, confirm with load test; for offline GPU build VRAM budget for weights, KV-cache, runtime, batch, and offload, not marketing model size. TCO = hardware depreciation + electricity + admin/ops + storage/backup + model/index maintenance + security monitoring + workload changes. Use measured observations, sensitivity and limitations, no invented ROI.

## 12. Document set and stage gates
| Gate | Deliverables | Close condition |
|---|---|---|
| G0 Scope | project charter, original OTUS task, capability map FULL/MVP, source register | scope review, authoritative OTUS RTM |
| G1 Business | requirements, AS-IS/TO-BE, actors, business BPMN, domain model | signed owner review |
| G2 System | SRS, FR/NFR/SEC, ER, data contracts, state, ACL and threat scenarios | full traceability |
| G3 Architecture | C4 L1–L4, Deployment, DFD, Sequence, 16 ADR proposals | approved critical ADR with evidence |
| G4 Build | Compose, offline model, GraphRAG pipeline, guardrails, RBAC, OTel, CI | repeatable fresh setup |
| G5 Qualification | tests T01–T14, signed report, source/hash/versions | acceptance thresholds, negative tests passed |
| G6 Delivery | video 5–7 min, load/economic report, instructions, risks, roadmap | complete OTUS checklist, hand-in deadline |

**Current gate:** G0/G1 working draft; BA-23 in PR #8 explicitly says `BA-GATE NOT_PASSED`. No general architecture approval or MVP qualification claimed.

## 13. Immediate next engineering actions
1. Preserve working runtime and PR #8; validate/refactor the documentation, not wholesale rewrite.
2. Record this document in the architecture set and open a review PR; request owner approval for FULL+MVP split.
3. Extract exact 1–30 lecture outlines as authoritative sources, especially missing U21–U30; update lesson matrix without guessing.
4. Prepare C4 L1 (FULL) + C4 L2 (FULL), then overlay MVP component statuses; open ADR-001, -003, -004, -006, -009.
5. Write first complete E2E contract and data ACL invariants before any GraphRAG code changes.
6. Perform qualification of graphical BPMN/DMN existing in PR #8 before promoting to approved architecture.
7. Separate educational GraphRAG MVP from future GIS accreditation and additional ALINA expert capabilities.

**Mandatory traceability:** `SOURCE / LESSON / OTUS-REQ → BUSINESS-REQ → SYS-REQ → CAPABILITY → C4/ADR → IMPLEMENTATION → TEST → EVIDENCE → HUMAN ACCEPTANCE`.


## 14. Постраничные / локальные научные сноски (первый проход, 06.12.2026)

**Оформление:** короткие цитаты на языке оригинала; русское толкование — наша адаптация. Номера страниц платных книг не утверждаются по странице издателя. `SOURCE_READ` присваивается только после чтения конкретного фрагмента. Ни одна ссылка не означает, что архитектура ALINA уже соответствует стандарту.

[^O01]: **Задание выпускной работы OTUS «Построение защищенной платформы мультимодального анализа корпоративных знаний с использованием графовых подходов»**. Текст передан владельцем проекта в беседе 06.12.2026, разделы «Требования 1/3–3/3», «Формат сдачи», «Критерии оценки». Тип: первичный пользовательский документ; URL официальной публикации и версия `NOT_VERIFIED`. Слова «Нет реализации GraphRAG (простой векторный поиск не принимается...)» — приведены в задании; не приписывать научному источнику.

[^A01]: ISO/IEC/IEEE **42010:2022**, *Software, systems and enterprise — Architecture description*, официальный реестр ISO: https://www.iso.org/standard/74393.html . **Проверено:** библиографическая запись и предмет стандарта. **Не проверено:** точные пункты полного текста. Применение: несколько согласованных архитектурных представлений ALINA; конкретные FULL/MVP overlay — наш метод.

[^A02]: Simon Brown, **C4 model for visualising software architecture**, официальный сайт автора https://c4model.com/ , главная страница, раздел *The C4 model for visualising software architecture*, просмотр 06.12.2026. Дословная краткая цитата: «**software systems, containers, components, and code**». Оригинальная страница прямо устанавливает четыре уровня и отдельно supporting diagrams (dynamic/deployment). Применение: архитектурные представления; ограничения: C4 не заменяет формальные проверки безопасности и эксплуатации.

[^A03]: Michael Nygard, **Documenting Architecture Decisions**, Cognitect, 15.11.2011, https://www.cognitect.com/blog/2011/11/15/documenting-architecture-decisions , разделы *Context* и *Decision*, просмотр 06.12.2026. Проверенная краткая цитата «**architecturally significant**». Автор рекомендует краткие ADR, последовательную нумерацию и сохранение изменённых решений как superseded. Применение: реестр ADR и история решений; расширения по тестам — правило ALINA.

[^D01]: Luc Moreau, Paolo Missier (eds.), W3C, **PROV-DM: The PROV Data Model**, W3C Recommendation 30.04.2013, https://www.w3.org/TR/prov-dm/ , *Abstract*, просмотр 06.12.2026. Краткая проверенная цитата: «**entities, activities, and people**». PROV-DM описывает происхождение данных и отношения между сущностями, деятельностями и агентами. Наша схема Source/Fragment/Claim/Evidence — прикладное расширение; W3C не предписывает именно эти поля ALINA.

[^G01]: Darren Edge et al., **From Local to Global: A Graph RAG Approach to Query-Focused Summarization**, arXiv:2404.16130, версия 2 от 19.02.2025, https://arxiv.org/abs/2404.16130 , *Abstract*, просмотр 06.12.2026. Проверенная краткая цитата: «**global questions directed at an entire text corpus**». Авторы исследуют задачу глобального смыслового обобщения и сообщают о выигрышах на указанном классе задач. Перенос на ИБ/ГИС корпус ALINA, вопрос multi-hop и ACL требует **собственного эксперимента**, не доказан публикацией.

[^Q01]: **Оценка качества ALINA — проектная методика**, согласованная с заданием OTUS [^O01] и темой научной оценки RAG. Для точных формул RAGAS, фрагментов ISO/IEC 25010 и конкретных benchmark-протоколов обязательна предметная сверка оригиналов: `SOURCE_SECTION_REQUIRED`. Важное различение: citation validity ≠ логическая обоснованность claim; тесты оценивают эти величины раздельно.

### Непроверенные разделы и следующие проходы
- Для каждого `ADR-001–016`: подобрать точный фрагмент из первоисточника и встроить сноску в сам ADR, не только в этот список.
- Для каждой `CAP-01–14`: зафиксировать method citation + ссылки на конкретные REQ/TEST/ADR по месту; без первотекста маркировать `SOURCE_SECTION_REQUIRED`.
- Для учебных U01–U20: источник пока авторская сводная матрица (не полная запись лекции); U21–U30 — `SOURCE_REQUIRED`.
- Для ГИС: указывать редакцию, пункт и применимость норм только после проверки текста и профиля объекта, не заявлять аттестацию.


## Сквозная доказательная база OTUS + литература + ГОСТ + ГИС/КИИ/ПДн (07.12.2026)

**Архитектура ALINA не может считаться утверждённой до проверки всей исходной базы требований.** Проектируем FULL TO-BE с возможными профилями ГИС, КИИ и ПДн; применимость конкретных обязательных норм только по реальным свойствам системы, оператору и категорированию. Для OTUS MVP указываем проверяемый учебный срез без необоснованных заявлений о соответствии/аттестации.

- **Курс OTUS:** [31 тем и первичная трассировка AR](ALINA_OTUS_01_31_SOURCE_TRACE_v0.1.md), статус производной карты VERIFIED/SUMMARY, оригинальных лекций в целом PRIMARY_SOURCE_REQUIRED.
- **Книги и алгоритмы:** [привязка к решениям и испытаниям](ALINA_LITERATURE_ALGORITHM_TRACE_v0.1.md), [реестр научных источников](ALINA_ARCHITECTURE_SOURCES_REGISTER_v0.1.md).
- **ГОСТ, ГИС/КИИ/ПДн:** [единый датированный реестр и правило юридической применимости](ALINA_RU_GIS_KII_PDN_GOST_REQUIREMENTS_v0.1.md).
- **Критерий пригодности:** `source+edition+exact clause→applicability→REQ→C4/ADR/DFD→contract→TEST→evidence`. Для отсутствующих первичных текстов — SOURCE_REQUIRED, не APPROVED.

**Важная поправка для ГИС:** приказ ФСТЭК №117 от 11.04.2025 вступил в силу 01.03.2026, отдельные поправки №137 от 08.05.2026 применяются с 01.09.2026 либо с 01.03.2027; старый приказ №17 сохранять только в историческом/переходном контексте. [Нормативный текст №117](https://base.garant.ru/483426442/), [№137](https://base.garant.ru/414739103/). Это описание временного статуса источника, не заключение о выполнении конкретного пункта.

**Нельзя:** автоматически приравнять «госкорпорация» к ГИС, а «КИИ первой категории» — к атрибуту учебной ALINA без документированного категорирования; нельзя считать доступную книгу или перечень лекций полностью прочитанными.
