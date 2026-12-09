# ALINA — CMP-17 Audit Telemetry: внутренние контракты v0.1

DESIGN_REVIEW_REQUIRED. ALG01–08; TZ-M13 → TZ-T13; ADR-FTH-004/009. Не новые HTTP endpoints.

## DFD

```mermaid
flowchart TD
 A["17.01 Producer"] --> B["17.02 Metadata"]
 B --> C["17.03 Digest"]
 C --> D["17.04 Durable append"]
 D --> E["17.08 Receipt release"]
 E --> R["Authorized producer"]
 D --> F["17.05 Integrity"]
 F --> G["17.06 Telemetry"]
 F --> H["17.07 Retention"]
 G --> M["Metrics sink"]
 H --> I["Authorized auditor"]
```

| Блок | Метод | Вход | Выход | Получатель |
|---|---|---|---|---|
| 17.01 | authorizeProducer | CMP17Request | AuthorizedAuditEvent | 17.02 |
| 17.02 | minimizeMetadata | AuthorizedAuditEvent | SanitizedAuditEvent | 17.03 |
| 17.03 | fingerprintEvent | SanitizedAuditEvent | UniqueAuditEvent | 17.04 |
| 17.04 | appendDurably | UniqueAuditEvent | DurableAuditRecord | 17.08 / 17.05 |
| 17.05 | verifyIntegrity | DurableAuditRecord | IntegrityCheckedRecord | 17.06 / 17.07 |
| 17.06 | projectTelemetry | IntegrityCheckedRecord | TelemetryProjection | Metrics sink |
| 17.07 | checkRetention | AuditRetentionRequest | RetentionCheckedAudit | Authorized auditor |
| 17.08 | releaseReceipt | AuditReleaseInput | CMP17Result | Authorized producer |

## Инварианты и оракулы

### 17.01 — authorizeProducer

Проверить мандат producer, tenant, trace; DENY записывает доверенная служба; исключить рекурсивный аудит CMP-02.

### 17.02 — minimizeMetadata

Allowlist AuditEvent; исключить содержимое и секреты, использовать непрозрачный object_ref; не менять outcome.

### 17.03 — fingerprintEvent

JCS + SHA-256; ключ tenant/event_id; одинаковый digest повторно разрешает исходную квитанцию, иной digest CONFLICT; атомарная проверка в sink обязательна.

### 17.04 — appendDurably

Атомарная запись события, sequence и receipt; повтор возвращает исходную запись, не новую; только после durable commit.

### 17.05 — verifyIntegrity

Проверить цепочку по partition и независимый checkpoint; REVIEW_REQUIRED при дефекте; не заявлять WORM по одной hash chain.

### 17.06 — projectTelemetry

Проекция только разрешённых меток; без trace, principal и object_ref в labels; сбой метрик не отменяет durable receipt.

### 17.07 — checkRetention

Проверить полномочия чтения и retention/hold; не удалять автоматически; отдельный read/retention port.

### 17.08 — releaseReceipt

Проверить текущий доступ, receipt binding и durable commit; обязательный audit failure → BLOCKED; telemetry/retention не синхронные gates.


## Информационное обеспечение и обоснование

Словарь: [cmp17-blocks.schema.json](cmp17-blocks.schema.json). Все поля обязательны, посторонние запрещены. Серверные handles не доказательства сами по себе. Ключ tenant/event_id, scope доступа и partition фиксируются на попытку. SHA-256(JCS(event)), RFC 8785 — Anders Rundgren, Bret Jordan, Samuel Erdtman; W3C PROV-DM — Luc Moreau, Paolo Missier. Цепочка h_i=SHA256(canonical(tenant,partition,i,h_prev,event_digest)); формат genesis, canonical tuple, независимый anchor, подпись и WORM OPEN. Append-only предпочтительнее изменяемого журнала для расследований, но не гарантирует неизменяемость против администратора без независимого контроля. Метрики: rate=N/Δt, error_rate=failed/N (N>0), p95 с фиксированным методом квантиля. Порог нагрузки, retention, legal hold и backup recovery OPEN. Повторный запрос с тем же digest использует исходную durable запись при актуальном полномочии. AuditReleaseInput создаётся только доверенным адаптером из DurableAuditRecord. Отдельная retention ветка принимает запись и контекст аудитора, а не метрики; уточнение типизации относительно последовательности альбома. Синхронный маршрут не зависит от телеметрии. Transactional outbox необходим для согласования business commit, а не доказан этим контрактом. При отказе sink защищённая выдача блокируется. Структурные тесты не проверяют реальную атомарность, подпись, durability, авторизацию или срок хранения. ГОСТ, CI и runtime NOT_QUALIFIED.
