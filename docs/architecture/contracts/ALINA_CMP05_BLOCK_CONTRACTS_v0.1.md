# ALINA — CMP-05: внутренние контракты v0.1

DESIGN_REVIEW_REQUIRED. Альбом v0.4 ALG01–08; TZ-M03 → TZ-T03. Не новые HTTP endpoints.

## DFD

```mermaid
flowchart TD
 B1["05.01 authorizeBatch"]
 B2["05.02 restoreFragments"]
 B3["05.03 segmentWindows"]
 B4["05.04 proposeClaims"]
 B5["05.05 verifySpans"]
 B6["05.06 classifyClaims"]
 B7["05.07 scopeAndDeduplicate"]
 B8["05.08 commitClaims"]
 B1 --> B2
 B2 --> B3
 B3 --> B4
 B4 --> B5
 B5 --> B6
 B6 --> B7
 B7 --> B8
 B8 --> G["CMP-06 Graph Builder"]
```

Все отказы прекращают разрешающий маршрут; DomainError с trace, без текста и секретов.

| Блок | Метод | Вход | Выход | Получатель |
|---|---|---|---|---|
| 05.01 | `authorizeBatch` | `CMP05Request` | `AuthorizedBatch` | 05.02 |
| 05.02 | `restoreFragments` | `AuthorizedBatch` | `GroundedFragments` | 05.03 |
| 05.03 | `segmentWindows` | `GroundedFragments` | `ExtractionWindows` | 05.04 |
| 05.04 | `proposeClaims` | `ExtractionWindows` | `RawProposals` | 05.05 |
| 05.05 | `verifySpans` | `RawProposals` | `SpanCheckedProposals` | 05.06 |
| 05.06 | `classifyClaims` | `SpanCheckedProposals` | `ClassifiedClaims` | 05.07 |
| 05.07 | `scopeAndDeduplicate` | `ClassifiedClaims` | `ScopedClaims` | 05.08 |
| 05.08 | `commitClaims` | `ScopedClaims` | `CMP05Result` | CMP-06 |

## Инварианты и оракулы

### 05.01 — authorizeBatch

Проверить CMP-02 для каждого блока до чтения; tenant, версия парсера и профиль фиксированы; смешанные версии отклонить.

### 05.02 — restoreFragments

Материализовать канонические байты из RepresentationStore; сверить source/edition/locator/revision/digest; не доверять тексту запроса.

### 05.03 — segmentWindows

Локальный токенизатор, half-open UTF-8 byte offsets, overlap < window_budget, общий бюджет; ни одного разреза внутри UTF-8 символа.

### 05.04 — proposeClaims

Локальная модель, фиксированные хеши prompt/weights, schema constrained output; запрет tools/egress; лимит кандидатов и deadline.

### 05.05 — verifySpans

Сверять quote.encode UTF-8 с точным canonical[start:end]; интервал внутри окна и блока; неверный span исключить, не исправлять эвристически.

### 05.06 — classifyClaims

Отличать наблюдение от интерпретации; сохранить отрицание, время, условность; UNKNOWN и неоднозначность → REVIEW_REQUIRED; никогда VERIFIED.

### 05.07 — scopeAndDeduplicate

Канонический ключ tenant/profile/ground/statement; не объединять противоречия; пересечение ACL всех оснований, пустое → отказ.

### 05.08 — commitClaims

Транзакция claims/audit outbox, идемпотентность, current epoch и durable receipt; повтор только при текущих правах; никакого VERIFIED.

## Информационное обеспечение и обоснование

Словарь: [cmp05-blocks.schema.json](cmp05-blocks.schema.json). Все поля обязательны, посторонние запрещены. Локальные handles не сетевые токены. Окно и цитата используют абсолютные байтовые смещения внутри канонического блока. Для бюджета W и overlap O шаг W−O > 0; для N токенов число окон max(1, ceil((N−W)/(W−O))) при N>0, пустой текст не создаёт окно. Это оценка до коррекции границ UTF-8. Альтернатива фиксированного размера в символах отклонена: не гарантирует бюджет модели. UTF-8 — RFC 3629; JCS — RFC 8785, Anders Rundgren, Bret Jordan, Samuel Erdtman; provenance — W3C PROV-DM, Luc Moreau, Paolo Missier. Точная цитата подтверждает соответствие байтов, но не логическое следование; классификация не является верификацией. Профиль токенизатора, модель, лимиты и пороги фиксируются на попытку; численные значения OPEN. Точная композиция ключа, представление PDF/figure canonical bytes и транзакционная связка остаются ADR OPEN. Схема проверяет форму, не равенство значений, реальную семантику, ACL или факт commit. Runtime, CI и графическая экспертиза ГОСТ 19.701-90 OPEN.
