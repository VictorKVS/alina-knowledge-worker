"""ALINA LAB-01 / R03-B / INV-05: offline, pinned historical 3-OCR replay.
Known diagnostic data, NOT holdout. No OCR calls, normalization, model loading,
downloads or package installs. The decision function sees raw strings only.
"""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import time
from RUN_LAB_01_SELECTIVE_REPLAY import gate, metric

PINS = {
    "v5": "d41f68bdbf8be21c1f2e56f1b5836aab5bb9e46eb0d1b55b25a44570b8a45f48",
    "dictionary": "db40aa52ceb112055be80c694afdf655d5d2c4f7873704524cc16a447ca913ba",
    "tess": "e93e938155bd810e615e8155ae539a8370c127b8f9cd092143caaddbc94b76b0",
}
CAP = 1024 * 1024
PARENT_PIN = "832baa52e7b2ab91dd4c251eebb0134daa8ed6b62fd3fee5baa4e3485d6820aa"
MODEL_PIN = "90f761b4bfcce0c8c561c0cb5c887b0971d3ec01c32164bdf7374a35b0982711"


def sha(b):
    return hashlib.sha256(b).hexdigest()


def read(path, pin=None):
    with path.open("rb") as f:
        b = f.read(CAP+1)
    if not b or len(b) > CAP:
        raise ValueError(f"Bad size: {path.name}")
    if pin and sha(b) != pin:
        raise ValueError(f"SHA256 mismatch: {path.name}")
    return b


def distance(a, b):
    # Independent edit-distance recomputation for validation, not OCR.
    row = list(range(len(b)+1))
    for i, x in enumerate(a, 1):
        next_row = [i]
        for j, y in enumerate(b, 1):
            next_row.append(min(row[j]+1, next_row[-1]+1, row[j-1]+(x != y)))
        row = next_row
    return row[-1]


def verify_metrics(ref, raw, row):
    if not isinstance(ref, str) or not ref or not isinstance(raw, str) or not ref.split():
        raise ValueError("Invalid text")
    if row["exact"] is not (raw == ref):
        raise ValueError("Exact mismatch")
    for key, a, b in (("cer", ref, raw), ("wer", ref.split(), raw.split())):
        if not math.isclose(row[key], distance(a, b)/len(a), rel_tol=0, abs_tol=1e-12):
            raise ValueError(f"{key} mismatch")


def verify_inputs(v5, tess, dictionary):
    if (v5["stage"] != "LAB01-R03-A" or tess["stage"] != "DR-09.12F"
            or v5["status"] != "COMPLETE_REVIEW_REQUIRED" or tess["status"] != "COMPLETE_REVIEW_REQUIRED"
            or v5["parent_sha256"] != PARENT_PIN or tess["parent_zip_sha256"] != PARENT_PIN
            or v5["model_sha256"] != MODEL_PIN):
        raise ValueError("Wrong provenance")
    if v5["dictionary_sha256"] != sha(dictionary):
        raise ValueError("Dictionary mismatch")
    chars = dictionary.decode("utf-8").splitlines()
    if len(chars) != v5["dictionary_entries"] or len(chars)+2 != v5["output_classes"]:
        raise ValueError("Dictionary/CTC class mismatch")
    if len(v5["rows"]) != 16 or len(tess["rows"]) != 32:
        raise ValueError("Wrong sample size")
    # Verify both historical Tesseract language orders, use rus+eng only for replay.
    for r in tess["rows"]:
        verify_metrics(r["reference"], r["actual"], r)
    t = {r["id"]:r for r in tess["rows"] if r["language_order"] == "rus+eng"}
    ids = {r["id"] for r in v5["rows"]}
    if len(ids) != 16 or set(t) != ids:
        raise ValueError("Duplicate or incompatible cases")
    for r in v5["rows"]:
        old = t[r["id"]]
        if (r["png_sha256"] != old["png_sha256"] or r["reference"] != old["reference"]
                or r["small"]["raw"] != old["small_baseline"]):
            raise ValueError("Unaligned PNG/reference/baseline")
        for model in ("v5", "small", "medium"):
            verify_metrics(r["reference"], r[model]["raw"], r[model])
    refs = set("".join(r["reference"] for r in v5["rows"]))
    if sorted(refs - set("".join(chars) + " ")) != v5["missing_reference_characters"]:
        raise ValueError("Dictionary coverage mismatch")
    return t


def pick(raw, support, accept, reasons):
    return {"raw": raw, "support": sorted(support), "accepted": accept,
            "reasons": list(reasons)}


def decide(outputs):
    # No ID, font, reference or ground truth; vote on exact Unicode strings.
    a, b = outputs["small"], outputs["tess"]
    old_ok, old_reasons = gate(a, b)
    result = {"A_previous_gate": pick(a, [k for k,v in outputs.items() if v == a],
                                     old_ok, old_reasons)}
    counts = Counter(outputs.values())
    top, n = counts.most_common(1)[0]
    supporters = [k for k,v in outputs.items() if v == top]
    majority = n >= 2 and bool(top) and all(outputs.values())
    unanimous = majority and n == 3
    candidate_ok, flags = gate(top, top)
    # Guard each output separately as an alternative to guarding only the majority.
    all_flags = sorted({flag for v in outputs.values() for flag in gate(v, v)[1]})
    simple_reason = [] if majority else ["NO_NONEMPTY_MAJORITY"]
    result["B_unanimity"] = pick(top if unanimous else None, supporters if unanimous else [],
                                  unanimous, [] if unanimous else ["NO_UNANIMITY"])
    result["C_unanimity_gate"] = pick(top if unanimous else None, supporters if unanimous else [],
                                       unanimous and candidate_ok,
                                       ([] if unanimous else ["NO_UNANIMITY"]) + flags)
    result["D_majority"] = pick(top if majority else None, supporters if majority else [],
                                 majority, simple_reason)
    result["E_majority_candidate_gate"] = pick(top if majority else None, supporters if majority else [],
                                               majority and candidate_ok, simple_reason + flags)
    diverse = majority and "tess" in supporters and any(k in supporters for k in ("v5","small"))
    result["F_heterogeneous_gate"] = pick(top if majority else None, supporters if majority else [],
                                          diverse and candidate_ok,
                                          simple_reason + ([] if diverse else ["NO_CROSS_FAMILY_AGREEMENT"]) + flags)
    result["G_majority_all_outputs_gate"] = pick(top if majority else None, supporters if majority else [],
                                                 majority and not all_flags, simple_reason + all_flags)
    return result


