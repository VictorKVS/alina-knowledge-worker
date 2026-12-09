# ALINA — CMP-22 Knowledge Export (FULL): внутренние контракты v0.1

DESIGN_REVIEW_REQUIRED. Альбом ALG01–08. Не новые HTTP endpoints.

## DFD

```mermaid
flowchart TD
 B1["22.01 authorizeExport"]
 B2["22.02 freezeExportSet"]
 B1 -->|"AuthorizedExport"| B2
 B3["22.03 minimizeExport"]
 B2 -->|"FrozenExportSet"| B3
 B4["22.04 validateExportPaths"]
 B3 -->|"PermittedExportProjection"| B4
 B5["22.05 sealExport"]
 B4 -->|"SafeExportPaths"| B5
 B6["22.06 signExport"]
 B5 -->|"SealedExportPayload"| B6
 B7["22.07 deliverExport"]
 B6 -->|"SignedExportPayload"| B7
 B8["22.08 auditExport"]
 B7 -->|"ConfirmedExportDelivery"| B8
 B8 --> A["CMP-17"]
 A --> B8
 B8 --> R["Authorized caller"]
```

| Блок | Метод | Вход | Выход | Получатель |
|---|---|---|---|---|
| 22.01 | authorizeExport | CMP22Request | AuthorizedExport | 22.02 |
| 22.02 | freezeExportSet | AuthorizedExport | FrozenExportSet | 22.03 |
| 22.03 | minimizeExport | FrozenExportSet | PermittedExportProjection | 22.04 |
| 22.04 | validateExportPaths | PermittedExportProjection | SafeExportPaths | 22.05 |
| 22.05 | sealExport | SafeExportPaths | SealedExportPayload | 22.06 |
| 22.06 | signExport | SealedExportPayload | SignedExportPayload | 22.07 |
| 22.07 | deliverExport | SignedExportPayload | ConfirmedExportDelivery | 22.08 |
| 22.08 | auditExport | ConfirmedExportDelivery | CMP22Result | Authorized caller |

## Инварианты и оракулы

### 22.01 — authorizeExport

Отдельный мандат export, доверенный recipient, цель, scope, срок; право чтения не означает передачу.

### 22.02 — freezeExportSet

Точные версии CMP-18, транзитивное замыкание зависимостей, полнота и лимиты; не допускать необъявленные объекты.

### 22.03 — minimizeExport

Пересечение scope и лицензий для всех данных/метаданных; изменение состава требует нового согласования digest.

### 22.04 — validateExportPaths

Canonical relative paths, исключить traversal, абсолютные пути, symlinks, special files, коллизии и превышение бюджета; открыть только immutable ID.

### 22.05 — sealExport

Потоковые точные байты, member digest/size, manifest и payload SHA-256; закрытое временное хранилище.

### 22.06 — signExport

Независимый review точного manifest/payload, recipient и scope; доверенный signer, проверка подписи и текущих прав; защищённый транспорт отдельно.

### 22.07 — deliverExport

Повторная авторизация и epoch, durable intent, передача exact bytes, подтверждение получателя; при неопределённости reconciliation, не слепой retry.

### 22.08 — auditExport

Сверить delivery receipt, записать durable CMP-17 аудит, повторно проверить право выдачи; DELIVERED только при подтверждении, факт передачи сохранять даже при последующем отказе.


## Информационное обеспечение и обоснование

Все поля обязательны, посторонние запрещены. Схема: [cmp22-blocks.schema.json](cmp22-blocks.schema.json). FULL_PROPOSED, не MVP. Ключ tenant/package_id; delivery intent связывает recipient, manifest, payload и scope; все версии, срок и policy фиксируются на попытку и перепроверяются перед передачей. DFS closure O(V+E); потоковое хеширование O(B), память O(chunk). RFC 8493 (John Kunze и соавторы) — BagIt как кандидат; RFC 8785 (Anders Rundgren, Bret Jordan, Samuel Erdtman) — канонизация; W3C PROV-DM (Luc Moreau, Paolo Missier) — происхождение. Точный формат пакета, policy путей, подпись, транспорт, лимиты и механизм reconciliation OPEN. Проверки путей должны учитывать Unicode, регистр, разделители, Windows reserved names и распаковку. Не считать строковый path безопасным по одной JSON Schema; SafeExportPaths содержит серверную квитанцию, не доказательство её подлинности. Подпись не шифрует данные. ExportDeliveryAudit — внутреннее доказательство фиксации, не публичный DTO. При неопределённом исходе не выдавать DELIVERED, фиксировать intent и проверять факт доставки; повтор запрещён до reconciliation. При отзыве после отправки не утверждать уничтожение внешней копии. Сайт показывает исключительно разрешённую карточку пакета, статус, digest и квитанцию; не раскрывает запрещённые зависимости. Структурные тесты не доказывают авторизацию, лицензии, безопасность распаковки, подпись или доставку. Runtime/CI/ГОСТ NOT_QUALIFIED.
