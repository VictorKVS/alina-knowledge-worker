# ALINA — CMP-19 Profile Factory (FULL): внутренние контракты v0.1

DESIGN_REVIEW_REQUIRED. Альбом ALG01–08. Не новые HTTP endpoints.

## DFD

```mermaid
flowchart TD
 B1["19.01 authorizeProfile"]
 B2["19.02 freezeCompetencies"]
 B1 -->|"AuthorizedProfile"| B2
 B3["19.03 verifyMethods"]
 B2 -->|"FrozenCompetencyMatrix"| B3
 B4["19.04 assembleMethods"]
 B3 -->|"VerifiedMethods"| B4
 B5["19.05 computeCoverage"]
 B4 -->|"MethodCandidateBody"| B5
 B6["19.06 buildEvaluation"]
 B5 -->|"ProfileCoverage"| B6
 B7["19.07 reviewCandidate"]
 B6 -->|"ProfileEvaluationBlueprint"| B7
 B8["19.08 commitProfile"]
 B7 -->|"ReviewedProfileCandidate"| B8
 B7 --> A["CMP-17"]
 A --> B7
 B8 --> R["Authorized caller"]
```

| Блок | Метод | Вход | Выход | Получатель |
|---|---|---|---|---|
| 19.01 | authorizeProfile | CMP19Request | AuthorizedProfile | 19.02 |
| 19.02 | freezeCompetencies | AuthorizedProfile | FrozenCompetencyMatrix | 19.03 |
| 19.03 | verifyMethods | FrozenCompetencyMatrix | VerifiedMethods | 19.04 |
| 19.04 | assembleMethods | VerifiedMethods | MethodCandidateBody | 19.05 |
| 19.05 | computeCoverage | MethodCandidateBody | ProfileCoverage | 19.06 |
| 19.06 | buildEvaluation | ProfileCoverage | ProfileEvaluationBlueprint | 19.07 |
| 19.07 | reviewCandidate | ProfileEvaluationBlueprint | ReviewedProfileCandidate | 19.08 |
| 19.08 | commitProfile | ReviewedProfileCandidate | CMP19Result | Authorized caller |

## Инварианты и оракулы

### 19.01 — authorizeProfile

Доверенный автор, tenant, мандат и версия каталога; не доверять author_id из JSON.

### 19.02 — freezeCompetencies

Уникальные компетенции, уровень через наблюдаемые действия; обязательный набор из каталога, не из самооценки.

### 19.03 — verifyMethods

Проверить точную версию источника, локатор, digest, права и полноту; неизвестное → REVIEW_REQUIRED.

### 19.04 — assembleMethods

Связь методик с компетенциями M:N, стабильная сортировка, уникальность ключа и ограничения.

### 19.05 — computeCoverage

covered = required ∩ verified; missing = required − covered; покрытие документарное, не доказанная способность.

### 19.06 — buildEvaluation

Рубрики, задачи, доказательства; исключить пересечение учебного и скрытого контрольного наборов.

### 19.07 — reviewCandidate

Канонический digest входов и рубрики; независимый мандат, не саморецензия; решение отдельно от digest.

### 19.08 — commitProfile

Immutable candidate, pending/committed, durable CMP-17 receipt, проверка policy и источников; только CANDIDATE/REVIEW_REQUIRED.


## Информационное обеспечение и обоснование

Все поля обязательны, посторонние запрещены. Схема: [cmp19-blocks.schema.json](cmp19-blocks.schema.json). FULL_PROPOSED, не MVP. Ключ tenant/profile/version, versioned role catalog, method_id/version/competency_id. Уровни, методики, права, рубрика и наборы фиксируются на попытку; актуальность policy проверяется снова. Set difference O(R+M) в среднем; coverage=|covered|/|required|, required непустой. Не считать документарное покрытие квалификацией. PROV-DM (Luc Moreau, Paolo Missier) связывает источник и метод. RFC 8785 (Anders Rundgren, Bret Jordan, Samuel Erdtman) — канонизация; точный digest profile OPEN. Разделение training и hidden evaluation предотвращает утечку ответов; независимый review не равен квалификации. Отсутствие подтверждённого источника блокирует метод; неполное покрытие сохраняется как REVIEW_REQUIRED, не успешная квалификация. JSON Schema не доказывает права, независимость, set equality, disjointness, реальный commit. Runtime/CI/ГОСТ NOT_QUALIFIED.
