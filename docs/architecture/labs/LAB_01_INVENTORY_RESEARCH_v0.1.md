# ALINA LAB-01 — Инвентаризация и научно-практический план v0.1
Дата: 01.01.2027 MSK. Статус: **RESEARCH BASELINE / L01-R01 PARTIAL / NOT_QUALIFIED**.
ТЗ: [LAB_01_TZ.md](LAB_01_TZ.md), общий контракт [ALINA-LAB-SPLIT-001](../album/document-reader/ALINA_LAB_SPLIT_001.md). Ветка feature/alina-lab-01-reader-classical, общий предок с LAB-02 c8fbec37af7777147728385391e2cb3fa61cfd22 (GitHub compare на момент инвентаризации). Не переносить изменения LAB-02 автоматически.

## 1. Объект исследования и границы
Буквальное распознавание текста, структуры, формул и таблиц без универсальной LLM/VLM. Специализированные модели OCR/MER/layout допустимы только при явном контракте архитектуры, веса и зависимости фиксированы. Native extraction приоритетен при корректном слое. LLM benchmark остается LAB-02; его исторические результаты доступны для сравнения по замороженному общему корпусу. Семантический анализ принадлежит LAB-03/04. Не заменяем reader, не меняем production, не допускаем KB.
Источники исторических наблюдений: [дневник](../album/document-reader/09_DIARY.md), [QA-реестр](../album/document-reader/QA_AUTOMATION.md), [ADR](../album/document-reader/ALINA_ADR_READER_HYBRID_001.md). Эти документы прочитаны в ветке LAB-01; ряд исходных файлов проверен по blob SHA. Исторический independent recomputation означает сверку прежнего отчета, не новый независимый запуск или повторную проверку архива 01.01.2027.

