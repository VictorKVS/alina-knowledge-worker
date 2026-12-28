"""DR-09.01 synthetic fixed-input OCR experiment. No production promotion."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import tempfile
import time
import uuid
from datetime import datetime, timezone

from src.alina_reader.core import ReaderError
from src.alina_reader.ocr import extract_ocr, get_engine
from src.alina_reader.preflight import inventory
from evals.reader.format_probe import FIXTURE, generate, compare, ocr_metrics, digest
from evals.reader.run_report import ROOT, bundle, git_state

VARIANTS = {"A":("rus+eng",6),"B":("eng+rus",6),"C":("rus+eng",11),"D":("eng+rus",11)}
FORMATS = {"PNG":("png",".png"),"JPEG":("jpeg",".jpg"),"PDF_SCAN":("pdf",".pdf")}
CHALLENGE = "Контрольная запись\nПараметр S = 4.\nСтоимость: $ 48.\nФормула: S = 12 * 4.\nEnglish: S and $ are different.\n"

def compare_candidate(expected, actual):
    m=compare(expected,actual,expected.splitlines())
    metrics=ocr_metrics(expected,actual)
    ok=m["normalized_equal"] and not m["missing_line_ids"] and metrics["cer"]==metrics["wer"]==0
    return {"status":"PASS" if ok else "FAIL","comparison":m,**metrics,
            # Synthetic data only. No user-supplied documents accepted by this experiment.
            "actual_text":actual}

def summarize(rows):
    expected_ids={(v,d,f) for v in VARIANTS for d in ("GOLD-001","SYMBOL-001") for f in FORMATS}
    ids=[(r["variant"],r["fixture"],r["format"]) for r in rows]
    if len(ids)!=len(expected_ids) or set(ids)!=expected_ids:
        raise ValueError("matrix incomplete")
    summary={}
    for v in VARIANTS:
        group=[r for r in rows if r["variant"]==v]
        summary[v]={"passed":sum(r["status"]=="PASS" for r in group),"expected":len(group),
                    "elapsed_s":round(sum(r.get("elapsed_s",0) for r in group),3)}
    return {"variants":summary,"eligible_for_further_validation":[v for v,r in summary.items() if r["passed"]==r["expected"]],
            "production_promotion":"NOT_PERFORMED"}

def run_matrix():
    gold=json.loads(FIXTURE.read_text(encoding="utf-8"))
    fixtures={"GOLD-001":gold["text"],"SYMBOL-001":CHALLENGE}
    rows=[]
    # Early native dependency check; no new model downloads.
    blocked=None
    try: get_engine("rus+eng")
    except ReaderError as exc: blocked=exc.code
    with tempfile.TemporaryDirectory(prefix="alina-ocr-ab-") as d:
        for doc,expected in fixtures.items():
            for case,(fmt,ext) in FORMATS.items():
                source=Path(d)/(doc+"-"+case+ext)
                if not blocked:
                    source.write_bytes(generate(case,expected))
                    input_sha=digest(source.read_bytes())
                for v,(language,psm) in VARIANTS.items():
                    row={"variant":v,"fixture":doc,"format":case,"language":language,"psm":psm,"reference_sha256":digest(expected.encode())}
                    if blocked:
                        rows.append(dict(row,status="BLOCKED",reason=blocked));continue
                    start=time.perf_counter()
                    try:
                        a=extract_ocr(source,fmt,language=language,psm=psm)
                        actual="".join(b["raw_text"] for b in a["blocks"])
                        row.update(input_sha256=input_sha,ocr_version=a["ocr_version"],**compare_candidate(expected,actual))
                    except ReaderError as exc:
                        row.update(status="ERROR",reason=exc.code)
                    row["elapsed_s"]=round(time.perf_counter()-start,6)
                    rows.append(row)
    summary=summarize(rows)
    return {"scope":"SYNTHETIC_2X2_DIRECT_ADAPTER","rows":rows,**summary,
            "fixture_sha256":digest(FIXTURE.read_bytes()),"qualification":"NOT_PERFORMED"}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--run-id",default=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")+"-"+uuid.uuid4().hex[:8])
    args=parser.parse_args()
    import re, platform
    if not re.fullmatch(r"[0-9]{8}T[0-9]{6}Z-[a-f0-9]{8}",args.run_id): raise ValueError("invalid run ID")
    out=ROOT/"data"/"reader-test-evidence"/args.run_id
    out.mkdir(parents=True,exist_ok=False)
    before=git_state()
    preflight=inventory()
    ab=run_matrix()
    after=git_state()
    rows=ab["rows"]
    error=any(r["status"]=="ERROR" for r in rows)
    stage={"status":"ERROR" if error else "BLOCKED" if any(r["status"]=="BLOCKED" for r in rows) else "PASS" if ab["eligible_for_further_validation"] else "FAIL",
           "passed":sum(r["status"]=="PASS" for r in rows),"expected":len(rows)}
    status="FAIL" if error or stage["status"]=="FAIL" else "REVIEW_REQUIRED"
    code=1 if status=="FAIL" else 2
    report={"schema":"alina.reader.qa.v1","run_id":args.run_id,"status":status,"exit_code":code,
            "git_before":before,"git_after":after,"python":platform.python_version(),"system":platform.system(),
            "scope":"SYNTHETIC_OCR_AB_ONLY","qualification":"NOT_PERFORMED","preflight":preflight,"stages":{"ocr_ab":stage},"ocr_ab":ab}
    bundle(out,report)
    for v,r in ab["variants"].items(): print(v,r)
    print("CANDIDATES:",ab["eligible_for_further_validation"])
    print("SHARE ONLY:",out/"REPORT_BUNDLE.zip")
    return code

if __name__=="__main__":
    raise SystemExit(main())
