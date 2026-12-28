# DR-15.02 — краткий протокол локального испытания
28.12.2026 · Linux / Python 3.12.16; исходные файлы по GitHub SHA 59f0c0359c1bdef6773a70f4c9e3b0b93faf5ef2. Временное дерево без .git; синтетические материалы, не clean checkout или подписанный отчёт; qualification NOT_PERFORMED.
Windows DR-15.01, run 20261228T124101Z-23623dbd: владелец сообщил 118/118 reader, 58/58 reporting, 20/20 browser, 7/12 format PASS, HTML gate True; RTF/EPUB unsupported, PDF_SCAN/PNG/JPEG FAIL. OWNER_REPORTED, полный отчёт/SHA не сверены.
Linux наблюдаемые команды и итоги:
- python -m unittest discover -s tests/reader -q: Ran 133 tests in 14.030s, OK (после дополнения HTTP-тестом; последующее изменение только dependency preflight/reporting).
- python -m unittest discover -s tests/reporting -q: Ran 59 tests in 9.105s, OK (после additions preflight). Предварительный запуск ERROR из-за трёх отсутствовавших в временном дереве requirements-файлов; после получения их из базового SHA повторный запуск PASS.
- run_suite(): TXT_UTF8 PASS, TXT_UTF8_BOM PASS, TXT_CP1251 PASS, TXT_UTF16LE PASS, DOCX PASS, RTF PASS, HTML PASS, PDF_TEXT PASS, EPUB UNSUPPORTED, PDF_SCAN/PNG/JPEG BLOCKED (OCR_LANGUAGE_MISSING).
- RTF отдельный прогон: input_bytes=806, input_sha256=c66f1a9b1635bdb85023aa9ffca4484274f85bb829a0e195f693831d8b1400ec; exact_text=true, 192/192 symbols, 7/7 lines, edits=0, source_sha_match=true, rtf_unit_gate=true, read_s=0.183232.
- Node --check extracted UI script: exit 0. Browser RTF, load, Windows DR-15.02 NOT_RUN.
SHA-256 программных, конфигурационных и тестовых файлов:
```
9627d4c9bc8e483dcea579f45303a7db2f3ba9162dd0810eca7a9ced24f2d307  src/alina_reader/rtf_text.py
50cb6ba20ec2e525a633fbec12d641d7de47d33d9f92d617e382eb43039e4cc8  src/alina_reader/service.py
bdcb9dc77f27932e1c2f9dc0a5e202c368cc85e70da4a9b08b1864373a71f69d  src/alina_reader/worker.py
d868964ca48cbc0dfd0e98fe0bd0d075fb08a25b47e3cce7aa52390e6683bd0b  src/alina_reader/ui.html
832799cece1c46567474d9f270d9d94fe1c8a39fe1880f3682105bf571e5c897  src/alina_reader/preflight.py
da06b1964d6a560482876e2d07636e3237e0abf55fd2a83cea7739ea0c3f5d69  requirements/reader-runtime.json
d2e7604a2f55846bbe887a811a2074aab9ef1d153780a6fee3dc3c1e7fc1f307  evals/reader/format_probe.py
f0347b4d46aaf20cb4286f0a233e59e761e58db4661b5d4bb317429a45559ba9  evals/reader/run_report.py
15604f626dfc4ff34b158f7426f535e209e90f955aada089f9ae0bce26e4f8e7  evals/reader/TEST_MANIFEST.json
cfcef74f48ec468ed15b461828553e09fcbd015a7cdb86fb76fef84db20f45ff  tests/reader/test_rtf.py
92e9010146beccef1741616e5641960d153e1cba344cf6bf5c2532bbdaa38f59  tests/reporting/test_format_probe.py
48b8e8d88223c64f2a9d1abce3575ae84dc8b784f52173be567d48211a107259  tests/reporting/test_preflight.py
```
Ограничения: RTF bounded lexical pilot, не полноценный RTF layout. DR-DEF-009-01 OPEN. 0 ₽ новых закупок.
