"""DR-07.02 restricted regional OCR; no recognition accuracy claim."""
import copy
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from src.alina_reader.core import ReaderError
from src.alina_reader.pdf_text import extract_pdf
from src.alina_reader.ocr import extract_ocr
from src.alina_reader.pdf_mixed import extract_mixed
from src.alina_reader.pdf_regions import extract_regions, verify_regions
from src.alina_reader.service import ReaderService


def fixture(kind="valid"):
    out = io.BytesIO()
    c = canvas.Canvas(out, pagesize=(300,300), invariant=1)
    if kind!="scan":
        c.drawString(20,260,"Digital text")
    if kind!="text":
        with Image.new("RGB",(200,100),"white") as im:
            c.drawImage(ImageReader(im),20,220 if kind=="overlap" else 40,width=200,height=100 if kind!="overlap" else 70)
            if kind=="multiple":
                c.drawImage(ImageReader(im),20,10,width=50,height=20)
    if kind=="annotation":
        c.linkURL("https://example.invalid",(20,20,60,30))
    c.showPage()
    if kind=="multipage":
        c.drawString(20,260,"Second page")
    c.save()
    return out.getvalue()


class PDFRegionTests(unittest.TestCase):
    def setUp(self):
        tmp=tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path=Path(tmp.name)/"region.pdf"
        self.path.write_bytes(fixture())
        engine=patch("src.alina_reader.ocr.get_engine",return_value=("mock","test"))
        recognize=patch("src.alina_reader.ocr.recognize_image",return_value=[("Scan S = 5\n",[10,10,100,40],99.0)])
        self.engine=engine.start()
        self.ocr=recognize.start()
        self.addCleanup(engine.stop)
        self.addCleanup(recognize.stop)

    def verify(self,p,other=None):
        return verify_regions(self.path,p,p if other is None else other,p["input_sha256"],10000)

    def test_isolated_crop_and_original_order(self):
        def read(im,engine):
            self.assertEqual(im.size,(600,300))
            return [("Scan S = 5\n",[10,10,100,40],99.0)]
        self.ocr.side_effect=read
        p=extract_regions(self.path)
        self.assertEqual([x["raw_text"] for x in p["blocks"]],["Digital text\n","Scan S = 5\n"])
        self.assertEqual(p["region_bbox_pixels"],[60,480,660,780])
        self.assertEqual(p["blocks"][1]["locator"]["bbox_pixels"],[70,490,160,520])
        self.assertEqual(self.verify(p)["knowledge_handoff"],"BLOCKED")

    def rejected(self,kind):
        self.path.write_bytes(fixture(kind))
        with self.assertRaises(ReaderError):
            extract_regions(self.path)
        self.ocr.assert_not_called()

    def test_overlap_refused(self): self.rejected("overlap")
    def test_multiple_images_refused(self): self.rejected("multiple")
    def test_annotation_refused(self): self.rejected("annotation")
    def test_pure_text_refused(self): self.rejected("text")
    def test_pure_scan_refused(self): self.rejected("scan")
    def test_multiple_pages_refused(self): self.rejected("multipage")

    def test_locator_outside_region_refused(self):
        p=extract_regions(self.path)
        p["blocks"][1]["locator"]["bbox_pixels"]=[0,0,10,20]
        with self.assertRaises(ReaderError): self.verify(p)

    def test_repeat_mismatch_refused(self):
        p=extract_regions(self.path)
        other=copy.deepcopy(p)
        other["blocks"][1]["raw_text"]="Scan 5 = 5\n"
        with self.assertRaises(ReaderError): self.verify(p,other)

    def test_source_change_refused(self):
        p=extract_regions(self.path)
        with self.path.open("ab") as f: f.write(b"x")
        with self.assertRaises(ReaderError): self.verify(p)

    def test_dispatch_candidate_only(self):
        svc=ReaderService(self.path.parent/"store")
        def worker(source,result,hint,fmt):
            result.write_bytes(b"{}")
            if fmt=="pdf": return extract_pdf(source,hint)
            if fmt=="ocr-pdf": return extract_ocr(source,"pdf",hint)
            if fmt=="mixed-pdf": return extract_mixed(source,hint)
            if fmt=="region-pdf": return extract_regions(source,hint)
            self.fail(fmt)
        raw=self.path.read_bytes()
        with patch.object(svc,"_run_worker",side_effect=worker):
            m=svc.read(io.BytesIO(raw),len(raw),".pdf","auto")
        self.assertEqual(m["gate"],"READY",m)
        self.assertEqual(m["coverage_kind"],"region_pdf_candidates")
        self.assertEqual(m["knowledge_handoff"],"BLOCKED")
        self.assertEqual(self.ocr.call_count,2)
