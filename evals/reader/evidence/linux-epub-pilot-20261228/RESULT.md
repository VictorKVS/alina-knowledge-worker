# DR-15.03 — краткий протокол локального испытания
28.12.2026 · Linux / Python 3.12.16; исходные файлы по GitHub SHA 1cc8cd853ce12a872aed87b1f829dc196c82b4ff. Временное дерево без .git; синтетические материалы, не clean checkout или подписанный отчёт; qualification NOT_PERFORMED.
Windows DR-15.02 run 20261228T140929Z-5aed5ab1: владелец сообщил reader/reporting PASS, 8/12 format PASS, RTF/HTML gates True; EPUB unsupported, PDF_SCAN/PNG/JPEG FAIL. OWNER_REPORTED, статусы browser и точные unit counts в выводе не показаны, полный отчёт/SHA не сверены.
Linux наблюдаемые команды и итоги:
- python -m unittest discover -s tests/reader -q: Ran 148 tests in 17.289s, OK.
- python -m unittest discover -s tests/reporting -q: Ran 60 tests in 12.494s, OK.
- run_suite(): TXT_UTF8 PASS, TXT_UTF8_BOM PASS, TXT_CP1251 PASS, TXT_UTF16LE PASS, DOCX PASS, RTF PASS, HTML PASS, EPUB PASS, PDF_TEXT PASS, PDF_SCAN/PNG/JPEG BLOCKED (OCR_LANGUAGE_MISSING).
- EPUB отдельный прогон: input_bytes=1916, input_sha256=70e0ac03a1a914387229d8e23b395ada329da499d3515436b30dc3f180f4942b; exact_text=true, 192/192 symbols, 7/7 lines, edits=0, source_sha_match=true, epub_unit_gate=true, read_s=0.240176.
- Node --check extracted UI script: exit 0. Browser EPUB, load, Windows DR-15.03 NOT_RUN.
SHA-256 программных, конфигурационных и тестовых файлов:
```
d651779b1f612da293f3d24ac00afc3cc4a82fea470b3f47d1aaad2dcefd9f77  src/alina_reader/epub_text.py
7ad82c0584bb2aef0127eec72064e44b8cc524b7dba65889ab815d48cd043b28  src/alina_reader/service.py
6b7b41bc385658c12b681e32c5e60ee348726638e64a30044fe47f9a4ad988d6  src/alina_reader/worker.py
1427a7a86b733c679b0f174f74bb7b49e46b70f4359639390a230cc9c58fb99a  src/alina_reader/ui.html
45053475ca8c270c58616584f322e14ed16bd01fea6c424344b041efffb1292b  src/alina_reader/preflight.py
cb502ed63d8eb69f9c10b9b3a262292d0d4d5a57ef3da4b3912e9fcfc9dca698  requirements/reader-runtime.json
228bc54c1c7dbf9924776efb08fc844d8fa9e89785e7cfb3f91c1941b0931b40  evals/reader/format_probe.py
4276fe9cdb78ef66faa6442aa89563cdb237125750f2b5d966863615adb3c077  evals/reader/run_report.py
f12ce9e59015f9b0b3af2034c76caf5ca8f917408ecdd46fec25891c4e46336c  evals/reader/TEST_MANIFEST.json
7871a1430fc1138b7c1c5712e781b1a076aea284757019df244fe7dee9d56f64  tests/reader/test_epub.py
a98143ae8788b79966ab17804af27a3e9869975c91e251889583e18b4e71a621  tests/reporting/test_format_probe.py
79e958612864ed2f5df6ad07568e1bd2dac5c0f6d669d72ec0490a9071cda106  tests/reporting/test_preflight.py
```
Ограничения: bounded text-only EPUB3, не полноценный EPUB reader/layout. DR-DEF-009-01 OPEN. 0 ₽ новых закупок.
