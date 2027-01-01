# ALINA LAB-01 — R03-C новый контролируемый набор
Дата 02.01.2027 MSK. Статус READY_FOR_WINDOWS_RUN. L01-R03/R06/R07, INV-02/05; [ТЗ](LAB_01_TZ.md), [R03-A/B](LAB_01_R01_R03A_PPOCRV5_20270101.md), [методология](LAB_01_INVENTIVE_RESEARCH_PLAN_v0.1.md).
## Цель
Проверить переносимость уже замороженных семи voting-политик A–G с прежних 16 строк на новые 14 текстов. Это **новый challenge, составленный разработчиком после заморозки кода; НЕ независимый holdout**, поскольку разработчику известны недостатки. Независимая выборка заказчика/POLYGON требуется отдельно. Известный результат E = 8/8 correct accepted при coverage 8/16 не доказательство отсутствия ошибок. Измерить реально ошибочно принятые строки, включая критические, а не только CER.
## Матрица (план)
14 новых текстов (11 с признаком critical исключительно для evaluator) × 2 шрифта (Windows Arial/Times New Roman, size 32) × 2 условия (чистый PNG и JPEG quality 45, декодированный в PNG) = 56 изображений, 44 critical-image evaluations, 28 пар изменения одного фактора, 3 движка × 56 = 168 плановых вызовов. Повторения шрифта/условия одной строки связаны, не считать 56 независимыми текстами.
| Категория | Количество уникальных строк | Объект проверки |
|---|---:|---|
| CYR | 3 | Простой текст, ё и отрицание доступа |
| MIXED_ID | 2 | Один visual twin AB-921/АВ-921, разные codepoints |
| NUM | 1 | Минус, сумма, разделители, проценты |
| DATE | 1 | Дата/время/leading zeros |
| MATH | 2 | ×, ÷, −, степень ² |
| SYMBOL | 1 | O/0/О, I/l/1, μ |
| REPEAT | 1 | О/0, повторения и нули |
| LITERAL | 1 | С/C, Н/H, О/O |
| RU_EN | 1 | Текст двух языков |
| NEGATION | 1 | Критичное «не», пункт и идентификатор |
C03/04 отличают Unicode при потенциально совпадающем растре. Проверяется факт pixel digest + размер; не предполагать совпадение для любого шрифта. JPEG только один контролируемый фактор; не менять DPI/rotation одновременно. Ссылки на каждый PNG, font/hash, fixture hashes. Не передавать labels/category/reference в decision.
## Метод и инструменты
[RUN_LAB_01_R03C_CHALLENGE.py](../../../RUN_LAB_01_R03C_CHALLENGE.py), commit 9235ca081d9856fb0b157338255898f59075da23, LF SHA256 5e3f46ebe131804884a62cae79292cefa671c8a97a402e5270f468ecb40ed8. Используется существующая Windows OCR-LAB venv, PP-OCRv5 Cyrillic и PP-OCRv6 Small (пин исходных ONNX), Tesseract рус+анг FAST (pinned exe/dictionaries, OEM1 PSM7), CPU последовательно 2 threads. Веса и исполняемые файлы проверяются до и после опыта, версии и шрифты фиксируются. Reuse старые render/tensor/dictionary/decode/changes/CLI framing и I/O guards; фиксированные исходные тензоры совпадают между Paddle engines. No install, download, LLM, inferred corrections. Ratio decisions A/G не адаптируются на challenge; проверяются LF-normalized hashes RUN_LAB_01_MULTI_OCR_REPLAY.py eb08c4c117d19fa26cf3c58a030a434b6983439d2680ebb23765ed36b636fed6 и RUN_LAB_01_SELECTIVE_REPLAY.py c98c05d9b0b7f3d3715904f681bbf4fcf09ffdec4c2199260f53ffad4080b82c.
Результаты: raw, Unicode изменения, exact/CER/WER по категории и условию, парные JPEG fixed/regressed, 7 policy risk/coverage/review, отдельный critical risk (не только all), ошибочно принятые IDs, oracle theoretical, p50/p95 nearest-rank и суммарные времена препроцессинга/инференса, загрузка, subprocess latency Tesseract включает процесс запуска (не эквивалент чистому ONNX inference), общий wall. Энергия и peak memory NOT_MEASURED: нет измерителя/заранее заданной границы. Не заявлять абсолютные энергосбережения. Ноль observed critical errors на challenge — необходимое условие дальнейшего обсуждения, не production acceptance. Неполный прогон BLOCKED, отчет и partial evidence сохраняются.
## Evidence локального теста
Linux, Pillow 13.0.0, substitute DejaVu Sans/Serif (не выдавать за Windows fonts): compile PASS, self-test 14/14 PASS, 56 фактических PNG, суммарно 639509 bytes, все 28 JPEG-paired pixel hashes изменены, Sans C03/C04 identical pixels в clean и JPEG, Serif не identical в обоих. Это фактическое наблюдение для двух конкретных substitute fonts, не OCR quality, не универсальная неразличимость. Моковые строки использованы только для теста агрегатора, не для измерения распознавания. Actual Windows asset check, font identity, OCR/inference, coverage/risk, real timings — NOT_RUN. Новых загрузок/установок/покупок 0; другие ветви и production не изменены. DR-DEF-009-01 OPEN, KB BLOCKED, qualification NOT_PERFORMED.
## После выполнения
Получить REPORT_BUNDLE.zip, перепроверить manifest / метрики / входы / collision control; сравнить E vs F по фактическим ошибкам, не выбирая правило исключительно по coverage. Любая корректировка новой политики требует нового, не использованного при настройке теста. Независимый holdout составляет/размечает владелец, затем POLYGON выполняет квалификацию по утвержденным порогам. Отдельно готовить исследования MER для математики, не осуществлять auto-correction формул, пока результат не подтвержден.
