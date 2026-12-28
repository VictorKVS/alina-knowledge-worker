# DR-09.07A — локальная ручная сверка OCR PDF

29.12.2026 | DR-ADR-DEV-09G (ограниченный пилот) | DR-FR-09, DR-T09A/B | DEV-DR-09.07A | DR-DEF-009-01 OPEN | qualification NOT_PERFORMED

## Обоснование и решение
DR-09.06 выявил ошибочное согласие двух OCR-представлений с потерей критических символов. Источник: [DR-09.06](DR_09_06_OCR_LANG_EXPERIMENT.md), [паспорт DR-09](passports/DR-09.md), код `ocr.py`, `service.py`. Автоматическую подстановку и ослабление gate отвергаем. Вместо немедленного изменения HTTP и runtime OCR выбираем обособленный CLI: дешевле для проверки контракта, не меняет существующие consumers. UI и единый enforceable knowledge gate — DR-09.07B, пока NOT_IMPLEMENTED. 

## Контракт и алгоритм
1. Вход: локальная папка завершённого Reader job (original.bin, representation.json, receipt.json, run.json). Только PDF OCR_CANDIDATE_ONLY; исходный SHA и digest представления, receipt и структура OCR сверяются. Повтор OCR не выполняется.
2. Рендер исходных страниц существующим ограниченным raster_pages; проверить размер и число страниц. В отдельную новую папку создать PNG, исходный draft, editable review и manifest с хешами/номерами страниц. Исходные координаты строк сохраняются в представлении Reader. Статус REVIEW_REQUIRED.
3. Оператор просматривает **всю страницу**, не только распознанные строки, добавляет пропуски и исправляет ошибки в review-файле. Изменение draft запрещено.
4. Для подтверждения повторно сверить source, receipt, manifest, PNG и draft с вновь полученным материалом; проверить UTF-8 (допускается BOM), лимиты, контрольные символы, непустой текст и явный список ВСЕХ страниц в порядке. Сформировать отдельный approval.json с текстом, исходным/новым SHA, операторской меткой, временем и декларацией визуальной сверки. Публикация через временный файл и hard link без перезаписи; файловая система без поддержки hard links -> отказ.
5. HUMAN_ATTESTED означает только декларацию локального оператора. recognition_accuracy=NOT_ASSESSED, knowledge_handoff=BLOCKED. Не менять READY OCR-черновика; не выдавать его за выпуск в KB. Повторная новая сверка — новая папка. Исторический результат не изменяется.

## Локальный запуск (без загрузки в облако)
Из корня репозитория в том же Python-окружении Reader. Указать фактическую папку успешного OCR job, а не каталог QA REPORT. Результаты держать в игнорируемом data. Пример PowerShell (путь RUN заменить на фактический):
```powershell
$job = ".\data\...\RUN-..."
$out = ".\data\pdf-review-" + [guid]::NewGuid().ToString("N")
python -B -m src.alina_reader.pdf_ocr_review prepare --job $job --out $out
if ($LASTEXITCODE -eq 0) { explorer.exe (Resolve-Path $out).Path }
```
Открыть page-001.png и page-001-review.txt рядом, сверить весь лист, сохранить UTF-8; повторить для каждой страницы. Для двух страниц, только после реальной визуальной сверки:
```powershell
python -B -m src.alina_reader.pdf_ocr_review approve --job $job --out $out --confirm-pages 1 2 --operator "owner"
```
Для одностраничного PDF указать 1, для N — все номера. Не подтверждать непросмотренное. В выводе только статус/число страниц/KB; approval.json содержит частный текст и не предназначен для отправки.

## Испытания и ограничения
DR-09.07A: изолированный CLI-пилот ручной сверки PDF OCR. 13/13 Linux synthetic contract tests PASS (Python 3.12.16, Pillow 13.0.0, pypdf 6.21.4, pypdfium2 5.13.0; OCR mock, реальные синтетические PDF raster). Исходный OCR и gate неизменны; HUMAN_ATTESTED — декларация оператора, не автоматическая точность, knowledge_handoff BLOCKED. Windows, UI, full regression, real documents NOT_RUN; qualification NOT_PERFORMED; DR-DEF-009-01 OPEN.
Команда: `python -B -m unittest discover -s tests/reader -p test_pdf_ocr_review.py -v`. Моделируется ошибка S/5 и пропущенная строка; проверяются два листа, полнота подтверждения, оператор, подмена источника/представления/манифеста/PNG/draft, отсутствие перезаписи, реальная квитанция ReaderService с mock OCR.
Модель доверия — единственный доверенный локальный оператор, локальная папка вне HTTP, не защищает от субъекта с возможностью подменить все файлы. Метка оператора не является удостоверенной подписью. Не заявляется защита от гонок изменения файлов злонамеренным локальным процессом, sandbox или power-loss durability. CLI рендер не имеет отдельного wall-time supervisor; использовать только на ограниченных доверенных синтетических входах. UI сверки, отзыв/ACL, production gate и независимая квалификация не реализованы. При неуспешном OCR (нет кандидата) пилот не открывается. PDF без OCR, смешанные PDF, сложные страницы, большие PDF не входят в этот этап. Runtime OCR и существующий exact format gate не менялись. Стоимость новых зависимостей 0 ₽.
