# ALINA — CMP-16 Knowledge API: внутренние контракты v0.1

DESIGN_REVIEW_REQUIRED. Альбом ALG01–08; TZ-M06/M12 → TZ-T06/T12; ADR-FTH-004/009. Не новые HTTP endpoints.

## DFD

```mermaid
flowchart TD
 B1["16.01 admitTransport"]
 B2["16.02 authorizeAgent"]
 B1 -->|"AuthenticatedEnvelope"| B2
 B3["16.03 resolveKnowledge"]
 B2 -->|"AuthorizedAgentQuery"| B3
 B4["16.04 boundQuery"]
 B3 -->|"BoundKnowledgeQuery"| B4
 B5["16.05 planKnowledge"]
 B4 -->|"BoundedQuery"| B5
 B6["16.06 retrieveKnowledge"]
 B5 -->|"BoundPlan"| B6
 B7["16.07 shapeResponse"]
 B6 -->|"RetrievedEvidence"| B7
 B8["16.08 releaseKnowledge"]
 B7 -->|"ScopedResponse"| B8
 B5 --> X["CMP-08"]
 X --> B5
 B6 --> Y["CMP-09"]
 Y --> B6
 B8 --> Z["CMP-17"]
 Z --> B8
 B8 --> R["Authorized caller"]
```

| Блок | Метод | Вход | Выход | Получатель |
|---|---|---|---|---|
| 16.01 | admitTransport | KnowledgeTransportAdmission | AuthenticatedEnvelope | 16.02 |
| 16.02 | authorizeAgent | AuthenticatedEnvelope | AuthorizedAgentQuery | 16.03 |
| 16.03 | resolveKnowledge | AuthorizedAgentQuery | BoundKnowledgeQuery | 16.04 |
| 16.04 | boundQuery | BoundKnowledgeQuery | BoundedQuery | 16.05 |
| 16.05 | planKnowledge | BoundedQuery | BoundPlan | 16.06 |
| 16.06 | retrieveKnowledge | BoundPlan | RetrievedEvidence | 16.07 |
| 16.07 | shapeResponse | RetrievedEvidence | ScopedResponse | 16.08 |
| 16.08 | releaseKnowledge | ScopedResponse | CMP16Result | Authorized caller |

## Инварианты и оракулы

### 16.01 — admitTransport

Проверить транспорт, размер, JSON, identity; ctx только серверный; query ≤16384.

### 16.02 — authorizeAgent

Разрешить уникальный binding из доверенного контекста; совпадение tenant/principal/purpose, TTL и текущая политика.

### 16.03 — resolveKnowledge

Точная PUBLISHED KB, версия и scope intersection; не latest.

### 16.04 — boundQuery

Серверный профиль, min лимитов, deadline и admission; при перегрузке fail closed.

### 16.05 — planKnowledge

CMP08Request из ctx/query/kb/budget; trusted scope handle вне публичного DTO; проверить plan scope, digest, версию и epoch.

### 16.06 — retrieveKnowledge

CMP09Request с ctx/plan; перепроверить основания каждого evidence, budget и epoch; timeout не NO_EVIDENCE.

### 16.07 — shapeResponse

Отфильтровать evidence, убрать paths/scores, проверить статус и top_k; digest только точного ответа.

### 16.08 — releaseKnowledge

Повторная авторизация, TTL и epoch fence; durable receipt CMP-17 связан с binding и response digest; no-store; ошибки без скрытых метаданных.

## Информационное обеспечение и обоснование

Словарь: [cmp16-blocks.schema.json](cmp16-blocks.schema.json). Все поля обязательны, посторонние запрещены. Handles — непрозрачные серверные ссылки, не клиентские доказательства. Константы MVP: top_k ≤ 10, hops ≤ 2, context ≤ 2048; остальные лимиты и rate limiting OPEN. Фиксируются query, tenant, agent, KB version, policy revision, budget и deadline на попытку; актуальность политики проверяется повторно. Пересечение разрешений исключает расширение scope; ABAC — Vincent Hu и соавторы, NIST SP 800-162 (источник альбома). RFC 9110 — Roy Fielding, Mark Nottingham, Julian Reschke: POST не гарантирует идемпотентность. W3C PROV-DM — Luc Moreau, Paolo Missier: связь квитанции с происхождением результата. Точный профиль digest и атомарный release fence OPEN.

KnowledgeReleaseReceipt и KnowledgeRelease — внутренние формы доказательства успешной выдачи, не публичный DTO. 16.08 возвращает только canonical CMP16Result; при ошибке DomainError без метаданных. Durable receipt записывается до выдачи; отзыв между проверкой и отправкой требует fence, проверяемого транспортом. Не выводить paths, internal scores, скрытые KB. UI: evidence cards с source/edition/locator, статус и trace_id; 200 FOUND/NO_EVIDENCE/REVIEW_REQUIRED, 403 DENIED, 409 CONFLICT, 503 fail closed по draft. Остальные статусы и transport resolver OPEN. Структурные тесты не доказывают scope equality, digest, авторизацию, durability или race safety. Реализация, CI, HTTP и графическая экспертиза ГОСТ OPEN.
