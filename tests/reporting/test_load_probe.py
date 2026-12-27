"""DR-QA-LOAD-001 reporting and generator tests; no large load in basic suite."""
import unittest
from evals.reader.load_probe import CASES, MARKERS, MAX_BYTES, generate, hash_bytes, run_case, safe_case, verify_rows
from evals.reader.run_report import classify_load

class LoadTests(unittest.TestCase):
    def test_exact_generator(self):
        text=generate(10_000)
        self.assertEqual(len(text),10_000)
        self.assertEqual(text,generate(10_000))
        self.assertTrue(all(text.count(m)==1 for m in MARKERS))
        self.assertNotEqual(hash_bytes(text.encode()),hash_bytes(generate(10_001).encode()))

    def test_byte_gate(self):
        row=run_case("GOLD-006-BYTE")
        self.assertEqual(row["declared_bytes"],MAX_BYTES+1)
        self.assertEqual(row["body_bytes"],0)
        self.assertEqual(safe_case(row)["status"],"PASS")

    def test_incomplete_is_failure(self):
        result=classify_load({"profile":"DR-QA-LOAD-001","repetitions":1,"rows":[run_case("GOLD-002")]},0)
        self.assertEqual(result["status"],"FAIL")
        self.assertEqual(result["passed"],1)

    def test_safe_case_filters_extra_fields(self):
        row=run_case("GOLD-002")
        row["PRIVATE"]="SECRET"
        row["memory"]["private_path"]="SECRET"
        self.assertNotIn("SECRET",repr(safe_case(row)))

    def test_bad_metrics_fail(self):
        row=run_case("GOLD-002")
        row["read_s"]=float("nan")
        self.assertEqual(safe_case(row)["status"],"FAIL")
        self.assertFalse(verify_rows([row]*len(CASES)))
