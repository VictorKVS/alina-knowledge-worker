import unittest
from evals.reader.ocr_ab_probe import compare_candidate,summarize,VARIANTS,FORMATS,CHALLENGE

class OCRABTests(unittest.TestCase):
    def test_confusion_is_failure(self):
        self.assertEqual(compare_candidate("S = 2.\n","$ = 2.\n")["status"],"FAIL")
        self.assertEqual(compare_candidate("$ 48.\n","S 48.\n")["status"],"FAIL")
    def test_true_dollar_preserved(self):
        self.assertEqual(compare_candidate(CHALLENGE,CHALLENGE)["status"],"PASS")
    def rows(self):
        return [dict(variant=v,fixture=d,format=f,status="PASS" if v=="B" else "FAIL") for v in VARIANTS for d in ("GOLD-001","SYMBOL-001") for f in FORMATS]
    def test_complete_candidate_only(self):
        s=summarize(self.rows())
        self.assertEqual(s["eligible_for_further_validation"],["B"])
        self.assertEqual(s["production_promotion"],"NOT_PERFORMED")
    def test_missing_case(self):
        with self.assertRaises(ValueError): summarize(self.rows()[:-1])
    def test_no_candidate_on_partial(self):
        rows=self.rows()
        next(r for r in rows if r["variant"]=="B")["status"]="FAIL"
        self.assertEqual(summarize(rows)["eligible_for_further_validation"],[])
