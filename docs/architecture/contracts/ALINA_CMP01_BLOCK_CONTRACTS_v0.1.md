# CMP-01 — контракты функциональных блоков

DESIGN / REVIEW_REQUIRED. [Машинные DTO](cmp01-blocks.schema.json), [реестр портов](cmp01-block-ports.json), [каноническая схема](alina-core-draft.schema.json). Внутренние opaque handles — локальные ссылки, не публичные токены и не сериализуемые секреты. Схема описывает форму ссылок, владение и срок проверяются реализацией.

```mermaid
flowchart TD
 A["01.01 Admit"] -->|"EnvelopeRef"| B["01.02 Identify"]
 B -->|"ServerContext"| C["01.03 Validate"]
 C -->|"CMP01Request"| D["01.04 Authorize"]
 D -->|"AuthorizedAdmission"| E["01.05 Commit"]
 E -->|"JobReceipt"| F["01.06 Respond"]
 A -->|"TransportReject"| F
 B & C & D & E -->|"DomainError"| F
 F --> G["HTTP response and cleanup"]
```

## 01.01 — admit

`admit(TransportMetadata) -> EnvelopeRef`; получатель: 01.02; отказ: TransportReject.

Bounded streaming body, trusted transport framing, absolute deadline, transfer permit only on success. Body and permit handles are process-local capabilities, not wire DTO. /v1/jobs maps to reference /jobs; raw ingress rejected before allocation.

**TransportMetadata**

| Поле | Тип | Обязательное |
|---|---|---|
| method | {"const": "POST"} | Да |
| target | {"const": "/jobs"} | Да |
| header_bytes | {"type": "integer", "minimum": 0} | Да |
| header_count | {"type": "integer", "minimum": 0} | Да |
| media_type | {"const": "application/json"} | Да |
| content_encoding | {"const": "identity"} | Да |
| declared_length | {"type": ["integer", "null"], "minimum": 0} | Да |
| framing_valid | {"const": true} | Да |

**EnvelopeRef**

| Поле | Тип | Обязательное |
|---|---|---|
| trace_id | {"type": "string", "minLength": 1} | Да |
| body_handle | {"type": "string", "minLength": 1} | Да |
| permit_handle | {"type": "string", "minLength": 1} | Да |
| metadata | {"$ref": "#/$defs/TransportMetadata"} | Да |

## 01.02 — identify

`identify(IdentityInput) -> ServerContext`; получатель: 01.03; отказ: DomainError.

Credential comes from trusted adapter, tenant/purpose hints checked against IAM. Credential never serialized; immutable context uses envelope trace. Denied or blocked.

**IdentityInput**

| Поле | Тип | Обязательное |
|---|---|---|
| envelope | {"$ref": "#/$defs/EnvelopeRef"} | Да |
| credential_handle | {"type": "string", "minLength": 1} | Да |
| tenant_hint | {"type": "string", "minLength": 1} | Да |
| purpose_hint | {"type": "string", "minLength": 1} | Да |

## 01.03 — validate

`validate(ValidationInput) -> CMP01Request`; получатель: 01.04; отказ: DomainError.

Resolve bounded body, require trace equality, strict JSON and JobAdmissionCommand. SHA256(JCS(profile,action,resource_id,immutable version)) profile exact composition remains ADR OPEN; never accept client digest.

**ValidationInput**

| Поле | Тип | Обязательное |
|---|---|---|
| envelope | {"$ref": "#/$defs/EnvelopeRef"} | Да |
| ctx | {"$ref": "./alina-core-draft.schema.json#/$defs/ServerContext"} | Да |

## 01.04 — authorize

`authorize(CMP01Request) -> AuthorizedAdmission`; получатель: 01.05; отказ: DomainError.

Call CMP02Request with same ctx/action/resource; require explicit allow and exact scope, epoch and revision, bind authorization_handle to digest and expiry. No JobStore reads yet.

**AuthorizedAdmission**

| Поле | Тип | Обязательное |
|---|---|---|
| request | {"$ref": "./alina-core-draft.schema.json#/$defs/CMP01Request"} | Да |
| decision_ref | {"type": "string", "minLength": 1} | Да |
| policy_revision | {"type": "string", "minLength": 1} | Да |
| revocation_epoch | {"type": "integer", "minimum": 0} | Да |
| authorization_handle | {"type": "string", "minLength": 1} | Да |

## 01.05 — commit

`commit(AuthorizedAdmission) -> JobReceipt`; получатель: 01.06; отказ: DomainError.

Reauthorize at transaction linearization; unique tenant/key, same digest replay only with current rights. Durable job and receipt required. Atomicity mechanism ADR OPEN; uncertain commit not a proof of rollback.

**AuthorizedAdmission**

| Поле | Тип | Обязательное |
|---|---|---|
| request | {"$ref": "./alina-core-draft.schema.json#/$defs/CMP01Request"} | Да |
| decision_ref | {"type": "string", "minLength": 1} | Да |
| policy_revision | {"type": "string", "minLength": 1} | Да |
| revocation_epoch | {"type": "integer", "minimum": 0} | Да |
| authorization_handle | {"type": "string", "minLength": 1} | Да |

## 01.06 — respond

`respond(ResponseInput or ResponseTransportRejectInput) -> ResponseOutcome`; получатель: HTTP client; отказ: transport failure.

Verify receipt and current permission before 202; error mapping, no raw body or secret; release permit exactly once even on cancellation. sent false does not imply rollback.

**ResponseOutcome**

| Поле | Тип | Обязательное |
|---|---|---|
| status | {"enum": [202, 400, 401, 403, 404, 405, 408, 409, 413, 415, 431, 503]} | Да |
| trace_id | {"type": "string", "minLength": 1} | Да |
| sent | {"type": "boolean"} | Да |
| permit_released | {"const": true} | Да |

## Привязка ошибок и трассы

01.01 создаёт trace до приёма либо адаптер создаёт trace для transport reject; существующий reference Admission создаёт trace только при успехе, адаптер OPEN. 01.02–05 возвращают DomainError с текущим trace, 01.06 отображает INVALID→400, DENIED→403 (аутентификация отдельно 401), CONFLICT→409, BLOCKED→503, TIMEOUT→408; REVIEW_REQUIRED/NO_EVIDENCE не являются успешным admission, 503 до согласования отдельной политики. HTTP transport 405 требует Allow. 202 только после текущего доступа и durable receipt. Все binding и lifecycle проверки runtime NOT_RUN.

Трасса TZ-M01/M08 → TZ-T01/T08 → GW-01..06; исходный альбом ALINA_COMPONENT_DETAILED_MODELS_v0.4.md, ADR-FTH-001/002/004/009. ГОСТ графическая экспертиза OPEN.
