# Передача архитектуры в детальное проектирование — 07.12.2026
Статус WORKING_BASELINE / NOT_APPROVED. Решение владельца: завершить расширение общей архитектуры, перейти к LLD. Это не акт независимой приёмки.

Основание: [архитектурный handoff](../architecture/FATHER_ALINA_ARCHITECTURE_REVIEW_HANDOFF_v0.1.md), [BP-01.01 v0.3](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.01.md). Последний подтверждённый архитектурный CI: 44 теста, 10 экспортов. Открытые AR-BLOCK-01–10 сохраняются; 04/05 обязательны до допуска соответствующих функций, 09 до регуляторных заявлений. Никакого APPROVED без независимого решения. Ветки BA и архитектуры пока не объединены.

## LLD-01 — Приём источника (проект для разработчика)
Граница: IN01–07, без OCR, LLM, удаления, публикации KB. Источник требований: BP-01.01, FR-IN01–07, SEC-IN01–06, T01–20. Предложенные имена Python интерфейсов не являются существующим кодом.

```mermaid
classDiagram
class IntakeService {
 +register(request, principal) IntakeReceipt
}
class PolicyPort {
 +authorize(principal, scope, purpose) ScopeDecision
}
class SourcePort {
 +open_authorized(ref, decision) StableRead
}
class IdentityPort {
 +compare(scope, digest, snapshot) IdentityDecision
}
class RegistryPort {
 +commit(delivery, identity, evidence) RegistryReceipt
}
class HandoffPort {
 +deliver(receipt) HandoffReceipt
}
IntakeService --> PolicyPort
IntakeService --> SourcePort
IntakeService --> IdentityPort
IntakeService --> RegistryPort
IntakeService --> HandoffPort
```

| Шаг | Метод-кандидат | Контракт | Тесты |
|---|---|---|---|
| IN01 | register_delivery | DeliveryKey, IntakeRecord | T01–04,T13 |
| IN02 | authorize | ScopeDecision, PolicyVersion | T06,T10,T14 |
| IN03 | admit | AdmissionResult | T05,T07,T15 |
| IN04 | hash_stable_snapshot | DigestEvidence | T04,T08,T16 |
| IN05 | compare | IdentityDecision | T02,T10,T11,T17 |
| IN06 | commit | RegistryReceipt | T03,T09,T11,T13 |
| IN07 | deliver | HandoffReceipt, StepEvidence | T09,T12,T18,T20 |
| весь процесс | register | IntakeReceipt | T19 |

```mermaid
sequenceDiagram
 participant S as IntakeService
 participant P as PolicyPort
 participant F as SourcePort
 participant I as IdentityPort
 participant R as RegistryPort
 participant H as HandoffPort
 S->>P: authorize
 alt deny or unknown
 S-->>S: BLOCKED before content read
 else allow
 S->>F: admit and stable snapshot
 S->>I: scoped digest and byte comparison
 S->>R: atomic registration and evidence
 S->>P: authorize handoff
 S->>H: deliver idempotently if allowed
 H-->>S: receipt
 S-->>S: DONE only with confirmed evidence
 end
```
Эскиз happy path и отказа доступа; все исключения из паспорта должны быть добавлены в детальную sequence/state model. Вход principal только из доверенного контекста. Проверка пути и чтение одного стабильного представления, не повторное открытие по имени. Не раскрывать межобластные совпадения. Реестр: уникальность (scope, delivery_key), сериализация конкурирующих кандидатов внутри scope, digest не является доказательством равенства. Разные доставки сохраняются. Транзакция регистрации и outbox — кандидат ADR; получатель идемпотентен, DONE только после подтверждения и обязательного evidence. Повтор после терминального исхода — новый run_id. Никакой LLM.

## Следующий пакет
Уточнить BPMN/DMN узлы и типизированные контракты, ER, state machine, алгоритмы и независимые fixtures T01–20; проверить XSD/FEEL и соответствие моделей; затем реализация. Предложенная структура пакета intake: service.py, ports.py, models.py, policy.py, adapters/, tests/unit/, tests/integration/. Выбор конкретной БД и механизма стабильного снимка не утверждён. Сложность потокового хеша O(n) времени, O(b) памяти для буфера b; побайтовая проверка кандидата добавляет O(n) чтения. Замеры не проведены. Все новые схемы здесь DRAFT, не валидированы; код и тесты продукта NOT_IMPLEMENTED/NOT_RUN.
