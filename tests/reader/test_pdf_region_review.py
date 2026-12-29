"""DR-09.07D: region review preserves digital extraction, draft and original."""
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image

from test_pdf_regions import fixture
from src.alina_reader.core import ReaderError, canonical_bytes
from src.alina_reader.ocr import extract_ocr
from src.alina_reader.pdf_text import extract_pdf
from src.alina_reader.pdf_mixed import extract_mixed
from src.alina_reader.pdf_regions import extract_regions, region_raster, SCOPE
from src.alina_reader.pdf_ocr_review import prepare, approve, REGION_SCHEMA, digest
from src.alina_reader.pdf_review_ui import ReviewSession, create_from_pdf, create_region_demo


class PDFRegionReviewTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root=Path(tmp.name)
        self.source=self.root/"source.pdf"
        self.source.write_bytes(fixture())
        engine=patch("src.alina_reader.ocr.get_engine",return_value=("mock","test"))
        recognize=patch("src.alina_reader.ocr.recognize_image",return_value=[("Scan 5 = 5\n",[10,10,100,40],99.0)])
        self.engine=engine.start()
        self.ocr=recognize.start()
        self.addCleanup(engine.stop)
        self.addCleanup(recognize.stop)
        def worker(service,source,result,hint,fmt):
            result.write_bytes(b"{}")
            if fmt=="pdf": return extract_pdf(source,hint)
            if fmt=="ocr-pdf": return extract_ocr(source,"pdf",hint)
            if fmt=="mixed-pdf": return extract_mixed(source,hint)
            if fmt=="region-pdf": return extract_regions(source,hint)
            self.fail(fmt)
        with patch("src.alina_reader.service.ReaderService._run_worker",worker):
            self.job=create_from_pdf(self.source,self.root/"workspace")
        self.out=self.root/"review"

    def test_prepare_separates_digital_and_region(self):
        m=prepare(self.job,self.out)
        self.assertEqual(m["schema"],REGION_SCHEMA)
        self.assertEqual(m["source_scope"],SCOPE)
        p=m["pages"][0]
        self.assertEqual(p["region_bbox_pixels"],[60,480,660,780])
        self.assertEqual((self.out/p["digital"]).read_text(),"Digital text\n")
        self.assertEqual((self.out/p["draft"]).read_text(),"Scan 5 = 5\n")
        with Image.open(self.out/p["image"]) as image:
            self.assertEqual(image.size,(900,900))
        self.assertEqual(self.ocr.call_count,2)

    def test_review_only_region_and_blocks_handoff(self):
        s=ReviewSession(self.job,self.out)
        self.assertEqual(s.digital_texts,{1:"Digital text\n"})
        s.edit(1,"Scan S = 5\nOmitted line\n")
        s.confirm(1)
        result=s.submit("owner")
        p=result["pages"][0]
        self.assertEqual(p["digital_text"],"Digital text\n")
        self.assertEqual(p["reviewed_text"],"Scan S = 5\nOmitted line\n")
        self.assertEqual(p["reviewed_text_scope"],"OCR_REGION_ONLY")
        self.assertEqual(p["corrected_line_locators"],"NOT_ASSIGNED")
        self.assertEqual(result["status"],"HUMAN_ATTESTED")
        self.assertEqual(result["knowledge_handoff"],"BLOCKED")
        self.assertEqual(result["recognition_accuracy"],"NOT_ASSESSED")
        self.assertEqual(result["qualification"],"NOT_PERFORMED")
        self.assertEqual(self.ocr.call_count,2)
        self.assertEqual((self.out/"page-001-region-draft.txt").read_text(),"Scan 5 = 5\n")

    def test_edit_revokes_confirmation(self):
        s=ReviewSession(self.job,self.out)
        s.confirm(1)
        s.edit(1,"Different\n")
        self.assertFalse(s.ready)
        with self.assertRaises(ReaderError): s.submit("owner")

    def mutate_and_refuse(self,name):
        prepare(self.job,self.out)
        f=self.out/name
        f.write_bytes(f.read_bytes()+b"x")
        with self.assertRaises((ReaderError,ValueError)): approve(self.job,self.out,[1],"owner")
        self.assertFalse((self.out/"approval.json").exists())

    def test_digital_mutation_refused(self): self.mutate_and_refuse("page-001-digital.txt")
    def test_draft_mutation_refused(self): self.mutate_and_refuse("page-001-region-draft.txt")
    def test_image_mutation_refused(self): self.mutate_and_refuse("page-001.png")

    def test_manifest_region_tamper_refused(self):
        m=prepare(self.job,self.out)
        m["pages"][0]["region_bbox_pixels"][0]+=1
        (self.out/"manifest.json").write_bytes(canonical_bytes(m))
        with self.assertRaises(ReaderError): approve(self.job,self.out,[1],"owner")

    def test_missing_confirmation_refused(self):
        prepare(self.job,self.out)
        with self.assertRaises(ReaderError): approve(self.job,self.out,[],"owner")

    def test_source_geometry_rechecked_even_if_receipt_rehashed(self):
        rp=self.job/"representation.json"
        rep=json.loads(rp.read_bytes())
        rep["extraction"]["region_bbox_pixels"][0]-=1
        raw=canonical_bytes(rep)
        rp.write_bytes(raw)
        receipt_path=self.job/"receipt.json"
        receipt=json.loads(receipt_path.read_bytes())
        receipt["representation_sha256"]=digest(raw)
        receipt_path.write_bytes(canonical_bytes(receipt))
        meta_path=self.job/"run.json"
        meta=json.loads(meta_path.read_bytes())
        meta["receipt"]=receipt
        meta_path.write_bytes(canonical_bytes(meta))
        with self.assertRaises(ReaderError): prepare(self.job,self.out)
        self.assertFalse(self.out.exists())

    def test_region_demo_geometry(self):
        p=create_region_demo(self.root)
        with region_raster(p) as (text,_,box,image):
            self.assertIn("ALINA digital text",text)
            self.assertEqual(box,[60,480,840,780])
            self.assertEqual(image.size,(900,900))

    def test_no_ocr_during_reprepare_or_approve(self):
        self.engine.side_effect=AssertionError("OCR must not run")
        self.ocr.side_effect=AssertionError("OCR must not run")
        prepare(self.job,self.out)
        self.assertEqual(approve(self.job,self.out,[1],"owner")["knowledge_handoff"],"BLOCKED")

    def test_review_pixel_limit(self):
        with patch("src.alina_reader.pdf_ocr_review.MAX_TOTAL_PIXELS",500000):
            with self.assertRaises(ReaderError): prepare(self.job,self.out)
        self.assertFalse(self.out.exists())
