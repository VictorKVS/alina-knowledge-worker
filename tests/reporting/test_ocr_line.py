import unittest
from unittest.mock import patch
from PIL import Image
from evals.reader.ocr_line_probe import consensus, line_ocr, summarize, PROFILES, FORMATS, DIGIT

class OCRLineTests(unittest.TestCase):
    def test_vote_exact(self):
        self.assertEqual(consensus(["S = 5, $ 4\n","5 = 5, $ 4\n","S = 5, $ 4\n"]),"S = 5, $ 4\n")
    def test_real_digit(self):
        self.assertEqual(consensus(["5 = 5\n","S = 5\n","5 = 5\n"]),"5 = 5\n")
    def test_abstain_three_disagree(self):
        self.assertIsNone(consensus(["S\n","5\n","$\n"]))
    def test_abstain_alignment(self):
        self.assertIsNone(consensus(["S = 4\n","S=4\n","S = 4\n"]))
        self.assertIsNone(consensus(["S\n","S\n",None]))
    def test_crop_and_psm(self):
        with Image.new("RGB",(150,100),"white") as im:
            with patch("evals.reader.ocr_line_probe.recognize_image",return_value=[("S\n",[1,1,3,3],90)]) as rec:
                self.assertEqual(line_ocr(im,[("5\n",[30,30,50,45],80)],"engine"),"S\n")
                self.assertEqual(rec.call_args.args[3],7)
        self.assertIn("5 = 4",DIGIT)
    def test_full_matrix_only(self):
        rows=[dict(variant=v,fixture=d,format=f,status="PASS" if v=="D" else "FAIL") for v in PROFILES for d in ("GOLD-001","SYMBOL-001","DIGIT-001") for f in FORMATS]
        self.assertEqual(summarize(rows)["eligible_for_further_validation"],["D"])
        next(r for r in rows if r["variant"]=="D")["status"]="REVIEW_REQUIRED"
        self.assertEqual(summarize(rows)["eligible_for_further_validation"],[])
        with self.assertRaises(ValueError): summarize(rows[:-1])
