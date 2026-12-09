# ALINA-ADD-DIAGRAMS-001 — Схемы всех функциональных блоков A1–A8 (первый выпуск)

**v0.1 · 2026-12-06 · DRAFT / TO-BE · не исполняемые графы**. Включает отдельную обзорную поведенческую схему для каждого из восьми функций полной ALINA, I/C/O и контроль ошибок. Это схемы **для согласования логики**, а не завершённые формальные IDEF0/BPMN/UML-чертежи и не код/испытания.

Место в проекте: [AR-00–AR-14 с обязательными схемами](ALINA_ARCHITECTURE_WORKPLAN_v0.1.md) · [Реестр чертежей](ALINA_ARCHITECTURE_DELIVERABLES_INDEX_v0.1.md) · [ICOM функциональной модели](ALINA_FUNCTIONAL_DECOMPOSITION_v0.1.md) · [Шаблон паспорта](ALINA_BLOCK_PASSPORT_CONTRACT_v0.1.md).

**Единая нотационная дисциплина:** диаграммы ниже — Mermaid flowchart, *не* IDEF0. Формальные IDEF0 должны размещать I/C/O/M на определённых сторонах блока и балансировать стрелки между уровнями. BPMN/DMN нужно моделировать в собственном XML, проверять XSD/FEEL и семантику. C4 описывает реализацию в контейнерах/компонентах, а не функциональные блоки 1:1.

## Консолидированная цепочка и контроль границ

~~~mermaid
flowchart LR
 USER["Пользователь / разрешённые источники"] --> A1["A1 Учёт"]
 A1 --> A2["A2 Извлечение"]
 A2 --> A3["A3 Доказательства"]
 A3 --> A4["A4 GraphRAG"]
 A4 --> A5["A5 Анализ"]
 A5 --> A6["A6 Контроль выпуска"]
 A6 --> OUT["Справка / подтверждённые знания"]
 A7["A7 Профили/методы"] -.-> A3
 A7 -.-> A5
 A8["A8 ИБ/качество"] -.-> A1
 A8 -.-> A4
 A8 -.-> A5
 A8 -.-> A6
~~~

**Сквозное правило SEC-ACL-001:** источник или его производное знание не допускается в запросе и ответе, если пользователь не имеет необходимых полномочий. Это проектное требование ALINA, не «утверждение стандарта». Его подтверждение — негативные tests A4/A8, а не рисунок.

## A1 — Приём, каталогизация и планирование

| Поле | Значение |
|---|---|
| I — входы | Запрос + документ + UserContext |
| C — управляющие воздействия | ACL + admission policy + quotas |
| O — результаты | SourcePassport + ProcessingPlan + IntakeReceipt |
| M — механизмы | Локальные сервисы, исполнители и инструменты, уточняемые C4/ADR |
| Error/неуспех | BLOCKED / REVIEW_REQUIRED |
| Consumer | A2 |
| FULL | Source management, multi-tenant lineage, federation |
| MVP | Локальный файл, паспорт и безопасное поступление |
| Планируемые испытания | A1-T01: authorized; A1-T02: denied before read; A1-T03: different editions; A1-T04: idempotency |

~~~mermaid
flowchart TD
  I["Вход: Запрос + документ + UserContext"] --> C{"Управление: ACL + admission policy + quotas доступно и соблюдено?"}
  C -->|Нет/неизвестно| X["BLOCKED / REVIEW_REQUIRED + AuditEvent"]
  C -->|Да| S1["Проверить допуск"]
  S1 --> S2["Зарегистрировать источник и SHA-256"]
  S2 --> S3["Определить формат и редакцию"]
  S3 --> S4["Выдать ProcessingPlan"]
  S4 --> O["Выход: SourcePassport + ProcessingPlan + IntakeReceipt"]
  O --> N["Передача: A2"]
~~~

**Реализационное условие:** producer/consumer каждого поля, JSON Schema, модель ошибок, retry/idempotency, модель полномочий и test oracle должны быть описаны в дочерних контрактах перед кодированием. Все тесты пока `NOT_RUN`.

## A2 — Мультимодальная обработка источников

| Поле | Значение |
|---|---|
| I — входы | SourcePassport + SourceArtifactRef + Plan |
| C — управляющие воздействия | OCR policy + parser routing + ACL |
| O — результаты | StructuredDocument + ContentBlock + Defect |
| M — механизмы | Локальные сервисы, исполнители и инструменты, уточняемые C4/ADR |
| Error/неуспех | REVIEW_REQUIRED с локатором |
| Consumer | A3 |
| FULL | Multimodal OCR/VLM, equations, CAD, translations |
| MVP | PDF, scan, table/figure |
| Планируемые испытания | A2-T01: PDF; A2-T02: scan; A2-T03: table; A2-T04: missing page |

