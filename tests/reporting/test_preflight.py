import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from src.alina_reader import preflight as p
from importlib.metadata import PackageNotFoundError

class PreflightTests(unittest.TestCase):
    def test_missing_package(self):
        with patch.object(p.importlib.metadata,"version",side_effect=PackageNotFoundError):
            self.assertEqual(p.probe_package({"name":"x","module":"x"})["status"],"MISSING")

    def test_version_mismatch(self):
        with patch.object(p.importlib.metadata,"version",return_value="1.0"),patch.object(p.importlib,"import_module"):
            self.assertEqual(p.probe_package({"name":"x","module":"x","expected":"2.0"})["status"],"VERSION_MISMATCH")

    def test_import_error(self):
        with patch.object(p.importlib.metadata,"version",return_value="1.0"),patch.object(p.importlib,"import_module",side_effect=ImportError):
            self.assertEqual(p.probe_package({"name":"x","module":"x"})["status"],"ERROR")

    def test_ocr_missing(self):
        with patch.object(p,"tesseract_binary",return_value=None):
            self.assertEqual(p.probe_ocr()["rus"]["status"],"MISSING")

    def test_ocr_lang_separate(self):
        with patch.object(p,"tesseract_binary",return_value="tesseract"),patch.object(p,"command_output",side_effect=["tesseract 5.5.0","List of available languages (1):\neng\n"]):
            rows=p.probe_ocr()
            self.assertEqual(rows["tesseract"]["status"],"AVAILABLE")
            self.assertEqual(rows["eng"]["status"],"AVAILABLE")
            self.assertEqual(rows["rus"]["status"],"MISSING")

    def test_project_local_ocr(self):
        with tempfile.TemporaryDirectory() as d,patch.dict(os.environ,{},clear=True):
            root=Path(d);data=root/"data"/"ocr-tessdata"
            (data/"configs").mkdir(parents=True)
            for name in ("eng.traineddata","rus.traineddata","configs/tsv"):
                (data/name).touch()
            self.assertEqual(p.configure_local_ocr(root),"PROJECT_LOCAL")
            self.assertEqual(os.environ["TESSDATA_PREFIX"],str(data))

    def test_explicit_config_precedence(self):
        with patch.dict(os.environ,{"TESSDATA_PREFIX":"operator-config"}):
            self.assertEqual(p.configure_local_ocr(),"EXPLICIT_ENV")
            self.assertEqual(os.environ["TESSDATA_PREFIX"],"operator-config")

    def test_version_path_not_reported(self):
        self.assertIsNone(p.result("AVAILABLE","C:/Users/private/file")["version"])

    def test_capability_isolated(self):
        with patch.object(p,"probe_ocr",return_value={k:p.result("MISSING") for k in ("tesseract","rus","eng")}),patch.object(p,"probe_package",return_value=p.result("AVAILABLE")),patch.object(p,"probe_browser",return_value=p.result("MISSING")):
            r=p.inventory()
        self.assertEqual(r["capabilities"]["TXT"]["status"],"AVAILABLE")
        self.assertEqual(r["capabilities"]["HTML"]["status"],"AVAILABLE")
        self.assertEqual(r["capabilities"]["RTF"]["status"],"AVAILABLE")
        self.assertEqual(r["capabilities"]["EPUB"]["status"],"AVAILABLE")
        self.assertEqual(r["capabilities"]["XLSX"]["status"],"AVAILABLE")
        self.assertEqual(r["capabilities"]["PPTX"]["status"],"AVAILABLE")
        self.assertEqual(r["capabilities"]["ODT"]["status"],"AVAILABLE")
        self.assertEqual(r["capabilities"]["ODS"]["status"],"AVAILABLE")
        self.assertEqual(r["capabilities"]["ODP"]["status"],"AVAILABLE")
        self.assertEqual(r["capabilities"]["OCR_IMAGE"]["status"],"BLOCKED")
        self.assertEqual(r["capabilities"]["PDF"]["status"],"AVAILABLE")

    def test_requirements_registry_pins(self):
        import json
        root=p.ROOT
        pins={}
        for name in ("reader-pdf.txt","reader-ocr.txt","reader-qa.txt"):
            for line in (root/"requirements"/name).read_text().splitlines():
                if "==" in line:
                    k,v=line.split("==");pins[k.lower()]=v
        components=json.loads(p.REGISTRY.read_text())["components"]
        for c in components:
            if c["kind"]=="package":
                self.assertEqual(pins[c.get("distribution",c["name"]).lower()],c["expected"])
