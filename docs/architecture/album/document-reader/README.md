# ALINA Document Reader — инженерный пакет ALN-UR-DOC-001

24.12.2026 · проект v0.1 · DRAFT / NOT_QUALIFIED. Новый продуктовый контур над существующим BP-01.01–06. Это **не** утверждение, что старая Studio уже читает произвольные документы. Учебный репозиторий OTUS и замороженные evidence не меняются.

[← Инженерный альбом](../ENGINEERING_ALBUM.md) · [план разработки](../DEVELOPMENT_PLAN.md) · [исходная SRS](../SA-01_SRS.md)

| Роль | Артефакт |
|---|---|
| [PM] Продукт | [Паспорт идеи, границы и экономика](00_PRODUCT.md) |
| [BA] Бизнес-аналитик | [TO-BE, бизнес-схема и RACI](01_BUSINESS_PROCESS.md) |
| [SA] Системный аналитик | [Требования, контракты, ошибки, состояния](03_SYSTEM_ANALYSIS.md) · [RTM](RTM.csv) |
| [ARCH] Архитектор | [Компоненты, границы доверия, последовательность, профили](04_ARCHITECTURE.md) · [ADR](06_DECISIONS.md) |
| [RESEARCH] Исследование | [Инвентаризация кода и мировые аналоги](02_INVENTORY.md) · [Источники](05_SOURCES.md) |
| [DEV] Разработчик | [Паспорта ниже](#реестр-блоков) · [Рабочий план](08_DELIVERY.md) |
| [QA/S/E] Приёмка | [Протокол измерения](07_EVALUATION.md) · [Каталог испытаний](TEST_REGISTER.csv) |
| [FATHER] История решений | [Дневник](09_DIARY.md) · [Машиночитаемые паспорта](BLOCK_REGISTER.json) |

## Реестр блоков
- [DR-01 — Регистрация задания и полномочий](passports/DR-01.md) — P0; DR-FR-01; NOT_RUN
- [DR-02 — Безопасный приём и неизменяемые байты](passports/DR-02.md) — P0; DR-FR-02; NOT_RUN
- [DR-03 — Идентификация формата и защитный шлюз](passports/DR-03.md) — P0; DR-FR-03; NOT_RUN
- [DR-04 — Паспорт источника и предварительная идентификация](passports/DR-04.md) — P0; DR-FR-04; NOT_RUN
- [DR-05 — Планировщик и выбор адаптера](passports/DR-05.md) — P0; DR-FR-05; NOT_RUN
- [DR-06 — Чтение TXT и простого текста](passports/DR-06.md) — P0; DR-FR-06; NOT_RUN
- [DR-07 — PDF с текстовым слоем](passports/DR-07.md) — P0; DR-FR-07; NOT_RUN
- [DR-08 — Чтение DOCX](passports/DR-08.md) — P0; DR-FR-08; NOT_RUN
- [DR-09 — Локальный OCR страниц и областей](passports/DR-09.md) — P0; DR-FR-09; NOT_RUN
- [DR-10 — Восстановление структуры и карта визуальных объектов](passports/DR-10.md) — P0; DR-FR-10; NOT_RUN
- [DR-11 — Каноническая модель и происхождение](passports/DR-11.md) — P0; DR-FR-11; NOT_RUN
- [DR-12 — Контроль качества и обработка неполноты](passports/DR-12.md) — P0; DR-FR-12; NOT_RUN
- [DR-13 — Фиксация представления и безопасный предпросмотр](passports/DR-13.md) — P0; DR-FR-13; NOT_RUN
- [DR-14 — Перевод с выравниванием оригинала](passports/DR-14.md) — P1; DR-FR-14; NOT_RUN
- [DR-15 — Дополнительные офисные и электронные форматы](passports/DR-15.md) — P1; DR-FR-15; NOT_RUN
- [DR-16 — Изображения, схемы и формулы](passports/DR-16.md) — P1; DR-FR-16; NOT_RUN
- [DR-17 — Чтение веб-страниц](passports/DR-17.md) — P2; DR-FR-17; NOT_RUN
- [DR-18 — Транскрипция аудио и видео](passports/DR-18.md) — P2; DR-FR-18; NOT_RUN

**P0 (13 блоков)**: безопасный локальный TXT, PDF, DOCX и скан PDF, структура/preview/карта покрытия. **P1**: перевод, дополнительные офисные и электронные форматы, визуальное понимание. **P2**: веб, аудио и видео. Все 18 паспортов проектные: реализация и независимое подтверждение впереди. Ни одна ветка расширения не активируется автоматически.

## Реализация DEV-G1a — TXT pilot

[Открыть паспорт реализации, точные границы и запуск](IMPLEMENTATION_TXT_V01.md). Реализован отдельный узкий вертикальный срез DR-01–06/10–13; 48/48 synthetic unit/HTTP в Linux, Windows unit/HTTP 48/48 по [отчётам владельца](WINDOWS_TEST_RESULT_20261226.md); реальный браузер ещё NOT_RUN. P0 в целом остаётся открытым, PDF/OCR/DOCX не реализованы в новом reader.

## План библиотек и обработки больших документов
[DEV-LIB-001](DEPENDENCY_PLAN.md) · [Реестр 18 программных зависимостей/кандидатов](LIBRARY_REGISTER.csv). DR-19–24 — предложенная дельта, ещё не реализована.

[Инвентаризация Windows 26.12.2026](WINDOWS_INVENTORY_20261226.md) — сведения владельца стенда, без установки; Windows unit/HTTP завершён по отчётам владельца, browser smoke предстоит.

[Первый автоматизированный отчёт Windows](QA_WINDOWS_RESULT_20261226.md): 59/59; browser BLOCKED, общий REVIEW_REQUIRED.

## DR-09 — OCR пилот (28.12.2026)
[паспорт DR-09](IMPLEMENTATION_OCR_V01.md) · [Linux-отчёт](../../../../evals/reader/evidence/linux-ocr-20261228/REPORT.json). TXT, PDF text, ограниченный DOCX уже имеют 6/12 точных результатов GOLD-001; PNG/JPEG/PDF scan — реализованные OCR-кандидаты, двуязычная проверка заблокирована отсутствием rus на Linux; Windows NOT_RUN. RTF/HTML/EPUB предстоят. Предыдущий TXT-only раздел исторический.

## Проверка установленного окружения
[Паспорт DR-ENV-01](DR_ENV_01_RUNTIME_PREFLIGHT.md) · [Linux evidence](../../../../evals/reader/evidence/linux-preflight-20261228/REPORT.json). Запуск RUN_DOCUMENT_READER.ps1 -Preflight проверяет только окружение; обычный старт и QA также проверяют его автоматически. Для нескольких локальных Python venv необходимо передать -PythonPath. Текущий проектный OCR data каталог подхватывается в новой сессии автоматически, если не переопределён TESSDATA_PREFIX.

### Установка согласованного окружения
[Паспорт DR-ENV-02](DR_ENV_02_SETUP.md). SETUP_READER_ENV.ps1 -Test создаёт или переиспользует .venv-alina-reader, устанавливает закреплённые зависимости, проверяет pip check и preflight, запускает комплекс только при готовности. -InstallBrowser разрешает дополнительную загрузку Chromium. Обычный RUN_DOCUMENT_READER.ps1 не устанавливает программ.

## DR-09.01 OCR: ошибка в формуле и сравнительный эксперимент
[Windows evidence](../../../../evals/reader/evidence/windows-ocr-20261228/REPORT.json); 177/183 PASS (три OCR формата ошиблись в одном символе S→$, три формата не поддерживаются). [Паспорт DR-09.01](DR_09_01_OCR_SYMBOL_EXPERIMENT.md). RUN_DOCUMENT_READER.ps1 -OcrAB создаёт один ZIP сравнительных наблюдений. Ни один новый профиль не активируется автоматически.

## DR-09.02 — сравнение FAST/BEST и предобработки
[Windows AB evidence](../../../../evals/reader/evidence/windows-ocr-ab-20261228/REPORT.json): 0/24 языки/PSM; ни один режим не выбран. [Паспорт DR-09.02](DR_09_02_OCR_MODEL_EXPERIMENT.md). Явный SETUP_OCR_BEST.ps1 -Test скачивает две модели из Tesseract tessdata_best 4.1.0 в отдельный каталог, запускает 24 сравнения. Python, Tesseract, основную FAST конфигурацию не переустанавливает. BEST не обязательная зависимость.

## DR-09.03 — построчное OCR и согласование
[Windows model AB evidence](../../../../evals/reader/evidence/windows-ocr-model-20261228/REPORT.json): BEST upscale точен для GOLD 3/3, но ошибается на контрольном символе S→5; общий 5/24, defect OPEN. [Паспорт DR-09.03](DR_09_03_OCR_LINE_EXPERIMENT.md). RUN_DOCUMENT_READER.ps1 -OcrLineAB использует уже установленные BEST и три эталона (включая истинную цифру 5), 36 наблюдений; не меняет production.

## DR-15.01 — статический HTML/HTM (пилот)
[Паспорт](IMPLEMENTATION_HTML_V01.md): ограниченный профиль без сети/JS, лексические структурные единицы с локаторами и повторной сверкой. Linux 118/118 reader, 9/9 format reporting, HTML GOLD-001 exact 192/192, 7/7 строк; 7/12 матрицы, RTF/EPUB UNSUPPORTED, OCR BLOCKED (rus). Windows и браузер HTML NOT_RUN, DR-DEF-009-01 OPEN. Предшествующие данные о неподдерживаемом HTML исторические. Полный DR-15 и DR-17 не завершены.

## DR-15.02 — RTF (лексический пилот)
[Паспорт](IMPLEMENTATION_RTF_V01.md). Windows DR-15.01 по сводке владельца: 118 reader +58 reporting +20 browser PASS, HTML PASS, 7/12 formats; OCR 3 FAIL, RTF/EPUB неподдерживались. Linux DR-15.02: 133 reader +59 reporting PASS; 8/12 formats, RTF GOLD-001 exact 192/192, 7/7 строк. EPUB UNSUPPORTED, OCR BLOCKED (rus). Ограниченный RTF1 без сложных destinations/OLE/font tables; Windows RTF и независимая квалификация NOT_RUN. Предшествующее описание неподдерживаемого RTF историческое.

## DR-15.03 — EPUB (text-only spine pilot)
[Паспорт](IMPLEMENTATION_EPUB_V01.md). Windows DR-15.02 OWNER_REPORTED: reader/reporting PASS, RTF/HTML gates True, 8/12 formats, OCR FAIL. Linux DR-15.03: 148 reader +60 reporting PASS; 9/12 formats, EPUB GOLD-001 192/192, 7/7. 3 OCR BLOCKED (rus). Ограниченный EPUB3, без DRM/сложных ресурсов, Windows EPUB и независимая квалификация NOT_RUN. Исторический статус EPUB UNSUPPORTED не является текущим.

## DR-15.03.1 — исправление межплатформенного пути ZIP
Windows DR-15.03 OWNER_REPORTED: 147/148 reader, reporting PASS; тест traversal_and_symlink получил другой код при безопасном отказе; browser/formats NOT_RUN. Исправлен исходный ZIP member name до нормализации, переносимый negative fixture; Linux 149/149 reader, 60/60 reporting, 9/12 format PASS. Windows retest NOT_RUN. DR-DEF-015-01 FIXED_LOCAL_PENDING_WINDOWS, DR-DEF-009-01 OPEN.

## DR-15.04 — XLSX
Windows 9d3a242 OWNER_REPORTED: 149/149 reader, 60/60 reporting, 20/20 browser, 9/12 formats; EPUB path regression исправлена в синтетическом Windows retest, OCR 3 FAIL. Новый [ограниченный XLSX-пилот](IMPLEMENTATION_XLSX_V01.md): Linux 161/161 reader, 61/61 reporting, 10/13 formats (3 OCR BLOCKED). Формулы читаются как текст, кэш не подтверждён. Windows XLSX NOT_RUN; независимая квалификация NOT_PERFORMED.

## DR-15.05 — PPTX
Windows bbae5be OWNER_REPORTED: 161/161 reader, 61/61 reporting, 20/20 browser, formats 10/13; XLSX PASS, OCR 3 FAIL. Новый [ограниченный PPTX-пилот](IMPLEMENTATION_PPTX_V01.md): порядок слайдов, текст прямых фигур и абзацев, source locators, без визуального рендеринга/выполнения; Linux 11/14 formats PASS, 3 OCR BLOCKED. Windows PPTX NOT_RUN, qualification NOT_PERFORMED.

## DR-15.06 — ODT
Windows d8e4f91 clean retest OWNER_REPORTED: 174/174 reader, 62/62 reporting, 20/20 browser, formats 11/14; PPTX PASS, OCR 3 FAIL. Новый [ограниченный ODT-пилот](IMPLEMENTATION_ODT_V01.md): ODF 1.2–1.4, paragraphs/headings/explicit whitespace; bounded ZIP/XML, без рендеринга/выполнения. Windows ODT NOT_RUN, qualification NOT_PERFORMED.

## DR-15.07 — ODS
Windows 0eacd1d OWNER_REPORTED clean: 188/188 reader, 63/63 reporting, 20/20 browser, formats 12/15; ODT PASS, OCR 3 FAIL. Новый [ограниченный ODS-пилот](IMPLEMENTATION_ODS_V01.md): ODF 1.2–1.4, sheet/cell coordinates, bounded repeated rows/cells, typed lexical values, formula/cache/display отдельно, no calculation. Windows ODS NOT_RUN, qualification NOT_PERFORMED.

## DR-15.08 — ODP
Windows a8cd8b1 OWNER_REPORTED clean: 204/204 reader, 64/64 reporting, 20/20 browser, formats 13/16; ODS PASS, OCR 3 FAIL. Новый [ограниченный ODP-пилот](IMPLEMENTATION_ODP_V01.md): ODF 1.2–1.4, document-order slide/shape/paragraph locators, simple lists; без рендеринга, notes/complex content отказ. Linux 14/17 formats PASS, 3 OCR BLOCKED; Windows ODP NOT_RUN, qualification NOT_PERFORMED.

## DR-15.08 — подтверждение Windows / DR-09.04
Windows bc9ab9cac1afb25318de1ae3e063f15b50f2b7cc OWNER_REPORTED clean: Python 3.12.10, 218/218 reader, 65/65 reporting, 20/20 browser, 14/17 formats; ODP 1577 bytes/0.430048 s, similarity 1.0, missing lines []; OCR PDF_SCAN/PNG/JPEG FAIL, CER 0.005235602094240838, WER 0.03125, missing reference line 6. Полный архив не проверялся. [DR-09.04](DR_09_04_OCR_GLYPH_EXPERIMENT.md): isolated glyph challenger. Linux 5/18 target correct (S 0/6, 5 2/6, $ 3/6), 13 review, 0 wrong accept из 996 случаев, 978 safe rejection; FAIL. 8/8 новых контрактных тестов PASS. Production OCR unchanged, DR-DEF-009-01 OPEN. Windows/full-regression NOT_RUN; qualification NOT_PERFORMED.

## DR-09.04 — результат Windows
Windows run 20261228T195152Z-e393d28f, SHA 7358f32adbfdc0686d32e262590c6bf50ac4f1d6, clean before/after, Python 3.12.10 / Pillow 13.0.0: 996 строк, 5/18 correct (S 0/6, 5 2/6, $ 3/6), 13 REVIEW, 978 SAFE_REJECTION, 0 WRONG_ACCEPT, 7.998 s; FAIL exit 1. OWNER_REPORT_VERIFIED: точное множество 996 ключей, пересчёт сводки, 4 distinct font hashes и пороги принятых результатов проверены; probe SHA совпал с GitHub после LF→CRLF. Сами снимки/шрифты не получены, независимый повтор NOT_PERFORMED. Полный отчёт не публикуется, только синтетическая сводка и SHA-256 исходного отчёта.
Решение DR-09.04: кандидат отклонён для дальнейшей интеграции; фиксированные пороги не подстраивать по holdout, runtime OCR неизменён, DR-DEF-009-01 OPEN. Следующий предложенный опыт DR-09.05 — сравнение уже имеющегося Windows OCR (ocr.py/ocr.ps1) с Tesseract на новом локальном корпусе полных страниц и контроль критических токенов. До отдельной проверки не исправлять символы автоматически; согласие двух движков само по себе не доказательство точности. Без новых закупок. Полная регрессия нового SHA и независимая квалификация NOT_PERFORMED.

## DR-09.05 — сравнение Tesseract и Windows OCR
[Протокол](DR_09_05_OCR_DUAL_EXPERIMENT.md): новые 12 synthetic input pages, 24 observations, одинаковые PNG bytes для двух engines. Linux: 10/10 новых контрактных тестов PASS (1.152 s), 24/24 BLOCKED в основном опыте (12 OCR_LANGUAGE_MISSING и 12 WINDOWS_OCR_UNAVAILABLE), 12/12 пар с одинаковым input/pixel SHA. Кандидатов нет, CER/WER не измерены для основной матрицы. Дополнительный локальный smoke EN-ORDER CLEAN с Tesseract 5.5.0 eng (вне матрицы) FAIL: CER 0.019417475728155338, WER 0.15, 3/4 critical lines, пробелы в уравнении; не считать результатом production rus+eng. WinRT bridge не исполнялся на Linux. Windows NOT_RUN; production unchanged, DR-DEF-009-01 OPEN.

## DR-09.05 — Windows evidence
Windows run 20261228T203321Z-0f5b47b8 SHA d86f5eb1432c8f95e98cc0306fbacfaeab58d37e, clean before/after, Python 3.12.10 / Pillow 13.0.0, Tesseract v5.4.0.20240606. 24/24 наблюдений измерены; 12 пар input/pixel SHA совпадают внутри отчёта. Tesseract 0/12 exact, 24/45 critical, CER macro 0.03623943356853591, WER macro 0.18333333333333332, 4.210 s; Windows OCR 6/12 exact, 36/45 critical, CER macro 0.018197820270874545, WER macro 0.0587719298245614, 9.882 s; 12/12 different, 0 same_exact, 0 same_wrong; candidates []. FAIL exit 1. OWNER_REPORT_VERIFIED: пересчитаны все score/summary, matrix keys, primary language, probe/bridge SHA match при LF→CRLF. Сами снимки и файлы шрифтов не получены, независимый повтор NOT_PERFORMED. Сводка и SHA исходного отчёта без публикации полного файла.
Решение: ни один кандидат не прошёл критерий DR-09.05; Windows OCR точнее только в измеренном синтетическом корпусе, время включает запуск процессов. Oracle post-hoc: 40/45 critical lines exact хотя бы одним двигателем, 20/45 обоими, 5/45 ни одним; это верхняя граница выбора целой строки по известному эталону, не реализуемый без эталона алгоритм. Не менять production OCR, не исправлять символы подстановками, DR-DEF-009-01 OPEN. Предлагаемый DR-09.06: заблаговременно фиксированный эксперимент двух языковых представлений WinRT (ru-RU/en-US) с новым независимым смешанным корпусом, точное сопоставление строк, явный REVIEW_REQUIRED при конфликте, измерение coverage и ошибочных уверенных результатов; не обещать точность при согласии. Без новых закупок. Полная регрессия нового SHA и независимая квалификация NOT_PERFORMED.

## DR-09.06 — согласование языковых представлений WinRT
[Протокол](DR_09_06_OCR_LANG_EXPERIMENT.md): новые 12 synthetic input pages и 24 language views, 60 reference lines; spatial/exact agreement, disagreement review, zero wrong accept + ≥80% coverage для дальнейшего исследования. Linux: 15/15 новых контрактных тестов PASS (0.866 s); 12 страниц / 24 языковых вызова BLOCKED (WINDOWS_OCR_UNAVAILABLE), coverage/precision/CER/WER null, кандидата нет; WinRT bridge не исполнялся. Полная регрессия нового SHA и Windows NOT_RUN; qualification NOT_PERFORMED. Runtime OCR unchanged, DR-DEF-009-01 OPEN.

## DR-09.06 — Windows evidence
Windows run 20261228T205432Z-0435c934 SHA bff6cb04b66e4ad0a6426c88db321b34a4946bc9, clean before/after, Python 3.12.10 / Pillow 13.0.0. 20/24 measured, 4 BLOCKED WINDOWS_OCR_ROTATION_UNSUPPORTED (LANG-INVOICE CLEAN/JPEG45 both views; actual angle/null not recorded, cause beyond guard undetermined). Per 10 measured pages: ru-RU 0/10 exact, CER macro 0.04168449678288401, WER macro 0.14592636895268474, 8.810 s; en-US 0/10 exact, CER macro 0.3135657333958686, WER macro 0.32278375863902176, 9.446 s. 10 review pages, 2 unavailable; 60 references, 6 accepted, 5 correct, 1 wrong, 55 uncovered references, precision 5/6=83.33%, coverage null because incomplete. LANG-NOTICE JPEG45 line 4: expected 'Fee: $ 56; X = 5 * 8.', both accepted 'Fee: $ * 8.'; loss of critical information. BLOCKED exit 2, candidate false; observed wrong acceptance violates acceptance criterion independently of unavailable rows. OWNER_REPORT_VERIFIED: matrix, recalculated geometry/evaluation/raw scores/summary, measured language, probe/bridge SHA match after LF→CRLF. Raw images/fonts not received, independent reexecution NOT_PERFORMED.
Решение DR-09.06: не интегрировать, не снижать thresholds по holdout, не снимать rotation guard на основании этого отчёта. Серия DR-09.01–06 не доказала exact-text production gate. Следующий предложенный DR-09.07 — ограниченный local OCR review workflow: исходная страница/локаторы + неподтверждённый текст, явная ручная сверка/исправление и решение владельца по отдельному контракту, журнал provenance/source SHA, запрет передачи неподтверждённых данных в knowledge/RAG. Не считать ручную сверку автоматическим OCR PASS; regression и отрицательные тесты до интеграции. Сохранить строгий форматный gate и отдельно продолжить не-OCR форматы. По согласованию возможна дальнейшая оценка независимых моделей, без новых закупок сейчас. DR-DEF-009-01 OPEN. Полная регрессия нового SHA и независимая квалификация NOT_PERFORMED.

## DR-09.07A — ручная сверка PDF OCR
DR-09.07A: изолированный CLI-пилот ручной сверки PDF OCR. 13/13 Linux synthetic contract tests PASS (Python 3.12.16, Pillow 13.0.0, pypdf 6.21.4, pypdfium2 5.13.0; OCR mock, реальные синтетические PDF raster). Исходный OCR и gate неизменны; HUMAN_ATTESTED — декларация оператора, не автоматическая точность, knowledge_handoff BLOCKED. Windows, UI, full regression, real documents NOT_RUN; qualification NOT_PERFORMED; DR-DEF-009-01 OPEN. [Контракт, алгоритм и запуск](DR_09_07_PDF_OCR_REVIEW.md).

## DR-09.07A — Windows / DR-09.07B
Windows OWNER_REPORTED, SHA 0ba8b52a5356a168a75fa95ffc6d631f0974baaf, clean tree True, Python 3.12.10: reader 231/231, reporting 98/98, browser 20/20 PASS, formats 14/17; PDF_TEXT 0.662251 s, exact; PDF_SCAN 2.590705 s FAIL, PNG 1.45186 s FAIL, JPEG 1.475516 s FAIL; similarity 0.994764, missing reference line 6, CER 0.005235602094240838, WER 0.03125. Exit 1. Полный архив не получен; не независимая квалификация.

DR-09.07B — отдельное локальное окно Tkinter: оригинал, редактируемый текст, навигация, масштаб, явное подтверждение каждой страницы и метка оператора. Изменение отзываeт подтверждение, SHA текста подтверждения сверяется в approve. Нет автоматического выпуска, HTTP/KB не изменены; HUMAN_ATTESTED, knowledge_handoff BLOCKED. Linux targeted 24/24 PASS (13 прежних +11 новых, реальный синтетический PDF raster, OCR mock; 1.005 s). Живой GUI NOT_RUN: X display недоступен, пробный Xorg не запустился. Windows GUI, полная регрессия нового SHA, live OCR demo NOT_RUN; qualification NOT_PERFORMED. DR-DEF-009-01 OPEN. [Протокол и инструкция](DR_09_07B_PDF_REVIEW_UI.md).

## DR-07.01 — mixed-page PDF
Windows OWNER_REPORTED, SHA b98fc3e7cd7b78ed852390c007885f33e37898ba, clean tree True, Python 3.12.10: reader 242/242, reporting 98/98, browser 20/20 PASS, formats 14/17 FAIL exit 1. PDF_TEXT exact 47698 B/0.759469 s; PDF_SCAN 38716 B/2.967567 s CER 0.005235602094240838 WER 0.03125; PNG 37097 B/1.779698 s и JPEG 60007 B/1.827462 s CER 0.010471204188481676 WER 0.09375; missing reference line 6 во всех трех, PNG/JPEG similarity 0.992126, PDF_SCAN 0.994764. Размеры всех трех OCR-контейнеров изменились относительно предыдущего run; исходные hashes/пиксели/logs не получены, причинное заключение о регрессии OCR не делаем. GUI demo NOT_REPORTED, независимая квалификация не выполнена.

DR-07.01 / DR-09 — ограниченный mixed-page PDF: отдельные текстовые страницы извлекаются напрямую, отдельные single-image scan страницы OCR, порядок и физические номера сохраняются; same-page text+image, blank, forms и unsupported content отклоняются. Worker fallback только PDF_OCR_REQUIRED после прежних text/scan adapters, другие ошибки не ослабляются. Повторный gate mixed candidate, knowledge_handoff BLOCKED; web UI явно показывает черновик. Manual UI mixed flow NOT_IMPLEMENTED. Linux 53/53 targeted reader (14 PDF +24 review +15 mixed), 2/2 new reporting, node syntax PASS. PDF_MIXED GOLD-001 generation PASS, live worker BLOCKED OCR_LANGUAGE_MISSING/safe rejection; CER/WER не измерены. Реальные документы, Windows нового SHA, full regression, GUI NOT_RUN, qualification NOT_PERFORMED. DR-DEF-009-01 OPEN. [Паспорт](DR_07_01_MIXED_PDF.md).

## DR-07.01 Windows / DR-09.07C
Windows OWNER_REPORTED, SHA b62c2a49c1d079c1b4c9894f9fc8cb437012c2fc, clean tree True, Python 3.12.10: reader 257/257, reporting 100/100, browser 20/20 PASS, formats 14/18 FAIL exit 1. PDF_TEXT exact 47698 B/0.720231 s. PDF_MIXED generated 65887 B, read 3.220737 s, similarity 0.994764, missing reference line 6, CER 0.005235602094240838, WER 0.03125; same metrics PDF_SCAN 38716 B/2.874643 s. PNG/JPEG CER 0.010471204188481676, WER 0.09375, similarity 0.992126, missing line 6. Mixed OCR produced text but did not satisfy strict exact gate. Full raw report, pixel and gate detail not received; GUI demo NOT_REPORTED, qualification NOT_PERFORMED.

DR-09.07C — local mixed PDF review: accept only prior valid MIXED_PDF_OCR_CANDIDATE_ONLY receipt with blocked KB, reclassify physical pages and check digital text SHA, raster all pages under review pixel limits without rerunning OCR. Mixed manifest and approval schema v0.2 with per-page source route; pure scan v0.1 unchanged. Explicit all-page human attestation, edits revoke, source/draft/PNG/manifest/text hashes; no auto release, KB BLOCKED, accuracy NOT_ASSESSED. Desktop labels page route, -PdfMixedReviewDemo generates separate text/scan pages locally. Linux targeted 63/63 PDF reader tests (53 previous +10 new; 5.058 s), real synthetic PDF raster and mock OCR, CLI help/syntax PASS. Windows new SHA, actual GUI, live OCR demo, full regression NOT_RUN. DR-DEF-009-01 OPEN. [Протокол](DR_09_07C_MIXED_PDF_REVIEW.md).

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

## DR-09.09 — реализация ограниченного vision-эксперимента
OWNER_REPORTED 29.12.2026: ollama list содержит ministral-3:8b ID 1922accd5827 6.0 GB и qwen3-vl:8b-instruct-q4_K_M ID 0533d74300e4 6.1 GB. ollama show ministral-3:8b: mistral3, 8.9B, Q4_K_M, vision/completion/tools. Vision capability Qwen3-VL, фактическое локальное выполнение, полный digest, runtime GPU и доступная память пока не подтверждены. Последний GOLD D JPEG: строка 6 «Формула: $ = 12 *4 = 48.» вместо «Формула: S = 12 * 4 = 48.»; подтверждённая замена S на $ и пропуск пробела только для этой строки.

DR-09.09: ограниченный pilot A Tesseract rus+eng PSM6, B Ministral, C Qwen3-VL; три GOLD raster routes PDF_SCAN/PDF_REGION/PNG + две свежие смешанные контрастные PNG с S/5/$ = 5 входов, 15 измерений (до 10 vision). Одинаковый PNG/pixel SHA, digital prefix отдельно. Fixed literal-transcription prompt без эталона и инструментов, options temp0/seed42/num_ctx8192/num_predict512; timeout 150 s per vision call; остановка варианта при blocker. Установленные точные теги и prefix digest владельца, проверка полного SHA до/после, размер 1–8 GB, gguf, vision, no remote markers, loopback-only allowlist, без proxy/redirect/pull. Idle gate, nvidia-smi total≥10240/free≥8192 MiB перед моделью; после промежуточного вызова проверка resident_vram_bytes>0 (не пик). keep_alive 2m, последняя просьба 0, без принудительной остановки чужих моделей. Гарантия отсутствия egress процесса Ollama требует отдельного сетевого контроля; только synthetic inputs, предпочтительно offline. Exact с эквивалентностью одного завершающего LF и CRLF, raw_exact отдельно, CER/WER, fixed/regressed; кандидат только complete 5/5 exact, improvement/no regressions, baseline model hashes; не выпуск. Linux 29/29 reporting subset (16 прежних +13 новых), 86/86 PDF reader subset, CLI help PASS, mock loopback unavailable: 15/15 BLOCKED, пять растровых входов сгенерированы; inference NOT_RUN. Windows actual new SHA, full regression, qualification NOT_RUN. DR-DEF-009-01 OPEN. План: 290 reader +127 reporting +20 browser +6 load +19 formats = 462.

Источники API: https://docs.ollama.com/capabilities/vision ; https://docs.ollama.com/api/chat ; https://docs.ollama.com/api/tags ; https://docs.ollama.com/api-reference/show-model-details ; https://docs.ollama.com/api/ps .

## DR-09.10 — новые страницы и повторяемость Qwen3-VL
Windows OWNER_REPORTED, SHA 749c60db79fee09820d74d287d44e19cd527161a, clean True, Python 3.12.10, Tesseract 5.4.0.20240606. DR-09.09: stage CANDIDATE 6/15, exit 2 REVIEW_REQUIRED, candidates ['C']. A 0/5 exact, macro CER 0.024744396348954405, WER 0.1128234989648033, sum 1.720139 s. B 1/5 exact, macro CER 0.03182785800586848, WER 0.03154761904761905, sum 59.612473 s. C Qwen3-VL 5/5 normalized exact, CER/WER 0 across PDF_SCAN/PDF_REGION/PNG and two contrast pages, sum 83.837094 s; first 68.084543 s, next 4 mean 3.93813775 s (not separated cold load). Raw exact, full model/raster SHA, raw result, resident VRAM and server egress evidence not provided; no independent qualification. Macro metrics and sums calculated from supplied table. Candidate for further validation only.

DR-09.10: один кандидат C, восемь новых фиксированных synthetic страниц, 2 шрифта (Arial/Times New Roman Windows, DejaVu Sans/Serif Linux), 23–30 px, JPEG70, PNG, PDF_SCAN, PDF_REGION, PDF_MIXED. Контроль S/5/$, кириллических/латинских гомоглифов, ведущих нулей, дат, знаков × ÷ −, буквальной строки с инструкцией (не исполняется). A Tesseract, C1/C2 два последовательных чтения одинаковых PNG/пикселей/шрифтов, одинаковые prompt/options/seed, pinned digest, общий loopback/GPU/local resource guard DR-09.09. 24 измерения (до 16 vision), baseline incomplete/hash blocker → не запускать vision. exact, CER/WER, fixed/regressed, normalized/raw agreement, both exact, same_wrong; кандидат только complete 8/8 в обоих повторах, raw same 8/8, улучшение без регрессий, не выпуск. Повторы не независимы статистически. HTML отчёт содержит repeat metrics. -OcrVisionRepeat. Linux 41/41 reporting subset (29 прежних +12 новых), 86/86 PDF reader subset PASS; 8 raster inputs generated; blocked simulation 24/24 (8 OCR_LANGUAGE_MISSING и 16 BASELINE_INCOMPLETE_OR_HASH_UNVERIFIED), no inference. Windows new SHA, actual OCR, full regression, real documents and qualification NOT_RUN. DR-DEF-009-01 OPEN. План: 290 reader +139 reporting +20 browser +6 load +19 formats = 474.

[Протокол](DR_09_10_VISION_HOLDOUT_REPEAT.md).

## Следующий этап: гибридный читатель PDF

[ALINA-ADR-READER-HYBRID-001 — сравнительное исследование, архитектурная схема и план DR-09.11–20](ALINA_ADR_READER_HYBRID_001.md). DR-09.10 Windows OWNER_REPORTED FAIL 8/24, Qwen3-VL 4/8 exact в каждом повторе, 4/8 одинаковых ошибок; KB BLOCKED. PROPOSED / NOT_QUALIFIED; новых компонентов не установлено.

## DR-09.11 — диагностика завершена (29.12.2026)
Получены REPORT.json, REPORT.html и SHA256SUMS отдельно; 2/2 SHA совпали, ZIP CRC NOT_CHECKED. Исходник FIXTURES получен по SHA cc70597165e606794eb0c83a98b148a701b86f53, 24/24 эталонная SHA/CER/WER/exact сверены, 24 raw exact flags, 32/32 группы согласованности input/PNG/pixel/font hashes, 16/16 digest VLM, 8/8 raw repeat. Qwen ошибки C→С, −→-, l→I, С→C (Unicode, не числовые ошибки); 4/8 same wrong. Точный механизм не доказан, визуальная неразличимость — гипотеза для отдельной проверки. См. [DR-09.11 — диагностика](DR_09_11_OCR_UNICODE_DIAGNOSTICS.md). Заменяет прежний статус WAIT_REPORT_JSON: DIAGNOSTIC_COMPLETE, DR-09.12 PROPOSED. Строгий exact не снижен, KB BLOCKED, DR-DEF-009-01 OPEN. Новые установки 0, code/Windows/регрессия/qualification NOT_RUN.
