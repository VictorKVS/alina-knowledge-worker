# DR-QA-FORMAT-001 — один эталон, разные форматы

27.12.2026. Статус: BASELINE / BOUNDED EVIDENCE / NOT_QUALIFIED.

## Паспорт блока и контракт
- [O/PM] Цель: проверить полноту чтения одного документа независимо от контейнера, выявить пробелы, не выдавать безопасный отказ за чтение.
- [SA] Вход: GOLD-001, 192 символа Unicode, 7 контрольных строк, 288 байт UTF-8. 4 TXT-кодировки/варианта, DOCX, RTF, HTML, EPUB, PDF с текстовым слоем, PDF только с изображением, PNG, JPEG. 12 случаев, не 12 разных документов.
- [ARCH] Исходный эталон → локальная генерация → сохранение оригинального контейнера в временном каталоге → настоящая ReaderService.read (расширение и bytes, явный cp1251 hint) → READY: экспорт и независимая сверка с эталоном / отказ: контроль запрета экспорта и отсутствия опубликованного оригинала/staging → общий REPORT.json/HTML/ZIP. Не конвертировать в TXT перед вызовом ALINA, иначе измеряется конвертер, а не reader.
- [DEV] Стандартная библиотека для TXT, HTML, RTF, DOCX/EPUB ZIP/XML; Pillow для растров, reportlab для PDF. Локальный Arial/DejaVu/Liberation Sans. Отсутствие библиотеки/шрифта — BLOCKED генерации; отдельные версии в отчёте. PDF text и scan разные: scan без текстового слоя. Никаких внешних API, новых моделей и скачивания шрифтов. Генерация каждого контейнера один раз; метаданные PDF/шрифты/библиотеки могут менять бинарные SHA между средами.
- [QA] PASS: TXT exact Unicode, 100% byte coverage/roundtrip, SHA входа; иные форматы — совпадение после нормализации CR/LF и удаления одного конечного LF, все 7 контрольных строк, SHA входа. Пробелы внутри, числа, порядок, отрицание не нормализуются. Дополнительно SequenceMatcher ratio и счётчики операций (не CER/WER и не минимальное расстояние редактирования). Если результата нет — сравнение null. UNSUPPORTED — пробел capability при безопасном отказе; FAIL — неожиданный отказ/расхождение/небезопасный отказ; ERROR — невозможность теста; BLOCKED — недостающая зависимость. UNSUPPORTED/BLOCKED не допускают PASS_SYNTHETIC (exit 2 при отсутствии FAIL/ERROR). Время генерации и чтения раздельно, одна повторность.
- [S] Синтетические файлы и рабочий reader store временные, удаляются после прогона; отчёт без raw text и путей исходников. Тестирует сервисный контракт, не загрузку каждого формата в браузере. Лимиты и исходный TXT reader не изменены. 0 ₽ закупок.

## Схема

```mermaid
flowchart TD
 A[GOLD-001] --> B[Генерация 12 контейнеров]
 B --> C[Оригинал в ReaderService]
 C --> D{READY?}
 D -->|Да| E[Экспорт и сверка 7 строк]
 D -->|Нет| F[Причина отказа и проверка запрета экспорта]
 E --> G[Единый отчёт]
 F --> G
 G --> H[Реестр пробелов и повторный прогон после нового адаптера]
```

## Результаты
Предыдущий [Windows baseline 98/98](../../../../evals/reader/evidence/windows-load-20261227/REPORT.json), commit 2926a64, clean по отчёту, CRC/2 SHA и manifest/fixture checkout hash сверены; 5 млн символов прочитаны за 0.611216 s, peak self working set 74809344 bytes, worker peak не измерен.
[Linux cross-format baseline](../../../../evals/reader/evidence/linux-formats-20261227/REPORT.json): Python 3.12.16, чистый временный snapshot 745827ba30c9b16118d08faf291bb7c968be872c (не GitHub SHA). 59 reader + 30 reporting + 6 load PASS. 12/12 контейнеров созданы; 4/12 чтение PASS, 8/12 UNSUPPORTED (DOCX, RTF, HTML, EPUB, PDF text, PDF scan, PNG, JPEG). Browser BLOCKED, итог REVIEW_REQUIRED/2. Локальная дополнительная проверка генератора: python-docx прочитал эталон точно, pypdf подтвердил точный текст PDF_TEXT и пустой текстовый слой PDF_SCAN, Pillow verify принял PNG/JPEG. Это не результаты ALINA, не полная формальная валидация форматов. Windows нового профиля NOT_RUN.

