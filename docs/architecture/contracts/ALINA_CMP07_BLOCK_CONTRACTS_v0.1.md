# ALINA — CMP-07 Index Builder: внутренние контракты v0.1

DESIGN_REVIEW_REQUIRED. Альбом v0.4 ALG01–08; TZ-M04/M15 → TZ-T04/T15; ADR-FTH-005/009. Не новые HTTP endpoints.

## DFD

```mermaid
flowchart TD
 B1["07.01 authorizeIndexJob"]
 B2["07.02 resolveCorpus"]
 B3["07.03 pinEmbeddingProfile"]
 B4["07.04 encodeBatches"]
 B5["07.05 validateVectors"]
 B6["07.06 stageIndex"]
 B7["07.07 verifyManifest"]
 B8["07.08 publishIndex"]
 B1 --> B2
 B2 --> B3
 B3 --> B4
 B4 --> B5
 B5 --> B6
 B6 --> B7
 B7 --> B8
 B8 --> G["CMP-08 Retrieval"]
```

Отказ прекращает разрешающий маршрут. DomainError без текста и векторов.

| Блок | Метод | Вход | Выход | Получатель |
|---|---|---|---|---|
| 07.01 | `authorizeIndexJob` | `CMP07Request` | `AuthorizedIndexJob` | 07.02 |
| 07.02 | `resolveCorpus` | `AuthorizedIndexJob` | `ResolvedCorpus` | 07.03 |
| 07.03 | `pinEmbeddingProfile` | `ResolvedCorpus` | `PinnedEmbeddingJob` | 07.04 |
| 07.04 | `encodeBatches` | `PinnedEmbeddingJob` | `RawVectors` | 07.05 |
| 07.05 | `validateVectors` | `RawVectors` | `ValidatedVectors` | 07.06 |
| 07.06 | `stageIndex` | `ValidatedVectors` | `StagedIndex` | 07.07 |
| 07.07 | `verifyManifest` | `StagedIndex` | `VerifiedManifest` | 07.08 |
| 07.08 | `publishIndex` | `VerifiedManifest` | `CMP07Result` | CMP-08 |

## Инварианты и оракулы

### 07.01 — authorizeIndexJob

Проверить CMP-02 и tenant до чтения; зафиксировать граф, модель и профиль; повтор block_id запрещён.

### 07.02 — resolveCorpus

Канонический текст и digest из CMP-04; полный набор уникальных разрешённых блоков, версия графа неизменна.

### 07.03 — pinEmbeddingProfile

Сверить веса и токенизатор CMP-16, размерность, metric, dtype и лимиты; не смешивать пространства моделей.

### 07.04 — encodeBatches

Локальный encoder, без сети; каждый блок ровно один результат; превышение token budget не обрезать молча; timeout не READY.

### 07.05 — validateVectors

Проверить конечность всех значений, размерность D, ненулевую норму для COSINE, ключ и digest канонических байтов; ACL наследуется от блока.

### 07.06 — stageIndex

Изолированное пространство tenant/graph/model/profile; stage не доступен поиску; EXACT baseline либо ANN после измерений, параметры версионированы.

### 07.07 — verifyManifest

Прочитать фактический inventory; expected_keys = actual_keys, сравнить digest каждого вектора и ACL; совпадения только счётчиков недостаточно. READY здесь кандидат, не публикация.

### 07.08 — publishIndex

Повторный authoritative epoch fence и граф/model guard; durable receipt и atomic publish/outbox; отзыв блокирует выдачу; неполный индекс не READY.

## Информационное обеспечение и обоснование

Словарь: [cmp07-blocks.schema.json](cmp07-blocks.schema.json). Все поля обязательны, посторонние запрещены. Handles локальны, не сетевые токены. Профиль и лимиты неизменяемы на попытку; численные значения OPEN. Для N векторов размерности D точный поиск O(ND), память сырых FLOAT32 векторов 4ND байт без метаданных; это оценка, не замер. Косинусная метрика требует ненулевых норм. ANN — кандидат HNSW, Yu. A. Malkov, D. A. Yashunin, DOI 10.1109/TPAMI.2018.2889473; сравнить recall@k и latency по точному эталону. Конкретный engine, metric, dtype и канонические байты (endian, signed zero, округление) требуют ADR. JSON Schema не гарантирует конечность Python float, размерность относительно профиля, полноту inventory, одинаковые ACL или атомарность. Индекс полнотекстовый и графовый не добавляются как новые блоки: текущий альбом предусматривает векторную проекцию, расширение требует отдельного согласования. Runtime, CI и графическая экспертиза ГОСТ 19.701-90 OPEN.
