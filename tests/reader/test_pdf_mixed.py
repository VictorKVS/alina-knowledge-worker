"""DR-07.01 synthetic mixed PDF routing and fail-closed gates."""
import copy
import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image, ImageDraw
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from src.alina_reader.core import ReaderError
from src.alina_reader.pdf_text import extract_pdf
from src.alina_reader.ocr import extract_ocr
from src.alina_reader.pdf_mixed import classify, extract_mixed, verify_mixed, ENCODING, SCOPE
from src.alina_reader.service import ReaderService


def fixture(routes):
    out = io.BytesIO()
    c = canvas.Canvas(out, pagesize=(300, 180), invariant=1)
    image = Image.new("RGB", (300, 180), "white")
    ImageDraw.Draw(image).text((20, 20), "Scan S = 5", fill="black")
    try:
        for route in routes:
            if route in ("text", "both", "annotation"):
                c.drawString(20, 150, "Digital text")
            if route in ("scan", "both"):
                c.drawImage(ImageReader(image), 0, 0, width=300, height=180)
            if route == "annotation":
                c.linkURL("https://example.invalid", (20, 130, 100, 150))
            c.showPage()
        c.save()
    finally:
        image.close()
    return out.getvalue()


class PDFMixedTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.path = self.root / "mixed.pdf"
        self.path.write_bytes(fixture(["text", "scan", "text"]))
        self.engine = patch("src.alina_reader.ocr.get_engine", return_value=("mock", "test"))
        self.recognize = patch("src.alina_reader.ocr.recognize_image",
                               return_value=[("Scan 5 = 5\n", [10, 10, 100, 40], 99.0)])
        self.engine.start()
        self.addCleanup(self.engine.stop)
        self.ocr = self.recognize.start()
        self.addCleanup(self.recognize.stop)

    def verify(self, a, b=None):
        return verify_mixed(self.path, a, a if b is None else b,
                            hashlib.sha256(self.path.read_bytes()).hexdigest(), 5000000)

    def test_routes_in_original_order(self):
        self.assertEqual([x[0] for x in classify(self.path)[0]], ["TEXT_LAYER", "OCR_CANDIDATE", "TEXT_LAYER"])
        a = extract_mixed(self.path)
        self.assertEqual(a["encoding"], ENCODING)
        self.assertEqual(self.ocr.call_count, 1)
        self.assertEqual([(b["locator"]["page"], b["raw_text"].strip()) for b in a["blocks"]],
                         [(1, "Digital text"), (2, "Scan 5 = 5"), (3, "Digital text")])
        q = self.verify(a)
        self.assertEqual(q["scope"], SCOPE)
        self.assertEqual(q["knowledge_handoff"], "BLOCKED")
        self.assertEqual(q["recognition_accuracy"], "NOT_ASSESSED")

    def test_scan_first(self):
        self.path.write_bytes(fixture(["scan", "text"]))
        a = extract_mixed(self.path)
        self.assertEqual(a["blocks"][0]["locator"]["page"], 1)
        self.assertEqual(a["blocks"][1]["locator"]["page"], 2)
        self.verify(a)

    def test_same_page_text_image_refused_before_ocr(self):
        self.path.write_bytes(fixture(["text", "both", "scan"]))
        with self.assertRaises(ReaderError):
            extract_mixed(self.path)
        self.ocr.assert_not_called()

    def test_blank_refused(self):
        self.path.write_bytes(fixture(["text", "scan", "blank"]))
        with self.assertRaises(ReaderError) as cm:
            extract_mixed(self.path)
        self.assertEqual(cm.exception.code, "PDF_OCR_REQUIRED")
        self.ocr.assert_not_called()

    def test_annotation_refused_even_after_scan(self):
        self.path.write_bytes(fixture(["scan", "annotation"]))
        with self.assertRaises(ReaderError) as cm:
            extract_mixed(self.path)
        self.assertEqual(cm.exception.code, "PDF_COMPLEX_CONTENT")
        self.ocr.assert_not_called()

    def test_pure_routes_are_not_mixed(self):
        for routes in (["text", "text"], ["scan", "scan"]):
            self.path.write_bytes(fixture(routes))
            with self.assertRaises(ReaderError):
                extract_mixed(self.path)
        self.ocr.assert_not_called()

    def test_ocr_empty_refused(self):
        self.ocr.return_value = []
        with self.assertRaises(ReaderError) as cm:
            extract_mixed(self.path)
        self.assertEqual(cm.exception.code, "OCR_EMPTY")

    def test_tampered_scan_locator_refused(self):
        a = extract_mixed(self.path)
        a["blocks"][1]["locator"]["bbox_pixels"] = [0, 0, 999999, 100]
        with self.assertRaises(ReaderError):
            self.verify(a)

    def test_tampered_text_locator_refused(self):
        a = extract_mixed(self.path)
        a["blocks"][0]["locator"]["char_start"] = 1
        with self.assertRaises(ReaderError):
            self.verify(a)

    def test_route_or_repeat_forgery_refused(self):
        a = extract_mixed(self.path)
        b = copy.deepcopy(a)
        b["pages"][1]["route"] = "TEXT_LAYER"
        with self.assertRaises(ReaderError):
            self.verify(a, b)
        with self.assertRaises(ReaderError):
            self.verify(b)

    def test_source_change_refused(self):
        a = extract_mixed(self.path)
        with self.path.open("ab") as f:
            f.write(b"x")
        with self.assertRaises(ReaderError):
            self.verify(a)

    def test_page_and_character_limits(self):
        with self.assertRaises(ReaderError) as cm:
            extract_mixed(self.path, max_chars=3)
        self.assertEqual(cm.exception.code, "LIMIT_EXCEEDED")
        self.path.write_bytes(fixture(["text"]*10 + ["scan"]))
        with self.assertRaises(ReaderError) as cm:
            extract_mixed(self.path)
        self.assertEqual(cm.exception.code, "LIMIT_EXCEEDED")

    def read(self, raw):
        svc = ReaderService(self.root / "store")
        def worker(source, result, hint, fmt):
            result.write_bytes(b"{}")
            if fmt == "pdf":
                return extract_pdf(source, hint)
            if fmt == "ocr-pdf":
                return extract_ocr(source, "pdf", hint)
            if fmt == "mixed-pdf":
                return extract_mixed(source, hint)
            self.fail(fmt)
        with patch.object(svc, "_run_worker", side_effect=worker):
            m = svc.read(io.BytesIO(raw), len(raw), ".pdf", "auto")
        return svc, m

    def test_reader_dispatch_and_candidate_receipt(self):
        svc, m = self.read(self.path.read_bytes())
        self.assertEqual(m["gate"], "READY", m)
        self.assertEqual(m["coverage_kind"], "mixed_pdf_candidates")
        self.assertEqual(m["receipt"]["scope"], SCOPE)
        self.assertEqual(m["knowledge_handoff"], "BLOCKED")
        data = json.loads(svc.representation_bytes(m["run_id"]))
        self.assertEqual(data["quality"]["recognition_accuracy"], "NOT_ASSESSED")
        self.assertEqual(data["extraction"]["page_count"], 3)
        self.assertEqual(self.ocr.call_count, 2)

    def test_reader_no_partial_output(self):
        svc, m = self.read(fixture(["text", "scan", "blank"]))
        self.assertNotEqual(m["gate"], "READY")
        self.assertEqual(m["error"], "PDF_OCR_REQUIRED")
        with self.assertRaises(ReaderError):
            svc.representation_bytes(m["run_id"])

    def test_existing_text_and_scan_routes(self):
        _, text = self.read(fixture(["text"]))
        self.assertEqual(text["coverage_kind"], "pages")
        _, scan = self.read(fixture(["scan"]))
        self.assertEqual(scan["coverage_kind"], "ocr_candidates")
