# DR-09.05 — сравнение Tesseract OCR и Windows OCR
28.12.2026 | DR-FR-09 / DR-T09A / DR-T09B | DR-ADR-DEV-09E | DR-DEF-009-01 OPEN

## Причина и решение
DR-09.04: visual template challenger 5/18 target correct на Linux/Windows; без интеграции. Ранее несколько прочтений Tesseract допускали одинаковую ошибку. Использовать другой локальный стек WinRT Windows.Media.Ocr как challenger, а не изменять параметры по прежнему holdout. Microsoft Learn: https://learn.microsoft.com/en-us/uwp/api/windows.media.ocr.ocrengine — TryCreateFromLanguage, RecognizerLanguage, MaxImageDimension, RecognizeAsync, Lines. Взята схема WinRT из существующего ocr.ps1; отдельный bridge сохраняет исходные строки и фиксирует фактический язык, runtime не меняется. Альтернативы: новый внешний OCR/VLM (стоимость/загрузка моделей/данных), повторная настройка Tesseract (коррелированность), ручная сверка (безопасна, но требует времени).

## Метод
4 новых одноколоночных synthetic full-page fixtures RU-LEDGER, EN-ORDER, MIX-CONTROL, MIX-NOTICE; цифры, суммы, даты, S/5/$, формулы, смешанный язык. 2 шрифта (Windows Arial/Times; Linux DejaVu Sans/Serif; SHA), 3 профиля CLEAN, JPEG45, SMALL_BLUR; 12 страниц. После искажений фиксируется RGB PNG, размер, input SHA и pixel SHA; Tesseract stdin и WinRT через локальный PNG получают одни и те же байты. JPEG45 и SMALL_BLUR — искажения растра, НЕ испытание контейнеров JPEG/PDF. Tesseract production baseline rus+eng PSM6, текущий локальный model environment; WinRT explicit ru-RU для русских/смешанных, en-US для английской страницы, actual language записывается (требуется тот же primary language). Разные language policies являются ограничением сравнения, не попыткой скрыть недостатки одного движка. Без скачивания языковых пакетов, missing → BLOCKED; ошибка → ERROR. Тайм-аут 25 s на вызов; Windows timing включает запуск PowerShell, Tesseract — запуск CLI, предварительная проверка и генерация исключены, суммы не являются чистым inference benchmark. 24 observations, максимум 1400×900, generated files only в temp. Контроль exact text (только CRLF/CR и один конечный newline эквивалентны), CER/WER, 45 критических строк на движок (exact по позиции, без substring и подстановок). Pair categories same_exact/same_wrong/different/unavailable. Даже одинаковый ошибочный текст — FAIL. Ожидается полная матрица, кандидаты только если оба движка измерены на всех входах и конкретный движок 12/12 exact. Кандидат — только для последующих испытаний, не production PASS. Никакого объединения/исправления текстов. 0 ₽ новых закупок, без новых зависимостей. Не квалификация, не оценка реальных документов/таблиц, наклона и сложной сегментации.

## Результаты
Linux: 10/10 новых контрактных тестов PASS (1.152 s), 24/24 BLOCKED в основном опыте (12 OCR_LANGUAGE_MISSING и 12 WINDOWS_OCR_UNAVAILABLE), 12/12 пар с одинаковым input/pixel SHA. Кандидатов нет, CER/WER не измерены для основной матрицы. Дополнительный локальный smoke EN-ORDER CLEAN с Tesseract 5.5.0 eng (вне матрицы) FAIL: CER 0.019417475728155338, WER 0.15, 3/4 critical lines, пробелы в уравнении; не считать результатом production rus+eng. WinRT bridge не исполнялся на Linux.
Полная регрессия нового SHA, Windows и независимая квалификация NOT_PERFORMED. [Evidence](../../../../evals/reader/evidence/linux-ocr-dual-20261228/RESULT.json).

## Запуск Windows
```powershell
Set-Location "F:\ALINA-DOC-READER"
git pull --ff-only origin feature/document-reader-txt-v0.1
powershell -NoProfile -ExecutionPolicy Bypass -File .\RUN_DOCUMENT_READER.ps1 -OcrDual
```
Локальный REPORT.json: исходный SHA, пиксельный SHA, reference SHA, font SHA, probe/bridge SHA, git state, system, version, metrics, synthetic text, paired counters. FAIL/ERROR exit 1; BLOCKED/CANDIDATE exit 2. Сводка в консоли; пользовательские документы не нужны.
