"""DR-07.01 GOLD-001 split-page format and parent gate contract."""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from evals.reader.format_probe import CASES, FIXTURE, digest, generate
from evals.reader.run_report import classify_formats
from src.alina_reader.pdf_mixed import classify


class PDFMixedFormatTests(unittest.TestCase):
    def test_gold_fixture_separate_page_routes(self):
        gold = json.loads(FIXTURE.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "mixed.pdf"
            p.write_bytes(generate("PDF_MIXED", gold["text"]))
            routes, _ = classify(p)
        self.assertEqual([r[0] for r in routes], ["TEXT_LAYER", "OCR_CANDIDATE"])
        self.assertEqual(routes[0][1].splitlines(), gold["critical_lines"][:4])

    def test_parent_requires_mixed_route_and_ocr_gate(self):
        gold = json.loads(FIXTURE.read_text(encoding="utf-8"))
        rows = [{"id": x, "status": "BLOCKED"} for x in CASES]
        row = next(r for r in rows if r["id"] == "PDF_MIXED")
        row.update(status="PASS", generation="PASS", gate="READY", source_sha_match=True,
                   comparison={"normalized_equal": True, "missing_line_ids": [],
                               "critical_lines_found": len(gold["critical_lines"])},
                   ocr_gate=True, mixed_page_gate=True, page_routes=["TEXT_LAYER", "OCR_CANDIDATE"],
                   cer=0, wer=0, ocr_languages="rus+eng")
        report = {"profile": "DR-QA-FORMAT-001", "fixture_sha256": digest(FIXTURE.read_bytes()),
                  "canonical_utf8_sha256": digest(gold["text"].encode("utf-8")), "rows": rows}
        self.assertEqual(classify_formats(report, 2)["status"], "BLOCKED")
        for key, value in (("ocr_gate", False), ("mixed_page_gate", False),
                           ("page_routes", ["OCR_CANDIDATE", "TEXT_LAYER"]), ("cer", .01), ("wer", .01)):
            broken = copy.deepcopy(report)
            next(r for r in broken["rows"] if r["id"] == "PDF_MIXED")[key] = value
            self.assertEqual(classify_formats(broken, 2)["status"], "ERROR")