## Запуск и дальнейшая реализация
`RUN_DOCUMENT_READER.ps1 -PythonPath <QA python> -Formats` (можно добавить -Load). Если в выбранном окружении нет Pillow/reportlab, этапы генерации изображений/PDF блокируются; установить только в QA venv, предварительно по действующему плану зависимостей. Не менять глобальный Python. Следом адаптеры PDF text (DR-07), DOCX (DR-08), OCR (DR-09), HTML/RTF/EPUB; для каждого паспорт, отдельный контроль структуры/локаторов, негативные тесты и сравнение с тем же GOLD-001. Реальные документы, визуальная структура, таблицы, формулы, OCR CER/WER, промышленная безопасность/квалификация остаются открыты.

## Windows baseline — 27.12.2026
[Отчёт владельца](../../../../evals/reader/evidence/windows-formats-20261227/REPORT.json), commit 020f3bb720d2bb402690cb318bccb0f017a64235, Python 3.12.10, clean до/после по отчёту. Проверены CRC, SHA256 обоих вложенных отчётов, manifest/fixture checkout hash, canonical UTF-8 SHA и 89 идентификаторов unit tests. 59/59 reader + 30/30 reporting + 11/11 browser + 6/6 load + 4/12 format PASS = 110/118, 8 UNSUPPORTED. Все 12 контейнеров созданы (Pillow 13.0.0, reportlab 5.2.0); все 8 отказов безопасны по отчёту; сравнение для них null. Четыре TXT результата exact, 7/7 строк, нулевые расхождения. 5 млн символов: service read 0.621745 s, verified 0.732812 s, peak self working set 74891264 bytes, worker peak не измерен. Gate REVIEW_REQUIRED/2 — ожидаемый пробел поддержки, не сбой тестового стенда. Независимый повтор, real docs, OCR и производственная квалификация не выполнены. Следующий адаптер: DR-07 PDF с текстовым слоем; PDF scan остаётся отдельной задачей DR-09.

## DR-07 — новый результат
[Паспорт](IMPLEMENTATION_PDF_TEXT_V01.md) и [Linux evidence](../../../../evals/reader/evidence/linux-pdf-20261227/REPORT.json). GOLD-001 не изменён. PDF_TEXT 192/192, 7/7 строк, exact; PDF_SCAN теперь диагностируется PDF_OCR_REQUIRED, а не UNSUPPORTED_FORMAT; в матрице остаётся неподдержанным. 5/12 чтение, 7/12 capability gaps. PDF page coverage не равно byte coverage. Windows нового профиля NOT_RUN.

Windows DR-07 [evidence](../../../../evals/reader/evidence/windows-pdf-20261227/REPORT.json): 12/12 генерация, 5/12 чтение, 7 UNSUPPORTED. PDF_TEXT exact 192/192, 7/7, read 0.661129 s; PDF_SCAN OCR_REQUIRED. Эталон GOLD-001 неизменён. Следом DOCX.

DR-08: [результат](../../../../evals/reader/evidence/linux-docx-20261227/REPORT.json), GOLD-001 неизменён. DOCX 192/192, 7/7, exact, 0.13248 s; структурная проверка простых таблиц отдельно. 6/12 читаются, 6/12 capability gaps; unit coverage не byte coverage. Windows нового профиля NOT_RUN.

Windows DR-08 [evidence](../../../../evals/reader/evidence/windows-docx-20261227/REPORT.json): 12/12 генерация, 6/12 чтение, 6 UNSUPPORTED. DOCX exact 192/192, 7/7, read 0.45541 s; PDF/TXT exact на прежнем эталоне. GOLD-001 неизменён. Далее OCR.

DR-09: GOLD-001 неизменён. PNG/JPEG/PDF_SCAN получают OCR-кандидат при прохождении gate, CER/WER (edit distance, без подмены similarity), исходный SHA, 7/7 критических строк, normalized equality; требуется CER=WER=0 для PASS. [Linux-отчёт](../../../../evals/reader/evidence/linux-ocr-20261228/REPORT.json): 6 PASS, 3 BLOCKED (нет rus), 3 UNSUPPORTED; независимый английский контроль 3/3 exact на другом эталоне не увеличивает GOLD-001 pass. [паспорт DR-09](IMPLEMENTATION_OCR_V01.md).

