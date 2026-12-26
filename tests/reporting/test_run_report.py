"""Synthetic reporting gate tests."""
import json
from pathlib import Path
import tempfile
import unittest
import zipfile

from evals.reader.run_report import (
    EXPECTED_BROWSER, bundle, classify_browser, classify_unit, gate, sha,
)


class ReportingTests(unittest.TestCase):
    def valid(self):
        return {"discovered":["a"], "rows":{"a":"PASS"}, "executed":1,
                "loader_errors":0, "successful":True, "elapsed_s":0.1}

    def test_exact_unit(self):
        self.assertEqual(classify_unit(self.valid(),["a"],0)["status"],"PASS")

    def test_missing_unit(self):
        self.assertEqual(classify_unit(self.valid(),["a","b"],0)["status"],"FAIL")

    def test_duplicate_unit(self):
        raw=self.valid()
        raw["discovered"]=["a","a"]
        self.assertEqual(classify_unit(raw,["a"],0)["status"],"FAIL")

    def test_exit_mismatch(self):
        self.assertEqual(classify_unit(self.valid(),["a"],1)["status"],"FAIL")

    def test_skipped_unit(self):
        raw=self.valid()
        raw["rows"]["a"]="SKIP"
        self.assertEqual(classify_unit(raw,["a"],0)["status"],"FAIL")

    def test_browser_blocked(self):
        self.assertEqual(classify_browser({"status":"BLOCKED","reason":"chromium_not_installed"},2)["status"],"BLOCKED")

    def test_browser_exact(self):
        checks=dict.fromkeys(EXPECTED_BROWSER,True)
        raw={"checks":checks,"passed":len(checks),"total":len(checks)}
        self.assertEqual(classify_browser(raw,0)["status"],"PASS")
        checks.pop(next(iter(checks)))
        self.assertEqual(classify_browser(raw,0)["status"],"FAIL")

    def test_gate_fail(self):
        state={"sha":"a","clean":True}
        self.assertEqual(gate({"unit":{"status":"FAIL"}},state,state),("FAIL",1))

    def test_gate_blocked_dirty_and_drift(self):
        state={"sha":"a","clean":True}
        self.assertEqual(gate({"browser":{"status":"BLOCKED"}},state,state),("REVIEW_REQUIRED",2))
        dirty={"sha":"a","clean":False}
        self.assertEqual(gate({"unit":{"status":"PASS"}},dirty,dirty),("REVIEW_REQUIRED",2))
        self.assertEqual(gate({"unit":{"status":"PASS"}},state,{"sha":"b","clean":True}),("REVIEW_REQUIRED",2))

    def test_gate_pass(self):
        state={"sha":"a","clean":True}
        self.assertEqual(gate({"unit":{"status":"PASS"}},state,state),("PASS_SYNTHETIC",0))

    def test_bundle_allowlist(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)
            (out/"reader_private.log").write_text("PRIVATE")
            report={"status":"REVIEW_REQUIRED","git_before":{"sha":"a","clean":True},
                    "python":"3.12","system":"test","stages":{},"exit_code":2}
            bundle(out,report)
            with zipfile.ZipFile(out/"REPORT_BUNDLE.zip") as z:
                self.assertEqual(set(z.namelist()),{"REPORT.json","REPORT.html","SHA256SUMS.txt"})
                self.assertEqual(json.loads(z.read("REPORT.json")),report)
                self.assertIn(sha(out/"REPORT.json"),z.read("SHA256SUMS.txt").decode())
                self.assertIsNone(z.testzip())
