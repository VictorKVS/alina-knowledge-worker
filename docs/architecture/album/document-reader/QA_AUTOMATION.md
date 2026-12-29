# DR-QA-001 — единый локальный стенд автоматических испытаний

27.12.2026 · BOUNDED_SYNTHETIC / NOT_QUALIFIED
## Задача и решение
[O/PM] Виктор — автоматизировать процесс отчётности: вместо четырёх файлов один проверяемый пакет.
[SA/ARCH] Сохранить DEV-G1a/DR-ADR-DEV-01 и локальный single-user профиль. Выделить harness, не менять код чтения, не ставить пакеты автоматически. Альтернатива — ручные логи (сложная сверка), CI-only (не подтверждает Windows владельца), автопубликация (риск утечек/credentials). Выбран локальный runner с явным handoff одного ZIP.
[DEV] `RUN_DOCUMENT_READER.ps1 -Test` вызывает `python -B -m evals.reader.run_report`. Из корня репозитория.

```mermaid
flowchart TD
 A[Запуск] --> B[Git SHA и чистота дерева]
 B --> C[48 тестов reader]
 C --> D[11 тестов отчётности]
 D --> E{Unit gate}
 E -->|PASS| F[11 browser checks, если доступен Chromium или Edge]
 E -->|FAIL| G[Browser NOT_RUN]
 F --> H[Git SHA и чистота повторно]
 G --> H
 H --> I[Gate и отчёт JSON/HTML]
 I --> J[SHA256SUMS + проверка ZIP]
 J --> K[Открыть HTML и папку; передать один ZIP]
```

## Паспорт блока DR-QA-001
| Поле | Контракт |
|---|---|
| Вход | чистая рабочая копия, Python 3.11+, точный TEST_MANIFEST.json; только synthetic |
| Выход | REPORT.json, REPORT.html, SHA256SUMS.txt и REPORT_BUNDLE.zip в data/reader-test-evidence/run_id |
| Алгоритм | отдельные процессы для reader/reporting/browser; сверка полного набора имён и статусов, timeout, контроль Git до/после; сборка ZIP с allowlist и повторная проверка |
| Отказ | FAIL 1 при неуспехе/несовпадении тестов; REVIEW_REQUIRED 2 при blocked/skipped browser, dirty/missing/drift Git; PASS_SYNTHETIC 0 только все этапы PASS, чистый неизменный SHA |
| Контроль ИБ | не архивировать raw JSON и private.log, исходные документы, токены, конфигурацию, локальные пути; никаких uploads, Git push, установок, моделей; тестовые данные только синтетические |
| Ограничения | нет автоматической независимой экспертизы; локальный администратор доверенный; SHA256 не является подписью; браузер требует существующий Playwright и browser (на Windows возможен установленный Edge); тайм-аут не является OS sandbox/гарантией kill всего дерева; отчёт при сбое диска может отсутствовать |
| Метрики | expected/passed, test IDs, status, duration unit, browser checks, manifested SHA, python, system, SHA report; производительность reader отдельно |
| Приёмка | 48 reader + 11 reporting + 11 browser проверок при наличии; тесты классификации, пропуска, дрейфа, allowlist ZIP; Windows launcher проверить владельцем |
| Основания | [реализация TXT](IMPLEMENTATION_TXT_V01.md), [план](08_DELIVERY.md), [предыдущие Windows tests](WINDOWS_TEST_RESULT_20261226.md); [код runner](../../../../evals/reader/run_report.py), [manifest](../../../../evals/reader/TEST_MANIFEST.json) |

## Свидетельство разработки
27.12.2026 — локальная Linux проверка точных файлов reader с родительского GitHub SHA и новых файлов harness. Локальный временный Git snapshot b0bb7bd2fb0ce1598e260ab7f3baf832cf3329f2 (не SHA удалённого репозитория): чистый до/после; reader 48/48, reporting 11/11; браузер BLOCKED (Chromium не установлен); REVIEW_REQUIRED, exit 2. ZIP проверен, три allowlisted файла, SHA-256 ca00f2e38cca504409c021959ea380db557d5d0dbd6a8119bd6ccd12c0d26aa1. PowerShell/Windows/Edge фактически не запущены. Никакого заявления о чистоте ещё не испытанного удалённого SHA. Новые закупки 0 ₽; время эксплуатации не измерено.
## Эксплуатация
Пользователь обновляет ветку, затем один launcher. Откроются HTML и папка; передаётся только REPORT_BUNDLE.zip после проверки. Автоматический импорт в Git/публичную KB запрещён без review. Общие отчёты ALINA и будущие DR-19–24 добавлять как версионируемые манифесты, не расширять тестовый охват фиктивно.

## Windows — первое подтверждение отчётности
[DR-QA-001 Windows evidence](QA_WINDOWS_RESULT_20261226.md): 48/48 reader и 11/11 reporting, архив и два хеша проверены; browser BLOCKED: playwright_not_installed. Gate REVIEW_REQUIRED/2. Независимая квалификация не выполнена.

