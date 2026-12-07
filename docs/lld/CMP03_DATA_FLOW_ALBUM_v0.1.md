# CMP-03 — альбом функциональных моделей и потоков данных v0.1
DESIGN_DRAFT. Основания: [досье](CMP03_ENGINEERING_DOSSIER_v0.1.md), [контракты исполнения](CMP03_RUNTIME_CONTRACT_v0.1.md). IN01–07 — существующие шаги, не новые CMP. F01–F17 — локальные идентификаторы потоков. ICOM: I вход, C управление, O выход, M механизм. Mermaid ниже — эскиз DFD, не формальная графика IDEF0 или Yourdon–DeMarco.

## 1. Контекст ICOM
I: запрос и ссылка на источник, байты после допуска. C: доверенная политика, назначение, лимиты, контракт процесса. O: квитанция регистрации/передачи или мотивированный отказ, evidence. M: IntakeService, IAM CMP-02, хранилище снимков, реестр, журнал CMP-17/18, потребитель BP-01.02.

## 2. Декомпозиция ICOM
| Блок | I | C | O | M |
|---|---|---|---|---|
| IN01 | F01 DeliveryRequest | доверенный контекст, ключ доставки | F02 IntakeRecord | DeliveryRegistry |
| IN02 | F02, F03 TrustedContext | текущая политика, назначение | F04 ScopeDecision | PolicyPort / CMP-02 |
| IN03 | F01 source_ref, F04 | разрешённые пути, форматы, лимиты | F05 AdmissionResult | SourcePort |
| IN04 | F05, F06 разрешённые байты | стабильность, лимит, SHA-256 | F07 StableSnapshot, F08 DigestEvidence | SourcePort, IntegrityService |
| IN05 | F02,F07,F08,F09 scoped candidates | scope, побайтовое равенство, бюджет | F10 IdentityDecision | RegistryPort |
| IN06 | F02,F07,F08,F10 | атомарность, идемпотентность | F11 RegistryReceipt,F12 outbox event | RegistryPort, СУБД |
| IN07 | F11,F12,F13 актуальное решение | право передачи, ACK, evidence | F14 HandoffReceipt,F15 IntakeReceipt | HandoffPort, CMP-02, BP-01.02 |
Все шаги: F16 StepReceipt/evidence → журнал; F17 мотивированный отказ → оркестратор. IN05/06 — одна согласованная область сериализации, не два независимых commit. F03/F04/F13 только доверенные данные; клиент не выдаёт полномочия.

## 3. DFD — логические потоки (эскиз)
```mermaid
flowchart TD
 U[Оркестратор] -->|F01 DeliveryRequest| P1([IN01])
 P1 -->|F02 IntakeRecord| P2([IN02])
 IAM[CMP-02] -->|F03 TrustedContext| P2
 P2 -->|F04 ScopeDecision| P3([IN03])
 U -->|F01 source_ref| P3
 P3 -->|F05 AdmissionResult| P4([IN04])
 S[Источник] -->|F06 разрешённые байты| P4
 P4 -->|F07 StableSnapshot| P5([IN05])
 P4 -->|F08 DigestEvidence| P5
 P1 -->|F02 IntakeRecord| P5
 DB[(D1 Реестр)] -->|F09 scoped candidates| P5
 P5 -->|F10 IdentityDecision| P6([IN06])
 P1 -->|F02 IntakeRecord| P6
 P4 -->|F07/F08 snapshot и digest| P6
 P6 -->|F11 запись регистрации| DB
 P6 -->|F12 outbox event| O[(D2 Outbox)]
 P6 -->|F11 RegistryReceipt| P7([IN07])
 O -->|F12 event| P7
 IAM -->|F13 актуальное решение| P7
 P7 -->|F12 разрешённый пакет| N[BP-01.02]
 N -->|F14 HandoffReceipt| P7
 P7 -->|F15 IntakeReceipt| U
```
F16/F17 показаны отдельно в общей схеме исключений, применяемой к каждому IN01–07:
```mermaid
flowchart LR
 P([IN01–07]) -->|F16 StepReceipt| E[(D3 Evidence)]
 P -->|F17 причина и статус| U[Оркестратор]
```
D4 хранилище неизменяемых снимков: IN04 пишет снимок, IN05 читает для сравнения, IN06 сохраняет ссылку; отдельные физические потоки и ACL подлежат детализации. F11 в эскизе объединяет запись и квитанцию; в формальной DFD разделить на два идентификатора. Запросы к IAM/реестру и ACK хранилищ также выделить при следующей детализации.

## 4. Словарь потоков
| ID | Откуда → куда | Тип/содержание |
|---|---|---|
| F01 | оркестратор → IN01/03 | DeliveryRequest: delivery_key, source_ref, work_order_id |
| F02 | IN01 → IN02/05/06 | IntakeRecord: intake_id, scope, run_id |
| F03 | IAM → IN02 | TrustedContext: principal, scope, purpose, epoch |
| F04 | IN02 → IN03 | ScopeDecision: decision_id, status, expiry, resource |
| F05 | IN03 → IN04 | AdmissionResult: допуск и разрешённый handle |
| F06 | источник → IN04 | поток байтов, только после допуска |
| F07 | IN04 → IN05/06 | StableSnapshot: immutable_ref, size, evidence |
| F08 | IN04 → IN05/06 | DigestEvidence: SHA-256, size, snapshot_id |
| F09 | D1 → IN05 | кандидаты только в разрешённом scope |
| F10 | IN05 → IN06 | IdentityDecision: MATCH/NEW либо остановка, comparison evidence |
| F11 | IN06 → D1/IN07 | регистрация/RegistryReceipt; разделить запись и квитанцию |
| F12 | IN06 → D2 → IN07 → BP-01.02 | event_id и разрешённые ссылки |
| F13 | IAM → IN07 | актуальное решение передачи |
| F14 | BP-01.02 → IN07 | подтверждение event_id и evidence |
| F15 | IN07 → оркестратор | итоговая IntakeReceipt |
| F16 | каждый шаг → D3 | StepReceipt: run_id, step_id, status, evidence |
| F17 | каждый шаг → оркестратор | BLOCKED/REVIEW_REQUIRED, безопасная причина |

## 5. Обязательный шаблон дальнейшей детализации
Для каждого CMP и внутреннего модуля: контекст IDEF0, декомпозиция с ICOM и туннелями при необходимости, DFD уровней с балансом границ, словарь потоков (ID, producer, consumer, schema, обязательность, ACL, классификация, ошибки), UML Component/Class/Sequence/State, ERD для хранения, трассировка SYS/AT и тесты. Не смешивать управляющий поток BPMN и данные DFD. Формальная нотация: IDEF0 по Р 50.1.028-2001 как кандидат источника, DFD выбрать единый вариант Yourdon–DeMarco или Gane–Sarson через ADR; актуальность источников проверить. Формальные SVG, машинные схемы, баланс и независимый review OPEN. Код и тесты не изменены.
