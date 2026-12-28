"""DR-09.03: BEST line OCR and strict three-view agreement, synthetic only."""
from __future__ import annotations
import argparse
from collections import Counter
import json
import platform
from pathlib import Path
import re
import tempfile
import time
import uuid
from datetime import datetime, timezone

from src.alina_reader.core import ReaderError, sha256_file
from src.alina_reader.ocr import get_engine, raster_pages, recognize_image
from src.alina_reader.preflight import inventory
from evals.reader.format_probe import FIXTURE, generate, digest, font_path
from evals.reader.ocr_ab_probe import CHALLENGE, FORMATS, compare_candidate
from evals.reader.ocr_model_probe import DIRS, model_environment, model_hashes, prepare
from evals.reader.run_report import ROOT, bundle, git_state

DIGIT="Контрольная запись\nПараметр 5 = 4.\nСтоимость: $ 48.\nФормула: 5 = 12 * 4.\nEnglish: S, 5 and $ are different.\n"
PROFILES={"A":"BEST_PAGE_ORIGINAL","B":"BEST_PAGE_UPSCALE2","C":"BEST_LINE_PSM7_UPSCALE2","D":"THREE_VIEW_MAJORITY"}

def consensus(outputs):
    """No repairs, language assumptions, or padding. Abstain on structural mismatch."""
    if len(outputs)!=3 or any(not isinstance(x,str) or not x.endswith("\n") for x in outputs):
        return None
    lines=[x.splitlines() for x in outputs]
    if len({len(x) for x in lines})!=1: return None
    out=[]
    for group in zip(*lines):
        if len({len(x) for x in group})!=1: return None
        line=[]
        for chars in zip(*group):
            char,count=Counter(chars).most_common(1)[0]
            if count<2: return None
            line.append(char)
        out.append("".join(line))
    return "\n".join(out)+"\n"

def line_ocr(image,baseline,engine):
    """Use only the engine's visual line boxes; never reference gold to locate text."""
    w,h=image.size
    out=[]
    if not baseline or len(baseline)>100: raise ValueError("line_count_limit")
    for raw,box,conf in baseline:
        l,t,r,b=box
        if not (0<=l<r<=w and 0<=t<b<=h): raise ValueError("invalid_line")
        bounds=(max(0,l-12),max(0,t-6),min(w,r+12),min(h,b+6))
        with image.crop(bounds) as cut:
            with prepare(cut,"UPSCALE2_CONTRAST") as prepared:
                found=recognize_image(prepared,engine,"rus+eng",7)
                if len(found)!=1: raise ValueError("line_segment_mismatch")
                out.append(found[0][0])
    return "".join(out)

def summarize(rows):
    expected={(v,d,f) for v in PROFILES for d in ("GOLD-001","SYMBOL-001","DIGIT-001") for f in FORMATS}
    ids=[(r["variant"],r["fixture"],r["format"]) for r in rows]
    if len(ids)!=len(expected) or set(ids)!=expected: raise ValueError("matrix incomplete")
    summary={}
    for v in PROFILES:
        group=[r for r in rows if r["variant"]==v]
        summary[v]={"passed":sum(r["status"]=="PASS" for r in group),"expected":len(group),
                    "elapsed_s":round(sum(r.get("elapsed_s",0) for r in group),3)}
    return {"variants":summary,"eligible_for_further_validation":[v for v,r in summary.items() if r["passed"]==r["expected"]],
            "production_promotion":"NOT_PERFORMED"}

