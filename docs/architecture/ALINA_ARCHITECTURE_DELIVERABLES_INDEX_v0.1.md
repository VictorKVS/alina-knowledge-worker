# ALINA-ADD-INDEX-001 — Реестр архитектурных схем, контрактов и испытаний

**Актуальный порядок проектирования:** [Том 00 — План и методология разработки](../00_DEVELOPMENT_PLAN.md). Он имеет приоритет над прежним порядком выпуска ниже; ADR и предварительные схемы/контракты разрабатываются итерационно с начала, а не после завершения схем. Исторические записи сохраняются.


Дата 2026-12-06 · v0.1 · DRAFT. Проектируем всю ALINA-Аналитик FULL, реализуем MVP OTUS как часть полной архитектуры. Наличие файла не подтверждает проверку нотации, реализацию или квалификацию.

## Комплект выдачи

| ID | Артефакт | Нотация / формат | FULL / MVP | Статус |
|---|---|---|---|---|
| ADD-01 | Системный контекст | C4 L1 | FULL + MVP overlay | TODO |
| ADD-02 | Контейнерная архитектура, Control/Data Plane | C4 L2 | FULL + MVP | TODO |
| ADD-03 | Функциональная декомпозиция A-0, A0 и формальные узлы A1–A4 (включающие CAP-A1–CAP-A8) | SVG IDEF0-candidate + JSON ICOM + обзорная Mermaid-карта | FULL | DRAFT: 6 SVG (A-0/A0 + 4 child), структурные ICOM совпадают; visual/semantic validation TODO |
| ADD-04 | Бизнес-процессы | BPMN 2.0 XML | FULL | PR #8 DRAFT, NOT_QUALIFIED |
| ADD-05 | Таблицы решений | DMN/FEEL | FULL | PR #8 DRAFT, NOT_QUALIFIED |
| ADD-06 | Архитектура компонентов | C4 L3, UML Component | FULL/MVP | TODO |
| ADD-07 | Интерфейсы реализации | C4 L4, UML Class, OpenAPI/JSON Schema | MVP detailed | TODO |
| ADD-08 | Диаграммы взаимодействия, success/deny/error | UML Sequence | FULL/MVP | TODO |
| ADD-09 | Потоки данных, внешние и внутренние границы доверия | DFD L0/L1 | FULL/MVP | TODO |
| ADD-10 | Доказательная модель, граф, права, история | ER + Graph Schema | FULL/MVP | TODO |
| ADD-11 | Состояния агента, retry, checkpoint | UML State Machine/Activity | MVP | TODO |
| ADD-12 | Развёртывание, GPU, DMZ/Internal, секреты | Deployment | FULL/MVP | TODO |
| ADD-13 | Межблочные взаимодействия и ошибки | OpenAPI, JSON Schema, Event Schema | FULL/MVP | TODO |
| ADD-14 | Безопасность и нормативные требования | DFD/STRIDE, ACL, GIS applicability | FULL/MVP | TODO |
| ADD-15 | Архитектурные решения | ADR + сравнение альтернатив | FULL/MVP | REGISTER PROPOSED |
| ADD-16 | Паспорт каждого блока, I/O и приёмка | паспорт + контракт + TEST | FULL/MVP | TEMPLATE DRAFT |
| ADD-17 | Программа и методика испытаний | ПМИ / test fixtures / evidence | MVP | TODO |
| ADD-18 | Нагрузка и экономические расчёты | Benchmark protocol / TCO | FULL/MVP | TODO |
| ADD-19 | Матрица прослеживаемости и audit | RTM + citation/evidence register | FULL/MVP | TODO |

## Обязательные свойства каждого блока

Для любого блока обязаны быть определены: (1) функция, владелец и ID; (2) I — вход, C — управляющие правила, O — выход, M — исполнительные механизмы; (3) producer/consumer; (4) формат и версия контракта данных; (5) порядок алгоритма с научными сносками непосредственно по месту; (6) состояния, ошибки, повторения и запреты; (7) контроль доступа, provenance, аудит; (8) тест и ожидаемый oracle; (9) дата/версия и статус review.

## Порядок выпуска

