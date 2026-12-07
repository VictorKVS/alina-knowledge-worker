# CMP-03 — инженерное досье регистрации источников v0.1
07.12.2026 | DESIGN_DRAFT | NOT_QUALIFIED
## 1. Основания
- [Стандарт v1.0](../architecture/FATHER_SOFTWARE_ENGINEERING_STANDARD_v1.0.md), blob c47d92b5ed90c598a34ce3e8552d93636b416689.
- [LLD-01](LLD_01_INTAKE_HANDOFF.md), blob 20820e94660277124fa1f60ba20537c4016f5da1.
- [BP-01.01](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BP-01.01.md), blob c4f152e8394a77417ddfb3a9924dcd4bb89df439. Ветки не объединены; ссылки на ветки изменяемы, blob фиксирует прочитанную редакцию.
## 2. Граница
BLK-02, CMP-03 — ведущий компонент IN01–07, с зависимостями CMP-02 (политика), CMP-17/18 (evidence/provenance). Не присваивать CMP-03 функции IAM. OCR, LLM, библиографическая идентификация, удаление и публикация вне границы.
## 3. Контракты и алгоритмы
| Шаг | Модуль-кандидат | Вход | Выход | Требования |
|---|---|---|---|---|
| IN01 | delivery_registry | доверенный контекст, метаданные | IntakeRecord | FR-IN01 |
| IN02 | policy_adapter | principal, scope, purpose | ScopeDecision | FR-IN02/SEC-IN01 |
| IN03 | source_admission | разрешённая ссылка, лимиты | AdmissionResult | FR-IN03/SEC-IN02 |
| IN04 | integrity | стабильный снимок | DigestEvidence | FR-IN04/SEC-IN03 |
| IN05 | identity_resolver | scope, digest, размер, байты | IdentityDecision | FR-IN05/SEC-IN04 |
| IN06 | registry_transaction | решение, evidence | RegistryReceipt | FR-IN06/SEC-IN05 |
| IN07 | handoff | receipt, текущая политика | HandoffReceipt | FR-IN07/SEC-IN06 |

