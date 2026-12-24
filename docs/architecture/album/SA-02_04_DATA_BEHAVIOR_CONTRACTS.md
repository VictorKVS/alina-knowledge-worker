# SA-02–04 — Логические данные, поведение и системные контракты
06.12.2026 | DRAFT; не физическая архитектура, не утверждённый API.
## SA-02. Логическая модель

Методическое основание раздела: [^SA-G][^SA-K][^SA-P]. Конкретные правила ALINA являются проектной адаптацией и проверяются по исходным паспортам и RTM.

Все 64 понятия BA-19 сохраняются; ниже их системные ограничения, не выбор СУБД. Общие поля сущностей: id (opaque string, nonempty), revision (positive integer), scope_id (nonempty), created_at (UTC timestamp), actor_id, policy_revision, provenance_id (обязателен у производных результатов); неизменяемая версия после фиксации. Связи указывают id+revision, не имя. Неизвестное поле имеет explicit unknown_reason; обязательные gate-поля не могут быть unknown при выпуске. Digest SHA-256 в hex 64, размер int ≥0. Составные локаторы: source_version, kind, page/section/span/region по типу, сверяемая привязка к оригиналу.
| ID | Термин | Семантика | Источник |
|---|---|---|---|
| D01 | Поступление / IntakeEvent | событие получения объекта, отдельное от его байтов | BP-01.01 |
| D02 | Объект / ContentObject | неизменяемые стабильные байты; хеш идентифицирует кандидат равенства, не произведение | BP-01.01 |
| D03 | Произведение / Work | интеллектуальное создание, не файл | BP-01.02 |
| D04 | Выражение / Expression | определённая форма содержания, например перевод | BP-01.02 |
| D05 | Воплощение / Manifestation | результат плана изготовления/издания носителей, не всегда редакция | BP-01.02 |
| D06 | Экземпляр / Item | индивидуальный носитель воплощения; цифровой объект связывается отдельно | BP-01.02 |
| D07 | Версия источника / SourceVersion | фиксированное состояние источника с библиографией, датой и областью; редакция не дубликат автоматически | BP-01.02 |
| D08 | Паспорт источника / SourcePassport | сведения об идентичности с локаторами и явной неопределённостью | BP-01.02 |
| D09 | План / ProcessingPlan | задачи, зависимости, основной/резервный маршрут и допуск | BP-01.03 |
| D10 | Способность / Capability | возможность инструмента выполнить операцию, не право её вызвать | BP-01.03 |
| D11 | Представление / Representation | производный текст/структура, не замена оригинала | BP-01.04 |
| D12 | Блок / ContentBlock | адресуемая смысловая единица документа | BP-01.04 |
| D13 | Локатор / BlockLocator | адрес фрагмента в точной версии (страница/пункт/offset/объект) | BP-01.04–06 |
| D14 | Выравнивание / TranslationAlignment | соответствие переводного и исходного сегмента, допускает 1:N/N:M | BP-01.05 |
| D15 | Визуальное свидетельство / VisualEvidence | наблюдение над изображением, таблицей или формулой с локатором и методом | BP-01.06 |
| D16 | Понятие / Concept | единица смысла в конкретной области/схеме, отличается от её названия | BP-01.10 |
| D17 | Термин / TermLabel | языковая метка понятия, варианты и омонимы сохраняются | BP-01.10 |
| D18 | Определение / DefinitionRecord | атрибутированное описание смысла со школой и областью | BP-01.10 |
| D19 | Утверждение / Claim | проверяемое высказывание с модальностью, условиями и отрицанием | BP-01.07 |
| D20 | Кандидат знания / KnowledgeCandidate | извлечённое или производное утверждение/артефакт до приёмки | BP-01.07/10 |
| D21 | Свидетельство / Evidence | адресуемый материал/наблюдение, пригодный для проверки; не гарантирует истинность | BP-01.07 |
| D22 | Связь свидетельства / EvidenceLink | отношение свидетельства к тезису и конкретному контексту, с оценкой поддержки и автором проверки | BP-01.07 |
| D23 | Факт / FactAssessment | результат проверки утверждения относительно доказательств, области и времени; не отдельный непроверяемый ярлык | BP-01.07/11 |
| D24 | Гипотеза / Hypothesis | проверяемое предположение с условиями опровержения | BP-01.08/09 |
| D25 | Аргумент / ArgumentRecord | тезис + основания + правило вывода + оговорки/возражения | BP-01.08 |
| D26 | Контекст / ContextRecord | область, цель, субъект, объект, время, допущения, ограничения, условия | BP-01.08 |
| D27 | Перспектива / Perspective | методологический ракурс; не полномочие и не доказательство | BP-01.08 |
| D28 | Школа / SchoolTheory | набор теоретических допущений, подходов и границ применимости | BP-01.08/10 |
| D29 | Экспертный мандат / ExpertMandate | задача, область, роль, критерии, права и ограничения эксперта | BP-01.08 |
| D30 | Заключение / ExpertOpinion | атрибутированный вывод с аргументами, областью и неопределённостью | BP-01.08 |
| D31 | Альтернатива / Alternative | кандидат метода или решения для сравнения | BP-01.09 |
| D32 | Протокол опыта / ExperimentProtocol | заранее заданные факторы, эталон, критерии и ограничения | BP-01.09 |
| D33 | Результат опыта / ExperimentResult | наблюдения и метрики конкретного запуска; план не результат | BP-01.09 |
| D34 | Досье сравнения / ComparisonDossier | варианты, evidence, переносимость, результаты и ограничения | BP-01.09 |
| D35 | Производный артефакт / DerivedArtifact | версия повторно используемого знания: словарь, метод, чек-лист, пример и др. | BP-01.10 |
| D36 | Метод / Method | способ достижения результата, может иметь несколько алгоритмов | BP-01.10 |
| D37 | Алгоритм / Algorithm | конечная описанная процедура с входами, исходами, исключениями | BP-01.10 |
| D38 | Чек-лист / Checklist | набор проверяемых действий и оракулов; N/A требует причины | BP-01.10 |
| D39 | Учебный пример / LearningExample | задача, исходные условия, решение, происхождение; не скрытый TEST | BP-01.10 |
| D40 | Требование / Requirement | обязательное или согласованное ожидание с источником, областью и критерием | BP-01.10/IP |
| D41 | Решение / DecisionRecord | зафиксированный выбор, альтернативы, основания и ограничения | BP-01.10/IP |
| D42 | Решение приёмки / ReviewDecision | результат проверки версии материала; не квалификация | BP-01.11 |
| D43 | Дефект / DefectRecord | несоответствие конкретному критерию с критичностью и evidence | BP-01.11 |
| D44 | Компетенция / Competency | наблюдаемая способность выполнить задачу в условиях и по критериям | BP-01.11/IP |
| D45 | Квалификация / QualificationReceipt | подтверждение точной конфигурации, области, срока и ограничений | BP-01.11/IP |
| D46 | Запрос знаний / KnowledgeRequest | цель, субъект, область, режим и полномочия | BP-01.12 |
| D47 | Манифест выпуска / ReleaseManifest | состав и версии разрешённого пакета и зависимости | BP-01.12 |
| D48 | Квитанция выдачи / DeliveryReceipt | подтверждение конкретной передачи и целостности | BP-01.12 |
| D49 | Отзыв / RevocationReceipt | подтверждённое прекращение выдачи в области, с затронутыми зависимостями | BP-01.12 |
| D50 | Профессиональный профиль / RoleProfile | задачи, знания, навыки, критерии и ограничения; не persona | I01–02 |
| D51 | Личность / Persona | коммуникационный стиль; не квалификация и не право | I02 |
| D52 | Промпт / PromptVersion | версионная инструкция и контракт поведения, не ACL | I03/08 |
| D53 | Корпус / CorpusSnapshot | фиксированный набор разрешённых версий знаний | I04–06 |
| D54 | Поисковая конфигурация / RetrievalManifest | стратегия, индекс, mapping и политика; не источник истины | I06/09 |
| D55 | Эталонная выборка / EvaluationDataset | задания, метки, split, рубрика и допуск | I07 |
| D56 | Конфигурация / ConfigurationFingerprint | идентичность конкретной связки model/prompt/KB/RAG/tools/policy/runtime/profile | I11 |
| D57 | Паспорт доказательств / EvidencePassport | проверяемый комплект результатов, версий, ограничений | I14 |
| D58 | Интеллектуальный пакет / IntelligencePackage | версия role+prompt+rag+KB+evaluation+security+evidence по v1 | I15–16 |
| D59 | Политика / AccessPolicy | разрешения, запреты, назначение, условия выдачи и отзыва | все |
| D60 | Запуск / ProcessRun | экземпляр процесса и связанный контекст, шаги и исход | все |
| D61 | Квитанция шага / StepReceipt | подтверждение результата, версии и обязательных предпосылок | все |
| D62 | Происхождение / ProvenanceRecord | прослеживаемая связь сущности, действия, участника, версии и основания | все |
| D63 | Критерий / AcceptanceCriterion | заранее установленное правило проверки с оракулом | все |
| D64 | Участник / Actor | человек, организация или программный исполнитель; полномочия отдельно | все |
### Поля и ограничения ключевых записей

