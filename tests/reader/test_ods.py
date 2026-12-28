"""DR-15.07: ODS synthetic containers, repetition, formula/cache and strict gates."""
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
from src.alina_reader.ods_text import extract_ods, verify_ods
from evals.reader.format_probe import generate, run_case, FIXTURE

CONTENT="content.xml"
MANIFEST="META-INF/manifest.xml"
O="urn:oasis:names:tc:opendocument:xmlns:office:1.0"
T="urn:oasis:names:tc:opendocument:xmlns:text:1.0"
B="urn:oasis:names:tc:opendocument:xmlns:table:1.0"
S="urn:oasis:names:tc:opendocument:xmlns:style:1.0"

def files():
    with zipfile.ZipFile(io.BytesIO(generate("ODS","Один\nДва\n"))) as z:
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
    return f'<office:document-content xmlns:office="{O}" xmlns:text="{T}" xmlns:table="{B}" xmlns:of="urn:oasis:names:tc:opendocument:xmlns:of:1.2" office:version="1.3"><office:body><office:spreadsheet>{body}</office:spreadsheet></office:body></office:document-content>'

def sheet(rows,name="Данные"):
    return f'<table:table table:name="{name}">{rows}</table:table>'

def row(cells,attr=""):
    return f'<table:table-row {attr}>{cells}</table:table-row>'

def cell(attr="",text=None):
    if text is None: return f'<table:table-cell {attr}/>'
    return f'<table:table-cell {attr}><text:p>{text}</text:p></table:table-cell>'

def with_part(f,name,content,mime="text/xml"):
    f[name]=content
    f[MANIFEST]=f[MANIFEST].replace("</manifest:manifest>",f'<manifest:file-entry manifest:full-path="{name}" manifest:media-type="{mime}"/></manifest:manifest>')
    return f

