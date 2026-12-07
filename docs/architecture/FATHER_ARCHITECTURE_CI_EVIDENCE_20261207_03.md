# FATHER-ARCH-VERIFY-20261207-003 — Семантическая консистентность AgentDesign и AgentBinding

**07.12.2026 · v0.1 · REFERENCE CONTRACT VALIDATION.** Задача: закончить архитектурную спецификацию связей `KBVersion ↔ PromptVersion ↔ RAGProfile ↔ AgentDesignManifest ↔ AgentBinding`, которые нельзя полноценно описать одной JSON Schema. Указанные проверки — **эталонные функции проектирования**, НЕ производственный IAM, НЕ защищённый runtime и НЕ юридическое подтверждение соответствия.

## 1. История выявленной проблемы

- Ранее опубликованные JSON Schema и C4 обеспечили типовые связи, но без некоторых обязательных инвариантов статусов и совпадения версий.
- [Проверка 002](FATHER_ARCHITECTURE_CI_EVIDENCE_20261207_02.md) добавила условные правила `if/then` в JSON Schema: PUBLISHED требует review и источники, REVOKED требует epoch≥1, APPROVED AgentDesign требует опубликованную KB и утверждённые Prompt/RAG.
- Открытый пробел: `policy_revision`, `tenant_id`, `principal_id`, `purpose`, `KBVersion` в нескольких вложенных объектах могут иметь противоречащие значения при синтаксически допустимых типах.
- **Принято проектное решение ADR-FTH-009 (PROPOSED):** вынести cross-object equality и time constraints в отдельную строгую проверку с `DENY` при неизвестном значении и определить отрицательный тест на каждую ветку.

## 2. Эталонные входы и вывод

**Исходник:** [validate_agent_design_contract.py](../../tools/architecture/validate_agent_design_contract.py) — чистые детерминированные функции `validate_agent_design` и `validate_agent_binding`. Фиксированные входные словари и инъекция времени `now_utc`. При нарушении — `ContractDenied(code)`; при выполнении — true. Реальная аутентификация и решение authoritative PDP **в этих функциях отсутствуют**.

| Инвариант | Отказ | Назначение |
|---|---|---|
| AgentDesign status = APPROVED | DESIGN_NOT_APPROVED | исключить запуск кандидата |
| KBVersion status = PUBLISHED | KB_NOT_PUBLISHED | запретить REVOKED/APPROVED-only |
| Prompt and RAG status = APPROVED | PROMPT_NOT_APPROVED / RAG_NOT_APPROVED | стабильная конфигурация |
| KB review receipt and Evaluation receipt exist | KB_REVIEW_MISSING / EVAL_MISSING | не передавать без свидетельства |
| RAG.kb_id/version = KB.id/version | RAG_KB_ID_MISMATCH / RAG_KB_VERSION_MISMATCH | единый источник графовых знаний |
| RAG.policy_revision = KB.policy_revision | RAG_POLICY_MISMATCH | те же права и версия политики |
| Design.policy_revision = KB.policy_revision | DESIGN_POLICY_MISMATCH | нет silent drift политики |
| Binding.agent_id, kb_id/version = manifest | AGENT_ID / BINDING_KB_*_MISMATCH | исключить чужую KB |
| Binding.tenant_id = KB.tenant_id | TENANT_MISMATCH | запретить cross-tenant связку |
| Binding.principal_id = запрошенный principal | PRINCIPAL_MISMATCH | отклонить другого потребителя |
| Binding.purpose = фактическая цель | PURPOSE_MISMATCH | ограничить использование |
| Binding.expires_at > now_utc | EXPIRED_BINDING | отказ при окончании срока |
| Binding.permitted_scope nonempty | EMPTY_SCOPE | отсутствие неявных глобальных разрешений |

**Критическая оговорка:** в настоящем API `principal_id` и `tenant_id` получают только из проверенной identity/security context, а не доверяют пользовательскому JSON. Разрешение на чтение source/chunk/node/edge вычисляет PDP и PEP, не эталонный валидатор.

## 3. Проектное альтернативное решение

- ALT-A: один JSON Schema. Плюс: меньше кода, минус: cross-document value equality и runtime authorization не обеспечиваются.
- ALT-B: schema (форма, обязательные поля, статусы) **+ semantic compatibility validator (значения/время) + отдельный authoritative IAM/PDP/PEP (доступ)**. Предпочтение архитектора: **B, PROPOSED**, подлежит ревью.
- ALT-C: проверять совместимость только при публикации, затем доверять кэшу. Недопустимо как проектный baseline из-за отзывов и ACL drift.

**Принцип:** схема не является authorization policy, manifest hash не является проверенной подписью, record of review не является доказательством независимости испытателя. В коде обязательно понадобятся транзакционная публикация, криптографическая проверка evidence/подписей (если выбрана соответствующая схема), tenant integrity и fail-closed checks по актуальной политике при каждом read.

## 4. Проверенные данные и CI

**Тесты:** [test_agent_design_reference_contract.py](../../tests/architecture/test_agent_design_reference_contract.py) с 13 различными сценариями (valid и negative), плюс [test_kb_schema_semantics.py](../../tests/architecture/test_kb_schema_semantics.py) с 6 проверками статусов. Обе группы включены в CI.

**Фактический запуск:** [GitHub Actions run 47847801523](https://github.com/VictorKVS/alina-knowledge-worker/actions/runs/47847801523), commit `ac85be3d558b7a8e975a33dcaa2834f4a12a7a57` — оба задания `python-contracts` и `structurizr-dsl` SUCCESS. В логе Python: `44 passed in 0.13s`, `VALIDATED OpenAPI 3.1.0 with 14 bundled canonical JSON schemas`. Structurizr validate/export SUCCESS; новую визуальную экспертизу не выполняли.

**Осталось:** тесты реальной аутентификации, авторизации по пользователю/документу, transactional revoke, race/TOCTOU, кэш-прав, ABAC lineage и интеграции с PostgreSQL/Qdrant/Neo4j. `AR-BLOCK-04/05` — OPEN/P0.

## 5. Источники и границы

- [W3C PROV-DM](https://www.w3.org/TR/prov-dm/) — provenance relationships, не security permissions.
- [NIST SSDF SP 800-218](https://csrc.nist.gov/pubs/sp/800/218/final) — secure development practices and verification, не выполнение российского ФСТЭК.
- [OWASP LLM01 Prompt Injection](https://genai.owasp.org/llm2026/llm012026-prompt-injection/) — untrusted inputs and tool/policy risks.
- [FATHER-ARCH-DESIGN-HISTORY-001](FATHER_ARCHITECTURE_HISTORY_AND_EVIDENCE_STANDARD_v0.1.md) — собственный регламент документирования истории решений.

**Состояние:** SOURCE-BASED ARCHITECTURAL REFERENCE TESTS PASS, production security claims NOT QUALIFIED.
