# ALINA-ADD-03 — Функциональная декомпозиция полной ALINA (A-0 → A0 → A1–A8)

Дата 2026-12-06 · версия 0.1 · DRAFT. **Это модель ICOM и обзорная Mermaid-схема, а не формальный IDEF0-чертёж.** Формальные листы IDEF0 и balancing граничных стрелок должны быть выполнены и валидированы дополнительно. A1–A8 — функции, не названия микросервисов; физическую декомпозицию утверждает C4 L2/ADR-001.

## A-0 — Обеспечивать защищённый доказательный анализ корпоративных знаний

| I: входы | C: управление | O: выходы | M: механизмы |
|---|---|---|---|
| Разрешённые корпоративные документы, сканы, таблицы, чертежи, вопросы, запросы/задания, API-данные | Полномочия и целевые задачи; политика источников и классификации; нормативные и проектные требования; ограничения ресурсов, эксплуатационные требования и критерии приёмки | Структурированные знания и доказательства, граф, проекты справок и экспертных отчётов, протоколы проверок, версионированные интеллектуальные пакеты для внешних систем | Эксперты и пользователи, локальные LLM и OCR, инструменты анализа, БД/Graph/Vector, оркестратор, Policy Engine, платформа, CI/QA |

Документ и извлечённые из него фразы являются **данными**, а не доверенными системными инструкциями. Это наше требование SEC-PROMPT-01. Недоказанное утверждение не может иметь статус VERIFIED.

## A0 — обзорная карта (Mermaid; не формальная IDEF0)

~~~mermaid
flowchart TD
  U["Разрешённые источники и задание"] --> A1["A1 Учёт и планирование"]
  A1 --> A2["A2 Мультимодальное извлечение"]
  A2 --> A3["A3 Доказательная модель знаний"]
  A3 --> A4["A4 GraphRAG / поиск"]
  A4 --> A5["A5 Агентная аналитика"]
  A5 --> A6["A6 Экспертная проверка и выпуск"]
  A6 --> R["Отчёт со ссылками, статусом и доказательствами"]
  A7["A7 Доменные профили и научные методы"] --> A3
  A7 --> A5
  A8["A8 Сквозной контроль и эксплуатация"] -.-> A1
  A8 -.-> A2
  A8 -.-> A3
  A8 -.-> A4
  A8 -.-> A5
  A8 -.-> A6
  A8 -.-> A7
~~~

## Полный ICOM каждого блока

| ID | Функция | I (вход) | C (управление) | O (выход) | M (механизм) | Статус MVP |
|---|---|---|---|---|---|---|
| A1 | Регистрация, идентификация, план | IngestionRequest, UserContext, source | AdmissionPolicy, data class, quota | SourcePassport, ProcessingPlan, IntakeReceipt | Registry, FileStore, scheduler | MVP |
| A2 | Извлечение текста/таблиц/изображений | SourcePassport, artifact | OCR/layout policy, limits | StructuredDocument, ContentBlock, ExtractionDefect | OCR, layout, table parser, optional VLM | MVP |
| A3 | Создание доказательных атомов и графа | ContentBlocks, source locator | DomainProfile, validation rules, ACL | Claim, Entity, Relation, EvidenceLink, ConflictRecord | Local LLM, normalizer, evidence registry | MVP (урезанная онтология) |
| A4 | GraphRAG и поиск | Query, graph, vectors, UserContext | retrieval policy, ACL, budget | GraphSnapshot, EvidenceContext, RetrievalReceipt | VectorDB, GraphDB, reranker, policy engine | MVP |
| A5 | Выполнение агентной задачи | UserQuestion, authorized EvidenceContext | Guardrails, tool authorization, resource budget | DraftAnswer, UncertaintyList, AgentRun | stateful workflow, planner, memory, local LLM/tools | MVP |
| A6 | Независимая проверка и выпуск | DraftAnswer, evidence, source links | Citation & approval policy, human gate | Verified/RejectedReport, ReviewDecision, DeliveryReceipt | validators, expert, audit | MVP (базовый review) |
| A7 | Профили, исследования и методы | ResearchGoal, corpus, method pool | ProfessionalProfile, research/ethics policy | DomainProfile, Hypothesis, ExperimentResult, KnowledgePackage | methods, expert commissions, backtesting | FULL (в MVP только security.regulation) |
| A8 | Общая безопасность, качество, эксплуатация | Telemetry, policy input, risk findings | SLO, security, regulation applicability, release gates | AccessDecision, QualityMetric, AuditRecord, ReleaseDecision | PEP/PDP, OTel, CI, QA, admin | MVP (обязательная часть) |

