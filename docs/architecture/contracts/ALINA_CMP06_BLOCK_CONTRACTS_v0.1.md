# ALINA — CMP-06 Graph Builder: внутренние контракты v0.1

DESIGN_REVIEW_REQUIRED. Альбом v0.4 ALG01–08; TZ-M03 → TZ-T03/TZ-T07; ADR-FTH-003/009. Не новые HTTP endpoints.

## DFD

```mermaid
flowchart TD
 B1["06.01 authorizeDelta"]
 B2["06.02 resolveGrounds"]
 B3["06.03 normalizeNodes"]
 B4["06.04 validateRelations"]
 B5["06.05 preserveConflicts"]
 B6["06.06 calculateScope"]
 B7["06.07 stageRevision"]
 B8["06.08 commitRevision"]
 B1 --> B2
 B2 --> B3
 B3 --> B4
 B4 --> B5
 B5 --> B6
 B6 --> B7
 B7 --> B8
 B8 --> G["CMP-07 Index Builder"]
```

Все отказы прекращают разрешающий маршрут; DomainError с техническим trace, без содержимого.

| Блок | Метод | Вход | Выход | Получатель |
|---|---|---|---|---|
| 06.01 | `authorizeDelta` | `CMP06Request` | `AuthorizedDelta` | 06.02 |
| 06.02 | `resolveGrounds` | `AuthorizedDelta` | `GroundedDelta` | 06.03 |
| 06.03 | `normalizeNodes` | `GroundedDelta` | `NodeProjection` | 06.04 |
| 06.04 | `validateRelations` | `NodeProjection` | `ValidatedEdges` | 06.05 |
| 06.05 | `preserveConflicts` | `ValidatedEdges` | `ConflictAwareProjection` | 06.06 |
| 06.06 | `calculateScope` | `ConflictAwareProjection` | `ScopedProjection` | 06.07 |
| 06.07 | `stageRevision` | `ScopedProjection` | `StagedRevision` | 06.08 |
| 06.08 | `commitRevision` | `StagedRevision` | `CMP06Result` | CMP-07 |

## Инварианты и оракулы

### 06.01 — authorizeDelta

Проверить CMP-02 и tenant до чтения; expected_revision = delta.base_revision = head; immutable snapshot.

### 06.02 — resolveGrounds

Разрешить все claim IDs, включая основания и концы рёбер из базы; сверить канонические evidence и digest, статус и права; отсутствие или подмена → отказ.

### 06.03 — normalizeNodes

Стабильный tenant/claim_id; одинаковый ID с другим payload → CONFLICT; не сливать сходные по смыслу утверждения.

### 06.04 — validateRelations

Только SUPPORTS/REFUTES/RELATED; оба конца и каждое основание существуют в проекции; не выводить истинность из типа связи.

### 06.05 — preserveConflicts

Сохранять REFUTES и противоположные утверждения; отдельная запись review; не удалять данные и не повышать статус автоматически.

### 06.06 — calculateScope

Пересечение прав вершины, оснований, политики и для ребра обоих концов; пустое пересечение → отказ; проверить также затронутые существующие рёбра.

### 06.07 — stageRevision

Канонический snapshot, digest, parent revision и точные счётчики; stage не head и не доступен индексу.

### 06.08 — commitRevision

CAS ожидаемой ревизии и authoritative epoch fence в точке commit; атомарные head/revision/outbox; durable receipt; неопределённый commit — reconciliation, не слепой повтор.

## Информационное обеспечение и обоснование

Словарь: [cmp06-blocks.schema.json](cmp06-blocks.schema.json). Все поля обязательны, посторонние запрещены. Handles — локальные ссылки, не сетевые токены. Snapshot, revision, policy и deadline фиксируются на попытку; численные пределы OPEN. Вершина здесь представляет claim, не автоматически разрешённую реальную сущность. Сложность проверки ссылочной целостности при хеш-индексе ожидаемо O(V+E+G), G — число ссылок на основания; память O(V+E+G) для полной проекции. Альтернатива сканирования всех вершин для каждого ребра даёт худшую масштабируемость. Канонизация RFC 8785 (Anders Rundgren, Bret Jordan, Samuel Erdtman); происхождение W3C PROV-DM (Luc Moreau, Paolo Missier). CAS и transactional outbox предотвращают потерю конкурентных изменений и выдачу неподтверждённой ревизии при корректной реализации. Точный digest profile, graph storage, atomic epoch fence и лимиты требуют ADR. Scope — пересечение, не объединение; JSON Schema не доказывает актуальность прав, ссылочную целостность, равенство digest, отсутствие конфликтов или реальный commit. Runtime/CI и графическая экспертиза ГОСТ 19.701-90 OPEN.
