import unittest
from unittest.mock import patch
from evals.reader.ocr_lang_probe import (
    FIXTURES,LANGUAGES,PROFILES,digest,parse_result,reconcile,evaluate,raw_score,summarize,run_matrix,font_paths
)

def view(lines,lang="ru-RU"):
    return {"status":"OK","requested_language":lang,"actual_language":lang,"angle":0,"lines":lines}

def line(text,y=105,x=90):
    return {"text":text,"box":[x,y,x+400,y+35]}

def matrix():
    rows=[]
    for name,(expected,_) in FIXTURES.items():
        for p in PROFILES:
            size=[1000,643] if p=="SMALL_BLUR" else [1400,900]
            lines=[]
            for i,t in enumerate(expected.split("\n")):
                l=line(t,105+i*95)
                if p=="SMALL_BLUR": l["box"]=[n*(size[0]/1400 if j%2==0 else size[1]/900) for j,n in enumerate(l["box"])]
                lines.append(l)
            views={lang:view(lines,lang) for lang in LANGUAGES}
            for v in views.values(): v["elapsed_s"]=0.1;v["metrics"]=raw_score(expected,v)
            a=reconcile(*(views[l] for l in LANGUAGES))
            rows.append(dict(fixture=name,profile=p,size=size,views=views,agreement=a,evaluation=evaluate(expected,size,a),
                             input_sha256="a"*64,pixel_sha256="b"*64,reference_sha256=digest(expected.encode())))
    return rows

class OCRLangTests(unittest.TestCase):
    def test_equal_lines_accepted(self):
        a=reconcile(view([line("S=5")]),view([line("S=5")],"en-US"))
        self.assertEqual(a["status"],"AGREED")
        self.assertEqual(evaluate("S=5",[1400,900],a)["correct_accept"],1)
    def test_wrong_consensus_detected_by_oracle(self):
        a=reconcile(view([line("5=5")]),view([line("5=5")],"en-US"))
        self.assertEqual(evaluate("S=5",[1400,900],a)["wrong_accept"],1)
    def test_text_conflict_no_repair(self):
        a=reconcile(view([line("S=5")]),view([line("$=5")],"en-US"))
        self.assertEqual(a["reason"],"TEXT_CONFLICT")
        self.assertEqual(a["accepted"],[])
    def test_preserve_partial_agreement(self):
        a=reconcile(view([line("A"),line("5",200)]),view([line("A"),line("S",200)],"en-US"))
        self.assertEqual(evaluate("A\n5",[1400,900],a)["uncovered_reference"],1)
    def test_structure_mismatch(self):
        self.assertEqual(reconcile(view([line("A")]),view([],"en-US"))["reason"],"LINE_STRUCTURE_MISMATCH")
        a=view([line("A",200),line("B",105)])
        self.assertEqual(reconcile(a,a)["reason"],"LINE_STRUCTURE_MISMATCH")
    def test_geometry_mismatch(self):
        a=reconcile(view([line("A")]),view([line("A",200)],"en-US"))
        self.assertEqual(a["reason"],"GEOMETRY_MISMATCH")
    def test_missing_first_line_not_oracle_shift(self):
        a=reconcile(view([line("B",200)]),view([line("B",200)],"en-US"))
        m=evaluate("A\nB",[1400,900],a)
        self.assertEqual((m["correct_accept"],m["wrong_accept"],m["uncovered_reference"]),(1,0,1))
    def test_duplicate_reference_slot_penalized(self):
        a=reconcile(view([line("A",75),line("A",120)]),view([line("A",75),line("A",120)],"en-US"))
        self.assertEqual(evaluate("A",[1400,900],a)["wrong_accept"],2)
    def test_bridge_validation(self):
        a=view([line("A")])
        self.assertEqual(parse_result(a,"ru-RU",[1400,900])["lines"],a["lines"])
        for bad in ([0,0,float("nan"),10],[0,0,1500,10],[5,5,4,10]):
            a=view([{"text":"A","box":bad}])
            with self.assertRaises(ValueError): parse_result(a,"ru-RU",[1400,900])
        with self.assertRaises(ValueError): parse_result(view([line("A")],"en-US"),"ru-RU",[1400,900])
        a=view([line("A")]);a["angle"]=1
        with self.assertRaises(ValueError): parse_result(a,"ru-RU",[1400,900])
    def test_full_candidate(self):
        s=summarize(matrix())
        self.assertEqual(s["status"],"CANDIDATE")
        self.assertEqual(s["agreement_metrics"]["correct_accept"],60)
    def test_incomplete_or_forged_matrix(self):
        rows=matrix()
        with self.assertRaises(ValueError): summarize(rows[:-1])
        rows[0]["evaluation"]["wrong_accept"]=2
        with self.assertRaises(ValueError): summarize(rows)
    def test_blocked_matrix_not_candidate(self):
        if not all(p.is_file() for p in font_paths()): self.skipTest("local font unavailable")
        # Return fresh dict each time: run_matrix annotates result with timing/metrics.
        with patch("evals.reader.ocr_lang_probe.windows_read",side_effect=lambda *a:{"status":"BLOCKED","reason":"WINDOWS_OCR_UNAVAILABLE"}):
            result=run_matrix()
        self.assertEqual((result["status"],result["pages"]["unavailable"],result["agreement_metrics"]["coverage"]),("BLOCKED",12,None))
        self.assertFalse(result["eligible_for_further_validation"])
    def test_error_unavailable(self):
        a=reconcile({"status":"ERROR"},view([line("A")],"en-US"))
        self.assertEqual(a["status"],"UNAVAILABLE")

    def test_candidate_rejects_wrong_consensus_even_high_coverage(self):
        rows=matrix();r=rows[0];ref=FIXTURES[r["fixture"]][0]
        for v in r["views"].values():
            # Matrix helper uses common lines, replace per view (not twice in place).
            v["lines"]=[{**x,"text":"WRONG" if i==0 else x["text"]} for i,x in enumerate(v["lines"])]
            v["metrics"]=raw_score(ref,v)
        r["agreement"]=reconcile(*(r["views"][l] for l in LANGUAGES))
        r["evaluation"]=evaluate(ref,r["size"],r["agreement"])
        s=summarize(rows)
        self.assertEqual((s["status"],s["agreement_metrics"]["wrong_accept"]),("FAIL",1))
    def test_candidate_rejects_low_coverage_even_no_wrong(self):
        rows=matrix()
        for r in rows[:3]:
            ref=FIXTURES[r["fixture"]][0]
            r["views"]["en-US"]["lines"]=[]
            r["views"]["en-US"]["metrics"]=raw_score(ref,r["views"]["en-US"])
            r["agreement"]=reconcile(*(r["views"][l] for l in LANGUAGES))
            r["evaluation"]=evaluate(ref,r["size"],r["agreement"])
        s=summarize(rows)
        self.assertEqual((s["status"],s["agreement_metrics"]["coverage"],s["agreement_metrics"]["wrong_accept"]),("FAIL",0.75,0))
