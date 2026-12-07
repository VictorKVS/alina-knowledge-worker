# FATHER-ALINA-ARCHITECTURE-REVIEW-HANDOFF-001 — Итоговый комплект и вердикт архитектора

**Редакция v0.1 / 2026-12-07.** **Режим:** PRE-REVIEW HANDOFF — документально спроектирован основной архитектурный каркас, но независимая квалификация, формальный source audit и runtime acceptance НЕ ПРОЙДЕНЫ. Заявлять ARCHITECTURE APPROVED или SYSTEM READY запрещено. Требования ГИС/КИИ/ПДн применяются после установления фактического статуса системы; ни одно учебное развёртывание не аттестовано.

## 1. Заявленная цель и принципы

Заказчик получает проект полной системы ALINA/FATHER: защищённая on-prem/air-gapped платформа для приёма документов, извлечения доказательных знаний, создания управляемых баз знаний, проектирования Prompt+RAG для целевых агентов, авторизованного ответа и независимой проверки. Исполняемый MVP OTUS — ограниченный вертикальный срез (в частности одна профессиональная роль), не весь FULL. Конечное решение архитектурного комитета должно содержать варианты, стоимость, риски и условия масштабирования.

## 2. Инженерный комплект по томам

| Том | Артефакт | Основа | Статус/открыто |
|---|---|---|---|
| 0 Sources | [OTUS 01–31](ALINA_OTUS_01_31_SOURCE_TRACE_v0.1.md), [литература](ALINA_LITERATURE_ALGORITHM_TRACE_v0.1.md), [ГОСТ/ГИС/КИИ/ПДн](ALINA_RU_GIS_KII_PDN_GOST_REQUIREMENTS_v0.1.md) | учебная карта, оригинальные документы/книги с ограничениями | source→clause incomplete |
| 1 BA/SA | [PR8](https://github.com/VictorKVS/alina-knowledge-worker/pull/8) и [crosswalk](ALINA_KB_BA_SA_ARCH_TRACE_v0.1.md) | BRD/SRS/RTM/BA/SA/KB | NEW BR/SYS proposed; BPMN review |
| 2 HLD | [IDEF0](ALINA_IDEF0_A-0_A0_SPEC_v0.1.md) и [C4 L1/L2](ALINA_C4_L1_L2_FULL_MVP_v0.1.md) | 4 дочерних IDEF0 и 20 logical C4 containers | official diagram validator NOT_RUN |
| 3 LLD | [C4 L3/DFD/ER/UML](FATHER_ALINA_L3_SEQUENCE_DFD_ER_DEPLOYMENT_v0.1.md), [workspace](c4/alina.dsl) | 6 component views / 28 internal components; three scenarios | schematics, official render NOT_RUN |
| 3 Contracts | [JSON Schema](contracts/alina-core-draft.schema.json) и [OpenAPI 3.1](contracts/alina-architecture.openapi.yaml) | 14 data contract types, 7 proposed endpoints | schema/semantic contract tests not executed |
| 4 Program | [CMP-01..22 plan](FATHER_ALL_22_COMPONENTS_DETAILED_EXECUTION_v0.1.md), [four architect dossiers](FATHER_ARCHITECTURE_HISTORY_AND_EVIDENCE_STANDARD_v0.1.md) | 22 responsibility groups, full decisions for critical six CMP | 16 remaining CMP dossiers incomplete |
| 5 Capacity | [Capacity/Economics](ALINA_CAPACITY_ECONOMICS_v0.1.md) and [model](../../tools/architecture/capacity_model.py) | 4 illustrative demand scenarios, OCR/LLM estimates | HW benchmark NOT_RUN |
| 6 Deployment & Security | [diagrams](FATHER_ALINA_L3_SEQUENCE_DFD_ER_DEPLOYMENT_v0.1.md) and [KB threat boundaries](ALINA_KNOWLEDGE_BASE_SECURITY_ARCHITECTURE_v0.1.md) | DEP0–4 design, policy controls | no verified network topology, DR, regulated applicability |
| 7 Architect Decision | [ADR bundle](FATHER_ALINA_ADR_DECISIONS_BUNDLE_v0.1.md) and [historical protocol](FATHER_ARCHITECTURE_HISTORY_AND_EVIDENCE_STANDARD_v0.1.md) | 8 PROPOSED choices, options/formulas | owner/security approvals missing |
| 8 Test/Qualification | [contract CI source](../../tests/architecture/test_father_arch_contracts.py), [capacity tests](../../tests/architecture/test_capacity_model.py) | structural/demand checks and planned PМИ | CI and runtime tests NOT_RUN |
| 9 Handoff | This review and [master plan](FATHER_ALINA_ENGINEERING_MASTER_PLAN_v0.1.md) | gaps, owner, next gate | REVIEW_REQUIRED |

**Примечание:** числа 20 C4 L2, 28 C4 L3, 22 CMP — разные уровни декомпозиции, не складывать их в количество процессов или серверов.

## 3. Сквозная матрица решений

| Исток business/system | Архитектурный блок | Обмен/контракт | ADR | TEST/Evidence |
|---|---|---|---|---|
| BR-21-19; SYS-G19; proposed SYS-KB-01 | agentdesign/iam | AgentRequirement/PolicyDecision | FTH-004/006 | IAM-T01–06, AGD-T01 |
| BR-21-01–07; SourceVersion | ingest/evidence | SourceVersionRef/EvidenceLink | FTH-003/004 | source hash and locator gate |
| BR-KB-04; SYS-KB-03 (proposed) | evidence/kb | KBCandidate, KBVersion | FTH-003 | KB-T01–08 |
| BR-KB-05; SYS-KB-04/09 (proposed) | agentdesign | PromptTemplateVersion, RAGProfileVersion, AgentDesignManifest | FTH-006 | AGD-T01–08 |
| BR-21-15/17/22; SYS-KB-05/08 (proposed) | iam/kb/retrieval | PolicyDecision, ScopedRetrievalRequest/Response | FTH-004/005 | IAM-T02–05, RET-T04–05 |
| BR-21-16/20; SYS-KB-06 (proposed) | quality/kb | ReviewDecision, evidence receipt | FTH-003/006 | KB-T02/04, AGD-T06 |
| BR-KB-08; SYS-KB-07 (proposed) | kb/iam | RevocationRecord | FTH-003/004 | KB-T05/06, IAM-T03 |
| OTUS-16–24; NFR capacity | API/GPU/retrieval/workers | WL-API/LLM/OCR model | FTH-007 | capacity benchmark + load tests |
| P-GIS/P-KII/P-PDN applicability | all trust boundaries | NormClause→Control→TEST | FTH-008 | legal applicability + system qualification |

**Важно:** это входная crosswalk, не полная RTM всех BR-21/SYS требований. Противоречия между ранними схемами и новыми L3 contract names должны быть сняты до APPROVED.

## 4. Критические замечания независимому архитектору

| Critical ID | Нерешённая проблема | Угроза | Для закрытия | Priority |
|---|---|---|---|---|
| AR-BLOCK-01 | Нет официальной Structurizr CLI validation + export + visual check | синтаксически/семантически неверные C4 схемы | reproducible CLI validation, image review, commit evidence | P0 |
| AR-BLOCK-02 | Не все primary OTUS, книги и пункты ГОСТ/ФСТЭК прочитаны | ложная база методических/нормативных требований | source cards; actual pages/clauses; current applicability | P0 |
| AR-BLOCK-03 | JSON Schema/OpenAPI пока не проверены независимым инструментом | разрыв contracts ↔ реализация | schema CLI test, contract fixtures and OpenAPI lint | P0 |
| AR-BLOCK-04 | derived ACL и revocation не реализованы | утечка source/graph/summary между пользователями | PEP/PDP, user A/B, agent X/Y, stale cache tests | P0 |
| AR-BLOCK-05 | нет transactional KB publication/consistent snapshots | утверждённая KB с неполным графом/индексом | release consistency ADR+concurrency proof | P0 |
| AR-BLOCK-06 | нет измеренного LLM/OCR/GraphRAG профиля | ошибочный sizing / RPS / GPU TCO | actual hardware runs, pinned models, corpus and concurrency | P1 |
| AR-BLOCK-07 | нет verified CAPEX/OPEX quotes, персонала и electricity | экономический выбор предположителен | bid price inputs, scenario sensitivity, FinOps review | P1 |
| AR-BLOCK-08 | 16 оставшихся CMP без полного индивидуального досье | неполный LLD | history/source/ADR/formula/API/test per CMP | P1 |
| AR-BLOCK-09 | не определена классификация реальной ГИС/ЗОКИИ/ИСПДн | неверная регуляторная схема | scope/class/category/operator/threat model, norm clause-to-control map | P0 before regulated claim |
| AR-BLOCK-10 | не проведено независимое подписание ADR и review | невозможность назвать проект approved | owner/architect/security/QA review record | P0 |

## 5. Последовательность закрытия архитектурного блока

**G-A / SOURCE:** полный source-to-requirement register с корректной редакцией и локальными citations. **G-B / MODEL:** валидированные C4 L1/L2/L3, IDEF0 balancing, DFD+ER+Sequence, согласованные реальные интерфейсы. **G-C / CONTRACT:** схемы/ошибки/api и typed payloads с machine validation и negative fixtures. **G-D / DECISION:** все значимые ADR подписаны, компоненты спроектированы с затратами и измеренными SLO либо явными допущениями. **G-E / SECURITY:** threat/risk/control/test evidence, отдельная соответствующая реальным фактам нормативная ветка. **G-F / HANDOFF:** ownership/versioned Git, executable setup and CI artifacts, независимое решение.

**Аналитический объём работы сейчас достаточен для PRE-REVIEW. Не достаточен для APPROVED, реализации промышленного проекта и передачи как «аттестованное ПО».**

## 6. Рекомендуемое разделение следующим исполнителям

**Бизнес-/системный аналитик:** закрепить предложенные BR-KB/SYS-KB, закончить BPMN/RTM, исходные customer workloads. **Архитектор:** валидировать C4/ADR, поддержать decision and form of HA/DR; **ИБ:** derived ACL, normative applicability, trust zones and tests. **Разработчик:** пройти интерфейсный contract CI, ограниченный vertical slice KB→retrieval→agent. **QA:** независимый oracle, corpus hashes and negative evidence. **Экономика/инфраструктура:** нагрузочные замеры, реальные цены, power and staffing, option TCO.

## 7. Источники и ограничения

Методическое основание C4 L3 и DSL syntax: [Structurizr Component View](https://docs.structurizr.com/dsl/cookbook/component-view/), [Language reference](https://docs.structurizr.com/dsl/language); не даёт доказательства model valid без CLI. Доказательная связь source/activities: [W3C PROV-DM](https://www.w3.org/TR/prov-dm/). Инженерная безопасность: [NIST SSDF](https://csrc.nist.gov/pubs/sp/800/218/final), [OWASP LLM01](https://genai.owasp.org/llm2026/llm012026-prompt-injection/). Нагрузка и стоимость: [Google SRE](https://sre.google/sre-book/service-best-practices/) и [FinOps Unit Economics](https://www.finops.org/framework/capabilities/unit-economics/). Обязательные ГОСТ/ФСТЭК пункты — по [регуляторной матрице](ALINA_RU_GIS_KII_PDN_GOST_REQUIREMENTS_v0.1.md), юридическое заключение отсутствует.

## 8. Поле для реального вердикта архитектурного комитета

- Дата review: PENDING
- Reviewer/role: PENDING
- Baseline version/commit SHA: PENDING
- Decisions: APPROVED / APPROVED_WITH_CONDITIONS / REJECTED — PENDING
- Scope of approval: PENDING
- Open critical risks: AR-BLOCK-01…10
- Signature / approval evidence: NOT_AVAILABLE

**Текущий статус:** DRAFT / HANDOFF PREPARED / INDEPENDENT APPROVAL NOT_RECEIVED.


## Проверяемое закрытие части замечаний — 07.12.2026

**Реальный GitHub Actions run:** [FATHER-ARCH-VERIFY-20261207-001](FATHER_ARCHITECTURE_CI_EVIDENCE_20261207.md), [run #47846405142](https://github.com/VictorKVS/alina-knowledge-worker/actions/runs/47846405142), commit `d9b2022a34de1ac58e3d62b451fd98de9532970c`.

- AR-BLOCK-01: **Structurizr CLI syntax VALIDATED** (official 2026.09.19-noble). Открыты экспорт/визуальная проверка, semantic mapping IDEF0/SRS.
- AR-BLOCK-03: **JSON Schema 2020-12/OpenAPI 3.1 structure VALIDATED**, 14 канонических типов, 25 pytest PASS. Открыты реальные интерфейсные/сценарные тесты и нагрузка.
- Ошибки двух предшествующих прогонов документированы и исправлены; журнал не переписан задним числом.
- AR-BLOCK-02,04–10 по-прежнему не закрыты. Ни декларация APPPROVED, ни QUALIFIED не выдается.

Это уточняет прежние строки «CLI/schema not run»: по состоянию на текущий commit они уже запускались и дали PASS для названного baseline. Новые правки требуют нового CI подтверждения.


## Дополнение 07.12.2026 — Export Gate + Semantic Contract Gate

**C4 (AR-BLOCK-01):** Официальным Structurizr 2026.09.19-noble получены и просмотрены как файлы **10 Mermaid экспорта**, включая 6 C4 L3. Реальный CI run [47847159476](https://github.com/VictorKVS/alina-knowledge-worker/actions/runs/47847159476), [архив 10 схем](https://github.com/VictorKVS/alina-knowledge-worker/actions/runs/47847159476/artifacts/16070054182). Подробный [протокол](FATHER_ARCHITECTURE_CI_EVIDENCE_20261207_02.md). Результат: `DSL_VALIDATED + EXPORT_VERIFIED`; остаются `VISUAL_LAYOUT_REVIEW` и `IDEF0/SRS_SEMANTIC_REVIEW`. Формальную архитектурную экспертизу это не заменяет.

**Контракты (AR-BLOCK-03,04/05):** JSON Schema теперь запрещает нелегальные статусы KB, отсутствие review для Published и несовместимые статусы AgentDesign. Созданы [референсный валидатор](../../tools/architecture/validate_agent_design_contract.py) и [проверки](../../tests/architecture/test_agent_design_reference_contract.py) для равенства KB/RAG/Agent/Policy/Tenant/Principal/Purpose/Expiry. [CI run 47847801523](https://github.com/VictorKVS/alina-knowledge-worker/actions/runs/47847801523) — `44 passed`, OpenAPI valid, Structurizr/export success. Протокол: [VERIFY-003](FATHER_ARCHITECTURE_CI_EVIDENCE_20261207_03.md). Это **эталон требований к будущему серверу**, но не security runtime и не акт приёмки.

**Не закрывать:** `AR-BLOCK-04/05` до реальных PDP/PEP, ACL inheritance, revocation races, DB transactions и negative integration tests; `AR-BLOCK-02,06–10` остаются. Статус: `PRE-REVIEW / TESTABLE ARCHITECTURE CONTRACTS / NOT_APPROVED`.
