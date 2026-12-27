"""DR-QA-001: local synthetic qualification evidence, no uploads or installs."""
from __future__ import annotations

import argparse
import hashlib
import html
import importlib.util
import json
import platform
import re
import subprocess
import sys
import time
import unittest
import uuid
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MANIFEST = Path(__file__).with_name("TEST_MANIFEST.json")
EXPECTED_BROWSER = {
    "token_removed_from_address", "utf8_text_visible", "markup_inert",
    "coverage_100", "sha_matches", "download_exact_text",
    "ambiguous_encoding_review", "cp1251_retry", "no_external_requests",
    "no_page_errors", "reload_without_token_denied",
}


def write_json(path, data):
    tmp = path.with_suffix(path.suffix + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    tmp.replace(path)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git_state():
    try:
        rev = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True,
                             text=True, timeout=15, check=True).stdout.strip()
        status = subprocess.run(["git", "status", "--porcelain", "--untracked-files=normal"],
                                cwd=ROOT, capture_output=True, timeout=15, check=True).stdout
        if not re.fullmatch(r"[a-f0-9]{40,64}", rev):
            raise ValueError("invalid sha")
        return {"sha": rev, "clean": not status}
    except (OSError, ValueError, subprocess.SubprocessError):
        return {"sha": None, "clean": None}


