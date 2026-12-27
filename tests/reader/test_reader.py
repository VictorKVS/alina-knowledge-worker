"""Synthetic DR-01..13 lexical pilot tests; no private document fixtures."""
import codecs
import hashlib
import http.client
import io
import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch

from src.alina_reader.core import BLOCK_CHARS, ReaderError, extract_text, verify_result
from src.alina_reader.service import ReaderService, STEPS
from src.alina_reader.server import ReaderHTTPServer


class ReaderTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.service = ReaderService(self.root)

    def read(self, raw, hint="auto", extension=".txt", service=None):
        return (service or self.service).read(io.BytesIO(raw), len(raw), extension, hint)

    def assert_read(self, raw, encoding, text, hint="auto"):
        report = self.read(raw, hint)
        self.assertEqual(report["gate"], "READY", report)
        self.assertEqual(report["status"], "DONE")
        self.assertEqual(report["encoding"], encoding)
        self.assertEqual(report["source_sha256"], hashlib.sha256(raw).hexdigest())
        self.assertEqual(report["coverage"], 1)
        self.assertEqual([x["status"] for x in report["steps"]], ["DONE"] * len(STEPS))
        run_path = self.root / report["run_id"]
        self.assertEqual((run_path/"original.bin").read_bytes(), raw)
        self.assertFalse((run_path/"worker.json").exists())
        representation = json.loads(self.service.representation_bytes(report["run_id"]))
        blocks = representation["extraction"]["blocks"]
        self.assertEqual("".join(b["raw_text"] for b in blocks), text)
        self.assertTrue(representation["quality"]["roundtrip_sha256_match"])
        return report, blocks

    def assert_refused(self, raw, code, hint="auto", extension=".txt", service=None):
        srv = service or self.service
        result = self.read(raw, hint, extension, srv)
        self.assertNotEqual(result["gate"], "READY")
        self.assertEqual(result["error"], code, result)
        self.assertFalse(any(s["status"] in ("PENDING", "IN_PROGRESS") for s in result["steps"]))
        self.assertTrue(all(s.get("reason") for s in result["steps"] if s["status"] != "DONE"))
        self.assertFalse((srv.root/result["run_id"]/"original.bin").exists())
        self.assertFalse((srv.root/result["run_id"]/"receipt.json").exists())
        with self.assertRaises(ReaderError):
            srv.representation_bytes(result["run_id"])
        return result

    def test_utf8_russian_english(self):
        text = "Синтетический текст.\r\nHello — мир!\n"
        self.assert_read(text.encode(), "utf-8", text)

    def test_utf8_bom(self):
        text = "Пример"
        _, blocks = self.assert_read(codecs.BOM_UTF8 + text.encode(), "utf-8", text)
        self.assertEqual(blocks[0]["locator"]["byte_start"], 3)

    def test_cp1251_explicit(self):
        text = "Пример № 123.\r\nТекст"
        self.assert_read(text.encode("cp1251"), "cp1251", text, "cp1251")

    def test_cp1251_requires_hint(self):
        self.assert_refused("Пример".encode("cp1251"), "ENCODING_UNKNOWN")

    def test_utf16le_bom(self):
        text = "А\r\n🙂"
        self.assert_read(codecs.BOM_UTF16_LE + text.encode("utf-16-le"), "utf-16-le", text)

    def test_utf16be_bom(self):
        text = "Б\n🙂"
        self.assert_read(codecs.BOM_UTF16_BE + text.encode("utf-16-be"), "utf-16-be", text)

    def test_utf16_explicit_without_bom(self):
        text = "Текст\n"
        self.assert_read(text.encode("utf-16-le"), "utf-16-le", text, "utf-16-le")

    def test_utf32le_bom_precedence(self):
        text = "А🙂"
        self.assert_read(codecs.BOM_UTF32_LE + text.encode("utf-32-le"), "utf-32-le", text)

    def test_utf32be_bom(self):
        text = "Б🙂"
        self.assert_read(codecs.BOM_UTF32_BE + text.encode("utf-32-be"), "utf-32-be", text)

    def golden_case(self, encoding, bom=b"", hint="auto"):
        fixture = json.loads((Path(__file__).resolve().parents[2] /
                              "evals/reader/fixtures/GOLD-001.json").read_text(encoding="utf-8"))
        text = fixture["text"]
        raw = bom + text.encode(encoding)
        report, blocks = self.assert_read(raw, encoding, text, hint)
        actual = "".join(b["raw_text"] for b in blocks)
        self.assertEqual(actual.splitlines(), fixture["critical_lines"])
        self.assertEqual(hashlib.sha256(actual.encode("utf-8")).hexdigest(),
                         hashlib.sha256(text.encode("utf-8")).hexdigest())
        self.assertEqual(report["coverage"], 1)

    def test_gold001_utf8(self):
        self.golden_case("utf-8", b"", "auto")

    def test_gold001_utf8_bom(self):
        self.golden_case("utf-8", codecs.BOM_UTF8, "auto")

    def test_gold001_cp1251(self):
        self.golden_case("cp1251", b"", "cp1251")

    def test_gold001_utf16le_bom(self):
        self.golden_case("utf-16-le", codecs.BOM_UTF16_LE, "auto")

    def test_gold001_utf16be_bom(self):
        self.golden_case("utf-16-be", codecs.BOM_UTF16_BE, "auto")

    def test_gold001_utf16le_explicit(self):
        self.golden_case("utf-16-le", b"", "utf-16-le")

    def test_gold001_utf16be_explicit(self):
        self.golden_case("utf-16-be", b"", "utf-16-be")

    def test_gold001_utf32le_bom(self):
        self.golden_case("utf-32-le", codecs.BOM_UTF32_LE, "auto")

    def test_gold001_utf32be_bom(self):
        self.golden_case("utf-32-be", codecs.BOM_UTF32_BE, "auto")

    def test_gold001_utf32le_explicit(self):
        self.golden_case("utf-32-le", b"", "utf-32-le")

    def test_gold001_utf32be_explicit(self):
        self.golden_case("utf-32-be", b"", "utf-32-be")

    def test_conflicting_bom(self):
        self.assert_refused(codecs.BOM_UTF8 + b"hello", "ENCODING_CONFLICT", "cp1251")

    def test_malformed_bom_encoding(self):
        self.assert_refused(codecs.BOM_UTF16_LE+b"x", "ENCODING_INVALID")

    def test_corrupt_utf8(self):
        self.assert_refused(b"bad\xff", "ENCODING_INVALID", "utf-8")

    def test_invalid_codec(self):
        self.assert_refused(b"abc", "ENCODING_INVALID", "latin-1")

    def test_empty(self):
        self.assert_refused(b"", "EMPTY_INPUT")

    def test_bom_only(self):
        self.assert_refused(codecs.BOM_UTF8, "EMPTY_INPUT")

    def test_whitespace(self):
        self.assert_refused(b" \r\n\t", "EMPTY_INPUT")

    def test_unsupported_extension(self):
        self.assert_refused(b"text", "UNSUPPORTED_FORMAT", extension=".pdf")

    def test_pdf_disguised(self):
        self.assert_refused(b"%PDF-1.7\nFake", "UNSUPPORTED_FORMAT")

    def test_zip_disguised(self):
        self.assert_refused(b"PK\x03\x04test", "UNSUPPORTED_FORMAT")

    def test_binary_nul(self):
        self.assert_refused(b"a\x00b", "BINARY_OR_CONTROL_CONTENT")

    def test_control_character(self):
        self.assert_refused(b"a\x01b", "BINARY_OR_CONTROL_CONTENT")

    def test_mixed_newline_and_long_line(self):
        text = "A" * (BLOCK_CHARS - 1) + "\r\n" + "Б"*(BLOCK_CHARS*2) + "\rX\nY"
        report, blocks = self.assert_read(text.encode(), "utf-8", text)
        self.assertEqual(report["lines"], 4)
        self.assertEqual(blocks[0]["raw_text"], "A"*(BLOCK_CHARS-1))
        self.assertEqual(blocks[1]["locator"]["line_start"], 1)
        for previous, current in zip(blocks, blocks[1:]):
            self.assertEqual(previous["locator"]["byte_end_exclusive"], current["locator"]["byte_start"])

    def test_chunk_boundary_multibyte(self):
        text = "a"*65535 + "🙂" + "\r\nnext"
        self.assert_read(text.encode(), "utf-8", text)

    def test_byte_budget(self):
        svc = ReaderService(self.root/"small", max_bytes=8)
        self.assert_refused(b"x"*9, "LIMIT_EXCEEDED", service=svc)

    def test_character_budget(self):
        svc = ReaderService(self.root/"small", max_chars=8)
        self.assert_refused(b"x"*9, "LIMIT_EXCEEDED", service=svc)

    def test_incomplete_upload(self):
        result = self.service.read(io.BytesIO(b"short"), 15, ".txt")
        self.assertEqual(result["error"], "INCOMPLETE_UPLOAD")

    def test_worker_timeout(self):
        from subprocess import TimeoutExpired
        with patch("src.alina_reader.service.subprocess.run", side_effect=TimeoutExpired("worker", 1)):
            self.assert_refused(b"hello", "WORKER_TIMEOUT")

    def test_tampered_worker_result(self):
        def fake(source, result, hint):
            payload = extract_text(source, hint)
            payload["blocks"][0]["raw_text"] = "changed"
            return payload
        with patch.object(self.service, "_run_worker", side_effect=fake):
            self.assert_refused(b"hello", "PROVENANCE_OR_COVERAGE_INVALID")

    def test_locator_tamper(self):
        source = self.root/"x.txt"; source.write_bytes(b"hello\nworld")
        payload = extract_text(source)
        payload["blocks"][0]["locator"]["byte_start"] = 1
        with self.assertRaises(ReaderError):
            verify_result(source, payload, hashlib.sha256(source.read_bytes()).hexdigest())

    def test_snapshot_changed_after_worker(self):
        worker = self.service._run_worker
        def tamper(source, result, hint):
            payload = worker(source, result, hint)
            source.write_bytes(b"changed")
            return payload
        with patch.object(self.service, "_run_worker", side_effect=tamper):
            self.assert_refused(b"hello", "PROVENANCE_OR_COVERAGE_INVALID")

    def test_commit_failure_no_done(self):
        with patch("src.alina_reader.service.os.replace", side_effect=OSError("failure")):
            r = self.assert_refused(b"hello", "STORE_OR_RUNTIME_ERROR")
        self.assertNotIn({"step_id":"read_receipt","status":"DONE"}, [
            {"step_id":e["step_id"],"status":e["status"]} for e in r["trace"]])

    def test_export_tamper_denied(self):
        r = self.read(b"text")
        (self.root/r["run_id"]/"representation.json").write_text("{}", encoding="utf-8")
        with self.assertRaises(ReaderError):
            self.service.representation_bytes(r["run_id"])

    def test_no_document_text_in_trace(self):
        r = self.read(b"MY_SYNTHETIC_SECRET_MARKER")
        self.assertNotIn("MY_SYNTHETIC_SECRET_MARKER", json.dumps(r))

    def test_worker_busy(self):
        with self.service.slot:
            with self.assertRaises(ReaderError) as cm:
                self.read(b"text")
        self.assertEqual(cm.exception.code, "READER_BUSY")

    def test_prior_session_not_exposed(self):
        r = self.read(b"text")
        other = ReaderService(self.root)
        self.assertIsNone(other.metadata(r["run_id"]))

    def test_pagination(self):
        r = self.read(b"a"*(BLOCK_CHARS*21))
        self.assertEqual(len(self.service.preview(r["run_id"], 0)["blocks"]),20)
        self.assertEqual(len(self.service.preview(r["run_id"], 20)["blocks"]),1)

    def test_html_as_inert_text(self):
        text = "<script>alert('synthetic')</script>"
        self.assert_read(text.encode(), "utf-8", text)


class HTTPTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.server = ReaderHTTPServer(0, ReaderService(Path(self.temp.name), max_bytes=1024))
        self.thread = threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": .02}, daemon=True)
        self.thread.start()
        self.addCleanup(self.close_server)

    def close_server(self):
        self.server.shutdown(); self.server.server_close(); self.thread.join(1)

    def req(self, method, path, body=None, headers=None, auth=True, origin=True):
        h = dict(headers or {})
        if auth: h.setdefault("X-Alina-Reader-Token",self.server.token)
        if origin: h.setdefault("Origin",self.server.origin)
        c = http.client.HTTPConnection("127.0.0.1", self.server.server_port, timeout=10)
        try:
            c.request(method,path,body,h)
            r=c.getresponse()
            raw=r.read()
            return r.status,raw,dict(r.getheaders())
        finally:
            c.close()

    def upload(self, body=b"synthetic!", **kwargs):
        headers={"Content-Type":"application/octet-stream","X-File-Extension":".txt"}
        headers.update(kwargs.pop("headers",{}))
        return self.req("POST","/api/reader/jobs",body,headers,**kwargs)

    def test_http_complete_preview_export(self):
        status, raw, _ = self.upload("Тест\r\n".encode())
        self.assertEqual(status,200)
        r=json.loads(raw); self.assertEqual(r["gate"],"READY")
        base="/api/reader/jobs/"+r["run_id"]
        status, raw, _ = self.req("GET",base+"/preview",origin=False)
        self.assertEqual(status,200); self.assertEqual(json.loads(raw)["blocks"][0]["raw_text"],"Тест\r\n")
        status, raw, headers=self.req("GET",base+"/export",origin=False)
        self.assertEqual(status,200)
        self.assertEqual(hashlib.sha256(raw).hexdigest(),r["receipt"]["representation_sha256"])
        self.assertIn("attachment",headers["Content-Disposition"])
        self.assertEqual(self.req("GET",base+"/preview",auth=False)[0],403)

    def test_no_token(self):
        self.assertEqual(self.upload(auth=False)[0],403)

    def test_wrong_token(self):
        self.assertEqual(self.upload(headers={"X-Alina-Reader-Token":"wrong"})[0],403)

    def test_cross_origin(self):
        self.assertEqual(self.upload(headers={"Origin":"http://example.test"})[0],403)

    def test_missing_origin(self):
        self.assertEqual(self.upload(origin=False)[0],403)

    def test_wrong_host(self):
        self.assertEqual(self.upload(headers={"Host":"example.test"})[0],403)

    def test_oversize(self):
        self.assertEqual(self.upload(b"a"*1025)[0],413)

    def test_transfer_encoding(self):
        self.assertEqual(self.upload(headers={"Transfer-Encoding":"chunked"})[0],400)

    def test_unknown_run(self):
        self.assertEqual(self.req("GET","/api/reader/jobs/RUN-"+"0"*32)[0],404)

    def test_non_ready_cannot_preview(self):
        status,raw,_=self.upload(b"\xff")
        self.assertEqual(status,200); r=json.loads(raw)
        self.assertEqual(r["gate"],"REVIEW_REQUIRED")
        self.assertEqual(self.req("GET","/api/reader/jobs/"+r["run_id"]+"/preview")[0],404)

    def test_ui_uses_text_content_and_no_external_assets(self):
        status,raw,headers=self.req("GET","/",auth=False,origin=False)
        self.assertEqual(status,200)
        self.assertIn(b"text.textContent=block.raw_text",raw)
        self.assertNotIn(b"innerHTML",raw)
        self.assertIn("no-store",headers["Cache-Control"])
        self.assertIn("frame-ancestors 'none'",headers["Content-Security-Policy"])


if __name__ == "__main__":
    unittest.main()
