"""Synthetic DR-09.07A: real PDF raster; deterministic wrong OCR candidate."""
import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image, ImageDraw
from src.alina_reader.core import canonical_bytes, ReaderError
from src.alina_reader.ocr import extract_ocr
from src.alina_reader.pdf_ocr_review import prepare, approve


class PDFOCRReviewTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.job = self.root / "job"
        self.job.mkdir()
        self.out = self.root / "review"
        self.source = self.job / "original.bin"
        self.build_job()

    def build_job(self, count=1):
        image = Image.new("RGB", (200, 100), "white")
        ImageDraw.Draw(image).text((10, 10), "S = 5", fill="black")
        others = [image.copy() for _ in range(count - 1)]
        image.save(self.source, "PDF", save_all=True, append_images=others)
        for other in others:
            other.close()
        image.close()
        with patch("src.alina_reader.ocr.get_engine", return_value=("fake", "test")), patch(
                "src.alina_reader.ocr.recognize_image", return_value=[("5 = 5\n", [10, 10, 40, 30], 99.0)]):
            p = extract_ocr(self.source, "pdf")
        rep = {"representation_id": "RUN-test-R", "extraction": p,
               "quality": {"scope": "OCR_CANDIDATE_ONLY"}}
        raw = canonical_bytes(rep)
        self.receipt = {"run_id": "RUN-test", "representation_id": rep["representation_id"],
                        "source_sha256": p["input_sha256"], "representation_sha256": hashlib.sha256(raw).hexdigest(),
                        "gate": "READY", "scope": "OCR_CANDIDATE_ONLY"}
        meta = {"gate": "READY", "coverage_kind": "ocr_candidates", "run_id": "RUN-test",
                "source_sha256": p["input_sha256"], "receipt": self.receipt}
        (self.job / "representation.json").write_bytes(raw)
        (self.job / "receipt.json").write_bytes(canonical_bytes(self.receipt))
        (self.job / "run.json").write_bytes(canonical_bytes(meta))

    def test_prepare_preserves_wrong_candidate_and_image(self):
        m = prepare(self.job, self.out)
        self.assertEqual(m["status"], "REVIEW_REQUIRED")
        self.assertEqual((self.out / "page-001-draft.txt").read_bytes(), b"5 = 5\n")
        self.assertEqual(m["knowledge_handoff"], "BLOCKED")
        with Image.open(self.out / "page-001.png") as im:
            self.assertEqual(im.size, (m["pages"][0]["width"], m["pages"][0]["height"]))

    def test_explicit_correction_not_automatic_ocr_pass(self):
        prepare(self.job, self.out)
        (self.out / "page-001-review.txt").write_bytes(b"S = 5\nOmitted line\n")
        result = approve(self.job, self.out, [1], "owner")
        self.assertEqual(result["status"], "HUMAN_ATTESTED")
        self.assertEqual(result["pages"][0]["reviewed_text"], "S = 5\nOmitted line\n")
        self.assertTrue(result["pages"][0]["changed"])
        self.assertEqual(result["recognition_accuracy"], "NOT_ASSESSED")
        self.assertEqual(result["knowledge_handoff"], "BLOCKED")
        self.assertEqual((self.out / "page-001-draft.txt").read_bytes(), b"5 = 5\n")

    def test_missing_or_duplicate_confirmation_refused(self):
        prepare(self.job, self.out)
        for pages in ([], [1, 1], [2], None, [True]):
            with self.subTest(pages=pages), self.assertRaises(ReaderError):
                approve(self.job, self.out, pages, "owner")
        self.assertFalse((self.out / "approval.json").exists())

    def test_source_mutation_refused(self):
        prepare(self.job, self.out)
        with self.source.open("ab") as f:
            f.write(b"x")
        with self.assertRaises(ReaderError):
            approve(self.job, self.out, [1], "owner")

    def test_draft_and_image_tamper_refused(self):
        prepare(self.job, self.out)
        for name in ("page-001-draft.txt", "page-001.png"):
            file = self.out / name
            original = file.read_bytes()
            file.write_bytes(original + b"x")
            with self.assertRaises(ReaderError):
                approve(self.job, self.out, [1], "owner")
            file.write_bytes(original)

    def test_manifest_tamper_refused(self):
        prepare(self.job, self.out)
        (self.out / "manifest.json").write_bytes(b"{}")
        with self.assertRaises(ReaderError):
            approve(self.job, self.out, [1], "owner")

    def test_empty_or_control_text_refused(self):
        prepare(self.job, self.out)
        for raw in (b"", b"  ", b"a\x00b", b"a\x0cb"):
            (self.out / "page-001-review.txt").write_bytes(raw)
            with self.assertRaises(ReaderError):
                approve(self.job, self.out, [1], "owner")

    def test_no_overwrite_approval_or_prepare(self):
        prepare(self.job, self.out)
        with self.assertRaises(ReaderError):
            prepare(self.job, self.out)
        approve(self.job, self.out, [1], "owner")
        before = (self.out / "approval.json").read_bytes()
        with self.assertRaises(ReaderError):
            approve(self.job, self.out, [1], "owner")
        self.assertEqual((self.out / "approval.json").read_bytes(), before)

    def test_representation_tamper_refused(self):
        with (self.job / "representation.json").open("ab") as f:
            f.write(b" ")
        with self.assertRaises(ReaderError):
            prepare(self.job, self.out)
        self.assertFalse(self.out.exists())

    def test_cannot_write_into_job(self):
        with self.assertRaises(ReaderError):
            prepare(self.job, self.job / "review")

    def test_two_pages_require_both_in_order(self):
        self.build_job(2)
        m = prepare(self.job, self.out)
        self.assertEqual(len(m["pages"]), 2)
        for pages in ([1], [2, 1]):
            with self.assertRaises(ReaderError):
                approve(self.job, self.out, pages, "owner")
        result = approve(self.job, self.out, [1, 2], "owner")
        self.assertEqual([row["page"] for row in result["pages"]], [1, 2])

    def test_absent_operator_refused(self):
        prepare(self.job, self.out)
        for label in (None, "", "   ", "a\nb"):
            with self.assertRaises(ReaderError):
                approve(self.job, self.out, [1], label)

    def test_existing_reader_service_receipt_compatible(self):
        import io
        from src.alina_reader.service import ReaderService
        service = ReaderService(self.root / "store")
        def worker(source, result, hint, fmt):
            if fmt == "pdf":
                raise ReaderError("PDF_OCR_REQUIRED", review=True)
            result.write_bytes(b"{}")
            return extract_ocr(source, "pdf", hint)
        with patch.object(service, "_run_worker", side_effect=worker), patch(
                "src.alina_reader.ocr.get_engine", return_value=("fake", "test")), patch(
                "src.alina_reader.ocr.recognize_image", return_value=[("5 = 5\n", [10, 10, 40, 30], 99.0)]):
            raw = self.source.read_bytes()
            meta = service.read(io.BytesIO(raw), len(raw), ".pdf", "auto")
        self.assertEqual(meta["gate"], "READY", meta)
        job = service.root / meta["run_id"]
        prepare(job, self.out)
        approval = approve(job, self.out, [1], "owner")
        self.assertEqual(approval["run_id"], meta["run_id"])
        self.assertEqual(approval["knowledge_handoff"], "BLOCKED")
        self.assertEqual(service.metadata(meta["run_id"])["recognition_accuracy"], "NOT_ASSESSED")