AR-00/01: контекст, Capability Map и ICOM. Затем C4 L1/L2, детальные блоки C4 L3/L4, ER/DFD/Graph Schema, UML Sequence/State, Deployment, OpenAPI, угрозы/ГИС, ADR, ПМИ/нагрузка, полный RTM и архитектурная экспертиза. Предыдущие схемы PR #8 используются как исходные DRAFT, а не как автоматически согласованные.

## Правила научных сносок

[Реестр литературы](ALINA_ARCHITECTURE_SOURCES_REGISTER_v0.1.md), [Регламент цитирования](ALINA_CITATION_POLICY_v0.1.md). Ссылка должна стоять рядом с конкретным решением, алгоритмом, формулой или мерой. Проверенная короткая цитата — только из прочитанного первоисточника с точным локатором. Для C4 применяем метод [Simon Brown](https://c4model.com/); BPMN/DMN проверяем по официальным версиям [OMG BPMN](https://www.omg.org/spec/BPMN/2.0.2/) и [OMG DMN](https://www.omg.org/spec/DMN/1.5/). Mermaid-flowchart НЕ считается формальной IDEF0, BPMN или UML моделью.

## Критерий готовности

Каждый важный блок прослеживается по цепочке: OTUS/Product-REQ → бизнес-процесс → функциональный узел → компонент C4 → схема данных/API → ADR и методы → TEST → EVIDENCE → решение человека. Все не созданные или непроверенные файлы остаются TODO/NOT_QUALIFIED.

### Дополнение AR-01: дочерние листы и контроль интерфейсов

[Контекст A-0 / родитель A0](ALINA_IDEF0_A-0_A0_SPEC_v0.1.md) → [реестр дочерних A1–A4](ALINA_IDEF0_CHILDREN_A1_A4_v0.1.json) → [A1](diagrams/IDEF0_A1_ALINA_FULL_v0.1.svg) · [A2](diagrams/IDEF0_A2_ALINA_FULL_v0.1.svg) · [A3](diagrams/IDEF0_A3_ALINA_FULL_v0.1.svg) · [A4](diagrams/IDEF0_A4_ALINA_FULL_v0.1.svg).

**Статус:** ICOM field-set parent/child matched in automated structural check; syntax, semantics, arrow routing and process completeness are not independently validated. CAP-A1–CAP-A8 remain stable business capabilities, distinct from IDEF0 A1–A4.


### ALINA KB Producer / Security — новое архитектурное ограничение
Добавлен [ALINA-KB-SEC-001](ALINA_KNOWLEDGE_BASE_SECURITY_ARCHITECTURE_v0.1.md): ALINA выступает как **инженер и издатель баз знаний для агентов**, а не только пользователь GraphRAG. Обязательны модель жизненного цикла KB, ACL на производные сущности, versioned KB manifests, binding агентов к scoped KB, отзыв доступа и negative tests. Для C4 нового логического контейнера `kb` необходимо довести до валидированных схем L2/L3, DFD trust zones, ER, API и ПМИ. Все эти представления сохраняют статус TODO/NOT_QUALIFIED до проверки.

### Agent Prompt + RAG Design — обязательный дополнительный выход ALINA

Архитектура полного продукта включает три связных управляемых продукта: 1) Published KB, 2) PromptTemplateVersion, 3) RAGProfileVersion — вместе с AgentPolicy, model/version и EvidenceReport они образуют `AgentDesignManifest`. [Паспорт, безопасность, тесты](ALINA_AGENT_PROMPT_RAG_DESIGN_v0.1.md).

Обязательные схемы на будущих AR-04/07/08/09/12: C4 L3 Agent Designer, UML State approval/revocation, UML Sequence build/evaluate/release, DFD boundaries, schema KB/Prompt/RAG/Manifest, тесты версий, ACL, injection и AB GraphRAG vs vector baseline. Текущий статус только DRAFT, без готовых JSON Schema, CLI-render и runtime evidence.


### BA/SA acceptance → C4: сквозное создание KB (07.12.2026)