Методическое основание раздела: [^SA-K][^SA-P]. Конкретные правила ALINA являются проектной адаптацией и проверяются по исходным паспортам и RTM.

| Запись | Специфичные поля | Инвариант |
|---|---|---|
| ContentObject | digest, size_bytes, byte_ref | исходные байты неизменны; сравнение байтов при коллизии, дедуп только внутри допустимой области |
| IntakeEvent | delivery_key, object_ref, source_ref | scope+delivery_key уникальны; повтор с иными байтами конфликт |
| SourceVersion | object_refs, bibliography, locator_scheme | редакции и переводы не сливать по имени |
| Claim | text, type, modality, attribution, context_ref | автор/перевод/реконструкция различимы |
| EvidenceLink | claim_ref, evidence_ref, context_ref, relation, reviewer | SUPPORT/REFUTE/UNCLEAR; связь не доказывает истину |
| ProcessRun | operation, inputs, config_ref, state, attempt, correlation_id | повтор — отдельная попытка; квитанция на успешный шаг |
| ReviewDecision | subject_ref, criterion_refs, reviewer, verdict, defect_refs | автор не единственный приёмщик |
| QualificationReceipt | config_fingerprint, scope, valid_until, test_snapshot, gate_results | неприменим к другой конфигурации |
| ReleaseManifest | artifact_refs, qualification_ref, destination, policy_ref | выдача только при действующих правах и подтверждениях |
| RevocationReceipt | target_ref, impact_refs, reason, actor, time | блокировка до анализа; история остаётся |
| AccessPolicy | subject, action, scope, validity, constraints | deny/unknown блокируют чтение и выдачу |
| ExpertMandate | actor_ref, role, method_ref, scope, expiry, conflict | persona не квалификация |
### Связи

