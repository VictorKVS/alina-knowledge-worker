# ALINA — CMP-03 Source Registry: внутренние контракты v0.1

Статус DESIGN_REVIEW_REQUIRED. Источник: альбом v0.4, ALG01–08; TZ-M01 → TZ-T01; ADR-FTH-009. Не новые HTTP endpoints.

## DFD

```mermaid
flowchart TD
 B1["03.01 authorizeHandle"]
 B2["03.02 stageStream"]
 B3["03.03 verifyDigest"]
 B4["03.04 classifyBlob"]
 B5["03.05 buildPassport"]
 B6["03.06 storeImmutable"]
 B7["03.07 commitRegistry"]
 B8["03.08 releaseIntake"]
 B1 --> B2
 B2 --> B3
 B3 --> B4
 B4 --> B5
 B5 --> B6
 B6 --> B7
 B7 --> B8
 B8 --> P["CMP-04"]
 B8 --> A["CMP-17"]
 B8 --> G["CMP-01"]
```

Все отказы 03.01–07 идут в 03.08; последующие разрешающие шаги запрещены.

| Блок | Метод | Вход | Выход | Получатель |
|---|---|---|---|---|
| 03.01 | `authorizeHandle` | `CMP03Request` | `AuthorizedHandle` | 03.02 |
| 03.02 | `stageStream` | `AuthorizedHandle` | `StagedBytes` | 03.03 |
| 03.03 | `verifyDigest` | `StagedBytes` | `VerifiedBlob` | 03.04 |
| 03.04 | `classifyBlob` | `VerifiedBlob` | `ClassifiedBlob` | 03.05 |
| 03.05 | `buildPassport` | `ClassifiedBlob` | `SourcePassportCandidate` | 03.06 |
| 03.06 | `storeImmutable` | `SourcePassportCandidate` | `StoredObjectRef` | 03.07 |
| 03.07 | `commitRegistry` | `StoredObjectRef` | `IntakeCommitOutcome` | 03.08 |
| 03.08 | `releaseIntake` | `IntakeReleaseInput` | `CMP03Result` | CMP-01 / CMP-04 / CMP-17 |

## Инварианты и оракулы

### 03.01 — authorizeHandle

Проверить мандат CMP-02, tenant, epoch, TTL и media до открытия потока; handle не путь файловой системы.

### 03.02 — stageStream

Один неизменяемый снимок, карантин, квота, deadline, максимум 10485760 байт; фактический размер равен заявленному, прекращение чтения при превышении.

### 03.03 — verifyDigest

SHA-256 фактических байтов; сравнение с expected_sha256; несовпадение или изменение снимка → CONFLICT.

### 03.04 — classifyBlob

Сопоставить заявленный и наблюдаемый формат, проверить метки и scan profile; неизвестное или ошибка сканера не PASS; карантин при отказе.

### 03.05 — buildPassport

Сохранить origin, digest, source/edition, classification, лицензию и revision; неизвестная лицензия null не разрешает экспорт.

### 03.06 — storeImmutable

Create-if-absent в пределах tenant; при совпадении digest сравнить байты; не расширять ACL; обязательна durable write receipt.

### 03.07 — commitRegistry

Атомарная запись версии, intake и outbox; UNIQUE tenant/delivery_key; повтор того же запроса только при текущих правах; конфликт при другой семантике; проверить epoch в точке фиксации.

### 03.08 — releaseIntake

Проверить committed outbox и актуальность прав; CMP-04 получает SourceVersionRef через событие, CMP-17 аудит; очистка лишь доказанно бесхозного stage/object; неопределенность commit требует reconciliation.

## Типы, алгоритмы и ограничения

Словарь: [cmp03-blocks.schema.json](cmp03-blocks.schema.json). Все поля обязательны, неизвестные поля запрещены. Непрозрачные handles и receipts — локальные ссылки, не публичные credentials. Исходный контекст сохраняется до фиксации; размер в байтах, digest lowercase hex64 согласно канонической схеме. Алгоритм потокового SHA-256 по FIPS 180-4 имеет время O(B), память O(block_size); сравнение полных байтов предотвращает ошибочное объединение при коллизии. Альтернатива загрузки целиком отклонена по ограничению памяти. Provenance — W3C PROV-DM (Luc Moreau, Paolo Missier, редакторы), идентичность источника не сводится к digest. Ссылки: [FIPS 180-4](https://doi.org/10.6028/NIST.FIPS.180-4), [PROV-DM](https://www.w3.org/TR/prov-dm/). Transactional outbox вместо независимой отправки до commit: исключает запуск по незарегистрированному источнику; повторная доставка требует consumer dedup. Формат события и механизм атомарности остаются ADR OPEN. TTL, block size, quota, deadline, scan policy — настройки попытки, численные значения OPEN кроме максимума 10485760. JSON Schema не доказывает равенство значений, реальную целостность, долговечность или полномочия; это отдельные runtime оракулы. ГОСТ 19.701-90: графическая экспертиза OPEN.
