import unittest
from unittest.mock import patch
from PIL import Image
import io
from evals.reader.ocr_dual_probe import (
    ENGINES,FIXTURES,PROFILES,digest,score,summarize,parse_windows_result,
    render_page,font_paths,run_matrix,windows_read
)

def matrix():
    out=[]
    for name,(_,text,critical,_) in FIXTURES.items():
        for profile in PROFILES:
            for e in ENGINES:
                out.append(dict(engine=e,fixture=name,profile=profile,input_sha256="a"*64,pixel_sha256="b"*64,
                                reference_sha256=digest(text.encode()),**score(text,text,critical)))
    return out

class OCRDualTests(unittest.TestCase):
    def test_exact_and_critical(self):
        r=score("Heading\nS = 5","Heading\r\nS = 5\r\n",(1,))
        self.assertEqual((r["status"],r["cer"],r["critical_exact"]),("PASS",0,1))
        r=score("Heading\nS = 5","Heading\n5 = 5",(1,))
        self.assertEqual((r["status"],r["critical_failed_line_ids"]),("FAIL",[2]))
    def test_no_trimming_or_substitution(self):
        self.assertEqual(score("A\n$ 5","A\n$ 5 ",(1,))["status"],"FAIL")
        self.assertEqual(score("A\nS","A\nS\n\n",(1,))["status"],"FAIL")
    def test_matrix_all_exact(self):
        s=summarize(matrix())
        self.assertEqual(s["status"],"CANDIDATE")
        self.assertEqual(s["eligible_for_further_validation"],list(ENGINES))
        self.assertEqual(s["paired"]["same_exact"],12)
    def test_same_wrong_not_pass(self):
        rows=matrix()
        for row in rows[:2]:
            _,text,critical,_=FIXTURES[row["fixture"]]
            row.update(score(text,text.replace("S","5"),critical))
        s=summarize(rows)
        self.assertEqual(s["status"],"FAIL")
        self.assertEqual(s["paired"]["same_wrong"],1)
        self.assertEqual(s["eligible_for_further_validation"],[])
    def test_blocked_not_candidate(self):
        rows=matrix()
        rows[0]["status"]="BLOCKED"
        s=summarize(rows)
        self.assertEqual(s["status"],"BLOCKED")
        self.assertEqual(s["eligible_for_further_validation"],[])
    def test_invalid_matrix(self):
        rows=matrix()
        with self.assertRaises(ValueError): summarize(rows[:-1])
        rows[0]["input_sha256"]="c"*64
        with self.assertRaises(ValueError): summarize(rows)
    def test_invalid_score(self):
        rows=matrix();rows[0]["critical_exact"]=0
        with self.assertRaises(ValueError): summarize(rows)
    def test_windows_contract(self):
        p={"status":"OK","requested_language":"ru-RU","actual_language":"ru-RU","lines":["A","S = 5"]}
        self.assertEqual(parse_windows_result(p,"ru-RU")["text"],"A\nS = 5")
        p["actual_language"]="en-US"
        with self.assertRaises(ValueError): parse_windows_result(p,"ru-RU")
        p={"status":"BLOCKED","requested_language":"ru-RU","reason":"WINDOWS_OCR_LANGUAGE_UNAVAILABLE"}
        self.assertEqual(parse_windows_result(p,"ru-RU")["status"],"BLOCKED")
        self.assertEqual(windows_read(None,"ru-RU",None)["status"],"BLOCKED")
    def test_render_same_bytes(self):
        fonts=font_paths()
        if not fonts[0].is_file(): self.skipTest("local font unavailable")
        raw,size,pixels=render_page("S = 5\n$ 10",fonts[0],"JPEG45")
        self.assertEqual((raw,size,pixels),render_page("S = 5\n$ 10",fonts[0],"JPEG45"))
        with Image.open(io.BytesIO(raw)) as im:
            self.assertEqual((im.size,digest(im.tobytes())),(size,pixels))
    def test_blocked_runner_preserves_pairs(self):
        if not all(p.is_file() for p in font_paths()): self.skipTest("local font unavailable")
        with patch("evals.reader.ocr_dual_probe.tesseract_setup",return_value=(None,{"reason":"OCR_LANGUAGE_MISSING"})),patch("evals.reader.ocr_dual_probe.windows_read",return_value={"status":"BLOCKED","reason":"WINDOWS_OCR_UNAVAILABLE"}):
            result=run_matrix()
        self.assertEqual((result["status"],len(result["rows"]),result["paired"]["unavailable"]),("BLOCKED",24,12))
