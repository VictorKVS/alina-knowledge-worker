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

## Дополнение: инвентаризация PR8
Получено 92 путей PR8 и 78 путей PR10; объединение 169 уникальных путей. Это списки изменений, не полное дерево. Ссылки PR8 ведут на исходную ветку, перенос в целевую ветку не подтверждён.

### Том 01
- [docs/architecture/album/INVESTMENT_CONCEPT.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/INVESTMENT_CONCEPT.md) — INVENTORIED, review OPEN
- [docs/architecture/album/INVESTMENT_HUMAN_LIFECYCLE.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/INVESTMENT_HUMAN_LIFECYCLE.md) — INVENTORIED, review OPEN
- [docs/architecture/album/PRODUCT_MANAGEMENT_PORTFOLIO.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/PRODUCT_MANAGEMENT_PORTFOLIO.md) — INVENTORIED, review OPEN

### Том 02
- [docs/architecture/album/ALB-02_BUSINESS_ARCHITECTURE.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/ALB-02_BUSINESS_ARCHITECTURE.md) — INVENTORIED, review OPEN
- [docs/architecture/album/ALB-03A_COMPARATIVE_EVIDENCE.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/ALB-03A_COMPARATIVE_EVIDENCE.md) — INVENTORIED, review OPEN
- [docs/architecture/album/ALB-03_EVIDENCE_KNOWLEDGE_EXTRACTION.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/ALB-03_EVIDENCE_KNOWLEDGE_EXTRACTION.md) — INVENTORIED, review OPEN
- [docs/architecture/album/ALB-04A_SOURCE_SYNTHESIS.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/ALB-04A_SOURCE_SYNTHESIS.md) — INVENTORIED, review OPEN
- [docs/architecture/album/ALB-04_INTELLIGENCE_PACKAGE.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/ALB-04_INTELLIGENCE_PACKAGE.md) — INVENTORIED, review OPEN
- [docs/architecture/album/ALB-05_DETAILED_BUSINESS_PROCESSES.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/ALB-05_DETAILED_BUSINESS_PROCESSES.md) — INVENTORIED, review OPEN
- [docs/architecture/album/ALB-06_PROCESSES.bpmn](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/ALB-06_PROCESSES.bpmn) — INVENTORIED, review OPEN
- [docs/architecture/album/ALB-06_PROCESS_PASSPORTS.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/ALB-06_PROCESS_PASSPORTS.md) — INVENTORIED, review OPEN
- [docs/architecture/album/ALB-07_12_BUSINESS_BASELINE.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/ALB-07_12_BUSINESS_BASELINE.md) — INVENTORIED, review OPEN
- [docs/architecture/album/ALINA_DECISIONS.dmn](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/ALINA_DECISIONS.dmn) — INVENTORIED, review OPEN
- [docs/architecture/album/BA-18.1_PROFESSIONAL_PROFILE.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BA-18.1_PROFESSIONAL_PROFILE.md) — INVENTORIED, review OPEN
- [docs/architecture/album/BA-18.2_PROMPT_RAG_KB_ENGINEERING.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BA-18.2_PROMPT_RAG_KB_ENGINEERING.md) — INVENTORIED, review OPEN
- [docs/architecture/album/BA-18.3_INDEPENDENT_QUALIFICATION.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BA-18.3_INDEPENDENT_QUALIFICATION.md) — INVENTORIED, review OPEN
- [docs/architecture/album/BA-18.4_FORMAL_MODEL_EVIDENCE.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BA-18.4_FORMAL_MODEL_EVIDENCE.md) — INVENTORIED, review OPEN
- [docs/architecture/album/BA-19_DOMAIN_MODEL.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BA-19_DOMAIN_MODEL.md) — INVENTORIED, review OPEN
- [docs/architecture/album/BA-20_ORGANIZATION_RACI.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BA-20_ORGANIZATION_RACI.md) — INVENTORIED, review OPEN
- [docs/architecture/album/BA-21.2_BIDIRECTIONAL_RTM.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BA-21.2_BIDIRECTIONAL_RTM.md) — INVENTORIED, review OPEN
- [docs/architecture/album/BA-21_REQUIREMENTS_TRACEABILITY.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BA-21_REQUIREMENTS_TRACEABILITY.md) — INVENTORIED, review OPEN
- [docs/architecture/album/BA-22.2_TECHNO_ECONOMIC_JUSTIFICATION.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BA-22.2_TECHNO_ECONOMIC_JUSTIFICATION.md) — INVENTORIED, review OPEN
- [docs/architecture/album/BA-22.3_ECONOMIC_QUALIFICATION.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BA-22.3_ECONOMIC_QUALIFICATION.md) — INVENTORIED, review OPEN
- [docs/architecture/album/BA-22_ECONOMICS_CALCULATIONS.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BA-22_ECONOMICS_CALCULATIONS.md) — INVENTORIED, review OPEN
- [docs/architecture/album/BA-23_BUSINESS_ANALYSIS_GATE.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BA-23_BUSINESS_ANALYSIS_GATE.md) — INVENTORIED, review OPEN
- [docs/architecture/album/BDR_REGISTER.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BDR_REGISTER.md) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.01.bpmn](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.01.bpmn) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.01.dmn](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.01.dmn) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.01.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.01.md) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.02.bpmn](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.02.bpmn) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.02.dmn](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.02.dmn) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.02.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.02.md) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.03.bpmn](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.03.bpmn) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.03.dmn](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.03.dmn) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.03.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.03.md) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.04.bpmn](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.04.bpmn) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.04.dmn](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.04.dmn) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.04.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.04.md) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.05.bpmn](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.05.bpmn) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.05.dmn](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.05.dmn) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.05.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.05.md) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.06.bpmn](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.06.bpmn) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.06.dmn](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.06.dmn) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.06.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.06.md) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.07.bpmn](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.07.bpmn) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.07.dmn](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.07.dmn) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.07.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.07.md) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.08.bpmn](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.08.bpmn) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.08.dmn](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.08.dmn) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.08.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.08.md) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.08A.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.08A.md) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.08B.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.08B.md) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.08C.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.08C.md) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.08D.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.08D.md) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.08E.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.08E.md) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.09.bpmn](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.09.bpmn) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.09.dmn](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.09.dmn) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.09.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.09.md) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.10.bpmn](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.10.bpmn) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.10.dmn](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.10.dmn) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.10.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.10.md) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.11.bpmn](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.11.bpmn) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.11.dmn](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.11.dmn) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.11.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.11.md) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.12.bpmn](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.12.bpmn) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.12.dmn](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.12.dmn) — INVENTORIED, review OPEN
- [docs/architecture/album/BP-01.12.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.12.md) — INVENTORIED, review OPEN
- [docs/architecture/album/BRD_ALINA_v0.1.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BRD_ALINA_v0.1.md) — INVENTORIED, review OPEN
- [docs/architecture/album/CMP-01.bpmn](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/CMP-01.bpmn) — INVENTORIED, review OPEN
- [docs/architecture/album/ECON.bpmn](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/ECON.bpmn) — INVENTORIED, review OPEN
- [docs/architecture/album/ECON.dmn](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/ECON.dmn) — INVENTORIED, review OPEN
- [docs/architecture/album/IP-01.bpmn](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/IP-01.bpmn) — INVENTORIED, review OPEN
- [docs/architecture/album/IP-01.dmn](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/IP-01.dmn) — INVENTORIED, review OPEN

