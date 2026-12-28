import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image, ImageDraw
from evals.reader.ocr_glyph_probe import (
    ALPHABET, PROFILES, TARGETS, classify, normalize, predict, summarize, validate_fonts, run_matrix
)

def glyph(kind):
    im=Image.new("L",(64,64),255)
    d=ImageDraw.Draw(im)
    if kind=="left": d.rectangle((15,5,21,55),fill=0); d.rectangle((15,48,44,55),fill=0)
    elif kind=="cross": d.rectangle((29,6,35,55),fill=0); d.rectangle((8,27,55,34),fill=0)
    else: d.rectangle((5,5,54,54),fill=0)
    return im

def rows():
    return [dict(font_index=i,profile=p,expected=c,predicted=c if c in TARGETS else None,
                 status=classify(c,c if c in TARGETS else None))
            for i in range(2) for p in PROFILES for c in ALPHABET]

class OCRGlyphTests(unittest.TestCase):
    def test_exact_and_non_target(self):
        templates={"S":[normalize(glyph("left"))],"X":[normalize(glyph("cross"))]}
        self.assertEqual(predict(glyph("left"),templates)[0],"S")
        self.assertIsNone(predict(glyph("cross"),templates)[0])
    def test_tie_abstains(self):
        a=normalize(glyph("left"))
        self.assertIsNone(predict(glyph("left"),{"5":[a],"S":[a]})[0])
    def test_distant_abstains(self):
        templates={"S":[normalize(glyph("left"))],"5":[normalize(glyph("cross"))]}
        self.assertIsNone(predict(glyph("filled"),templates)[0])
    def test_blank_and_size_limit(self):
        self.assertIsNone(normalize(Image.new("L",(64,64),255)))
        self.assertIsNone(normalize(Image.new("L",(257,64),0)))
    def test_duplicate_font_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            paths=[Path(d)/str(i) for i in range(4)]
            for i,p in enumerate(paths): p.write_bytes(bytes([i]))
            self.assertEqual(len(validate_fonts(paths[:2],paths[2:])["holdout"]),2)
            paths[3].write_bytes(paths[0].read_bytes())
            with self.assertRaises(ValueError): validate_fonts(paths[:2],paths[2:])
    def test_summary_requires_all_targets_and_no_wrong_accept(self):
        r=rows()
        self.assertTrue(summarize(r)["candidate_for_crop_validation"])
        x=next(x for x in r if x["expected"]=="5")
        x.update(predicted=None,status="REVIEW")
        self.assertFalse(summarize(r)["candidate_for_crop_validation"])
        x.update(predicted="S",status="WRONG_ACCEPT")
        self.assertEqual(summarize(r)["wrong_accept"],1)
        self.assertFalse(summarize(r)["candidate_for_crop_validation"])
    def test_summary_rejects_missing_or_false_status(self):
        r=rows()
        with self.assertRaises(ValueError): summarize(r[:-1])
        r[0]["status"]="CORRECT"
        with self.assertRaises(ValueError): summarize(r)
    def test_missing_fonts_blocked(self):
        with patch("evals.reader.ocr_glyph_probe.font_groups",return_value=([Path("missing1"),Path("missing2")],[Path("missing3"),Path("missing4")])):
            self.assertEqual(run_matrix()["status"],"BLOCKED")
