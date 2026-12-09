# ALINA — CMP-21 Backtesting (FULL): внутренние контракты v0.1

DESIGN_REVIEW_REQUIRED. Альбом ALG01–08. Не новые HTTP endpoints.

## DFD

```mermaid
flowchart TD
 B1["21.01 authorizeRun"]
 B2["21.02 pinVersions"]
 B1 -->|"AuthorizedBacktest"| B2
 B3["21.03 sealTemporalSplit"]
 B2 -->|"PinnedBacktestInputs"| B3
 B4["21.04 isolatePredictor"]
 B3 -->|"SealedTemporalSplit"| B4
 B5["21.05 sealForecasts"]
 B4 -->|"IsolatedPredictorInput"| B5
 B6["21.06 matchTruth"]
 B5 -->|"SealedPredictions"| O["Trusted orchestrator"]
 O -->|"BacktestMatchInput"| B6
 B7["21.07 scoreForecasts"]
 B6 -->|"MatchedForecastPairs"| B7
 B8["21.08 commitBacktest"]
 B7 -->|"ScoredBacktest"| B8
 B8 --> A["CMP-17"]
 A --> B8
 B8 --> R["Authorized caller"]
```

| Блок | Метод | Вход | Выход | Получатель |
|---|---|---|---|---|
| 21.01 | authorizeRun | CMP21Request | AuthorizedBacktest | 21.02 |
| 21.02 | pinVersions | AuthorizedBacktest | PinnedBacktestInputs | 21.03 |
| 21.03 | sealTemporalSplit | PinnedBacktestInputs | SealedTemporalSplit | 21.04 |
| 21.04 | isolatePredictor | SealedTemporalSplit | IsolatedPredictorInput | 21.05 |
| 21.05 | sealForecasts | IsolatedPredictorInput | SealedPredictions | 21.06 |
| 21.06 | matchTruth | BacktestMatchInput | MatchedForecastPairs | 21.07 |
| 21.07 | scoreForecasts | MatchedForecastPairs | ScoredBacktest | 21.08 |
| 21.08 | commitBacktest | ScoredBacktest | CMP21Result | Authorized caller |

## Инварианты и оракулы

### 21.01 — authorizeRun

Доверенный мандат, уникальный tenant/run_id, UTC и origin < horizon_end.

### 21.02 — pinVersions

Точные dataset, split, algorithm, baseline, preprocessing, model и RAG index; отсутствие версии блокирует запуск.

### 21.03 — sealTemporalSplit

Сортировка, train event_at и available_at ≤ origin; test event_at > origin и ≤ horizon_end; уникальные и непересекающиеся ID.

### 21.04 — isolatePredictor

Отдельный payload только train и публичная на origin сетка; opaque target_ref не test ID; fit transforms только на train, sandbox без доступа к truth.

### 21.05 — sealForecasts

Candidate и frozen baseline на одинаковой сетке; finite predictions; seal до открытия фактов; run_id/split digest из доверенного orchestrator, не из predictor.

### 21.06 — matchTruth

Evaluator получает sealed predictions и доверенный split handle; join один-к-одному, полное покрытие, без неизвестных значений или удаления ошибок.

### 21.07 — scoreForecasts

MAE = sum(abs(predicted-actual))/N; baseline MAE на тех же парах; N>0 и конечные значения, критерии заранее.

### 21.08 — commitBacktest

Immutable pending/committed, durable CMP-17 receipt, повторная policy проверка; CANDIDATE/REVIEW_REQUIRED, не QUALIFIED.


## Информационное обеспечение и обоснование

Все поля обязательны, посторонние запрещены. Схема: [cmp21-blocks.schema.json](cmp21-blocks.schema.json). FULL_PROPOSED, не MVP. Ключ tenant/run_id; версии данных, алгоритма, baseline, preprocessing, модели, индекса, split и origin фиксируются. Orchestrator сохраняет split_handle и run identity вне sandbox; 21.05 передаёт SealedPredictions в orchestration adapter, который строит BacktestMatchInput для 21.06. Никаких truth_handle, test IDs, labels или будущих признаков в predictor DTO; сетка определяется только информацией доступной на origin. Отдельная проверка cutoff модели обязательна, неизвестный cutoff не доказывает отсутствие leakage. Rolling-origin и naive baseline: Rob J. Hyndman, George Athanasopoulos, Forecasting: Principles and Practice, 3rd ed., разделы time series cross-validation и forecast accuracy (библиографическая основа). MAE в единицах ряда, RMSE сильнее штрафует большие ошибки; MASE опциональна. Сортировка O(N log N), join по hash map и MAE O(N) в среднем; N>0. Для baseline=0 не вычислять относительное улучшение делением на ноль. Сайт показывает обе MAE, пары прогноз/факт и ограничения, не статус истинности. JSON Schema не доказывает временные сравнения, отсутствие утечки, finite arithmetic, точность расчёта или durable commit. Лимиты и критерии победы OPEN. Runtime/CI/ГОСТ NOT_QUALIFIED.