## Повторный запуск Windows после подготовки браузерного профиля
27.12.2026 MSK: [evidence](../../../../evals/reader/evidence/windows-qa-browser-20261226/REPORT.json), 48/48 reader и 11/11 reporting, CRC и 2/2 SHA совпали, exact 59 IDs. Browser ERROR: missing_or_invalid_browser_report, exit 1 FAIL. Корень сбоя не установлен; нужны безопасные категории исключения и номер строки из локального private.log, без токена/полных путей/сырого журнала. Полный browser gate открыт.

## DR-QA-001 rev.2 — диагностический контракт 27.12.2026
Утренний [Windows пакет](../../../../evals/reader/evidence/windows-qa-20261227/REPORT.json): 48/48 + 11/11, архив/2 SHA/59 IDs сверены; browser ERROR missing_or_invalid_browser_report, exit 1. Повторение без диагностики нецелесообразно. Причина неизвестна.
[ARCH/DEV/S] Browser child перехватывает исключение и возвращает ERROR/1 вместе с закрытыми enum stage/error_kind; полный traceback только private.log. Stage: от preflight/playwright_probe до server_start, browser_launch, page_navigation, UTF8, export, CP1251 и result_write. Допустимые значения фильтруются повторно в parent; неизвестные значения заменяются unknown/OtherError. HTML отображает enum, JSON сохраняет его. Не передаются исходный текст исключения, токены, URL, пути. Тайм-аут/аварийный выход без отчёта остаются ERROR; отсутствие пакета BLOCKED.
[QA] 4 новых теста: allowlist, фильтрация, запрет PASS и инъекция исключения до запуска браузера с фактической записью безопасного JSON. Локальный Linux Python 3.12.16: 48/48 reader, 15/15 reporting; чистый временный snapshot c91358f40fe58afc2e7b77c97540cabfef1a957e (не GitHub SHA). Browser BLOCKED chromium_not_installed, exit 2; Windows и реальный браузер не выполнены, независимая квалификация NOT_PERFORMED. Новые закупки 0 ₽.
Следующее действие: обновить Windows, прогнать из существующей QA venv, получить один ZIP. Целевой набор 48+15+11, 74 проверки; диагностика не является исправлением исходной браузерной ошибки.

## DR-QA-001 rev.3 — 27.12.2026
[Windows пакет](../../../../evals/reader/evidence/windows-qa-20261227-browser-diagnostic/REPORT.json) 63/63 PASS, CRC/2 SHA/63 IDs сверены; browser ERROR, stage utf8_ready, kind Error, exit 1. Диагностика локализовала этап, но не первопричину. [DEV/ARCH/S] Гипотеза: JS expression evaluation несовместима с CSP/контекстом страницы; заменены wait_for_function на CSS terminal locator и evaluate на text_content; CSP, Origin и токен не ослаблены, неожиданный terminal state ERROR. 2 mock tests; новая причина диагностируется enum, фактического browser run ещё нет.
[O/SA/QA] [GOLD-001](GOLDEN_DOCUMENT_PROTOCOL.md) — 11 одинаковых текстов в различных кодировках; в ZIP SHA fixture и канонического UTF-8. 59/59 reader + 17/17 reporting на чистом локальном Linux snapshot, browser BLOCKED, exit 2. Windows новой ревизии NOT_RUN. Целевой набор 59+17+11=87 проверок.

## Windows — завершён синтетический QA 27.12.2026
[Evidence](../../../../evals/reader/evidence/windows-gold-20261227/REPORT.json): 59/59 reader + 17/17 reporting + 11/11 browser = 87/87; PASS_SYNTHETIC/0, SHA 0d78f05, clean до/после по отчёту. CRC/allowlist/2 SHA, 76 test IDs, manifest/fixture checkout hash CRLF и canonical SHA сверены; browser checks все true. Исправление browser ожидания прошло на конкретном сценарии; первопричина прежнего сбоя независимо не доказана. Load/real docs NOT_RUN, независимая квалификация NOT_PERFORMED.

## Профиль DR-QA-LOAD-001
[Паспорт и измерения](LOAD_TEST_PROTOCOL.md). Опциональный -Load запускает 6 последовательных synthetic cases и добавляет метрики в тот же ZIP. 59+22+6 PASS Linux, browser BLOCKED exit 2; Windows -Load NOT_RUN.

## DR-QA-FORMAT-001
Windows предыдущего профиля 98/98, [evidence](../../../../evals/reader/evidence/windows-load-20261227/REPORT.json). Новый -Formats добавляет 12 случаев и 8 тестов отчётности: 59 reader + 30 reporting + 11 browser + 6 load (если -Load) + 12 format cases = 118 проверок/сценариев при полном прогоне. Не ожидать 118 PASS до реализации адаптеров. [Паспорт](FORMAT_TEST_PROTOCOL.md).

