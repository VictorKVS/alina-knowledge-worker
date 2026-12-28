"""DR-15.06: ODT original synthetic packages, whitespace and strict lexical gates."""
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
from src.alina_reader.core import ReaderError, sha256_file
from src.alina_reader.service import ReaderService
from src.alina_reader.server import ReaderHTTPServer
from src.alina_reader.odt_text import extract_odt, verify_odt
from evals.reader.format_probe import generate, run_case, FIXTURE

CONTENT="content.xml"
MANIFEST="META-INF/manifest.xml"
O="urn:oasis:names:tc:opendocument:xmlns:office:1.0"
T="urn:oasis:names:tc:opendocument:xmlns:text:1.0"
M="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0"

def files():
    with zipfile.ZipFile(io.BytesIO(generate("ODT","Один\nДва\n"))) as z:
        return {n:z.read(n).decode() for n in z.namelist()}

def archive(f,symlink=False,compress_mime=False):
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w") as z:
        for name,value in f.items():
            i=zipfile.ZipInfo(name);i.filename=name;i.orig_filename=name
            if symlink and name==CONTENT:
                i.create_system=3;i.external_attr=0o120777<<16
            if compress_mime and name=="mimetype": i.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(i,value)
    return out.getvalue()

def doc(body):
    return f'<office:document-content xmlns:office="{O}" xmlns:text="{T}" office:version="1.3"><office:body><office:text>{body}</office:text></office:body></office:document-content>'

def with_part(f,name,content,mime="text/xml"):
    f[name]=content
    f[MANIFEST]=f[MANIFEST].replace("</manifest:manifest>",f'<manifest:file-entry manifest:full-path="{name}" manifest:media-type="{mime}"/></manifest:manifest>')
    return f