Методическое основание раздела: [^SA-K][^SA-P]. Конкретные правила ALINA являются проектной адаптацией и проверяются по исходным паспортам и RTM.

```mermaid
erDiagram
 INTAKE_EVENT }o--|| CONTENT_OBJECT : refers
 SOURCE_VERSION }o--o{ CONTENT_OBJECT : represents
 SOURCE_VERSION ||--o{ CONTENT_BLOCK : locates
 CONTENT_BLOCK ||--o{ EVIDENCE : anchors
 CLAIM ||--o{ EVIDENCE_LINK : assessed
 EVIDENCE ||--o{ EVIDENCE_LINK : cited
 CLAIM ||--o{ REVIEW_DECISION : reviewed
 QUALIFICATION_RECEIPT ||--o{ RELEASE_MANIFEST : authorizes
```
Полная концептуальная модель и WEMI — BA-19. Неизвестные библиографические связи не заполнять предполагаемыми значениями.
## SA-03. Поведение

Методическое основание раздела: [^SA-F][^SA-N]. Конкретные правила ALINA являются проектной адаптацией и проверяются по исходным паспортам и RTM.

```mermaid
stateDiagram-v2
 [*] --> QUEUED
 QUEUED --> BLOCKED: denied or unknown
 QUEUED --> RUNNING: allowed
 RUNNING --> REVIEW_REQUIRED: ambiguous
 RUNNING --> FAILED: execution failure
 RUNNING --> COMMITTING: result
 COMMITTING --> DONE: receipt persisted
 COMMITTING --> FAILED: receipt unavailable
 DONE --> [*]
 FAILED --> [*]
 BLOCKED --> [*]
 REVIEW_REQUIRED --> [*]
```
Это состояние попытки, не статус знания, квалификации или выдачи. Новая попытка с новым run ID; нельзя переписать прежний исход. DONE только после долговечной проверяемой квитанции. Отзыв меняет доступность выпуска, не историю попытки.
```mermaid
sequenceDiagram
 participant C as Потребитель
 participant P as Контроль политики
 participant R as Реестр
 participant E as Исполнитель
 C->>P: мандат, цель, scope
 alt Запрет или неизвестность
 P-->>C: BLOCKED
 else Допуск
 P->>R: зарегистрировать попытку
 R->>E: допустимое задание
 E->>R: результат, evidence
 R->>P: повторная проверка scope
 P-->>R: разрешено или блокировка
 R-->>C: квитанция или отказ
 end
```
## SA-04. Логические интерфейсы