class ODSTests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup)
        self.root=Path(d.name);self.svc=ReaderService(self.root/"store")
    def read(self,f,**kwargs):
        raw=archive(f,**kwargs)
        return self.svc.read(io.BytesIO(raw),len(raw),".ods","auto")
    def rejected(self,f,code,**kwargs):
        m=self.read(f,**kwargs)
        self.assertNotEqual(m["gate"],"READY",m)
        self.assertEqual(m["error"],code,m)
        with self.assertRaises(ReaderError): self.svc.representation_bytes(m["run_id"])
    def payload(self,f):
        m=self.read(f);self.assertEqual(m["gate"],"READY",m)
        return json.loads(self.svc.representation_bytes(m["run_id"]))
    def test_gold_and_format_gate(self):
        r=run_case("ODS",json.loads(FIXTURE.read_text(encoding="utf-8")),self.root)
        self.assertEqual(r["status"],"PASS",r);self.assertTrue(r["ods_unit_gate"])
    def test_repeated_rows_columns_and_sparse_cells(self):
        f=files()
        a=row(cell('table:number-columns-repeated="2"')+cell('office:value-type="string" table:number-columns-repeated="2"',"Ряд"),'table:number-rows-repeated="2"')
        blank=row(cell('table:number-columns-repeated="16384"'),'table:number-rows-repeated="1048573"')
        last=row(cell('office:value-type="float" office:value="3.40"'))
        f[CONTENT]=doc(sheet(a+blank+last)+sheet(row(cell('office:value-type="string"',"Вторая")),"Лист 2"))
        e=self.payload(f)["extraction"]
        self.assertEqual([u["cell"] for u in e["units"]],["C1","D1","C2","D2","A1048576","A1"])
        self.assertEqual([u["sheet_index"] for u in e["units"]],[1,1,1,1,1,2])
        self.assertEqual([b["raw_text"] for b in e["blocks"]],["Ряд\n"]*4+["3.40\n","Вторая\n"])
    def test_typed_values_formula_cache_and_display(self):
        f=files()
        cells=cell('office:value-type="boolean" office:boolean-value="true"',"TRUE")+cell('office:value-type="currency" office:value="12.50" office:currency="EUR"',"12,50 €")+cell('office:value-type="float" office:value="999" table:formula="of:=SUM([.A1:.B1])"',"999")+cell('table:formula="of:=NOW()"')+cell('office:value-type="string" office:string-value="source"',"display")
        f[CONTENT]=doc(sheet(row(cells)))
        rep=self.payload(f);e=rep["extraction"]
        self.assertEqual([b["raw_text"] for b in e["blocks"]],["true\n","12.50\n","of:=SUM([.A1:.B1])\n","of:=NOW()\n","source\n"])
        self.assertEqual(e["units"][1]["currency"],"EUR")
        self.assertEqual(e["units"][1]["display_text"],"12,50 €")
        self.assertEqual(e["units"][2]["cached_value"],"999")
        self.assertIsNone(e["units"][3]["cached_value"])
        self.assertEqual(e["units"][4]["display_text"],"display")
        self.assertEqual(rep["quality"]["formula_evaluation"],"NOT_PERFORMED")
    def test_whitespace_and_paragraphs(self):
        f=files();f[CONTENT]=doc(sheet(row('<table:table-cell office:value-type="string"><text:p> A <text:span> B</text:span><text:s text:c="2"/>C<text:tab/>D</text:p><text:p>Two</text:p></table:table-cell>')))
        self.assertEqual(self.payload(f)["extraction"]["blocks"][0]["raw_text"],"A B  C\tD\nTwo\n")
    def test_repeat_formula_refused(self):
        for r in (row(cell('table:formula="of:=1+2" table:number-columns-repeated="2"')),row(cell('table:formula="of:=1+2"'),'table:number-rows-repeated="2"')):
            f=files();f[CONTENT]=doc(sheet(r));self.rejected(f,"ODS_COMPLEX_CONTENT")
    def test_limits_and_invalid_repeats(self):
        for r in (row(cell('table:number-columns-repeated="16385"')),row(cell('office:value-type="string"',"x"),'table:number-rows-repeated="10001"')):
            f=files();f[CONTENT]=doc(sheet(r));self.rejected(f,"LIMIT_EXCEEDED")
        f=files();f[CONTENT]=doc(sheet(row(cell('table:number-columns-repeated="0"'))));self.rejected(f,"ODS_INVALID")
    def test_invalid_type_and_hidden(self):
        for attr in ('office:value-type="float" office:value="bad"','office:value-type="boolean" office:boolean-value="maybe"','office:value-type="float" office:value="1" office:string-value="x"'):
            f=files();f[CONTENT]=doc(sheet(row(cell(attr))));self.rejected(f,"ODS_INVALID")
        f=files();f[CONTENT]=doc(sheet(row(cell('office:value-type="string"',"x"),'table:visibility="collapse"')));self.rejected(f,"ODS_COMPLEX_CONTENT")
        f=with_part(files(),"styles.xml",f'<office:document-styles xmlns:office="{O}" xmlns:table="{B}" xmlns:style="{S}"><style:style><style:table-properties table:display="false"/></style:style></office:document-styles>')
        self.rejected(f,"ODS_COMPLEX_CONTENT")
    def test_unsupported_content(self):
        for c in ('<table:covered-table-cell/>',cell('table:number-columns-spanned="2"'),'<table:table-cell office:value-type="string"><text:p><text:a>link</text:a></text:p></table:table-cell>',cell('office:value-type="date" office:date-value="2026-01-01"')):
            f=files();f[CONTENT]=doc(sheet(row(c)));self.rejected(f,"ODS_COMPLEX_CONTENT")
        for member in ("Scripts/script.py","Pictures/a.png"):
            f=files();f[member]="x";self.rejected(f,"ODS_COMPLEX_CONTENT")
    def test_mimetype_manifest_and_encryption(self):
        self.rejected(files(),"ODS_INVALID",compress_mime=True)
        f=files();f["mimetype"]="application/vnd.oasis.opendocument.text";self.rejected(f,"ODS_COMPLEX_CONTENT")
        f=files();f[MANIFEST]=f[MANIFEST].replace('manifest:full-path="content.xml"','manifest:full-path="other.xml"');self.rejected(f,"ODS_INVALID")
        f=files();f[MANIFEST]=f[MANIFEST].replace('manifest:media-type="text/xml"/>','manifest:media-type="text/xml"><manifest:encryption-data/></manifest:file-entry>');self.rejected(f,"ODS_COMPLEX_CONTENT")
    def test_traversal_and_symlink(self):
        for name in ("../evil.xml","META-INF\\evil.xml","META-INF/../evil.xml"):
            f=files();f[name]="x";self.rejected(f,"ODS_UNSAFE_PATH")
        self.rejected(files(),"ODS_UNSAFE_PATH",symlink=True)
    def test_dtd_and_invalid_xml(self):
        f=files();f[CONTENT]='<!DOCTYPE office:document-content>'+f[CONTENT];self.rejected(f,"ODS_INVALID")
        f=files();f[CONTENT]="<bad";self.rejected(f,"ODS_INVALID")
    def test_odf_14_print_metadata_and_empty_configuration(self):
        f=with_part(files(),"Configurations2/","","application/vnd.sun.xml.ui.configuration")
        f[MANIFEST]=f[MANIFEST].replace('version="1.3"','version="1.4"')
        f[CONTENT]=f[CONTENT].replace('version="1.3"','version="1.4"')
        f=with_part(f,"styles.xml",f'<office:document-styles xmlns:office="{O}" xmlns:text="{T}" xmlns:style="{S}"><office:master-styles><style:master-page><style:header><text:p><text:sheet-name>???</text:sheet-name></text:p></style:header></style:master-page></office:master-styles></office:document-styles>')
        self.assertEqual(self.payload(f)["extraction"]["unit_count"],2)
        f["Configurations2/"]="not empty";self.rejected(f,"ODS_UNSAFE_PATH")
    def test_repeat_and_locator_tamper(self):
        p=self.root/"file.ods";p.write_bytes(archive(files()))
        a=extract_ods(p);b=copy.deepcopy(a);b["units"][0]["cell"]="B1"
        with self.assertRaises(ReaderError): verify_ods(p,a,b,sha256_file(p),100000)
        with self.assertRaises(ReaderError): verify_ods(p,b,b,sha256_file(p),100000)
    def test_empty(self):
        f=files();f[CONTENT]=doc(sheet(row(cell('table:number-columns-repeated="16384"'),'table:number-rows-repeated="1048576"')));self.rejected(f,"EMPTY_INPUT")
    def test_http_preview_export(self):
        server=ReaderHTTPServer(0,self.svc)
        thread=threading.Thread(target=server.serve_forever,kwargs={"poll_interval":.02},daemon=True)
        thread.start();self.addCleanup(server.server_close);self.addCleanup(server.shutdown)
        def request(method,path,body=None,auth=True):
            c=http.client.HTTPConnection("127.0.0.1",server.server_port,timeout=10)
            try:
                h={"Origin":server.origin}
                if auth: h["X-Alina-Reader-Token"]=server.token
                if body is not None: h.update({"Content-Type":"application/octet-stream","X-File-Extension":".ods"})
                c.request(method,path,body,h);r=c.getresponse();return r.status,r.read()
            finally: c.close()
        status,raw=request("POST","/api/reader/jobs",archive(files()))
        self.assertEqual(status,200)
        m=json.loads(raw);self.assertEqual(m["gate"],"READY",m)
        base="/api/reader/jobs/"+m["run_id"]
        status,raw=request("GET",base+"/preview")
        self.assertEqual(status,200)
        self.assertEqual(json.loads(raw)["blocks"][0]["locator"]["cell"],"A1")
        status,raw=request("GET",base+"/export")
        self.assertEqual(status,200)
        self.assertEqual(hashlib.sha256(raw).hexdigest(),m["receipt"]["representation_sha256"])
        self.assertEqual(request("GET",base+"/export",auth=False)[0],403)

    def test_inert_calc_settings_and_empty_form(self):
        f=files()
        f[CONTENT]=doc('<table:calculation-settings><table:iteration table:maximum-difference="0.0001"/></table:calculation-settings>'+sheet('<office:forms xmlns:form="urn:oasis:names:tc:opendocument:xmlns:form:1.0" form:automatic-focus="false" form:apply-design-mode="false"/>'+row(cell('table:formula="of:=1+2" office:value-type="float" office:value="3"'))))
        self.assertEqual(self.payload(f)["extraction"]["units"][0]["cached_value"],"3")
        f[CONTENT]=f[CONTENT].replace('form:apply-design-mode="false"','form:apply-design-mode="true"')
        self.rejected(f,"ODS_COMPLEX_CONTENT")
        f[CONTENT]=f[CONTENT].replace('form:apply-design-mode="true"/>','form:apply-design-mode="false"><office:script/></office:forms>')
        self.rejected(f,"ODS_COMPLEX_CONTENT")