## 2. Карта наследования
| Требование / опыт | Исторические результаты и ограничения | Решение |
|---|---|---|
| R02, DR-07/07.01/07.02, pypdf 6.21.4 / PDFium 5.13.0 | Native PDF и смешанные страницы уже представлены; нельзя считать скрытый или битый слой достоверным | REUSE базовые адаптеры и отрицательные тесты; ADD проверку текстового слоя |
| R03, DR-09.01–06, Tesseract 5.4.0 Windows / FAST, BEST, PSM, WinRT | 0/24 DR-09.01, 5/24 model AB; DR-09.05 Tesseract 0/12 exact vs WinRT 6/12, 12/12 разногласий; DR-09.06 wrong accept 1/6 принятых | REUSE baseline; REJECT автопринятие по совпадению/языку; не повторять настройки без гипотезы |
| R03/R06, DR-09.08 | 2×2 словари Tesseract: 52/52 FAIL, 0/13 exact для каждой конфигурации, одинаковые опубликованные CER/WER | REJECT повтор без новых данных/гипотезы |
| R03, DR-09.12A/B | RapidOCR 3.10.1 + ONNX Runtime 1.32.0, отдельная Windows venv; исторические Medium 62.8 MB/Small 12.5 MB (веса recognition only), CPU session load PASS по отчету | REUSE отдельную OCR-LAB среду после проверки версии, SHA и лицензии; не переустанавливать автоматически |
| R03, DR-09.12C/D | 32/32 измерений; Medium 8/16 exact, CER .105783; Small 8/16, CER .093630; sum inference 4.091746/0.610113 s. Диагностика: словарь 850 entries содержит символы эталона; ÷→+; altered digits/homoglyphs | REUSE Small/Medium как исторический сторонний PP-OCRv6 baseline; REPAIR маршрут, не декодировать догадкой |
| R06, DR-09.12E | 48/48; A/B1/B2 по 8/16 exact; B2 CER .081477 vs .093630, но без полного исправления строк; в 6 MATH reads ÷/− нет в сообщенных top-2 frames | REUSE B2 только как диагностическую конфигурацию; REJECT top-2 как решение этого дефекта |
| R03, DR-09.12F | на тех же 16 crops: Tesseract rus+eng 7/16, eng+rus 5/16; объединение с Small по oracle 8/16; не дает алгоритм выбора | REUSE aligned crops и парное сравнение |
| R02, DR-09.13A | Scan 2 страницы: 2/2 count/order, Small 8/16, Tesseract 7/16; SHA/geometry/crops проверялись исторически | REUSE single-column baseline; ADD многостолбцовые и поврежденные страницы |
| R02, DR-09.13B | Mixed PDF: native 2/2 exact, overlap blocked, Small и Tesseract по 4/8 raster exact | REUSE region routing; ADD overlap/complex geometry и broken text layer |
| R07, DR-09.07A–D | Ручная сверка PDF/region/mixed; синтетические контрактные проверки, OCR mock; живой GUI и независимая квалификация не доказаны | REUSE UX/аттестацию после проверки; NEEDS_REVIEW для критических полей |
| R05/R07, DR-09.15A | Windows ruled 4×4: 16/16 геометрия, 12/16 OCR; native 3/3 exact. Twin Latin AB-007 и Cyrillic АВ-007 дают одинаковые пиксели; broken rule blocked | REUSE классическую геометрию, обязательный abstain; ADD borderless/spans/header/multipage |
| R05, DR-09.15B1/B2 | Docling 2.159.2, 110 wheel, 359194788 bytes, PLAN_READY_REVIEW_REQUIRED; B2 скрипт готов, Windows install/inference NOT_RUN | REUSE план; B2 только с согласованием загрузки, без универсальной VLM. TableFormer не испытан |
| R04 | Исторические OCR ошибки математических символов; специализированный MER эксперимент не выполнен | NEW UniMERNet / PP-FormulaNet / pix2tex |
| R08 | Исторические отчеты ZIP/JSON/HTML, SHA256, QA gates; DocumentReadResult JSONL остается проектом | REUSE harness; NEW schema/contract tests и адаптеры |
| LAB-02 DR-09.09–11, 14A, 17A/B | LLM/VLM результаты, в т.ч. 4/8 same wrong Qwen повтор; не являются измерениями LAB-01 | EXCLUDE из исполняемого контура LAB-01, не удалять историю |
Открыт DR-DEF-009-01. Ошибки визуальной неоднозначности не устраняются машинно по одному изображению, если наблюдаемые пиксели идентичны; доказательство ограничено испытанными glyph/font fixtures. Не выдавать уверенность, concordance или корректную арифметику за доказательство исходного символа.

