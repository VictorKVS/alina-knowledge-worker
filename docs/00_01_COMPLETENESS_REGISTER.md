# 00.1 — Ведомость комплектности ALINA
08.12.2026 | DRAFT INVENTORY | PR10 architecture branch. Источник: список изменённых файлов PR10, 77 путей. Это не полное дерево репозитория; наличие имени не означает прочтение или приёмку. PR8 и неизменённые файлы подлежат отдельной сверке.

## Приёмка тома 00 (предлагаемый baseline, 10 позиций)
| ID | Результат | Статус | Основание / следующее действие |
|---|---|---|---|
| V00-01 | Методология и порядок | OWNER_ACCEPTED | [План](00_DEVELOPMENT_PLAN.md), решение владельца 08.12 |
| V00-02 | Структура 15 томов | OWNER_ACCEPTED | План §2 |
| V00-03 | Шаблон ADR | OWNER_ACCEPTED | План §3 |
| V00-04 | Комплект блока и схемы | OWNER_ACCEPTED | План §§4–5; визуальная проверка отдельно |
| V00-05 | API/ИБ и test-first | OWNER_ACCEPTED | План §§6–7 |
| V00-06 | Панель и формула | OWNER_ACCEPTED | План §0, решение владельца |
| V00-07 | Точка входа README | VERIFIED_PRESENT | [README](../README.md), commit 4f86e381 |
| V00-08 | Полная ведомость документов | OPEN | PR10 список получен; PR8 и всё дерево не сверены |
| V00-09 | Реестр 22 CMP и внутренних блоков × 25 | OPEN | Требуется поэлементная сверка и N/A |
| V00-10 | Согласование ведомости и независимое ревью | OPEN | Владелец/QA, версии и критерии |

6/10 позиций имеют основание принятия владельцем, одна подтверждена по наличию, три открыты. До согласования знаменателя и приёмки V00-07 официальный процент не выставлять. Рабочий показатель принятия 60% по предложенному baseline, не квалификация. 

## Первичная карта документов
### Том 00
- [README.md](../README.md) — INVENTORIED, проверка полноты OPEN
- [docs/00_DEVELOPMENT_PLAN.md](../docs/00_DEVELOPMENT_PLAN.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/ALINA_ARCHITECTURE_DELIVERABLES_INDEX_v0.1.md](../docs/architecture/ALINA_ARCHITECTURE_DELIVERABLES_INDEX_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/ALINA_ARCHITECTURE_WORKPLAN_v0.1.md](../docs/architecture/ALINA_ARCHITECTURE_WORKPLAN_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/FATHER_ALINA_ENGINEERING_MASTER_PLAN_v0.1.md](../docs/architecture/FATHER_ALINA_ENGINEERING_MASTER_PLAN_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/FATHER_ARCHITECTURE_HISTORY_AND_EVIDENCE_STANDARD_v0.1.md](../docs/architecture/FATHER_ARCHITECTURE_HISTORY_AND_EVIDENCE_STANDARD_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/FATHER_DOCUMENT_HISTORY_AUDIT_v0.1.md](../docs/architecture/FATHER_DOCUMENT_HISTORY_AUDIT_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/FATHER_SOFTWARE_ENGINEERING_STANDARD_v1.0.md](../docs/architecture/FATHER_SOFTWARE_ENGINEERING_STANDARD_v1.0.md) — INVENTORIED, проверка полноты OPEN

