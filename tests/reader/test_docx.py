"""DR-08 synthetic package and structural tests."""
import io
import json
import hashlib
import http.client
import threading
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile
from xml.etree import ElementTree as ET

from evals.reader.format_probe import generate, FIXTURE, archive
from src.alina_reader.docx_text import extract_docx, verify_docx, W, PART
from src.alina_reader.service import ReaderService
from src.alina_reader.server import ReaderHTTPServer
from src.alina_reader.core import ReaderError


def fixture(body, extras=None):
    raw=generate("DOCX","base\n")
    with ZipFile(io.BytesIO(raw)) as z:
        files={n:z.read(n) for n in z.namelist()}
    files[PART]=('<w:document xmlns:w="'+W[1:-1]+'"><w:body>'+body+'</w:body></w:document>').encode()
    files.update(extras or {})
    return archive(files)


def para(t):
    return '<w:p><w:r><w:t>'+t+'</w:t></w:r></w:p>'


def table():
    return '<w:tbl><w:tblGrid><w:gridCol/><w:gridCol/></w:tblGrid>'+''.join(
        '<w:tr>'+''.join('<w:tc>'+para(v)+'</w:tc>' for v in row)+'</w:tr>'
        for row in (("Control","Value"),("ACL","Denied")))+'</w:tbl>'


class DOCXTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.svc=ReaderService(self.root/"store")
        self.gold=json.loads(FIXTURE.read_text(encoding="utf-8"))["text"]

    def read(self,raw,hint="auto",svc=None):
        return (svc or self.svc).read(io.BytesIO(raw),len(raw),".docx",hint)

    def rejected(self,raw,code,hint="auto",svc=None):
        svc=svc or self.svc
        m=self.read(raw,hint,svc)
        self.assertNotEqual(m["gate"],"READY",m)
        self.assertEqual(m["error"],code,m)
        self.assertFalse((svc.root/m["run_id"]/"original.bin").exists())
        self.assertFalse(any(svc.root.glob(".stage-*")))
        with self.assertRaises(ReaderError):
            svc.representation_bytes(m["run_id"])

    def test_gold_exact(self):
        raw=generate("DOCX",self.gold);m=self.read(raw)
        self.assertEqual(m["gate"],"READY",m)
        self.assertEqual(m["units"],7)
        self.assertEqual(m["coverage_kind"],"units")
        self.assertEqual((self.svc.root/m["run_id"]/"original.bin").read_bytes(),raw)
        rep=json.loads(self.svc.representation_bytes(m["run_id"]))
        self.assertEqual("".join(b["raw_text"] for b in rep["extraction"]["blocks"]),self.gold)
        self.assertEqual(rep["quality"]["unit_coverage"],1)
        self.assertIsNone(rep["quality"]["byte_coverage"])
        self.assertTrue(rep["quality"]["repeat_extraction_match"])

    def test_table_order_and_coordinates(self):
        m=self.read(fixture(para("Before")+table()+para("After")))
        self.assertEqual(m["gate"],"READY",m)
        b=self.svc.preview(m["run_id"],0)["blocks"]
        self.assertEqual([x["raw_text"].strip() for x in b],["Before","Control","Value","ACL","Denied","After"])
        self.assertEqual([(x["locator"]["row"],x["locator"]["column"]) for x in b[1:5]],[(1,1),(1,2),(2,1),(2,2)])
        self.assertTrue(all(x["locator"]["table"]==1 for x in b[1:5]))
        self.assertEqual([x["locator"]["body_index"] for x in b],[1,2,2,2,2,3])

    def test_heading_style(self):
        m=self.read(fixture('<w:p><w:pPr><w:pStyle w:val="Heading2"/></w:pPr><w:r><w:t>Header</w:t></w:r></w:p>'))
        self.assertEqual(m["gate"],"READY")
        loc=self.svc.preview(m["run_id"],0)["blocks"][0]["locator"]
        self.assertEqual((loc["style_id"],loc["heading_candidate"]),("Heading2",2))

    def test_tabs_breaks_empty_paragraph(self):
        m=self.read(fixture('<w:p><w:r><w:t>A</w:t><w:tab/><w:t>B</w:t><w:br/><w:t>C</w:t></w:r></w:p><w:p/>'))
        self.assertEqual(m["gate"],"READY",m)
        self.assertEqual([b["raw_text"] for b in self.svc.preview(m["run_id"],0)["blocks"]],["A\tB\nC\n","\n"])

    def test_merged_cells_rejected(self):
        self.rejected(fixture(table().replace("<w:tc>","<w:tc><w:tcPr><w:gridSpan w:val='2'/></w:tcPr>",1)),"DOCX_COMPLEX_CONTENT")

    def test_numbering_rejected(self):
        self.rejected(fixture('<w:p><w:pPr><w:numPr><w:numId w:val="1"/></w:numPr></w:pPr><w:r><w:t>item</w:t></w:r></w:p>'),"DOCX_COMPLEX_CONTENT")

    def test_footnote_ref_rejected(self):
        self.rejected(fixture('<w:p><w:r><w:t>note</w:t><w:footnoteReference w:id="1"/></w:r></w:p>'),"DOCX_COMPLEX_CONTENT")

    def test_external_relationship_rejected(self):
        rel=b'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId7" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink" Target="https://example.invalid" TargetMode="External"/></Relationships>'
        self.rejected(fixture(para("Link"),{"word/_rels/document.xml.rels":rel}),"DOCX_COMPLEX_CONTENT")

    def test_macro_part_rejected(self):
        self.rejected(fixture(para("X"),{"word/vbaProject.bin":b"synthetic"}),"DOCX_COMPLEX_CONTENT")

    def test_dtd_rejected(self):
        raw=b'<!DOCTYPE w:document [<!ENTITY x "bad">]><w:document xmlns:w="'+W[1:-1].encode()+b'"><w:body><w:p><w:r><w:t>&x;</w:t></w:r></w:p></w:body></w:document>'
        self.rejected(fixture(para("X"),{PART:raw}),"DOCX_INVALID")

    def test_bad_zip(self):
        self.rejected(b"PK\x03\x04bad","DOCX_INVALID")

    def test_wrong_extension_content(self):
        self.rejected(b"not zip","UNSUPPORTED_FORMAT")

    def test_character_limit(self):
        self.rejected(fixture(para("TOO LONG")),"LIMIT_EXCEEDED",svc=ReaderService(self.root/"small",max_chars=3))

    def test_expanded_size_limit(self):
        p=self.root/"p.docx";p.write_bytes(fixture(para("A")))
        with patch("src.alina_reader.docx_text.MAX_EXPANDED",1):
            with self.assertRaises(ReaderError) as cm:
                extract_docx(p)
        self.assertEqual(cm.exception.code,"LIMIT_EXCEEDED")

    def test_repeat_mismatch(self):
        work=self.svc._run_worker
        def tamper(*args):
            payload=work(*args)
            if args[1].name=="worker-repeat.json":
                payload["blocks"][0]["raw_text"]="changed"
            return payload
        with patch.object(self.svc,"_run_worker",side_effect=tamper):
            self.rejected(fixture(para("one")),"PROVENANCE_OR_COVERAGE_INVALID")

    def test_locator_mismatch(self):
        p=self.root/"p.docx";p.write_bytes(fixture(table()))
        a=extract_docx(p);a["blocks"][0]["locator"]["column"]=99
        with self.assertRaises(ReaderError):
            verify_docx(p,a,a,hashlib.sha256(p.read_bytes()).hexdigest(),5000000)

    def test_realistic_package_without_new_dependency(self):
        # Standard metadata parts are permitted, arbitrary extra content is not.
        m=self.read(fixture(para("X"),{"word/styles.xml":b"<styles/>","docProps/core.xml":b"<core/>"}))
        self.assertEqual(m["gate"],"READY",m)


    def test_http_docx_table_preview_export(self):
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
                if body is not None: h.update({"Content-Type":"application/octet-stream","X-File-Extension":".docx"})
                c.request(method,path,body,h)
                r=c.getresponse()
                return r.status,r.read()
            finally:
                c.close()
        status,raw=request("POST","/api/reader/jobs",fixture(table()))
        self.assertEqual(status,200)
        m=json.loads(raw);self.assertEqual(m["gate"],"READY",m)
        base="/api/reader/jobs/"+m["run_id"]
        status,raw=request("GET",base+"/preview")
        self.assertEqual(status,200)
        b=json.loads(raw)["blocks"]
        self.assertEqual([x["raw_text"].strip() for x in b],["Control","Value","ACL","Denied"])
        self.assertEqual((b[3]["locator"]["row"],b[3]["locator"]["column"]),(2,2))
        status,raw=request("GET",base+"/export")
        self.assertEqual(status,200)
        self.assertEqual(hashlib.sha256(raw).hexdigest(),m["receipt"]["representation_sha256"])
        self.assertEqual(request("GET",base+"/export",auth=False)[0],403)

    def test_multiple_paragraphs_and_tables(self):
        t=table().replace(para("Control"),para("Control")+para("Subheading"))
        m=self.read(fixture(t+para("Between")+table()))
        self.assertEqual(m["gate"],"READY")
        b=self.svc.preview(m["run_id"],0)["blocks"]
        self.assertEqual([x["locator"]["paragraph"] for x in b[:2]],[1,2])
        self.assertEqual(b[-1]["locator"]["table"],2)
