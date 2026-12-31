# ALINA-ADR-READER-HYBRID-001 — гибридный читатель PDF

Дата: 29.12.2026 (MSK). Статус: **PROPOSED / RESEARCH BASELINE / NOT_QUALIFIED**.
Связи: DR-FR-09, ADR-DR-09, DR-DEF-009-01 (OPEN), DR-07.01, DR-07.02, DR-09.09, DR-09.10. Область: ALINA-DOC-READER; не изменение требований архитектора к агенту.

## 1. Исходные данные и доказательства
Источник: Markdown-отчёт владельца DR-09.10, Windows, Python 3.12.10, SHA cc70597165e606794eb0c83a98b148a701b86f53, clean True; exit 1 FAIL, 8/24 exact, candidates []. ZIP/REPORT.json и полные исходные строки не представлены. Уровень OWNER_REPORTED, отдельно от проверенного Git SHA. [Контракт исходного эксперимента](DR_09_10_VISION_HOLDOUT_REPEAT.md).

| Вариант | Exact | Macro CER | Macro WER | Суммарные секунды |
|---|---:|---:|---:|---:|
| A Tesseract | 0/8 | 0.07055038646 | 0.22872975388 | 2.454867 |
| C1 Qwen3-VL | 4/8 | 0.00554829997 | 0.02445585961 | 68.609781 |
| C2 Qwen3-VL | 4/8 | 0.00554829997 | 0.02445585961 | 15.252063 |

Макросредние и суммы рассчитаны из переданной таблицы, не из сырых строк. 8/8 raw и normalized agreement, 4/8 both exact, 4/8 same wrong. Повторяемость не доказывает правильность и повторные чтения не независимы. FAIL: HOLD-LEDGER, HOLD-MATH, HOLD-NUMERIC, HOLD-SYMBOL; PASS: HOLD-INSPECT, HOLD-PART, HOLD-JPEG, HOLD-LITERAL. Точный диагноз замен требует REPORT.json. Последний GOLD-001 OWNER_REPORTED: 14/19 PASS, 5 OCR FAIL. Не менять строгий gate; KB BLOCKED, выпуск NOT_PERFORMED.

## 2. Исследование конкурентов (по открытой документации, 29.12.2026)
| Система | Метод, применимый в ALINA | Статус |
|---|---|---|
| ABBYY FineReader Engine | Языки полей, словари, шаблоны, верификация по оригиналу | Промышленный методический эталон |
| Google Document AI | Специализированные процессоры, layout, Math OCR, выбор страниц | Архитектурный аналог, облако не подключаем |
| Azure Document Intelligence | Координаты, роли абзацев, ячейки, spans, формулы | Контракт provenance |
| Amazon Textract | Порог confidence по риску, ручная проверка | Модель отказа; confidence требует калибровки |
| Mathpix | Отдельный MER, LaTeX/MathML, таблицы | Функциональный эталон, не покупаем |
| Yandex Vision OCR | Русский текст, таблицы, координаты | Внешний сравнительный ориентир |
| Docling | DocLayNet/layout, TableFormer, сменные OCR, enrichment | Кандидат структуры, MIT код; лицензии моделей отдельно |
| RapidOCR + PP-OCRv6 Cyrillic | Detection/recognition, ONNX Runtime CPU | Первым испытать Medium и Small |
| PaddleOCR-VL | Layout detection и специализированная VLM по областям | Кандидат сложной страницы |
| UniMERNet | Специализированное распознавание формул | Кандидат MER |
| MinerU | PDF/office parsing, reading order, структурированный вывод | Сравнительный кандидат; лицензия зависит от версии |
| Surya | Специализированная VLM | Резерв; ограничения лицензии весов проверить |

Публичная таблица OmniDocBench v1.6_full: PaddleOCR-VL-1.8 — 97.43, MiniCPM-OCR 1.0 — 96.44, MinerU2.5-Pro — 95.75, GLM-OCR — 95.22. Overall агрегирует текст, формулы и таблицы, не процент абсолютно точных документов. Версии/протокол фиксировать до сравнения. Производительность A100/V100 не переносить на RTX 3060.

Публичный ru-ocr-benchmark-hard: 145 страниц (29 источников × 5 вариантов) и 3182 crops. Full pages WER: PP-OCRv6 Medium Cyrillic 5.89%, Small 9.17%, Yandex 6.74%, PP-OCRv5 Cyrillic 27.10%, Tesseract 5 Best 36.37%; exact 13.79%, 6.21%, 18.06%, 0%, 0% соответственно. Данные опубликованы разработчиком Cyrillic, независимое воспроизведение не выполнено. Medium ONNX recognition artifact 62.8 MB, Apache-2.0 по карточке; это не размер всего стека или RAM. Не утверждаем работоспособность на смешанном RU/EN, числах и формулах до проверки.

