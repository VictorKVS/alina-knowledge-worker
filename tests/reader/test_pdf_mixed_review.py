"""DR-09.07C: original PDF pages + route-bound human attestation."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from test_pdf_mixed import fixture
from src.alina_reader.core import ReaderError, canonical_bytes
from src.alina_reader.ocr import extract_ocr
from src.alina_reader.pdf_text import extract_pdf
from src.alina_reader.pdf_mixed import classify, extract_mixed, SCOPE
from src.alina_reader.pdf_ocr_review import prepare, approve, MIXED_SCHEMA
from src.alina_reader.pdf_review_ui import ReviewSession, create_from_pdf, create_mixed_demo


class PDFMixedReviewTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.source = self.root / "source.pdf"
        self.source.write_bytes(fixture(["text", "scan", "text"]))
        self.engine = patch("src.alina_reader.ocr.get_engine", return_value=("mock", "test"))
        self.recognize = patch("src.alina_reader.ocr.recognize_image",
                               return_value=[("Scan 5 = 5\n", [10, 10, 100, 40], 99.0)])
        self.engine.start()
        self.addCleanup(self.engine.stop)
        self.ocr = self.recognize.start()
        self.addCleanup(self.recognize.stop)
        def worker(service, source, result, hint, fmt):
            result.write_bytes(b"{}")
            if fmt == "pdf":
                return extract_pdf(source, hint)
            if fmt == "ocr-pdf":
                return extract_ocr(source, "pdf", hint)
            if fmt == "mixed-pdf":
                return extract_mixed(source, hint)
            self.fail(fmt)
        with patch("src.alina_reader.service.ReaderService._run_worker", worker):
            self.job = create_from_pdf(self.source, self.root / "workspace")
        self.out = self.root / "review"

    def test_prepare_preserves_routes_and_original_order(self):
        m = prepare(self.job, self.out)
        self.assertEqual(m["schema"], MIXED_SCHEMA)
        self.assertEqual(m["source_scope"], SCOPE)
        self.assertEqual([(p["page"], p["route"]) for p in m["pages"]],
                         [(1, "TEXT_LAYER"), (2, "OCR_CANDIDATE"), (3, "TEXT_LAYER")])
        self.assertEqual((self.out / "page-001-draft.txt").read_text().strip(), "Digital text")
        self.assertEqual((self.out / "page-002-draft.txt").read_text().strip(), "Scan 5 = 5")
        for n in range(1, 4):
            self.assertTrue((self.out / f"page-{n:03d}.png").read_bytes().startswith(b"\x89PNG"))
        self.assertEqual(self.ocr.call_count, 2, "review must not repeat OCR")

    def test_all_physical_pages_required(self):
        prepare(self.job, self.out)
        with self.assertRaises(ReaderError):
            approve(self.job, self.out, [2], "owner")
        self.assertFalse((self.out / "approval.json").exists())

    def test_corrected_attestation_keeps_original_and_blocks_kb(self):
        session = ReviewSession(self.job, self.out)
        session.edit(2, "Scan S = 5\n")
        for n in (1, 2, 3):
            session.confirm(n)
        result = session.submit("owner")
        self.assertEqual(result["source_scope"], SCOPE)
        self.assertEqual(result["status"], "HUMAN_ATTESTED")
        self.assertEqual(result["knowledge_handoff"], "BLOCKED")
        self.assertEqual(result["recognition_accuracy"], "NOT_ASSESSED")
        self.assertEqual([x["route"] for x in result["pages"]], ["TEXT_LAYER", "OCR_CANDIDATE", "TEXT_LAYER"])
        self.assertEqual([x["changed"] for x in result["pages"]], [False, True, False])
        self.assertEqual(result["pages"][1]["reviewed_text"], "Scan S = 5\n")
        self.assertEqual((self.out / "page-002-draft.txt").read_text().strip(), "Scan 5 = 5")
        self.assertEqual(self.ocr.call_count, 2)

    def test_edit_any_confirmed_page_revokes(self):
        session = ReviewSession(self.job, self.out)
        for n in (1, 2, 3):
            session.confirm(n)
        session.edit(1, "New text")
        self.assertFalse(session.ready)
        with self.assertRaises(ReaderError):
            session.submit("owner")

    def test_tampered_digital_page_png_refused(self):
        prepare(self.job, self.out)
        p = self.out / "page-001.png"
        p.write_bytes(p.read_bytes() + b"x")
        with self.assertRaises(ReaderError):
            approve(self.job, self.out, [1, 2, 3], "owner")

    def test_tampered_route_manifest_refused(self):
        m = prepare(self.job, self.out)
        m["pages"][0]["route"] = "OCR_CANDIDATE"
        (self.out / "manifest.json").write_bytes(canonical_bytes(m))
        with self.assertRaises(ReaderError):
            approve(self.job, self.out, [1, 2, 3], "owner")

    def test_source_mutation_refused(self):
        prepare(self.job, self.out)
        p = self.job / "original.bin"
        p.write_bytes(p.read_bytes() + b"x")
        with self.assertRaises(ReaderError):
            approve(self.job, self.out, [1, 2, 3], "owner")

    def test_mixed_receipt_wrong_gate_refused(self):
        p = self.job / "run.json"
        m = json.loads(p.read_bytes())
        m["knowledge_handoff"] = "READY"
        p.write_bytes(canonical_bytes(m))
        with self.assertRaises(ReaderError):
            prepare(self.job, self.out)
        self.assertFalse(self.out.exists())

    def test_total_review_pixels_limit(self):
        with patch("src.alina_reader.pdf_ocr_review.MAX_TOTAL_PIXELS", 500000):
            with self.assertRaises(ReaderError):
                prepare(self.job, self.out)
        self.assertFalse(self.out.exists())

    def test_demo_has_digital_and_scan_pages(self):
        p = create_mixed_demo(self.root)
        routes, _ = classify(p)
        self.assertEqual([r[0] for r in routes], ["TEXT_LAYER", "OCR_CANDIDATE"])
        self.assertIn("ALINA digital page 1", routes[0][1])