[Матрица бизнес- и системного анализа → архитектура → ПМИ](ALINA_KB_BA_SA_ARCH_TRACE_v0.1.md) добавлена как обязательный вход архитектурного review. Новые BR-KB/SYS-KB имеют статус **PROPOSED**; исходные BR-21-19/SYS-G19 и процессы I01–I16 не заменяются. Каждая схема KB должна быть связана с approved business objective, exact data producer/consumer, service principal, source ACL, revision, review decision и отрицательными тестами.

**Не путать:** evidence graph ≠ published KB; published KB ≠ approved agent configuration; approved Prompt/RAG ≠ запущенная/проверенная production система. Все промежуточные стадии имеют собственные паспорта и gate.


### SOURCE BASELINE 07.12.2026 — новая обязательная часть всех архитектурных чертежей

Для любой схемы (C4, IDEF0, DFD, ER, BPMN/DMN, Deployment) требуется SOURCE паспорт из четырех треков: [OTUS 01–31](ALINA_OTUS_01_31_SOURCE_TRACE_v0.1.md) · [книги и алгоритмы](ALINA_LITERATURE_ALGORITHM_TRACE_v0.1.md) · [ГОСТ/ГИС/КИИ/ПДн](ALINA_RU_GIS_KII_PDN_GOST_REQUIREMENTS_v0.1.md) · [библиографический реестр](ALINA_ARCHITECTURE_SOURCES_REGISTER_v0.1.md). Каждая проверяемая норма и научный алгоритм — ссылка непосредственно возле модельного элемента/решения, а также точный locator/version/дата применимости в RTM.

Отдельный status gate: `INVENTORIED`, `SOURCE_READ`, `CLAUSE_VERIFIED`, `APPLICABILITY_DECIDED`, `ARCH_MAPPED`, `TEST_DESIGNED`, `EVIDENCE_PASSED`. До полного доказательного следа архитектура DRAFT; регистрацию источника нельзя считать выполнением стандарта.



### Новые инженерные материалы по программе реализации и масштабированию

1. [FATHER-ALINA-ENGINEERING-MASTER-PLAN](FATHER_ALINA_ENGINEERING_MASTER_PLAN_v0.1.md) — тома 0–9, фазы P0–P8, размещение и самостоятельные критерии архитектора/заказчика.
2. [ALINA-PROGRAM-DESIGN](ALINA_PROGRAM_BLOCKS_AND_BUILD_PLAN_v0.1.md) — 22 логических блока, модульные Python-пакеты/протоколы, security/qualification contracts.
3. [ALINA-CAPACITY-ECONOMICS](ALINA_CAPACITY_ECONOMICS_v0.1.md) — 8 классов нагрузки, 4 числовых примера, 5 фаз размещения, TCO, нагрузочный урок OTUS 10k API RPS.
4. [Расчётный Python-инструмент](../../tools/architecture/capacity_model.py), [JSON допущений](models/capacity_scenarios_v0.1.json), [проектные unit-тесты](../../tests/architecture/test_capacity_model.py). Структурные математические формулы перепроверены, но запуск pytest/CI и benchmark НЕ выполнены.

**Gate на будущие block паспорта:** каждый CMP-01…CMP-22 обязан иметь ссылку на CAP/IDEF0/C4/REQ, реальные входы/выходы и test ID, затем алгоритмические и экономические ограничения. Исходный блоковый реестр пока не является контрактом на написание каждого файла реализации.


### Новая обязательная составляющая каждого артефакта — история аргументов FATHER

[Регламент истории и доказательств](FATHER_ARCHITECTURE_HISTORY_AND_EVIDENCE_STANDARD_v0.1.md) и [рабочий пример расчёта OTUS](FATHER_ARCHITECT_DECISION_CALC_EXAMPLE_v0.1.md). Помимо схемы, контракта и ПМИ, теперь обязательно включать историю постановки/изменений, рассмотренные альтернативы, ADR, формулы с единицами и допущениями, привязанные цитаты/источники, ресурсную и экономическую оценку, тесты и экспертное решение.

Для каждого ADD/CMP обязателен флаг `DOC-HIST-001 = VERIFIED | INCOMPLETE | NOT_APPLICABLE_JUSTIFIED`; начальный статус ранее созданных чертежей `INCOMPLETE` до реальной аудиторской сверки. Формальная compliance по ГОСТ и ГИС/КИИ/ПДн определяется отдельно по актуальным нормам.


