# DR-15.05 — локальные синтетические испытания PPTX 28.12.2026

База bbae5be6d52ee960d8323e6450fee52fe087f4c3; временное Linux-дерево; Python 3.12.16; изменённые файлы проверяются по Git blob SHA перед публикацией. Не Windows evidence.

| Проверка | Результат |
|---|---|
| python -m unittest discover -s tests/reader -q | PASS 174/174, 27.968 s (13 новых PPTX) |
| python -m unittest discover -s tests/reporting -q | PASS 62/62, 21.754 s |
| run_suite + classify_formats | BLOCKED 11/14 PASS; PDF_SCAN/PNG/JPEG BLOCKED OCR_LANGUAGE_MISSING |
| PPTX GOLD-001 | PASS, 2837 bytes; exact_text=true, pptx_unit_gate=true; 1 slide, 7 paragraphs |
| UI JS node --check | PASS |
| Дополнительный локальный smoke | установленный python-pptx 1.0.2: 2 slides, 4 paragraphs (Заголовок, Подзаголовок, Слайд 2, S = 12 * 4); ReaderService READY, точный текст/порядок; не runtime dependency |
| Browser / load / Windows новой ревизии | NOT_RUN |

Проверены: slide list order не совпадающий с именами ZIP, DrawingML runs/line breaks, multiple shapes/paragraphs, internal ../ layout graph, duplicate IDs, unsafe archive names/backslashes/symlink/out-of-package target, DTD/XML, external rel, unsupported groups/graphics/pictures/notes/macros, hidden slide/shape, dynamic fields/hyperlink, limits/blank deck, repeat/locator tamper, token-authenticated HTTP preview/export, родительский gate и exact_text. OCR не менялся; DR-DEF-009-01 OPEN. Реальные документы, визуальный порядок, производственная нагрузка и независимая квалификация не проверялись.
