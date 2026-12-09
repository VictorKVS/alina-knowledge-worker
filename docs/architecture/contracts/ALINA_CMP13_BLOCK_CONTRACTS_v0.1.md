# ALINA — CMP-13 Quality Validator: внутренние контракты v0.1

DESIGN_REVIEW_REQUIRED. Альбом v0.4 ALG01–09; TZ-M05/M10/M11/M15 → TZ-T05/T10/T11/T15. Не новые HTTP endpoints.

## DFD

```mermaid
flowchart TD
 B1["13.01 authorizeReviewer"]
 B2["13.02 freezeCandidate"]
 B3["13.03 resolveSealedTest"]
 B4["13.04 runQualification"]
 B5["13.05 assessGrounding"]
 B6["13.06 evaluateMetrics"]
 B7["13.07 checkDefects"]
 B8["13.08 decideReview"]
 B9["13.09 commitReceipt"]
 B1 --> B2
 B2 --> B3
 B3 --> B4
 B4 --> B5
 B5 --> B6
 B6 --> B7
 B7 --> B8
 B8 --> B9
 B9 --> G["Authorized lifecycle"]
 B9 --> A["CMP-17 Audit"]
```

Отказ доступа прекращает разрешающий маршрут. Отрицательные квитанции сохраняются; TEST не раскрывается.

| Блок | Метод | Вход | Выход | Получатель |
|---|---|---|---|---|
| 13.01 | `authorizeReviewer` | `CMP13Request` | `AuthorizedReview` | 13.02 |
| 13.02 | `freezeCandidate` | `AuthorizedReview` | `PinnedCandidate` | 13.03 |
| 13.03 | `resolveSealedTest` | `PinnedCandidate` | `FrozenQualification` | 13.04 |
| 13.04 | `runQualification` | `FrozenQualification` | `TestLedger` | 13.05 |
| 13.05 | `assessGrounding` | `TestLedger` | `GroundAssessment` | 13.06 |
| 13.06 | `evaluateMetrics` | `GroundAssessment` | `MetricReport` | 13.07 |
| 13.07 | `checkDefects` | `MetricReport` | `DefectLedger` | 13.08 |
| 13.08 | `decideReview` | `DefectLedger` | `QualificationReviewDecision` | 13.09 |
| 13.09 | `commitReceipt` | `QualificationReviewDecision` | `CMP13Result` | Authorized lifecycle / CMP-17 |

## Инварианты и оракулы

### 13.01 — authorizeReviewer

Проверить CMP-02 и независимость эксперта от канонического автора; запрет самооценки; не доверять автору из запроса.

### 13.02 — freezeCandidate

Закрепить точный digest кандидата и все зависимости; изменение любого артефакта инвалидирует испытания.

### 13.03 — resolveSealedTest

Независимый TEST и критерии до исполнения; сравнить DEV/TEST provenance, исключить пересечение групп; закрытый набор не раскрывать автору.

### 13.04 — runQualification

Изолированный POLYGON runner; каждый ожидаемый case представлен ровно один раз; PASS/FAIL требуют evidence; ERROR/NOT_RUN не PASS.

### 13.05 — assessGrounding

Проверить exact source/edition/locator/digest и независимую смысловую разметку; совпадение цитаты не доказывает следование.

### 13.06 — evaluateMetrics

Метрики retrieval, генерации, ресурсов по frozen criteria; null для неопределённой метрики; локальный judge не единственный эксперт.

### 13.07 — checkDefects

Проверить security suite, ACL, injection, revocation; критические дефекты блокируют APPROVED; отсутствие испытания не отсутствие дефектов.

### 13.08 — decideReview

APPROVED только при полном evidence, всех обязательных гейтах, 0 critical и независимом эксперте; доказанный дефект → REJECTED, недостаточность → REVIEW_REQUIRED.

### 13.09 — commitReceipt

Связать квитанцию с candidate/split/criteria/policy и субъектами; current epoch, durable commit и аудит; не раскрывать TEST; квитанция не автоматическая публикация.

## Информационное обеспечение и обоснование

Словарь: [cmp13-blocks.schema.json](cmp13-blocks.schema.json). Все поля обязательны, посторонние запрещены. Handles локальны. Кандидат, критерии, TEST, зависимости и deadline фиксируются на попытку; численные пороги OPEN. Coverage = executed/expected при expected>0, где executed включает PASS/FAIL, ERROR и NOT_RUN отражаются отдельно; для обязательных тестов требуется доказательство PASS каждого, а не только высокий средний балл. Groundedness = supported / assessed при ненулевом знаменателе; UNCERTAIN не SUPPORTED. Методология: NIST AI 600-1, Generative AI Profile (2024); Chip Huyen, AI Engineering (2025); Kalervo Järvelin и Jaana Kekäläinen, DOI 10.1145/582415.582418 (nDCG). Независимые критерии и sealed TEST предпочтительнее самооценки модели; качество и воспроизводимость judge требуют отдельного измерения. Протокол независимости, пороги, полномочия, подпись квитанции и атомарность OPEN. JSON Schema не доказывает равенство идентификаторов, независимость автора, реальную полноту, ACL, семантическую достоверность или факт commit. Runtime/CI и графическая экспертиза ГОСТ 19.701-90 OPEN.
