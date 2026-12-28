# DR-09.07B targeted evidence

Base 0ba8b52a5356a168a75fa95ffc6d631f0974baaf. Linux Python 3.12.16; Tk import available, active X display unavailable; dummy Xorg attempt failed. 24/24 targeted tests PASS, 1.005 s. Syntax and CLI --help PASS. Existing 13 DR-09.07A + 11 new controller/demo tests. No real document; deterministic OCR mock; actual raster; live GUI and live OCR NOT_RUN. Full regression and Windows/independent qualification NOT_RUN.

- test_pdf_review_ui.PDFReviewUITests.test_initial_state_no_approval — PASS
- test_pdf_review_ui.PDFReviewUITests.test_partial_confirmation_cannot_submit — PASS
- test_pdf_review_ui.PDFReviewUITests.test_edit_invalidates_confirmation_even_reverting — PASS
- test_pdf_review_ui.PDFReviewUITests.test_unchanged_text_keeps_confirmation — PASS
- test_pdf_review_ui.PDFReviewUITests.test_corrected_full_page_approval_no_handoff — PASS
- test_pdf_review_ui.PDFReviewUITests.test_invalid_page_and_control_text — PASS
- test_pdf_review_ui.PDFReviewUITests.test_image_tamper_during_review_refused — PASS
- test_pdf_review_ui.PDFReviewUITests.test_backend_binds_review_hash_to_attestation — PASS
- test_pdf_review_ui.PDFReviewUITests.test_operator_required — PASS
- test_pdf_review_ui.PDFReviewUITests.test_local_pdf_worker_route — PASS
- test_pdf_review_ui.PDFReviewUITests.test_demo_has_two_raster_pages — PASS

Windows previous revision evidence: Windows OWNER_REPORTED, SHA 0ba8b52a5356a168a75fa95ffc6d631f0974baaf, clean tree True, Python 3.12.10: reader 231/231, reporting 98/98, browser 20/20 PASS, formats 14/17; PDF_TEXT 0.662251 s, exact; PDF_SCAN 2.590705 s FAIL, PNG 1.45186 s FAIL, JPEG 1.475516 s FAIL; similarity 0.994764, missing reference line 6, CER 0.005235602094240838, WER 0.03125. Exit 1. Полный архив не получен; не независимая квалификация.
