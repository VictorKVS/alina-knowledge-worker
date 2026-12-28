"""DR-07 synthetic positive and negative checks; no real user PDFs."""
import hashlib
import http.client
import threading
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from reportlab.pdfgen import canvas
from pypdf import PdfReader, PdfWriter

from evals.reader.format_probe import generate, FIXTURE
from src.alina_reader.pdf_text import extract_pdf, verify_pdf
from src.alina_reader.service import ReaderService
from src.alina_reader.server import ReaderHTTPServer
from src.alina_reader.core import ReaderError


def multi_page(lines):
    out=io.BytesIO()
    c=canvas.Canvas(out,invariant=1)
    for line in lines:
        if line:
            c.drawString(35,750,line)
        c.showPage()
    c.save()
    return out.getvalue()


class PDFTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.svc=ReaderService(self.root/"store")
        self.gold=json.loads(FIXTURE.read_text(encoding="utf-8"))["text"]

    def read(self,raw,hint="auto",svc=None):
        return (svc or self.svc).read(io.BytesIO(raw),len(raw),".pdf",hint)

    def refused(self,raw,code,hint="auto",svc=None):
        svc=svc or self.svc
        m=self.read(raw,hint,svc)
        self.assertNotEqual(m["gate"],"READY",m)
        self.assertEqual(m["error"],code,m)
        self.assertFalse((svc.root/m["run_id"]/"original.bin").exists())
        self.assertFalse(any(svc.root.glob(".stage-*")))
        with self.assertRaises(ReaderError):
            svc.representation_bytes(m["run_id"])

    def test_gold_exact(self):
        raw=generate("PDF_TEXT",self.gold)
        m=self.read(raw)
        self.assertEqual(m["gate"],"READY",m)
        self.assertEqual(m["pages"],1)
        self.assertEqual(m["coverage_kind"],"pages")
        self.assertEqual((self.svc.root/m["run_id"]/"original.bin").read_bytes(),raw)
        rep=json.loads(self.svc.representation_bytes(m["run_id"]))
        self.assertEqual("".join(b["raw_text"] for b in rep["extraction"]["blocks"]),self.gold)
        self.assertIsNone(rep["quality"]["byte_coverage"])
        self.assertIsNone(rep["quality"]["roundtrip_sha256_match"])
        self.assertTrue(rep["quality"]["repeat_extraction_match"])
        self.assertEqual(rep["quality"]["page_coverage"],1)
        self.assertEqual(rep["extraction"]["blocks"][0]["locator"]["page"],1)

    def test_two_pages(self):
        m=self.read(multi_page(["PAGE ONE","PAGE TWO"]))
        self.assertEqual(m["gate"],"READY",m)
        self.assertEqual(m["pages"],2)
        b=self.svc.preview(m["run_id"],0)["blocks"]
        self.assertEqual([(x["locator"]["page"],x["raw_text"].strip()) for x in b],[(1,"PAGE ONE"),(2,"PAGE TWO")])
        self.assertEqual([x["locator"]["char_start"] for x in b],[0,0])

    def test_scan_text_layer_refused(self):
        path=self.root/"scan.pdf";path.write_bytes(generate("PDF_SCAN",self.gold))
        with self.assertRaises(ReaderError) as cm:
            extract_pdf(path)
        self.assertEqual(cm.exception.code,"PDF_OCR_REQUIRED")

    def test_blank_page_refuses_whole_document(self):
        self.refused(multi_page(["Page 1",""]),"PDF_OCR_REQUIRED")

    def test_encrypted_refused(self):
        writer=PdfWriter()
        writer.append(PdfReader(io.BytesIO(multi_page(["SECRET"]))))
        writer.encrypt("test-password")
        out=io.BytesIO();writer.write(out)
        self.refused(out.getvalue(),"PDF_ENCRYPTED")

    def test_invalid_pdf(self):
        self.refused(b"%PDF-1.7\ntruncated","PDF_INVALID")

    def test_wrong_hint(self):
        self.refused(multi_page(["ONE"]),"ENCODING_INVALID","cp1251")

    def test_char_limit(self):
        self.refused(multi_page(["TOO LONG"]),"LIMIT_EXCEEDED",svc=ReaderService(self.root/"small",max_chars=3))

    def test_page_limit(self):
        self.refused(multi_page(["page"]*301),"LIMIT_EXCEEDED")

    def test_annotation(self):
        out=io.BytesIO();c=canvas.Canvas(out)
        c.drawString(35,750,"LINK")
        c.linkURL("https://example.invalid", (35,720,100,750))
        c.save()
        self.refused(out.getvalue(),"PDF_COMPLEX_CONTENT")

    def test_repeat_mismatch(self):
        work=self.svc._run_worker
        def tamper(*args):
            payload=work(*args)
            if args[1].name=="worker-repeat.json":
                payload["blocks"][0]["raw_text"]="changed"
            return payload
        with patch.object(self.svc,"_run_worker",side_effect=tamper):
            self.refused(multi_page(["PAGE"]),"PROVENANCE_OR_COVERAGE_INVALID")

    def test_page_locator_tamper(self):
        p=self.root/"p.pdf";p.write_bytes(multi_page(["PAGE"]))
        a=extract_pdf(p);a["blocks"][0]["locator"]["page"]=2
        with self.assertRaises(ReaderError):
            verify_pdf(p,a,a,hashlib.sha256(p.read_bytes()).hexdigest(),5000000)

    def test_decoded_content_budget(self):
        p=self.root/"p.pdf";p.write_bytes(multi_page(["PAGE"]))
        with patch("src.alina_reader.pdf_text.MAX_PAGE_CONTENT_BYTES",1):
            with self.assertRaises(ReaderError) as cm:
                extract_pdf(p)
        self.assertEqual(cm.exception.code,"LIMIT_EXCEEDED")

    def test_http_pdf_upload_preview_export(self):
        server=ReaderHTTPServer(0,self.svc)
        thread=threading.Thread(target=server.serve_forever,kwargs={"poll_interval":.02},daemon=True)
        thread.start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        def request(method,path,body=None,auth=True):
            c=http.client.HTTPConnection("127.0.0.1",server.server_port,timeout=10)
            try:
                h={"Origin":server.origin}
                if auth: h["X-Alina-Reader-Token"]=server.token
                if body is not None: h.update({"Content-Type":"application/octet-stream","X-File-Extension":".pdf"})
                c.request(method,path,body,h)
                r=c.getresponse()
                return r.status,r.read()
            finally:
                c.close()
        status,raw=request("POST","/api/reader/jobs",generate("PDF_TEXT",self.gold))
        self.assertEqual(status,200)
        m=json.loads(raw)
        self.assertEqual(m["gate"],"READY",m)
        base="/api/reader/jobs/"+m["run_id"]
        status,raw=request("GET",base+"/preview")
        self.assertEqual(status,200)
        self.assertEqual(json.loads(raw)["blocks"][0]["locator"]["page"],1)
        status,raw=request("GET",base+"/export")
        self.assertEqual(status,200)
        self.assertEqual(hashlib.sha256(raw).hexdigest(),m["receipt"]["representation_sha256"])
        self.assertEqual(request("GET",base+"/export",auth=False)[0],403)
