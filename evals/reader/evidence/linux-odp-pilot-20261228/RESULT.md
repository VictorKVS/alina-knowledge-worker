# DR-15.08 — локальные синтетические испытания ODP 28.12.2026

База a8cd8b17c70d76033f9bd23c2519d1d937e697b6, временное Linux-дерево; Python 3.12.16; исходные Git blob SHA проверены. Не Windows evidence.

| Проверка | Результат |
|---|---|
| python -m unittest discover -s tests/reader -q | PASS 218/218, 23.645 s (14 новых ODP) |
| python -m unittest discover -s tests/reporting -q | PASS 65/65, 21.752 s |
| run_suite + classify_formats | BLOCKED 14/17 PASS; PDF_SCAN/PNG/JPEG BLOCKED OCR_LANGUAGE_MISSING |
| ODP GOLD-001 | PASS, 1577 bytes; 192/192 chars, similarity 1.0, 7/7 lines, exact_text=true, odp_unit_gate=true |
| UI JS node --check | PASS |
| Дополнительный локальный smoke | существующие python-pptx / LibreOffice Impress: synthetic PPTX -> ODP 1.4, 2 slides / 4 paragraphs exact, ReaderService READY |
| Browser / load / Windows новой ревизии | NOT_RUN |

Проверены: slide/shape/paragraph order, blank slides, lists/whitespace, custom geometry inert, empty note placeholder vs authored note, unsupported shapes/images/notes/hyperlinks/fields/animation/hidden layers, malicious ZIP/symlink, manifest/encryption/mime, DTD, ODF 1.4 master & config, limits/blank deck, locator tamper/repeat, HTTP preview and export, parent gate. Первый независимый smoke отклонён на LO master theme; ограниченное inert metadata расширение и повторный smoke PASS. OCR unchanged, DR-DEF-009-01 OPEN. Реальные документы, визуальный порядок, производственная нагрузка и независимая квалификация не проверялись.