### Том 03
- [docs/architecture/album/ALINA_KB_REQUIREMENTS_END_TO_END_v0.1.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/ALINA_KB_REQUIREMENTS_END_TO_END_v0.1.md) — INVENTORIED, review OPEN
- [docs/architecture/album/SA-00_EVIDENCE_BASED_SYSTEMS_ANALYSIS.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/SA-00_EVIDENCE_BASED_SYSTEMS_ANALYSIS.md) — INVENTORIED, review OPEN
- [docs/architecture/album/SA-01_SRS.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/SA-01_SRS.md) — INVENTORIED, review OPEN
- [docs/architecture/album/SA-02_04_DATA_BEHAVIOR_CONTRACTS.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/SA-02_04_DATA_BEHAVIOR_CONTRACTS.md) — INVENTORIED, review OPEN
- [docs/architecture/album/SA-05_07_SECURITY_NFR_ACCEPTANCE.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/SA-05_07_SECURITY_NFR_ACCEPTANCE.md) — INVENTORIED, review OPEN
- [docs/architecture/album/SA-08_ARCHITECT_HANDOFF.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/SA-08_ARCHITECT_HANDOFF.md) — INVENTORIED, review OPEN
- [docs/architecture/album/SA-AI_EVALUATION_PROTOCOL.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/SA-AI_EVALUATION_PROTOCOL.md) — INVENTORIED, review OPEN
- [docs/architecture/album/SA-AI_INTELLIGENT_REQUIREMENTS.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/SA-AI_INTELLIGENT_REQUIREMENTS.md) — INVENTORIED, review OPEN