### Полные архитектурные досье компонентов FATHER (07.12.2026)

[Матрица заданий для CMP-01…CMP-22](FATHER_ALL_22_COMPONENTS_DETAILED_EXECUTION_v0.1.md), отдельные подробные черновики [CMP-02 IAM](FATHER_CMP02_IAM_POLICY_ARCHITECT_DECISION_v0.1.md), [CMP-14 KB](FATHER_CMP14_KB_LIFECYCLE_ARCHITECT_DECISION_v0.1.md), [CMP-08/09 GraphRAG](FATHER_CMP08_09_GRAPHRAG_ARCHITECT_DECISION_v0.1.md), [CMP-11/12 Agent Designer](FATHER_CMP11_12_PROMPT_RAG_DESIGNER_ARCHITECT_DECISION_v0.1.md). Для остальных CMP полный блоковый паспорт остаётся TODO.

Каждое досье подчиняется FATHER-DOC-HIST и имеет собственные принятые альтернативы (пока только PROPOSED), сценарии безопасности и ПМИ, формулы и расчётную спецификацию, но не содержит результатов выполнения тестов. [Проверка структуры](../../tests/architecture/test_father_design_dossiers.py) добавлена как код, CI NOT_RUN.


### AR-04 / Review Handoff — документы сформированы для предварительной экспертизы

[C4 L3 + DFD/UML/ER/Deployment](FATHER_ALINA_L3_SEQUENCE_DFD_ER_DEPLOYMENT_v0.1.md); [общие JSON Schema](contracts/alina-core-draft.schema.json); [OpenAPI 3.1](contracts/alina-architecture.openapi.yaml); [ADR package](FATHER_ALINA_ADR_DECISIONS_BUNDLE_v0.1.md); [архитектурная матрица/блокеры](FATHER_ALINA_ARCHITECTURE_REVIEW_HANDOFF_v0.1.md). Сверка исходных данных: 28 L3 components, 6 C4 L3 views, 14 JSON definitions, 7 OpenAPI operations, 8 ADR — structural check via GitHub data. YAML/JSON Schema validator and Structurizr CLI NOT_RUN, security/benchmark/functional tests NOT_RUN. **Готовность — к предварительному архитектурному review, не к промышленной приёмке.**


### Готовность архитектурных моделей к технической проверке: фактическое CI свидетельство

[Результат CI 07.12.2026](FATHER_ARCHITECTURE_CI_EVIDENCE_20261207.md): 25 Python-тестов прошли, схема OpenAPI 3.1 валидна с 14 JSON definitions, официальный Structurizr 2026.09.19-noble успешно проверил DSL. Выполнено на commit `d9b2022a34de1ac58e3d62b451fd98de9532970c` в [run 47846405142](https://github.com/VictorKVS/alina-knowledge-worker/actions/runs/47846405142). Это заменяет устаревшую отметку NOT_RUN **только для этих конкретных проверок**; визуальное согласование, runtime tests, российская нормативная применимость и capacity measurements остаются NOT_RUN/PENDING.


### Проверка 07.12.2026 — экспорт всех C4 и семантика KB/Agent contracts

[Протокол II](FATHER_ARCHITECTURE_CI_EVIDENCE_20261207_02.md) — 10/10 экспортированных Mermaid схем, [артефакт GitHub](https://github.com/VictorKVS/alina-knowledge-worker/actions/runs/47847159476/artifacts/16070054182); [протокол III](FATHER_ARCHITECTURE_CI_EVIDENCE_20261207_03.md) — 44/44 тестов, семантические ограничения KB/Prompt/RAG/AgentBinding, референсный контракт на Python и OpenAPI. Изменения находятся в [каноническом JSON Schema](contracts/alina-core-draft.schema.json), [эталонном валидаторе](../../tools/architecture/validate_agent_design_contract.py), [тестах](../../tests/architecture/test_agent_design_reference_contract.py) и CI. Всё ещё REQUIRED: визуальный review C4, проверки смыслового соответствия, настоящая реализация и независимая квалификация.