## 3. Проверенные пути и сведения о происхождении
GitHub file fetch подтвердил наличие следующих файлов в ветке LAB-01. SHA ниже — blob SHA, не commit и не SHA256.
| Файл (от корня) | Blob SHA | Исторический commit из дневника (если указан) |
|---|---|---|
| SETUP_OCR_LAB.ps1 | f8e7525345d1f6fe776d4e40b60ae449b7d20774 | — |
| SETUP_OCR_MODELS.py | 0ce6e84fe4c230bd40fb115e442358e3ef36d4ae | 47cf66f371e0fb700d1741cacab3b0d3fc31a92d |
| RUN_OCR_LINE_PILOT.py | 589862abbf81faf2c4318fefa7ae6897b094cd83 | 6c507f5c353ab8068efebd820b41ae8009389c37 |
| RUN_OCR_PREPROCESS_AB.py | ffaf209798d68bbbf2aabb916fb0c45c3c93ce3f | — |
| RUN_OCR_CROSS_ENGINE.py | 27d28167b813e4f3720c795cfc5cf500b62e3fb3 | 378f01808773e0c0c7dbe25aa2c77d301c54b5dc (resolver) |
| RUN_OCR_PAGE_LAYOUT_PILOT.py | 8ceeb17945c448457d814042a6e9e5b393965f6a | c21b630893182c7c24af55bdf257f09b976fc5e5 |
| RUN_OCR_MIXED_REGION_PILOT.py | 06db56743e36d87814e984b8cf48b99ac585a4a0 | 12d4b2f53eea4958d5783b68e9a1d01aede3a46f |
| RUN_OCR_TABLE_GRID_PILOT.py | a9e2fe3c5ee78c689837efda9590477741e902f7 | 8d78622856de6430e0b29bbdb9e749b99fbd285b |
| PLAN_DOCLING_LAB.py | d40661dad9e3b4aa1f6cf9c5b764f1b032ce6050 | 508f3fb5078259cfcac8a0eed2487bfbae20489a |
| INSTALL_DOCLING_LAB.py | 6e04a765c443c8ddac903f17ec480479aefc5aa2 | 0abfdb82dad47282ec0ce2100b137434906bb93c |
| docs/architecture/album/document-reader/DR_09_15B_DOCLING_PILOT.md | 397bab68079bdd770b7f80fe5d83949d3798003a | 2153954fc75b4ebb1fb4d98bd84cb11b852eb5f9 |
Архивы в Library найдены по именам: REPORT_BUNDLE(20261230-142753).zip (scan), REPORT_BUNDLE(20261230-183217).zip (mixed), REPORT_BUNDLE(20261230-202549).zip (table), REPORT_BUNDLE(20261231-120212).zip (Docling resolver). Связь со сценариями подтверждается дневником. Сами архивы в этом шаге не распакованы. Для закрытия R01: повторно проверить манифесты и привязки SHA, локальный preflight, полный перечень reader адаптеров, тестов, зависимостей/лицензий, defect register и реальное состояние Windows. Сверка всего дерева и исходников NOT_PERFORMED.