def flatten(suite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from flatten(test)
        else:
            yield test


class RecordedResult(unittest.TextTestResult):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.rows = {}

    def addSuccess(self, test):
        super().addSuccess(test)
        self.rows.setdefault(test.id(), "PASS")

    def addFailure(self, test, err):
        super().addFailure(test, err)
        self.rows[test.id()] = "FAIL"

    def addError(self, test, err):
        super().addError(test, err)
        self.rows[test.id()] = "ERROR"

    def addSkip(self, test, reason):
        super().addSkip(test, reason)
        self.rows[test.id()] = "SKIP"

    def addExpectedFailure(self, test, err):
        super().addExpectedFailure(test, err)
        self.rows[test.id()] = "EXPECTED_FAILURE"

    def addUnexpectedSuccess(self, test):
        super().addUnexpectedSuccess(test)
        self.rows[test.id()] = "UNEXPECTED_SUCCESS"

    def addSubTest(self, test, subtest, err):
        super().addSubTest(test, subtest, err)
        if err is not None:
            self.rows[test.id()] = "FAIL"


def unit_child(out, group):
    start = time.monotonic()
    loader = unittest.TestLoader()
    suite = loader.discover(str(ROOT / "tests" / group), pattern="test_*.py")
    ids = [t.id() for t in flatten(suite)]
    result = unittest.TextTestRunner(verbosity=2, resultclass=RecordedResult).run(suite)
    write_json(out, {"discovered": ids, "executed": result.testsRun,
                     "loader_errors": len(loader.errors), "successful": result.wasSuccessful(),
                     "rows": result.rows, "elapsed_s": round(time.monotonic()-start, 3)})
    return 0 if result.wasSuccessful() else 1


def classify_unit(raw, expected, code):
    if not isinstance(raw, dict):
        return {"status": "ERROR", "reason": "missing_or_invalid_test_result"}
    ids, rows = raw.get("discovered"), raw.get("rows")
    valid = (isinstance(ids, list) and all(isinstance(x, str) for x in ids)
             and isinstance(rows, dict) and len(ids) == len(set(ids)) == len(expected)
             and set(ids) == set(expected) == set(rows)
             and raw.get("executed") == len(expected) and raw.get("loader_errors") == 0)
    safe_rows = [{"id": name, "status": rows.get(name, "MISSING") if
                  isinstance(rows, dict) and isinstance(rows.get(name), str) and rows.get(name) in
                  {"PASS","FAIL","ERROR","SKIP","EXPECTED_FAILURE","UNEXPECTED_SUCCESS"} else "MISSING"}
                 for name in expected]
    passed = sum(row["status"] == "PASS" for row in safe_rows)
    ok = valid and code == 0 and raw.get("successful") is True and passed == len(expected)
    return {"status": "PASS" if ok else "FAIL", "reason": None if ok else "test_set_or_result_mismatch",
            "expected": len(expected), "passed": passed, "tests": safe_rows,
            "elapsed_s": raw.get("elapsed_s") if isinstance(raw.get("elapsed_s"), (int, float)) else None}


BROWSER_STAGES = {"preflight", "playwright_probe", "smoke_import", "server_start",
                  "playwright_start", "browser_launch", "page_create", "page_navigation",
                  "utf8_upload", "utf8_ready", "export_download", "export_decode",
                  "cp1251_upload", "cp1251_review", "cp1251_retry", "page_reload", "result_write"}
BROWSER_ERROR_KINDS = {"TimeoutError", "Error", "TargetClosedError", "OSError",
                       "PermissionError", "FileNotFoundError", "ModuleNotFoundError",
                       "ImportError", "ValueError", "JSONDecodeError", "KeyError",
                       "TypeError", "RuntimeError", "UnexpectedUIStateError", "OtherError"}


def browser_diagnostic(stage, exc):
    kind = type(exc).__name__
    return {"status": "ERROR", "reason": "browser_stage_error",
            "stage": stage if isinstance(stage, str) and stage in BROWSER_STAGES else "unknown",
            "error_kind": kind if kind in BROWSER_ERROR_KINDS else "OtherError"}


def classify_browser(raw, code):
    if not isinstance(raw, dict):
        return {"status": "ERROR", "reason": "missing_or_invalid_browser_report"}
    if raw.get("status") == "ERROR" and code == 1:
        stage, kind = raw.get("stage"), raw.get("error_kind")
        return {"status": "ERROR", "reason": "browser_stage_error",
                "stage": stage if isinstance(stage, str) and stage in BROWSER_STAGES else "unknown",
                "error_kind": kind if isinstance(kind, str) and kind in BROWSER_ERROR_KINDS else "OtherError"}
    if raw.get("status") == "BLOCKED" and code == 2:
        return {"status": "BLOCKED", "reason": raw.get("reason") if raw.get("reason") in
                {"playwright_not_installed", "chromium_not_installed"} else "browser_unavailable"}
    checks = raw.get("checks")
    if not isinstance(checks, dict) or set(checks) != EXPECTED_BROWSER or any(type(v) is not bool for v in checks.values()):
        return {"status": "FAIL", "reason": "browser_check_set_mismatch"}
    ok = code == 0 and all(checks.values()) and raw.get("passed") == len(checks) == raw.get("total")
    return {"status": "PASS" if ok else "FAIL", "passed": sum(checks.values()),
            "expected": len(checks), "checks": checks,
            "reason": None if ok else "browser_check_failed"}


def browser_child(out):
    stage = "preflight"
    def mark(value):
        nonlocal stage
        stage = value
    try:
        if importlib.util.find_spec("playwright") is None:
            write_json(out, {"status": "BLOCKED", "reason": "playwright_not_installed"})
            return 2
        from playwright.sync_api import sync_playwright
        from evals.reader.browser_smoke import run
        mark("playwright_probe")
        with sync_playwright() as p:
            bundled = Path(p.chromium.executable_path).is_file()
        channel = None
        if not bundled:
            # Use installed Edge without downloading binaries. Windows only.
            if sys.platform == "win32":
                import os
                candidates = [Path(os.environ[k]) / "Microsoft/Edge/Application/msedge.exe"
                              for k in ("ProgramFiles(x86)", "ProgramFiles", "LOCALAPPDATA")
                              if os.environ.get(k)]
                if any(path.is_file() for path in candidates):
                    channel = "msedge"
            if channel is None:
                write_json(out, {"status": "BLOCKED", "reason": "chromium_not_installed"})
                return 2
        return run(None, out, channel=channel, on_stage=mark)
    except Exception as exc:
        # Only controlled enum values leave the local log.
        import traceback
        traceback.print_exc()
        write_json(out, browser_diagnostic(stage, exc))
        return 1

def child(out, stage, timeout):
    target = out / (stage + "_raw.json")
    with (out / (stage + "_private.log")).open("wb") as log:
        try:
            cmd = [sys.executable, "-B", "-m", "evals.reader.run_report",
                   "--child", stage, "--child-out", str(target)]
            code = subprocess.run(cmd, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT,
                                  timeout=timeout).returncode
        except subprocess.TimeoutExpired:
            return None, None, "timeout"
        except OSError:
            return None, None, "start_failed"
    try:
        raw = json.loads(target.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        raw = None
    return raw, code, None


def gate(stages, before, after):
    if any(v["status"] in {"FAIL", "ERROR"} for v in stages.values()):
        return "FAIL", 1
    if before["sha"] is None or before != after or before["clean"] is not True:
        return "REVIEW_REQUIRED", 2
    if any(v["status"] != "PASS" for v in stages.values()):
        return "REVIEW_REQUIRED", 2
    return "PASS_SYNTHETIC", 0


def render_report(report):
    rows = "".join("<tr><td>"+html.escape(k)+"</td><td>"+html.escape(v["status"])+
                   "</td><td>"+str(v.get("passed","—"))+" / "+str(v.get("expected","—"))+
                   "</td><td>"+html.escape(" / ".join(str(v[k]) for k in ("reason", "stage", "error_kind") if v.get(k)))+"</td></tr>"
                   for k,v in report["stages"].items())
    return f"""<!doctype html><html lang="ru"><meta charset="utf-8"><title>ALINA — отчёт испытаний</title>
<style>body{{font:16px system-ui;max-width:980px;margin:40px auto;padding:0 20px;color:#243345}}h1{{font-size:30px}}table{{border-collapse:collapse;width:100%}}td,th{{border-bottom:1px solid #ccd5de;padding:12px;text-align:left}}code{{overflow-wrap:anywhere}}.note{{background:#eef3f8;padding:18px}}</style>
<h1>ALINA — автоматизированные испытания</h1><h2>{html.escape(report["status"])}</h2>
<p>Git SHA: <code>{html.escape(str(report["git_before"]["sha"]))}</code></p>
<p>Чистое дерево: {html.escape(str(report["git_before"]["clean"]))}; Python {html.escape(report["python"])}; {html.escape(report["system"])}</p>
<table><thead><tr><th>Этап</th><th>Статус</th><th>Успех / всего</th><th>Причина</th></tr></thead><tbody>{rows}</tbody></table>
<p class="note">Только синтетические испытания. Реальные документы, производственная нагрузка и независимая квалификация не проверялись. Полные локальные логи не вложены в ZIP. Код завершения: {report["exit_code"]}.</p></html>"""


def bundle(out, report):
    write_json(out / "REPORT.json", report)
    (out / "REPORT.html").write_text(render_report(report), encoding="utf-8")
    names = ("REPORT.json", "REPORT.html")
    (out / "SHA256SUMS.txt").write_text("".join(f"{sha(out / name)}  {name}\n" for name in names), encoding="ascii")
    tmp = out / "REPORT_BUNDLE.tmp"
    with zipfile.ZipFile(tmp, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for name in (*names, "SHA256SUMS.txt"):
            z.write(out / name, name)
    with zipfile.ZipFile(tmp) as z:
        if z.testzip() is not None or any(hashlib.sha256(z.read(name)).hexdigest() != sha(out / name) for name in names):
            raise OSError("bundle verification failed")
    tmp.replace(out / "REPORT_BUNDLE.zip")


def run(run_id, skip_browser=False):
    if not re.fullmatch(r"[0-9]{8}T[0-9]{6}Z-[a-f0-9]{8}", run_id):
        raise ValueError("invalid run ID")
    out = ROOT / "data" / "reader-test-evidence" / run_id
    out.mkdir(parents=True, exist_ok=False)
    before = git_state()
    stages = {}
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    for name in ("reader", "reporting"):
        print("RUN:", name, flush=True)
        raw, code, problem = child(out, name, 240)
        stages[name] = {"status":"ERROR","reason":problem} if problem else classify_unit(raw, manifest[name], code)
        print(name, stages[name]["status"], flush=True)
    if skip_browser:
        stages["browser"] = {"status":"NOT_RUN","reason":"explicit_skip"}
    elif any(x["status"] != "PASS" for x in stages.values()):
        stages["browser"] = {"status":"NOT_RUN","reason":"unit_gate_failed"}
    else:
        print("RUN: browser", flush=True)
        raw, code, problem = child(out, "browser", 180)
        stages["browser"] = {"status":"ERROR","reason":problem} if problem else classify_browser(raw, code)
    after = git_state()
    status, code = gate(stages, before, after)
    report = {"schema":"alina.reader.qa.v1", "run_id":run_id, "scope":"SYNTHETIC_LOCAL",
              "qualification":"NOT_PERFORMED", "status":status, "exit_code":code,
              "git_before":before, "git_after":after, "python":platform.python_version(),
              "system":platform.system(), "manifest_sha256":sha(MANIFEST),
              "stages":stages, "real_documents":"NOT_RUN", "load_test":"NOT_RUN"}
    fixture = Path(__file__).with_name("fixtures") / "GOLD-001.json"
    try:
        gold = json.loads(fixture.read_text(encoding="utf-8"))
        if gold["id"] != "GOLD-001" or not isinstance(gold["text"], str):
            raise ValueError("invalid golden identity")
        report["golden_document"] = {"id": gold["id"], "fixture_sha256": sha(fixture),
                                     "canonical_utf8_sha256": hashlib.sha256(gold["text"].encode("utf-8")).hexdigest()}
    except (OSError, ValueError, KeyError, TypeError):
        report["golden_document"] = {"id": "GOLD-001", "status": "ERROR", "reason": "missing_or_invalid_fixture"}
        status, code = "FAIL", 1
        report.update(status=status, exit_code=code)
    bundle(out, report)
    print("REPORT:", status, "EXIT:", code, flush=True)
    print("SHARE ONLY:", out / "REPORT_BUNDLE.zip", flush=True)
    return code


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", default=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")+"-"+uuid.uuid4().hex[:8])
    parser.add_argument("--skip-browser", action="store_true")
    parser.add_argument("--child", choices=("reader","reporting","browser"))
    parser.add_argument("--child-out", type=Path)
    args = parser.parse_args()
    if args.child:
        if not args.child_out:
            parser.error("--child-out required")
        return browser_child(args.child_out) if args.child == "browser" else unit_child(args.child_out, args.child)
    return run(args.run_id, args.skip_browser)


if __name__ == "__main__":
    raise SystemExit(main())
