"""DR-15.05: original synthetic PPTX containers and strict lexical gates."""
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
from src.alina_reader.pptx_text import extract_pptx, verify_pptx
from evals.reader.format_probe import generate, run_case, FIXTURE

S="http://schemas.openxmlformats.org/presentationml/2006/main"
A="http://schemas.openxmlformats.org/drawingml/2006/main"
R="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
P="http://schemas.openxmlformats.org/package/2006/relationships"
M="application/vnd.openxmlformats-officedocument.presentationml."
SLIDE="ppt/slides/slide1.xml"
PRES="ppt/presentation.xml"
LINKS="ppt/_rels/presentation.xml.rels"
TYPES="[Content_Types].xml"

def files():
    with zipfile.ZipFile(io.BytesIO(generate("PPTX","Один\nДва\n"))) as z:
        return {n:z.read(n).decode() for n in z.namelist()}

def archive(f,symlink=False):
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w") as z:
        for name,value in f.items():
            i=zipfile.ZipInfo(name);i.filename=name;i.orig_filename=name
            if symlink and name==SLIDE:
                i.create_system=3;i.external_attr=0o120777<<16
            z.writestr(i,value)
    return out.getvalue()

def multi():
    f=files()
    f[PRES]=f[PRES].replace('<p:sldId id="256" r:id="rId1"/>','<p:sldId id="258" r:id="B"/><p:sldId id="256" r:id="rId1"/>')
    f[LINKS]=f[LINKS].replace("</Relationships>",f'<Relationship Id="B" Type="{R}/slide" Target="slides/slide2.xml"/></Relationships>')
    f[TYPES]=f[TYPES].replace("</Types>",f'<Override PartName="/ppt/slides/slide2.xml" ContentType="{M}slide+xml"/></Types>')
    f["ppt/slides/slide2.xml"]=f[SLIDE].replace("Один","Первый").replace("Два","S &amp; $")
    f["ppt/slides/slide2.xml"]=f["ppt/slides/slide2.xml"].replace('<a:t>Первый</a:t></a:r>','<a:t>Первый</a:t></a:r><a:br/><a:r><a:t>строка</a:t></a:r>')
    return f

def layout_graph():
    f=files()
    parts={
        "ppt/slideLayouts/slideLayout1.xml":(M+"slideLayout+xml",f'<p:sldLayout xmlns:p="{S}"/>'),
        "ppt/slideMasters/slideMaster1.xml":(M+"slideMaster+xml",f'<p:sldMaster xmlns:p="{S}"/>')}
    for n,(mime,xml) in parts.items():
        f[n]=xml
        f[TYPES]=f[TYPES].replace("</Types>",f'<Override PartName="/{n}" ContentType="{mime}"/></Types>')
    f[LINKS]=f[LINKS].replace("</Relationships>",f'<Relationship Id="M" Type="{R}/slideMaster" Target="slideMasters/slideMaster1.xml"/></Relationships>')
    f[PRES]=f[PRES].replace("<p:sldIdLst>",'<p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="M"/></p:sldMasterIdLst><p:sldIdLst>')
    def rel(kind,target):
        return f'<Relationships xmlns="{P}"><Relationship Id="rId1" Type="{R}/{kind}" Target="{target}"/></Relationships>'
    f["ppt/slides/_rels/slide1.xml.rels"]=rel("slideLayout","../slideLayouts/slideLayout1.xml")
    f["ppt/slideLayouts/_rels/slideLayout1.xml.rels"]=rel("slideMaster","../slideMasters/slideMaster1.xml")
    f["ppt/slideMasters/_rels/slideMaster1.xml.rels"]=rel("slideLayout","../slideLayouts/slideLayout1.xml")
    return f