DR-09 Windows: 6/12 PASS, 3 OCR FAIL (S→$ точно сверено SHA, строка 6), 3 UNSUPPORTED. CER 0.0052356021, WER 0.03125 у каждого OCR. [Windows evidence](../../../../evals/reader/evidence/windows-ocr-20261228/REPORT.json). Эталон неизменён, точный gate не ослаблен. DR-09.01 — A/B 24 прогона по двум эталонам, включая настоящий $, на одинаковых байтах; отдельно от production format gate. [Паспорт DR-09.01](DR_09_01_OCR_SYMBOL_EXPERIMENT.md).

DR-09.01 Windows 0/24 PASS, [Windows AB evidence](../../../../evals/reader/evidence/windows-ocr-ab-20261228/REPORT.json); язык и PSM не решили S→$. DR-09.02 фиксирует модель FAST/BEST и preprocessing, те же два эталона, исходники одинаковы между вариантами, 6/6 exact для дальнейшей валидации. [Паспорт DR-09.02](DR_09_02_OCR_MODEL_EXPERIMENT.md).

DR-09.02 Windows: 5/24 PASS, D GOLD 3/3, SYMBOL 0/3, S→5, $ сохранён. [Windows model AB evidence](../../../../evals/reader/evidence/windows-ocr-model-20261228/REPORT.json). DR-09.03 — 3 документа (добавлен DIGIT-001 с подлинной 5), три формата, три чтения BEST плюс вычисляемое строгое 2/3; 36 наблюдений, кандидат только 9/9; отказ при несовпадении структуры/отсутствии большинства. [Паспорт DR-09.03](DR_09_03_OCR_LINE_EXPERIMENT.md).

DR-15.01: HTML из прежней неизменённой синтетики GOLD-001, 403 bytes, 192/192 символа, 7/7 строк, source SHA; обязательный gate HTML_STATIC_LEXICAL_UNIT_COVERAGE_ONLY, unit coverage 1, повторная сверка, byte coverage N/A. Linux 7/12 PASS, 2 UNSUPPORTED, 3 OCR BLOCKED. [Паспорт](IMPLEMENTATION_HTML_V01.md), Windows NOT_RUN.

DR-15.01 follow-up: HTML требует exact_text=true, а родительский classify_formats дополнительно проверяет html_unit_gate=true. Подмена каждого поля отдельно → ERROR.

Windows HTML DR-15.01: OWNER_REPORTED, run 20261228T124101Z-23623dbd, 7/12 PASS (HTML gate True), PDF_SCAN/PNG/JPEG FAIL; полный SHA отчёта не сверён. DR-15.02: RTF оригинальный GOLD-001 806 bytes, exact_text=true, 192/192, 7/7, source SHA; обязательный RTF_LEXICAL_PARAGRAPH_COVERAGE_ONLY, unit_coverage=1, repeat=true, byte_coverage=null, родитель проверяет rtf_unit_gate и exact_text. Linux 8/12 PASS, 1 UNSUPPORTED, 3 OCR BLOCKED. [Паспорт](IMPLEMENTATION_RTF_V01.md). Windows NOT_RUN.

Windows DR-15.02: OWNER_REPORTED, run 20261228T140929Z-5aed5ab1, 8/12 PASS (RTF/HTML gates True), 3 OCR FAIL, EPUB UNSUPPORTED. Полный SHA отчёта не сверён. DR-15.03: EPUB исходный GOLD-001 1916 bytes, exact 192/192, 7/7, source SHA; обязательный EPUB_SPINE_LEXICAL_UNIT_COVERAGE_ONLY, unit coverage 1, repeat=true, byte_coverage=null, один spine chapter doc.xhtml; parent classifier проверяет epub_unit_gate и exact_text. Linux 9/12 PASS, 3 OCR BLOCKED. [Паспорт EPUB](IMPLEMENTATION_EPUB_V01.md); Windows NOT_RUN.

DR-15.03.1: контроль исходного ZIP member name до OS normalization. Negative fixture сохраняет literal separator/NUL, тест проверяет orig_filename, новый simulated Windows check; форматный oracle без изменений. Linux 9/12 PASS, 3 OCR BLOCKED rus. Windows предыдущего SHA не дошёл до formats; retest NOT_RUN.

