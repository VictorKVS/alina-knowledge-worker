# DR-15.04 — XLSX: ограниченный лексический адаптер
ID DEV-DR-15.04; требование DR-FR-15; ADR-DR-15 / уточнение DR-ADR-DEV-15D (решение пилота). Статус LOCAL_PASS_PENDING_WINDOWS / NOT_QUALIFIED.

## Назначение, вход и выход
Оригинальный .xlsx (ZIP/SpreadsheetML Transitional, UTF-8 XML) -> последовательность листов workbook.xml через внутренние relationships -> строки/ячейки в порядке координат -> lexical blocks + source SHA, unit_id, sheet_index, sheet_name, member, A1 cell, cell_type, offsets. Inline/plain shared strings, raw numeric lexeme (без преобразования в float), boolean 0/1, literal formula with '=' и отдельно cached_value (не подтверждённое вычисление; null при отсутствии числового cache). Пустые листы фиксируются, пустые ячейки без значения не считаются units; вся книга без units отклоняется. Нет утверждения о визуальном представлении: стили не интерпретируются. Одинаковая процедура прочтения дважды не является независимым oracle.

## Граница и ИБ
Только стандартная библиотека Python; без Excel/LibreOffice, сети, LLM и исполнения формул. ZIP не распаковывается на диск; проверка исходных имён до OS normalization, duplicate case, symlink, encryption, 128 members / 32 MiB expansion / 4 MiB XML member, 100000 nodes / depth 64 per XML, 64 sheets / 10000 cells, общий лимит символов, worker timeout; DTD/ENTITY/processing instructions запрещены. Только перечисленные package parts: workbook, worksheets, sharedStrings и известные inert metadata/styles/theme. Неизвестные/внешние relationships, макросы/объекты, charts, drawings, merged cells, rich/shared/array formulas (обычные literal formulas поддержаны), nonzero cell styles, protected workbook, hidden sheets, rows with unsupported attrs, complex defined names, неподдерживаемые типы, форматы и структуры -> REVIEW_REQUIRED; no partial READY. Даты как отображаемые значения, форматирование, пересчёт, защита паролями, строгий OOXML Strict, XLS/XLSM/ODS не поддержаны. Строковые OOXML escapes _xHHHH_ отклоняются. Worker не является OS sandbox; лимиты пилота, не промышленная гарантия.

## Алгоритм и критерий
Проверка package topology и content types, разрешение внутренних targets, shared strings index, проверка координат и порядка, построение blocks и units; повторное извлечение и SHA + structural gate, unit_coverage=1, byte_coverage=null, formula_evaluation=NOT_PERFORMED; exact GOLD-001 со всеми 7 строками/7 cell addresses. HTTP preview/export использует существующие токены и JSON; UI textContent, формулы не запускаются. Подмена oracle gate -> ERROR. Preflight XLSX AVAILABLE означает лишь наличие Python.

## Основания и альтернативы
- Microsoft Learn, Structure of a SpreadsheetML document: https://learn.microsoft.com/en-us/office/open-xml/spreadsheet/structure-of-a-spreadsheetml-document
- Microsoft Learn, Working with sheets: https://learn.microsoft.com/en-us/office/open-xml/spreadsheet/working-with-sheets
- Microsoft Learn, Working with formulas: https://learn.microsoft.com/en-us/office/open-xml/spreadsheet/working-with-formulas (f отдельно от кэшированного v).
- Альтернативы openpyxl (широкая модель, зависимость; локально использован только уже установленный экземпляр для smoke), LibreOffice (конверсия и риск изменения/пересчёта), Microsoft Excel (внешний процесс/программная зависимость). Выбран ограниченный stdlib lexical adapter: 0 ₽ новых закупок, без пользовательских материалов. Не заявляется полное соответствие ISO/IEC 29500.

## Испытания и ограничения
[Локальные результаты](../../../../evals/reader/evidence/linux-xlsx-pilot-20261228/RESULT.md). Linux 161/161 reader, 61/61 reporting, 10/13 formats PASS, OCR 3 BLOCKED, Windows/browser/load XLSX NOT_RUN, независимая квалификация NOT_PERFORMED. Следующий шаг Windows -Formats.
