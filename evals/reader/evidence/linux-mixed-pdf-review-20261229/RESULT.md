# DR-09.07C Linux targeted evidence

Base b62c2a49c1d079c1b4c9894f9fc8cb437012c2fc. Command python -B -m unittest discover -s tests/reader -p 'test_pdf*.py' -v: 63/63 PASS, 5.058 s. 10 new tests below; real synthetic raster, mock OCR; CLI help and syntax PASS. GUI, live OCR, complete regression, Windows new SHA and qualification NOT_RUN.

- test_pdf_mixed_review.PDFMixedReviewTests.test_prepare_preserves_routes_and_original_order — PASS
- test_pdf_mixed_review.PDFMixedReviewTests.test_all_physical_pages_required — PASS
- test_pdf_mixed_review.PDFMixedReviewTests.test_corrected_attestation_keeps_original_and_blocks_kb — PASS
- test_pdf_mixed_review.PDFMixedReviewTests.test_edit_any_confirmed_page_revokes — PASS
- test_pdf_mixed_review.PDFMixedReviewTests.test_tampered_digital_page_png_refused — PASS
- test_pdf_mixed_review.PDFMixedReviewTests.test_tampered_route_manifest_refused — PASS
- test_pdf_mixed_review.PDFMixedReviewTests.test_source_mutation_refused — PASS
- test_pdf_mixed_review.PDFMixedReviewTests.test_mixed_receipt_wrong_gate_refused — PASS
- test_pdf_mixed_review.PDFMixedReviewTests.test_total_review_pixels_limit — PASS
- test_pdf_mixed_review.PDFMixedReviewTests.test_demo_has_digital_and_scan_pages — PASS

Windows OWNER_REPORTED, SHA b62c2a49c1d079c1b4c9894f9fc8cb437012c2fc, clean tree True, Python 3.12.10: reader 257/257, reporting 100/100, browser 20/20 PASS, formats 14/18 FAIL exit 1. PDF_TEXT exact 47698 B/0.720231 s. PDF_MIXED generated 65887 B, read 3.220737 s, similarity 0.994764, missing reference line 6, CER 0.005235602094240838, WER 0.03125; same metrics PDF_SCAN 38716 B/2.874643 s. PNG/JPEG CER 0.010471204188481676, WER 0.09375, similarity 0.992126, missing line 6. Mixed OCR produced text but did not satisfy strict exact gate. Full raw report, pixel and gate detail not received; GUI demo NOT_REPORTED, qualification NOT_PERFORMED.
