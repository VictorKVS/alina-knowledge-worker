# ALINA — CMP-12 RAG Engineering: внутренние контракты v0.1

DESIGN_REVIEW_REQUIRED. Альбом v0.4 ALG01–09; TZ-M09 → TZ-T09/T10/T15; ADR-FTH-005/006/011. Не новые HTTP endpoints. CandidateRagResult сужает CMP12Result для MVP.

## DFD

```mermaid
flowchart TD
 B1["12.01 authorizeRagTask"]
 B2["12.02 freezeDev"]
 B3["12.03 buildCandidateSpace"]
 B4["12.04 composePipelines"]
 B5["12.05 freezeExperiment"]
 B6["12.06 runTrials"]
 B7["12.07 scoreCandidates"]
 B8["12.08 selectProfile"]
 B9["12.09 commitProfile"]
 B1 --> B2
 B2 --> B3
 B3 --> B4
 B4 --> B5
 B5 --> B6
 B6 --> B7
 B7 --> B8
 B8 --> B9
 B9 --> G["CMP-13 Quality Validator"]
 B9 --> A["CMP-17 Audit"]
```

Отказ прекращает разрешающий маршрут. TEST закрыт для проектирования.

| Блок | Метод | Вход | Выход | Получатель |
|---|---|---|---|---|
| 12.01 | `authorizeRagTask` | `CMP12Request` | `AuthorizedRagTask` | 12.02 |
| 12.02 | `freezeDev` | `AuthorizedRagTask` | `FrozenDev` | 12.03 |
| 12.03 | `buildCandidateSpace` | `FrozenDev` | `CandidateSpace` | 12.04 |
| 12.04 | `composePipelines` | `CandidateSpace` | `FeasiblePipelines` | 12.05 |
| 12.05 | `freezeExperiment` | `FeasiblePipelines` | `FrozenExperiment` | 12.06 |
| 12.06 | `runTrials` | `FrozenExperiment` | `TrialLedger` | 12.07 |
| 12.07 | `scoreCandidates` | `TrialLedger` | `CandidateScores` | 12.08 |
| 12.08 | `selectProfile` | `CandidateScores` | `SelectedRagProfile` | 12.09 |
| 12.09 | `commitProfile` | `SelectedRagProfile` | `CandidateRagResult` | CMP-13 / CMP-17 |

## Инварианты и оракулы

### 12.01 — authorizeRagTask

Проверить CMP-02, tenant, мандат и authoritative requirement/KB; закрепить DEV digest, профиль и epoch.

### 12.02 — freezeDev

Групповое разделение по источнику/редакции; запрет пересечения DEV и sealed TEST; критерии до эксперимента; TEST не выдавать проектировщику.

### 12.03 — buildCandidateSpace

Перечислить только доступные локальные chunk/encoder/metric/index варианты; ограничить число; неизменяемые версии.

### 12.04 — composePipelines

Проверить capabilities CMP-04/07/08/09; режим и fusion совместимы, graph hops только для графа; ANN и reranker лишь кандидаты.

### 12.05 — freezeExperiment

Одинаковые DEV cases, стенд, лимиты и правила остановки; зафиксировать квоту испытаний; бюджет MVP не превышать.

### 12.06 — runTrials

Изолированный локальный runner, фиксированные версии и измерения monotonic clock; записать ошибки/timeout, не исключать неудачные попытки.

### 12.07 — scoreCandidates

Recall@k, nDCG@k, p95 и ресурсная стоимость по фиксированному протоколу; нулевой gold отдельно; неполный ledger или нарушение безопасности не hard_pass.

### 12.08 — selectProfile

Сначала hard constraints, затем Pareto и фиксированная selection rule; no winner → BLOCKED; UI изменение кандидата требует повторной оценки.

### 12.09 — commitProfile

Неизменяемый CANDIDATE, current epoch, durable receipt, audit; независимый TEST CMP-13; не утверждать самостоятельно.

## Информационное обеспечение и обоснование

Словарь: [cmp12-blocks.schema.json](cmp12-blocks.schema.json). Все поля обязательны, посторонние запрещены. Handles локальны. Профиль, критерии, стенд и DEV digest фиксируются на попытку; численные пороги качества OPEN. Recall@k=|relevant ∩ retrieved@k|/|relevant| при ненулевом gold. DCG@k=sum((2^rel_i−1)/log2(i+1)); nDCG=DCG/IDCG при IDCG>0. Для p95 предлагается nearest-rank x[ceil(0.95*n)] на отсортированной выборке с индексом от 1; таймауты учитываются отдельно и не скрываются. Метрики с неопределенным знаменателем не подменять нулем без утвержденного протокола. Kalervo Järvelin и Jaana Kekäläinen, Cumulated Gain-based Evaluation of IR Techniques (2002), DOI 10.1145/582415.582418; Patrick Lewis et al., RAG (NeurIPS 2020); Chip Huyen, AI Engineering (2025). Pareto: вариант доминирует другой, если не хуже по всем критериям и строго лучше хотя бы по одному. Сначала обязательные барьеры безопасности, затем выбор из недоминируемых по утвержденному приоритету. Альтернатива оптимизации одного recall отклонена: не учитывает latency, ресурсы и безопасность. Протокол стоимости, thresholds, tie-break и точная композиция digest OPEN. JSON Schema проверяет форму, не разделение наборов, реальную метрику, Pareto, ACL или commit. Runtime/CI и графическая экспертиза ГОСТ 19.701-90 OPEN.
