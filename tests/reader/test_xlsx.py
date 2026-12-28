"""DR-15.04: original XLSX containers, lexical and safety gates."""
import copy
import hashlib
import http.client
import threading
import io
import json
from pathlib import Path
import tempfile
import unittest
import zipfile
from src.alina_reader.core import ReaderError, sha256_file
from src.alina_reader.service import ReaderService
from src.alina_reader.server import ReaderHTTPServer
from src.alina_reader.xlsx_text import extract_xlsx, verify_xlsx
from evals.reader.format_probe import generate, run_case, FIXTURE

S="http://schemas.openxmlformats.org/spreadsheetml/2006/main"
R="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
M="application/vnd.openxmlformats-officedocument.spreadsheetml."
SHEET="xl/worksheets/sheet1.xml"
BOOK="xl/workbook.xml"
LINKS="xl/_rels/workbook.xml.rels"
TYPES="[Content_Types].xml"

def files():
    with zipfile.ZipFile(io.BytesIO(generate("XLSX","Один\nДва\n"))) as z:
        return {n:z.read(n).decode() for n in z.namelist()}

def archive(f,symlink=False):
    out=io.BytesIO()
    with zipfile.ZipFile(out,"w") as z:
        for name,value in f.items():
            i=zipfile.ZipInfo(name);i.filename=name;i.orig_filename=name
            if symlink and name==SHEET:
                i.create_system=3;i.external_attr=0o120777<<16
            z.writestr(i,value)
    return out.getvalue()

def sheet(body):
    return f'<worksheet xmlns="{S}"><sheetData>{body}</sheetData></worksheet>'

def multi():
    f=files()
    f[BOOK]=f[BOOK].replace("</sheets>",'<sheet name="Данные" sheetId="2" r:id="B"/></sheets>')
    f[LINKS]=f[LINKS].replace("</Relationships>",f'<Relationship Id="B" Type="{R}/worksheet" Target="worksheets/sheet2.xml"/><Relationship Id="S" Type="{R}/sharedStrings" Target="sharedStrings.xml"/></Relationships>')
    f[TYPES]=f[TYPES].replace("</Types>",f'<Override PartName="/xl/worksheets/sheet2.xml" ContentType="{M}worksheet+xml"/><Override PartName="/xl/sharedStrings.xml" ContentType="{M}sharedStrings+xml"/></Types>')
    f["xl/sharedStrings.xml"]=f'<sst xmlns="{S}"><si><t>Русский &amp; $</t></si></sst>'
    f["xl/worksheets/sheet2.xml"]=sheet('<row r="2"><c r="B2" t="s"><v>0</v></c><c r="C2"><v>1.20E+2</v></c><c r="D2" t="b"><v>1</v></c><c r="E2"><f>SUM(C2,1)</f><v>999</v></c><c r="F2"><f>NOW()</f></c></row>')
    return f