~~~mermaid
flowchart TD
  I["Вход: SourcePassport + SourceArtifactRef + Plan"] --> C{"Управление: OCR policy + parser routing + ACL доступно и соблюдено?"}
  C -->|Нет/неизвестно| X["REVIEW_REQUIRED с локатором + AuditEvent"]
  C -->|Да| S1["Выбрать извлечение текста/OCR"]
  S1 --> S2["Разобрать страницы, таблицы и изображения"]
  S2 --> S3["Привязать блоки к page/bbox"]
  S3 --> S4["Проверить полноту и дефекты"]
  S4 --> O["Выход: StructuredDocument + ContentBlock + Defect"]
  O --> N["Передача: A3"]
~~~

**Реализационное условие:** producer/consumer каждого поля, JSON Schema, модель ошибок, retry/idempotency, модель полномочий и test oracle должны быть описаны в дочерних контрактах перед кодированием. Все тесты пока `NOT_RUN`.

## A3 — Выделение и связывание доказательных знаний

| Поле | Значение |
|---|---|
| I — входы | ContentBlock + SourceEdition + DomainProfile |
| C — управляющие воздействия | Evidence rules + ontology + ACL |
| O — результаты | ClaimCandidate + EvidenceLink + GraphDelta |
| M — механизмы | Локальные сервисы, исполнители и инструменты, уточняемые C4/ADR |
| Error/неуспех | UNVERIFIED / REVIEW_REQUIRED |
| Consumer | A4 |
| FULL | Semantic argumentation, versioning, conflicts, expert evidence |
| MVP | Document/Fragment/Entity/Requirement |
| Планируемые испытания | A3-T01: exact locator; A3-T02: edition; A3-T03: conflict; A3-T05: ACL |

~~~mermaid
flowchart TD
  I["Вход: ContentBlock + SourceEdition + DomainProfile"] --> C{"Управление: Evidence rules + ontology + ACL доступно и соблюдено?"}
  C -->|Нет/неизвестно| X["UNVERIFIED / REVIEW_REQUIRED + AuditEvent"]
  C -->|Да| S1["Извлечь кандидаты фактов и требований"]
  S1 --> S2["Нормализовать сущности и связи"]
  S2 --> S3["Связать claim с source locator"]
  S3 --> S4["Выделить конфликты и недостоверность"]
  S4 --> O["Выход: ClaimCandidate + EvidenceLink + GraphDelta"]
  O --> N["Передача: A4"]
~~~

**Реализационное условие:** producer/consumer каждого поля, JSON Schema, модель ошибок, retry/idempotency, модель полномочий и test oracle должны быть описаны в дочерних контрактах перед кодированием. Все тесты пока `NOT_RUN`.

## A4 — GraphRAG, индексация и авторизованный поиск

| Поле | Значение |
|---|---|
| I — входы | GraphDelta + Query + UserContext |
| C — управляющие воздействия | Retrieval policy + graph ACL + budget |
| O — результаты | EvidenceContext + RetrievalReceipt + GraphSnapshot |
| M — механизмы | Локальные сервисы, исполнители и инструменты, уточняемые C4/ADR |
| Error/неуспех | DENY / EMPTY_CONTEXT |
| Consumer | A5 |
| FULL | Hybrid, multi-hop, summaries, evidence-aware ranking |
| MVP | Реальный graph traversal + vector baseline |
| Планируемые испытания | A4-T01: multi-hop; A4-T02: baseline; A4-T03: User B node-edge denial |

~~~mermaid
flowchart TD
  I["Вход: GraphDelta + Query + UserContext"] --> C{"Управление: Retrieval policy + graph ACL + budget доступно и соблюдено?"}
  C -->|Нет/неизвестно| X["DENY / EMPTY_CONTEXT + AuditEvent"]
  C -->|Да| S1["Индексировать граф и векторы"]
  S1 --> S2["Проверить полномочия запроса"]
  S2 --> S3["Выполнить graph traversal и retrieval"]
  S3 --> S4["Rerank и собрать доказательный контекст"]
  S4 --> O["Выход: EvidenceContext + RetrievalReceipt + GraphSnapshot"]
  O --> N["Передача: A5"]
~~~

**Реализационное условие:** producer/consumer каждого поля, JSON Schema, модель ошибок, retry/idempotency, модель полномочий и test oracle должны быть описаны в дочерних контрактах перед кодированием. Все тесты пока `NOT_RUN`.

## A5 — Stateful аналитик, инструменты и память