def evaluate(v5, tess, dictionary):
    t = verify_inputs(v5, tess, dictionary)
    rows_by = {}
    per_case = []
    for r in v5["rows"]:
        outputs = {"v5":r["v5"]["raw"], "small":r["small"]["raw"], "tess":t[r["id"]]["actual"]}
        decisions = decide(outputs)
        # Evaluation happens strictly after the decision.
        ref = r["reference"]
        for key, d in decisions.items():
            value = {**d, "id":r["id"], "exact":d["raw"] == ref}
            rows_by.setdefault(key, []).append(value)
        correct = [key for key, value in outputs.items() if value == ref]
        per_case.append({"id":r["id"], "correct_engines":correct,
                         "all_wrong":not correct, "all_agree":len(set(outputs.values())) == 1})
    return {"stage":"LAB01-R03-B-INV05", "scope":"KNOWN_CROPS_NOT_HOLDOUT",
            "verification":{"v5_rows":16,"v5_small_medium_metrics_checked":48,
                            "historical_tesseract_metrics_checked":32,"png_reference_alignment":16,
                            "original_png_tensor_bytes":"NOT_PRESENT_IN_THIS_EVIDENCE"},
            "summary":{k:metric(v) for k,v in rows_by.items()},"per_case":per_case,
            "theoretical_oracle_union":sum(not r["all_wrong"] for r in per_case),
            "rows":rows_by, "ocr_calls":0,"llm_calls":0,"energy":"NOT_MEASURED",
            "qualification":"NOT_PERFORMED","production_kb":"BLOCKED",
            "limitations":["Known developer set; candidate policy threshold not qualified",
                           "Paddle models are correlated; two votes not independent",
                           "Identical wrong words can pass every voting policy",
                           "No literal correction or formula repair; no proof of zero error"]}


def self_test():
    assert decide({"small":"акт","tess":"акт","v5":"акт"})["C_unanimity_gate"]["accepted"]
    assert decide({"small":"акт","tess":"акт","v5":"акг"})["F_heterogeneous_gate"]["accepted"]
    r = decide({"small":"акт","tess":"акг","v5":"акт"})
    assert r["E_majority_candidate_gate"]["accepted"] and not r["F_heterogeneous_gate"]["accepted"]
    assert not decide({"small":"AB-007","tess":"AB-007","v5":"AB-007"})["E_majority_candidate_gate"]["accepted"]
    assert not decide({"small":"a","tess":"b","v5":"c"})["D_majority"]["accepted"]
    assert not decide({"small":"акт","tess":"","v5":"акт"})["E_majority_candidate_gate"]["accepted"]
    assert not decide({"small":"1+2=3","tess":"1+2=3","v5":"1+2=3"})["E_majority_candidate_gate"]["accepted"]
    r = decide({"small":"ООО","tess":"ООО","v5":"О00"})
    assert r["E_majority_candidate_gate"]["accepted"] and not r["G_majority_all_outputs_gate"]["accepted"]
    # Document failure mode: even cross-family unanimity may be literally wrong.
    assert decide({"small":"кот","tess":"кот","v5":"кот"})["F_heterogeneous_gate"]["accepted"]
    assert metric([{"accepted":False,"exact":False}])["selective_risk"] is None
    assert distance("AB","АВ")==2 and distance("кот","кит")==1
    print("SELF_TEST PASS: 11 checks; same-wrong counterexample included")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--v5-report", type=Path)
    p.add_argument("--dictionary", type=Path)
    p.add_argument("--tess-report", type=Path)
    p.add_argument("--sums", type=Path)
    p.add_argument("--output", type=Path)
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args()
    if args.self_test:
        self_test()
        return
    if not all((args.v5_report,args.dictionary,args.tess_report,args.sums,args.output)):
        p.error("all evidence paths and --output required")
    v5 = read(args.v5_report,PINS["v5"])
    dictionary = read(args.dictionary,PINS["dictionary"])
    t = read(args.tess_report,PINS["tess"])
    entries = [line.split() for line in read(args.sums).decode("ascii").splitlines() if line.strip()]
    if entries != [[PINS["v5"],"REPORT.json"],[PINS["dictionary"],"dictionary.txt"]]:
        raise ValueError("Unexpected manifest")
    start = time.perf_counter()
    report = evaluate(json.loads(v5),json.loads(t),dictionary)
    report["replay_seconds_including_validation"] = time.perf_counter()-start
    report["source_sha256"] = PINS
    report["script_sha256"] = sha(Path(__file__).read_bytes())
    with args.output.open("x",encoding="utf-8") as f:
        json.dump(report,f,ensure_ascii=False,indent=2)
    print(json.dumps(report["summary"],ensure_ascii=False,indent=2))
    print("Theoretical oracle union:",report["theoretical_oracle_union"])


if __name__ == "__main__":
    main()
