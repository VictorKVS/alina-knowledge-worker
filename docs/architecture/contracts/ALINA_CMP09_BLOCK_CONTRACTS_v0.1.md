# ALINA — CMP-09 Retriever: внутренние контракты v0.1

DESIGN_REVIEW_REQUIRED. Альбом v0.4 ALG01–09; TZ-M07/M11/M15 → TZ-T07/T11/T12/T15; ADR-FTH-004/005/011. Не новые HTTP endpoints.

## DFD

```mermaid
flowchart TD
 A["09.01 Authorize"] --> B["09.02 Scope"]
 B --> C["09.03 BM25"]
 B --> D["09.04 Vector"]
 B --> E["09.05 Fusion"]
 C --> E
 D --> E
 E --> F["09.06 Graph"]
 F --> G["09.07 Evidence"]
 G --> H["09.08 Context"]
 H --> I["09.09 Commit"]
 I --> J["CMP-10"]
```

SearchScope передаётся обеим ветвям по режиму. Null означает не выбранную ветвь, пустой массив — успешно выполненный поиск без совпадений. Вход 09.07 включает RankedSeeds внутри CandidatePaths. Отказы прекращают разрешающий маршрут.

| Блок | Метод | Вход | Выход | Получатель |
|---|---|---|---|---|
| 09.01 | `authorizeExecution` | `CMP09Request` | `AuthorizedExecution` | 09.02 |
| 09.02 | `resolveSearchScope` | `AuthorizedExecution` | `SearchScope` | 09.03 / 09.04 |
| 09.03 | `searchLexical` | `SearchScope` | `LexicalHits` | 09.05 |
| 09.04 | `searchVector` | `SearchScope` | `VectorHits` | 09.05 |
| 09.05 | `fuseRanks` | `FusionInput` | `RankedSeeds` | 09.06 |
| 09.06 | `expandGraph` | `RankedSeeds` | `CandidatePaths` | 09.07 |
| 09.07 | `validateEvidence` | `CandidatePaths` | `ValidatedEvidence` | 09.08 |
| 09.08 | `packContext` | `ValidatedEvidence` | `PackedContext` | 09.09 |
| 09.09 | `commitContext` | `PackedContext` | `CMP09Result` | CMP-10 |

## Инварианты и оракулы

### 09.01 — authorizeExecution

Проверить committed plan CMP-08, CMP-02, tenant, epoch и deadline; оригинал query разрешить из защищённого store, сверить digest.

### 09.02 — resolveSearchScope

Проверить опубликованную KB и закреплённые версии; сформировать разрешённую проекцию до поиска; отсутствующая capability → BLOCKED.

### 09.03 — searchLexical

BM25 по разрешённому корпусу; df, avgdl и статистика только разрешённой области; не запускать для VECTOR.

### 09.04 — searchVector

Локальный encoder, pinned model и metric; exact эталон либо проверенный ANN; фильтрация до поиска; не запускать для LEXICAL.

### 09.05 — fuseRanks

Для hybrid требуются обе ветви, для одиночного режима только нужная; отсутствие обязательной ветви не равно пустому результату; RRF, устойчивые tie-break по ID.

### 09.06 — expandGraph

BFS с visited seed/node, max_hops≤2 и лимитами; проверять права вершины, ребра и оснований до расширения; для режима без графа paths=[]; truncation не считать исчерпывающим поиском.

### 09.07 — validateEvidence

Разрешить canonical claim/source/edition/locator/digest; проверить все основания пути; исключить REJECTED и недоступное; не повышать verification_status.

### 09.08 — packContext

Дедупликация по claim/source/edition/locator/digest; проверка serialized tokens, top_k, max_hops; целые доказательства, без подмены цитаты; NO_EVIDENCE только при успешном поиске без оснований.

### 09.09 — commitContext

Повторная авторизация всех зависимостей и epoch перед выдачей, durable receipt, deadline; не выдавать скрытые IDs; REVIEW_REQUIRED при неполноте, DomainError при отказе.

## Информационное обеспечение и обоснование

Словарь: [cmp09-blocks.schema.json](cmp09-blocks.schema.json). Все поля обязательны, посторонние запрещены. Handles локальны; query и скрытые IDs не логируются. Профиль, бюджет и snapshot фиксированы на попытку. BM25: Stephen Robertson, Hugo Zaragoza, The Probabilistic Relevance Framework: BM25 and Beyond (2009), DOI 10.1561/1500000019. IDF=ln(1+(N-df+0.5)/(df+0.5)); score=sum IDF*tf*(k1+1)/(tf+k1*(1-b+b*dl/avgdl)). Пустой corpus возвращает пустые hits; avgdl=0 требует явно определённой обработки, не деления на ноль. RRF: Gordon V. Cormack, Charles L. A. Clarke, Stefan Buettcher (2009), DOI 10.1145/1571941.1572114; score=sum 1/(k+rank), rank начинается с 1, k>0. Альтернатива прямой суммы BM25 и cosine отклонена без калибровки шкал. BFS O(V+E) на seed для ограниченной доступной проекции, с ограничением глубины и квоты. Параметры BM25/RRF, node cap, tokenizer и точный формат digest OPEN. Кандидаты научных методов не подтверждают фактическое качество ALINA. JSON Schema проверяет форму, но не актуальность ACL, равенство версий, конечность float, валидность пути, полноту поиска или фактический commit. Runtime/CI и графическая экспертиза ГОСТ 19.701-90 OPEN.