| Поле | Значение |
|---|---|
| I — входы | UserQuestion + authorized EvidenceContext |
| C — управляющие воздействия | Policy + guardrails + tool approval + max steps |
| O — результаты | DraftAnswer + AgentRun + UncertaintyList |
| M — механизмы | Локальные сервисы, исполнители и инструменты, уточняемые C4/ADR |
| Error/неуспех | BLOCKED / RETRY_LIMIT / ABSTAIN |
| Consumer | A6 |
| FULL | Multi-agent optional, profile-specific cognition, durable memory |
| MVP | Один stateful LangGraph agent |
| Планируемые испытания | A5-T01: checkpoint; A5-T02: injected tool call; A5-T03: timeout/recovery |

~~~mermaid
flowchart TD
  I["Вход: UserQuestion + authorized EvidenceContext"] --> C{"Управление: Policy + guardrails + tool approval + max steps доступно и соблюдено?"}
  C -->|Нет/неизвестно| X["BLOCKED / RETRY_LIMIT / ABSTAIN + AuditEvent"]
  C -->|Да| S1["Создать workflow и план"]
  S1 --> S2["Выбрать разрешённый tool"]
  S2 --> S3["Выполнить bounded tool calls и checkpoint"]
  S3 --> S4["Синтезировать ответ и сомнения"]
  S4 --> O["Выход: DraftAnswer + AgentRun + UncertaintyList"]
  O --> N["Передача: A6"]
~~~

**Реализационное условие:** producer/consumer каждого поля, JSON Schema, модель ошибок, retry/idempotency, модель полномочий и test oracle должны быть описаны в дочерних контрактах перед кодированием. Все тесты пока `NOT_RUN`.

## A6 — Проверка доказательств и контролируемый выпуск

| Поле | Значение |
|---|---|
| I — входы | DraftAnswer + EvidenceContext + citations |
| C — управляющие воздействия | Citation policy + release gate + reviewer mandate |
| O — результаты | Verified/RejectedReport + ReviewDecision + DeliveryReceipt |
| M — механизмы | Локальные сервисы, исполнители и инструменты, уточняемые C4/ADR |
| Error/неуспех | REVIEW_REQUIRED / REJECTED |
| Consumer | Потребитель |
| FULL | Independent committees, qualified release, signature |
| MVP | Доказательная справка + ручная приёмка |
| Планируемые испытания | A6-T01: invalid citation; A6-T02: unsupported claim; A6-T03: release denial |

~~~mermaid
flowchart TD
  I["Вход: DraftAnswer + EvidenceContext + citations"] --> C{"Управление: Citation policy + release gate + reviewer mandate доступно и соблюдено?"}
  C -->|Нет/неизвестно| X["REVIEW_REQUIRED / REJECTED + AuditEvent"]
  C -->|Да| S1["Проверить цитаты и версию"]
  S1 --> S2["Оценить обоснованность и пробелы"]
  S2 --> S3["Запросить human review при необходимости"]
  S3 --> S4["Выдать либо отклонить результат"]
  S4 --> O["Выход: Verified/RejectedReport + ReviewDecision + DeliveryReceipt"]
  O --> N["Передача: Потребитель"]
~~~

**Реализационное условие:** producer/consumer каждого поля, JSON Schema, модель ошибок, retry/idempotency, модель полномочий и test oracle должны быть описаны в дочерних контрактах перед кодированием. Все тесты пока `NOT_RUN`.

## A7 — Доменные профили, методы, эксперты и исследования

| Поле | Значение |
|---|---|
| I — входы | TaskProfile + corpus + MethodRegistry |
| C — управляющие воздействия | Role mandate + scientific criteria + budget |
| O — результаты | DomainProfile + MethodEvidence + Hypothesis + KnowledgePackage |
| M — механизмы | Локальные сервисы, исполнители и инструменты, уточняемые C4/ADR |
| Error/неуспех | INSUFFICIENT_EVIDENCE / CONFLICT_OF_INTEREST |
| Consumer | A3/A5 |
| FULL | Research lab, expert commissions, predictions/backtesting, agent packages |
| MVP | Статический security.regulation profile |
| Планируемые испытания | A7-T01: incompatible profile; A7-T02: provenance of method; FULL tests future |

~~~mermaid
flowchart TD
  I["Вход: TaskProfile + corpus + MethodRegistry"] --> C{"Управление: Role mandate + scientific criteria + budget доступно и соблюдено?"}
  C -->|Нет/неизвестно| X["INSUFFICIENT_EVIDENCE / CONFLICT_OF_INTEREST + AuditEvent"]
  C -->|Да| S1["Определить профессиональные компетенции"]
  S1 --> S2["Выбрать методы и источники"]
  S2 --> S3["Сравнить гипотезы и экспертизы"]
  S3 --> S4["Подготовить профиль/методический пакет"]
  S4 --> O["Выход: DomainProfile + MethodEvidence + Hypothesis + KnowledgePackage"]
  O --> N["Передача: A3/A5"]
