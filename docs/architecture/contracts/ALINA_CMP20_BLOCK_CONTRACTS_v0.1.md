# ALINA — CMP-20 Expert Lab (FULL): внутренние контракты v0.1

DESIGN_REVIEW_REQUIRED. Альбом ALG01–08. Не новые HTTP endpoints.

## DFD

```mermaid
flowchart TD
 B1["20.01 authorizeExperiment"]
 B2["20.02 freezeExperiment"]
 B1 -->|"AuthorizedExperiment"| B2
 B3["20.03 assignExperts"]
 B2 -->|"FrozenExperimentContext"| B3
 B4["20.04 collectSealedOpinions"]
 B3 -->|"IndependentAssignments"| B4
 B5["20.05 verifyArguments"]
 B4 -->|"SealedExpertOpinions"| B5
 B6["20.06 synthesizeDisagreement"]
 B5 -->|"VerifiedExpertOpinions"| B6
 B7["20.07 reviewExpertCandidate"]
 B6 -->|"ExpertSynthesis"| B7
 B8["20.08 commitExperiment"]
 B7 -->|"ReviewedExpertCandidate"| B8
 B8 --> A["CMP-17"]
 A --> B8
 B8 --> R["Authorized caller"]
```

| Блок | Метод | Вход | Выход | Получатель |
|---|---|---|---|---|
| 20.01 | authorizeExperiment | CMP20Request | AuthorizedExperiment | 20.02 |
| 20.02 | freezeExperiment | AuthorizedExperiment | FrozenExperimentContext | 20.03 |
| 20.03 | assignExperts | FrozenExperimentContext | IndependentAssignments | 20.04 |
| 20.04 | collectSealedOpinions | IndependentAssignments | SealedExpertOpinions | 20.05 |
| 20.05 | verifyArguments | SealedExpertOpinions | VerifiedExpertOpinions | 20.06 |
| 20.06 | synthesizeDisagreement | VerifiedExpertOpinions | ExpertSynthesis | 20.07 |
| 20.07 | reviewExpertCandidate | ExpertSynthesis | ReviewedExpertCandidate | 20.08 |
| 20.08 | commitExperiment | ReviewedExpertCandidate | CMP20Result | Authorized caller |

## Инварианты и оракулы

### 20.01 — authorizeExperiment

Доверенный автор и отдельный экспериментальный мандат; уникальный tenant/experiment_id, уникальные гипотезы.

### 20.02 — freezeExperiment

Точные версии гипотез и доказательств, digest и права; неизменяемый snapshot.

### 20.03 — assignExperts

Мандаты из реестра, конфликт интересов, срок, независимость групп; общая модель/данные фиксируются как риск, не доказательство независимости.

### 20.04 — collectSealedOpinions

Изолированный первый раунд; полная матрица эксперт × гипотеза; seal до раскрытия мнений.

### 20.05 — verifyArguments

Проверить точные evidence, тезис, правило вывода, ограничения и контраргумент; содержательная проверка уполномоченным экспертом.

### 20.06 — synthesizeDisagreement

Группировать по гипотезам, считать SUPPORT/REFUTE/UNKNOWN и missing, сохранять dissent; согласие не вероятность истинности.

### 20.07 — reviewExpertCandidate

Канонический digest точного заключения; независимый рецензент, не автор или участник; review отдельно от digest.

### 20.08 — commitExperiment

Pending/committed, durable CMP-17 receipt, повторная policy и evidence проверка; только CANDIDATE/REVIEW_REQUIRED, не истина.


## Информационное обеспечение и обоснование

Все поля обязательны, посторонние запрещены. Схема: [cmp20-blocks.schema.json](cmp20-blocks.schema.json). FULL_PROPOSED, не MVP. Ключ tenant/experiment_id; гипотеза (id,revision), мнение (experiment,expert,hypothesis). Зафиксированы snapshot, мандаты, критерии, модель, evidence и digest profile на попытку. Матрица assignment E×H; полнота проверяется по составному ключу; O(EH) для подсчёта и сверки. Модель аргументации Стивена Тулмина (The Uses of Argument), PROV-DM (Luc Moreau, Paolo Missier), RFC 8785 (Anders Rundgren, Bret Jordan, Samuel Erdtman) — основания проектирования. Счётчики не являются вероятностью истинности; разногласия не подавляются. Изоляция первого раунда снижает риск якоря, но не гарантирует независимость. Лимиты E,H, критерии содержательной проверки и точный digest profile OPEN. При недостаточных доказательствах REVIEW_REQUIRED; успешный статус никогда не QUALIFIED. Интерфейс сайта: матрица мнений, ссылки на основания и ограничения, раскрытие только после seal и с текущим допуском. JSON Schema не доказывает независимость, полноту матрицы, равенство digest, реальные права или durable commit. Runtime/CI/ГОСТ NOT_QUALIFIED.
