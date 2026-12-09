# ALINA-C4-BASELINE-001 — System Context L1 и Container L2 для FULL и MVP

**Версия:** 0.1 · **Дата:** 2026-12-06 · **Статус:** DRAFT / STATIC STRUCTURAL CHECK PASSED / NOT_QUALIFIED · **Источник диаграмм:** [c4/alina.dsl](c4/alina.dsl) · **Предмет:** полный продукт ALINA и вертикальный MVP GraphRAG для OTUS.

## 0. Научное основание прямо по месту решения

Системный контекст — внешние лица и системы, без раскрытия внутренних программных компонентов. В книге Simon Brown, *The C4 Model: Visualizing Software Architecture* (O'Reilly, 2026), Chapter 2, открытый фрагмент, C4 назван подходом с иерархическими абстракциями [^BROWN]. Дополнительно Gough, Bryant, Auburn показывают последовательность рисунков 1-1 Context → 1-2 Container → 1-3 Component в пользовательском раннем PDF *Mastering API Architecture*, Chapter 1, PDF страницы 15–20 [^GOUGH].

**Локальная проверенная короткая цитата** из указанного PDF при определении контейнера: “something that needs to be running” [^GOUGH]. Отсюда проектное следствие: C4-контейнер — **исполняемое приложение или хранилище**, не обязательно Docker-контейнер; CAP-A1–A8 — функции, они не обязаны совпадать с физической единицей. Подробный разбор источников и 10 проверок: [ALINA_C4_LITERATURE_AND_QUALITY_v0.1.md](ALINA_C4_LITERATURE_AND_QUALITY_v0.1.md).

Выбор **одного Structurizr DSL workspace** обоснован поддержкой отдельных views одного model и синтаксисом `systemContext`/`container` [^DSL]. Это предложение ADR-001, пока не окончательный выбор технологии или средство независимой квалификации.

## 1. C4 L1 — внешний контекст

**Система:** ALINA-Аналитик — автономная локальная система извлечения и анализа корпоративных знаний с доказательствами. **Люди:** аналитик, руководитель, эксперт/проверяющий, администратор/ИБ.

| Внешняя система | FULL | MVP | Обмен / граница безопасности |
|---|---|---|---|
| Репозиторий разрешённых документов | Да | Локальный импорт | Только одобренные документы, checksum, import policy, provenance |
| Корпоративная ERP/CRM/СЭД | Да | Нет, FUTURE | Authorised integration only; secrets and classification rules |
| Корпоративный IdP | Да | Локальный IAM-adapter вместо внешней интеграции | Identity and role attribution, fail-closed when unavailable |
| Внешние профессиональные агенты | Да, planned | Нет | Только подписанные/проверенные пакеты, отдельные права |

**Поток запроса MVP:** аналитик задаёт вопрос по разрешённым материалам → ALINA извлекает данные и делает evidence-backed анализ → эксперт проверяет вывод → руководитель получает разрешённую справку.

**Нельзя утверждать:** что ERP/CRM/IdP интегрированы с MVP или что внешние агенты работают в текущем продукте. Эти элементы присутствуют для описания TO-BE.

## 2. C4 L2 — контейнерная структура

| ID в DSL | Контейнер | Плоскость | Input → Output | Функциональные обязанности IDEF0 / CAP | MVP |
|---|---|---|---|---|---|
| web | Web UI | Control | User action → authorized request / review state | A3/A4; CAP-A5/A6 | PROPOSED |
| api | API Gateway | Control | HTTPS input → identity-scoped job / response | A1/A3/A4; CAP-A1/A5/A6 | PROPOSED |
| iam | Identity & Policy | Control/Security | UserContext, data labels → PolicyDecision | all nodes; CAP-A8 | PROPOSED |
| ingest | Ingestion / Doc Processing | Data | Accepted document → StructuredDocument / ContentBlock | A1; CAP-A1/A2 | PROPOSED |
| evidence | Evidence and Graph Builder | Data | ContentBlocks → Claim, EvidenceLink, GraphDelta | A2; CAP-A3 | PROPOSED |
| retrieval | GraphRAG & Retrieval | Data | Query + ACL → EvidenceContext with graph traversal | A3; CAP-A4 | PROPOSED |
| orchestrator | Stateful Agent Orchestrator | Control | Question + EvidenceContext → DraftAnswer, AgentRun | A3; CAP-A5 | PROPOSED |
| quality | Review & Evaluation | Control/Security | DraftAnswer → Verify / Reject / ReleaseReceipt | A4; CAP-A6/A8 | PROPOSED |
| serving | Local LLM Serving | Data | Inference request → local generation/extraction | A2/A3; CAP-A3/A5 | PROPOSED |
| metadata | Metadata/Workflow Store | Data/Store | editions, ACL refs, sessions → versioned metadata | A1–A4; CAP-A1/A3/A5/A8 | PROPOSED |
| blobs | Source Object Store | Data/Store | SourceArtifact → immutable/raw/artifacts | A1; CAP-A1/A2 | PROPOSED |
| vectors | Vector Store | Data/Store | chunks/embeddings → query results | A2/A3; CAP-A4 | PROPOSED |
| graph | Knowledge Graph Store | Data/Store | entities/relationships → graph traversal results | A2/A3; CAP-A3/A4 | PROPOSED |
| telemetry | Observability / Audit | Control | OTLP/reduced logs → metrics, trace IDs, audit | A1–A4; CAP-A8 | PROPOSED |
| profiles | Method/Profile Registry | Control | Method mandate → versioned domain profile | A3; CAP-A7 | FUTURE |
| commissions | Expert Commission | Control | Evidence/mandate → independent decision | A4; CAP-A7/A6 | FUTURE |
| experiments | Research/Backtesting | Data | Dataset/hypothesis → experiment evidence | A2/A3; CAP-A7 | FUTURE |
| packages | Knowledge Package Publisher | Control | Verified knowledge → approved agent package | A4; CAP-A7 | FUTURE |

**Техническая поправка:** `serving`, `metadata`, `graph`, `vectors`, `blobs` — реальные логические границы хранения/исполнения; выбранные технологии в исходном DSL указаны как candidates. В MVP ряд приложений может быть модульно объединён в один процесс по ADR, сохраняя интерфейсные контракты. Никакой строки `PROPOSED` не следует понимать как `RUNNING`.

## 3. Границы безопасности по обменам

| ID | Source → Destination | Риски / нарушение | Контрмеры (проект) | Test |
|---|---|---|---|---|
| C4-F01 | Analyst → Web → API | bypass auth, untrusted prompt | Auth/session, role/tenant, input guardrails | C4-T01/T05, SEC-01 |
| C4-F02 | API → IAM → Ingest | unauthorized read, document poisoning | admission, data classification, document hash | SEC-ACL-A1 |
| C4-F03 | Ingest → Evidence → Graph/Vectors | data laundering/false provenance | source locators, edition and access labels, schema validation | DATA-01 |
| C4-F04 | Orchestrator → GraphRAG → Graph/Vector | neighbor/citation/cache leak | authorize before query and per-derived-result; denial test | SEC-ACL-01 |
| C4-F05 | Orchestrator → Local LLM | injection, external egress | policy-enforced local inference and bounded tools | AI-SEC-01 |
| C4-F06 | Review → API → User | unsupported claim or excessive disclosure | citation check + policy check + human review | QUAL-01 |
| C4-F07 | Services → Observability | PII/secrets in logs | minimisation, restricted telemetry and retention | SEC-AUDIT-01 |

**Decision gap:** точный способ сохранения ACL через производные графовые узлы и summaries должен быть принят в ADR-009. C4 показывет границу, но не заменяет доказательную реализацию.

## 4. Сопоставление C4 с четырьмя IDEF0-функциями

| IDEF0 A0 node | Главная обязанность | Контейнеры |
|---|---|---|
| A1 Приём/восстановление | SourcePassport, OCR, ContentBlocks | api, iam, ingest, blobs, metadata, serving (optional) |
| A2 Доказательные знания | Entity, Claim, EvidenceLink, GraphDelta | evidence, graph, vectors, metadata, serving |
| A3 Контекстный анализ | authorized EvidenceContext, DraftAnswer | api, iam, retrieval, orchestrator, graph, vectors, serving, profiles(FULL) |
| A4 Проверка/выдача | ReviewedReport and receipts | quality, iam, api, web, metadata, commissions(FULL), packages(FULL) |

**Invariant:** каждый тип результата IDEF0 E12/E23/E34/O1/O2 имеет ровно определённого ответственного производителя по контракту, даже если данные проходят через несколько контейнеров; последующая спецификация OpenAPI/JSON Schema обязательна.

## 5. Представления в едином исходнике

| Key | C4-уровень | Описание | Статус |
|---|---|---|---|
| `ALINA-C4-L1-FULL` | System Context | FULL actors/external systems | MODEL_CREATED / NOT_RENDERED |
| `ALINA-C4-L1-MVP` | System Context | MVP actors/local import | MODEL_CREATED / NOT_RENDERED |
| `ALINA-C4-L2-FULL` | Container | FULL 18 logical containers | MODEL_CREATED / NOT_RENDERED |
| `ALINA-C4-L2-MVP` | Container | MVP 14 proposed containers | MODEL_CREATED / NOT_RENDERED |

Важно: исходник DSL действительно записан в GitHub, но синтаксическая валидация официальным CLI/рендером **ещё не выполнена**. Достоверный статус `MODEL_CREATED / NOT_RENDERED / NOT_QUALIFIED`. Дальнейшие диаграммы L3, Dynamic, Deployment и RTM должны ссылаться на те же ID.

## 6. ПМИ к архитектуре: C4-T01…C4-T10

Обязательная серия [C4 архитектурных проверок](ALINA_C4_LITERATURE_AND_QUALITY_v0.1.md) дополнена проверкой отсутствия внешнего LLM API, верификацией инвариантов путей доступа, сравнением C4 L2 с реальным Compose и подтверждением link `CAP-Ax → Container → REQ/TEST`. Первичная статическая проверка может подтвердить только наличие ID и трассировки, но не правильность diagrams или безопасность runtime.

## 7. Критерий перехода к AR-04

- [x] Создан canonical Structurizr DSL с моделью и четырьмя views.
- [x] Описаны контейнеры, классификация Control/Data и границы FULL/MVP.
- [x] Сопоставлены основные IDEF0-функции и C4-контейнеры.
- [ ] Выполнен Structurizr DSL validate/render; схемы визуально проверены.
- [ ] Определён утверждённый физический срез Compose (вместо предлагаемого списка логических контейнеров).
- [ ] Выполнен полный RTM для каждого внешнего отношения/системы и API contract.
- [ ] Приняты ADR-001 (физическое разбиение) и ADR-009 (ACL derivation).
- [ ] Независимая архитектурная экспертиза и owner approval.

## Локальные сноски

[^BROWN]: Simon Brown. *The C4 Model: Visualizing Software Architecture*. O'Reilly, 2026, ISBN 9798341660113, Chapter 2 *The Basics*, доступный издательский фрагмент, https://www.oreilly.com/library/view/the-c4-model/9798341660113/ch02.html . Проверено содержание открытого фрагмента, не вся книга. См. также https://c4model.com/ .

[^GOUGH]: James Gough, Daniel Bryant, Matthew Auburn. *Mastering API Architecture*. O'Reilly, пользовательский PDF ранней редакции, Chapter 1, Figure 1-1–1-3, PDF страницы 15–20, издательская ссылка https://www.oreilly.com/library/view/mastering-api-architecture/9781492090625/ . Цитата взята из пользовательского PDF и относится к нему; пагинация других изданий может различаться.

[^DSL]: Structurizr. *DSL Tutorial*, §§1–4, https://docs.structurizr.com/dsl/tutorial; *Container view*, https://docs.structurizr.com/dsl/cookbook/container-view/ . Проверено 2026-12-06, используется для формы исходного workspace и представлений, не доказывает развертывание/валидность архитектуры.


## 8. Результат первой структурной проверки (2026-12-06)

- 18 уникальных container ID, 45 явно записанных отношений, 4 именованных C4 views — **структурно подтверждены** по исходному DSL.
- MVP L2 включает все 14 перечисленных в паспорте ключевых контейнеров, без Future контейнеров.
- Баланс открывающих и закрывающих фигурных скобок — 0; маршрут retrieval → iam (policy) явно присутствует.
- Проверка выполнена на извлечённом исходном DSL; **не является** разбором официального языка Structurizr, проверкой изображений или runtime-тестом.
- Добавлен воспроизводимый статический тест [tests/architecture/test_c4_static.py](../../tests/architecture/test_c4_static.py). Его выполнение в GitHub CI пока **NOT_RUN**. Следующий gate — официальный DSL CLI validate + export с сохранёнными evidence и версиями toolchain.


## 9. Исправление KB lifecycle и границ безопасности (06.12.2026)

**Обязательный смысловой результат ALINA — не только сгенерированный ответ, но и отдельная, контролируемая база знаний для собственных и профессиональных агентов.** Добавлен самостоятельный логический C4 контейнер `kb` — *Knowledge Base Registry and Publication* (проектная часть MVP): кандидат KB → независимый review → immutable KBVersion → разрешённый scoped retrieval → отзыв. Фабрика расширенных Knowledge Packages (`packages`) остаётся FULL/FUTURE. Это разграничивает **извлечение**, **проверку**, **публикацию** и **потребление**. Полная схема и threat boundaries: [ALINA-KB-SEC-001](ALINA_KNOWLEDGE_BASE_SECURITY_ARCHITECTURE_v0.1.md).

Обязательные связи C4 (продуктовые решения, не подтверждённый runtime): `evidence → kb` (candidate), `quality → kb` (approve/revoke), `kb → iam` (policy), `kb → metadata` (versions), `retrieval → kb` (scoped KBVersion), `packages → kb` (FULL package manifest). **GraphRAG не должен выдавать необработанные или неразрешённые KB фрагменты.** C4 показывает зоны ответственности, но не является доказательством ACL: запретные сценарии тестируются отдельно.

| Изменение | FULL | MVP OTUS | Проверка |
|---|---|---|---|
| Контейнер `kb` | Управление доменными наборами и версиями | Одна управляемая KB для security.regulation | KB-QUAL-01/02 |
| Scoped KB access | Per tenant/agent/edition/purpose | User A/B denied + scoped agent query | KB-SEC-02/04/05 |
| Review/publication | Стандартный approval/rollback/revocation | Ручное утверждение и отзыв | KB-SEC-03/06 |
| Knowledge packages | Пакет профиля/методов/знаний для агентов | FUTURE, не требование MVP | KB-SEC-07 (план) |

Количество контейнеров в первоначальном разделе «18» относится к предыдущему commit; после введения `kb` **19 логических контейнеров в FULL и 15 в предложенном MVP**. Исходный `alina.dsl` является источником истины о текущем составе. Не смешивать значения старого замера с новым.

## 10. ALINA проектирует Prompt и RAG под конкретного агента (06.12.2026)

Отдельно от извлечения и публикации знаний ALINA формирует **управляемые профили поведения агента**: `PromptTemplateVersion`, `RAGProfileVersion`, `AgentRequirement` и проверенный `AgentDesignManifest`. Эти артефакты связаны с `KnowledgeBaseVersion` и `AgentPolicy`, с отдельным правом review/publish. Создан логический C4 контейнер `agentdesign` — **Agent Prompt and RAG Design**. В FULL проектируем конфигурации множества агентов, в MVP одну целевую конфигурацию и проверяем альтернативы retrieval. Подробный паспорт: [ALINA-AGENT-DESIGN-001](ALINA_AGENT_PROMPT_RAG_DESIGN_v0.1.md).

Новые связи C4: `agentdesign→kb`, `agentdesign→iam`, `agentdesign→quality`, `agentdesign→metadata`, `quality→agentdesign`, `orchestrator→agentdesign`, `retrieval→agentdesign`, `packages→agentdesign`. Они проектные, а не свидетельство запущенных API. Теперь текущая модель содержит **20 логических контейнеров FULL, 16 в предлагаемом MVP** (исторические 18/14, 19/15 в прежних секциях являются замерами прошлых commits). Для фактической MVP реализации число физических процессов уточняется ADR.

Выбор retrieval следует проверять на сопоставимых тестах, а не по названию алгоритма: Lewis et al., *Retrieval-Augmented Generation*, NeurIPS 2020, [abstract](https://papers.nips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html); Edge et al., *From Local to Global: A Graph RAG Approach...*, arXiv:2404.16130, [abstract](https://arxiv.org/abs/2404.16130). Основание ограничено прочитанными аннотациями. Параметры качества, latency и действительные выводы — будущие эксперименты ALINA. 
