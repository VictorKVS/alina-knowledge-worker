"""Synthetic reporting gate tests."""
import json
import contextlib
import io
from unittest.mock import Mock, patch
from pathlib import Path
import tempfile
import unittest
import zipfile

from evals.reader.browser_smoke import expect_status, UnexpectedUIStateError
from evals.reader.run_report import (
    EXPECTED_BROWSER, browser_child, browser_diagnostic, bundle, classify_browser, classify_unit, gate, sha,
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

    def test_browser_diagnostic_allowlist(self):
        raw=browser_diagnostic("browser_launch",PermissionError("PRIVATE TOKEN"))
        self.assertEqual(raw,{"status":"ERROR","reason":"browser_stage_error",
                              "stage":"browser_launch","error_kind":"PermissionError"})
        self.assertEqual(classify_browser(raw,1),raw)

    def test_browser_diagnostic_rejects_untrusted_fields(self):
        raw={"status":"ERROR","stage":"PRIVATE TOKEN","error_kind":["SECRET"],"message":"SECRET"}
        self.assertEqual(classify_browser(raw,1),{"status":"ERROR","reason":"browser_stage_error",
                                                  "stage":"unknown","error_kind":"OtherError"})

    def test_browser_diagnostic_never_passes(self):
        raw=browser_diagnostic("utf8_ready",TimeoutError("secret"))
        self.assertEqual(classify_browser(raw,0)["status"],"FAIL")
        self.assertEqual(gate({"browser":classify_browser(raw,1)},
                              {"sha":"a","clean":True},{"sha":"a","clean":True}),("FAIL",1))

    def test_browser_child_exception_writes_safe_report(self):
        with tempfile.TemporaryDirectory() as d:
            out=Path(d)/"result.json"
            with patch("evals.reader.run_report.importlib.util.find_spec",
                       side_effect=PermissionError("PRIVATE TOKEN")), contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(browser_child(out),1)
            raw=json.loads(out.read_text(encoding="utf-8"))
            self.assertEqual(raw,{"status":"ERROR","reason":"browser_stage_error",
                                   "stage":"preflight","error_kind":"PermissionError"})
            self.assertNotIn("PRIVATE",out.read_text(encoding="utf-8"))

    def test_browser_locator_terminal_ready(self):
        page=Mock()
        terminal=page.locator.return_value
        terminal.get_attribute.return_value="ready"
        expect_status(page,"ready")
        terminal.wait_for.assert_called_once_with(state="visible",timeout=35000)
        page.wait_for_function.assert_not_called()

    def test_browser_locator_unexpected_state(self):
        page=Mock()
        page.locator.return_value.get_attribute.return_value="error"
        with self.assertRaises(UnexpectedUIStateError) as cm:
            expect_status(page,"ready")
        self.assertEqual(browser_diagnostic("utf8_ready",cm.exception)["error_kind"],
                         "UnexpectedUIStateError")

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