### Том 05
- [docs/architecture/ALINA_ARCHITECTURE_SOURCES_REGISTER_v0.1.md](../docs/architecture/ALINA_ARCHITECTURE_SOURCES_REGISTER_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/ALINA_C4_LITERATURE_AND_QUALITY_v0.1.md](../docs/architecture/ALINA_C4_LITERATURE_AND_QUALITY_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/ALINA_CAPACITY_ECONOMICS_v0.1.md](../docs/architecture/ALINA_CAPACITY_ECONOMICS_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/ALINA_CITATION_POLICY_v0.1.md](../docs/architecture/ALINA_CITATION_POLICY_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/ALINA_LITERATURE_ALGORITHM_TRACE_v0.1.md](../docs/architecture/ALINA_LITERATURE_ALGORITHM_TRACE_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/FATHER_ALINA_ADR_DECISIONS_BUNDLE_v0.1.md](../docs/architecture/FATHER_ALINA_ADR_DECISIONS_BUNDLE_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/FATHER_ARCHITECT_DECISION_CALC_EXAMPLE_v0.1.md](../docs/architecture/FATHER_ARCHITECT_DECISION_CALC_EXAMPLE_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/FATHER_CMP02_IAM_POLICY_ARCHITECT_DECISION_v0.1.md](../docs/architecture/FATHER_CMP02_IAM_POLICY_ARCHITECT_DECISION_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/FATHER_CMP08_09_GRAPHRAG_ARCHITECT_DECISION_v0.1.md](../docs/architecture/FATHER_CMP08_09_GRAPHRAG_ARCHITECT_DECISION_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/FATHER_CMP11_12_PROMPT_RAG_DESIGNER_ARCHITECT_DECISION_v0.1.md](../docs/architecture/FATHER_CMP11_12_PROMPT_RAG_DESIGNER_ARCHITECT_DECISION_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/FATHER_CMP14_KB_LIFECYCLE_ARCHITECT_DECISION_v0.1.md](../docs/architecture/FATHER_CMP14_KB_LIFECYCLE_ARCHITECT_DECISION_v0.1.md) — INVENTORIED, проверка полноты OPEN

### Том 06
- [docs/architecture/ALINA_BLOCK_DIAGRAMS_A1_A8_v0.1.md](../docs/architecture/ALINA_BLOCK_DIAGRAMS_A1_A8_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/ALINA_C4_L1_L2_FULL_MVP_v0.1.md](../docs/architecture/ALINA_C4_L1_L2_FULL_MVP_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/ALINA_C4_LITERATURE_AND_QUALITY_v0.1.md](../docs/architecture/ALINA_C4_LITERATURE_AND_QUALITY_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/ALINA_EIGHT_FUNCTIONAL_BLOCKS_v0.1.md](../docs/architecture/ALINA_EIGHT_FUNCTIONAL_BLOCKS_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/ALINA_FUNCTIONAL_DECOMPOSITION_v0.1.md](../docs/architecture/ALINA_FUNCTIONAL_DECOMPOSITION_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/ALINA_IDEF0_A-0_A0_SPEC_v0.1.md](../docs/architecture/ALINA_IDEF0_A-0_A0_SPEC_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/ALINA_IDEF0_BOUNDARY_BALANCE_v0.1.json](../docs/architecture/ALINA_IDEF0_BOUNDARY_BALANCE_v0.1.json) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/ALINA_IDEF0_CHILDREN_A1_A4_v0.1.json](../docs/architecture/ALINA_IDEF0_CHILDREN_A1_A4_v0.1.json) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/ALINA_TARGET_ARCHITECTURE_OTUS_01_30_v0.1.md](../docs/architecture/ALINA_TARGET_ARCHITECTURE_OTUS_01_30_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/FATHER_ALINA_L3_SEQUENCE_DFD_ER_DEPLOYMENT_v0.1.md](../docs/architecture/FATHER_ALINA_L3_SEQUENCE_DFD_ER_DEPLOYMENT_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/c4/alina.dsl](../docs/architecture/c4/alina.dsl) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/diagrams/IDEF0_A-0_ALINA_FULL_v0.1.svg](../docs/architecture/diagrams/IDEF0_A-0_ALINA_FULL_v0.1.svg) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/diagrams/IDEF0_A0_ALINA_FULL_v0.1.svg](../docs/architecture/diagrams/IDEF0_A0_ALINA_FULL_v0.1.svg) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/diagrams/IDEF0_A1_ALINA_FULL_v0.1.svg](../docs/architecture/diagrams/IDEF0_A1_ALINA_FULL_v0.1.svg) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/diagrams/IDEF0_A2_ALINA_FULL_v0.1.svg](../docs/architecture/diagrams/IDEF0_A2_ALINA_FULL_v0.1.svg) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/diagrams/IDEF0_A3_ALINA_FULL_v0.1.svg](../docs/architecture/diagrams/IDEF0_A3_ALINA_FULL_v0.1.svg) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/diagrams/IDEF0_A4_ALINA_FULL_v0.1.svg](../docs/architecture/diagrams/IDEF0_A4_ALINA_FULL_v0.1.svg) — INVENTORIED, проверка полноты OPEN
- [tests/architecture/test_c4_static.py](../tests/architecture/test_c4_static.py) — INVENTORIED, проверка полноты OPEN

