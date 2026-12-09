# ALINA — CMP-14 Knowledge Base: внутренние контракты v0.1

DESIGN_REVIEW_REQUIRED. Альбом v0.4 ALG01–08; TZ-M05/M12 → TZ-T05/T12. Не новые HTTP endpoints. PublishedKBResult сужает CMP14Result; 14.08 — отдельный внутренний lifecycle port.

## DFD

```mermaid
flowchart TD
 A["14.01 Authorize"] --> B["14.02 Candidate"]
 B --> C["14.03 Review"]
 C --> D["14.04 Assembly"]
 D --> E["14.05 Stage"]
 E --> F["14.06 Publish"]
 F --> G["14.07 Release"]
 H["Lifecycle command"] --> I["14.08 Lifecycle"]
 I --> J["Dependency registry"]
 G --> K["Authorized caller"]
```

Отказ прекращает разрешающий маршрут. Отзыв не требует повторной публикации. Неизвестный commit не означает rollback.

| Блок | Метод | Вход | Выход | Получатель |
|---|---|---|---|---|
| 14.01 | `authorizePublication` | `CMP14Request` | `AuthorizedPublication` | 14.02 |
| 14.02 | `resolveCandidate` | `AuthorizedPublication` | `PinnedKBCandidate` | 14.03 |
| 14.03 | `verifyReview` | `PinnedKBCandidate` | `ApprovedCandidate` | 14.04 |
| 14.04 | `verifyAssembly` | `ApprovedCandidate` | `VerifiedKBAssembly` | 14.05 |
| 14.05 | `stageVersion` | `VerifiedKBAssembly` | `StagedKBVersion` | 14.06 |
| 14.06 | `publishAtomically` | `StagedKBVersion` | `PublishedKBReceipt` | 14.07 |
| 14.07 | `releaseVersion` | `PublishedKBReceipt` | `PublishedKBResult` | Authorized caller / CMP-08/10/15/16 |
| 14.08 | `applyLifecycle` | `AuthorizedLifecycleCommand` | `LifecycleReceipt` | Authorized caller / dependency registry |

## Инварианты и оракулы

### 14.01 — authorizePublication

Проверить CMP-02 и tenant, мандат публикации, expected_active_version; разрешение не означает опубликованную версию.

### 14.02 — resolveCandidate

Авторитетный immutable candidate, digest, source versions, graph/index revisions; проверить provenance и права на все зависимости.

### 14.03 — verifyReview

Квитанция CMP-13 из ReviewStore, APPROVED, 0 critical, независимый эксперт; сравнить candidate digest, критерии, политику и актуальность.

### 14.04 — verifyAssembly

Граф и READY индекс из авторитетных stores; сверить tenant, revision, digest, состав источников и полный inventory; равенство счётчиков недостаточно.

### 14.05 — stageVersion

Неизменяемый manifest и новая версия, статус APPROVED только внутри staging; digest и review/source refs; не выдавать как PUBLISHED.

### 14.06 — publishAtomically

CAS active version и authoritative epoch fence; атомарные registry/head/outbox, durable receipt, повтор по ключу; неизвестный commit → reconciliation.

### 14.07 — releaseVersion

Повторная авторизация перед выдачей, уведомление только из committed outbox; отказ выдачи не означает откат публикации.

### 14.08 — applyLifecycle

Отдельный маршрут, не продолжение 14.07; проверить мандат, CAS manifest и допустимый переход; отзыв увеличивает epoch, блокирует зависимые операции до выдачи; хранение по retention policy.

## Информационное обеспечение и обоснование

Словарь: [cmp14-blocks.schema.json](cmp14-blocks.schema.json). Все поля обязательны, посторонние запрещены. Handles локальны. Candidate, source revisions, manifest, policy и deadline фиксированы на попытку; численные пределы OPEN. Для выпуска необходимо равенство множеств ожидаемых и фактических ключей, проверка содержимого и зависимостей. Сравнение через хеш-индекс ожидаемо O(N+M), память O(N+M). RFC 8785, Anders Rundgren, Bret Jordan, Samuel Erdtman — канонизация; W3C PROV-DM, Luc Moreau, Paolo Missier — provenance; NIST AI 600-1 — оценка перед выпуском. CAS предпочтительнее безусловной перезаписи head, immutable manifest предпочтительнее редактирования опубликованной версии. Допустимые переходы: APPROVED→PUBLISHED, PUBLISHED→DEPRECATED, APPROVED/PUBLISHED/DEPRECATED→REVOKED; REVOKED терминален. DEPRECATED не выбирается для новых запусков; активный указатель при отзыве/устаревании снимается либо переключается только на отдельно проверенную версию атомарно. Retention не означает право чтения; удаление не входит в этот порт. Первый expected_active_version sentinel, точный digest profile, policy fence, каскадная invalidation и retention требуют ADR. JSON Schema проверяет форму, не независимость review, актуальность прав, полноту inventory, монотонность epoch или commit. Runtime/CI и графическая экспертиза ГОСТ 19.701-90 OPEN.
