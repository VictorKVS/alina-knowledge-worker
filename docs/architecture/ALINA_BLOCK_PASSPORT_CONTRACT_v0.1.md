# ALINA-ADD-16 — Унифицированный паспорт блока, реализационный контракт и тесты

v0.1 · 2026-12-06 · TEMPLATE/DRAFT. Заполнять отдельно для каждого архитектурно значимого блока A1–A8 и подблоков. Отсутствующее поле = TBD, а не выдуманное значение.

## 1. Паспорт

| Поле | Содержимое |
|---|---|
| Block ID, версия, owner | A?.?, v1, TBD |
| Parent IDEF0 / C4 L3 component | TBD |
| Requirement IDs / ADRs | TBD |
| Function / outcome | TBD |
| Consumers / trust zones / actor roles | TBD |
| FULL vs MVP allocation | TBD |
| Design status / implementation | DRAFT / NOT_STARTED |
| Preconditions / postconditions | TBD |
| Dependencies / budget / constraints | TBD |

## 2. ICOM блока

| I/O/C/M | Имя, type/version | Supplier/consumer | Data class / ACL | Precondition / required? |
|---|---|---|---|---|
| Input | TBD | TBD | TBD | TBD |
| Control | TBD | TBD | TBD | TBD |
| Output | TBD | TBD | TBD | TBD |
| Mechanism | TBD | TBD | TBD | TBD |

## 3. Нотации для реализации

| View | Формат | Техническое содержание | Статус |
|---|---|---|---|
| Functional | IDEF0 node + child balancing | Inputs, controls, outputs, mechanisms | NOT_RUN |
| Behavior | BPMN or UML Activity | Success, negative, review/blocked, timeout | NOT_RUN |
| Interaction | UML Sequence | API calls, retries, errors, auth, version | NOT_RUN |
| Data flow | DFD | Origins, transformations, stores, trust zones | NOT_RUN |
| Logical component | C4 L3 | Dependencies, ports, ownership | NOT_RUN |
| Implementation interfaces | OpenAPI + JSON Schema / Event schema | Type, constraints, version, idempotency | NOT_RUN |
| Runtime data | ER/Graph schema | Primary/foreign keys, provenance, ACL | NOT_RUN |
| Qualification | TEST Contract | Precondition, action, oracle, negative tests, evidence | NOT_RUN |

## 4. API / данные и поведение

API payload specification: producer, consumer, content type, schema URL/version, authentication, authorization context, correlation/trace ID, origin/source/fragment IDs, timeout, retries, idempotency key, error codes and side effects; no ambiguous NULL status.  
Algorithm specification: steps/pseudocode, references with **local footnotes**, alternatives, constraints/complexity, measured capacity, rollback and failure mode.  
Security invariants: deny by default, ACL evaluation before search and across derived results, privacy in traces/cache/logs, immutable evidence, untrusted content not instructions.

## 5. Стандартный квалификационный контракт

| Test | Setup/fixture | Action | Oracle | Evidence | Status |
|---|---|---|---|---|---|
| T-POS | valid authorized source | run block | output schema & provenance valid | repo SHA, logs, input/output hashes | NOT_RUN |
| T-ACL | User B forbidden fragment | query/search/derive | zero disclosure (incl. citations, cache, graph neighbors) | test log/trace, permission manifest | NOT_RUN |
| T-ERR | timeouts/invalid input | bounded fail | BLOCKED/REVIEW_REQUIRED without false success | event history + assertion | NOT_RUN |
| T-REP | same input/version/seed where applicable | replay | reproducible controlled behavior, recorded nondeterminism | environment/model manifest | NOT_RUN |
| T-EVAL | curated independently labelled fixture | evaluate | project-approved thresholds on citation, quality, performance | dataset and scores | NOT_RUN |

Release manifest must record: git SHA, image digest, model revision+quantization, corpus digest, prompt digest, graph/index version, policy digest, hardware/config, tests/evidence, human review. No PASS without real evidence.

## 6. Научная и нормативная трассировка

Each architecture-significant block statement follows: source and exact excerpt/section → local footnote → our interpretation and limits → ADR → tests. Sources are registered in ALINA_ARCHITECTURE_SOURCES_REGISTER_v0.1.md and citation rules in ALINA_CITATION_POLICY_v0.1.md. ISO 42010/C4 support viewpoint communication, but do not mandate our block or assert implementation; W3C PROV-DM supports provenance semantics, not specific ALINA schema.

## 7. End of block decision

Qualification status: NOT_QUALIFIED until approved evidence. Reviewer and owner approval are separate from coder's test claims. Any changed interface, source applicability, graph relationship, access rule or model triggers impact analysis for all dependent blocks.


## 0A. Обязательная история разработки и аргументация архитектора (дополнение 07.12.2026)

**Необязательных «красивых» блоков без обоснования больше нет.** Для каждого CAP/IDEF0/CMP и любого программного модуля обязательно вести историю решения по [FATHER-ARCH-DESIGN-HISTORY-001](FATHER_ARCHITECTURE_HISTORY_AND_EVIDENCE_STANDARD_v0.1.md). Если исторических данных нет, поставить `UNKNOWN/RECONSTRUCTION_REQUIRED`, а не придумать события.

| Обязательное поле | Требуемое содержание |
|---|---|
| HISTORY / change triggers | кто поставил задачу, что изменилось, история отклонённых вариантов, дата/версия Git |
| SOURCE-CITATIONS | оригиналы OTUS / автор-книга-глава-страница / ГОСТ-пункт / НПА-редакция; короткие проверенные цитаты возле соответствующего тезиса |
| ALTERNATIVES | минимум baseline и альтернативный способ; преимущества/ограничения/риски |
| ARCHITECT_DECISION | ADR, аргументы выбора по качеству, риску, latency, maintainability и экономике |
| CALC | CALC-ID, формула/источник/полный вывод, размерности, единицы, фактические или assumed inputs, чувствительность |
| SCALING/PLACEMENT | нагрузочный профиль, репликация, GPU/CPU/RAM/disk, отказоустойчивость, trust boundary, full vs MVP |
| FINOPS | CAPEX/OPEX/TCO и цена принятого результата, альтернативы заказчику |
| TEST/EVIDENCE | test oracle, dataset/fixture, версия расчёта, benchmark, негативные испытания, статус |
| REVIEW/SIGNOFF | владелец, архитектор, ИБ, QA, финальный статус и основания пересмотра |

**Пример заполнения:** [CALC-001 и ADR](FATHER_ARCHITECT_DECISION_CALC_EXAMPLE_v0.1.md) для 10k RPS/200ms в OTUS. Агрегировать только измеренные и сопоставимые нагрузки. Нельзя переносить условный сценарий API на модельную LLM throughput.

**Gate:** паспорт без HISTORY/SOURCE/ADR/CALC/PLACEMENT/SECURITY/TEST/ECONOMICS получает `DRAFT/INCOMPLETE`. Для неприменимых формул или расходов — `NOT_APPLICABLE` с записанным обоснованием, не пустое место.
