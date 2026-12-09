# ALINA — CMP-04 Parser: внутренние контракты v0.1

Статус DESIGN_REVIEW_REQUIRED. Альбом v0.4, ALG01–09; TZ-M02/M14 → TZ-T02/T14. Не новые HTTP endpoints.

## DFD

```mermaid
flowchart TD
 A["04.01 Source"] --> B["04.02 Sandbox"]
 B -->|PDF| C["04.03 Pages"]
 B -->|TXT or MD| T["04.07 Text"]
 C --> D["04.04 Native text"]
 D -->|OCR needed| E["04.05 OCR"]
 D -->|Native only| F["04.06 Layout"]
 E --> F
 F --> G["04.08 Blocks"]
 G --> H["04.09 Coverage and commit"]
 T --> H
 H --> I["CMP-05"]
```

Отказы 04.01–08 направляются в 04.09 через ParseFailure. 04.05 принимает NativeTextCandidates как агрегат PageOrRegion и контекста, а не отдельно картинку: сохраняется связь с manifest. Все handles локальные, не сетевые credentials.

| Блок | Метод | Вход | Выход | Получатель |
|---|---|---|---|---|
| 04.01 | `verifySource` | `CMP04Request` | `VerifiedSource` | 04.02 |
| 04.02 | `launchSandbox` | `VerifiedSource` | `ParseSession` | 04.03 / 04.07 |
| 04.03 | `enumeratePages` | `PDFParseSession` | `PageManifest` | 04.04 |
| 04.04 | `extractNative` | `PageManifest` | `NativeTextCandidates` | 04.05 / 04.06 |
| 04.05 | `recognizeOCR` | `NativeTextCandidates` | `OCRCandidates` | 04.06 |
| 04.06 | `analyzeLayout` | `TextAndRegionCandidates` | `StructuredCandidates` | 04.08 |
| 04.07 | `parseText` | `TextParseSession` | `TextContentBlocks` | 04.09 |
| 04.08 | `assembleBlocks` | `StructuredCandidates` | `ContentBlocks` | 04.09 |
| 04.09 | `commitCoverage` | `BlocksAndCoverage` | `CMP04Result` | CMP-05 / caller |

## Инварианты и тестовые оракулы

### 04.01 — verifySource

Проверить CMP-02 и актуальный epoch до чтения; сравнить digest полного неизменяемого снимка и версию; лимит размера.

### 04.02 — launchSandbox

PDFParseSession только PDF; TextParseSession только TXT/MD. Запрет сети, скриптов и записи в источник; ограничение CPU/RAM/deadline.

### 04.03 — enumeratePages

Физические страницы 1..N, включая пустые; уникальность page и page_id; rotation/crop; N≤1000.

### 04.04 — extractNative

Не считать наличие text layer достаточным. Локаторы, порядок и дефекты; OCR маршрут на сомнительные регионы.

### 04.05 — recognizeOCR

Обработать только ocr_regions; локальный движок, pixel budget, confidence нормализован в [0,1] и не является вероятностью достоверности; модель версионирована.

### 04.06 — analyzeLayout

Детерминированный порядок, не выдумывать ячейки; проверка геометрии, row/col span и provenance; без OCR допускается только пустой ocr_regions.

### 04.07 — parseText

Строгий UTF-8, half-open byte offsets исходных байтов, нормализация отдельно; offset_start < offset_end, digest исходного фрагмента, ACL наследуется от источника.

### 04.08 — assembleBlocks

Точные page locator и fragment digest, ACL не расширять, уникальные block IDs, каждый блок относится к физической странице.

### 04.09 — commitCoverage

Проверить полный набор страниц и ссылки block IDs; COMPLETE только без непокрытых страниц/дефектов; повторная проверка политики, durable receipt, освобождение worker; REVIEW_REQUIRED не запускает обычный downstream.

## Типы и алгоритмическое решение

Словарь: [cmp04-blocks.schema.json](cmp04-blocks.schema.json). Все поля обязательны, посторонние запрещены; переменные локальны попытке. Координаты bbox предлагаются в единой системе PDF points после преобразования к crop, начало в левом верхнем углу; соглашение и точная формула преобразования требуют ADR. Для TXT/MD локаторы в исходных байтах, не в символах. Нормализация не меняет исходник. OCR fallback вместо OCR всех страниц снижает потенциальную лишнюю работу, но качество измеряется на корпусе; выбор движка и пороги OPEN. Ray Smith, An Overview of the Tesseract OCR Engine (ICDAR 2007), DOI 10.1109/ICDAR.2007.4376991 — кандидат для сравнения, не утверждённый движок. UTF-8: RFC 3629; provenance: W3C PROV-DM. Профиль, CPU/RAM, deadline и pixel budget — неизменяемая конфигурация попытки, конкретные значения OPEN. Ограничения альбома: 1000 страниц, 16384 символа блока, 10485760 байт исходника. JSON Schema проверяет форму, не фактическую изоляцию, равенство идентификаторов, порядок координат, покрытие или качество OCR. Runtime, CI и графическая экспертиза ГОСТ 19.701-90 OPEN.