Windows DR-QA-FORMAT-001 подтверждён: [отчёт](../../../../evals/reader/evidence/windows-formats-20261227/REPORT.json). 59+30+11+6+4 PASS, 8/12 format UNSUPPORTED, 118 сценариев выполнены; статус REVIEW_REQUIRED/2. Проверены CRC, 2 SHA, 89 unit IDs, manifest/fixture и canonical hash. Пробелы форматов не считаются успешным чтением. Следующий шаг DR-07.

DR-07: 14 новых reader tests, 3 новых browser checks; 73 reader + 30 reporting + 14 browser + 6 load + 12 format = 135 сценариев в полном профиле. Linux 73/73 + 30/30 + 6/6, 5/12 format, 7 unsupported, browser BLOCKED, REVIEW_REQUIRED/2. [Evidence](../../../../evals/reader/evidence/linux-pdf-20261227/REPORT.json), [паспорт](IMPLEMENTATION_PDF_TEXT_V01.md).

Windows DR-07: 73+30+14+6+5=128/135 PASS; 7 format UNSUPPORTED, REVIEW_REQUIRED/2. [Отчёт](../../../../evals/reader/evidence/windows-pdf-20261227/REPORT.json), CRC/2 SHA, 103 unit IDs, manifest/fixture/canonical hash сверены. Браузер 14/14; новый PDF-профиль прошёл синтетический сценарий. Далее DR-08.

DR-08: 19 новых reader tests + 3 новых browser checks; 92 reader + 30 reporting + 17 browser + 6 load + 12 format = 157 сценариев. Linux 92/92 + 30/30 + 6/6, 6/12 format PASS, 6 unsupported, browser BLOCKED, REVIEW_REQUIRED/2. [Evidence](../../../../evals/reader/evidence/linux-docx-20261227/REPORT.json).

Windows DR-08: 92+30+17+6+6=151/157 PASS; 6 format UNSUPPORTED, REVIEW_REQUIRED/2. [Отчёт](../../../../evals/reader/evidence/windows-docx-20261227/REPORT.json), CRC/2 SHA, 122 unit IDs, manifest/fixture/canonical hash сверены. Браузер 17/17. Следом DR-09.

DR-09: 104 reader +31 reporting +20 browser +6 load +12 formats = 173 сценария полного профиля. Linux 104/104 +31/31 +6/6, 6/12 format PASS, 3 blocked, 3 unsupported; browser BLOCKED. [Linux-отчёт](../../../../evals/reader/evidence/linux-ocr-20261228/REPORT.json); [паспорт DR-09](IMPLEMENTATION_OCR_V01.md). HTML включает CER/WER, JSON — gate и версию OCR. Для Windows заранее поставить Tesseract rus+eng, отдельный requirements/reader-ocr.txt. Передать один REPORT_BUNDLE.zip.

DR-ENV-01: 104 reader +40 reporting +20 browser +6 load +12 formats = 182 сценария; 14 зависимостей учитываются отдельным реестром, не суммируются с тестами. Linux 104/104 +40/40 +6/6, 6/12 formats; русская модель и браузер отсутствуют, REVIEW_REQUIRED/2. [Linux evidence](../../../../evals/reader/evidence/linux-preflight-20261228/REPORT.json); [Паспорт DR-ENV-01](DR_ENV_01_RUNTIME_PREFLIGHT.md). REPORT.json/HTML включает preflight, версии, признаки наличия, активность функций; ZIP allowlist прежний. Windows новый профиль NOT_RUN.

DR-ENV-02: 104 reader +41 reporting +20 browser +6 load +12 formats = 183 сценария. Новый тест соответствия версий реестру/requirements. Linux 104+41+6 PASS, 6/12 format PASS, 3 BLOCKED, 3 UNSUPPORTED, browser BLOCKED; REVIEW_REQUIRED/2, локальное дерево dirty из-за ранее опубликованного неотслеживаемого паспорта, Git SHA не менялся. [Linux evidence](../../../../evals/reader/evidence/linux-setup-20261228/REPORT.json); [Паспорт DR-ENV-02](DR_ENV_02_SETUP.md). Windows setup NOT_RUN.

Windows DR-ENV-02/DR-09: 177/183 PASS, все unit/browser/load, 3 OCR FAIL, 3 неподдержанных; SHA verified. [Windows evidence](../../../../evals/reader/evidence/windows-ocr-20261228/REPORT.json). Новый профиль DR-09.01 104 reader +46 reporting +20 browser +6 load +12 formats = 188 сценариев основного QA. 24 отдельных OCR AB наблюдения через -OcrAB, не суммируются с основным QA. Linux AB BLOCKED (rus); 5 новых unit PASS, Linux reader/reporting/load PASS. [Паспорт DR-09.01](DR_09_01_OCR_SYMBOL_EXPERIMENT.md).

DR-09.02: 104 reader +51 reporting +20 browser +6 load +12 formats = 193 сценария основного QA. 24 отдельных model AB наблюдения через -OcrModelAB / SETUP_OCR_BEST.ps1 -Test. Windows DR-09.01 0/24, [Windows AB evidence](../../../../evals/reader/evidence/windows-ocr-ab-20261228/REPORT.json). Linux 104+51+6 PASS, 6/12 formats, 24/24 model AB BLOCKED. Никакого изменения production; Windows BEST NOT_RUN. [Паспорт DR-09.02](DR_09_02_OCR_MODEL_EXPERIMENT.md).

