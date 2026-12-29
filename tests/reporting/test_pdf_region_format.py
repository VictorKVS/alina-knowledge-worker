"""DR-07.02 regional format fixture and strict parent gate."""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from evals.reader.format_probe import CASES, FIXTURE, digest, generate
from evals.reader.run_report import classify_formats
from src.alina_reader.pdf_regions import extract_regions

class PDFRegionFormatTests(unittest.TestCase):
    def test_gold_fixture_separate_region(self):
        gold=json.loads(FIXTURE.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"region.pdf"
            p.write_bytes(generate("PDF_REGION",gold["text"]))
            with patch("src.alina_reader.ocr.get_engine",return_value=("mock","test")),patch("src.alina_reader.ocr.recognize_image",return_value=[("Scan\n",[1,2,30,40],99.0)]):
                result=extract_regions(p)
        n=result["digital_blocks"]
        self.assertEqual("".join(b["raw_text"] for b in result["blocks"][:n]).splitlines(),gold["critical_lines"][:4])
        self.assertEqual(result["page_count"],1)

    def test_parent_requires_region_and_ocr_gate(self):
        gold=json.loads(FIXTURE.read_text(encoding="utf-8"))
        rows=[{"id":x,"status":"BLOCKED"} for x in CASES]
        row=next(r for r in rows if r["id"]=="PDF_REGION")
        row.update(status="PASS",generation="PASS",gate="READY",source_sha_match=True,
                   comparison={"normalized_equal":True,"missing_line_ids":[],"critical_lines_found":len(gold["critical_lines"])},
                   ocr_gate=True,region_gate=True,cer=0,wer=0,ocr_languages="rus+eng")
        report={"profile":"DR-QA-FORMAT-001","fixture_sha256":digest(FIXTURE.read_bytes()),
                "canonical_utf8_sha256":digest(gold["text"].encode("utf-8")),"rows":rows}
        self.assertEqual(classify_formats(report,2)["status"],"BLOCKED")
        for key,value in (("ocr_gate",False),("region_gate",False),("cer",.01),("wer",.01)):
            broken=copy.deepcopy(report)
            next(r for r in broken["rows"] if r["id"]=="PDF_REGION")[key]=value
            self.assertEqual(classify_formats(broken,2)["status"],"ERROR")
