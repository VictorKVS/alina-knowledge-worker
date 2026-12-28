"""DR-15.02: synthetic RTF lexical profile controls."""
import copy
import hashlib
import http.client
import io
import json
from pathlib import Path
import tempfile
import threading
import unittest

from src.alina_reader.core import ReaderError
from src.alina_reader.rtf_text import extract_rtf, verify_rtf, MAX_SOURCE_BYTES
from src.alina_reader.service import ReaderService
from src.alina_reader.server import ReaderHTTPServer
from evals.reader.format_probe import FIXTURE, run_case


def doc(body):
    return b"{\\rtf1\\ansi " + body + b"}"


class RTFTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.svc=ReaderService(self.root/"store")

    def read(self,raw,hint="auto",svc=None):
        return (svc or self.svc).read(io.BytesIO(raw),len(raw),".rtf",hint)

    def accepted(self,raw):
        m=self.read(raw)
        self.assertEqual(m["gate"],"READY",m)
        r=json.loads(self.svc.representation_bytes(m["run_id"]))
        return m,r,"".join(b["raw_text"] for b in r["extraction"]["blocks"])

    def refused(self,raw,code,svc=None,hint="auto"):
        svc=svc or self.svc
        m=self.read(raw,hint,svc)
        self.assertNotEqual(m["gate"],"READY",m)
        self.assertEqual(m["error"],code,m)
        with self.assertRaises(ReaderError):
            svc.representation_bytes(m["run_id"])
        self.assertFalse((svc.root/m["run_id"]/"original.bin").exists())

    def test_gold_and_format_gate(self):
        gold=json.loads(FIXTURE.read_text(encoding="utf-8"))
        row=run_case("RTF",gold,self.root)
        self.assertEqual(row["status"],"PASS",row)
        self.assertTrue(row["rtf_unit_gate"])

    def test_ansi1251_raw_hex(self):
        m,r,t=self.accepted(b"{\\rtf1\\ansi\\ansicpg1251 "+ "Привет ".encode("cp1251")+br"\'ec\'e8\'f0\par}")
        self.assertEqual(t,"Привет мир\n")
        self.assertEqual(r["extraction"]["codepage"],1251)
        self.assertEqual(m["encoding"],"RTF_TEXT")

    def test_ansi1252_default_and_escaped(self):
        _,_,t=self.accepted(doc(br"caf\'e9 \{x\} \\ \~\_"))
        self.assertEqual(t,"café {x} \\ \u00a0\u2011")

    def test_unicode_surrogate_and_scoped_fallback(self):
        _,_,t=self.accepted(doc(br"\uc1\u1040?{\uc0\u1041}\u1042?\u-10179?\u-8704?"))
        self.assertEqual(t,"АБВ😀")

    def test_fallback_hex_and_escape(self):
        _,_,t=self.accepted(doc(br"\uc1\u1040\'3f\u1041\{"))
        self.assertEqual(t,"АБ")

    def test_paragraph_and_source_spans(self):
        raw=doc(br"First\par Second\line third\tab {\b bold}")
        m,r,t=self.accepted(raw)
        self.assertEqual(t,"First\nSecond\nthird\tbold")
        self.assertEqual(m["coverage_kind"],"units")
        self.assertIsNone(r["quality"]["byte_coverage"])
        b=r["extraction"]["blocks"]
        loc=b[0]["locator"]
        self.assertEqual(raw[loc["source_byte_start"]:loc["source_byte_end_exclusive"]],br"First\par ")
        self.assertEqual([x["locator"]["rtf_paragraph"] for x in b],[1,2])
        self.assertLessEqual(loc["source_byte_end_exclusive"],b[1]["locator"]["source_byte_start"])

    def test_source_crlf_and_blank_paragraph(self):
        _,_,t=self.accepted(doc(b"A\r\nB"+br"\par\par C"))
        self.assertEqual(t,"AB\n\nC")

    def test_complex_commands_refused(self):
        for body in [br"{\object data}",br"{\pict 123}",br"{\field text}",br"\bin3 abc",
                     br"{\*\unknown data}",br"{\fonttbl{\f0 Arial;}}Text",br"\f0 A",
                     br"\v hidden",br"\hex65",br"\symbol123"]:
            with self.subTest(body=body):
                self.refused(doc(body),"RTF_COMPLEX_CONTENT")

    def test_encoding_and_header(self):
        self.refused(b"not rtf","UNSUPPORTED_FORMAT")
        self.refused(b"{\\rtf10\\ansi x}","RTF_INVALID")
        self.refused(b"{\\rtf1 x}","RTF_INVALID")
        self.refused(b"{\\rtf1\\ansi\\ansicpg65001 x}","RTF_COMPLEX_CONTENT")
        self.refused(doc(br"x\ansicpg1251 y"),"RTF_COMPLEX_CONTENT")
        self.refused(doc(b"text"),"ENCODING_INVALID",hint="cp1251")

    def test_malformed_refused(self):
        for raw in [b"{\\rtf1\\ansi x",doc(b"x")+b"extra",doc(br"\'zz"),doc(br"\u1040}"),
                    doc(br"\par1"),doc(br"\u1040\par")]:
            with self.subTest(raw=raw):
                expected="RTF_COMPLEX_CONTENT" if b"\\u1040\\par" in raw else "RTF_INVALID"
                self.refused(raw,expected)

    def test_bad_unicode(self):
        for body in [br"\u0?",br"\u1?",br"\u-10179?x",br"\u-8704?",br"\u70000?",br"\'81"]:
            with self.subTest(body=body):
                self.refused(doc(body),"RTF_TEXT_INVALID")

    def test_empty_and_limits(self):
        self.refused(doc(br"\par"),"EMPTY_INPUT")
        svc=ReaderService(self.root/"tiny",max_chars=4)
        self.refused(doc(b"12345"),"LIMIT_EXCEEDED",svc)
        self.refused(doc(b"{"*65+b"x"+b"}"*65),"LIMIT_EXCEEDED")
        self.refused(doc(br"\b123456789 x"),"LIMIT_EXCEEDED")
        self.refused(doc(b"x"*(MAX_SOURCE_BYTES+1)),"LIMIT_EXCEEDED")

    def test_verify_repeat_mismatch(self):
        p=self.root/"original";p.write_bytes(doc(b"text"))
        a=extract_rtf(p);b=copy.deepcopy(a);b["blocks"][0]["raw_text"]="other"
        with self.assertRaisesRegex(ReaderError,"PROVENANCE_OR_COVERAGE_INVALID"):
            verify_rtf(p,a,b,hashlib.sha256(p.read_bytes()).hexdigest(),1000)

    def test_verify_locator_mismatch(self):
        p=self.root/"original";p.write_bytes(doc(b"text"))
        a=extract_rtf(p);a["blocks"][0]["locator"]["source_byte_start"]=99
        with self.assertRaisesRegex(ReaderError,"PROVENANCE_OR_COVERAGE_INVALID"):
            verify_rtf(p,a,a,hashlib.sha256(p.read_bytes()).hexdigest(),1000)

    def test_http_preview_export(self):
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
                if body is not None: h.update({"Content-Type":"application/octet-stream","X-File-Extension":".rtf"})
                c.request(method,path,body,h)
                r=c.getresponse()
                return r.status,r.read()
            finally:
                c.close()
        status,raw=request("POST","/api/reader/jobs",doc(br"First\par Second"))
        self.assertEqual(status,200)
        m=json.loads(raw)
        self.assertEqual(m["gate"],"READY",m)
        base="/api/reader/jobs/"+m["run_id"]
        status,raw=request("GET",base+"/preview")
        self.assertEqual(status,200)
        blocks=json.loads(raw)["blocks"]
        self.assertEqual([x["raw_text"] for x in blocks],["First\n","Second"])
        self.assertEqual(blocks[1]["locator"]["rtf_paragraph"],2)
        status,raw=request("GET",base+"/export")
        self.assertEqual(status,200)
        self.assertEqual(hashlib.sha256(raw).hexdigest(),m["receipt"]["representation_sha256"])
        self.assertEqual(request("GET",base+"/export",auth=False)[0],403)
