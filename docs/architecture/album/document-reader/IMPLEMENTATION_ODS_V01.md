# DR-15.07 — ODS: ограниченный лексический адаптер
ID DEV-DR-15.07; требование DR-FR-15; ADR-DR-15 / уточнение DR-ADR-DEV-15G. Статус LOCAL_PASS_PENDING_WINDOWS / NOT_QUALIFIED.

## Назначение, вход и выход
Оригинальный .ods (OpenDocument Spreadsheet ZIP, bounded ODF 1.2–1.4) -> mimetype/manifest -> content.xml/office:spreadsheet -> листы table:table, строки, ячейки в документном порядке. Координаты A1, row/column, sheet_index/name, member, source SHA; repeated rows/columns восстанавливаются в пределах лимитов, пустые диапазоны учитываются арифметически, не материализуются. Формула of:=... сохраняется буквально; cached_value отделено, не подтверждено и не вычисляется. Текст, float, percentage, currency (raw value + currency code), boolean; display_text сохраняется отдельно для отличающегося отображения, а для формулы — при наличии; ODF whitespace по правилам text:p/span/s/tab/line-break. Пустые книги отказ, пустые листы отражены в summary. Без семантической интерпретации стилей и визуального представления.

## Граница и ИБ
Python stdlib; без запуска Office/LibreOffice в runtime, конвертации, LLM, сети, пересчёта и исполнения формул. ZIP не распаковывается на диск; контроль raw ZIP names до OS normalization, duplicate case, symlink, encryption, max 128 entries/32 MiB expansion/4 MiB member, 100000 nodes/depth 64 per XML, 64 sheets/10000 nonempty cells, coordinates max 1048576 rows/16384 cols, max_chars для текста и метаданных, 32767 chars per value; existing worker timeout. MIME first/stored/uncompressed/no extra, manifest exact paths/types, UTF-8 XML, no DTD/ENTITY/processing instructions. Известные inert metadata/styles/settings/RDF/thumbnail/empty Configurations2; пустой формы Office с false attributes и простая iteration metadata не исполняются; default Calc print header/footer fields допускаются как inert print templates (не входят в cell coverage). Неизвестные/зашифрованные части, активные формы/скрипты, charts, изображения, заметки, row/column groups, hidden/merged cells, сложные функции как активное содержимое и external parts/links, date/time typed values, complex named expressions и repeated formula cells -> REVIEW_REQUIRED; буквальный текст формул не интерпретируется даже при внешних ссылках внутри формулы. Нет частичного READY. ODP, flat XML, защищённые и legacy XLS не поддержаны. Не полная ODF schema validation; worker не OS sandbox.

## Критерий
Checksum + repeat extraction + unit/locator structural verification; unit_coverage=1, byte_coverage=null, formula_evaluation=NOT_PERFORMED, semantic_quality=NOT_ASSESSED. GOLD-001: исходный ODS, exact_text=true, 1 sheet / 7 cell A1:A7, source SHA. Parent classifier требует ods_unit_gate и exact_text. HTTP preview/export существующим token/JSON; UI textContent. Повторный запуск того же адаптера не независимый oracle. ODS AVAILABLE в preflight только проверяет зависимость Python.

## Основания и альтернативы
- OASIS OpenDocument 1.4 Part 3 §9.1.3–6 (table rows/cells/columns), §19.679–681 (repetition), §6.1 (whitespace): https://docs.oasis-open.org/office/OpenDocument/v1.4/OpenDocument-v1.4-part3-schema.pdf
- OASIS OpenDocument 1.4 Part 2 §3.2–3.3: https://docs.oasis-open.org/office/OpenDocument/v1.4/OpenDocument-v1.4-part2-packages.pdf
- Альтернативы odfpy (более широкая объектная модель/зависимость), LibreOffice (офисный процесс с пересчётом/конверсией), pandas (потеря исходных локаторов/формул в табличном представлении). Выбран ограниченный stdlib reader. Уже установленные LibreOffice/openpyxl использованы только для генерации независимых синтетических smoke. 0 ₽ новых закупок.

## Испытания и ограничения
[Evidence](../../../../evals/reader/evidence/linux-ods-pilot-20261228/RESULT.md). Windows/browser/load новой ревизии NOT_RUN; независимая квалификация NOT_PERFORMED.
