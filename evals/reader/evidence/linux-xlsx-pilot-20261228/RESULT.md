# DR-15.04 — локальные синтетические испытания XLSX 28.12.2026

База 9d3a242652d02a9c4956ef2a58b04633d1e7be90, временное Linux-дерево; Python 3.12.16; изменённые файлы проверяются по Git blob SHA перед публикацией. Не Windows evidence.

| Проверка | Результат |
|---|---|
| python -m unittest discover -s tests/reader -q | PASS 161/161, 21.600 s (12 новых XLSX) |
| python -m unittest discover -s tests/reporting -q | PASS 61/61, 17.904 s |
| run_suite + classify_formats | BLOCKED 10/13 PASS; PDF_SCAN/PNG/JPEG BLOCKED OCR_LANGUAGE_MISSING |
| XLSX GOLD-001 | PASS, 2772 bytes; exact_text=true, xlsx_unit_gate=true; 7/7 ячеек |
| UI JS node --check | PASS |
| Дополнительный локальный smoke | установленный openpyxl 3.1.5 создал двухъячеечный XLSX (строка и формула без вычисления): 2 units, cache=null; не runtime dependency |
| Browser / load / Windows новой ревизии | NOT_RUN |

Негативные проверки: ZIP traversal/backslash/symlink, DTD/XML, external rel, дубликат/расхождение координат, shared string index, hidden sheet, macros, unsupported style/shared formula, лимит, подмена повторного результата/locator, отказ без токена на HTTP export. Отдельно проверены несколько листов, исходное число, булево, shared string, формула с заведомо неверным сохранённым значением 999 и без значения. В родительском классификаторе подмена exact_text или unit gate → ERROR.

Первый вспомогательный вывод финальной матрицы завершился AttributeError при печати comparison=null на OCR; исправлена команда вывода (не код проекта), повторный запуск run_suite + classify_formats подтвердил BLOCKED 10/13. OCR код не изменён. DR-DEF-009-01 OPEN. Реальные документы, производственная нагрузка и независимая квалификация NOT_PERFORMED.