DR-09.03: 104 reader +57 reporting +20 browser +6 load +12 formats = 199 сценариев основного QA. 36 отдельных наблюдений -OcrLineAB, D агрегирует A-C, не отдельный OCR вызов. Windows DR-09.02 5/24, [Windows model AB evidence](../../../../evals/reader/evidence/windows-ocr-model-20261228/REPORT.json). Linux 104+57+6 PASS, 6/12 formats; 36 BLOCKED. [Паспорт DR-09.03](DR_09_03_OCR_LINE_EXPERIMENT.md). Windows line experiment NOT_RUN.

DR-15.01: manifest 118 reader (+14) +57 reporting +20 browser +6 load +12 formats = 213 запланированных сценариев. Локально реально выполнены 118 reader +9 format reporting (подмножество 57) и 12 форматов: 7 PASS, 2 UNSUPPORTED, 3 OCR BLOCKED. Остальные reporting/load/browser/Windows NOT_RUN в данном шаге. [Паспорт HTML](IMPLEMENTATION_HTML_V01.md).

DR-15.01 follow-up: 118 reader +58 reporting +20 browser +6 load +12 formats = 214 запланированных. Повторно 14/14 новых HTML reader и 10/10 format reporting PASS, включая отказ при подмене HTML gate / exact_text; остальные тесты после follow-up не перезапускались.

DR-15.02: manifest 133 reader (+15) +59 reporting (+1) +20 browser +6 load +12 formats = 230 запланированных. Фактически Linux 133/133 reader, 59/59 reporting, 8/12 formats, UI JS syntax PASS; browser/load/Windows новой ревизии NOT_RUN. HTML/RTF добавлены в preflight как dependency-only (Python stdlib, не функциональная квалификация). [Паспорт RTF](IMPLEMENTATION_RTF_V01.md).

DR-15.03: manifest 148 reader (+15) +60 reporting (+1) +20 browser +6 load +12 formats = 246 запланированных. Фактически Linux 148/148 reader, 60/60 reporting, 9/12 formats, UI JS syntax PASS; browser/load/Windows новой ревизии NOT_RUN. EPUB preflight dependency-only. [Паспорт EPUB](IMPLEMENTATION_EPUB_V01.md).

DR-15.03.1: manifest 149 reader (+1) +60 reporting +20 browser +6 load +12 formats = 247 запланированных. Windows предыдущего SHA 147/148 reader, reporting PASS, browser/formats не запущены (OWNER_REPORTED). Linux после fix 149/149 reader, 60/60 reporting, 16/16 EPUB, 9/12 formats; Windows retest NOT_RUN.

DR-15.04: manifest 161 reader (+12) +61 reporting (+1) +20 browser +6 load +13 formats = 261 запланированных проверок. Linux 161/161 reader / 61/61 reporting PASS, 10/13 formats PASS (3 OCR BLOCKED), JS syntax PASS. Windows/browser/load новой ревизии NOT_RUN. XLSX preflight dependency-only. Предыдущий Windows SHA 9d3a242: 149/149 reader, 60/60 reporting, 20/20 browser, 9/12 formats (OWNER_REPORTED).

DR-15.05: manifest 174 reader (+13) +62 reporting (+1) +20 browser +6 load +14 formats = 276 запланированных проверок. PPTX preflight dependency-only. Предыдущий Windows SHA bbae5be: 161/161 reader, 61/61 reporting, 20/20 browser, 10/13 formats (OWNER_REPORTED). Новая матрица Linux 11/14 PASS, 3 OCR BLOCKED. Windows/browser/load новой ревизии NOT_RUN.
Фактические Linux regression: 174/174 reader, 62/62 reporting PASS, node --check PASS; [Evidence](../../../../evals/reader/evidence/linux-pptx-pilot-20261228/RESULT.md).

DR-15.06: manifest 188 reader (+14) +63 reporting (+1) +20 browser +6 load +15 formats = 292 запланированных проверок. ODT preflight dependency-only. Предыдущий Windows SHA d8e4f91: clean retest 174/174 reader, 62/62 reporting, 20/20 browser, 11/14 formats (OWNER_REPORTED). Новая матрица Linux 12/15 PASS, 3 OCR BLOCKED. Windows/browser/load новой ревизии NOT_RUN.
Фактические Linux regression: 188/188 reader, 63/63 reporting PASS, node --check PASS; [Evidence](../../../../evals/reader/evidence/linux-odt-pilot-20261228/RESULT.md).

