"""DR-15.08: ODP synthetic presentations and strict slide paragraph gates."""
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
from src.alina_reader.odp_text import extract_odp, verify_odp
from evals.reader.format_probe import generate, run_case, FIXTURE

CONTENT="content.xml"
MANIFEST="META-INF/manifest.xml"
O="urn:oasis:names:tc:opendocument:xmlns:office:1.0"
T="urn:oasis:names:tc:opendocument:xmlns:text:1.0"
D="urn:oasis:names:tc:opendocument:xmlns:drawing:1.0"
P="urn:oasis:names:tc:opendocument:xmlns:presentation:1.0"
S="urn:oasis:names:tc:opendocument:xmlns:style:1.0"

def files():
    with zipfile.ZipFile(io.BytesIO(generate("ODP","Один\nДва\n"))) as z:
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
    return f'<office:document-content xmlns:office="{O}" xmlns:text="{T}" xmlns:draw="{D}" xmlns:presentation="{P}" office:version="1.3"><office:body><office:presentation>{body}</office:presentation></office:body></office:document-content>'

def page(body,name="Слайд"):
    return f'<draw:page draw:name="{name}">{body}</draw:page>'

def frame(body,name="Text"):
    return f'<draw:frame draw:name="{name}"><draw:text-box>{body}</draw:text-box></draw:frame>'

def with_part(f,name,content,mime="text/xml"):
    f[name]=content
    f[MANIFEST]=f[MANIFEST].replace("</manifest:manifest>",f'<manifest:file-entry manifest:full-path="{name}" manifest:media-type="{mime}"/></manifest:manifest>')
    return f

def empty_notes():
    return '<presentation:notes><draw:page-thumbnail draw:page-number="1"/><draw:frame presentation:class="notes" presentation:placeholder="true"><draw:text-box/></draw:frame></presentation:notes>'