### Том 07
- [docs/architecture/ALINA_BLOCK_PASSPORT_CONTRACT_v0.1.md](../docs/architecture/ALINA_BLOCK_PASSPORT_CONTRACT_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/ALINA_PROGRAM_BLOCKS_AND_BUILD_PLAN_v0.1.md](../docs/architecture/ALINA_PROGRAM_BLOCKS_AND_BUILD_PLAN_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/FATHER_ALL_22_COMPONENTS_DETAILED_EXECUTION_v0.1.md](../docs/architecture/FATHER_ALL_22_COMPONENTS_DETAILED_EXECUTION_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/lld/CMP03_DATA_FLOW_ALBUM_v0.1.md](../docs/lld/CMP03_DATA_FLOW_ALBUM_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/lld/CMP03_ENGINEERING_DOSSIER_v0.1.md](../docs/lld/CMP03_ENGINEERING_DOSSIER_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/lld/CMP03_FUNCTIONAL_DESCRIPTIONS_v0.1.md](../docs/lld/CMP03_FUNCTIONAL_DESCRIPTIONS_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/lld/CMP03_ICOM_SHEETS_v0.1.md](../docs/lld/CMP03_ICOM_SHEETS_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/lld/CMP03_ICOM_SHEETS_v0.1.svg](../docs/lld/CMP03_ICOM_SHEETS_v0.1.svg) — INVENTORIED, проверка полноты OPEN
- [docs/lld/CMP03_RUNTIME_CONTRACT_v0.1.md](../docs/lld/CMP03_RUNTIME_CONTRACT_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/lld/CMP03_TEST_FIRST_MATRIX_v0.1.md](../docs/lld/CMP03_TEST_FIRST_MATRIX_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/lld/LLD_01_INTAKE_HANDOFF.md](../docs/lld/LLD_01_INTAKE_HANDOFF.md) — INVENTORIED, проверка полноты OPEN

### Том 08
- [docs/architecture/ALINA_BLOCK_A3_EVIDENCE_KNOWLEDGE_v0.1.md](../docs/architecture/ALINA_BLOCK_A3_EVIDENCE_KNOWLEDGE_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/ALINA_KNOWLEDGE_BASE_SECURITY_ARCHITECTURE_v0.1.md](../docs/architecture/ALINA_KNOWLEDGE_BASE_SECURITY_ARCHITECTURE_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/contracts/alina-core-draft.schema.json](../docs/architecture/contracts/alina-core-draft.schema.json) — INVENTORIED, проверка полноты OPEN

### Том 09
- [docs/architecture/ALINA_API_KEYCLOAK_SECURITY_v0.1.md](../docs/architecture/ALINA_API_KEYCLOAK_SECURITY_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/contracts/alina-architecture.openapi.yaml](../docs/architecture/contracts/alina-architecture.openapi.yaml) — INVENTORIED, проверка полноты OPEN
- [tools/architecture/validate_openapi.py](../tools/architecture/validate_openapi.py) — INVENTORIED, проверка полноты OPEN