## Контракты потоков

| Flow ID | Producer → Consumer | Payload | Gate |
|---|---|---|---|
| F-01 | Client → A1 | IngestionRequest + UserContext | Auth + source admission |
| F-12 | A1 → A2 | SourcePassport, SourceRef, ProcessingPlan | allowed, versioned |
| F-23 | A2 → A3 | StructuredDocument, ContentBlocks | exact page/region and provenance |
| F-34 | A3 → A4 | Entity, Claim, Relation, EvidenceLink | schema and policy valid |
| F-45 | A4 → A5 | authorized EvidenceContext | chunk/node/edge ACL; no secret neighbor |
| F-56 | A5 → A6 | DraftAnswer + claim→source mapping | output checks |
| F-6O | A6 → Client | signed/approved report + receipt | review and permitted disclosure |
| F-7X | A7 → A3/A5 | Profile + MethodEvidence | version and mandate |
| F-8X | A8 → A1–A7 | PolicyDecision and configuration | fail closed |
| F-X8 | A1–A7 → A8 | Audit and trace events | classification/redaction |

## Первый уровень дочерних функций (проектный план детализации)
- A1.1 Admission; A1.2 Identification/deduplication; A1.3 ProcessingPlan.
- A2.1 Parser/OCR; A2.2 Layout/table/diagram; A2.3 Quality + locators.
- A3.1 Claim extraction; A3.2 Entity/relation normalization; A3.3 evidence linking; A3.4 contradiction review.
- A4.1 Index/graph build; A4.2 authorize retrieval; A4.3 graph traversal/rerank; A4.4 evidence context.
- A5.1 Planner/router; A5.2 tools; A5.3 memory/checkpoints; A5.4 synthesis.
- A6.1 Citation verification; A6.2 output policy; A6.3 human review; A6.4 release/receipt.
- A7.1 Domain profiles; A7.2 method/experiment pool; A7.3 expert commissions; A7.4 forecasting/knowledge packaging.
- A8.1 IAM/PEP/PDP; A8.2 AI quality; A8.3 observability; A8.4 DevSecOps/release operations.

## Негативные сценарии и последствия

Запрещённый вход: BLOCKED до чтения; дефект OCR или потеря таблицы: REVIEW_REQUIRED, без ложного DONE; отсутствует доказательство: claim остаётся непроверенным; ACL отказ: GraphRAG не передаёт фрагмент и производные сведения в LLM; prompt injection: документ не может инициировать привилегированный tool call; нет согласованной публикации: A6 возвращает отклонение. Сбои политики доступа трактуются fail-closed.

## Научные основания по месту

Сохранение происхождения Source/Fragment/Claim/Evidence в A1–A4 — наша проектная конкретизация модели provenance (W3C PROV-DM, Moreau & Missier, Recommendation 2013, раздел Abstract, https://www.w3.org/TR/prov-dm/). Подход GraphRAG в A4 является научно мотивированным кандидатом для ответов на уровне корпуса, но не гарантией выигрыша на ИБ-задачах (Edge D. et al., From Local to Global, arXiv:2404.16130v2, Abstract, https://arxiv.org/abs/2404.16130). Для потоков и вариантов обработки обязателен отдельный реестр источников и локальных сносок по правилам ALINA-CITATION-POLICY-001.

**Следующий шаг:** настоящие IDEF0 листы A-0/A0 с четырьмя сторонами стрелок, декомпозиция A1–A8, балансировка и независимая проверка; затем C4 L1/L2 и контракты дочерних функций.
