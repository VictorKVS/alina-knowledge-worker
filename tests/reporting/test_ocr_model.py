import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image
from evals.reader.ocr_model_probe import prepare,model_environment,model_hashes,PROFILES

class OCRModelTests(unittest.TestCase):
    def test_upscale(self):
        with Image.new("RGB",(10,20),"white") as im:
            with prepare(im,"UPSCALE2_CONTRAST") as out:
                self.assertEqual(out.size,(20,40))
            self.assertEqual(im.size,(10,20))
    def test_original_copy(self):
        with Image.new("RGB",(10,20)) as im:
            with prepare(im,"ORIGINAL") as out:
                self.assertIsNot(im,out)
                self.assertEqual(im.tobytes(),out.tobytes())
    def test_environment_restored(self):
        with patch.dict(os.environ,{"TESSDATA_PREFIX":"prior"}):
            with model_environment(Path("alternative")):
                self.assertEqual(os.environ["TESSDATA_PREFIX"],"alternative")
            self.assertEqual(os.environ["TESSDATA_PREFIX"],"prior")
    def test_missing_model(self):
        with tempfile.TemporaryDirectory() as d:
            self.assertIsNone(model_hashes(Path(d)))
    def test_factorial(self):
        self.assertEqual(set(PROFILES.values()),{(m,p) for m in ("FAST","BEST") for p in ("ORIGINAL","UPSCALE2_CONTRAST")})
