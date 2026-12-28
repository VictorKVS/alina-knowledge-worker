# DR-15.01 — краткий протокол локального испытания
Дата 28.12.2026. Linux / Python 3.12.16; pypdf 6.21.4, Pillow 13.0.0, pypdfium2 5.13.0, reportlab 4.4.10. Базовые файлы прочитаны по GitHub SHA 0e1290e984a14e7a4b789428b4a23692e98536b2. Временное дерево без .git; это не подтверждение чистого checkout или подписанного отчёта. Синтетика, без пользовательских материалов. Qualification NOT_PERFORMED.
Команды и наблюдаемый итог:
- python -m unittest discover -s tests/reader -q: Ran 118 tests in 11.175s, OK.
- python -m unittest discover -s tests/reporting -p test_format_probe.py -q: Ran 9 tests in 2.385s, OK.
- run_suite(): TXT_UTF8 PASS; TXT_UTF8_BOM PASS; TXT_CP1251 PASS; TXT_UTF16LE PASS; DOCX PASS; HTML PASS; PDF_TEXT PASS; RTF UNSUPPORTED; EPUB UNSUPPORTED; PDF_SCAN/PNG/JPEG BLOCKED (OCR_LANGUAGE_MISSING).
- HTML отдельный прогон: input_bytes=403, input_sha256=100aca9c69495b87aba2f79d8556b1ec464614a61f219ae1d7c91177c5e1f8ca, exact_text=true, 192/192 symbols, 7/7 lines, edits=0, source_sha_match=true, html_unit_gate=true, 0.190262 s (до дополнительного отказа для пустого body; финальный HTML также PASS в run_suite).
- node --check для извлечённого скрипта UI: exit 0. Реальный браузер, остальные reporting/load и Windows не выполнялись.
SHA-256 восьми испытанных изменённых программных/тестовых файлов:
```
9102d9e2124af5dd090a35faf292a2be7f25fe78d66c561224da3af8a3b729dd  src/alina_reader/html_text.py
9098d81db950c12cbefdb30e092fc220a3863f5ad8a0dc12fe49941259239e83  src/alina_reader/service.py
8c263ced2b38477b4439208fc045a5f122b634005758f306ba15617ea33ded82  src/alina_reader/worker.py
76a9f7561435570269862b5eb382531ecc41dfc442ecfcfbac635a934bc9f5a9  src/alina_reader/ui.html
987f10d8181e5dd9ebd93d60e8ec290d3dd4831d14c595b7759dc31b298c61f1  evals/reader/format_probe.py
e49ab2e3187b512f52f15f95cddf77482103d2d19445cc561f49f6ac8ddde5e4  evals/reader/TEST_MANIFEST.json
4f299aca17d2a8862bb9ed599ced6d61ecc61ff7c8d939e22678ecad06deea57  tests/reader/test_html.py
ae6e86ef23ac350aa62d80515325e047aeeb44af05b6908ac4a1b6435a6428dd  tests/reporting/test_format_probe.py
```
Ограничения: механическая повторяемость, не визуальная полнота; не все форматы. DR-DEF-009-01 OPEN. Дополнительные закупки 0 ₽.
