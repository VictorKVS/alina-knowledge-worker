# DR-15.06 — локальные синтетические испытания ODT 28.12.2026

База d8e4f915e0d28892bf7f1585388c5dba8c4e74d9, временное Linux-дерево; Python 3.12.16; исходные и изменённые Git blob SHA проверены. Не Windows evidence.

| Проверка | Результат |
|---|---|
| python -m unittest discover -s tests/reader -q | PASS 188/188, 17.485 s (14 новых ODT) |
| python -m unittest discover -s tests/reporting -q | PASS 63/63, 13.998 s |
| run_suite + classify_formats | BLOCKED 12/15 PASS; PDF_SCAN/PNG/JPEG BLOCKED OCR_LANGUAGE_MISSING |
| ODT GOLD-001 | PASS, 1365 bytes; exact_text=true, odt_unit_gate=true; 7 paragraphs |
| UI JS node --check | PASS |
| Дополнительный локальный smoke | существующий LibreOfficeDev 26.8.0.0.alpha0: generated synthetic ODT 1.4 from TXT, 2 paragraphs, ReaderService READY, exact text Пример ODT / S = 12 * 4; не runtime dependency |
| Browser / load / Windows новой ревизии | NOT_RUN |

Проверены: heading levels, span, ordinary/explicit whitespace, paragraph/blank, mimetype first/uncompressed, manifest mismatch/duplicate/encryption, ZIP traversal/backslash/symlink, DTD/XML, неподдерживаемые структуры и пакеты, script/metadata, limits, repeat/locator tamper, token-authenticated HTTP preview/export, parent gate и exact_text. Первый LibreOffice smoke отклонён из-за пустого Configurations2/ и версии 1.4; после изменения разрешён только известный пустой каталог, добавлен regression test и сверены OASIS 1.4 источники. Повторный smoke PASS. OCR не менялся; DR-DEF-009-01 OPEN. Реальные документы, визуальный порядок, производственная нагрузка и независимая квалификация не проверялись.
