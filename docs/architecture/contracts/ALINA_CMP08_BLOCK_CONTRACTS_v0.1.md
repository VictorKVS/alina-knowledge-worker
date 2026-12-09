# ALINA — CMP-08 Retrieval Planner: внутренние контракты v0.1

DESIGN_REVIEW_REQUIRED. Альбом v0.4 ALG01–08; TZ-M07/M15 → TZ-T07/T15; ADR-FTH-005/011. Не новые HTTP endpoints. CMP-08 планирует, CMP-09 исполняет поиск.

## DFD

```mermaid
flowchart TD
 B1["08.01 authorizeQuery"]
 B2["08.02 resolvePublishedKB"]
 B3["08.03 scopeQuery"]
 B4["08.04 extractQueryFeatures"]
 B5["08.05 selectMode"]
 B6["08.06 allocateBudget"]
 B7["08.07 assemblePlan"]
 B8["08.08 commitPlan"]
 B1 --> B2
 B2 --> B3
 B3 --> B4
 B4 --> B5
 B5 --> B6
 B6 --> B7
 B7 --> B8
 B8 --> G["CMP-09 Retriever"]
```

Отказ прекращает разрешающий маршрут. DomainError без текста и скрытых IDs.

| Блок | Метод | Вход | Выход | Получатель |
|---|---|---|---|---|
| 08.01 | `authorizeQuery` | `CMP08Request` | `AuthorizedQuery` | 08.02 |
| 08.02 | `resolvePublishedKB` | `AuthorizedQuery` | `PinnedKB` | 08.03 |
| 08.03 | `scopeQuery` | `PinnedKB` | `ScopedQuery` | 08.04 |
| 08.04 | `extractQueryFeatures` | `ScopedQuery` | `QueryFeatures` | 08.05 |
| 08.05 | `selectMode` | `QueryFeatures` | `ModeDecision` | 08.06 |
| 08.06 | `allocateBudget` | `ModeDecision` | `BoundedPlan` | 08.07 |
| 08.07 | `assemblePlan` | `BoundedPlan` | `ValidatedPlan` | 08.08 |
| 08.08 | `commitPlan` | `ValidatedPlan` | `CMP08Result` | CMP-09 |

## Инварианты и оракулы

### 08.01 — authorizeQuery

Проверить CMP-02, цель, tenant, бюджет и deadline; запрос только из серверного контекста.

### 08.02 — resolvePublishedKB

Получить авторитетную опубликованную KB CMP-14, сверить manifest, review receipt, source versions и граф/индекс/модель; не доверять статусу request.

### 08.03 — scopeQuery

Пересечь права субъекта, цели, KB и зависимостей; пустой scope → DENIED; закрепить revision и epoch.

### 08.04 — extractQueryFeatures

Хеш оригинальных UTF-8 bytes, отдельная нормализация, локальный tokenizer; признаки идентификатора и связевого намерения не дают полномочий.

### 08.05 — selectMode

Выбрать только intersection available_modes и allowed_modes по фиксированному приоритету; отсутствие режима → BLOCKED; не предполагать готовность lexical.

### 08.06 — allocateBudget

Покомпонентный минимум request/profile/system; timeout не больше остатка монотонного deadline; исчерпание → TIMEOUT; max_hops=0 для режима без графа.

### 08.07 — assemblePlan

Канонический RetrievalPlan, точная привязка KB/query digest/mode/budget/scope/revision/epoch; digest плана; не возвращать полномочия без commit.

### 08.08 — commitPlan

Проверить актуальные зависимости, epoch и deadline; durable receipt и аудит; передать только committed plan; CMP-09 повторно проверяет права и original query digest.

## Информационное обеспечение и обоснование

Словарь: [cmp08-blocks.schema.json](cmp08-blocks.schema.json). Все поля обязательны, посторонние запрещены. Handles локальны; deadline_handle ссылается на монотонный срок, не wall-clock timestamp. Профиль и бюджет фиксированы на попытку. Канонические пределы: top_k 1–10, max_hops 0–2, max_context_tokens 1–2048, timeout_ms 1–180000. Иные пороги OPEN. Режим выбирается фильтрацией допустимых возможностей и фиксированным приоритетом, а не произвольным решением LLM. Для точных идентификаторов lexical — кандидат только при доступной проекции, для связевых запросов GRAPH_HYBRID — при готовых зависимостях. RAG: Patrick Lewis et al., NeurIPS 2020, Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks; GraphRAG: Darren Edge et al., arXiv:2404.16130; это обоснование кандидатов, не замер ALINA. Выбор режима и деградация требуют сравнительных испытаний. JSON Schema не гарантирует равенство версий, intersection, бюджет относительно запроса, реальную авторизацию или commit; это runtime оракулы. CI и графическая экспертиза ГОСТ 19.701-90 OPEN.
