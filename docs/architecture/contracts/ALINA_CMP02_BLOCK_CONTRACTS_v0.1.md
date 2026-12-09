# ALINA — CMP-02 Identity Policy: внутренние контракты v0.1

Статус: DESIGN_REVIEW_REQUIRED. Источник границ: альбом v0.4, ALG01–ALG08. Трасса TZ-M01/M06/M12/M14 → TZ-T01/T06/T12/T14; ADR-FTH-004/009. Не новые HTTP endpoints.

## Схема передачи данных

```mermaid
flowchart TD
 A["02.01 Identity"] --> B["02.02 Roles"]
 B --> C["02.03 Attributes"]
 C --> D["02.04 Rules"]
 C --> E["02.05 Lineage"]
 D --> E
 E --> F["02.06 Epoch"]
 F --> G["02.07 Candidate"]
 G --> H["02.08 Audit"]
 H --> I["PEP"]
 H --> J["CMP-17"]
```

Отказ каждого блока 02.01–07 передаётся в 02.08 как PolicyFailure; разрешающие операции после отказа запрещены.

## Контракты

| Блок | Метод | Вход | Выход | Получатель |
|---|---|---|---|---|
| 02.01 | `verifyIdentity` | `IdentityCheckInput` | `VerifiedIdentity` | 02.02 |
| 02.02 | `resolveRoles` | `VerifiedIdentity` | `SubjectScope` | 02.03 |
| 02.03 | `resolveAttributes` | `SubjectScope` | `AttributeSnapshot` | 02.04 / 02.05 |
| 02.04 | `evaluateRules` | `AttributeSnapshot` | `RuleOutcome` | 02.05 |
| 02.05 | `gateLineage` | `RuleOutcome` | `ScopedOutcome` | 02.06 |
| 02.06 | `checkFreshness` | `ScopedOutcome` | `FreshOutcome` | 02.07 |
| 02.07 | `assembleDecision` | `FreshOutcome` | `DecisionCandidate` | 02.08 |
| 02.08 | `auditAndReturn` | `AuditDecisionInput` | `CMP02Result` | PEP / CMP-17 |

## Инварианты и тестовые оракулы

### 02.01 — verifyIdentity

Validate trusted credential handle, issuer, audience, session expiry and keyset. Match server context; no raw credential in output.

### 02.02 — resolveRoles

Active tenant membership, role hierarchy bounds and separation of duties; role assignments from directory only.

### 02.03 — resolveAttributes

Authoritative typed attributes only; metadata not resource payload. Bind tenant, action, purpose and snapshot revision.

### 02.04 — evaluateRules

Candidate deny-overrides; bounded deterministic evaluation, default deny; scope intersection, never union.

### 02.05 — gateLineage

Traverse all dependencies with visited set and bounded work; reject missing, cross-tenant, revoked or cyclic lineage. Scope cannot expand.

### 02.06 — checkFreshness

Compare current authoritative revision and epoch; no stale cache fallback. Separate PolicyRevocationSignal to PEP/CMP-07/09/14.

### 02.07 — assembleDecision

Check scope and binding, never publish candidate as authorization; earlier failures route to 02.08.

### 02.08 — auditAndReturn

Persist minimized CMP-17 event; require durable receipt and final current epoch check before ALLOW; failure returns DomainError.

## Типы и жизненный цикл

Машиночитаемый словарь: [cmp02-blocks.schema.json](cmp02-blocks.schema.json). Все поля обязательны, неизвестные поля запрещены. Вложенные DTO сохраняют исходную привязку запроса; credential_handle — локальная непреносимая capability, не сетевой токен. session_id также не является credential. Роли, атрибуты, scope и ревизии — данные попытки; policy snapshot и лимиты неизменяемы на попытку. TTL, deadline, пределы обхода и формат атрибутов по классификатору требуют утверждения, отсутствие настройки блокирует ALLOW.

## Обоснование и ограничения

ABAC: [NIST SP 800-162](https://csrc.nist.gov/pubs/sp/800/162/upd2/final), Vincent C. Hu и соавторы; атрибуты субъекта, объекта, действия и окружения. Пересечение прав и deny by default — консервативная проектная политика ALINA. Обход графа с visited ограничивает повторную работу; циклы проверяются отдельно по активному пути. Конкретный механизм согласованности epoch, аудит и связывание кандидата с квитанцией остаются ADR OPEN. JSON Schema проверяет форму, но не равенство вложенных значений, актуальность прав или факт записи. PEP обязан повторно проверять полномочия перед чтением и выдачей. Runtime и формальная графическая экспертиза ГОСТ 19.701-90 не выполнены.