class XLSXTests(unittest.TestCase):
    def setUp(self):
        d=tempfile.TemporaryDirectory();self.addCleanup(d.cleanup)
        self.root=Path(d.name);self.svc=ReaderService(self.root/"store")
    def read(self,f,**kwargs):
        raw=archive(f,**kwargs)
        return self.svc.read(io.BytesIO(raw),len(raw),".xlsx","auto")
    def rejected(self,f,code,**kwargs):
        m=self.read(f,**kwargs)
        self.assertNotEqual(m["gate"],"READY",m)
        self.assertEqual(m["error"],code,m)
        with self.assertRaises(ReaderError): self.svc.representation_bytes(m["run_id"])
    def test_gold_and_format_gate(self):
        row=run_case("XLSX",json.loads(FIXTURE.read_text(encoding="utf-8")),self.root)
        self.assertEqual(row["status"],"PASS",row);self.assertTrue(row["xlsx_unit_gate"])
    def test_multiple_sheets_shared_strings_formulas(self):
        m=self.read(multi());self.assertEqual(m["gate"],"READY",m)
        rep=json.loads(self.svc.representation_bytes(m["run_id"]));e=rep["extraction"]
        self.assertEqual([x["sheet_name"] for x in e["sheets"]],["GOLD-001","Данные"])
        self.assertEqual([x["raw_text"] for x in e["blocks"]],["Один\n","Два\n","Русский & $\n","1.20E+2\n","1\n","=SUM(C2,1)\n","=NOW()\n"])
        self.assertEqual(e["units"][-2]["cached_value"],"999")
        self.assertIsNone(e["units"][-1]["cached_value"])
        self.assertEqual(rep["quality"]["formula_evaluation"],"NOT_PERFORMED")
    def test_external_relationship(self):
        f=files();f[LINKS]=f[LINKS].replace('Target="worksheets/sheet1.xml"','Target="https://invalid.example/" TargetMode="External"')
        self.rejected(f,"XLSX_COMPLEX_CONTENT")
    def test_traversal_and_symlink(self):
        for name in ("../evil.xml","xl\\evil.xml","xl/../evil.xml"):
            f=files();f[name]="x";self.rejected(f,"XLSX_UNSAFE_PATH")
        self.rejected(files(),"XLSX_UNSAFE_PATH",symlink=True)
    def test_dtd_and_invalid_xml(self):
        f=files();f[SHEET]='<!DOCTYPE worksheet>'+f[SHEET];self.rejected(f,"XLSX_INVALID")
        f=files();f[SHEET]="<bad";self.rejected(f,"XLSX_INVALID")
    def test_cells_order_and_ref(self):
        for body in ('<row r="1"><c r="A1"><v>2</v></c><c r="A1"><v>3</v></c></row>','<row r="1"><c r="A2"><v>2</v></c></row>','<row r="1"><c r="XFE1"><v>2</v></c></row>'):
            f=files();f[SHEET]=sheet(body);self.rejected(f,"XLSX_INVALID")
    def test_unsupported_content(self):
        for body in ('<row r="1"><c r="A1" s="1"><v>2</v></c></row>','<row r="1"><c r="A1"><f t="shared">SUM(1)</f></c></row>'):
            f=files();f[SHEET]=sheet(body);self.rejected(f,"XLSX_COMPLEX_CONTENT")
        f=files();f["xl/vbaProject.bin"]="macro";self.rejected(f,"XLSX_COMPLEX_CONTENT")
        f=files();f[BOOK]=f[BOOK].replace('sheetId="1"','sheetId="1" state="hidden"');self.rejected(f,"XLSX_COMPLEX_CONTENT")
    def test_invalid_shared_string(self):
        f=multi();f["xl/worksheets/sheet2.xml"]=f["xl/worksheets/sheet2.xml"].replace("<v>0</v>","<v>9</v>")
        self.rejected(f,"XLSX_INVALID")
    def test_repeat_and_locator_tamper(self):
        p=self.root/"file.xlsx";p.write_bytes(archive(multi()))
        a=extract_xlsx(p);b=copy.deepcopy(a);b["units"][0]["cell"]="B1"
        with self.assertRaises(ReaderError): verify_xlsx(p,a,b,sha256_file(p),100000)
        with self.assertRaises(ReaderError): verify_xlsx(p,b,b,sha256_file(p),100000)
    def test_character_limit(self):
        p=self.root/"file.xlsx";p.write_bytes(archive(files()))
        with self.assertRaises(ReaderError) as err: extract_xlsx(p,max_chars=2)
        self.assertEqual(err.exception.code,"LIMIT_EXCEEDED")

    def test_http_preview_export(self):
        server=ReaderHTTPServer(0,self.svc)
        thread=threading.Thread(target=server.serve_forever,kwargs={"poll_interval":.02},daemon=True)
        thread.start();self.addCleanup(server.server_close);self.addCleanup(server.shutdown)
        def request(method,path,body=None,auth=True):
            c=http.client.HTTPConnection("127.0.0.1",server.server_port,timeout=10)
            try:
                h={"Origin":server.origin}
                if auth: h["X-Alina-Reader-Token"]=server.token
                if body is not None: h.update({"Content-Type":"application/octet-stream","X-File-Extension":".xlsx"})
                c.request(method,path,body,h);r=c.getresponse();return r.status,r.read()
            finally: c.close()
        status,raw=request("POST","/api/reader/jobs",archive(multi()))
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

    def test_inert_office_metadata(self):
        f=files()
        f[BOOK]=f[BOOK].replace("<sheets>","<workbookPr/><workbookProtection/><sheets>").replace("</sheets>","</sheets><definedNames/><calcPr fullCalcOnLoad=\"1\"/>")
        f[SHEET]=sheet('<row r="1"><c r="A1"><f>1+2</f><v></v></c></row>').replace("<sheetData>","<sheetPr><outlinePr/></sheetPr><sheetData>")
        f[LINKS]=f[LINKS].replace("</Relationships>",f'<Relationship Id="styles" Type="{R}/styles" Target="styles.xml"/></Relationships>')
        f[TYPES]=f[TYPES].replace("</Types>",f'<Override PartName="/xl/styles.xml" ContentType="{M}styles+xml"/></Types>')
        f["xl/styles.xml"]=f'<styleSheet xmlns="{S}"/>'
        m=self.read(f);self.assertEqual(m["gate"],"READY",m)
        e=json.loads(self.svc.representation_bytes(m["run_id"]))["extraction"]
        self.assertIsNone(e["units"][0]["cached_value"])
        self.assertEqual(e["blocks"][0]["raw_text"],"=1+2\n")
        f[BOOK]=f[BOOK].replace("<workbookProtection/>",'<workbookProtection lockStructure="1"/>')
        self.rejected(f,"XLSX_COMPLEX_CONTENT")