Windows SHA 9d3a242, run 20261228T142559Z-e67d0b77: OWNER_REPORTED 9/12 formats PASS; EPUB PASS, PDF_SCAN/PNG/JPEG FAIL (CER 0.005235602094240838, WER 0.03125, missing line 6). DR-15.04 расширяет GOLD-001 до 13 исходных контейнеров: XLSX 2772 bytes, один лист / 7 cell A1:A7, exact_text=true, source SHA, scope XLSX_LEXICAL_CELL_COVERAGE_ONLY, unit coverage 1, repeat=true, byte_coverage=null, formula_evaluation=NOT_PERFORMED. Родитель проверяет xlsx_unit_gate и exact_text. Linux 10/13 PASS, 3 OCR BLOCKED; Windows новой ревизии NOT_RUN. [Паспорт](IMPLEMENTATION_XLSX_V01.md).

Windows SHA bbae5be: OWNER_REPORTED 10/13 formats PASS, XLSX 2772 bytes, 0.563375 s, similarity 1.0, missing lines []; 3 OCR FAIL, CER 0.005235602094240838/WER 0.03125. DR-15.05 расширяет матрицу GOLD-001 до 14: PPTX 2837 bytes, 1 слайд / 7 абзацев, exact_text=true, source SHA, scope PPTX_SLIDE_PARAGRAPH_COVERAGE_ONLY, unit_coverage=1, repeat=true, byte_coverage=null, visual_layout=NOT_ASSESSED. Parent classifier требует pptx_unit_gate и exact_text; Linux 11/14 PASS, OCR 3 BLOCKED; Windows новой ревизии NOT_RUN. [Паспорт](IMPLEMENTATION_PPTX_V01.md).

Windows SHA d8e4f91, run 20261228T182703Z-7062da0d: OWNER_REPORTED clean tree, 11/14 formats PASS, PPTX 2837 bytes, 0.399021 s, similarity 1.0, missing lines []; 3 OCR FAIL, CER 0.005235602094240838/WER 0.03125. DR-15.06 расширяет матрицу GOLD-001 до 15: ODT 1365 bytes, 7 абзацев, exact_text=true, source SHA, scope ODT_BODY_PARAGRAPH_COVERAGE_ONLY, unit_coverage=1, repeat=true, byte_coverage=null, visual_layout=NOT_ASSESSED. Parent classifier требует odt_unit_gate и exact_text; Linux 12/15 PASS, OCR 3 BLOCKED; Windows новой ревизии NOT_RUN. [Паспорт](IMPLEMENTATION_ODT_V01.md).

Windows SHA 0eacd1d: OWNER_REPORTED clean tree, 12/15 formats PASS; ODT 1365 bytes, 0.39625 s, similarity 1.0, missing lines []; 3 OCR FAIL, CER 0.005235602094240838/WER 0.03125. DR-15.07 расширяет GOLD-001 до 16: ODS 2197 bytes, один лист / 7 cell A1:A7, exact_text=true, source SHA, scope ODS_LEXICAL_CELL_COVERAGE_ONLY, unit_coverage=1, repeat=true, byte_coverage=null, formula_evaluation=NOT_PERFORMED. Parent classifier требует ods_unit_gate и exact_text; Linux 13/16 PASS, OCR 3 BLOCKED; Windows новой ревизии NOT_RUN. [Паспорт](IMPLEMENTATION_ODS_V01.md).

Windows SHA a8cd8b1: OWNER_REPORTED clean tree, 13/16 formats PASS; ODS 2197 bytes, 0.414408 s, similarity 1.0, missing lines []; 3 OCR FAIL, CER 0.005235602094240838/WER 0.03125. DR-15.08 расширяет GOLD-001 до 17: ODP 1577 bytes, 7 paragraphs, exact_text=true, source SHA, scope ODP_SLIDE_PARAGRAPH_COVERAGE_ONLY, unit_coverage=1, repeat=true, byte_coverage=null, visual_layout=NOT_ASSESSED. Parent classifier требует odp_unit_gate и exact_text; Linux 14/17 PASS, OCR 3 BLOCKED; Windows новой ревизии NOT_RUN. [Паспорт](IMPLEMENTATION_ODP_V01.md).

