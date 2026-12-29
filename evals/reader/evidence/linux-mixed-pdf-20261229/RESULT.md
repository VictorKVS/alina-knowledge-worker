# DR-07.01 Linux targeted evidence

Base b98fc3e7cd7b78ed852390c007885f33e37898ba. Targeted command python -B -m unittest discover -s tests/reader -p 'test_pdf*.py' -q: 53/53 PASS, 4.497 s. Reporting 2/2 PASS, 0.150 s. JS node --check PASS. Mock OCR for positive mixed tests, real PDF raster. Actual GOLD-001 PDF_MIXED generation PASS (42927 bytes), safe_rejection true with OCR_LANGUAGE_MISSING / BLOCKED; no CER/WER. Local Tesseract languages eng/osd; no rus. No real documents, full regression, GUI, Windows new revision or independent qualification.

New reader tests:
- test_pdf_mixed.PDFMixedTests.test_routes_in_original_order — PASS
- test_pdf_mixed.PDFMixedTests.test_scan_first — PASS
- test_pdf_mixed.PDFMixedTests.test_same_page_text_image_refused_before_ocr — PASS
- test_pdf_mixed.PDFMixedTests.test_blank_refused — PASS
- test_pdf_mixed.PDFMixedTests.test_annotation_refused_even_after_scan — PASS
- test_pdf_mixed.PDFMixedTests.test_pure_routes_are_not_mixed — PASS
- test_pdf_mixed.PDFMixedTests.test_ocr_empty_refused — PASS
- test_pdf_mixed.PDFMixedTests.test_tampered_scan_locator_refused — PASS
- test_pdf_mixed.PDFMixedTests.test_tampered_text_locator_refused — PASS
- test_pdf_mixed.PDFMixedTests.test_route_or_repeat_forgery_refused — PASS
- test_pdf_mixed.PDFMixedTests.test_source_change_refused — PASS
- test_pdf_mixed.PDFMixedTests.test_page_and_character_limits — PASS
- test_pdf_mixed.PDFMixedTests.test_reader_dispatch_and_candidate_receipt — PASS
- test_pdf_mixed.PDFMixedTests.test_reader_no_partial_output — PASS
- test_pdf_mixed.PDFMixedTests.test_existing_text_and_scan_routes — PASS

New reporting tests:
- test_pdf_mixed_format.PDFMixedFormatTests.test_gold_fixture_separate_page_routes — PASS
- test_pdf_mixed_format.PDFMixedFormatTests.test_parent_requires_mixed_route_and_ocr_gate — PASS

Previous owner report: Windows OWNER_REPORTED, SHA b98fc3e7cd7b78ed852390c007885f33e37898ba, clean tree True, Python 3.12.10: reader 242/242, reporting 98/98, browser 20/20 PASS, formats 14/17 FAIL exit 1. PDF_TEXT exact 47698 B/0.759469 s; PDF_SCAN 38716 B/2.967567 s CER 0.005235602094240838 WER 0.03125; PNG 37097 B/1.779698 s и JPEG 60007 B/1.827462 s CER 0.010471204188481676 WER 0.09375; missing reference line 6 во всех трех, PNG/JPEG similarity 0.992126, PDF_SCAN 0.994764. Размеры всех трех OCR-контейнеров изменились относительно предыдущего run; исходные hashes/пиксели/logs не получены, причинное заключение о регрессии OCR не делаем. GUI demo NOT_REPORTED, независимая квалификация не выполнена.
