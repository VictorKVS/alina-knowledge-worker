"""DR-15.01 synthetic acceptance and negative tests."""
import copy
import hashlib
import io
import json
from pathlib import Path
import tempfile
import unittest

from src.alina_reader.core import ReaderError
from src.alina_reader.html_text import extract_html, verify_html
from src.alina_reader.service import ReaderService
from evals.reader.format_probe import FIXTURE, run_case


def doc(body):
    return ('<!doctype html><html lang="ru"><meta charset="utf-8"><body>'+body+'</body></html>').encode()


class HTMLTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.svc = ReaderService(self.root/"store")

    def read(self, raw, ext=".html", hint="auto", svc=None):
        return (svc or self.svc).read(io.BytesIO(raw),len(raw),ext,hint)

    def rejected(self, raw, code, svc=None):
        svc = svc or self.svc
        m = self.read(raw, svc=svc)
        self.assertNotEqual(m["gate"],"READY",m)
        self.assertEqual(m["error"],code,m)
        with self.assertRaises(ReaderError):
            svc.representation_bytes(m["run_id"])
        self.assertFalse((svc.root/m["run_id"]/"original.bin").exists())

    def test_gold_and_format_gate(self):
        gold=json.loads(FIXTURE.read_text(encoding="utf-8"))
        row=run_case("HTML",gold,self.root)
        self.assertEqual(row["status"],"PASS",row)
        self.assertTrue(row["html_unit_gate"])

    def test_structure_entities_and_htm(self):
        m=self.read(doc("<h1>Заголовок</h1>\n<p>S &amp; 5 <strong>&lt; $</strong><br>строка</p><ul><li>Первый</li><li>Второй</li></ul>"),".htm")
        self.assertEqual(m["gate"],"READY",m)
        r=json.loads(self.svc.representation_bytes(m["run_id"]))
        b=r["extraction"]["blocks"]
        self.assertEqual([x["raw_text"] for x in b],["Заголовок\n","S & 5 < $\nстрока\n","Первый\n","Второй\n"])
        self.assertEqual([x["locator"]["html_tag"] for x in b],["h1","p","li","li"])
        self.assertEqual(b[1]["locator"]["source_line"],2)
        self.assertEqual(b[1]["locator"]["source_column"],1)
        self.assertEqual(m["coverage_kind"],"units")
        self.assertIsNone(r["quality"]["byte_coverage"])

    def test_title_and_pre(self):
        m=self.read(b"<!doctype html><html><head><title>Title</title></head><body><pre>A  B</pre></body></html>")
        self.assertEqual(m["gate"],"READY",m)
        self.assertEqual([b["raw_text"] for b in self.svc.preview(m["run_id"],0)["blocks"]],["Title\n","A  B\n"])

    def test_explicit_cp1251(self):
        raw='<html><meta charset="windows-1251"><body><p>Текст</p></body></html>'.encode("cp1251")
        m=self.read(raw,hint="cp1251")
        self.assertEqual(m["gate"],"READY",m)
        self.assertEqual(m["encoding"],"cp1251")

    def test_encoding_conflict(self):
        self.rejected(b'<html><meta charset="windows-1251"><body><p>text</p></body></html>',"ENCODING_CONFLICT")

    def test_active_content_refused(self):
        for content in ['<script>alert(1)</script><p>text</p>','<p onclick="x()">text</p>',
                        '<iframe src="http://example.test/"></iframe>','<p style="display:none">hidden</p>',
                        '<p><img src="http://example.test/a"></p>','<p><a href="x">link</a></p>']:
            with self.subTest(content=content):
                self.rejected(doc(content),"HTML_COMPLEX_CONTENT")

    def test_complex_and_unwrapped_refused(self):
        for content in ['<table><tr><td>value</td></tr></table>','loose text<p>text</p>','<ul><li>one<ul><li>nested</li></ul></li></ul>']:
            with self.subTest(content=content):
                self.rejected(doc(content),"HTML_COMPLEX_CONTENT")

    def test_malformed_refused(self):
        self.rejected(doc("<p>text</h1>"),"HTML_INVALID")
        self.rejected(b"<html><body><p>text</p>","HTML_INVALID")

    def test_binary_or_invalid_text(self):
        self.rejected(b"%PDF-1.7","UNSUPPORTED_FORMAT")
        for content in ["<p>&#0;</p>","<p>x&#1;y</p>","<p>&undefinedEntity;</p>","<p>&#xD800;</p>"]:
            self.rejected(doc(content),"HTML_TEXT_INVALID")

    def test_title_not_body(self):
        self.rejected(b"<html><head><title>Title</title></head></html>","HTML_INVALID")
        self.rejected(b"<html><head><title>Title</title></head><body></body></html>","EMPTY_INPUT")

    def test_limits(self):
        svc=ReaderService(self.root/"small",max_chars=5)
        self.rejected(doc("<p>abcdef</p>"),"LIMIT_EXCEEDED",svc)
        self.rejected(doc("<div>"*65+"<p>x</p>"+"</div>"*65),"LIMIT_EXCEEDED")

    def test_empty(self):
        self.rejected(doc("<p>   </p>"),"EMPTY_INPUT")

    def test_verifier_repeated_mismatch(self):
        p=self.root/"source";p.write_bytes(doc("<p>text</p>"))
        a=extract_html(p);b=copy.deepcopy(a);b["blocks"][0]["raw_text"]="changed"
        with self.assertRaisesRegex(ReaderError,"PROVENANCE_OR_COVERAGE_INVALID"):
            verify_html(p,a,b,hashlib.sha256(p.read_bytes()).hexdigest(),1000)

    def test_verifier_locator_tamper(self):
        p=self.root/"source";p.write_bytes(doc("<p>text</p>"))
        a=extract_html(p);a["blocks"][0]["locator"]["source_line"]=999
        with self.assertRaisesRegex(ReaderError,"PROVENANCE_OR_COVERAGE_INVALID"):
            verify_html(p,a,a,hashlib.sha256(p.read_bytes()).hexdigest(),1000)