Методическое основание раздела: [^SA-G][^SA-K]. Конкретные правила ALINA являются проектной адаптацией и проверяются по исходным паспортам и RTM.

Операции ниже задают семантику, не выбор HTTP/очереди; при реализации API зафиксировать OpenAPI/JSON Schema и версии. Запрос: operation, schema_version, request_id, idempotency_key, actor_id (проверенный контекст вне пользовательского payload), scope_id, purpose, input_refs[], config_ref, budget, deadline. Ответ: run_id, status, result_refs[], receipt_ref (обязателен для DONE), error_code, retryable, correlation_id. Запрещённые метаданные не включаются в ответ. 
| Operation | Вход → выход | Ошибки / правило |
|---|---|---|
| intake | authorized source + delivery_key → object, event | ACCESS_DENIED, SOURCE_CHANGED, KEY_CONFLICT |
| identify | object_ref → passport | UNKNOWN_METADATA, REVIEW_REQUIRED |
| plan | task+capabilities+budget → plan | NO_ALLOWED_TOOL, LIMIT |
| restore/translate/visual | source_version+plan → representation/evidence | UNSUPPORTED, ALIGNMENT_UNKNOWN |
| extract | block_refs+context → candidate claims | INVALID_LOCATOR, INSUFFICIENT_EVIDENCE |
| argue/compare | claims+mandates+protocol → dossier | CONFLICT, PLAN_ONLY |
| derive | accepted sources → candidate artifact | REVOKED_DEPENDENCY |
| review | artifact+criteria+reviewer → decision | INDEPENDENCE_FAIL |
| qualify | config+held-out protocol → qualification | SECURITY_FAIL, TEST_LEAK |
| release | manifest+destination → receipt | ACCESS_DENIED, REVOKED, EXPIRED |
| revoke | target+reason → impact receipt | немедленная блокировка затронутой выдачи; невозможность анализа не открывает доступ |
| engineer_package | profile+corpus+config → candidate package | не выдавать квалификацию самостоятельно |
Повтор одной операции с тем же ключом и эквивалентным запросом возвращает исходную запись; изменение payload — конфликт; повтор исполнения после сбоя — новая попытка с причинной ссылкой. Лимиты и таймауты обязательны, численные значения SA-06. 
## Обоснование

Методическое основание раздела: [^SA-G][^SA-K][^SA-P]. Конкретные правила ALINA являются проектной адаптацией и проверяются по исходным паспортам и RTM.

ГОСТ 34.602-2020 п.4.6.1–4.6.3.2, PDF5–6/печ.3–4 (проверено); W3C PROV-DM §2.1.2 (SA-00). Альтернативы плоский JSON без ссылок и единственный статус отвергнуты из-за утраты доказательств и смешения полномочий. Проверки: SYS-VC в SA-01; точные схемы всех 64 типов и полный transition table остаются OPEN.

## Библиографические сноски к тексту
Ссылки означают методическое основание, не подтверждение реализации или дословное требование источника. Локаторы проверенных фрагментов указаны отдельно; результаты ALINA не выводятся из опубликованных результатов других систем.