### Том 00
- [README.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/README.md) — INVENTORIED, review OPEN
- [docs/architecture/album/DEVELOPMENT_DIARY.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/DEVELOPMENT_DIARY.md) — INVENTORIED, review OPEN
- [docs/architecture/album/DEVELOPMENT_PLAN.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/DEVELOPMENT_PLAN.md) — INVENTORIED, review OPEN
- [docs/architecture/album/ENGINEERING_ALBUM.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/ENGINEERING_ALBUM.md) — INVENTORIED, review OPEN
- [docs/architecture/album/README.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/README.md) — INVENTORIED, review OPEN
- [docs/architecture/album/index.html](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/index.html) — INVENTORIED, review OPEN

Том 04: отдельное утверждённое ТЗ не подтверждено этим списком. Остальные пути PR8:
- [docs/architecture/album/FORMAL_MODELS_ALBUM.html](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/FORMAL_MODELS_ALBUM.html) — классификация OPEN
- [docs/architecture/album/SA_SOURCE_CITATION_AUDIT.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/SA_SOURCE_CITATION_AUDIT.md) — классификация OPEN
- [docs/architecture/album/SOURCE_CITATION_AUDIT.md](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/SOURCE_CITATION_AUDIT.md) — классификация OPEN
- [docs/architecture/album/verify_econ.py](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/verify_econ.py) — классификация OPEN
- [docs/architecture/album/verify_ip01.py](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/verify_ip01.py) — классификация OPEN

V00-08 остаётся OPEN: полного дерева нет в доступных операциях GitHub. Следующий шаг: реестр CMP и проверка канонических документов. Процент не повышается за одно наличие файлов.

## Снимок ведомости 00–08 — 08.12.2026
PR8: 92; PR10: 85; уникальных путей: 176. Снимок списков изменений, не полное дерево. Канонические точки входа кандидатные; содержание в этой итерации не перечитано.

| Том | Название | Точка входа | Незакрытая работа |
|---|---|---|---|
| 00 | Регламент | [Документ](00_DEVELOPMENT_PLAN.md) | Утвердить критерии и сверить полное дерево |
| 01 | Концепция | [Документ](01_CONCEPT_REVIEW.md) | Обследование заказчика, эксперимент, согласование |
| 02 | Бизнес-анализ | [PR8](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BRD_ALINA_v0.1.md) | Сверить BA-23, RTM, BPMN/DMN |
| 03 | Системный анализ | [PR8](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/SA-01_SRS.md) | Сверить NFR, AI evaluation и handoff |
| 04 | ТЗ | Не подтверждена | Сформировать единое ТЗ из утверждённых BR/SYS/AT |
| 05 | ADR | [Документ](architecture/FATHER_ALINA_ADR_DECISIONS_BUNDLE_v0.1.md) | Проверить альтернативы, источники, открытые решения |
| 06 | Архитектура | [Документ](architecture/ALINA_TARGET_ARCHITECTURE_OTUS_01_30_v0.1.md) | Согласовать C4/IDEF0/DFD и рендер |
| 07 | LLD | [Документ](architecture/FATHER_ALL_22_COMPONENTS_DETAILED_EXECUTION_v0.1.md) | Проверить паспорта всех CMP и внутренние блоки |
| 08 | Данные | [Документ](architecture/ALINA_BLOCK_A3_EVIDENCE_KNOWLEDGE_v0.1.md) | Сверить ERD, схемы, ACL, версии и миграции |

