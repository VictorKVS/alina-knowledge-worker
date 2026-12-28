# DR-15.03.1 — диагностика и испытания межплатформенного ZIP member
28.12.2026 · Linux / Python 3.12.16 · базовый GitHub SHA bc040a7e74cb165949cd75efd302d6202ef38dde, временное дерево из исходников, без .git. SYNTHETIC, qualification NOT_PERFORMED.
Windows run 20261228T142012Z-6813f6a6, bc040a7e74cb165949cd75efd302d6202ef38dde: reader 147/148 FAIL, reporting PASS. test_epub.EPUBTests.test_traversal_and_symlink: line 106 expected EPUB_UNSAFE_PATH vs actual EPUB_COMPLEX_CONTENT; REVIEW_REQUIRED, no READY. Browser/formats NOT_RUN. OWNER_REPORTED (сводка/traceback), SHA полного отчёта не проверены.
Воспроизведение до исправления: patch.object(zipfile.os,"sep","\\") вокруг старого archive(f), где f["OPS/a\\b.xhtml"]="x"; фактическое имя ZIP member 'OPS/a/b.xhtml', старый extract_epub -> EPUB_COMPLEX_CONTENT. Проверен локальный исходный код Python zipfile: ZipInfo.__init__ сохраняет orig_filename, _sanitize_filename нормализует os.sep и удаляет хвост после NUL, _encodeFilenameFlags записывает filename. Это экспериментальная имитация механизма, не полноценный Windows runtime.
Fix: проверки orig_filename прежде normalized filename, несовпадение → EPUB_UNSAFE_PATH, literal fixture filename, assert orig_filename (backslash/NUL), отдельный simulated Windows test. Gate unchanged.
Команды/итоги:
- python -m unittest discover -s tests/reader -p test_epub.py -v : Ran 16 tests in 5.537s, OK.
- python -m unittest discover -s tests/reader -q : Ran 149 tests in 21.610s, OK.
- python -m unittest discover -s tests/reporting -q : Ran 60 tests in 13.966s, OK.
- run_suite(): TXT cases 4 PASS, DOCX/RTF/HTML/EPUB/PDF_TEXT PASS, PDF_SCAN/PNG/JPEG BLOCKED (OCR_LANGUAGE_MISSING).
SHA-256 изменённых программных/тестовых файлов:
```
ccc441d4f06ad8bfab7a59c61e4cbe8bdc84ec84153c77bdfdb26ca1043b30ba  src/alina_reader/epub_text.py
052f6b90780753c2f73bf0393fc074ad878868a3c0849df21b73ea6c04bc07a9  tests/reader/test_epub.py
3e7e861f78a55a270fc75710ddc03adce79bb5a2164b09a12503991ec756b0c7  evals/reader/TEST_MANIFEST.json
```
Windows retest, browser/load, независимая квалификация NOT_RUN. DR-DEF-015-01 FIXED_LOCAL_PENDING_WINDOWS; DR-DEF-009-01 OPEN. Новых закупок 0 ₽.
