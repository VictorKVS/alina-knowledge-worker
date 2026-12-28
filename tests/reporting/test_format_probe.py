import io
import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile
from xml.etree import ElementTree

from evals.reader.format_probe import CASES, FIXTURE, compare, generate, run_case, run_suite, ocr_metrics
from evals.reader.run_report import classify_formats


class FormatTests(unittest.TestCase):
    def setUp(self):
        self.gold=json.loads(FIXTURE.read_text(encoding="utf-8"))
        self.text=self.gold["text"]

    def test_txt_encodings(self):
        for case,codec in [("TXT_UTF8","utf-8"),("TXT_UTF8_BOM","utf-8-sig"),("TXT_CP1251","cp1251"),("TXT_UTF16LE","utf-16")]:
            self.assertEqual(generate(case,self.text).decode(codec),self.text)

    def test_docx_epub_original_containers(self):
        for case,member,tag in [("DOCX","word/document.xml","{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t"),
                                ("EPUB","doc.xhtml","{http://www.w3.org/1999/xhtml}p")]:
            with ZipFile(io.BytesIO(generate(case,self.text))) as z:
                self.assertIsNone(z.testzip())
                self.assertEqual([x.text for x in ElementTree.fromstring(z.read(member)).iter(tag)],self.gold["critical_lines"])

    def test_comparison_detects_missing_line(self):
        actual=self.text.replace(self.gold["critical_lines"][3]+"\n","")
        m=compare(self.text,actual,self.gold["critical_lines"])
        self.assertEqual(m["missing_line_ids"],[4])
        self.assertFalse(m["normalized_equal"])
        self.assertLess(m["character_similarity"],1)

    def test_newline_policy(self):
        m=compare(self.text,self.text.replace("\n","\r\n").rstrip("\r\n"),self.gold["critical_lines"])
        self.assertTrue(m["normalized_equal"])
        self.assertFalse(m["exact_text"])

    def test_dependencies_not_success(self):
        with tempfile.TemporaryDirectory() as d,patch("evals.reader.format_probe.generate",side_effect=ImportError()):
            r=run_case("PNG",self.gold,Path(d))
        self.assertEqual(r["status"],"BLOCKED")
        self.assertIsNone(r["comparison"])

    def test_original_format_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            with patch.dict(CASES,{"EPUB":(".unsupported","auto")}):
                r=run_case("EPUB",self.gold,Path(d))
        self.assertEqual(r["generation"],"PASS")
        self.assertEqual(r["status"],"UNSUPPORTED")
        self.assertTrue(r["safe_rejection"])
        self.assertIsNone(r["comparison"])

    def test_missing_case_not_pass(self):
        self.assertEqual(classify_formats({"profile":"DR-QA-FORMAT-001","rows":[]},0)["status"],"ERROR")

    def test_suite_counts_and_gate(self):
        result=run_suite()
        self.assertEqual(set(x["id"] for x in result["rows"]),set(CASES))
        code=1 if any(x["status"] in {"FAIL","ERROR"} for x in result["rows"]) else 2 if any(x["status"] in {"UNSUPPORTED","BLOCKED"} for x in result["rows"]) else 0
        stage=classify_formats(result,code)
        self.assertEqual(stage["status"],"FAIL" if code==1 else "BLOCKED" if code==2 else "PASS")
        self.assertEqual(stage["passed"],sum(x["status"]=="PASS" for x in result["rows"]))
        self.assertTrue(all(x["status"]=="PASS" for x in result["rows"] if x["id"] in {"ODP","ODS","ODT","PPTX","XLSX","EPUB","RTF","HTML","DOCX","PDF_TEXT","TXT_UTF8","TXT_UTF8_BOM","TXT_CP1251","TXT_UTF16LE"}))
        self.assertEqual(classify_formats(result,0)["status"],"FAIL" if code else "PASS")

    def test_html_gate_required(self):
        result=run_suite()
        code=1 if any(x["status"] in {"FAIL","ERROR"} for x in result["rows"]) else 2 if any(x["status"] in {"UNSUPPORTED","BLOCKED"} for x in result["rows"]) else 0
        for key in ("html_unit_gate","exact_text"):
            bad=copy.deepcopy(result)
            row=next(x for x in bad["rows"] if x["id"]=="HTML")
            self.assertEqual(row["status"],"PASS",row)
            if key=="html_unit_gate":
                row[key]=False
            else:
                row["comparison"][key]=False
            self.assertEqual(classify_formats(bad,code)["status"],"ERROR")

    def test_rtf_gate_required(self):
        result=run_suite()
        code=1 if any(x["status"] in {"FAIL","ERROR"} for x in result["rows"]) else 2 if any(x["status"] in {"UNSUPPORTED","BLOCKED"} for x in result["rows"]) else 0
        for key in ("rtf_unit_gate","exact_text"):
            bad=copy.deepcopy(result)
            row=next(x for x in bad["rows"] if x["id"]=="RTF")
            self.assertEqual(row["status"],"PASS",row)
            if key=="rtf_unit_gate":
                row[key]=False
            else:
                row["comparison"][key]=False
            self.assertEqual(classify_formats(bad,code)["status"],"ERROR")

    def test_epub_gate_required(self):
        result=run_suite()
        code=1 if any(x["status"] in {"FAIL","ERROR"} for x in result["rows"]) else 2 if any(x["status"] in {"UNSUPPORTED","BLOCKED"} for x in result["rows"]) else 0
        for key in ("epub_unit_gate","exact_text"):
            bad=copy.deepcopy(result)
            row=next(x for x in bad["rows"] if x["id"]=="EPUB")
            self.assertEqual(row["status"],"PASS",row)
            if key=="epub_unit_gate": row[key]=False
            else: row["comparison"][key]=False
            self.assertEqual(classify_formats(bad,code)["status"],"ERROR")

    def test_xlsx_gate_required(self):
        result=run_suite()
        code=1 if any(x["status"] in {"FAIL","ERROR"} for x in result["rows"]) else 2 if any(x["status"] in {"UNSUPPORTED","BLOCKED"} for x in result["rows"]) else 0
        for key in ("xlsx_unit_gate","exact_text"):
            bad=copy.deepcopy(result)
            row=next(x for x in bad["rows"] if x["id"]=="XLSX")
            self.assertEqual(row["status"],"PASS",row)
            if key=="xlsx_unit_gate": row[key]=False
            else: row["comparison"][key]=False
            self.assertEqual(classify_formats(bad,code)["status"],"ERROR")

    def test_pptx_gate_required(self):
        result=run_suite()
        code=1 if any(x["status"] in {"FAIL","ERROR"} for x in result["rows"]) else 2 if any(x["status"] in {"UNSUPPORTED","BLOCKED"} for x in result["rows"]) else 0
        for key in ("pptx_unit_gate","exact_text"):
            bad=copy.deepcopy(result)
            row=next(x for x in bad["rows"] if x["id"]=="PPTX")
            self.assertEqual(row["status"],"PASS",row)
            if key=="pptx_unit_gate": row[key]=False
            else: row["comparison"][key]=False
            self.assertEqual(classify_formats(bad,code)["status"],"ERROR")

    def test_odt_gate_required(self):
        result=run_suite()
        code=1 if any(x["status"] in {"FAIL","ERROR"} for x in result["rows"]) else 2 if any(x["status"] in {"UNSUPPORTED","BLOCKED"} for x in result["rows"]) else 0
        for key in ("odt_unit_gate","exact_text"):
            bad=copy.deepcopy(result)
            row=next(x for x in bad["rows"] if x["id"]=="ODT")
            self.assertEqual(row["status"],"PASS",row)
            if key=="odt_unit_gate": row[key]=False
            else: row["comparison"][key]=False
            self.assertEqual(classify_formats(bad,code)["status"],"ERROR")

    def test_ods_gate_required(self):
        result=run_suite()
        code=1 if any(x["status"] in {"FAIL","ERROR"} for x in result["rows"]) else 2 if any(x["status"] in {"UNSUPPORTED","BLOCKED"} for x in result["rows"]) else 0
        for key in ("ods_unit_gate","exact_text"):
            bad=copy.deepcopy(result)
            row=next(x for x in bad["rows"] if x["id"]=="ODS")
            self.assertEqual(row["status"],"PASS",row)
            if key=="ods_unit_gate": row[key]=False
            else: row["comparison"][key]=False
            self.assertEqual(classify_formats(bad,code)["status"],"ERROR")

    def test_odp_gate_required(self):
        result=run_suite()
        code=1 if any(x["status"] in {"FAIL","ERROR"} for x in result["rows"]) else 2 if any(x["status"] in {"UNSUPPORTED","BLOCKED"} for x in result["rows"]) else 0
        for key in ("odp_unit_gate","exact_text"):
            bad=copy.deepcopy(result)
            row=next(x for x in bad["rows"] if x["id"]=="ODP")
            self.assertEqual(row["status"],"PASS",row)
            if key=="odp_unit_gate": row[key]=False
            else: row["comparison"][key]=False
            self.assertEqual(classify_formats(bad,code)["status"],"ERROR")

    def test_ocr_metrics(self):
        self.assertEqual(ocr_metrics("a b\n","a c\n"),{"cer":1/3,"wer":1/2})
        self.assertEqual(ocr_metrics("abc\n","abc"),{"cer":0,"wer":0})
