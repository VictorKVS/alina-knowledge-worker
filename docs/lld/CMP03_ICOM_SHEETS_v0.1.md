# CMP-03 — семь листов ICOM v0.1
DESIGN_DRAFT. Основание: CMP03_DATA_FLOW_ALBUM_v0.1.md. Индивидуальные листы, не сбалансированная формальная декомпозиция. F14 является входом IN07 (уточнение предыдущей таблицы). F16/F17 общие выходы. F11 запись и квитанция ещё требуют разделения; F12 включает разные участки передачи. Все тесты NOT_RUN.

[Графические листы IN01–07](CMP03_ICOM_SHEETS_v0.1.svg)

## IN01 — Регистрация поступления

| ICOM | Содержание |
|---|---|
| I | F01 DeliveryRequest |
| C | доверенный контекст; ключ доставки |
| O | F02 IntakeRecord → IN02, IN05, IN06; F16 StepReceipt → D3; F17 FailureResult → оркестратор |
| M | DeliveryRegistry |

Требования: FR-IN01. Испытания: T01–T04,T13 (NOT_RUN).

## IN02 — Проверка полномочий

| ICOM | Содержание |
|---|---|
| I | F02 IntakeRecord; F03 TrustedContext |
| C | текущая политика; назначение |
| O | F04 ScopeDecision → IN03; F16 StepReceipt → D3; F17 FailureResult → оркестратор |
| M | PolicyPort / CMP-02 |

Требования: FR-IN02/SEC-IN01. Испытания: T06,T10,T14 (NOT_RUN).

## IN03 — Допуск источника

| ICOM | Содержание |
|---|---|
| I | F01 source_ref; F04 ScopeDecision |
| C | пути; форматы; лимиты |
| O | F05 AdmissionResult → IN04; F16 StepReceipt → D3; F17 FailureResult → оркестратор |
| M | SourcePort |

Требования: FR-IN03/SEC-IN02. Испытания: T05,T07,T15 (NOT_RUN).

## IN04 — Контроль целостности

| ICOM | Содержание |
|---|---|
| I | F05 AdmissionResult; F06 BinaryStream |
| C | стабильность; лимиты; SHA-256 |
| O | F07 StableSnapshot; F08 DigestEvidence → IN05, IN06; F16 StepReceipt → D3; F17 FailureResult → оркестратор |
| M | SourcePort / IntegrityService |

Требования: FR-IN04/SEC-IN03. Испытания: T04,T08,T16 (NOT_RUN).

## IN05 — Идентификация объекта

| ICOM | Содержание |
|---|---|
| I | F02 IntakeRecord; F07 Snapshot; F08 Digest; F09 ScopedCandidates |
| C | scope; побайтовое сравнение; бюджет |
| O | F10 IdentityDecision → IN06; F16 StepReceipt → D3; F17 FailureResult → оркестратор |
| M | RegistryPort |

Требования: FR-IN05/SEC-IN04. Испытания: T02,T10,T11,T17 (NOT_RUN).

## IN06 — Транзакционная запись

| ICOM | Содержание |
|---|---|
| I | F02 IntakeRecord; F07 Snapshot; F08 Digest; F10 IdentityDecision |
| C | атомарность; идемпотентность |
| O | F11 RegistryReceipt → IN07; F12 Event → D2; F16 StepReceipt → D3; F17 FailureResult → оркестратор |
| M | RegistryPort / СУБД |

Требования: FR-IN06/SEC-IN05. Испытания: T03,T09,T11,T13 (NOT_RUN).

## IN07 — Передача результата

| ICOM | Содержание |
|---|---|
| I | F11 RegistryReceipt; F12 Event; F13 ScopeDecision; F14 ACK |
| C | актуальное право; подтверждение; evidence |
| O | F12 разрешённый пакет → BP-01.02; F15 IntakeReceipt → оркестратор; F16 StepReceipt → D3; F17 FailureResult → оркестратор |
| M | HandoffPort / CMP-02 |

Требования: FR-IN07/SEC-IN06. Испытания: T09,T12,T18,T20 (NOT_RUN).