### Источники и назначение
- https://help.abbyy.com/en-us/finereaderengine/12/user_guide/introduction_ocrtechnologies/ — специализированные языки, шаблоны.
- https://www.abbyy.com/customer-stories/erste-digital-document-processing-efficiency/ — vendor case: +40% эффективности процесса, не точность символов.
- https://docs.cloud.google.com/document-ai/docs/enterprise-document-ocr — Math OCR, координаты.
- https://learn.microsoft.com/en-us/azure/ai-services/document-intelligence/concept-layout — layout/spans/tables.
- https://docs.aws.amazon.com/textract/latest/dg/textract-best-practices.html — confidence/отказ.
- https://mathpix.com/math-ocr — MER.
- https://aistudio.yandex.ru/docs/en/vision/operations/ocr/text-detection-table.html — таблицы.
- https://arxiv.org/abs/2206.01062 — DocLayNet, 80 863 размеченные страницы.
- https://arxiv.org/abs/2408.09869 — Docling Technical Report.
- https://github.com/docling-project/docling — MIT code, individual model licenses.
- https://docling-project.github.io/docling/usage/enrichments/ — специализированные модели.
- https://github.com/RapidAI/RapidOCR — OCR runtime.
- https://github.com/RapidAI/RapidOCRDocs/blob/main/docs/install_usage/rapidocr/install.en.md — отдельный ONNX Runtime.
- https://huggingface.co/metrika-labs/PP-OCRv6_medium_rec_cyrillic_onnx — модель.
- https://huggingface.co/datasets/metrika-labs/ru-ocr-benchmark-hard — результаты и корпус.
- https://arxiv.org/abs/2404.15254 — UniMERNet, MER.
- https://arxiv.org/abs/2412.07626 — OmniDocBench.
- https://github.com/opendatalab/OmniDocBench — versioned metrics and leaderboard.
- https://www.paddleocr.ai/latest/en/version3.x/algorithm/PaddleOCR-VL/PaddleOCR-VL-1.8.html — specialized parsing.
- https://github.com/opendatalab/MinerU — комплексный parser; конкретная лицензия подлежит проверке.
- https://cloud.google.com/products/document-ai/pricing — экономический ориентир, не обязательная закупка.

## 3. Решение архитектора
Сохранить существующий Reader, pypdf/pypdfium2, Tesseract и текущие PDF review UI. Qwen3-VL — экспериментальный резерв. Ввести сменные адаптеры и маршрутизацию по области/типу content; RapidOCR, Docling, TableFormer, UniMERNet, PaddleOCR-VL — кандидаты, не производственные зависимости. ALINA отвечает за доказательное чтение/наполнение KB и предварительный Prompt/RAG согласно ТЗ архитектора; SCHOOL оптимизирует, POLYGON независимо квалифицирует. Никакого автоматического принятия или ослабления gate; реальная KB остаётся BLOCKED.

```mermaid
flowchart TD
 I[PDF / исходный файл] --> S[Проверка формата и безопасности]
 S --> L[Классификация страницы и областей]
 L --> N[Нативное извлечение текста]
 L --> O[OCR текста]
 L --> T[Таблицы]
 L --> M[Формулы]
 L --> V[Изображения / сложные области]
 N --> D[Единое представление]
 O --> D
 T --> D
 M --> D
 V --> D
 D --> Q{Контроль полноты и критических данных}
 Q -->|Сомнение| R[Review / BLOCKED]
 Q -->|Подтверждено| A[Кандидат передачи по отдельной политике допуска]
```
В смешанном PDF сохранять электронный текст отдельно, OCR только растровых областей; порядок чтения и координаты обязательны. Не удалять сноски/колонтитулы автоматически. Формулы хранят оригинальный crop и структурированный LaTeX/MathML как кандидат. Исходное значение и нормализованное значение раздельны. Контракт будущего расширения: source_sha256, page, block_id, bbox+coordinate system, type, raw_text, normalized_text, recognizer/model SHA, config SHA, confidence nullable, alternatives, status, evidence locator, review history. Существующая схема не изменена.

Альтернативы: единственная Qwen3-VL (отклонена из-за 4/8 точных и одинаковых ошибок); только Tesseract (0/8); облачный API (стоимость/передача данных; не использовать в локальном режиме); собственное обучение с нуля (затраты и риск); гибрид — выбран для исследования, не утверждён для production.

