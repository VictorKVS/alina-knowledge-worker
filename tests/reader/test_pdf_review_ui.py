"""DR-09.07B deterministic controller tests, no display and no live OCR."""
import unittest
from unittest.mock import patch
from pathlib import Path
import test_pdf_ocr_review as fixture
from src.alina_reader.core import ReaderError
from src.alina_reader.pdf_review_ui import ReviewSession, create_from_pdf
from src.alina_reader.pdf_ocr_review import prepare, approve, digest


class PDFReviewUITests(unittest.TestCase):
    def setUp(self):
        f = fixture.PDFOCRReviewTests()
        f.setUp()
        self.addCleanup(f.doCleanups)
        f.build_job(2)
        self.f = f
        self.session = ReviewSession(f.job, f.out)

    def test_initial_state_no_approval(self):
        self.assertFalse(self.session.ready)
        self.assertEqual(self.session.confirmed, {})
        self.assertFalse((self.f.out / "approval.json").exists())
        self.assertTrue(self.session.page_png(1).startswith(b"\x89PNG"))

    def test_partial_confirmation_cannot_submit(self):
        self.session.confirm(1)
        with self.assertRaises(ReaderError):
            self.session.submit("owner")
        self.assertFalse((self.f.out / "approval.json").exists())

    def test_edit_invalidates_confirmation_even_reverting(self):
        self.session.confirm(1)
        self.session.confirm(2)
        original = self.session.texts[1]
        self.assertTrue(self.session.ready)
        self.session.edit(1, "S = 5\n")
        self.session.edit(1, original)
        self.assertFalse(self.session.ready)
        self.assertEqual(set(self.session.confirmed), {2})

    def test_unchanged_text_keeps_confirmation(self):
        self.session.confirm(1)
        self.session.edit(1, self.session.texts[1])
        self.assertIn(1, self.session.confirmed)

    def test_corrected_full_page_approval_no_handoff(self):
        self.session.edit(1, "S = 5\nPreviously omitted line\n")
        self.session.confirm(1)
        self.session.confirm(2)
        result = self.session.submit("owner")
        self.assertEqual(result["pages"][0]["reviewed_text"], "S = 5\nPreviously omitted line\n")
        self.assertEqual(result["status"], "HUMAN_ATTESTED")
        self.assertEqual(result["knowledge_handoff"], "BLOCKED")
        self.assertEqual(result["recognition_accuracy"], "NOT_ASSESSED")
        self.assertFalse(self.session.ready)
        with self.assertRaises(ReaderError):
            self.session.edit(1, "changed")
        with self.assertRaises(ReaderError):
            self.session.submit("owner")

    def test_invalid_page_and_control_text(self):
        for page in (0, 3, True):
            with self.assertRaises(ReaderError):
                self.session.confirm(page)
        self.session.edit(1, "bad\x00")
        with self.assertRaises(ReaderError):
            self.session.confirm(1)

    def test_image_tamper_during_review_refused(self):
        self.session.confirm(1)
        self.session.confirm(2)
        p = self.f.out / "page-001.png"
        p.write_bytes(p.read_bytes() + b"x")
        with self.assertRaises(ReaderError):
            self.session.page_png(1)
        with self.assertRaises(ReaderError):
            self.session.submit("owner")
        self.assertFalse((self.f.out / "approval.json").exists())

    def test_backend_binds_review_hash_to_attestation(self):
        self.session.confirm(1)
        self.session.confirm(2)
        expected = dict(self.session.confirmed)
        (self.f.out / "page-001-review.txt").write_bytes(b"tampered\n")
        with self.assertRaises(ReaderError):
            approve(self.f.job, self.f.out, [1, 2], "owner", expected_review_sha256=expected)
        self.assertFalse((self.f.out / "approval.json").exists())

    def test_operator_required(self):
        self.session.confirm(1)
        self.session.confirm(2)
        with self.assertRaises(ReaderError):
            self.session.submit(" ")
        self.assertFalse((self.f.out / "approval.json").exists())

    def test_local_pdf_worker_route(self):
        from src.alina_reader.ocr import extract_ocr
        pdf = self.f.root / "source.pdf"
        pdf.write_bytes(self.f.source.read_bytes())
        def worker(service, source, result, hint, fmt):
            if fmt == "pdf":
                raise ReaderError("PDF_OCR_REQUIRED", review=True)
            result.write_bytes(b"{}")
            return extract_ocr(source, "pdf", hint)
        with patch("src.alina_reader.service.ReaderService._run_worker", worker), patch(
                "src.alina_reader.ocr.get_engine", return_value=("fake", "test")), patch(
                "src.alina_reader.ocr.recognize_image", return_value=[("5 = 5\n", [10, 10, 40, 30], 99.0)]):
            job = create_from_pdf(pdf, self.f.root / "gui")
        second = ReviewSession(job, self.f.root / "second")
        self.assertEqual(len(second.pages), 2)
        self.assertFalse(second.ready)

    def test_demo_has_two_raster_pages(self):
        from src.alina_reader.pdf_review_ui import create_demo
        from src.alina_reader.ocr import raster_pages
        target = create_demo(self.f.root / "demo")
        count = 0
        for image in raster_pages(target, "pdf"):
            count += 1
            self.assertEqual(image.size, (2700, 1650))
            image.close()
        self.assertEqual(count, 2)
