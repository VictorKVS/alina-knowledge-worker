# DR-09.07A — Linux targeted evidence

Base: e2e2f65da37b6f603a6f2ddd15bd2e041c56902b. Python 3.12.16 / Pillow 13.0.0 / pypdf 6.21.4 / pypdfium2 5.13.0.

Command: `python -B -m unittest discover -s tests/reader -p test_pdf_ocr_review.py -v`
Result: 13/13 PASS; 0.462 s (last run). Real synthetic PDF raster, mocked OCR; no actual OCR accuracy measurement. No real documents, full regression or Windows. No independent qualification.

- test_pdf_ocr_review.PDFOCRReviewTests.test_prepare_preserves_wrong_candidate_and_image — PASS
- test_pdf_ocr_review.PDFOCRReviewTests.test_explicit_correction_not_automatic_ocr_pass — PASS
- test_pdf_ocr_review.PDFOCRReviewTests.test_missing_or_duplicate_confirmation_refused — PASS
- test_pdf_ocr_review.PDFOCRReviewTests.test_source_mutation_refused — PASS
- test_pdf_ocr_review.PDFOCRReviewTests.test_draft_and_image_tamper_refused — PASS
- test_pdf_ocr_review.PDFOCRReviewTests.test_manifest_tamper_refused — PASS
- test_pdf_ocr_review.PDFOCRReviewTests.test_empty_or_control_text_refused — PASS
- test_pdf_ocr_review.PDFOCRReviewTests.test_no_overwrite_approval_or_prepare — PASS
- test_pdf_ocr_review.PDFOCRReviewTests.test_representation_tamper_refused — PASS
- test_pdf_ocr_review.PDFOCRReviewTests.test_cannot_write_into_job — PASS
- test_pdf_ocr_review.PDFOCRReviewTests.test_two_pages_require_both_in_order — PASS
- test_pdf_ocr_review.PDFOCRReviewTests.test_absent_operator_refused — PASS
- test_pdf_ocr_review.PDFOCRReviewTests.test_existing_reader_service_receipt_compatible — PASS
