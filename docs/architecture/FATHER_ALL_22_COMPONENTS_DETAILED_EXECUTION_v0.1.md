# FATHER-CMP-22-EXECUTION-REGISTER-001 — Полная программа проектирования 22 программных блоков

**07.12.2026 · v0.1 · DRAFT / PLANNED EXECUTION.** Это **план работ** для всех блоков, а не утверждение, что алгоритмы, API и испытания уже выполнены. Обязательные разделы каждого: [история/доказательства](FATHER_ARCHITECTURE_HISTORY_AND_EVIDENCE_STANDARD_v0.1.md), [паспорт](ALINA_BLOCK_PASSPORT_CONTRACT_v0.1.md), [сценарии мощностей](ALINA_CAPACITY_ECONOMICS_v0.1.md), [библиография](ALINA_LITERATURE_ALGORITHM_TRACE_v0.1.md).

## 1. Разработка по инженерным цепочкам, а не по списку технологий

| Gate | Компоненты | Что разрабатываем и в каком порядке | Архитектурный результат / проверка |
|---|---|---|---|
| P0 Contracts/Security | CMP-01,02,17,18 | Общие типы, policy evaluation и source/version IDs, audit/provenance до ingestion | API identity contracts, negative deny and logging tests |
| P1 Source/Evidence | CMP-03,04,05,06,07 | source admission → PDF/OCR → claim provenance → graph → vector index | secure extraction baseline, exact citations, reproducible source hash |
| P2 KB/Retrieval | CMP-08,09,14,16 | scoped KBVersion → authorize query → graph/vector paths → Agent Knowledge API | Agent X/Y permission, revoke and retrieval tests |
| P3 Agent configuration | CMP-10,11,12,13,15 | agent workflow → prompt/RAG candidates → evidence evaluator → immutable design manifest | bounded agent, sealed TEST and approved manifest |
| P4 Qualification/Deployment | CMP-01..18 | integration, load, backups, CI, security, TCO, architecture review | independent evidence and signed acceptance |
| FULL expansion | CMP-19,20,21,22 | profiles, expert committees, research, backtesting, controlled knowledge export | separate product requirements and qualified experiments |

## 2. Детальные задания каждому CMP