DR-15.07: manifest 204 reader (+16) +64 reporting (+1) +20 browser +6 load +16 formats = 310 запланированных проверок. ODS preflight dependency-only. Предыдущий Windows SHA 0eacd1d: clean 188/188 reader, 63/63 reporting, 20/20 browser, 12/15 formats (OWNER_REPORTED). Новая матрица Linux 13/16 PASS, 3 OCR BLOCKED. Windows/browser/load новой ревизии NOT_RUN.
Фактические Linux regression: 204/204 reader, 64/64 reporting PASS, node --check PASS; [Evidence](../../../../evals/reader/evidence/linux-ods-pilot-20261228/RESULT.md).

DR-15.08: manifest 218 reader (+14) +65 reporting (+1) +20 browser +6 load +17 formats = 326 запланированных проверок. ODP preflight dependency-only. Предыдущий Windows SHA a8cd8b1: clean 204/204 reader, 64/64 reporting, 20/20 browser, 13/16 formats (OWNER_REPORTED). Новая матрица Linux 14/17 PASS, 3 OCR BLOCKED. Windows/browser/load новой ревизии NOT_RUN.

DR-09.04: 8 новых reporting tests, manifest 218 reader +73 reporting +20 browser +6 load +17 formats = 334 запланированных проверок. Отдельная -OcrGlyph матрица 996 synthetic isolated glyphs (166 × 2 holdout fonts × 3 profiles); не включается в общий format gate. Linux 5/18 target correct (S 0/6, 5 2/6, $ 3/6), 13 review, 0 wrong accept из 996 случаев, 978 safe rejection; FAIL. 8/8 новых контрактных тестов PASS. Production OCR unchanged, DR-DEF-009-01 OPEN. Windows/full-regression NOT_RUN; qualification NOT_PERFORMED. Локальный REPORT.json без архивирования пользовательских документов. Windows bc9ab9cac1afb25318de1ae3e063f15b50f2b7cc OWNER_REPORTED clean: Python 3.12.10, 218/218 reader, 65/65 reporting, 20/20 browser, 14/17 formats; ODP 1577 bytes/0.430048 s, similarity 1.0, missing lines []; OCR PDF_SCAN/PNG/JPEG FAIL, CER 0.005235602094240838, WER 0.03125, missing reference line 6. Полный архив не проверялся.

DR-09.05: +10 новых reporting tests, manifest 218 reader +83 reporting +20 browser +6 load +17 formats = 344 запланированных проверок. Отдельная -OcrDual матрица 24 наблюдений, не является общей матрицей форматов. Linux: 10/10 новых контрактных тестов PASS (1.152 s), 24/24 BLOCKED в основном опыте (12 OCR_LANGUAGE_MISSING и 12 WINDOWS_OCR_UNAVAILABLE), 12/12 пар с одинаковым input/pixel SHA. Кандидатов нет, CER/WER не измерены для основной матрицы. Дополнительный локальный smoke EN-ORDER CLEAN с Tesseract 5.5.0 eng (вне матрицы) FAIL: CER 0.019417475728155338, WER 0.15, 3/4 critical lines, пробелы в уравнении; не считать результатом production rus+eng. WinRT bridge не исполнялся на Linux. Полная регрессия нового SHA NOT_RUN, Windows NOT_RUN.

DR-09.05 Windows OWNER_REPORT_VERIFIED: Windows run 20261228T203321Z-0f5b47b8 SHA d86f5eb1432c8f95e98cc0306fbacfaeab58d37e, clean before/after, Python 3.12.10 / Pillow 13.0.0, Tesseract v5.4.0.20240606. 24/24 наблюдений измерены; 12 пар input/pixel SHA совпадают внутри отчёта. Tesseract 0/12 exact, 24/45 critical, CER macro 0.03623943356853591, WER macro 0.18333333333333332, 4.210 s; Windows OCR 6/12 exact, 36/45 critical, CER macro 0.018197820270874545, WER macro 0.0587719298245614, 9.882 s; 12/12 different, 0 same_exact, 0 same_wrong; candidates []. FAIL exit 1. OWNER_REPORT_VERIFIED: пересчитаны все score/summary, matrix keys, primary language, probe/bridge SHA match при LF→CRLF. Сами снимки и файлы шрифтов не получены, независимый повтор NOT_PERFORMED. Сводка и SHA исходного отчёта без публикации полного файла. Полная регрессия и квалификация не выполнялись.

DR-09.06: +15 новых reporting tests, manifest 218 reader +98 reporting +20 browser +6 load +17 formats = 359 запланированных проверок. Отдельная -OcrLang матрица 12 страниц / 24 views, не является общей матрицей форматов. Linux: 15/15 новых контрактных тестов PASS (0.866 s); 12 страниц / 24 языковых вызова BLOCKED (WINDOWS_OCR_UNAVAILABLE), coverage/precision/CER/WER null, кандидата нет; WinRT bridge не исполнялся. Полная регрессия нового SHA и Windows NOT_RUN; qualification NOT_PERFORMED.

