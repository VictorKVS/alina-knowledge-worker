"""DR-09 deterministic contract tests; no language files or model calls required."""
import copy
import hashlib
import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image
from src.alina_reader.core import ReaderError
from src.alina_reader.ocr import parse_tsv,extract_ocr,verify_ocr,check_pixels,get_engine
from src.alina_reader.service import ReaderService

HEADER="level\tpage_num\tblock_num\tpar_num\tline_num\tword_num\tleft\ttop\twidth\theight\tconf\ttext\n"
ROW="5\t1\t1\t1\t1\t1\t10\t20\t30\t10\t90\tText\n"

class OCRTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.p=self.root/"sample.png"
        Image.new("RGB",(200,100),"white").save(self.p)
        self.sha=hashlib.sha256(self.p.read_bytes()).hexdigest()

    def test_tsv(self):
        self.assertEqual(parse_tsv((HEADER+ROW).encode(),200,100),[("Text\n",[10,20,40,30],90.0)])

    def test_tsv_invalid_box(self):
        with self.assertRaises(ReaderError):
            parse_tsv((HEADER+ROW).encode(),20,20)

    def test_tsv_nan(self):
        with self.assertRaises(ReaderError):
            parse_tsv((HEADER+ROW.replace("\t90\t","\tnan\t")).encode(),200,100)

    def test_tsv_empty(self):
        with self.assertRaises(ReaderError):
            parse_tsv(HEADER.encode(),200,100)

    def test_pixel_limit(self):
        with self.assertRaises(ReaderError):
            check_pixels(10000,10000)

    def test_missing_engine(self):
        with patch("src.alina_reader.preflight.shutil.which",return_value=None),patch("src.alina_reader.preflight.os.name","posix"):
            with self.assertRaises(ReaderError) as cm: get_engine()
        self.assertEqual(cm.exception.code,"OCR_DEPENDENCY_MISSING")

    def payload(self):
        with patch("src.alina_reader.ocr.get_engine",return_value=("fake","test")),patch("src.alina_reader.ocr.recognize_image",return_value=[("Text\n",[10,20,40,30],90.0)]):
            return extract_ocr(self.p,"png")

    def test_candidate_not_accuracy(self):
        a=self.payload()
        q=verify_ocr(self.p,a,a,self.sha,5000000)
        self.assertEqual(q["scope"],"OCR_CANDIDATE_ONLY")
        self.assertEqual(q["recognition_accuracy"],"NOT_ASSESSED")
        self.assertIsNone(q["byte_coverage"])

    def test_candidate_tamper(self):
        a=self.payload();b=copy.deepcopy(a);b["blocks"][0]["raw_text"]="changed"
        with self.assertRaises(ReaderError): verify_ocr(self.p,a,b,self.sha,5000000)

    def test_candidate_bad_locator(self):
        a=self.payload();a["blocks"][0]["locator"]["bbox_pixels"]=[0,0,500,500]
        with self.assertRaises(ReaderError): verify_ocr(self.p,a,a,self.sha,5000000)

    def test_service_candidate(self):
        s=ReaderService(self.root/"store");a=self.payload()
        def worker(source,result,*rest):
            result.write_text("{}")
            return a
        with patch.object(s,"_run_worker",side_effect=worker):
            raw=self.p.read_bytes();m=s.read(io.BytesIO(raw),len(raw),".png","auto")
        self.assertEqual(m["gate"],"READY",m)
        self.assertEqual(m["coverage_kind"],"ocr_candidates")
        self.assertEqual(json.loads(s.representation_bytes(m["run_id"]))["quality"]["recognition_accuracy"],"NOT_ASSESSED")

    def test_missing_language_refuses_export(self):
        s=ReaderService(self.root/"store")
        with patch.object(s,"_run_worker",side_effect=ReaderError("OCR_LANGUAGE_MISSING",review=True)):
            raw=self.p.read_bytes();m=s.read(io.BytesIO(raw),len(raw),".png","auto")
        self.assertEqual(m["error"],"OCR_LANGUAGE_MISSING")
        with self.assertRaises(ReaderError): s.representation_bytes(m["run_id"])

    def test_wrong_signature(self):
        s=ReaderService(self.root/"store")
        m=s.read(io.BytesIO(b"fake"),4,".png","auto")
        self.assertEqual(m["error"],"UNSUPPORTED_FORMAT")