| ID | Программное задание | Технический вопрос / сравнение | Расчётная модель и NFR | Обязательное испытание / выход |
|---|---|---|---|---|
| CMP-01 API | маршрутизировать задачи, принимать документы, ограничивать API | FastAPI modular vs async jobs; reverse proxy | Q_api, in-flight L=λW только для средних; p95/429/error | contract tests, rate limit, auth denial |
| CMP-02 IAM | policy per source/claim/edge/KB/agent | local PDP/PEP vs dedicated service | checks/request × QPS, policy p95, cache revocation | IAM-T01..06; [паспорт](FATHER_CMP02_IAM_POLICY_ARCHITECT_DECISION_v0.1.md) |
| CMP-03 Registry | источники, версии, входные права, hashes | immutable CAS vs ordinary file paths | daily files, storage+backup growth | duplicate/hash/ACL/version test |
| CMP-04 Parsing | PDF, scans, tables, figures, locators | PyMuPDF/OCR pipeline candidates, table methods | pages/sec by type, CPU/RAM, max page size | layout fidelity, region citations, malware-safe sandbox |
| CMP-05 Evidence | claims/entities/relations with confidence and source | rules/schema constrained vs direct LLM-only | tokens/page, human reject rate | unsupported claim and exact locator tests |
| CMP-06 Graph | knowledge schema, graph consistency, temporal validity | graph DB vs relational+edges | edges per claim, graph cardinality/density, ingest s | cycle/duplicate/provenance/ACL graph tests |
| CMP-07 Embedding | chunking and index manifests | bge-m3 vs baseline local embeddings, chunk tradeoffs | N×D×bytes, index overhead, embed throughput | repeatable index, source revocation |
| CMP-08 Retrieval Plan | route query by type, budget and authority | lexical/dense/hybrid/graph | p95 plan, cache budget, top_k/hops | RET-T01/02/04; [паспорт](FATHER_CMP08_09_GRAPHRAG_ARCHITECT_DECISION_v0.1.md) |
| CMP-09 Retriever | policy-safe traversal and evidence bundling | graph-first vs hybrid-first, rerank vs no rerank | O(Σ d^i) worst frontier, p95 retrieval | RET-T03..07, Agent X/Y denied |
| CMP-10 Agent | bounded tasks, checkpoints, tool workflow | state machine vs ad hoc LLM-agent | steps/job, queue length, tokens/job, TTFT | replay/timeout/cancel/tool deny |
| CMP-11 Prompt | version and validate professional instructions | manual baseline vs constrained candidate designer | accepted answers, prompt tokens, review hours | AGD-T01/02/05/06; [паспорт](FATHER_CMP11_12_PROMPT_RAG_DESIGNER_ARCHITECT_DECISION_v0.1.md) |
| CMP-12 RAG Designer | fixed benchmark, A/B/C/D retrieval candidate | algorithm routing vs one-size RAG | p95, recall, cost/accepted answer, eval confidence | AGD-T03/04/07 |
| CMP-13 QA | validate provenance, citation, contradiction and release | deterministic oracle + expert vs unverified LLM-judge | expert time/accepted item, error detection | unsupported fact must block/review |
| CMP-14 KB Lifecycle | publish/revoke immutable KBVersion | manifest references vs physical snapshots | storage duplication, revocation delay, review costs | KB-T01..08; [паспорт](FATHER_CMP14_KB_LIFECYCLE_ARCHITECT_DECISION_v0.1.md) |
| CMP-15 Config | immutable compatible tuple KB/Prompt/RAG/Model/Policy | manifest pinning vs implicit latest | artifact volume, requalification cost | mismatch and rollback denied |
| CMP-16 Knowledge API | expose scoped KB to agents | bounded retrieval API vs direct DB access | query QPS, data egress, p95 access | unauthorized agent and revoked KB tests |
| CMP-17 Telemetry | traces, metrics, decisions, redaction, retention | OpenTelemetry pipeline vs ad hoc logs | events/day×bytes×retention, IO/TCO | no secrets/PII in logs, trace correlation |
| CMP-18 Provenance | SBOM, signed commits/tags, reproducibility | provenance manifest + Git/SBOM vs filenames | storage for artifacts, build pipeline time | tamper/build/release traceability |
| CMP-19 Profiles | version professional domain methods from books | curated reviewed methods vs LLM-only | review effort / profile, completeness | cite authors/sections, negative methods |
| CMP-20 Expert Lab | competing expert hypotheses, conflict detection | panel vs single agent with evaluator | independent reviewer costs, inter-rater | verify disagreement resolution |
| CMP-21 Backtesting | temporal splits and forecasting | deterministic baseline vs model-based | dataset/window sizes, cost/run, leakage | time-split, reproducibility tests |
| CMP-22 Knowledge Export | approved, revocable package for external agent | controlled API vs downloadable archive | storage, export egress, approval cost | no accidental secret/excess scope |

**Для каждого блока** требуются уникальные `CMP-xx-ARCH-*.md`, `CALC-xx`, `ADR-xx`, `SCHEMA-xx`, `TEST-xx`, `HIST-xx`. На MVP выпускной работе обязателен набор CMP-01–18, но как программа/модули, **не 18 физических микросервисов**. FULL CMP-19–22 проектируются без фиктивного статуса реализации.

## 3. Повторяемый ход решения архитектора

1. **История требования:** запрос бизнес-ролей, старый и новый вариант, impact. Историю, не подтверждённую Git/источником, обозначать RECONSTRUCTED.
2. **Evidence:** первичная лекция OTUS и книга/стандарт с локальным пунктом, дата и статус проверки; не путать страницу издателя с прочитанной главой.
3. **Альтернативы:** baseline и 1–3 конкурирующих варианта, минимум quality/security/cost/maintainability scoring с источниками, весами и рисками.
4. **Выбранный алгоритм:** clear I/O, pseudocode, error, source data, security, time/space complexity, expected scaling signal.
5. **Схема:** C4 Component/Sequence, DFD, data schema, errors, REST and event, trust zone.
6. **Расчёт:** demand, latency, memory, disk, CPU/GPU, contention, availability, TCO; formula/source/dimensions/example/best-base-worst.
7. **ПМИ:** independent POS/NEG/ACL/SCALE/FAIL/RECOVERY/SEC testing, tagged dataset, oracle and hashes, evidence.
8. **Архитектурная экспертиза:** отклонённые вопросы, ревью, ADR and conditions for reopen.
9. **Growth:** DEP-0→4, trigger based on measured p95/queue/cost, rollback, requalification; regulation applicability.

## 4. Открытые блокеры

Действительная стоимость серверов/электроэнергии/персонала, нагрузочный профиль заказчика, primary lectures, точные нормы ГОСТ/ГИС/КИИ/ПДн, performance GPU, выбранные model/quant/index, C4 DSL official render. Пока нельзя выдавать промышленную смету или количество GPU за утверждённые параметры. [Формулы и сценарии](ALINA_CAPACITY_ECONOMICS_v0.1.md) остаются моделью решений, а не benchmark.