DR-09.06 Windows OWNER_REPORT_VERIFIED: Windows run 20261228T205432Z-0435c934 SHA bff6cb04b66e4ad0a6426c88db321b34a4946bc9, clean before/after, Python 3.12.10 / Pillow 13.0.0. 20/24 measured, 4 BLOCKED WINDOWS_OCR_ROTATION_UNSUPPORTED (LANG-INVOICE CLEAN/JPEG45 both views; actual angle/null not recorded, cause beyond guard undetermined). Per 10 measured pages: ru-RU 0/10 exact, CER macro 0.04168449678288401, WER macro 0.14592636895268474, 8.810 s; en-US 0/10 exact, CER macro 0.3135657333958686, WER macro 0.32278375863902176, 9.446 s. 10 review pages, 2 unavailable; 60 references, 6 accepted, 5 correct, 1 wrong, 55 uncovered references, precision 5/6=83.33%, coverage null because incomplete. LANG-NOTICE JPEG45 line 4: expected 'Fee: $ 56; X = 5 * 8.', both accepted 'Fee: $ * 8.'; loss of critical information. BLOCKED exit 2, candidate false; observed wrong acceptance violates acceptance criterion independently of unavailable rows. OWNER_REPORT_VERIFIED: matrix, recalculated geometry/evaluation/raw scores/summary, measured language, probe/bridge SHA match after LF→CRLF. Raw images/fonts not received, independent reexecution NOT_PERFORMED. Полная регрессия и квалификация не выполнялись.

DR-09.07A: изолированный CLI-пилот ручной сверки PDF OCR. 13/13 Linux synthetic contract tests PASS (Python 3.12.16, Pillow 13.0.0, pypdf 6.21.4, pypdfium2 5.13.0; OCR mock, реальные синтетические PDF raster). Исходный OCR и gate неизменны; HUMAN_ATTESTED — декларация оператора, не автоматическая точность, knowledge_handoff BLOCKED. Windows, UI, full regression, real documents NOT_RUN; qualification NOT_PERFORMED; DR-DEF-009-01 OPEN. Манифест: 231 reader +98 reporting +20 browser +6 load +17 formats = 372 запланированных проверок. Отдельная команда: `python -B -m unittest discover -s tests/reader -p test_pdf_ocr_review.py -v`.

Windows OWNER_REPORTED, SHA 0ba8b52a5356a168a75fa95ffc6d631f0974baaf, clean tree True, Python 3.12.10: reader 231/231, reporting 98/98, browser 20/20 PASS, formats 14/17; PDF_TEXT 0.662251 s, exact; PDF_SCAN 2.590705 s FAIL, PNG 1.45186 s FAIL, JPEG 1.475516 s FAIL; similarity 0.994764, missing reference line 6, CER 0.005235602094240838, WER 0.03125. Exit 1. Полный архив не получен; не независимая квалификация.

DR-09.07B — отдельное локальное окно Tkinter: оригинал, редактируемый текст, навигация, масштаб, явное подтверждение каждой страницы и метка оператора. Изменение отзываeт подтверждение, SHA текста подтверждения сверяется в approve. Нет автоматического выпуска, HTTP/KB не изменены; HUMAN_ATTESTED, knowledge_handoff BLOCKED. Linux targeted 24/24 PASS (13 прежних +11 новых, реальный синтетический PDF raster, OCR mock; 1.005 s). Живой GUI NOT_RUN: X display недоступен, пробный Xorg не запустился. Windows GUI, полная регрессия нового SHA, live OCR demo NOT_RUN; qualification NOT_PERFORMED. DR-DEF-009-01 OPEN. План: 242 reader +98 reporting +20 browser +6 load +17 formats = 383. [Протокол и инструкция](DR_09_07B_PDF_REVIEW_UI.md).

## DR-07.01 — mixed-page PDF
Windows OWNER_REPORTED, SHA b98fc3e7cd7b78ed852390c007885f33e37898ba, clean tree True, Python 3.12.10: reader 242/242, reporting 98/98, browser 20/20 PASS, formats 14/17 FAIL exit 1. PDF_TEXT exact 47698 B/0.759469 s; PDF_SCAN 38716 B/2.967567 s CER 0.005235602094240838 WER 0.03125; PNG 37097 B/1.779698 s и JPEG 60007 B/1.827462 s CER 0.010471204188481676 WER 0.09375; missing reference line 6 во всех трех, PNG/JPEG similarity 0.992126, PDF_SCAN 0.994764. Размеры всех трех OCR-контейнеров изменились относительно предыдущего run; исходные hashes/пиксели/logs не получены, причинное заключение о регрессии OCR не делаем. GUI demo NOT_REPORTED, независимая квалификация не выполнена.

DR-07.01 / DR-09 — ограниченный mixed-page PDF: отдельные текстовые страницы извлекаются напрямую, отдельные single-image scan страницы OCR, порядок и физические номера сохраняются; same-page text+image, blank, forms и unsupported content отклоняются. Worker fallback только PDF_OCR_REQUIRED после прежних text/scan adapters, другие ошибки не ослабляются. Повторный gate mixed candidate, knowledge_handoff BLOCKED; web UI явно показывает черновик. Manual UI mixed flow NOT_IMPLEMENTED. Linux 53/53 targeted reader (14 PDF +24 review +15 mixed), 2/2 new reporting, node syntax PASS. PDF_MIXED GOLD-001 generation PASS, live worker BLOCKED OCR_LANGUAGE_MISSING/safe rejection; CER/WER не измерены. Реальные документы, Windows нового SHA, full regression, GUI NOT_RUN, qualification NOT_PERFORMED. DR-DEF-009-01 OPEN. План: 257 reader +100 reporting +20 browser +6 load +18 formats = 401. [Паспорт](DR_07_01_MIXED_PDF.md).