[^SA-G]: ГОСТ 34.602-2020. Техническое задание на создание автоматизированной системы. П. 4.4, 4.6.1–4.6.3.2, печ. с. 3–4, PDF с. 5–6 (текст проверен). [Росстандарт](https://protect.gost.ru/gost/details/5876f733-ee91-431a-8cb6-9e02ea2436ac); [экземпляр](https://chatgpt.com/library?file_id=libfile_a3620db1f84c8191b11fc860d78cd311&account_id=personal).

[^SA-K]: Kleppmann M. Designing Data-Intensive Applications. O’Reilly, 2017. [Гл. 2, Data Models and Query Languages](https://www.oreilly.com/library/view/designing-data-intensive-applications/9781491903063/ch02.html), [гл. 7, Transactions](https://www.oreilly.com/library/view/designing-data-intensive-applications/9781491903063/ch07.html). Проверены доступные фрагменты/оглавления; не полный текст. Конкретные инварианты ALINA — проектные.

[^SA-P]: W3C. PROV-DM: The PROV Data Model, 2013, [§2.1.2 Derivation](https://www.w3.org/TR/prov-dm/#concept-derivation). Происхождение производных сущностей, не истинность утверждений.

[^SA-F]: Fowler M. UML Distilled. 3rd ed., Addison-Wesley, 2003. [Страница автора](https://martinfowler.com/books/uml.html), [раздел о диаграммах последовательности у издателя](https://www.informit.com/articles/article.aspx?p=169507). Проверены описание и доступный раздел; номера страниц не установлены; Mermaid не формальная UML.

[^SA-N]: NASA Systems Engineering Handbook. SP-2016-6105 Rev. 2, 2016, [§2.4](https://science.nasa.gov/wp-content/uploads/2023/04/nasa_systems_engineering_handbook_0.pdf#page=21), [Appendix C, Requirement Verification Matrix](https://www.nasa.gov/reference/system-engineering-handbook-appendix/). Различие V&V; трассировка проверки.


## SA-KB-02 — Логическая модель KBVersion, AgentBinding, Prompt/RAG и интерфейсы (07.12.2026)

**Существующие D52–D59 остаются неизменными.** Добавляем проектные логические типы, не утверждая физическую DDL:

| Тип | Обязательные поля | Отношения / ограничения |
|---|---|---|
| KB | kb_id, tenant, owner, purpose | 1:N KBVersion |
| KBVersion | kb_id, version, manifest_hash, corpus_revision, graph_revision, index_revision, status, policy_ref, reviewed_by, revoked_at | Только approved manifest доступен через scoped retrieval |
| KBSourceMember | kb_version, source_id, edition, fragment_refs, rights_snapshot | версии источников не сливаются |
| ClaimEvidenceLink | claim_id, source_fragment_id, locator, verification_status, acl_lineage | claim без источника не получает VERIFIED |
| AgentBinding | agent_id, principal_id, tenant, kb_version, authorized_scope, purpose, valid_until | principal+scope+version checked at query |
| AgentDesignManifest | agent_id, kb_version, D52 PromptVersion, D54 RetrievalManifest, model_revision, D59 AccessPolicy, D57 EvidencePassport | все версии и хеши совместимы |
| RevocationRecord | kb_version/source_id, actor, reason, revoked_at, affected_artifacts | revoke prevents read before reindex |

**Логические интерфейсы (предложения, не реализованные API):** create candidate → review → publish → bind Agent → query scoped KB → revoke. В каждом вызове: trace_id, principal, policy revision, schema_version, precondition and standardized denial. Auth от пользователя/агента проверяется отдельно от документа/промпта.

**Поведение:** CANDIDATE → REVIEW_REQUIRED → APPROVED → PUBLISHED → DEPRECATED/REVOKED. Запрещены автоматические CANDIDATE→PUBLISHED и REVOKED→PUBLISHED. Новая версия публикуется отдельным manifest и evidence; частично доступный граф не раскрывает закрытые смежные узлы. Метрики и exact error codes согласовываются при OpenAPI.

**Ссылки на основания:** W3C PROV-DM, [§2–5](https://www.w3.org/TR/prov-dm/) — метод отслеживания сущностей/действий/агентов; актуальные поля и кардинальности — ALINA design proposal. [RTM и полный пакет](ALINA_KB_REQUIREMENTS_END_TO_END_v0.1.md).

## Дополнение 24.12.2026 — ALN-UR-DOC-001

**[Открыть новый инженерный пакет чтения документов](document-reader/README.md)**: полная декомпозиция BP-01.01–06 в 18 блоков, 13 P0, 5 P1/P2. Изменение проектное, не утверждённая новая редакция BPMN/DMN, НЕ_РЕАЛИЗОВАНО. Старые схемы и evidence сохраняются.
 
- [Бизнес-схема](document-reader/01_BUSINESS_PROCESS.md) → [SA контракты](document-reader/03_SYSTEM_ANALYSIS.md) → [компоненты и последовательность](document-reader/04_ARCHITECTURE.md).
- [Паспорта компонентов](document-reader/README.md#реестр-блоков), [RTM](document-reader/RTM.csv), [ADR](document-reader/06_DECISIONS.md), [испытания](document-reader/07_EVALUATION.md), [дневник](document-reader/09_DIARY.md). 
Добавлены логические типы Reader: ContentObject, UnitInventory, ExtractionResult, ContentBlock, CoverageMap, RepresentationDraft/Receipt, ошибки и API draft. Определения: [SA Reader](document-reader/03_SYSTEM_ANALYSIS.md).
