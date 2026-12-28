"""DR-15.03: original synthetic EPUB container acceptance and rejection."""
import copy
import hashlib
import http.client
import io
import json
from pathlib import Path
import tempfile
import threading
import unittest
import zipfile
from unittest.mock import patch

from src.alina_reader.core import ReaderError
from src.alina_reader.epub_text import extract_epub, verify_epub, inspect, MAX_XML
from src.alina_reader.service import ReaderService
from src.alina_reader.server import ReaderHTTPServer
from evals.reader.format_probe import FIXTURE, generate, run_case


def xhtml(body,title="Chapter"):
    return '<html xmlns="http://www.w3.org/1999/xhtml"><head><title>'+title+'</title></head><body>'+body+'</body></html>'


def files():
    return {
        "mimetype":"application/epub+zip",
        "META-INF/container.xml":'<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OPS/book.opf" media-type="application/oebps-package+xml"/></rootfiles></container>',
        "OPS/book.opf":'<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="id"><metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="id">urn:alina:book</dc:identifier><dc:title>Book title</dc:title><dc:language>ru</dc:language></metadata><manifest><item id="a" href="a.xhtml" media-type="application/xhtml+xml"/><item id="b" href="b.xhtml" media-type="application/xhtml+xml"/><item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/></manifest><spine><itemref idref="b"/><itemref idref="a"/></spine></package>',
        "OPS/a.xhtml":xhtml("<p>Вторая &amp; 5</p>","A"),
        "OPS/b.xhtml":xhtml("<section><h1>Первая</h1><p>S <strong>&lt; $</strong><br/>строка</p></section>","B"),
        "OPS/nav.xhtml":xhtml('<nav xmlns:epub="http://www.idpf.org/2007/ops" epub:type="toc"><ol><li><a href="b.xhtml">B</a></li><li><a href="a.xhtml">A</a></li></ol></nav>',"Contents")}


def archive(items=None,compress_mime=False,symlink=False):
    items=items if items is not None else files()
    stream=io.BytesIO()
    with zipfile.ZipFile(stream,"w") as z:
        for name,value in items.items():
            entry=zipfile.ZipInfo(name,(1980,1,1,0,0,0))
            # The negative fixture must contain the requested raw member name
            # even on Windows, where ZipInfo normalizes native separators.
            entry.filename=name
            entry.orig_filename=name
            if name=="mimetype" and compress_mime:
                entry.compress_type=zipfile.ZIP_DEFLATED
            elif name!="mimetype":
                entry.compress_type=zipfile.ZIP_DEFLATED
            if symlink and name=="OPS/a.xhtml":
                entry.create_system=3;entry.external_attr=(0o120777<<16)
            z.writestr(entry,value)
    return stream.getvalue()


class EPUBTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root=Path(self.temp.name)
        self.svc=ReaderService(self.root/"store")

    def read(self,raw,svc=None,hint="auto"):
        return (svc or self.svc).read(io.BytesIO(raw),len(raw),".epub",hint)

    def rejected(self,raw,code,svc=None,hint="auto"):
        svc=svc or self.svc
        m=self.read(raw,svc,hint)
        self.assertNotEqual(m["gate"],"READY",m)
        self.assertEqual(m["error"],code,m)
        with self.assertRaises(ReaderError):
            svc.representation_bytes(m["run_id"])
        self.assertFalse((svc.root/m["run_id"]/"original.bin").exists())

    def changed(self,name,old,new,code):
        f=files();f[name]=f[name].replace(old,new)
        self.assertNotEqual(f[name],files()[name])
        self.rejected(archive(f),code)

    def test_gold_and_format_gate(self):
        gold=json.loads(FIXTURE.read_text(encoding="utf-8"))
        row=run_case("EPUB",gold,self.root)
        self.assertEqual(row["status"],"PASS",row)
        self.assertTrue(row["epub_unit_gate"])

    def test_spine_order_and_member_locators(self):
        m=self.read(archive())
        self.assertEqual(m["gate"],"READY",m)
        r=json.loads(self.svc.representation_bytes(m["run_id"]))
        e=r["extraction"];b=e["blocks"]
        self.assertEqual(e["book_title"],"Book title")
        self.assertEqual([x["title"] for x in e["chapters"]],["B","A"])
        self.assertEqual([x["raw_text"] for x in b],["Первая\n","S < $\nстрока\n","Вторая & 5\n"])
        self.assertEqual([x["locator"]["member"] for x in b],["OPS/b.xhtml","OPS/b.xhtml","OPS/a.xhtml"])
        self.assertEqual([x["locator"]["node_path"] for x in b],[[1,1],[1,2],[1]])
        self.assertEqual([x["locator"]["spine_index"] for x in b],[1,1,2])
        self.assertEqual(m["coverage_kind"],"units")
        self.assertIsNone(r["quality"]["byte_coverage"])

    def test_unsupported_header_mime_and_hint(self):
        self.rejected(b"not epub","UNSUPPORTED_FORMAT")
        self.rejected(archive(compress_mime=True),"EPUB_INVALID")
        self.rejected(archive(), "ENCODING_INVALID",hint="cp1251")
        f=files();f["mimetype"]="text/plain"
        self.rejected(archive(f),"EPUB_INVALID")
        f=files();m=f.pop("mimetype");f["mimetype"]=m
        self.rejected(archive(f),"EPUB_INVALID")

    def test_traversal_and_symlink(self):
        for name in ("../escape.xhtml","/root.xhtml","OPS/a/../escape.xhtml","OPS/a\\b.xhtml","OPS/a%20b.xhtml","OPS/a\x00b.xhtml"):
            with self.subTest(member=repr(name)):
                f=files();f[name]="x";raw=archive(f)
                with zipfile.ZipFile(io.BytesIO(raw)) as z:
                    self.assertEqual(z.infolist()[-1].orig_filename,name)
                self.rejected(raw,"EPUB_UNSAFE_PATH")
        self.rejected(archive(symlink=True),"EPUB_UNSAFE_PATH")

    def test_original_name_even_when_zipinfo_normalizes(self):
        name="OPS/a\\b.xhtml";f=files();f[name]="x"
        # Emulate Windows on Linux without changing the environment globally
        # outside this context. Exercise writer and reader normalization.
        with patch.object(zipfile.os,"sep","\\"):
            raw=archive(f)
            with zipfile.ZipFile(io.BytesIO(raw)) as z:
                member=z.infolist()[-1]
                self.assertEqual(member.orig_filename,name)
                self.assertEqual(member.filename,"OPS/a/b.xhtml")
                with self.assertRaisesRegex(ReaderError,"EPUB_UNSAFE_PATH"):
                    inspect(z)

    def test_duplicate_case_and_unlisted(self):
        f=files();f["OPS/A.xhtml"]="x"
        self.rejected(archive(f),"EPUB_INVALID")
        f=files();f["OPS/extra.xhtml"]="x"
        self.rejected(archive(f),"EPUB_COMPLEX_CONTENT")

    def test_drm_and_external_resources(self):
        f=files();f["META-INF/encryption.xml"]="<encryption/>"
        self.rejected(archive(f),"EPUB_COMPLEX_CONTENT")
        self.changed("OPS/book.opf",'href="a.xhtml"','href="https://example.test/a.xhtml"',"EPUB_UNSAFE_PATH")
        self.changed("OPS/book.opf",'href="a.xhtml"','href="../a.xhtml"',"EPUB_UNSAFE_PATH")
        self.changed("OPS/book.opf",'media-type="application/xhtml+xml"','media-type="image/png"',"EPUB_COMPLEX_CONTENT")

    def test_spine_dangling_duplicate_non_linear(self):
        self.changed("OPS/book.opf",'idref="b"','idref="missing"',"EPUB_INVALID")
        self.changed("OPS/book.opf",'idref="b"','idref="a"',"EPUB_INVALID")
        self.changed("OPS/book.opf",'idref="b"','idref="b" linear="no"',"EPUB_COMPLEX_CONTENT")
        self.changed("OPS/book.opf",'<itemref idref="b"/>','',"EPUB_COMPLEX_CONTENT")

    def test_multiple_renditions(self):
        f=files();f["META-INF/container.xml"]=f["META-INF/container.xml"].replace("</rootfiles>",'<rootfile full-path="other.opf" media-type="application/oebps-package+xml"/></rootfiles>')
        self.rejected(archive(f),"EPUB_INVALID")

    def test_nav_link_and_script(self):
        self.changed("OPS/nav.xhtml",'href="a.xhtml"','href="https://example.test/a.xhtml"',"EPUB_UNSAFE_PATH")
        self.changed("OPS/nav.xhtml","</body>","<script>alert(1)</script></body>","EPUB_COMPLEX_CONTENT")

    def test_dtd_and_invalid_xml(self):
        f=files();f["OPS/a.xhtml"]='<!DOCTYPE html [<!ENTITY x "bad">]>'+f["OPS/a.xhtml"]
        self.rejected(archive(f),"EPUB_INVALID")
        self.changed("OPS/a.xhtml","</p>","</h1>","EPUB_INVALID")

    def test_active_or_complex_xhtml(self):
        for body in ["<p onclick='x'>text</p>","<script>alert(1)</script>","<p><img src='x'/></p>",
                     "<p><a href='other'>link</a></p>","<p style='display:none'>hidden</p>",
                     "<table><tr><td>text</td></tr></table>","loose text<p>text</p>"]:
            f=files();f["OPS/a.xhtml"]=xhtml(body)
            self.rejected(archive(f),"EPUB_COMPLEX_CONTENT")

    def test_empty_and_limits(self):
        f=files();f["OPS/a.xhtml"]=xhtml("<p> </p>")
        self.rejected(archive(f),"EMPTY_INPUT")
        f=files();f["OPS/a.xhtml"]=xhtml("<div>"*65+"<p>x</p>"+"</div>"*65)
        self.rejected(archive(f),"LIMIT_EXCEEDED")
        f=files();f["OPS/a.xhtml"]="x"*(MAX_XML+1)
        self.rejected(archive(f),"LIMIT_EXCEEDED")
        svc=ReaderService(self.root/"tiny",max_chars=5)
        self.rejected(archive(),"LIMIT_EXCEEDED",svc)

    def test_verify_repeat_mismatch(self):
        p=self.root/"source";p.write_bytes(archive())
        a=extract_epub(p);b=copy.deepcopy(a);b["blocks"][0]["raw_text"]="changed"
        with self.assertRaisesRegex(ReaderError,"PROVENANCE_OR_COVERAGE_INVALID"):
            verify_epub(p,a,b,hashlib.sha256(p.read_bytes()).hexdigest(),1000)

    def test_verify_locator_mismatch(self):
        p=self.root/"source";p.write_bytes(archive())
        a=extract_epub(p);a["blocks"][0]["locator"]["spine_index"]=99
        with self.assertRaisesRegex(ReaderError,"PROVENANCE_OR_COVERAGE_INVALID"):
            verify_epub(p,a,a,hashlib.sha256(p.read_bytes()).hexdigest(),1000)

    def test_http_preview_export(self):
        server=ReaderHTTPServer(0,self.svc)
        thread=threading.Thread(target=server.serve_forever,kwargs={"poll_interval":.02},daemon=True)
        thread.start();self.addCleanup(server.server_close);self.addCleanup(server.shutdown)
        def request(method,path,body=None,auth=True):
            c=http.client.HTTPConnection("127.0.0.1",server.server_port,timeout=10)
            try:
                h={"Origin":server.origin}
                if auth: h["X-Alina-Reader-Token"]=server.token
                if body is not None: h.update({"Content-Type":"application/octet-stream","X-File-Extension":".epub"})
                c.request(method,path,body,h);r=c.getresponse();return r.status,r.read()
            finally: c.close()
        status,raw=request("POST","/api/reader/jobs",archive())
        self.assertEqual(status,200)
        m=json.loads(raw);self.assertEqual(m["gate"],"READY",m)
        base="/api/reader/jobs/"+m["run_id"]
        status,raw=request("GET",base+"/preview")
        self.assertEqual(status,200)
        self.assertEqual(json.loads(raw)["blocks"][0]["locator"]["member"],"OPS/b.xhtml")
        status,raw=request("GET",base+"/export")
        self.assertEqual(status,200)
        self.assertEqual(hashlib.sha256(raw).hexdigest(),m["receipt"]["representation_sha256"])
        self.assertEqual(request("GET",base+"/export",auth=False)[0],403)
