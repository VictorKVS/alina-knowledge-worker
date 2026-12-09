# FATHER-ARCH-VERIFY-20261207-002 — Экспорт C4 и контрактные ограничения жизненного цикла знаний

**Выпуск:** v0.1 · **Дата:** 07.12.2026 · **Статус:** TOOL-VERIFIED EXPORT / SCHEMA-CONSTRAINT VERIFIED / NOT RUNTIME-QUALIFIED.

## 1. Официальный экспорт C4 из единого DSL

**Точное основание:** [GitHub Actions run #47847159476](https://github.com/VictorKVS/alina-knowledge-worker/actions/runs/47847159476), исходный commit `71ef465da84958703dde22aa3e4bf8bff55b7cbb`, официальный docker `structurizr/structurizr:2026.09.19-noble`. Обе стадии CI прошли, экспорт произведён инструментом Structurizr CLI по документированному интерфейсу `export -workspace ... -format mermaid -output ...` (источник: [Structurizr export reference](https://docs.structurizr.com/export), доступное описание инструмента). Утверждение «экспорт выполнен» основано на журнале GitHub и проверенном ZIP-архиве.

**Проверенный артефакт:** [father-alina-c4-mermaid.zip](https://github.com/VictorKVS/alina-knowledge-worker/actions/runs/47847159476/artifacts/16070054182) (artifact id 16070054182, workflow SHA256 архива `a9c69e1a7035dd2b054fd804ffdfc139df8a412cab0e9ee10070b8e7be215599`). В архиве ровно 10 файлов `.mmd`; они действительно распакованы и проверены по содержимому, а не только по списку CI.

| Group | Key/filename | Результат |
|---|---|---|
| Context | `ALINA-C4-L1-FULL`, `ALINA-C4-L1-MVP` | EXPORTED |
| Containers | `ALINA-C4-L2-FULL`, `ALINA-C4-L2-MVP` | EXPORTED |
| Components | `ALINA-C4-L3-IAM`, `ALINA-C4-L3-KB`, `ALINA-C4-L3-RETRIEVAL`, `ALINA-C4-L3-AGENT-DESIGN`, `ALINA-C4-L3-EVIDENCE`, `ALINA-C4-L3-QUALITY` | EXPORTED |

**Граница результата:** Mermaid как текст получен, но графическая визуальная экспертиза читаемости/наложений и проверка соответствия деловым процессам ещё не проведены. **AR-BLOCK-01**: язык/экспорт — PASS; визуальная и семантическая экспертиза — OPEN.

## 2. Обнаруженные семантические слабости в схемах

Нельзя допускать, чтобы в JSON Schema:
- `KBCandidate` не имел `status` либо позволял `PUBLISHED`; теперь `status=CANDIDATE` обязателен.
- `KBVersion.status=PUBLISHED` допускался без `review_receipt_id` и `source_versions`; теперь для `PUBLISHED` оба поля обязательны, список источников непустой.
- `KBVersion.status=REVOKED` имел `revocation_epoch=0`; теперь при REVOKED минимум 1.
- `AgentDesignManifest.status=APPROVED` ссылался на REVOKED KB или CANDIDATE Prompt/RAG; теперь статусы зависимостей ограничены через `if/then`.
- `AgentDesignManifest` допускал отсутствие статуса; теперь поле обязательно.

**Дизайн-источник:** [канонический JSON Schema](contracts/alina-core-draft.schema.json). Эти ограничения — проектные инварианты FATHER и не претендуют на прямую нормативную цитату. Добавлены [негативные тесты](../../tests/architecture/test_kb_schema_semantics.py) для JSON Schema 2020-12, обновлён [CI](../../.github/workflows/father-architecture-quality.yml).

## 3. Фактический повторный CI

**Основание:** [GitHub Actions run #47847437542](https://github.com/VictorKVS/alina-knowledge-worker/actions/runs/47847437542), baseline commit `b41ef2461b38ac6c1d20032eb7bfc8aa04d79fd6`. Оба jobs `python-contracts` и `structurizr-dsl` завершились **SUCCESS**.

| Проверка | Свидетельство | Статус |
|---|---|---|
| Python tests including negative KB state schema | `31 passed in 0.15s` | PASS |
| OpenAPI 3.1 + 14 canonical JSON schemas | `VALIDATED OpenAPI 3.1.0 with 14 bundled canonical JSON schemas` | PASS |
| Structurizr validate and Mermaid export | оба jobs success; десять .mmd из предыдущего и повторного успешного CI | PASS |
| ACL/graph/agent/revocation runtime, distributed cache | реализация/среда отсутствуют | NOT_RUN |
| C4 visual and business-semantic model review | требуется отдельная проверка | PENDING |

## 4. Архитектурные замечания после этой итерации

- `AR-BLOCK-01`: **экспорт завершён**, остаётся именно визуально-смысловая проверка, включая редкие связи, IDEF0 ICOM и данные.
- `AR-BLOCK-03`: структурная проверка дополнена проверкой жизненных ограничений; **не закрывает** семантический и функциональный API/HTTP-тест будущей реализации.
- `AR-BLOCK-04/05`: больше отрицательных проектных контрактов, но реализация revocation/ACL/атомарности публикации отсутствует; `OPEN/P0`.
- `AR-BLOCK-02,06–10`: в силе.

## 5. Важное оставшееся ограничение схем

JSON Schema может требовать наличие поля и проверять статус вложенного объекта, но не гарантирует транзакционную публикацию, реальную подлинность подписи reviewer, совпадение `AgentBinding.tenant_id` и `KBVersion.tenant_id`, равенство версий во всех nested manifest, независимость TEST, права на объекты или мгновенную инвалидацию кэша. Эти свойства требуют отдельных **семантических validators в коде**, authoritative IAM и интеграционных тестов с реальными хранилищами.

**Итоговый вердикт:** C4 EXPORTED and SCHEMA INVARIANTS PASS; **Architecture Baseline v1.0 NOT APPROVED**.