## DR-07.01 Windows / DR-09.07C
Windows OWNER_REPORTED, SHA b62c2a49c1d079c1b4c9894f9fc8cb437012c2fc, clean tree True, Python 3.12.10: reader 257/257, reporting 100/100, browser 20/20 PASS, formats 14/18 FAIL exit 1. PDF_TEXT exact 47698 B/0.720231 s. PDF_MIXED generated 65887 B, read 3.220737 s, similarity 0.994764, missing reference line 6, CER 0.005235602094240838, WER 0.03125; same metrics PDF_SCAN 38716 B/2.874643 s. PNG/JPEG CER 0.010471204188481676, WER 0.09375, similarity 0.992126, missing line 6. Mixed OCR produced text but did not satisfy strict exact gate. Full raw report, pixel and gate detail not received; GUI demo NOT_REPORTED, qualification NOT_PERFORMED.

DR-09.07C — local mixed PDF review: accept only prior valid MIXED_PDF_OCR_CANDIDATE_ONLY receipt with blocked KB, reclassify physical pages and check digital text SHA, raster all pages under review pixel limits without rerunning OCR. Mixed manifest and approval schema v0.2 with per-page source route; pure scan v0.1 unchanged. Explicit all-page human attestation, edits revoke, source/draft/PNG/manifest/text hashes; no auto release, KB BLOCKED, accuracy NOT_ASSESSED. Desktop labels page route, -PdfMixedReviewDemo generates separate text/scan pages locally. Linux targeted 63/63 PDF reader tests (53 previous +10 new; 5.058 s), real synthetic PDF raster and mock OCR, CLI help/syntax PASS. Windows new SHA, actual GUI, live OCR demo, full regression NOT_RUN. DR-DEF-009-01 OPEN. План: 267 reader +100 reporting +20 browser +6 load +18 formats = 411. [Протокол](DR_09_07C_MIXED_PDF_REVIEW.md).

## DR-07.02 — раздельные области одной PDF-страницы
Windows OWNER_REPORTED, SHA 0f4d30eed6cf5dfd558154db258993950b57ac3d, clean tree True, Python 3.12.10: reader 267/267, reporting 100/100, browser 20/20 PASS, formats 14/18 FAIL, exit 1. PDF_TEXT exact (0.658937 s); PDF_SCAN/PDF_MIXED CER 0.005235602094240838, WER 0.03125; PNG/JPEG CER 0.010471204188481676, WER 0.09375; missing reference line 6 во всех четырех. Полный JSON/GUI demo не предоставлялись; qualification NOT_PERFORMED.

DR-07.02 — отдельный ограниченный адаптер: одна PDF-страница, цифровой текст строго выше одной неперекрывающейся растровой области, прямое извлечение и OCR только crop; координаты OCR относительно полной страницы, repeat gate, knowledge_handoff BLOCKED. Наложения, множественные изображения, несколько страниц в этом профиле и сложная графика отклоняются. Ручная проверка региона пока не реализована. Linux targeted 74/74 reader, 4/4 reporting (включая 11 и 2 новых соответственно), node syntax PASS; GOLD-001 PDF_REGION generation PASS, live worker BLOCKED OCR_LANGUAGE_MISSING/safe rejection; CER/WER не измерены. Windows новой ревизии, полная регрессия, реальное OCR и производственная квалификация NOT_RUN. DR-DEF-009-01 OPEN. План: 278 reader +102 reporting +20 browser +6 load +19 formats = 425.

[Паспорт](DR_07_02_PDF_REGION.md).

## DR-09.07D — ручная сверка PDF-области
Windows OWNER_REPORTED, SHA 1a2e8b4cd41c99558d7f78dfd0570142a1cc4565, clean True, Python 3.12.10: reader 278/278, reporting 102/102, browser 20/20 PASS, formats 14/19 FAIL exit 1. PDF_REGION generation PASS 65488 B, read 3.818384 s, similarity 0.994764, missing reference line 6, CER 0.005235602094240838, WER 0.03125 (такие же метрики PDF_SCAN/PDF_MIXED); PNG/JPEG CER 0.010471204188481676, WER 0.09375. PDF_TEXT exact. Полный JSON/GUI demo не предоставлялись; причины ошибки конкретного символа именно в этом run не подтверждены.