def run_matrix():
    gold=json.loads(FIXTURE.read_text(encoding="utf-8"))
    fixtures={"GOLD-001":gold["text"],"SYMBOL-001":CHALLENGE,"DIGIT-001":DIGIT}
    rows=[]; base=DIRS["BEST"]; hashes=model_hashes(base)
    blocked="model_files_missing_or_invalid" if hashes is None else None
    with model_environment(base):
        if not blocked:
            try: engine,version=get_engine("rus+eng")
            except ReaderError as exc: blocked=exc.code
        with tempfile.TemporaryDirectory(prefix="alina-ocr-line-") as directory:
            for doc,expected in fixtures.items():
                for case,(fmt,ext) in FORMATS.items():
                    source=Path(directory)/(doc+"-"+case+ext)
                    inputs={}; outputs={}; timing={}; problems={}
                    if not blocked:
                        try:
                            raw=generate(case,expected)
                            source.write_bytes(raw)
                            inputs["input_sha256"]=digest(raw)
                            pages=list(raster_pages(source,fmt))
                            try:
                                if len(pages)!=1: raise ValueError("single_page_fixture_required")
                                im=pages[0]
                                for v in "ABC":
                                    start=time.perf_counter()
                                    try:
                                        if v=="A":
                                            baseline=recognize_image(im,engine,"rus+eng",6)
                                            outputs[v]="".join(x[0] for x in baseline)
                                        elif v=="B":
                                            with prepare(im,"UPSCALE2_CONTRAST") as prepared:
                                                outputs[v]="".join(x[0] for x in recognize_image(prepared,engine,"rus+eng",6))
                                        else:
                                            if "A" not in outputs: raise ValueError("baseline_unavailable")
                                            outputs[v]=line_ocr(im,baseline,engine)
                                    except ReaderError as exc: problems[v]=exc.code
                                    except Exception: problems[v]="line_or_page_processing_failed"
                                    timing[v]=round(time.perf_counter()-start,6)
                            finally:
                                for im in pages: im.close()
                        except Exception:
                            problems.update({v:"fixture_or_raster_failed" for v in "ABC"})
                        start=time.perf_counter()
                        outputs["D"]=consensus([outputs.get(v) for v in "ABC"])
                        timing["D"]=round(time.perf_counter()-start+sum(timing.values()),6)
                    for v,method in PROFILES.items():
                        row={"variant":v,"fixture":doc,"format":case,"model":"BEST","preprocess":method,
                             "language":"rus+eng","psm":6 if v in "AB" else 7 if v=="C" else "6+7",
                             "reference_sha256":digest(expected.encode()),**inputs}
                        if blocked: row.update(status="BLOCKED",reason=blocked)
                        elif v in problems: row.update(status="ERROR",reason=problems[v])
                        elif outputs.get(v) is None: row.update(status="REVIEW_REQUIRED",reason="views_disagree_or_alignment_invalid")
                        else: row.update(ocr_version=version,**compare_candidate(expected,outputs[v]))
                        if v in timing: row["elapsed_s"]=timing[v]
                        rows.append(row)
    result=summarize(rows)
    return {"scope":"SYNTHETIC_LINE_AND_CONSENSUS","rows":rows,**result,"model_hashes":hashes,
            "font_sha256":sha256_file(font_path()),"fixture_sha256":digest(FIXTURE.read_bytes()),
            "qualification":"NOT_PERFORMED"}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--run-id",default=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")+"-"+uuid.uuid4().hex[:8])
    args=parser.parse_args()
    if not re.fullmatch(r"[0-9]{8}T[0-9]{6}Z-[a-f0-9]{8}",args.run_id): raise ValueError("invalid run ID")
    out=ROOT/"data"/"reader-test-evidence"/args.run_id
    out.mkdir(parents=True,exist_ok=False)
    before=git_state(); preflight=inventory(); ab=run_matrix(); after=git_state()
    rows=ab["rows"]
    error=any(r["status"]=="ERROR" for r in rows)
    stage={"status":"ERROR" if error else "BLOCKED" if any(r["status"]=="BLOCKED" for r in rows) else "PASS" if ab["eligible_for_further_validation"] else "FAIL",
           "passed":sum(r["status"]=="PASS" for r in rows),"expected":len(rows)}
    status="FAIL" if error or stage["status"]=="FAIL" else "REVIEW_REQUIRED"
    code=1 if status=="FAIL" else 2
    report={"schema":"alina.reader.qa.v1","run_id":args.run_id,"status":status,"exit_code":code,
            "git_before":before,"git_after":after,"python":platform.python_version(),"system":platform.system(),
            "scope":"SYNTHETIC_OCR_LINE_AB_ONLY","qualification":"NOT_PERFORMED","preflight":preflight,
            "stages":{"ocr_line_ab":stage},"ocr_ab":ab}
    bundle(out,report)
    for v,r in ab["variants"].items(): print(v,r)
    print("CANDIDATES:",ab["eligible_for_further_validation"])
    print("SHARE ONLY:",out/"REPORT_BUNDLE.zip")
    return code

if __name__=="__main__":
    raise SystemExit(main())