## 4. Исследовательский реестр кандидатов
| Блок | Кандидат и основание | Предварительная задача |
|---|---|---|
| OCR Cyrillic/RU+EN | [PP-OCRv5 Cyrillic](https://github.com/PaddlePaddle/PaddleOCR/blob/main/docs/version3.x/pipeline_usage/OCR.en.md), [RapidOCR](https://github.com/RapidAI/RapidOCR) | Официальная текущая матрица PP-OCRv5 включает ru; PP-OCRv6 не включает ru, поэтому локальный сторонний PP-OCRv6 Cyrillic считать отдельной моделью, не official support. Проверить точную ревизию/словарь, веса, лицензии и ONNX совместимость |
| OCR иной архитектуры | [EasyOCR](https://github.com/JaidedAI/EasyOCR), PyTorch/CRAFT/CRNN | Проверить ru/en и другие языки, измерить CPU; отдельная venv |
| OCR baseline | [Tesseract](https://tesseract-ocr.github.io/tessdoc/ImproveQuality.html) | Сохранять текущую русско-английскую конфигурацию; отдельная сегментация таблиц, PSM фиксировать |
| MER | [UniMERNet](https://github.com/opendatalab/UniMERNet), [PP-FormulaNet](https://www.paddleocr.ai/latest/en/version3.x/pipeline_usage/formula_recognition.html), [pix2tex](https://github.com/lukas-blecher/LaTeX-OCR) | Формулы отдельно от буквального OCR; S/÷/−, дроби, степени, индексы, интегралы, матрицы, греческие знаки, inline/formula crop |
| Layout и таблицы | [Docling/TableFormer](https://docling-project.github.io/docling/usage/advanced_options/), [Microsoft TATR](https://github.com/microsoft/table-transformer), [PP-StructureV3](https://www.paddleocr.ai/v3.0.2/en/version3.x/algorithm/PP-StructureV3/PP-StructureV3.html) | Геометрия, merged cells, spans, reading order; отдельно OCR текста; только специализированные модули без универсальной VLM |
| Corpus/metrics | [OmniDocBench](https://github.com/opendatalab/OmniDocBench/), [UniMERNet paper](https://arxiv.org/abs/2404.15254), [DocLayNet](https://arxiv.org/abs/2206.01062) | Отобрать небольшие разрешенные лицензиями независимые фрагменты; собственные RU/EN эталоны на НПА, ИБ, науке/технике; версии и splits зафиксировать |
Открытая документация проверена 01.01.2027 для перечисленных официальных проектов, публичный рейтинг не заменяет локальное измерение. Перед любой загрузкой проверить отдельно версии, источники, licenses, model architecture, hashes и ресурсный план. Не присваивать статус PASS до опыта.

## 5. Следующий спринт, проект R03
1. R01 closure: read-only локальная инвентаризация существующих venv, моделей, словарей и архивов; без install/pull. Зафиксировать SHA/lock, SBOM, отсутствие вызовов LLM, состояние DEF. Согласовать пороги и класс ИБ у архитектора.
2. R03: A=Tesseract FAST rus+eng (baseline), B=исторический PP-OCRv6 Small (baseline), C=официальный PP-OCRv5 Cyrillic (кандидат), D=EasyOCR (кандидат после resource/license review). Те же 8 crops, 16 прежних строк и новый замороженный независимый корпус; единые PNG SHA, text reference, строго raw exact/CER/WER; сравнить fixed/regressed и critical values. Не переиспользовать диагностический набор как holdout.
3. R06: одна переменная на опыт — DPI/blur/JPEG/rotation/preprocess, не менять одновременно модель и preprocessing; одна нормативная русская строка и один смешанный технический пример не достаточны для квалификации.
4. R04: MER pilot на отдельных эталонных crops; сравнить точное LaTeX после явно определенной канонизации, CDM/render и operator/symbol exact. Семантическая эквивалентность отдельно, не доказательство буквального совпадения.
5. R05: geometry baseline vs Docling TableFormer FAST/ACCURATE и альтернативы; cell exact, spans, TEDS/GriTS, missing cells, coordinates/order; метрики структуры и значений отдельно.
6. R07/08: abstain на визуальной коллизии, конфликте OCR/native, неверном confidence; operator сохраняет оригинал, координаты, варианты и решение. Export candidate JSONL (схема еще не утверждена), regression, негативные тесты, POLYGON independent qualification.

## 6. Измерение и экономический режим
CER=(S+D+I)/N символов; WER аналогично; raw exact и critical field exact, geometry/order, formula CDM, table GriTS/TEDS, false acceptance среди принятых, review rate, coverage. При N=0 — N/A, не PASS. Отдельно cold/warm, end-to-end p50/p95, RAM/VRAM peak, CPU и wall, операторское время, Wh только при фактическом измерении, стоимость принятой страницы = (compute+review+maintenance+equipment)/Naccepted. Предлагаемый критический gate: точный результат или abstain/review, 0 silent wrong accepted на приемочных critical negatives; численные пороги и размер holdout требуют утверждения архитектора. До этого только R&D.
Имеющийся Windows i5-10400F/RAM32GB/RTX3060 12GB; CPU first, последовательно; новые покупки 0 ₽ план, actual cost/time/energy NOT_MEASURED. Изоляция, read-only оригинал, лимиты входа, макросы/JS не исполнять, offline при inference, no cloud, consent на загрузку. Отдельное окружение, версии/хеши, SBOM, audit trail. Human attestation не автоматическая точность. KB BLOCKED, DR-DEF-009-01 OPEN. 
## 7. Итог ревизии
Документационная инвентаризация исторического evidence и проверка наличия 11 файлов разработки/протокола в GitHub; внешние источники и порядок исследований добавлены. R01 PARTIAL: исходные ZIP и локальный Windows в текущем шаге не проверены, новое исполнение/регрессия/инференс NOT_RUN, квалификация NOT_PERFORMED. Новых моделей/зависимостей не установлено. Новая ревизия не меняет ТЗ, текущий ADR, RTM, production и другие LAB. Следующий шаг — read-only preflight и согласование эксперимента L01-R03.