class PPTXTests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup)
        self.root=Path(d.name);self.svc=ReaderService(self.root/"store")
    def read(self,f,**kwargs):
        raw=archive(f,**kwargs)
        return self.svc.read(io.BytesIO(raw),len(raw),".pptx","auto")
    def rejected(self,f,code,**kwargs):
        m=self.read(f,**kwargs)
        self.assertNotEqual(m["gate"],"READY",m)
        self.assertEqual(m["error"],code,m)
        with self.assertRaises(ReaderError): self.svc.representation_bytes(m["run_id"])
    def test_gold_and_format_gate(self):
        row=run_case("PPTX",json.loads(FIXTURE.read_text(encoding="utf-8")),self.root)
        self.assertEqual(row["status"],"PASS",row);self.assertTrue(row["pptx_unit_gate"])
    def test_slide_order_runs_breaks(self):
        m=self.read(multi());self.assertEqual(m["gate"],"READY",m)
        e=json.loads(self.svc.representation_bytes(m["run_id"]))["extraction"]
        self.assertEqual([x["slide_id"] for x in e["slides"]],[258,256])
        self.assertEqual([x["raw_text"] for x in e["blocks"]],["Первый\nстрока\n","S & $\n","Один\n","Два\n"])
        self.assertEqual([x["member"] for x in e["units"]],["ppt/slides/slide2.xml"]*2+[SLIDE]*2)
    def test_multiple_shapes(self):
        f=files()
        start=f[SLIDE].index("<p:sp>");end=f[SLIDE].index("</p:sp>")+len("</p:sp>")
        shape=f[SLIDE][start:end].replace('id="2"','id="3"').replace("Один","Три").replace("Два","Четыре")
        f[SLIDE]=f[SLIDE][:end]+shape+f[SLIDE][end:]
        m=self.read(f);self.assertEqual(m["gate"],"READY",m)
        e=json.loads(self.svc.representation_bytes(m["run_id"]))["extraction"]
        self.assertEqual([(x["shape_id"],x["paragraph"]) for x in e["units"]],[(2,1),(2,2),(3,1),(3,2)])
        f[SLIDE]=f[SLIDE].replace('id="3"','id="2"');self.rejected(f,"PPTX_INVALID")
    def test_external_relationship(self):
        f=files();f[LINKS]=f[LINKS].replace('Target="slides/slide1.xml"','Target="https://invalid.example/" TargetMode="External"')
        self.rejected(f,"PPTX_COMPLEX_CONTENT")
    def test_traversal_and_symlink(self):
        for name in ("../evil.xml","ppt\\evil.xml","ppt/../evil.xml"):
            f=files();f[name]="x";self.rejected(f,"PPTX_UNSAFE_PATH")
        self.rejected(files(),"PPTX_UNSAFE_PATH",symlink=True)
        f=files();f[LINKS]=f[LINKS].replace('Target="slides/slide1.xml"','Target="../../evil.xml"')
        self.rejected(f,"PPTX_UNSAFE_PATH")
    def test_dtd_and_invalid_xml(self):
        f=files();f[SLIDE]='<!DOCTYPE sld>'+f[SLIDE];self.rejected(f,"PPTX_INVALID")
        f=files();f[SLIDE]="<bad";self.rejected(f,"PPTX_INVALID")
    def test_unsupported_content(self):
        for part in ("<p:graphicFrame/>","<p:pic/>","<p:grpSp/>"):
            f=files();f[SLIDE]=f[SLIDE].replace("</p:spTree>",part+"</p:spTree>")
            self.rejected(f,"PPTX_COMPLEX_CONTENT")
        for member in ("ppt/vbaProject.bin","ppt/notesSlides/notesSlide1.xml"):
            f=files();f[member]="x";self.rejected(f,"PPTX_COMPLEX_CONTENT")
        f=files();f[SLIDE]=f[SLIDE].replace("<p:sld ","<p:sld show=\"0\" ");self.rejected(f,"PPTX_COMPLEX_CONTENT")
    def test_fields_links_and_hidden_shape(self):
        for old,new in (("<a:r><a:t>Один</a:t></a:r>","<a:fld><a:t>Один</a:t></a:fld>"),
                        ('<p:cNvPr id="2" name="Text"/>','<p:cNvPr id="2" name="Text"><a:hlinkClick/></p:cNvPr>'),
                        ('id="2" name="Text"','id="2" name="Text" hidden="1"')):
            f=files();f[SLIDE]=f[SLIDE].replace(old,new);self.rejected(f,"PPTX_COMPLEX_CONTENT")
    def test_slide_graph_and_missing_reference(self):
        f=layout_graph();m=self.read(f);self.assertEqual(m["gate"],"READY",m)
        f=multi();f[PRES]=f[PRES].replace('id="258"','id="256"');self.rejected(f,"PPTX_INVALID")
        f=multi();f[PRES]=f[PRES].replace('<p:sldId id="258" r:id="B"/>','');self.rejected(f,"PPTX_INVALID")
    def test_repeat_and_locator_tamper(self):
        p=self.root/"file.pptx";p.write_bytes(archive(multi()))
        a=extract_pptx(p);b=copy.deepcopy(a);b["units"][0]["paragraph"]=2
        with self.assertRaises(ReaderError): verify_pptx(p,a,b,sha256_file(p),100000)
        with self.assertRaises(ReaderError): verify_pptx(p,b,b,sha256_file(p),100000)
    def test_character_limit(self):
        p=self.root/"file.pptx";p.write_bytes(archive(files()))
        with self.assertRaises(ReaderError) as err: extract_pptx(p,max_chars=2)
        self.assertEqual(err.exception.code,"LIMIT_EXCEEDED")
    def test_empty_and_blank_deck(self):
        f=files();f[SLIDE]=f[SLIDE].replace("Один","").replace("Два","")
        self.rejected(f,"EMPTY_INPUT")
    def test_http_preview_export(self):
        server=ReaderHTTPServer(0,self.svc)
        thread=threading.Thread(target=server.serve_forever,kwargs={"poll_interval":.02},daemon=True)
        thread.start();self.addCleanup(server.server_close);self.addCleanup(server.shutdown)
        def request(method,path,body=None,auth=True):
            c=http.client.HTTPConnection("127.0.0.1",server.server_port,timeout=10)
            try:
                h={"Origin":server.origin}
                if auth: h["X-Alina-Reader-Token"]=server.token
                if body is not None: h.update({"Content-Type":"application/octet-stream","X-File-Extension":".pptx"})
                c.request(method,path,body,h);r=c.getresponse();return r.status,r.read()
            finally: c.close()
        status,raw=request("POST","/api/reader/jobs",archive(multi()))
        self.assertEqual(status,200)
        m=json.loads(raw);self.assertEqual(m["gate"],"READY",m)
        base="/api/reader/jobs/"+m["run_id"]
        status,raw=request("GET",base+"/preview")
        self.assertEqual(status,200)
        self.assertEqual(json.loads(raw)["blocks"][0]["locator"]["slide_id"],258)
        status,raw=request("GET",base+"/export")
        self.assertEqual(status,200)
        self.assertEqual(hashlib.sha256(raw).hexdigest(),m["receipt"]["representation_sha256"])
        self.assertEqual(request("GET",base+"/export",auth=False)[0],403)