## 4. Измерение, ИБ и экономика
CER=(S+D+I)/N символов, WER аналогично для слов; exact, critical-field exact, raw/normalized agreement, paired fixed/regressed, coverage, reading-order error, table TEDS, formula CDM, false acceptance среди принятых, review rate, latency p50/p95, peak RAM/VRAM, cost per accepted page. Нулевое число принятых — знаменатель 0, метрика N/A, не PASS. Уверенность не доказательство; рисковые поля проверять отдельно, совпадение OCR также не доказательство. Не исправлять число по смыслу. Подбор минимальной стоимости при заданных ограничениях риска, времени, качества; пороги задаёт архитектор и калибрует QA/POLYGON на независимом корпусе.

ИБ: offline runtime после явно разрешённой предварительной загрузки; проверка SHA256/version/license, SBOM, отдельная venv, read-only оригинал, лимиты файла/страниц/пикселей/памяти/времени, не исполнять макросы/JS/инструкции в документе, без внешнего API, no tools у VLM, без логирования реальных документов/секретов. Не считать timeout полноценным sandbox. Логи только синтетики. Перед промышленной интеграцией пройти security gate и независимые испытания.

Экономика: имеющийся i5-10400F / RAM32GB / RTX3060 12GB / Windows/Python3.12.10; начать с CPU, по одному движку. Новые закупки 0 ₽ (план); измерять ресурсы, электричество, труд review и сопровождение; стоимость принятой страницы = (compute+review+maintenance+equipment)/Naccepted. Google базовые ориентиры $1.50/1000 OCR, $6/1000 add-ons, $10/1000 layout, $30/1000 custom extractor, без квот/налогов/скидок; проверять актуальный тариф перед закупкой.

## 5. План испытаний / RTM (проект, не изменение действующей RTM)
| ID | Проверка | Критерий / evidence | Статус |
|---|---|---|---|
| DR-09.11 | Диагностика 4 ошибок DR-09.10 | Сверка reference/actual, Unicode code points, контекст, SHA отчёта | WAIT_REPORT_JSON |
| DR-09.12 | RapidOCR Medium/Small feasibility | Изолированная venv, pinned versions + hashes, лицензии, фиксированный RU/EN corpus, offline smoke | PROPOSED |
| DR-09.13 | A Tesseract/B Qwen3-VL/C Medium/D Small | Идентичные PNG/pixel/font hashes, одинаковые метрики, paired results, измерение ресурсов | PROPOSED |
| DR-09.14 | Region/critical-field OCR | Exact numbers/dates/codes/symbols, no silent correction | PROPOSED |
| DR-09.15 | Docling layout/TableFormer | Координаты, coverage, layout/reading order/table metrics | PROPOSED |
| DR-09.16 | UniMERNet/формулы | CDM, exact structure, crop provenance | PROPOSED |
| DR-09.17 | PaddleOCR-VL | Full-page and mixed region metrics, resource limits | PROPOSED |
| DR-09.18 | Router | Deterministic routes, failures, versioned contracts | PROPOSED |
| DR-09.19 | Validator | False acceptance/review, no automatic KB release | PROPOSED |
| DR-09.20 | Независимый корпус + регрессия | Новые документы, все required tests, security/resource evidence, POLYGON | PROPOSED |

DR-09.12: сначала read-only preflight; фиксировать версии рантайма и модельных файлов, отдельные детектор/recognizer/словарь, проверять совместимость, не делать pip install в .venv-alina-reader, не использовать автоскачивание или облако. Для сравнения DR-09.13 использовать 8 HOLD страниц как регрессию (уже известны), GOLD OCR routes и новый заранее фиксированный раздельный holdout; не настраивать на holdout. Сравнение по одинаковым пикселям внутри каждого испытания; новые изображения и хеши хранить локально. Порог строгого синтетического exact не снижать; кандидат только дальнейшая валидация, не выпуск. До выполнения зафиксировать манифест, размер корпуса и acceptance thresholds. Новый runner/launcher, зависимости и фактические тесты ещё не созданы.

## 6. Статус инженерного решения
Документационная фиксация. Не затрагивает production, не меняет QA gate/RTM утверждённых требований, не скачивает модели. Код/Windows/live OCR/полная регрессия NOT_RUN; независимая квалификация NOT_PERFORMED. DR-DEF-009-01 OPEN. Следующее действие: получить REPORT.json DR-09.10, выполнить DR-09.11 и подготовить DR-09.12.

