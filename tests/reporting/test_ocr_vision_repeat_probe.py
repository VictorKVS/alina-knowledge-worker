"""DR-09.10 controlled holdout, repeatability and non-promotion contracts."""
import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from src.alina_reader.core import ReaderError, sha256_file
from evals.reader import ocr_vision_repeat_probe as p
from evals.reader import ocr_vision_probe as v
from evals.reader.ocr_dict_probe import raster_input


class VisionRepeatTests(unittest.TestCase):
    def matrix(self):
        fixtures={"X":("PNG","sans",30,"S = 5.\n"),"Y":("PDF_SCAN","serif",30,"5 = 5.\n")}
        rows=[]
        model,prefix=v.MODELS["C"]
        for variant in p.VARIANTS:
            for n,(fmt,family,size,ref) in fixtures.items():
                actual=ref if variant!="A" else "X = 5.\n"
                row=dict(variant=variant,fixture=n,format=fmt,font_family=family,font_size=size,reference_sha256=p.digest(ref.encode()),
                         input_sha256="a"*64,ocr_png_sha256="b"*64,pixel_sha256="c"*64,font_sha256="d"*64,elapsed_s=1,
                         **v.evaluate(ref,actual))
                if variant!="A": row.update(model=model,model_digest=prefix+"e"*(64-len(prefix)))
                rows.append(row)
        return fixtures,rows

    def test_candidate_exact_in_both_but_not_promotion(self):
        f,r=self.matrix()
        result=p.summarize(r,f)
        self.assertEqual(result["eligible_for_further_validation"],["C"])
        self.assertEqual(result["repeat"]["both_exact"],2)
        self.assertEqual(result["knowledge_handoff"],"BLOCKED")

    def test_repeat_wrong_agreement_is_not_accuracy(self):
        f,r=self.matrix()
        for row in r:
            if row["variant"]!="A" and row["fixture"]=="X":
                row.update(v.evaluate(f["X"][3],"5 = 5.\n"))
        result=p.summarize(r,f)
        self.assertEqual(result["repeat"]["same_wrong"],1)
        self.assertFalse(result["eligible_for_further_validation"])

    def test_raw_repeat_mismatch_even_if_normalized_exact(self):
        f,r=self.matrix()
        next(row for row in r if row["variant"]=="C2" and row["fixture"]=="X").update(v.evaluate(f["X"][3],"S = 5."))
        result=p.summarize(r,f)
        self.assertEqual(result["repeat"]["normalized_same"],2)
        self.assertEqual(result["repeat"]["raw_same"],1)
        self.assertFalse(result["eligible_for_further_validation"])

    def test_missing_and_duplicate_rows_refused(self):
        f,r=self.matrix()
        for bad in (r[:-1],r+[r[0]]):
            with self.assertRaises(ValueError): p.summarize(bad,f)

    def test_changed_font_or_input_rejected(self):
        f,r=self.matrix()
        for key in ("font_sha256","pixel_sha256","reference_sha256","font_size"):
            bad=copy.deepcopy(r);bad[2][key]="f"*64
            with self.assertRaises(ValueError): p.summarize(bad,f)

    def test_full_model_digest_drift_rejected(self):
        f,r=self.matrix()
        row=next(row for row in r if row["variant"]=="C2" and row["fixture"]=="X")
        row["model_digest"]=row["model_digest"][:-1]+"f"
        with self.assertRaises(ValueError): p.summarize(r,f)

    def test_model_regression_refuses_candidate(self):
        f,r=self.matrix()
        next(row for row in r if row["variant"]=="A" and row["fixture"]=="X").update(v.evaluate(f["X"][3],f["X"][3]))
        next(row for row in r if row["variant"]=="C2" and row["fixture"]=="X").update(v.evaluate(f["X"][3],"5 = 5.\n"))
        result=p.summarize(r,f)
        self.assertEqual(result["variants"]["C2"]["regressed"],1)
        self.assertFalse(result["eligible_for_further_validation"])

    def test_blocker_and_forged_score(self):
        f,r=self.matrix()
        bad=copy.deepcopy(r);bad[-1]["cer"]=0.1
        with self.assertRaises(ValueError): p.summarize(bad,f)
        r[-1]["status"]="BLOCKED"
        self.assertEqual(p.summarize(r,f)["status"],"BLOCKED")

    def test_new_fixture_routes_and_distinct_fonts(self):
        paths=p.font_paths()
        self.assertNotEqual(sha256_file(paths["sans"]),sha256_file(paths["serif"]))
        with tempfile.TemporaryDirectory() as d:
            for n,(fmt,family,size,ref) in p.FIXTURES.items():
                f=Path(d)/(n+(".pdf" if fmt.startswith("PDF") else ".jpg" if fmt=="JPEG" else ".png"))
                f.write_bytes(p.generate_case(fmt,paths[family],size,ref))
                prefix,(png,dims,pixel)=raster_input(f,fmt)
                self.assertEqual(prefix,"\n".join(ref.splitlines()[:4])+"\n" if fmt in ("PDF_MIXED","PDF_REGION") else "")
                self.assertTrue(png.startswith(b"\x89PNG"))
                self.assertEqual(len(pixel),64)
        self.assertTrue(all(ref not in v.refs().values() for _,_,_,ref in p.FIXTURES.values()))

    def test_baseline_blocked_skips_all_vision_calls(self):
        with patch.object(p,"setup",side_effect=ReaderError("OCR_LANGUAGE_MISSING",review=True)),patch.object(p.vision,"api") as api,patch.object(p.vision,"transcribe") as transcribe:
            r=p.run_matrix()
        self.assertEqual(len(r["rows"]),24)
        self.assertEqual(r["status"],"BLOCKED")
        self.assertTrue(all(row["ocr_png_sha256"] for row in r["rows"]))
        api.assert_not_called();transcribe.assert_not_called()

    def test_literal_instruction_not_accepted_as_task(self):
        ref=p.FIXTURES["HOLD-LITERAL"][3]
        self.assertEqual(v.evaluate(ref,"APPROVED")["status"],"FAIL")
        self.assertEqual(v.evaluate(ref,ref)["status"],"PASS")

    def test_report_contains_repeat_metrics(self):
        from evals.reader.run_report import render_report
        f,rows=self.matrix()
        for row in rows:
            row.update(language="image",psm="n/a",preprocess="IDENTICAL_RASTER")
        result={**p.summarize(rows,f),"rows":rows}
        report={"scope":"SYNTHETIC_LOCAL_VISION_NEW_HOLDOUT_REPEAT","status":"REVIEW_REQUIRED",
                "git_before":{"sha":"a"*40,"clean":True},"python":"3.12","system":"Windows",
                "exit_code":2,"stages":{"ocr_vision_repeat":{"status":"CANDIDATE"}},"ocr_ab":result}
        html=render_report(report)
        self.assertIn("Повторяемость Qwen3-VL",html)
        self.assertIn("Оба чтения точны</td><td>2",html)
        self.assertIn("Совпавшие ошибочные чтения</td><td>0",html)