### Полный перечень путей текущего снимка
- `.github/workflows/alina-runtime-baseline.yml` — PR10; INVENTORIED
- `.github/workflows/father-architecture-quality.yml` — PR10; INVENTORIED
- `README.md` — PR8 PR10; INVENTORIED
- `docs/00_01_COMPLETENESS_REGISTER.md` — PR10; INVENTORIED
- `docs/00_02_COMPONENT_COMPLETENESS_MATRIX.md` — PR10; INVENTORIED
- `docs/00_03_RUNTIME_RECOVERY_AND_REVIEW.md` — PR10; INVENTORIED
- `docs/00_DEVELOPMENT_PLAN.md` — PR10; INVENTORIED
- `docs/01_05_ALTERNATIVES_AND_BUILD_BUY.md` — PR10; INVENTORIED
- `docs/01_CONCEPT_REVIEW.md` — PR10; INVENTORIED
- `docs/DEVELOPMENT_DIARY.md` — PR10; INVENTORIED
- `docs/architecture/ALINA_AGENT_PROMPT_RAG_DESIGN_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/ALINA_API_KEYCLOAK_SECURITY_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/ALINA_ARCHITECTURE_ACCELERATED_CLOSURE_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/ALINA_ARCHITECTURE_DELIVERABLES_INDEX_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/ALINA_ARCHITECTURE_SOURCES_REGISTER_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/ALINA_ARCHITECTURE_WORKPLAN_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/ALINA_BLOCK_A3_EVIDENCE_KNOWLEDGE_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/ALINA_BLOCK_DIAGRAMS_A1_A8_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/ALINA_BLOCK_PASSPORT_CONTRACT_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/ALINA_C4_L1_L2_FULL_MVP_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/ALINA_C4_LITERATURE_AND_QUALITY_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/ALINA_CAPACITY_ECONOMICS_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/ALINA_CITATION_POLICY_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/ALINA_DEVOPS_DEVSECOPS_ALBUM_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/ALINA_EIGHT_FUNCTIONAL_BLOCKS_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/ALINA_FUNCTIONAL_DECOMPOSITION_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/ALINA_IDEF0_A-0_A0_SPEC_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/ALINA_IDEF0_BOUNDARY_BALANCE_v0.1.json` — PR10; INVENTORIED
- `docs/architecture/ALINA_IDEF0_CHILDREN_A1_A4_v0.1.json` — PR10; INVENTORIED
- `docs/architecture/ALINA_KB_BA_SA_ARCH_TRACE_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/ALINA_KNOWLEDGE_BASE_SECURITY_ARCHITECTURE_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/ALINA_LITERATURE_ALGORITHM_TRACE_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/ALINA_OTUS_01_31_SOURCE_TRACE_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/ALINA_PROGRAM_BLOCKS_AND_BUILD_PLAN_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/ALINA_RU_GIS_KII_PDN_GOST_REQUIREMENTS_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/ALINA_SECURITY_TOP100_METHOD_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/ALINA_SECURITY_TOP100_REGISTER_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/ALINA_TARGET_ARCHITECTURE_OTUS_01_30_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/FATHER_ALINA_ADR_DECISIONS_BUNDLE_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/FATHER_ALINA_ARCHITECTURE_REVIEW_HANDOFF_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/FATHER_ALINA_ENGINEERING_MASTER_PLAN_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/FATHER_ALINA_L3_SEQUENCE_DFD_ER_DEPLOYMENT_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/FATHER_ALL_22_COMPONENTS_DETAILED_EXECUTION_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/FATHER_ARCHITECTURE_CI_EVIDENCE_20261207.md` — PR10; INVENTORIED
- `docs/architecture/FATHER_ARCHITECTURE_CI_EVIDENCE_20261207_02.md` — PR10; INVENTORIED
- `docs/architecture/FATHER_ARCHITECTURE_CI_EVIDENCE_20261207_03.md` — PR10; INVENTORIED
- `docs/architecture/FATHER_ARCHITECTURE_HISTORY_AND_EVIDENCE_STANDARD_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/FATHER_ARCHITECT_DECISION_CALC_EXAMPLE_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/FATHER_CMP02_IAM_POLICY_ARCHITECT_DECISION_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/FATHER_CMP08_09_GRAPHRAG_ARCHITECT_DECISION_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/FATHER_CMP11_12_PROMPT_RAG_DESIGNER_ARCHITECT_DECISION_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/FATHER_CMP14_KB_LIFECYCLE_ARCHITECT_DECISION_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/FATHER_CODEX_PROMPT_RAG_PROFILE_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/FATHER_DOCUMENT_HISTORY_AUDIT_v0.1.md` — PR10; INVENTORIED
- `docs/architecture/FATHER_SOFTWARE_ENGINEERING_STANDARD_v1.0.md` — PR10; INVENTORIED
- `docs/architecture/SEC_LLM_01_THR001_010.md` — PR10; INVENTORIED
- `docs/architecture/album/ALB-02_BUSINESS_ARCHITECTURE.md` — PR8 ; INVENTORIED
- `docs/architecture/album/ALB-03A_COMPARATIVE_EVIDENCE.md` — PR8 ; INVENTORIED
- `docs/architecture/album/ALB-03_EVIDENCE_KNOWLEDGE_EXTRACTION.md` — PR8 ; INVENTORIED
- `docs/architecture/album/ALB-04A_SOURCE_SYNTHESIS.md` — PR8 ; INVENTORIED
- `docs/architecture/album/ALB-04_INTELLIGENCE_PACKAGE.md` — PR8 ; INVENTORIED
- `docs/architecture/album/ALB-05_DETAILED_BUSINESS_PROCESSES.md` — PR8 ; INVENTORIED
- `docs/architecture/album/ALB-06_PROCESSES.bpmn` — PR8 ; INVENTORIED
- `docs/architecture/album/ALB-06_PROCESS_PASSPORTS.md` — PR8 ; INVENTORIED
- `docs/architecture/album/ALB-07_12_BUSINESS_BASELINE.md` — PR8 ; INVENTORIED
- `docs/architecture/album/ALINA_DECISIONS.dmn` — PR8 ; INVENTORIED
- `docs/architecture/album/ALINA_KB_REQUIREMENTS_END_TO_END_v0.1.md` — PR8 ; INVENTORIED
- `docs/architecture/album/BA-18.1_PROFESSIONAL_PROFILE.md` — PR8 ; INVENTORIED
- `docs/architecture/album/BA-18.2_PROMPT_RAG_KB_ENGINEERING.md` — PR8 ; INVENTORIED
- `docs/architecture/album/BA-18.3_INDEPENDENT_QUALIFICATION.md` — PR8 ; INVENTORIED
- `docs/architecture/album/BA-18.4_FORMAL_MODEL_EVIDENCE.md` — PR8 ; INVENTORIED
- `docs/architecture/album/BA-19_DOMAIN_MODEL.md` — PR8 ; INVENTORIED
- `docs/architecture/album/BA-20_ORGANIZATION_RACI.md` — PR8 ; INVENTORIED
- `docs/architecture/album/BA-21.2_BIDIRECTIONAL_RTM.md` — PR8 ; INVENTORIED
- `docs/architecture/album/BA-21_REQUIREMENTS_TRACEABILITY.md` — PR8 ; INVENTORIED
- `docs/architecture/album/BA-22.2_TECHNO_ECONOMIC_JUSTIFICATION.md` — PR8 ; INVENTORIED
- `docs/architecture/album/BA-22.3_ECONOMIC_QUALIFICATION.md` — PR8 ; INVENTORIED
- `docs/architecture/album/BA-22_ECONOMICS_CALCULATIONS.md` — PR8 ; INVENTORIED
- `docs/architecture/album/BA-23_BUSINESS_ANALYSIS_GATE.md` — PR8 ; INVENTORIED
- `docs/architecture/album/BDR_REGISTER.md` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.01.bpmn` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.01.dmn` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.01.md` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.02.bpmn` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.02.dmn` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.02.md` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.03.bpmn` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.03.dmn` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.03.md` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.04.bpmn` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.04.dmn` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.04.md` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.05.bpmn` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.05.dmn` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.05.md` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.06.bpmn` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.06.dmn` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.06.md` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.07.bpmn` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.07.dmn` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.07.md` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.08.bpmn` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.08.dmn` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.08.md` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.08A.md` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.08B.md` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.08C.md` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.08D.md` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.08E.md` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.09.bpmn` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.09.dmn` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.09.md` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.10.bpmn` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.10.dmn` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.10.md` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.11.bpmn` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.11.dmn` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.11.md` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.12.bpmn` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.12.dmn` — PR8 ; INVENTORIED
- `docs/architecture/album/BP-01.12.md` — PR8 ; INVENTORIED
- `docs/architecture/album/BRD_ALINA_v0.1.md` — PR8 ; INVENTORIED
- `docs/architecture/album/CMP-01.bpmn` — PR8 ; INVENTORIED
- `docs/architecture/album/DEVELOPMENT_DIARY.md` — PR8 ; INVENTORIED
- `docs/architecture/album/DEVELOPMENT_PLAN.md` — PR8 ; INVENTORIED
- `docs/architecture/album/ECON.bpmn` — PR8 ; INVENTORIED
- `docs/architecture/album/ECON.dmn` — PR8 ; INVENTORIED
- `docs/architecture/album/ENGINEERING_ALBUM.md` — PR8 ; INVENTORIED
- `docs/architecture/album/FORMAL_MODELS_ALBUM.html` — PR8 ; INVENTORIED
- `docs/architecture/album/INVESTMENT_CONCEPT.md` — PR8 ; INVENTORIED
- `docs/architecture/album/INVESTMENT_HUMAN_LIFECYCLE.md` — PR8 ; INVENTORIED
- `docs/architecture/album/IP-01.bpmn` — PR8 ; INVENTORIED
- `docs/architecture/album/IP-01.dmn` — PR8 ; INVENTORIED
- `docs/architecture/album/PRODUCT_MANAGEMENT_PORTFOLIO.md` — PR8 ; INVENTORIED
- `docs/architecture/album/README.md` — PR8 ; INVENTORIED
- `docs/architecture/album/SA-00_EVIDENCE_BASED_SYSTEMS_ANALYSIS.md` — PR8 ; INVENTORIED
- `docs/architecture/album/SA-01_SRS.md` — PR8 ; INVENTORIED
- `docs/architecture/album/SA-02_04_DATA_BEHAVIOR_CONTRACTS.md` — PR8 ; INVENTORIED
- `docs/architecture/album/SA-05_07_SECURITY_NFR_ACCEPTANCE.md` — PR8 ; INVENTORIED
- `docs/architecture/album/SA-08_ARCHITECT_HANDOFF.md` — PR8 ; INVENTORIED
- `docs/architecture/album/SA-AI_EVALUATION_PROTOCOL.md` — PR8 ; INVENTORIED
- `docs/architecture/album/SA-AI_INTELLIGENT_REQUIREMENTS.md` — PR8 ; INVENTORIED
- `docs/architecture/album/SA_SOURCE_CITATION_AUDIT.md` — PR8 ; INVENTORIED
- `docs/architecture/album/SOURCE_CITATION_AUDIT.md` — PR8 ; INVENTORIED
- `docs/architecture/album/index.html` — PR8 ; INVENTORIED
- `docs/architecture/album/verify_econ.py` — PR8 ; INVENTORIED
- `docs/architecture/album/verify_ip01.py` — PR8 ; INVENTORIED
- `docs/architecture/c4/alina.dsl` — PR10; INVENTORIED
- `docs/architecture/contracts/alina-architecture.openapi.yaml` — PR10; INVENTORIED
- `docs/architecture/contracts/alina-core-draft.schema.json` — PR10; INVENTORIED
- `docs/architecture/diagrams/IDEF0_A-0_ALINA_FULL_v0.1.svg` — PR10; INVENTORIED
- `docs/architecture/diagrams/IDEF0_A0_ALINA_FULL_v0.1.svg` — PR10; INVENTORIED
- `docs/architecture/diagrams/IDEF0_A1_ALINA_FULL_v0.1.svg` — PR10; INVENTORIED
- `docs/architecture/diagrams/IDEF0_A2_ALINA_FULL_v0.1.svg` — PR10; INVENTORIED
- `docs/architecture/diagrams/IDEF0_A3_ALINA_FULL_v0.1.svg` — PR10; INVENTORIED
- `docs/architecture/diagrams/IDEF0_A4_ALINA_FULL_v0.1.svg` — PR10; INVENTORIED
- `docs/architecture/models/capacity_scenarios_v0.1.json` — PR10; INVENTORIED
- `docs/lld/CMP01_API_GATEWAY_REVIEW_v0.1.md` — PR10; INVENTORIED
- `docs/lld/CMP03_DATA_FLOW_ALBUM_v0.1.md` — PR10; INVENTORIED
- `docs/lld/CMP03_ENGINEERING_DOSSIER_v0.1.md` — PR10; INVENTORIED
- `docs/lld/CMP03_FUNCTIONAL_DESCRIPTIONS_v0.1.md` — PR10; INVENTORIED
- `docs/lld/CMP03_ICOM_SHEETS_v0.1.md` — PR10; INVENTORIED
- `docs/lld/CMP03_ICOM_SHEETS_v0.1.svg` — PR10; INVENTORIED
- `docs/lld/CMP03_RUNTIME_CONTRACT_v0.1.md` — PR10; INVENTORIED
- `docs/lld/CMP03_TEST_FIRST_MATRIX_v0.1.md` — PR10; INVENTORIED
- `docs/lld/LLD_01_INTAKE_HANDOFF.md` — PR10; INVENTORIED
- `tests/architecture/test_agent_design_reference_contract.py` — PR10; INVENTORIED
- `tests/architecture/test_c4_static.py` — PR10; INVENTORIED
- `tests/architecture/test_capacity_model.py` — PR10; INVENTORIED
- `tests/architecture/test_father_arch_contracts.py` — PR10; INVENTORIED
- `tests/architecture/test_father_design_dossiers.py` — PR10; INVENTORIED
- `tests/architecture/test_kb_schema_semantics.py` — PR10; INVENTORIED
- `tests/architecture/test_security_reference.py` — PR10; INVENTORIED
- `tools/architecture/capacity_model.py` — PR10; INVENTORIED
- `tools/architecture/validate_agent_design_contract.py` — PR10; INVENTORIED
- `tools/architecture/validate_openapi.py` — PR10; INVENTORIED