### Том 10
- [docs/architecture/ALINA_API_KEYCLOAK_SECURITY_v0.1.md](../docs/architecture/ALINA_API_KEYCLOAK_SECURITY_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/ALINA_KNOWLEDGE_BASE_SECURITY_ARCHITECTURE_v0.1.md](../docs/architecture/ALINA_KNOWLEDGE_BASE_SECURITY_ARCHITECTURE_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/ALINA_RU_GIS_KII_PDN_GOST_REQUIREMENTS_v0.1.md](../docs/architecture/ALINA_RU_GIS_KII_PDN_GOST_REQUIREMENTS_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/ALINA_SECURITY_TOP100_METHOD_v0.1.md](../docs/architecture/ALINA_SECURITY_TOP100_METHOD_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/ALINA_SECURITY_TOP100_REGISTER_v0.1.md](../docs/architecture/ALINA_SECURITY_TOP100_REGISTER_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/FATHER_CMP02_IAM_POLICY_ARCHITECT_DECISION_v0.1.md](../docs/architecture/FATHER_CMP02_IAM_POLICY_ARCHITECT_DECISION_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/SEC_LLM_01_THR001_010.md](../docs/architecture/SEC_LLM_01_THR001_010.md) — INVENTORIED, проверка полноты OPEN

### Том 11
- [docs/architecture/ALINA_LITERATURE_ALGORITHM_TRACE_v0.1.md](../docs/architecture/ALINA_LITERATURE_ALGORITHM_TRACE_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/FATHER_CODEX_PROMPT_RAG_PROFILE_v0.1.md](../docs/architecture/FATHER_CODEX_PROMPT_RAG_PROFILE_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [tests/architecture/test_capacity_model.py](../tests/architecture/test_capacity_model.py) — INVENTORIED, проверка полноты OPEN
- [tools/architecture/capacity_model.py](../tools/architecture/capacity_model.py) — INVENTORIED, проверка полноты OPEN

### Том 12
- [.github/workflows/father-architecture-quality.yml](../.github/workflows/father-architecture-quality.yml) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/ALINA_DEVOPS_DEVSECOPS_ALBUM_v0.1.md](../docs/architecture/ALINA_DEVOPS_DEVSECOPS_ALBUM_v0.1.md) — INVENTORIED, проверка полноты OPEN

### Том 13
- [docs/architecture/FATHER_ARCHITECTURE_CI_EVIDENCE_20261207.md](../docs/architecture/FATHER_ARCHITECTURE_CI_EVIDENCE_20261207.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/FATHER_ARCHITECTURE_CI_EVIDENCE_20261207_02.md](../docs/architecture/FATHER_ARCHITECTURE_CI_EVIDENCE_20261207_02.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/FATHER_ARCHITECTURE_CI_EVIDENCE_20261207_03.md](../docs/architecture/FATHER_ARCHITECTURE_CI_EVIDENCE_20261207_03.md) — INVENTORIED, проверка полноты OPEN
- [docs/lld/CMP03_TEST_FIRST_MATRIX_v0.1.md](../docs/lld/CMP03_TEST_FIRST_MATRIX_v0.1.md) — INVENTORIED, проверка полноты OPEN

### Том 14
- [docs/architecture/ALINA_CAPACITY_ECONOMICS_v0.1.md](../docs/architecture/ALINA_CAPACITY_ECONOMICS_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/ALINA_DEVOPS_DEVSECOPS_ALBUM_v0.1.md](../docs/architecture/ALINA_DEVOPS_DEVSECOPS_ALBUM_v0.1.md) — INVENTORIED, проверка полноты OPEN
- [docs/architecture/FATHER_ALINA_L3_SEQUENCE_DFD_ER_DEPLOYMENT_v0.1.md](../docs/architecture/FATHER_ALINA_L3_SEQUENCE_DFD_ER_DEPLOYMENT_v0.1.md) — INVENTORIED, проверка полноты OPEN

### Тома 01–04
Материалы концепции, BRD/BPMN/DMN, SRS и ТЗ искать в PR8 и полном дереве; отсутствие в списке PR10 не означает отсутствие документа. 

## Правила
Единица учёта: уникальный ID обязательного результата, канонический путь/версия, применимость, статус, evidence, владелец, дефект, следующее действие. Ссылки в нескольких томах не увеличивают знаменатель. Статусы INVENTORIED, DRAFT, REVIEW_REQUIRED, ACCEPTED, N/A_JUSTIFIED; тестовые NOT_RUN/PASS/FAIL отдельно. Новые требования изменяют baseline с историей. Не выдавать наличие за принятие. Следующий шаг — сверка PR8, полного дерева и 22 CMP, затем утверждение ведомости.