Windows bc9ab9cac1afb25318de1ae3e063f15b50f2b7cc OWNER_REPORTED clean: Python 3.12.10, 218/218 reader, 65/65 reporting, 20/20 browser, 14/17 formats; ODP 1577 bytes/0.430048 s, similarity 1.0, missing lines []; OCR PDF_SCAN/PNG/JPEG FAIL, CER 0.005235602094240838, WER 0.03125, missing reference line 6. Полный архив не проверялся. DR-09.04 isolated-glyph experiment отдельный от матрицы оригинальных форматов, критерии exact text и CER/WER не меняются.

## DR-07.01 — mixed-page PDF
Windows OWNER_REPORTED, SHA b98fc3e7cd7b78ed852390c007885f33e37898ba, clean tree True, Python 3.12.10: reader 242/242, reporting 98/98, browser 20/20 PASS, formats 14/17 FAIL exit 1. PDF_TEXT exact 47698 B/0.759469 s; PDF_SCAN 38716 B/2.967567 s CER 0.005235602094240838 WER 0.03125; PNG 37097 B/1.779698 s и JPEG 60007 B/1.827462 s CER 0.010471204188481676 WER 0.09375; missing reference line 6 во всех трех, PNG/JPEG similarity 0.992126, PDF_SCAN 0.994764. Размеры всех трех OCR-контейнеров изменились относительно предыдущего run; исходные hashes/пиксели/logs не получены, причинное заключение о регрессии OCR не делаем. GUI demo NOT_REPORTED, независимая квалификация не выполнена.

DR-07.01 / DR-09 — ограниченный mixed-page PDF: отдельные текстовые страницы извлекаются напрямую, отдельные single-image scan страницы OCR, порядок и физические номера сохраняются; same-page text+image, blank, forms и unsupported content отклоняются. Worker fallback только PDF_OCR_REQUIRED после прежних text/scan adapters, другие ошибки не ослабляются. Повторный gate mixed candidate, knowledge_handoff BLOCKED; web UI явно показывает черновик. Manual UI mixed flow NOT_IMPLEMENTED. Linux 53/53 targeted reader (14 PDF +24 review +15 mixed), 2/2 new reporting, node syntax PASS. PDF_MIXED GOLD-001 generation PASS, live worker BLOCKED OCR_LANGUAGE_MISSING/safe rejection; CER/WER не измерены. Реальные документы, Windows нового SHA, full regression, GUI NOT_RUN, qualification NOT_PERFORMED. DR-DEF-009-01 OPEN. GOLD-001 тот же, новый PDF_MIXED: первые 4 строки цифровые, последние 3 raster; parent требует mixed_page_gate и page_routes=[TEXT_LAYER,OCR_CANDIDATE], CER=WER=0, exact normalized comparison, OCR gate и rus+eng. [Паспорт](DR_07_01_MIXED_PDF.md).

## DR-07.02 — раздельные области одной PDF-страницы
Windows OWNER_REPORTED, SHA 0f4d30eed6cf5dfd558154db258993950b57ac3d, clean tree True, Python 3.12.10: reader 267/267, reporting 100/100, browser 20/20 PASS, formats 14/18 FAIL, exit 1. PDF_TEXT exact (0.658937 s); PDF_SCAN/PDF_MIXED CER 0.005235602094240838, WER 0.03125; PNG/JPEG CER 0.010471204188481676, WER 0.09375; missing reference line 6 во всех четырех. Полный JSON/GUI demo не предоставлялись; qualification NOT_PERFORMED.

DR-07.02 — отдельный ограниченный адаптер: одна PDF-страница, цифровой текст строго выше одной неперекрывающейся растровой области, прямое извлечение и OCR только crop; координаты OCR относительно полной страницы, repeat gate, knowledge_handoff BLOCKED. Наложения, множественные изображения, несколько страниц в этом профиле и сложная графика отклоняются. Ручная проверка региона пока не реализована. Linux targeted 74/74 reader, 4/4 reporting (включая 11 и 2 новых соответственно), node syntax PASS; GOLD-001 PDF_REGION generation PASS, live worker BLOCKED OCR_LANGUAGE_MISSING/safe rejection; CER/WER не измерены. Windows новой ревизии, полная регрессия, реальное OCR и производственная квалификация NOT_RUN. DR-DEF-009-01 OPEN. План: 278 reader +102 reporting +20 browser +6 load +19 formats = 425.

[Паспорт](DR_07_02_PDF_REGION.md).