V00-09: матрица 22×25 создана, внутренние блоки и приёмка открыты. V00-08: снимок обновлён, полное дерево OPEN. V00-10: согласование OPEN. Проценты не повышены.


## Содержательная редакция томов 01–08 — 08.12.2026
**Не новый план.** Доработаны канонические материалы по обеим действующим веткам. Единое ТЗ первого среза: [04_TECHNICAL_SPECIFICATION.md](04_TECHNICAL_SPECIFICATION.md). Исторические PR8/PR10 не объединены автоматическим merge; ссылки указывают на исходную ветку. Документарная проверка выполнена чтением сохранённых blob; нормативная/предметная приёмка и product tests не выполнены.
| Том | Фактически добавлено | Артефакт | Статус и остаточный gate |
|---|---|---|---|
| 01 | AS-IS/TO-BE, scope, расчёт ценности, 4 доп. аналога, эксперимент | [Концепция](01_CONCEPT_REVIEW.md), [аналоги](01_05_ALTERNATIVES_AND_BUILD_BUY.md) | DRAFT; интервью, лицензии, опытное сравнение, утверждение OPEN |
| 02 | 8 бизнес-операций, DMN decision rule, синтетический пример и отказ | [BRD](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BRD_ALINA_v0.1.md) | DRAFT; полный BPMN/FEEL walkthrough и независимая сверка OPEN |
| 03 | 16 сквозных обязательств, состояния и контекст безопасности | [SRS](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/SA-01_SRS.md) | STRUCTURAL_PASS (16/16 совпадают с ТЗ); 389 исторических строк побайтно по строкам сохранены; атомизация и semantic review OPEN |
| 04 | Единое ТЗ, 16 FR bundles, 9 NFR, 16 oracle, критерии качества и ограниченный стенд | [ТЗ](04_TECHNICAL_SPECIFICATION.md) | REVIEW_REQUIRED; параметры предлагаемые, согласование и независимый ПМИ OPEN |
| 05 | ADR-009/010/011: публикация/отзыв, память, retrieval/runtime | [ADR](architecture/FATHER_ALINA_ADR_DECISIONS_BUNDLE_v0.1.md) | PROPOSED; опытные измерения/ревью OPEN |
| 06 | сквозной HLD, 9 потоков и trust boundaries | [HLD](architecture/FATHER_ALINA_L3_SEQUENCE_DFD_ER_DEPLOYMENT_v0.1.md) | DRAFT; визуальный review, formal DFD и проверка новых представлений OPEN |
| 07 | 18 CMP methods с I/O, алгоритмическими шагами и oracle; 4 FULL ports; state/publish/revoke | [LLD](architecture/ALINA_PROGRAM_BLOCKS_AND_BUILD_PLAN_v0.1.md) | DRAFT; полные 25 позиций для внутренних блоков, formal UML и независимые tests OPEN |
| 08 | ERD, ключи/типизация/ACL lineage, lifecycle, projection/restore/migration | [Данные](architecture/ALINA_KNOWLEDGE_BASE_SECURITY_ARCHITECTURE_v0.1.md) | DRAFT; миграции и обновлённые машинные схемы, семантическая проверка OPEN |
Проверка 08.12: 9 содержательных файлов перечитаны; 16 TZ-M IDs уникальны, одноимённые строки в SRS и ТЗ одинаковы; 389 SYS-VC строк совпадают с исходным снимком; все 18 CMP MVP упомянуты в TZ-M, LLD имеет 18 уникальных строк; 9 TZ-N, 8 бизнес-операций. Никакого подтверждения тестов продукта этим не заявлено. Редакция включает инженерное содержание 8/8 томов; **это охват текущей доработкой, не 100% приёмки**. Формула §0 плана применяется после согласования знаменателя; предыдущие рабочие проценты не повышать автоматически.


