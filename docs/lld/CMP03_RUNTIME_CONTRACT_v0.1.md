# CMP-03 — контракты исполнения v0.1
DESIGN_DRAFT / NOT_QUALIFIED. Дополнение к CMP03_ENGINEERING_DOSSIER_v0.1.md.
Источники: BP-01.01.dmn blob ba67f6f07ae0f751c775d0199ef9c54b81a8adcc; docs/knowledge/process-contract.v1.json blob ed371ba809b415fa36512286053a6cb7a20ad135, ветка docs/alina-architecture-album-v0.1. Прочитаны непосредственно. BPMN XML и FEEL engine в этой итерации не проверены.

## 1. Таблица маршрутизации
Выходы T02–T07 ниже — идентификаторы переходов DMN, не тесты T01–T20.
| Decision | Нормализованный вход | Выход | Иначе |
|---|---|---|---|
| D01 | PASS / CONFLICT / UNAVAILABLE | T02 / Review / Block | Review |
| D02 | YES / NO / UNKNOWN | T03 / Block / Block | Block |
| D03 | PASS / FORBIDDEN / UNAVAILABLE / UNKNOWN | T04 / Block / Block / Review | Review |
| D04 | PASS / IO_ERROR / CHANGED / UNKNOWN | T05 / Block / Review / Review | Review |
| D05 | MATCH / NEW / CONFLICT / UNAVAILABLE / UNKNOWN | Link / New / Review / Block / Review | Review |
| D06 | YES / NO / UNKNOWN | T07 / Block / Block | Block |
| D07 | YES / NO / UNKNOWN | Done / Block / Block | Block |
32 правила FIRST включая 7 резервных. Статусы формируются доверенными адаптерами, не пользователем и не LLM. Невалидный тип на границе отклонять; неизвестная авторизация всегда Block. Не интерпретировать Link/New как commit.

## 2. Типизированные контракты (проект)
| Тип | Поля и ограничения |
|---|---|
| DeliveryRequest | delivery_key, source_ref, work_order_id; scope запрашиваемый, не полномочие |
| TrustedContext | principal_id, authorized_scope, purpose, policy_version, epoch; только от IAM |
| IntakeRecord | intake_id, delivery_key, scope, run_id, previous_run_id optional |
| ScopeDecision | decision_id, YES/NO/UNKNOWN, policy_version, epoch, expiry, action, resource |
| StableSnapshot | snapshot_id, scope, immutable_ref, size_bytes >=0, stability evidence |
| DigestEvidence | snapshot_id, algorithm=SHA-256, digest 64 lowercase hex, size_bytes, evidence_id |
| IdentityDecision | MATCH/NEW/CONFLICT/UNAVAILABLE/UNKNOWN, scoped candidate reference, comparison evidence |
| RegistryReceipt | transaction_id, occurrence_id, object_id, event_id, evidence_id |
| HandoffReceipt | event_id, consumer_id, acknowledgement_id, policy_epoch, evidence_id |
| StepReceipt | run_id, step_id, terminal status, reason required except DONE, evidence refs |
Идентификаторы непрозрачны, не доверять клиентским квитанциям. Доступ к объекту не следует из знания ID. Схема не утверждена; машинная JSON Schema и Python types ещё не созданы.

## 3. Интерфейсы
```mermaid
classDiagram
class IntakeService {
 +register(request, trusted_context) IntakeReceipt
}
class DeliveryRegistry {
 +prepare(request, context) IntakeRecord
}
class PolicyPort {
 +authorize(context, action, resource) ScopeDecision
}
class SourcePort {
 +admit(ref, decision) AdmissionResult
 +snapshot(admission) StableSnapshot
}
class IntegrityService {
 +digest(snapshot) DigestEvidence
}
class RegistryPort {
 +resolve_and_commit(record, snapshot, digest) RegistryReceipt
}
class HandoffPort {
 +deliver(event, decision) HandoffReceipt
}
class EvidencePort {
 +record(step_receipt)
}
IntakeService --> DeliveryRegistry
IntakeService --> PolicyPort
IntakeService --> SourcePort
IntakeService --> IntegrityService
IntakeService --> RegistryPort
IntakeService --> HandoffPort
IntakeService --> EvidencePort
```
resolve_and_commit объединяет проверку кандидатов и запись в одной согласованной области сериализации, чтобы исключить гонку между IN05/IN06; логические шаги и evidence сохраняются отдельно. Не удерживать транзакцию без ограниченного бюджета. Сбой после commit не откатывает уже подтверждённое поступление.

## 4. Состояния
```mermaid
stateDiagram-v2
 [*] --> PENDING
 PENDING --> READY: predecessor successful
 READY --> IN_PROGRESS
 IN_PROGRESS --> DONE
 IN_PROGRESS --> BLOCKED
 IN_PROGRESS --> REVIEW_REQUIRED
 PENDING --> NOT_APPLICABLE: barrier
 READY --> NOT_APPLICABLE: barrier
 DONE --> [*]
 BLOCKED --> [*]
 REVIEW_REQUIRED --> [*]
 NOT_APPLICABLE --> [*]
```
Первый шаг создаётся READY, остальные PENDING (диаграмма показывает типичный последующий шаг). Терминальные состояния неизменяемы. Run READY → IN_PROGRESS → DONE/BLOCKED/REVIEW_REQUIRED только после закрытия всех шагов; при сбое журнала не выдавать DONE, сохранять незавершённость и инициировать инцидент при доступности независимого канала. Повтор новым run_id, тот же delivery_key при той же доставке. Обязательные шаги не могут быть пропущены для DONE. Правило успешного предшественника строже общего process-contract и следует барьерной логике BP.

## 5. Транзакции и исключения
Кандидат PostgreSQL: уникальный ключ scope/delivery_key; scope-level lock или serializable с ограниченным повтором; проверить повтор ключа и содержимое; поиск по scope/size/digest; сравнить байты; создать объект только при подтверждённом отсутствии кандидата; атомарно записать occurrence, evidence и outbox. Сравнить с SQLite для локального MVP и синхронной передачей. ADR не утверждён. Межобластной конфликт ключа требует отдельного решения namespace/доверенной регистрации. Перед отправкой и при получении проверить актуальное право; точка линеаризации отзыва и передачи требует IAM ADR. Получатель дедуплицирует event_id; потеря ACK не означает отсутствие эффекта. DONE только после подтверждённого ACK и сохранения обязательного evidence. Не обещать exactly-once внешнего эффекта.

## 6. Проверки до реализации
T01–T20 из досье сохраняются. Дополнительно проект проверок маршрутов: 25 явных входов и 7 резервных правил; невалидные типы, пустые значения, отказ адаптера; запрет перехода из терминального состояния; отсутствие DONE при незакрытых шагах; отказ повторной авторизации; ограничение повторов и бюджета. Оракул независимо сверить с BP и BPMN. Статусы всех новых проверок NOT_RUN. Не считать чтение DMN проверкой FEEL. Следующий шаг: инвентаризация существующего кода, машинные контракты, независимые fixtures и исполняемые тесты.
