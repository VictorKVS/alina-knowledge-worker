"""ALINA LAB-01 — INV-02/05: historical selective OCR replay, not holdout.
No OCR/model calls, no installs, no normalization or replacement of text.
Input must have the previously verified SHA-256 from DR-09.12F.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import time

PIN = "e93e938155bd810e615e8155ae539a8370c127b8f9cd092143caaddbc94b76b0"
LETTERS = r"A-Za-zА-Яа-яЁё"
IDENTIFIER = re.compile(rf"[{LETTERS}]+[-–—]?\d|\d[-–—]?[{LETTERS}]+")
MATH = re.compile(r"[=×÷±−√∑∫]")


def gate(a, b):
    # Decision sees only raw recognizer outputs; no labels, references or case IDs.
    reasons = []
    if not a or not b:
        reasons.append("EMPTY_OUTPUT")
    if a != b:
        reasons.append("ENGINE_DISAGREEMENT")
    if IDENTIFIER.search(a) or IDENTIFIER.search(b):
        reasons.append("ALPHANUMERIC_IDENTIFIER_REVIEW")
    if MATH.search(a) or MATH.search(b):
        reasons.append("MATH_REVIEW")
    return not reasons, reasons


def metric(rows):
    n = len(rows)
    accepted = sum(r["accepted"] for r in rows)
    wrong = sum(r["accepted"] and not r["exact"] for r in rows)
    return {"n": n, "accepted": accepted, "correct_accepted": accepted-wrong,
            "wrong_accepted": wrong, "coverage": accepted/n if n else None,
            "selective_risk": wrong/accepted if accepted else None,
            "review": n-accepted}


def evaluate(report):
    if report["stage"] != "DR-09.12F" or len(report["rows"]) != 32:
        raise ValueError("Unexpected report")
    rows = [r for r in report["rows"] if r["language_order"] == "rus+eng"]
    if len(rows) != 16 or len({r["id"] for r in rows}) != 16:
        raise ValueError("Expected 16 distinct aligned cases")
    result = {k: [] for k in ("A_small_accept_all", "B_tesseract_accept_all",
                             "C_agreement_only", "D_agreement_and_review_gate")}
    for r in rows:
        a, b = r["small_baseline"], r["actual"]
        if not isinstance(a, str) or not isinstance(b, str):
            raise ValueError("Invalid OCR value")
        decision, reasons = gate(a, b)
        # Evaluation only; ground truth is never passed into the decision rule.
        ref = r["reference"]
        for key, raw, accepted, flags in (
            ("A_small_accept_all", a, True, []),
            ("B_tesseract_accept_all", b, True, []),
            ("C_agreement_only", a, bool(a and a == b), [] if a and a == b else ["ENGINE_DISAGREEMENT_OR_EMPTY"]),
            ("D_agreement_and_review_gate", a, decision, reasons)):
            result[key].append({"id": r["id"], "raw": raw, "accepted": accepted,
                                "exact": raw == ref, "reasons": flags})
    return {"stage": "LAB01-INV-02-05-REPLAY",
            "scope": "KNOWN_DIAGNOSTIC_CORPUS_NOT_HOLDOUT",
            "summary": {k: metric(v) for k, v in result.items()},
            "rows": result, "ocr_calls": 0, "llm_calls": 0,
            "energy": "NOT_MEASURED", "qualification": "NOT_PERFORMED",
            "production_kb": "BLOCKED",
            "limitation": "Same-wrong ordinary words can pass; limited regex, not Unicode UTS #39 implementation."}


def self_test():
    assert gate("Акт проверки", "Акт проверки")[0]
    assert not gate("AB-007", "AB-007")[0]
    assert not gate("АВ-007", "АВ-007")[0]
    assert not gate("12 + 3 = 15", "12 + 3 = 15")[0]
    assert not gate("Акт", "AKT")[0]
    assert not gate("", "")[0]
    # Negative limitation: two engines with the same wrong ordinary word pass.
    assert gate("кот", "кот")[0]
    assert metric([{"accepted": False, "exact": False}])["selective_risk"] is None
    print("SELF_TEST PASS: 8 assertions (including known limitation)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if not args.report or not args.output:
        parser.error("--report and --output required")
    if args.report.stat().st_size > 1024*1024:
        parser.error("Input too large")
    data = args.report.read_bytes()
    if hashlib.sha256(data).hexdigest() != PIN:
        parser.error("Historical report SHA256 mismatch")
    start = time.perf_counter()
    out = evaluate(json.loads(data))
    out["replay_seconds"] = time.perf_counter()-start
    out["source_report_sha256"] = PIN
    out["script_sha256"] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    with args.output.open("x", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=2)
    print(json.dumps(out["summary"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
