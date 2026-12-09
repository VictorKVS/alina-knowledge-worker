# ALINA — CMP-15 Agent Configuration: внутренние контракты v0.1

DESIGN_REVIEW_REQUIRED. Альбом v0.4 ALG01–08; TZ-M09/M16 → TZ-T09/T16. Не новые HTTP endpoints. ApprovedConfigResult сужает CMP15Result. 15.08 отдельный lifecycle port.

## DFD

```mermaid
flowchart TD
 A["15.01 Authorize"] --> B["15.02 Dependencies"]
 B --> C["15.03 Compatibility"]
 C --> D["15.04 Fingerprint"]
 D --> E["15.05 Review"]
 E --> F["15.06 Register"]
 F --> G["15.07 Release"]
 G --> H["CMP-10"]
 I["Lifecycle command"] --> J["15.08 Lifecycle"]
 J --> K["Dependency registry"]
```

Отказ прекращает разрешающий маршрут. Регистрация и активация различаются.

| Блок | Метод | Вход | Выход | Получатель |
|---|---|---|---|---|
| 15.01 | `authorizeBinding` | `CMP15Request` | `AuthorizedBinding` | 15.02 |
| 15.02 | `pinDependencies` | `AuthorizedBinding` | `PinnedDependencies` | 15.03 |
| 15.03 | `checkCompatibility` | `PinnedDependencies` | `CompatibleTuple` | 15.04 |
| 15.04 | `fingerprintTuple` | `CompatibleTuple` | `FingerprintedTuple` | 15.05 |
| 15.05 | `verifyEvaluation` | `FingerprintedTuple` | `ApprovedTuple` | 15.06 |
| 15.06 | `registerManifest` | `ApprovedTuple` | `RegisteredManifest` | 15.07 |
| 15.07 | `releaseManifest` | `RegisteredManifest` | `ApprovedConfigResult` | Authorized caller / CMP-10 |
| 15.08 | `applyConfigLifecycle` | `AuthorizedConfigCommand` | `ConfigLifecycleReceipt` | Authorized caller / dependency registry |

## Инварианты и оракулы

### 15.01 — authorizeBinding

Проверить CMP-02 и tenant, серверную привязку agent_id и мандат конфигурирования; не доверять receipt из запроса.

### 15.02 — pinDependencies

Разрешить canonical KB/PROMPT/RAG/model и digest всех зависимостей; проверить доступ и актуальность.

### 15.03 — checkCompatibility

Проверить PUBLISHED KB, APPROVED prompt/RAG, соответствие KB и версии индекса/encoder, schema/tool policy, бюджет MVP и окно модели.

### 15.04 — fingerprintTuple

SHA-256 канонического tuple с agent/tenant, policy и зависимостями; не включать сам digest или evaluation receipt в оцениваемый payload.

### 15.05 — verifyEvaluation

Авторитетная квитанция CMP-13 для точного candidate digest, независимость, критерии, актуальная политика, 0 critical.

### 15.06 — registerManifest

Неизменяемый APPROVED manifest и binding; scope не шире мандата и KB; atomic commit и audit, epoch fence; регистрация не активация.

### 15.07 — releaseManifest

Повторно проверить binding, зависимости, срок, epoch и durable receipt; запуск только через CMP-10 admission.

### 15.08 — applyConfigLifecycle

Отдельный маршрут; CAS active digest, null означает отсутствие активного указателя; activate/rollback только актуальный APPROVED target; revoke необратим, увеличивает epoch, снимает указатель если target активен.

## Информационное обеспечение и обоснование

Словарь: [cmp15-blocks.schema.json](cmp15-blocks.schema.json). Все поля обязательны, посторонние запрещены. Handles локальны. Версии компонентов, policy, budget и deadline фиксированы на попытку. Канонизация RFC 8785 (Anders Rundgren, Bret Jordan, Samuel Erdtman); W3C PROV-DM (Luc Moreau, Paolo Missier); NIST AI 600-1. Раздельные candidate digest и final manifest digest исключают циклическую зависимость от evaluation receipt. Точный профиль обоих digest OPEN. В отличие от изменяемого конфига, immutable tuple позволяет воспроизвести оценку и безопасно проверить rollback. Откат не восстанавливает отозванные полномочия; target проверяется заново. Контекстное окно: input + output reserve ≤ model window с учётом overhead. MVP top_k≤10, hops≤2, context≤2048. Точные механизм CAS/fence, атомарность binding и manifest, лимиты и совместимость моделей OPEN. JSON Schema проверяет форму, не равенство версий, актуальность ACL, независимость оценки, digest или реальный commit. Runtime/CI и графическая экспертиза ГОСТ 19.701-90 OPEN.