class ODPTests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup)
        self.root=Path(d.name);self.svc=ReaderService(self.root/"store")
    def read(self,f,**kwargs):
        raw=archive(f,**kwargs)
        return self.svc.read(io.BytesIO(raw),len(raw),".odp","auto")
    def rejected(self,f,code,**kwargs):
        m=self.read(f,**kwargs)
        self.assertNotEqual(m["gate"],"READY",m)
        self.assertEqual(m["error"],code,m)
        with self.assertRaises(ReaderError): self.svc.representation_bytes(m["run_id"])
    def payload(self,f):
        m=self.read(f);self.assertEqual(m["gate"],"READY",m)
        return json.loads(self.svc.representation_bytes(m["run_id"]))
    def test_gold_and_format_gate(self):
        r=run_case("ODP",json.loads(FIXTURE.read_text(encoding="utf-8")),self.root)
        self.assertEqual(r["status"],"PASS",r);self.assertTrue(r["odp_unit_gate"])
    def test_slides_shapes_order_and_blank_slide(self):
        f=files();f[CONTENT]=doc(page(frame("<text:p>Первый</text:p>","A")+frame("<text:p>Второй</text:p>","B"),"Z")+page("","Пустой")+page(frame("<text:p>Третий</text:p>","C"),"A"))
        e=self.payload(f)["extraction"]
        self.assertEqual([x["slide_name"] for x in e["slides"]],["Z","Пустой","A"])
        self.assertEqual([b["raw_text"] for b in e["blocks"]],["Первый\n","Второй\n","Третий\n"])
        self.assertEqual([(u["slide_index"],u["shape_index"],u["paragraph"],u["shape_name"]) for u in e["units"]],[(1,1,1,"A"),(1,2,1,"B"),(3,1,1,"C")])
    def test_lists_and_whitespace(self):
        f=files();f[CONTENT]=doc(page(frame('<text:p> Один <text:span> два</text:span><text:s text:c="2"/>три<text:tab/>четыре<text:line-break/>строка </text:p><text:list><text:list-item><text:p>Первый пункт</text:p><text:list><text:list-item><text:p>Вложенный</text:p></text:list-item></text:list></text:list-item><text:list-item><text:p>Второй пункт</text:p></text:list-item></text:list>')))
        e=self.payload(f)["extraction"]
        self.assertEqual([b["raw_text"] for b in e["blocks"]],["Один два  три\tчетыре\nстрока\n","Первый пункт\n","Вложенный\n","Второй пункт\n"])
        self.assertEqual([u["list_depth"] for u in e["units"]],[0,1,2,1])
    def test_custom_shape_geometry_inert(self):
        f=files();f[CONTENT]=doc(page('<draw:custom-shape draw:name="box"><text:p>Текст</text:p><draw:enhanced-geometry draw:type="ooxml-rect"><draw:equation draw:name="f0" draw:formula="logwidth/2"/></draw:enhanced-geometry></draw:custom-shape>'))
        e=self.payload(f)["extraction"];self.assertEqual(e["blocks"][0]["raw_text"],"Текст\n")
        f[CONTENT]=f[CONTENT].replace('<draw:equation draw:name="f0" draw:formula="logwidth/2"/>','<draw:image/>');self.rejected(f,"ODP_COMPLEX_CONTENT")
    def test_empty_note_template_and_authored_note(self):
        f=files();f[CONTENT]=doc(page(frame("<text:p>Один</text:p>")+empty_notes()))
        self.assertEqual(self.payload(f)["extraction"]["unit_count"],1)
        f[CONTENT]=f[CONTENT].replace("<draw:text-box/>","<draw:text-box><text:p>Заметка</text:p></draw:text-box>")
        self.rejected(f,"ODP_COMPLEX_CONTENT")
    def test_unsupported_content(self):
        for body in ('<draw:g/>','<draw:frame><draw:image/></draw:frame>','<draw:frame><draw:object/></draw:frame>',frame('<text:p><text:a>link</text:a></text:p>'),frame('<text:p><text:page-number/></text:p>'),'<presentation:animations/>'):
            f=files();f[CONTENT]=doc(page(body));self.rejected(f,"ODP_COMPLEX_CONTENT")
        for member in ("Scripts/script.py","Pictures/a.png"):
            f=files();f[member]="x";self.rejected(f,"ODP_COMPLEX_CONTENT")
        f=files();f[CONTENT]=doc(page(frame("<text:p>abc</text:p>"))).replace('<draw:page ','<draw:page presentation:visibility="hidden" ');self.rejected(f,"ODP_COMPLEX_CONTENT")
    def test_hidden_layer_and_external_link(self):
        f=with_part(files(),"styles.xml",f'<office:document-styles xmlns:office="{O}" xmlns:draw="{D}"><office:master-styles><draw:layer-set><draw:layer draw:name="layout" draw:display="none"/></draw:layer-set></office:master-styles></office:document-styles>')
        self.rejected(f,"ODP_COMPLEX_CONTENT")
        f=files();f[CONTENT]=doc(page('<draw:frame xmlns:xlink="http://www.w3.org/1999/xlink" xlink:href="https://invalid.example/"><draw:text-box><text:p>x</text:p></draw:text-box></draw:frame>'))
        self.rejected(f,"ODP_COMPLEX_CONTENT")
    def test_mimetype_manifest_and_encryption(self):
        self.rejected(files(),"ODP_INVALID",compress_mime=True)
        f=files();f["mimetype"]="application/vnd.oasis.opendocument.text";self.rejected(f,"ODP_COMPLEX_CONTENT")
        f=files();f[MANIFEST]=f[MANIFEST].replace('manifest:full-path="content.xml"','manifest:full-path="other.xml"');self.rejected(f,"ODP_INVALID")
        f=files();f[MANIFEST]=f[MANIFEST].replace('manifest:media-type="text/xml"/>','manifest:media-type="text/xml"><manifest:encryption-data/></manifest:file-entry>');self.rejected(f,"ODP_COMPLEX_CONTENT")
    def test_traversal_and_symlink(self):
        for name in ("../evil.xml","META-INF\\evil.xml","META-INF/../evil.xml"):
            f=files();f[name]="x";self.rejected(f,"ODP_UNSAFE_PATH")
        self.rejected(files(),"ODP_UNSAFE_PATH",symlink=True)
    def test_dtd_and_invalid_xml(self):
        f=files();f[CONTENT]='<!DOCTYPE office:document-content>'+f[CONTENT];self.rejected(f,"ODP_INVALID")
        f=files();f[CONTENT]="<bad";self.rejected(f,"ODP_INVALID")
    def test_odf_14_master_template_and_empty_configuration(self):
        f=with_part(files(),"Configurations2/","","application/vnd.sun.xml.ui.configuration")
        f[MANIFEST]=f[MANIFEST].replace('version="1.3"','version="1.4"')
        f[CONTENT]=f[CONTENT].replace('version="1.3"','version="1.4"')
        f=with_part(f,"styles.xml",f'<office:document-styles xmlns:office="{O}" xmlns:text="{T}" xmlns:style="{S}" xmlns:draw="{D}"><office:master-styles><style:master-page><draw:frame><draw:text-box><text:p>Template text (outside slide scope)</text:p></draw:text-box></draw:frame></style:master-page></office:master-styles></office:document-styles>')
        self.assertEqual(self.payload(f)["extraction"]["unit_count"],2)
        f["Configurations2/"]="not empty";self.rejected(f,"ODP_UNSAFE_PATH")
    def test_limit_and_empty_deck(self):
        f=files();f[CONTENT]=doc(page(frame("<text:p>x</text:p>"))*65);self.rejected(f,"LIMIT_EXCEEDED")
        f=files();f[CONTENT]=doc(page(frame("<text:p>   </text:p>")));self.rejected(f,"EMPTY_INPUT")
        p=self.root/"file.odp";p.write_bytes(archive(files()))
        with self.assertRaises(ReaderError) as err: extract_odp(p,max_chars=2)
        self.assertEqual(err.exception.code,"LIMIT_EXCEEDED")
    def test_repeat_and_locator_tamper(self):
        p=self.root/"file.odp";p.write_bytes(archive(files()))
        a=extract_odp(p);b=copy.deepcopy(a);b["units"][0]["paragraph"]=2
        with self.assertRaises(ReaderError): verify_odp(p,a,b,sha256_file(p),100000)
        with self.assertRaises(ReaderError): verify_odp(p,b,b,sha256_file(p),100000)
    def test_http_preview_export(self):
        server=ReaderHTTPServer(0,self.svc)
        thread=threading.Thread(target=server.serve_forever,kwargs={"poll_interval":.02},daemon=True)
        thread.start();self.addCleanup(server.server_close);self.addCleanup(server.shutdown)
        def request(method,path,body=None,auth=True):
            c=http.client.HTTPConnection("127.0.0.1",server.server_port,timeout=10)
            try:
                h={"Origin":server.origin}
                if auth: h["X-Alina-Reader-Token"]=server.token
                if body is not None: h.update({"Content-Type":"application/octet-stream","X-File-Extension":".odp"})
                c.request(method,path,body,h);r=c.getresponse();return r.status,r.read()
            finally: c.close()
        status,raw=request("POST","/api/reader/jobs",archive(files()))
        self.assertEqual(status,200)
        m=json.loads(raw);self.assertEqual(m["gate"],"READY",m)
        base="/api/reader/jobs/"+m["run_id"]
        status,raw=request("GET",base+"/preview")
        self.assertEqual(status,200)
        self.assertEqual(json.loads(raw)["blocks"][0]["locator"]["slide_index"],1)
        status,raw=request("GET",base+"/export")
        self.assertEqual(status,200)
        self.assertEqual(hashlib.sha256(raw).hexdigest(),m["receipt"]["representation_sha256"])
        self.assertEqual(request("GET",base+"/export",auth=False)[0],403)