class ODTTests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup)
        self.root=Path(d.name);self.svc=ReaderService(self.root/"store")
    def read(self,f,**kwargs):
        raw=archive(f,**kwargs)
        return self.svc.read(io.BytesIO(raw),len(raw),".odt","auto")
    def rejected(self,f,code,**kwargs):
        m=self.read(f,**kwargs)
        self.assertNotEqual(m["gate"],"READY",m)
        self.assertEqual(m["error"],code,m)
        with self.assertRaises(ReaderError): self.svc.representation_bytes(m["run_id"])
    def test_gold_and_format_gate(self):
        row=run_case("ODT",json.loads(FIXTURE.read_text(encoding="utf-8")),self.root)
        self.assertEqual(row["status"],"PASS",row);self.assertTrue(row["odt_unit_gate"])
    def test_headings_spans_whitespace(self):
        f=files();f[CONTENT]=doc('<text:h text:outline-level="2"> Заголовок </text:h><text:p> Один  <text:span> два</text:span><text:s text:c="2"/>три<text:tab/>четыре<text:line-break/>строка </text:p><text:p/><text:p><text:s/>край<text:s/></text:p>')
        m=self.read(f);self.assertEqual(m["gate"],"READY",m)
        e=json.loads(self.svc.representation_bytes(m["run_id"]))["extraction"]
        self.assertEqual([x["raw_text"] for x in e["blocks"]],["Заголовок\n","Один два  три\tчетыре\nстрока\n","\n"," край \n"])
        self.assertEqual([(x["element"],x["outline_level"],x["body_index"]) for x in e["units"]],[("heading",2,1),("paragraph",None,2),("paragraph",None,3),("paragraph",None,4)])
    def test_mimetype_order_and_compression(self):
        f=files();self.rejected(f,"ODT_INVALID",compress_mime=True)
        mime=f.pop("mimetype");f["mimetype"]=mime;self.rejected(f,"ODT_INVALID")
        f=files();f["mimetype"]="application/vnd.oasis.opendocument.spreadsheet";self.rejected(f,"ODT_COMPLEX_CONTENT")
    def test_bad_manifest_and_encryption(self):
        f=files();f[MANIFEST]=f[MANIFEST].replace('manifest:full-path="content.xml"','manifest:full-path="other.xml"');self.rejected(f,"ODT_INVALID")
        f=files();f[MANIFEST]=f[MANIFEST].replace('manifest:media-type="text/xml"/>','manifest:media-type="text/xml"><manifest:encryption-data/></manifest:file-entry>');self.rejected(f,"ODT_COMPLEX_CONTENT")
        f=files();f[MANIFEST]=f[MANIFEST].replace("</manifest:manifest>",'<manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/></manifest:manifest>');self.rejected(f,"ODT_INVALID")
    def test_traversal_and_symlink(self):
        for name in ("../evil.xml","META-INF\\evil.xml","META-INF/../evil.xml"):
            f=files();f[name]="x";self.rejected(f,"ODT_UNSAFE_PATH")
        self.rejected(files(),"ODT_UNSAFE_PATH",symlink=True)
    def test_dtd_and_invalid_xml(self):
        f=files();f[CONTENT]='<!DOCTYPE office:document-content>'+f[CONTENT];self.rejected(f,"ODT_INVALID")
        f=files();f[CONTENT]="<bad";self.rejected(f,"ODT_INVALID")
    def test_unsupported_content(self):
        for body in ('<text:list/>','<text:section/>','<text:p><text:a>link</text:a></text:p>','<text:p><text:change-start/></text:p>','<text:p><office:annotation/></text:p>'):
            f=files();f[CONTENT]=doc(body);self.rejected(f,"ODT_COMPLEX_CONTENT")
        for member in ("Scripts/script.py","Pictures/a.png","Basic/script.xml"):
            f=files();f[member]="x";self.rejected(f,"ODT_COMPLEX_CONTENT")
    def test_inert_metadata_and_scripts(self):
        f=with_part(files(),"styles.xml",f'<office:document-styles xmlns:office="{O}" xmlns:text="{T}" office:version="1.3"><office:styles/></office:document-styles>')
        f[CONTENT]=f[CONTENT].replace("<office:body>","<office:scripts/><office:body>")
        m=self.read(f);self.assertEqual(m["gate"],"READY",m)
        f[CONTENT]=f[CONTENT].replace("<office:scripts/>","<office:scripts><office:script/></office:scripts>")
        self.rejected(f,"ODT_COMPLEX_CONTENT")
        f=with_part(files(),"styles.xml",f'<office:document-styles xmlns:office="{O}" xmlns:text="{T}"><text:p>header</text:p></office:document-styles>')
        self.rejected(f,"ODT_COMPLEX_CONTENT")
    def test_invalid_heading_and_explicit_spaces(self):
        for body in ('<text:h text:outline-level="0">a</text:h>','<text:p>A<text:s text:c="0"/>B</text:p>'):
            f=files();f[CONTENT]=doc(body);self.rejected(f,"ODT_INVALID")
    def test_character_limit(self):
        p=self.root/"file.odt";f=files();f[CONTENT]=doc('<text:p>x<text:s text:c="9999999"/>y</text:p>');p.write_bytes(archive(f))
        with self.assertRaises(ReaderError) as err: extract_odt(p,max_chars=10)
        self.assertEqual(err.exception.code,"LIMIT_EXCEEDED")
    def test_repeat_and_locator_tamper(self):
        p=self.root/"file.odt";p.write_bytes(archive(files()))
        a=extract_odt(p);b=copy.deepcopy(a);b["units"][0]["body_index"]=2
        with self.assertRaises(ReaderError): verify_odt(p,a,b,sha256_file(p),100000)
        with self.assertRaises(ReaderError): verify_odt(p,b,b,sha256_file(p),100000)
    def test_empty(self):
        f=files();f[CONTENT]=doc("<text:p>   </text:p>");self.rejected(f,"EMPTY_INPUT")
    def test_http_preview_export(self):
        server=ReaderHTTPServer(0,self.svc)
        thread=threading.Thread(target=server.serve_forever,kwargs={"poll_interval":.02},daemon=True)
        thread.start();self.addCleanup(server.server_close);self.addCleanup(server.shutdown)
        def request(method,path,body=None,auth=True):
            c=http.client.HTTPConnection("127.0.0.1",server.server_port,timeout=10)
            try:
                h={"Origin":server.origin}
                if auth: h["X-Alina-Reader-Token"]=server.token
                if body is not None: h.update({"Content-Type":"application/octet-stream","X-File-Extension":".odt"})
                c.request(method,path,body,h);r=c.getresponse();return r.status,r.read()
            finally: c.close()
        status,raw=request("POST","/api/reader/jobs",archive(files()))
        self.assertEqual(status,200)
        m=json.loads(raw);self.assertEqual(m["gate"],"READY",m)
        base="/api/reader/jobs/"+m["run_id"]
        status,raw=request("GET",base+"/preview")
        self.assertEqual(status,200)
        self.assertEqual(json.loads(raw)["blocks"][0]["locator"]["body_index"],1)
        status,raw=request("GET",base+"/export")
        self.assertEqual(status,200)
        self.assertEqual(hashlib.sha256(raw).hexdigest(),m["receipt"]["representation_sha256"])
        self.assertEqual(request("GET",base+"/export",auth=False)[0],403)

    def test_odf_14_empty_configuration_directory(self):
        f=with_part(files(),"Configurations2/","","application/vnd.sun.xml.ui.configuration")
        f[MANIFEST]=f[MANIFEST].replace('version="1.3"','version="1.4"')
        f[CONTENT]=f[CONTENT].replace('version="1.3"','version="1.4"')
        m=self.read(f);self.assertEqual(m["gate"],"READY",m)
        f["Configurations2/"]="not empty"
        self.rejected(f,"ODT_UNSAFE_PATH")
        f=with_part(files(),"Configurations2/script.xml","x")
        self.rejected(f,"ODT_COMPLEX_CONTENT")
