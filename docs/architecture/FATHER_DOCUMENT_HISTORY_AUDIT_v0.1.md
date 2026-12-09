# FATHER-DOC-HIST-AUDIT-001 — Первичная ведомость документальной полноты
**2026-12-07 · DRAFT / RETROSPECTIVE AUDIT REQUIRED.** Регламент: [FATHER-ARCH-DESIGN-HISTORY-001](FATHER_ARCHITECTURE_HISTORY_AND_EVIDENCE_STANDARD_v0.1.md). Наличие ссылки на стандарт не означает, что документ ему соответствует.

| Документ | История решения | Источники и цитаты | Расчёты/экономика | Испытания | Итог |
|---|---|---|---|---|---|
| Workplan AR-00–14 | правило и история требований | частичные проверенные ссылки | в дочерних документах | independent review отсутствует | INCOMPLETE |
| IDEF0 A-0/A0/A1–A4 | не у каждого блока | FIPS 183 исторический | условия N/A требуют оформления | formal validation pending | INCOMPLETE |
| C4 L1/L2 DSL | мотивировка в паспорте | Brown/Gough фрагменты | модель resources/TCO отдельно | official CLI validation pending | INCOMPLETE |
| Prompt/RAG/KB | постановка и альтернативы | abstracts/PROV частично | профили бюджета TBD | тесты NOT_RUN | INCOMPLETE |
| CMP-01..22 | только реестр | точные локаторы TODO | бюджеты per-component TODO | schemas/TEST TODO | INCOMPLETE |
| Capacity/Economics | гипотезы и альтернативы | курс — производная карта, научные ссылки | формулы и условные сценарии; цены неизвестны | benchmarks NOT_RUN | INCOMPLETE |
| Worked CALC-001 | история предложения + 4 варианта | OTUS derived pack и Little (1961) | единицы и формулы присутствуют | проверена арифметика; нагрузка NOT_RUN | EXAMPLE DRAFT |

## Дополнение бизнес- и системного анализа PR #8
BRD/SRS/RTM содержат новое правило истории и цитирования. Каждый прежний BR/SYS ещё должен пройти ретроспективное восстановление подлинной аргументации. При недостатке сведений: RECONSTRUCTED_FROM_AVAILABLE_EVIDENCE и точный источник; запрещено имитировать прошлые решения.

## Контрольные поля отдельного блока
- HISTORY: UNRECORDED / PARTIAL / DOCUMENTED / REVIEWED; триггер, дата, автор и предыдущий ADR.
- SOURCE: INVENTORIED / EXACT_LOCATOR_VERIFIED / APPLICABILITY_VERIFIED.
- CALC: N_A_JUSTIFIED / DERIVED_UNTESTED / COMPUTED_TESTED / MEASURED.
- DECISION: PROPOSED / REVIEW_REQUIRED / APPROVED / REJECTED / SUPERSEDED.
- IMPLEMENTATION: NOT_STARTED / CODED / TESTED / QUALIFIED.
- ECONOMICS: NO_INPUTS / PARAMETRIC / QUOTED / MEASURED / REVIEWED.

## Последовательность аудита
1. Получить оригиналы OTUS, книг и актуальных пунктов ГОСТ/ГИС/КИИ/ПДн.
2. Первыми разработать полные истории CMP-02 (IAM), CMP-14 (KB Lifecycle), CMP-08/09 (GraphRAG), CMP-11/12 (Prompt/RAG).
3. Для каждого — отдельные history, ADR, calculation, source and API/data/qualification contracts.
4. Для DEP-0..4 — раздельные throughput, GPU, availability, risk, CAPEX/OPEX/TCO по измеренным данным.
5. Не переводить ни один артефакт в APPROVED без owner/security/QA review и evidence.


## Актуализация 07.12.2026 — досье критических блоков

Начальные подробные истории и архитектурные аргументы добавлены в [CMP-02 IAM](FATHER_CMP02_IAM_POLICY_ARCHITECT_DECISION_v0.1.md), [CMP-14 KB](FATHER_CMP14_KB_LIFECYCLE_ARCHITECT_DECISION_v0.1.md), [CMP-08/09 retrieval](FATHER_CMP08_09_GRAPHRAG_ARCHITECT_DECISION_v0.1.md), [CMP-11/12 designer](FATHER_CMP11_12_PROMPT_RAG_DESIGNER_ARCHITECT_DECISION_v0.1.md). Эти документы содержат 11 одинаковых разделов, конкретные альтернативы, I/O и алгоритм, CALC-ID, scale/placement/economics и неисполненные тесты. Статус по текущему gate: `DRAFT, DOCUMENTED_CANDIDATE, EVIDENCE_INCOMPLETE`. Точные страницы части источников, численные исходные данные и экспертиза отсутствуют. Полный реестр 22 программных задач: [матрица](FATHER_ALL_22_COMPONENTS_DETAILED_EXECUTION_v0.1.md). 


## Актуализация: комплект передан на PRE-REVIEW (07.12.2026)

Созданы [шесть C4 L3 представлений и UML/DFD/ER/Deployment](FATHER_ALINA_L3_SEQUENCE_DFD_ER_DEPLOYMENT_v0.1.md), [14 JSON контрактов](contracts/alina-core-draft.schema.json), [OpenAPI](contracts/alina-architecture.openapi.yaml), [8 ADR](FATHER_ALINA_ADR_DECISIONS_BUNDLE_v0.1.md), [ведомость приёмки](FATHER_ALINA_ARCHITECTURE_REVIEW_HANDOFF_v0.1.md). Выполнена только структурная сверка связности локальных ссылок и названий схем. Статус документации COMPONENT MODEL DRAFT / PRE-REVIEW, все нерешённые вопросы AR-BLOCK-01…10 остаются в силе. Для полного «завершено архитектором» не хватает оригинальных источников, machine rendering/schema validation, измерений и подписанного решения.


## Первое квалифицированное изменение статуса части evidence (07.12.2026)

Источник: [CI evidence](FATHER_ARCHITECTURE_CI_EVIDENCE_20261207.md). C4 DSL получает `CLI_VALIDATED`, JSON Schema/OpenAPI `SYNTAX_VALIDATED`, 25 структурных/unit тестов — `PASS` для commit d9b2022a. Полная история ошибок сохранена: два failed, один successful workflow. Включение этих статусов не делает архитектуру APPROVED. Визуальная/семантическая проверка моделей, ACL runtime и расчёты оборудования по-прежнему заблокированы.


## Актуализация 07.12.2026 — ADR проверяемости C4 и контрактов

Сохранена история последовательных успешных CI: 25 tests и initial validation → 10 экспортированных C4 (run 47847159476) → 31 tests на JSON Schema lifecycle (run 47847437542) → **44 tests** на KB/Agent semantic contract (run 47847801523). Все тесты относятся к *структуре, алгоритмической согласованности и модели*, не к правам в запущенном сервисе. Подробные evidence logs: [02](FATHER_ARCHITECTURE_CI_EVIDENCE_20261207_02.md), [03](FATHER_ARCHITECTURE_CI_EVIDENCE_20261207_03.md). Для каждого тестового этапа есть commit SHA в протоколе и ссылка на фактический GitHub Action.
