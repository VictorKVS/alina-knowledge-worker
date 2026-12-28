# DR-15.07 — локальные синтетические испытания ODS 28.12.2026

База 0eacd1dfc936ece0bcb7ec33a755ca69de4e934b, временное Linux-дерево; Python 3.12.16; исходные и изменённые Git blob SHA проверены. Не Windows evidence.

| Проверка | Результат |
|---|---|
| python -m unittest discover -s tests/reader -q | PASS 204/204, 20.363 s (16 новых ODS) |
| python -m unittest discover -s tests/reporting -q | PASS 64/64, 17.466 s |
| run_suite + classify_formats | BLOCKED 13/16 PASS; PDF_SCAN/PNG/JPEG BLOCKED OCR_LANGUAGE_MISSING |
| ODS GOLD-001 | PASS, 2197 bytes; exact_text=true, ods_unit_gate=true; 1 sheet, 7 cells |
| UI JS node --check | PASS |
| Дополнительный локальный smoke | существующий LibreOfficeDev 26.8.0.0.alpha0: synthetic CSV -> ODS 1.4, 4 cells exact; generated XLSX -> ODS, 3 cells: A1 raw 2, B1 literal of:=[.A1]+3 / cached 5, A2 literal of:=TRUE() / cached true; ReaderService READY, не runtime dependency |
| Browser / load / Windows новой ревизии | NOT_RUN |

Проверены: multiple sheets; repeated nonempty cells/rows, whole-sheet empty area arithmetic; formula/cache/display/type, whitespace; repeated formula отказ, limits, hidden, invalid types, merged/unsupported structures, mimetype/manifest/encryption/ZIP paths/symlink/DTD, empty configuration print metadata, inert iteration/empty forms (active refused), repeat/locator tamper, token-authenticated HTTP preview/export, parent gate и exact_text. Первые независимые smoke отклонены на Calc default print styles и inert iteration/empty forms; разрешён только ограниченный inert профиль, regression tests добавлены, повторный smoke PASS. LibreOffice пересчитал безопасные синтетические формулы при генерации файла; Reader не запускал Office и не пересчитывал формулы. OCR не менялся, DR-DEF-009-01 OPEN. Реальные документы, визуальный порядок, производственная нагрузка и независимая квалификация не проверялись.
