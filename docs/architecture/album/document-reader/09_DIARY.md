# Электронный след решений — FATHER / ALINA

Запись DR-DIARY-001 · 24.12.2026 · подготовил ИИ-ассистент в инженерных ролях, пользователь Виктор Куличенко — инициатор; утверждение конкретных порогов и назначение независимых экспертов не получены. [Исходный дневник](../DEVELOPMENT_DIARY.md).
 
| Роль | Что сделано / почему | Основание / артефакт | Статус |
|---|---|---|---|
| PM | выделен читатель документов как отдельный продуктовый контур; транспорт не равен качеству | пользовательский trace, [паспорт](00_PRODUCT.md) | PROPOSED |
| BA | декомпозиция BP-01.01–06 без обхода приёмки знаний | [бизнес-схема](01_BUSINESS_PROCESS.md) и исходные BP | PROPOSED |
| RESEARCH | сверка существующих реализаций, проверены официальные описания | [inventory](02_INVENTORY.md), [реестр](05_SOURCES.md) | STATIC_READ |
| SA | контракт данных, ошибок, состояний, RTM | [SA](03_SYSTEM_ANALYSIS.md), [RTM](RTM.csv) | DRAFT_HANDOFF |
| ARCH | local deterministic first, отдельные workers, bounded OCR и gate | [архитектура](04_ARCHITECTURE.md), [ADR](06_DECISIONS.md), [паспорта](README.md#реестр-блоков) | PROPOSED |
| S | угрозы, policy, исключение исполнения входов, fail closed | архитектура и test register | DESIGN, NOT_RUN |
| DEV | задачи и путь реализации | [delivery](08_DELIVERY.md) | NOT_IMPLEMENTED |
| QA | отдельные tests/evals, gold, сравнения, критерии | [eval protocol](07_EVALUATION.md) | NOT_RUN |
 
Альтернативы и критерии для каждого блока в ADR и паспортах. Никакие документы пользователя, реальные тексты или секреты не опубликованы. Стоимость новых закупок данного изменения 0 ₽; труд и вычислительный расход не измерены. Пороги, платформенные ограничения, версии и формальная синхронизация BPMN/DMN требуют согласования. Следующее действие DEV-G0 → DEV-G1, не повторно начинать исследование с нуля.

## DR-DIARY-002 — DEV-G1a, 24.12.2026

[PM/O] Виктор одобрил переход к реализации. [SA/ARCH] Согласованное направление — отдельный детерминированный TXT reader; пилотные отклонения от target API (sync, single-user, fixed route, local files) открыто перечислены, не утверждены как production контракт. [DEV] Добавил src/alina_reader, UI, launcher и synthetic tests; старый runtime не изменён. [S] Token/Origin/Host, bounded worker, no source execution, byte roundtrip и receipt gates; sandbox/корпоративный ACL и storage quotas NOT_IMPLEMENTED. [QA] 48/48 unit/HTTP Linux, JS syntax PASS; Chromium binary unavailable, Windows и реальный документ NOT_RUN. [ECON] новые закупки 0, труд и эксплуатационная стоимость не измерены. [Следующий шаг] локальный Windows smoke и PDF. [Реализация и evidence](IMPLEMENTATION_TXT_V01.md).

## DR-DIARY-003 — 25.12.2026
[PM/ARCH/RESEARCH/DEV] Пользователь уточнил потребность в библиотеках. Проверены объявленные requirements и источник pypdf/Tesseract, создан план допуска 18 записей с приоритетами и дельтой DR-19–24. [План](DEPENDENCY_PLAN.md) · [реестр](LIBRARY_REGISTER.csv). Не установлено ПО, локальная инвентаризация и проверка лицензий конкретных выпусков ещё предстоят. Код и evidence прежнего TXT не изменены. 0 ₽ новых закупок; не измерено время эксплуатации. Следующее: G1a Windows + G1b-0 inventory.

## DR-DIARY-004 — 26.12.2026
[DEV/RESEARCH] Инвентаризация по выводу PowerShell владельца стенда: [evidence](WINDOWS_INVENTORY_20261226.md). [ARCH/S] Версию pypdf не меняем глобально; отдельный профиль G2 после проверки. [QA] USER_REPORTED, Windows smoke NOT_RUN, квалификации нет. [ECON] новых закупок 0 ₽. Следующий шаг — запуск TXT тестов на Windows, затем G1b проектирование DR-19–24.

## DR-DIARY-005 — 27.12.2026
[O/QA] Владелец передал четыре отчёта Windows от 26.12; сверены SHA, 48 имён тестов, 48/48 OK, Python 3.12.10, exit 0, 8.078 s. [Результат](WINDOWS_TEST_RESULT_20261226.md). [DEV/ARCH/S] Код и лимиты неизменны, браузер и real corpus ещё NOT_RUN; независимая квалификация NOT_PERFORMED. [ECON] новых закупок 0 ₽. Далее browser smoke и проектный gate G1b DR-19–24.

## DR-DIARY-006 — 27.12.2026
[O/PM] Виктор потребовал автоматизировать весь процесс отчётов. [SA/ARCH/DEV] DR-QA-001: локальный единый launcher, manifest, независимые процессы, gates, HTML/JSON/ZIP; код reader не изменён. [QA] локальный Linux 48/48 reader и 11/11 reporting, browser BLOCKED, итог REVIEW_REQUIRED; Windows нового launcher NOT_RUN. [S] только разрешённые метаданные в ZIP, raw логи остаются локальными; без автопубликации. [ECON] 0 ₽ новых закупок. [Паспорт и испытания](QA_AUTOMATION.md).

## DR-DIARY-007 — 27.12.2026
[O/QA] Владелец передал один ZIP; CRC, allowlist, два SHA-256 и 59 IDs с manifest проверены. [DEV/ARCH/S] Windows 48+11 PASS, browser BLOCKED (Playwright отсутствует), REVIEW_REQUIRED/2 корректен. [Evidence](QA_WINDOWS_RESULT_20261226.md). [ECON] новых закупок 0 ₽; дальше отдельное QA окружение и браузер, без изменения глобального Python.

## DR-DIARY-008 — 27.12.2026
[O/QA] Второй архив проверен: 59/59 PASS, CRC и 2/2 SHA, браузер ERROR: missing_or_invalid_browser_report (не BLOCKED), gate FAIL/1. [S] Сохраняем только нормализованный отчёт; private.log не публикуется. [DEV] Корневая причина пока не определена; получить безопасную диагностику, затем повторить. [Evidence](../../../../evals/reader/evidence/windows-qa-browser-20261226/REPORT.json).

## DR-DIARY-009 — 27.12.2026
[O/QA] Утренний ZIP: 59/59, CRC/2 SHA/IDs подтверждены, browser ERROR повторён. [ARCH/DEV/S] Реализован закрытый enum stage/error_kind и fail-closed classifier; сырые исключения остаются локально. [QA] 48+15 PASS на Linux, browser BLOCKED; Windows новой ревизии NOT_RUN. [ECON] 0 ₽. [Паспорт](QA_AUTOMATION.md). Следующее: повтор с диагностикой, затем устранить установленную причину.

## DR-DIARY-010 — 27.12.2026
[O/QA] Последний Windows ZIP: 63/63 PASS, браузер utf8_ready/Error. [ARCH/DEV/S] Гипотеза исправления CSS locator вместо JS evaluation без изменения CSP, 2 mock tests. [O/SA] Принят подход одинакового синтетического документа для разных форматов: [GOLD-001](GOLDEN_DOCUMENT_PROTOCOL.md). [DEV/QA] 11 TXT вариантов прошли, суммарно 59+17 PASS на Linux; browser BLOCKED, Windows новой ревизии NOT_RUN. [ECON] 0 ₽. Далее Windows и расширение эталона на PDF/Word/OCR после соответствующих gates.

## DR-DIARY-011 — 27.12.2026
[O/QA] Владелец передал пакет 87/87 PASS_SYNTHETIC/0, CRC/2 SHA, manifest/fixture и canonical hash сверены; [evidence](../../../../evals/reader/evidence/windows-gold-20261227/REPORT.json). [SA/DEV] Пользователь уточнил объём: GOLD-001 192 Unicode символа, 32 whitespace-separated слова, 7 строк, UTF-8 288 bytes. [ARCH] Лимиты пилота 50 MiB, 5 млн символов, worker 300 s, JSON 48 MiB; это guardrails, не измеренная capacity. Предлагается нагрузочная лестница, не исполнена. [ECON] 0 ₽ новых закупок. Следующее: DR-19/21 и нагрузочные испытания.

## DR-DIARY-012 — 27.12.2026
[O/PM] Продолжение объёмного этапа. [ARCH/QA] Сначала baseline существующего reader; [DEV] -Load, 6 synthetic cases, 5 reporting tests, единый ZIP. [QA] 59/59 + 22/22 + 6/6 Linux; 5 млн chars 1.079 s service read, 100% exact; два корректных отказа, browser BLOCKED. [S] async/process quotas ещё NOT_IMPLEMENTED; raw docs не экспортируются. [ECON] 0 ₽. [Паспорт](LOAD_TEST_PROTOCOL.md). Следующее: Windows, потом DR-19/21 challenger.

## DR-DIARY-013 — 27.12.2026
[O/QA] Windows -Load: 98/98 PASS_SYNTHETIC, SHA 2926a64, CRC/2 SHA и manifest/fixture сверены, 5 млн символов 0.611216 с; [evidence](../../../../evals/reader/evidence/windows-load-20261227/REPORT.json). [SA/ARCH] Введён автоматический cross-format GOLD-001: оригинальные контейнеры, общий эталон и отдельные статусы генерации/чтения/безопасного отказа. [DEV/QA] -Formats, 8 новых reporting tests, общий ZIP; Linux 59+30+6 PASS, 12/12 генерация, 4/12 чтение, 8 unsupported, browser BLOCKED, REVIEW_REQUIRED/2. [S] Не обходить reader предварительным переводом в TXT. [ECON] 0 ₽ закупок, Pillow/reportlab только QA генератор, не новые production зависимости. [Паспорт](FORMAT_TEST_PROTOCOL.md). Далее Windows и адаптеры по реестру пробелов.

## DR-DIARY-014 — 27.12.2026
[O/QA] Получен Windows cross-format отчёт, [evidence](../../../../evals/reader/evidence/windows-formats-20261227/REPORT.json): 110/118 PASS, 8 безопасных UNSUPPORTED, 12/12 генерация, REVIEW_REQUIRED/2. Контрольные суммы, состав unit tests и эталон сверены; тестовый стенд воспроизводит исходный Linux результат. [SA/ARCH] Следующая задача DR-07 — PDF text, отдельный отказ при отсутствии текстового слоя; сохранить GOLD-001, исходные bytes и локаторы страниц, не выдавать пустой PDF за прочитанный. [DEV] Код reader не изменён. [ECON] Новых закупок не требуется для фиксации evidence. [QA] Следующий полный прогон после нового адаптера; реальный корпус и независимая квалификация открыты.

## DR-DIARY-015 — 27.12.2026
[O/SA/ARCH] Согласован DR-07. [DEV] Text-only PDF с pypdf 6.21.4, физическими страницами, отдельным повторным worker и SHA; PDF scan/blank/complex/limit не публикуются, UI различает page coverage и byte coverage. [QA] 73+30+6 PASS, 5/12 format PASS, 7 UNSUPPORTED, 12/12 generation; 14 новых reader tests, 3 browser проверки не выполнены, browser BLOCKED, итог REVIEW_REQUIRED/2. [Evidence](../../../../evals/reader/evidence/linux-pdf-20261227/REPORT.json). [S] Нет hard RAM cap или визуальной гарантии; [паспорт](IMPLEMENTATION_PDF_TEXT_V01.md). [ECON] 0 ₽ закупок. Далее Windows, потом DOCX.

## DR-DIARY-016 — 27.12.2026
[O/QA] Windows DR-07 подтверждён: [evidence](../../../../evals/reader/evidence/windows-pdf-20261227/REPORT.json), 128/135 PASS, 7 UNSUPPORTED, 12/12 генерация, 14/14 browser. PDF 192/192, 7/7 строк, 0.661129 s; scan OCR_REQUIRED; TXT load PASS. CRC/2 SHA, 103 unit IDs и canonical fixture сверены, REVIEW_REQUIRED/2 (пробелы форматов). [ARCH/SA] Далее DR-08 DOCX с локаторами частей/абзацев, порядком и диагностикой неподдерживаемой структуры. [DEV] Код не изменён. [ECON] Новых закупок для фиксации нет. Независимая квалификация открыта.

## DR-DIARY-017 — 27.12.2026
[O/SA/ARCH] Согласован DR-08; main-part абзацы и прямоугольные таблицы, raw style ID и кандидаты заголовков, структурные локаторы. [DEV] ZIP/XML stdlib, два worker, оригинальный SHA, ограничения пакета и отказ сложных структур, UI. [QA] 19 новых reader tests, 3 browser checks, Linux 92+30+6 PASS, 6/12 format, 6 UNSUPPORTED; DOCX exact 192/192, 7/7, 0.13248 s. [Evidence](../../../../evals/reader/evidence/linux-docx-20261227/REPORT.json); [паспорт](IMPLEMENTATION_DOCX_V01.md). Browser BLOCKED, Windows NOT_RUN; layout, списки/сноски/merged/nested tables и G1b не закрыты. [ECON] 0 ₽, без новых зависимостей. Далее Windows и DR-09.

## DR-DIARY-018 — 27.12.2026
[O/QA] Windows DR-08 подтверждён: [evidence](../../../../evals/reader/evidence/windows-docx-20261227/REPORT.json), 151/157 PASS, 6 UNSUPPORTED, 12/12 generation, 17/17 browser. DOCX 192/192, 7/7, read 0.45541 s; PDF и TXT регрессии на данном наборе не выявлены. CRC/2 SHA, 122 unit IDs, manifest/fixture/canonical hash сверены. [SA/ARCH] Далее DR-09 OCR, сравнение CER/WER и контроль отказа; реальный corpus и G1b open. [DEV] Код не изменён. [ECON] Новых закупок для фиксации нет.

## DR-DIARY-019 — 28.12.2026
[BA/SA] Чтение PNG/JPEG и простого скана PDF, кандидат OCR с локаторами и CER/WER. [ARCH] локальный Tesseract TSV, Pillow, PDFium; fallback только PDF_OCR_REQUIRED, повторный gate. [DEV] новый адаптер, UI, требования, диагностика и автоматический отчёт. [QA] 104/104 reader +31/31 reporting +6/6 load; 6/12 format PASS, 3 BLOCKED (rus), 3 UNSUPPORTED; browser BLOCKED. ENG отдельный adapter control 3/3 exact, не полноценное RU испытание. [Linux-отчёт](../../../../evals/reader/evidence/linux-ocr-20261228/REPORT.json); [паспорт DR-09](IMPLEMENTATION_OCR_V01.md). [SEC] сложные материалы, OS sandbox, хеши моделей, реальный корпус и квалификация открыты. [ECON] 0 ₽ новых закупок. Далее Windows rus+eng, затем RTF/HTML/EPUB по очереди.

## DR-DIARY-020 — 28.12.2026
[OWNER/BA] Проверка наличия программ при каждом старте. [SA/ARCH] DR-ENV-01: 14 компонентов, отдельные capability gates; не устанавливать незаметно. [DEV] реестр JSON, probe, CLI -Preflight, auto project tessdata, QA report, выбор единственного локального venv при отсутствии -PythonPath. [QA] 104/104 reader +40/40 reporting +6/6 load PASS; 6/12 formats PASS, rus и browser отсутствуют в Linux, 3 unsupported, REVIEW_REQUIRED/2. 9 новых контрактных тестов. [Паспорт DR-ENV-01](DR_ENV_01_RUNTIME_PREFLIGHT.md); [Linux evidence](../../../../evals/reader/evidence/linux-preflight-20261228/REPORT.json). Локальный исходный SHA 5431cf73e862d28edba65d406e323a0bf8ccb1c3 отличен от GitHub. Windows PowerShell не исполнен в Linux. [SEC] нет загрузки и автоматической установки, нет путей/секретов в отчёте; native hash и квалификация не выполнены. [ECON] 0 ₽. Далее Windows preflight и DR-09 OCR.

## DR-DIARY-021 — 28.12.2026
[OWNER/QA] Windows сообщил Tesseract v5.4.0.20240606 успешно установлен, rus/eng присутствуют. Preflight 77b2226: Python 3.12.10, pypdf 7.1.0 / Pillow 12.3.0 mismatch; отсутствуют pdfium, ReportLab, Playwright, browser probe MISSING; TXT/DOCX AVAILABLE, PDF/OCR/QA_FULL BLOCKED. [ARCH/DEV] DR-ENV-02 изолированное .venv-alina-reader, закреплённый reader-qa.txt, явный SETUP_READER_ENV.ps1 -Test; обычный старт без установки. [QA] 104/104 reader +41/41 reporting +6/6 load PASS, 6/12 formats. [Linux evidence](../../../../evals/reader/evidence/linux-setup-20261228/REPORT.json); локальный снимок ab674ede43599d908346ae7f1a4f6a46219f7a12 dirty из-за ранее опубликованного, но локально неотслеживаемого паспорта DR-ENV-01; Git SHA не менялся, REVIEW_REQUIRED/2. Windows setup ещё NOT_RUN. [Паспорт DR-ENV-02](DR_ENV_02_SETUP.md). [ECON] 0 ₽. Далее Windows setup/preflight/QA.

## DR-DIARY-022 — 28.12.2026
[OWNER/QA] Windows DR-ENV-02 подтверждён: CRC/2 SHA, чистый неизменный c539d3f, manifest CRLF / canonical fixture сверены. 104+41+20+6+6=177/183 PASS; 3 OCR FAIL, 3 UNSUPPORTED. [Windows evidence](../../../../evals/reader/evidence/windows-ocr-20261228/REPORT.json). [BA/SA] DR-DEF-009-01: во всех трёх OCR одна замена S→$ на строке 6, CER 0.0052356021, WER 0.03125; точная реконструкция проверена SHA текста; запрещаем слепую замену. [ARCH] 2×2 язык/PSM, два эталона включая настоящий $, 3 формата. [DEV] -OcrAB, 24 прогона и один ZIP; production PSM6/rus+eng без изменения. [QA] 5 новых тестов; Linux 104 reader +46 reporting +6 load PASS, 6/12 formats, 24/24 AB BLOCKED (rus), browser BLOCKED. Локальный SHA ff6001b642e590f6b1dea36334f7e06f611fd079 dirty (два ранее опубликованных паспорта); не квалификация. [Паспорт DR-09.01](DR_09_01_OCR_SYMBOL_EXPERIMENT.md). [ECON] 0 ₽. Далее Windows -OcrAB, решение после результатов.

## DR-DIARY-023 — 28.12.2026
[OWNER/QA] DR-09.01 Windows: 0/24 PASS, ни одного кандидата; 6 входных SHA одинаковы между вариантами, CRC/2 SHA и чистый 36397edf сверены. A/B macro CER 1.544%, C 1.966%, D 3.088%. [Windows AB evidence](../../../../evals/reader/evidence/windows-ocr-ab-20261228/REPORT.json). [ARCH] DR-DEF-009-01 открыт; новый 2×2 FAST/BEST × original/upscale2+contrast, PSM6 rus+eng, оба прежних эталона, 3 формата, 24 прогона. [DEV] явный SETUP_OCR_BEST.ps1 -Test, -OcrModelAB, BEST optional в реестре, SHA модели/шрифта, preview синтетики. [QA] 5 новых тестов; Linux 104 reader +51 reporting +6 load PASS, 6/12 formats, 24/24 model AB BLOCKED (проектные модели отсутствуют), browser BLOCKED. Локальный 49f83a7c6060632e92a128b22874acb1e4b68852 dirty (три ранее опубликованных паспорта), SHA неизменен за прогон. [Паспорт DR-09.02](DR_09_02_OCR_MODEL_EXPERIMENT.md). [SEC/ECON] исходный FAST не меняем, 0 ₽, не объявляем точность до Windows evidence.

## DR-DIARY-024 — 28.12.2026
[OWNER/QA] DR-09.02 Windows 5/24 PASS, 19 FAIL; CRC/2 SHA, чистый a45a5738 и 6 групп одинаковых входных SHA проверены. A/B 0/6, C 2/6, D 3/6; D GOLD 3/3, SYMBOL 0/3 (S→5, $ сохранён). D CER macro 0.4808%, против FAST 1.5438%. [Windows model AB evidence](../../../../evals/reader/evidence/windows-ocr-model-20261228/REPORT.json). [ARCH] DR-DEF-009-01 открыт; DR-09.03 BEST: страница original, страница upscale, строка PSM7, посимвольное 2/3 с отказом при структурном конфликте. DIGIT-001 с настоящей 5, 36 наблюдений, D вычисляемый, 9/9 нужен кандидат. [DEV] -OcrLineAB, PSM7 только helper, production прежний. [QA] 6 новых контрактных тестов; Linux 104 reader +57 reporting +6 load PASS, 6/12 formats, 36/36 line AB BLOCKED (BEST project-local отсутствует), Chromium BLOCKED. Локальный 0ceebcf775760e1c1017184305714e0d19692990 dirty (четыре ранее опубликованных паспорта), SHA неизменен за прогон. [Паспорт DR-09.03](DR_09_03_OCR_LINE_EXPERIMENT.md). [ECON] 0 ₽. Далее Windows -OcrLineAB, продолжение поддержки форматов независимо от открытого OCR quality gate.

## DR-DIARY-025 — 28.12.2026
[OWNER/QA] DR-09.03 Windows, run ID `20261228T115941Z-43829916`, рабочая ветка `feature/document-reader-txt-v0.1`, исходный HEAD 3be9eb3 по выводу владельца перед прогоном. Источник: текстовые сводки PowerShell владельца (36 статусов, время, группировка actual_text). Полные REPORT.json/ZIP, SHA до/после и хеши входов не сверены; статус evidence: OWNER_REPORTED, NOT_INDEPENDENTLY_VERIFIED.
| Вариант | GOLD | SYMBOL | DIGIT | PASS/9 | Время, с |
|---|---:|---:|---:|---:|---:|
| A BEST original PSM6 | 2 | 0 | 3 | 5 | 6.413 |
| B BEST upscale PSM6 | 3 | 0 | 0 | 3 | 10.147 |
| C BEST line PSM7 | 3 | 0 | 0 | 3 | 17.004 |
| D majority 2/3 | 3 | 0 | 0 | 3 | 33.566 |
Итого 14 PASS, 18 FAIL, 4 REVIEW_REQUIRED, CANDIDATES=[], EXIT CODE=1. D включает время A/B/C, не является отдельным вызовом OCR. D отклонил 4 результата (SYMBOL/DIGIT PNG/JPEG), но два PDF_SCAN содержали ошибочное большинство. Точность полного документа не гарантируется согласием.
[QA] Наблюдаемые ошибки: GOLD A PDF_SCAN — S→5 в формуле; SYMBOL — S→5 в параметре или формуле; DIGIT — S→5 в английской строке при сохранении настоящих 5; C в PNG/JPEG — лишний пробел в «Контрол ьная». Это описание выходов, не доказательство внутренних причин модели. Нельзя исправлять S/5 глобальной заменой, нельзя квалифицировать A по 5/9.
[ARCH] DR-DEF-009-01 OPEN. DR-ADR-DEV-09C: эксперимент завершён без кандидата; критерий 9/9 и исходные эталоны неизменны. Production FAST/rus+eng PSM6 не изменяем. Прекратить подбор на той же малой выборке. Отдельная гипотеза для будущего опыта: независимый набор с разными шрифтами, разрешениями, формулами и обычным текстом; отдельно сравнить распознавание символов/формул, оценивать CER/WER, ошибки критических символов, долю отказов и время. Независимая квалификация NOT_PERFORMED.
[DEV] Следующая независимая задача расширения форматов — HTML/HTM: статическое извлечение текста без выполнения JS, без сети, с ограничениями входа/выхода, происхождением фрагментов, проверкой контракта и отрицательными тестами; сначала согласовать интеграцию с worker/service и существующим механическим oracle. Номер этапа уточнить по реестру, чтобы не пересекаться с ранее назначенными DR. RTF/EPUB остаются неподдержанными. [SEC/ECON] Только синтетика и вывод консоли; 0 ₽ дополнительных закупок, без новых установок. 

## DR-DIARY-026 — 28.12.2026
[SA/ARCH] DR-15.01 (дочерний DEV-DR-15, DR-FR-15), DR-ADR-DEV-15A: узкий статический HTML/HTM без сети/JS/новых зависимостей, структурные локаторы, двойной worker, ограничения, закрытый отказ неподдерживаемой структуры. [DEV] HTML adapter, service/worker/UI, форматный gate и manifest, паспорт/RTM/evidence. [QA] Linux 118/118 reader, 9/9 format reporting, 7/12 formats (2 unsupported, 3 OCR blocked rus), GOLD-001 HTML exact 192/192, 7/7; UI JS syntax PASS, полный браузер/Windows и независимая квалификация NOT_RUN. Базовый SHA 0e1290e, исходники получены connector, тесты в отдельном временном дереве; не clean git checkout. [SEC/ECON] OCR unchanged, DR-DEF-009-01 OPEN, нет загрузок пользовательских документов и новых закупок. [Паспорт](IMPLEMENTATION_HTML_V01.md). Далее Windows -Formats.

[QA follow-up] DR-15.01: усилен родительский classify_formats — HTML PASS допустим только при exact_text и html_unit_gate. Новый тест подмены обоих полей; 10/10 format reporting, 14/14 HTML reader повторно PASS. Manifest 58 reporting. Другие сценарии не перезапускались после изменения gate; Windows NOT_RUN. [Evidence](../../../../evals/reader/evidence/linux-html-pilot-20261228/RESULT_GATE.md).

## DR-DIARY-027 — 28.12.2026
[OWNER/QA] Windows HTML DR-15.01, run 20261228T124101Z-23623dbd, после fast-forward 59f0c03: reader 118/118, reporting 58/58, browser 20/20, formats 7/12, HTML PASS html_unit_gate=True; RTF/EPUB UNSUPPORTED, PDF_SCAN/PNG/JPEG FAIL. Итого 203/208 наблюдений PASS, REPORT FAIL/1; load NOT_RUN. Evidence OWNER_REPORTED по сводке PowerShell, полный отчёт/SHA не сверены, браузерный HTML-специфический тест не заявлен. [ARCH/QA] DR-DEF-009-01 OPEN.
[SA/DEV] DR-15.02 / DEV-DR-15.02, DR-ADR-DEV-15B: ограниченный RTF1 ANSI/Unicode, явные отказные коды, байтовые spans абзацев, повторный gate и точный форматный oracle; preflight HTML/RTF stdlib dependency-only. [QA] Linux 133/133 reader (+15), 59/59 reporting (+1), 8/12 formats (EPUB unsupported, 3 OCR blocked rus), RTF 192/192, 7/7; UI JS syntax PASS. Временное дерево из базового SHA, Windows/load/browser RTF NOT_RUN, независимая квалификация не выполнена. [Паспорт](IMPLEMENTATION_RTF_V01.md). [SEC/ECON] Код OCR не меняется, 0 ₽ новых закупок, без пользовательских документов. Далее Windows -Formats.