```mermaid
flowchart TD
 A[IN01 Метаданные] --> B[IN02 Авторизация]
 B -->|ALLOW| C[IN03 Допуск]
 C -->|PASS| D[IN04 Стабильный снимок и SHA256]
 D -->|PASS| E[IN05 Сравнение внутри scope]
 E -->|MATCH или NEW| F[IN06 Атомарная запись]
 F -->|Подтверждено| G[IN07 Повторная авторизация и передача]
 G -->|Квитанция и evidence| H[DONE]
 A -->|Конфликт| R[REVIEW_REQUIRED]
 B -->|Нет или неизвестно| X[BLOCKED]
 C -->|Неизвестный формат| R
 D -->|Нестабильность| R
 E -->|Конфликт или неизвестное сравнение| R
 C -->|Запрет или недоступность| X
 D -->|Ошибка чтения| X
 E -->|Реестр недоступен| X
 F -->|Нет подтверждения| X
 G -->|Отказ или нет квитанции| X
```
Схема концептуальная; технический сбой любого шага обрабатывается отдельно, включая сбой журнала. Неисполненные шаги N/A с причиной. Терминальный исход неизменен, повтор новым run_id. При невозможности записать evidence — не DONE, независимый канал инцидента при наличии.
## 4. Модель данных (кандидат)
```mermaid
erDiagram
 DELIVERY ||--o{ RUN : attempts
 RUN ||--o{ STEP_RECEIPT : records
 CONTENT_OBJECT ||--o{ OCCURRENCE : referenced_by
 DELIVERY ||--o| OCCURRENCE : registers
 OCCURRENCE ||--o| HANDOFF_EVENT : schedules
 HANDOFF_EVENT ||--o| HANDOFF_RECEIPT : confirms
```
Уникальность доставки (scope, delivery_key); глобальная проверка конфликта областей требует отдельного доверенного механизма без раскрытия чужих данных. digest не unique. Сравнение и запись сериализовать внутри scope. Атомарность occurrence/evidence/outbox — кандидат; повтор передачи по устойчивому event_id. Снимок неизменяемый, не открывать повторно исходный путь. Право проверять перед чтением и передачей. Уточнить атомарность отзыва и выдачи в IAM ADR.
## 5. Алгоритмические решения
ALG-INTAKE-001: потоковый SHA-256, O(n) времени и O(b) буфера; источник https://csrc.nist.gov/projects/hash-functions ; точная редакция и локатор OPEN. ALG-INTAKE-002: фильтр scope/size/digest, затем побайтовое сравнение; O(kn) худшее для k кандидатов, ограничить бюджет без ложного NEW. ALG-INTAKE-003: идемпотентная транзакция и outbox; сравнить с синхронной передачей, источник и ADR OPEN. Стабильный снимок: сравнить неизменяемый импорт и snapshot файловой системы; проверка mtime/size сама по себе недостаточна. Выбор реализации OPEN.
## 6. Проект ПМИ
Все сценарии NOT_RUN. Синтетические данные, независимый оракул из BP, фиксировать версию кода, политики, окружение, фактические результаты и evidence.
| ID | Стимул | Оракул | Уровень |
|---|---|---|---|
| T01 | Новый разрешённый файл | 1 объект, 1 occurrence, верный digest, DONE | integration |
| T02 | Те же байты, новое имя/доставка | 1 объект, 2 occurrence | integration |
| T03 | Повтор ключа и байтов | нет нового occurrence | integration |
| T04 | То же имя, другие байты | новый объект | integration |
| T05 | Недоступный источник | BLOCKED, нет подтверждённого digest | integration |
| T06 | Запрет политики | BLOCKED, spy: 0 чтений | security |
| T07 | Неизвестный формат | REVIEW_REQUIRED, 0 передач | integration |
| T08 | Изменение во время чтения | нет подтверждённого digest | integration |
| T09 | Сбой записи | нет DONE и передачи без подтверждения | integration |
| T10 | Совпадение между scope | нет раскрытия чужого объекта | security |
| T11 | Параллельные одинаковые байты | 1 объект в scope, отдельные occurrence | concurrency |
| T12 | Повтор после BLOCKED | новый run_id, старый неизменён | integration |
| T13 | Тот же ключ, другие байты/область | конфликт, без перезаписи и раскрытия | security |
| T14 | UNKNOWN/истёкшая политика | BLOCKED, 0 чтений | security |
| T15 | Symlink/выход из scope/лимит | отказ, 0 передач | security |
| T16 | Подмена с тем же размером | нет подтверждённой стабильности | security |
| T17 | Искусственная коллизия digest | REVIEW_REQUIRED, нет объединения | unit/integration |
| T18 | Потеря квитанции после commit | нет DONE; повтор без дубля | fault injection |
| T19 | LLM недоступна | intake работает без LLM | system |
| T20 | Сбой обязательного evidence | нет DONE | fault injection |

T17 — внедрённый тестовый digest, не утверждение о найденной реальной коллизии SHA-256. T11/T18 проверять на реальной выбранной СУБД/адаптере, не только mock. T10/T13 требуют проверки наблюдаемых ответов и побочных каналов. Метрики BP: 100% регистрации/подтверждённых хешей/точности дедупликации на согласованном эталоне, ноль наблюдаемых раскрытий/ложных DONE/потерь. N/A при нулевом знаменателе. p95 и MB/s после baseline.
## 7. Протокол испытания (шаблон)
Test ID; SYS-VC; версия commit/build; fixture digest; окружение; policy version; предусловия; шаги; expected; actual; PASS/FAIL/BLOCKED/NOT_RUN; evidence URI/digest; defect ID; независимый проверяющий.
## 8. Открытые работы
Сверка XML BPMN/DMN и process-contract, FEEL, точные SYS-VC и BDR, UML классов/состояний, машинные контракты, ADR БД/снимка/outbox, fixtures и независимый review. Реализация NOT_IMPLEMENTED в рамках данного досье; существующий код ещё не инвентаризирован. CI не изменён. GATE-03 не пройден. Нормативные ссылки и формальное оформление ПМИ по ГОСТ 19.301 требуют проверки. Не считать проект ПМИ утверждённым.