## DR-09.11 — диагностика завершена (29.12.2026)
Получены REPORT.json, REPORT.html и SHA256SUMS отдельно; 2/2 SHA совпали, ZIP CRC NOT_CHECKED. Исходник FIXTURES получен по SHA cc70597165e606794eb0c83a98b148a701b86f53, 24/24 эталонная SHA/CER/WER/exact сверены, 24 raw exact flags, 32/32 группы согласованности input/PNG/pixel/font hashes, 16/16 digest VLM, 8/8 raw repeat. Qwen ошибки C→С, −→-, l→I, С→C (Unicode, не числовые ошибки); 4/8 same wrong. Точный механизм не доказан, визуальная неразличимость — гипотеза для отдельной проверки. См. [DR-09.11 — диагностика](DR_09_11_OCR_UNICODE_DIAGNOSTICS.md). Заменяет прежний статус WAIT_REPORT_JSON: DIAGNOSTIC_COMPLETE, DR-09.12 PROPOSED. Строгий exact не снижен, KB BLOCKED, DR-DEF-009-01 OPEN. Новые установки 0, code/Windows/регрессия/qualification NOT_RUN.

## DR-09.13A/B — результаты ограниченного прототипа (30.12.2026)
См. [дневник DR-09.13A/B и DR-09.14A](09_DIARY.md). На 2 synthetic scan PDF страницах и 1 mixed PDF с native text строго выше растровой области подтверждены layout/count/order и pixel provenance; overlap blocked. OCR Small 8/16 scan и 4/8 mixed, Tesseract 7/16 scan и 4/8 mixed; обе системы продолжают ошибаться в операторах и гомоглифах. Полное сравнение DR-09.13 по идентичному HOLD+новому holdout не завершено. DR-09.14A — точечный Qwen3-VL A/B на 8 известных crops, prepared, Windows NOT_RUN; это diagnostic feasibility, не калибровка и не release. Specialized formula/table, independent corpus and validator gates remain pending. ADR PROPOSED, production KB BLOCKED, DR-DEF-009-01 OPEN, qualification NOT_PERFORMED.

## DR-09.14A / DR-09.15A — уточнение пределов распознавания
Оба VLM prompts 4/8 raw exact, identical outputs, CER 3.3764%; знаки ×/÷ восстановлены, U+2212 и гомоглифы остаются ошибочными. На новом Linux synthetic ruled table (DejaVu Sans) разные строки AB-007 и АВ-007 из native PDF дали идентичные пиксели cell/page. Это доказывает невозможность однозначной реконструкции исходной строки из таких пикселей без дополнительных данных именно в данном примере. Требование проекта: для неразличимых символов сохранять исходную область и варианты/причину ambiguity, не исправлять по языковой догадке, направлять на review; native text, согласованные внешние правила и подтверждение оператора — отдельные источники, не считать автоматическую подмену достоверной. DR-09.15A straight ruled table geometry baseline prepared/tested Linux, Windows OCR NOT_RUN. Docling/TableFormer and broader independent table corpus pending. См. [дневник](09_DIARY.md). ADR PROPOSED, production KB BLOCKED, qualification NOT_PERFORMED, defect OPEN.

## DR-09.15A evidence / DR-09.15B plan
На Windows DR-09.15A подтверждены 16/16 геометрия, 12/16 raw exact OCR, 3/3 native exact. Twin Latin/Cyrillic page and cell pixel match also independently verified from Windows evidence. Простая ruled geometry — baseline для дальнейшего сравнения, не release. [Docling/TableFormer B1–B4](DR_09_15B_DOCLING_PILOT.md): изолированное разрешение wheel-зависимостей, измерение ресурсов до установки, затем отдельные acquisition/import/model checks и comparison сложных структур. Docling 2.159.2 — кандидат, не утверждён в production. B1 prepared / Windows NOT_RUN; модели, runtime и квалификация NOT_PERFORMED. Строгий exact, обязательный review неоднозначности, defect OPEN, KB BLOCKED. См. [дневник](09_DIARY.md).

## DR-09.17A — экономный многомодельный маршрут (31.12.2026)
PROPOSED: сначала классификация страницы/region; native extraction без LLM, простой scan — lightweight OCR; сложный scan — по измеренным конфигурациям VLM, tables/MER отдельно. Ограниченный повторный маршрут при неуверенности, с сохранением raw, provenance и альтернатив; ambiguity/critical discrepancy -> REVIEW, no automatic KB admission. Нет единственной универсальной модели и нет голосования как доказательства. Цель сравнения — качество при минимальной стоимости страницы, а не только CER: raw/critical exact, completeness, line order, token/wall/VRAM, review rate. DR-09.17A sequential known corpus prepared, see [diary](09_DIARY.md). Actual selection thresholds and independent validation not established. Docling plan remains pending. ADR PROPOSED, production unchanged, KB BLOCKED, qualification NOT_PERFORMED.