~~~

**Реализационное условие:** producer/consumer каждого поля, JSON Schema, модель ошибок, retry/idempotency, модель полномочий и test oracle должны быть описаны в дочерних контрактах перед кодированием. Все тесты пока `NOT_RUN`.

## A8 — Сквозные политики, безопасность, качество и эксплуатация

| Поле | Значение |
|---|---|
| I — входы | AuthorizationContext + telemetry + configuration |
| C — управляющие воздействия | OTUS/SRS + legal applicability + release policy |
| O — результаты | PolicyDecision + AuditEvent + QualityMetric + ReleaseDecision |
| M — механизмы | Локальные сервисы, исполнители и инструменты, уточняемые C4/ADR |
| Error/неуспех | FAIL_CLOSED / INCIDENT / ROLLBACK |
| Consumer | A1–A7 |
| FULL | Enterprise policy, SIEM, DR, CI/CD, lifecycle, secure supply chain |
| MVP | PEP/PDP, guardrails, OTel, CI, denied-user test |
| Планируемые испытания | A8-T01: policy unavailable; A8-T02: no egress; A8-T03: trace privacy |

~~~mermaid
flowchart TD
  I["Вход: AuthorizationContext + telemetry + configuration"] --> C{"Управление: OTUS/SRS + legal applicability + release policy доступно и соблюдено?"}
  C -->|Нет/неизвестно| X["FAIL_CLOSED / INCIDENT / ROLLBACK + AuditEvent"]
  C -->|Да| S1["Принять auth/ACL решение"]
  S1 --> S2["Проверить качество и угрозы"]
  S2 --> S3["Собрать traces/metrics/audit"]
  S3 --> S4["Разрешить выпуск, остановить или откатить"]
  S4 --> O["Выход: PolicyDecision + AuditEvent + QualityMetric + ReleaseDecision"]
  O --> N["Передача: A1–A7"]
~~~

**Реализационное условие:** producer/consumer каждого поля, JSON Schema, модель ошибок, retry/idempotency, модель полномочий и test oracle должны быть описаны в дочерних контрактах перед кодированием. Все тесты пока `NOT_RUN`.

## Схемы второго уровня и проверка качества

Для каждого блока требуются: (1) формальная IDEF0 декомпозиция A*.1…; (2) BPMN/UML Activity успешного, ошибочного и запретного маршрута; (3) UML Sequence взаимодействий; (4) DFD с границами доверия; (5) C4 L3–L4, если есть отдельный runtime компонент; (6) JSON Schema/OpenAPI; (7) тестовый контракт с source, input, oracle, negative cases и evidence. Эти артефакты **ещё TODO**; обзорные flowcharts не заменяют их.

### Методы и литература по месту
- **C4-распределение A1–A8** на контейнеры/компоненты: Simon Brown, *The C4 model for visualising software architecture*, https://c4model.com/ (официальный сайт автора, модель L1–L4). C4 не устанавливает обязательные для ALINA типы сервисов — это наш проектный выбор.
- **Происхождение результатов A1–A4:** Moreau L., Missier P. (eds.), *PROV-DM: The PROV Data Model*, W3C Recommendation, 30.04.2013, Abstract, https://www.w3.org/TR/prov-dm/. Описание происхождения данных мотивирует отдельные идентификаторы источника/фрагмента/действия, но конкретный ALINA EvidenceLink — расширение проекта.
- **GraphRAG в A4:** Edge D. et al., *From Local to Global: A Graph RAG Approach to Query-Focused Summarization*, arXiv:2404.16130v2, Abstract, https://arxiv.org/abs/2404.16130. Сведения о глобальных вопросах корпуса не подтверждают превосходства на наших ИБ-вопросах — требуется независимый benchmark.
- **Процессные модели для A1/A6/A8:** OMG *BPMN 2.0.2*, https://www.omg.org/spec/BPMN/2.0.2/; decision tables OMG *DMN*, https://www.omg.org/spec/DMN/1.5/. Версии фактического XML должны учитываться при формальной проверке.
- **Требования к сценариям MVP**: первичный текст задания OTUS, предоставленный владельцем проекта в беседе 06.12.2026, разделы Architecture & Design, Stack, Implementation и критерии оценки.

Ссылки здесь являются библиографической и предметной опорой; подробные цитаты и локаторы каждого дочернего алгоритма должны быть добавлены непосредственно к его паспорту согласно [правилу цитирования](ALINA_CITATION_POLICY_v0.1.md).