## Проектное согласование и второй содержательный слой — 08.12.2026
Владелец согласовал проектную редакцию восьми томов в диалоге, продолжение инженерного наполнения разрешено. Это не формальная подпись заказчика, не независимая квалификация, не согласование каждого SLA, не merge PR8/PR10.
| Том | Новое инженерное содержание и результат |
|---|---|
| 02–03 | [BRD→CMP](architecture/ALINA_PROGRAM_BLOCKS_AND_BUILD_PLAN_v0.1.md), проверка BR-21 ID; машинная RTM 18 CMP → TZ-M/TZ-T01–16 |
| 04 | [ТЗ](04_TECHNICAL_SPECIFICATION.md) PROJECT BASELINE / OWNER AGREED; отдельные критерии и поставка по-прежнему требуют предметной проверки |
| 06–07 | LLD ICOM, декомпозиция, контроли/механизмы, автоматы и BR для 22 CMP, включая FULL-кандидаты |
| 08–09 | 76 канонических схем (14 исходных + 62 новых), 18 request/result пар, PDF pages vs TXT/MD byte offsets, ошибки и trusted context |
| 10–11 | Чистые межзаписные oracle и исполняемые проверки 18 CMP; не runtime enforcement |
| 12–14 | Архитектурный CI PASS на конкретном commit; квалификация продукта и эксплуатация не подтверждены |
Новые артефакты: [схема](architecture/contracts/alina-core-draft.schema.json), [портовая RTM](architecture/contracts/alina-domain-ports.json), [oracle](../tools/architecture/validate_domain_invariants.py), [контрактные тесты](../tests/architecture/test_domain_ports.py). 
Доказательство: локальная команда `python -m unittest discover -s tests/architecture -p 'test_*py' -q` в выбранном минимальном наборе (17/17); [CI 48151872483](https://github.com/VictorKVS/alina-knowledge-worker/actions/runs/48151872483) на c10321513093621f14b17e71ca7c3bf42a762615: 65 passed in 0.56s, OpenAPI 3.1.0 с 76 bundled canonical schemas, Structurizr validate и экспорт 10 C4 views PASS. Это фактический CI на указанный commit, не на все будущие изменения; внешний review LLD 0.3 и эксплуатационные тесты не выполнены.
[Матрица](00_02_COMPONENT_COMPLETENESS_MATRIX.md): 368 P, 182 ?, 0 A из 550. V00-10: согласование проекта зафиксировано, предметная приёмка отдельно. Не означает 66,9% реализованной/квалифицированной системы.


## Итог проектного раздела 01–08 — редакция 0.4
[детальные модели 22 CMP](architecture/ALINA_COMPONENT_DETAILED_MODELS_v0.4.md) — 22 индивидуальные модели потоков/классов/последовательностей, 7 ERD, 10 источников с локаторами, формулы, алгоритмы и отказы. Новые [реестр моделей](architecture/contracts/alina-component-models.json), [FULL ports](architecture/contracts/alina-full-ports.json), [oracle](../tools/architecture/validate_full_oracles.py), [tests](../tests/architecture/test_full_design_models.py). Синхронизированы концепция, BRD (PR8 c2defdb7), SRS (PR8 c33f8c20; исторические SYS-VC сохранены), ТЗ, ADR, HLD/LLD, информационная модель. Все 8 томов связаны с инженерным результатом, не перечень будущих задач.
- Архитектурный [CI 48155111128](https://github.com/VictorKVS/alina-knowledge-worker/actions/runs/48155111128), commit 9b42a587ab04d51c99314fb49652f6f7db613837: python-contracts job 147792256445 — 71 passed in 0.66s, OpenAPI 3.1/99 definitions; structurizr job 147792256735 — PASS, 10 views. Локально 23/23 на доступном поднаборе.
- [Матрица](00_02_COMPONENT_COMPLETENESS_MATRIX.md): позиции 01–23 заполнены на 22 строках, 506/506 = 100% охвата проектным содержанием, но P не принимается как A. Исходная полная матрица неизменна по знаменателю: 506/550=92%, 44 ? = 22 код + 22 квалификация, 0 A. Не исключены внутренние блоки, документарное согласование, независимые evidence, физическая реализация.
- C04/C05/C10: реальные интервью, эксперимент/лицензии, независимая экспертиза ещё не подтверждены. 73 новые Mermaid — структурный gate, визуальный review не выполнен. C4 валидирован отдельно. Не утверждать product readiness, нормативное соответствие или формально подписанное ТЗ.
