# ALINA — CMP-18 Provenance: внутренние контракты v0.1

DESIGN_REVIEW_REQUIRED. Альбом ALG01–08. Не новые HTTP endpoints.

## DFD

```mermaid
flowchart TD
 B1["18.01 authorizeAttestation"]
 B2["18.02 pinArtifact"]
 B1 -->|"AuthorizedAttestation"| B2
 B3["18.03 resolveProvenance"]
 B2 -->|"PinnedArtifact"| B3
 B4["18.04 verifyDependencies"]
 B3 -->|"CompleteProvenanceGraph"| B4
 B5["18.05 canonicalizeManifest"]
 B4 -->|"VerifiedProvenanceInputs"| B5
 B6["18.06 signAndVerify"]
 B5 -->|"CanonicalProvenance"| B6
 B7["18.07 commitAttestation"]
 B6 -->|"VerifiedAttestationSignature"| B7
 B8["18.08 releaseAttestation"]
 B7 -->|"CommittedAttestation"| B8
 B6 --> S["Trusted signer"]
 S --> B6
 B7 --> A["CMP-17"]
 A --> B7
 B8 --> R["Authorized caller"]
```

| Блок | Метод | Вход | Выход | Получатель |
|---|---|---|---|---|
| 18.01 | authorizeAttestation | CMP18Request | AuthorizedAttestation | 18.02 |
| 18.02 | pinArtifact | AuthorizedAttestation | PinnedArtifact | 18.03 |
| 18.03 | resolveProvenance | PinnedArtifact | CompleteProvenanceGraph | 18.04 |
| 18.04 | verifyDependencies | CompleteProvenanceGraph | VerifiedProvenanceInputs | 18.05 |
| 18.05 | canonicalizeManifest | VerifiedProvenanceInputs | CanonicalProvenance | 18.06 |
| 18.06 | signAndVerify | CanonicalProvenance | VerifiedAttestationSignature | 18.07 |
| 18.07 | commitAttestation | VerifiedAttestationSignature | CommittedAttestation | 18.08 |
| 18.08 | releaseAttestation | CommittedAttestation | CMP18Result | Authorized caller |

## Инварианты и оракулы

### 18.01 — authorizeAttestation

Проверить отдельный attest mandate, tenant и актуальную policy; read не разрешает подпись.

### 18.02 — pinArtifact

Серверный immutable locator; потоковый SHA-256 и размер; запрет произвольного пути/URL.

### 18.03 — resolveProvenance

Итеративный DFS с цветами, точные версии Entity/Activity/Agent; цикл, неполнота или превышение лимита блокируют выпуск.

### 18.04 — verifyDependencies

Сверить множество SBOM с фактическими зависимостями, модель и лицензию; неизвестное → REVIEW_REQUIRED.

### 18.05 — canonicalizeManifest

Сортировать зависимости по стабильным ключам, JCS и SHA-256 массива; digest семи полей без manifest_sha256; добавить восьмое поле.

### 18.06 — signAndVerify

Подписать canonical полный manifest с domain separation и tenant binding; проверить trust chain, algorithm allowlist, отзыв ключа.

### 18.07 — commitAttestation

Pending невидим, уникальный ключ и CAS, обязательная квитанция CMP-17 для точного digest, затем committed; повтор не меняет digest.

### 18.08 — releaseAttestation

Повторно проверить digest, подпись, доступ всех зависимостей, policy и epoch; возвращать только canonical DTO; история неизменна.


## Информационное обеспечение и обоснование

Словарь: [cmp18-blocks.schema.json](cmp18-blocks.schema.json). Все поля обязательны, посторонние запрещены. Handles серверные; ключи подписи не передаются. Ключ attestation=(tenant,artifact_id,artifact_sha256,build_revision); dependency=(entity_id,entity_revision,digest) в рамках attestation. Версии артефакта, зависимостей, schema/digest profile фиксируются на попытку; актуальность полномочий проверяется заново. SHA-256 потоковых байтов O(B) времени и O(chunk) памяти; DFS O(V+E), память O(V), сортировка O(V log V). Граф лучше плоского списка для транзитивных зависимостей. W3C PROV-DM — Luc Moreau, Paolo Missier; DFS — Thomas Cormen, Charles Leiserson, Ronald Rivest, Clifford Stein, Introduction to Algorithms, 4th ed.; RFC 8785 — Anders Rundgren, Bret Jordan, Samuel Erdtman (источники альбома). Графовые ссылки уточняются версиями activity и agent. Допускается пустой список только после независимой проверки полноты. JSON Schema uniqueItems не доказывает уникальность составного ключа или отсутствие циклов. Точные лимиты графа, digest profile, алгоритм подписи и формат detached envelope OPEN. Подпись не заменяет проверку лицензии/уязвимостей. Pending и CAS не являются распределённой транзакцией с CMP-17; recovery и release fence требуют испытаний. Provenance Explorer показывает отдельно целостность, подпись, полноту и право выпуска; детали графа требуют отдельного API. Структурные тесты не доказывают подлинность подписи, авторизацию, SBOM completeness или durable commit. ГОСТ, CI и runtime NOT_QUALIFIED.