DR-09.07D: локальная ручная сверка PDF_REGION, schema v0.3. Общая страница с контуром raster-области, цифровой текст отдельно только для чтения, редактирование только OCR-зоны. Независимая повторная проверка геометрии и цифрового текста из исходного PDF, без повторного OCR; source/draft/digital/PNG/manifest/review hashes, подтверждение всей страницы и OCR-зоны, правки отзывают подтверждение. Квитанция HUMAN_ATTESTED не оценивает точность, corrected_line_locators NOT_ASSIGNED, KB BLOCKED. -PdfRegionReviewDemo создаёт локальный синтетический PDF. Linux 86/86 targeted reader (74 прежних +12 новых), 4/4 targeted reporting, CLI help PASS, mock OCR; Windows новой ревизии, GUI, live OCR, полная регрессия и независимая квалификация NOT_RUN. DR-DEF-009-01 OPEN. План: 290 reader +102 reporting +20 browser +6 load +19 formats = 437.

[Протокол](DR_09_07D_PDF_REGION_REVIEW.md).

## DR-09.08 — факторное исследование словарных механизмов OCR
Windows OWNER_REPORTED, SHA 0b46ce04a0f2f623576186eab6612b4ed1651c8c, clean True, Python 3.12.10: reader 290/290, reporting 102/102, browser 20/20 PASS, formats 14/19 FAIL exit 1. PDF_REGION 65488 B, read 3.128903 s, similarity 0.994764, missing reference line 6, CER 0.005235602094240838, WER 0.03125 (такие же метрики PDF_SCAN/PDF_MIXED); PNG/JPEG CER 0.010471204188481676, WER 0.09375. PDF_TEXT exact. Полное фактическое OCR-содержимое и GUI demo не предоставлялись; причина дефекта в данной ревизии не доказана.

DR-09.08: изолированный факторный эксперимент Tesseract 2×2, A штатный, B отключение словарей слов/биграмм, C отключение словарей числовых/пунктуационных шаблонов, D оба. Только установленные rus+eng, PSM6, одинаковый PNG и pixel SHA на вариант; GOLD-001 пять OCR-маршрутов, четыре новые контрастные страницы × PNG/JPEG = 13 входов, 52 строки. Точный исходный текст, CER/WER, порядковые несовпадения, paired fixed/regressed, gold/holdout отдельно; кандидат лишь при полной матрице, хешах моделей, 13/13 exact и улучшении без регрессий, не выпуск. -OcrDict; рабочие OCR/форматные gate не изменены. Linux reporting subset 16/16 PASS (4 прежних +12 новых); PDF reader subset 86/86 PASS. Все 13 растровых входов сгенерированы, 52/52 OCR BLOCKED OCR_LANGUAGE_MISSING (rus отсутствует), метрики отсутствуют. Отдельная smoke eng-only на DICT-ORDER PNG, Tesseract 5.5.0: A/B/C/D все FAIL CER 0.022727272727272728; не результат rus+eng. Windows новый SHA и live bilingual, full regression, qualification NOT_RUN. DR-DEF-009-01 OPEN. План: 290 reader +114 reporting +20 browser +6 load +19 formats = 449.

[Протокол](DR_09_08_OCR_DICTIONARY_ABLATION.md).

## DR-09.08 Windows: отрицательный результат и решение
Windows OWNER_REPORTED, SHA 0fdb26815b72f356720dda90ef734900d5adf740, clean true, Python 3.12.10, Tesseract 5.4.0.20240606. DR-09.08: 52/52 measured FAIL, candidates [], exit 1. A/B/C/D: каждый 0/13 exact, 0/5 GOLD, 0/8 contrast; macro CER 0.03531425928979771 и macro WER 0.154709100239286 одинаковы. Все 13 пар сравнения имеют одинаковые опубликованные CER/WER и статус во всех вариантах. Суммарное время вызовов OCR A 4.343598 с, B 4.442516 с, C 4.320279 с, D 4.490318 с. Источник — переданный текстовый Markdown-отчёт; сырые результаты, SHA моделей/растра и фактические строки не предоставлялись. Равенство метрик не доказывает тождество строк и не доказывает первопричину. На данном корпусе отключение словарных механизмов не улучшило измеренные показатели.

DR-09.08 закрыт как отрицательный эксперимент, DR-DEF-009-01 OPEN. Production OCR, строгий exact gate и knowledge_handoff BLOCKED неизменны. DR-09.09 PROPOSED — сначала инвентаризация уже установленных локальных vision-моделей через `ollama list` и `ollama show <точный установленный тег>`; не загружать модели, не запускать cloud и не покупать оборудование. Наличие CLI/тега не означает vision capability или локальное выполнение. Если обнаружится подходящая действительно локальная модель, отдельно спроектировать ограниченный A/B с синтетическими изображениями, проверкой происхождения, exact/CER/WER, ошибками на настоящих S/5 и временем/памятью; без исправления или передачи знаний. Если модели нет, остановить это направление без закупок и выполнить ранее подготовленную ручную сверку PDF. Новых тестов кода в этой документационной ревизии нет, GUI прошлой ревизии NOT_REPORTED, qualification NOT_PERFORMED.

[План DR-09.09](DR_09_09_LOCAL_VISION_FEASIBILITY.md).
