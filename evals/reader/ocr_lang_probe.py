"""DR-09.06: two WinRT languages, geometry-aligned exact agreement, synthetic only."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
import math
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import tempfile
import time
import uuid

from PIL import __version__ as pillow_version
from evals.reader.ocr_dual_probe import digest, font_paths, render_page, score
from evals.reader.ocr_glyph_probe import git_state

ROOT=Path(__file__).resolve().parents[2]
BRIDGE=Path(__file__).with_name("ocr_lang_windows.ps1")
LANGUAGES=("ru-RU","en-US")
PROFILES=("CLEAN","JPEG45","SMALL_BLUR")
TIMEOUT=25
MIN_IOU=0.5
MIN_COVERAGE=0.8
# New fixed holdout: all five lines per page are evaluated, no tuning on this set.
FIXTURES={
    "LANG-INVOICE":("Счет / Invoice 701\nКод: R5-S18.\nAmount: $ 218.50.\nОплата до 11.02.2027.\nRate: S = 15 + 5.",0),
    "LANG-LOG":("Журнал / Event log\nAccess: DENY; запись S04.\nВремя: 17:05, 29.12.2026.\nCheck: A = 5 * 9.\nСтатус: проверка.",1),
    "LANG-METER":("Measurement sheet\nПрибор: M-S05.\nPressure: 3.75 bar.\nФормула: Y = 5 + S.\nЦена: $ 42.00.",0),
    "LANG-NOTICE":("Notice / Уведомление\nRef: Q5-205; код S17.\nСрок: 07.03.2027, 09:15.\nFee: $ 56; X = 5 * 8.\nИтог: без замены знаков.",1),
}


def valid_box(box,size):
    if not isinstance(box,list) or len(box)!=4 or any(
        type(n) not in (int,float) or not math.isfinite(n) for n in box):
        return False
    l,t,r,b=box;w,h=size
    return 0<=l<r<=w and 0<=t<b<=h


def parse_result(payload, language, size):
    if not isinstance(payload,dict) or payload.get("requested_language")!=language:
        raise ValueError("invalid_windows_result")
    status=payload.get("status")
    if status=="BLOCKED" and payload.get("reason") in (
        "WINDOWS_OCR_LANGUAGE_UNAVAILABLE","WINDOWS_OCR_DIMENSION_LIMIT","WINDOWS_OCR_ROTATION_UNSUPPORTED"):
        return {"status":"BLOCKED","reason":payload["reason"]}
    actual=payload.get("actual_language")
    if status!="OK" or not isinstance(actual,str) or actual.lower().split("-")[0]!=language.lower().split("-")[0]:
        raise ValueError("invalid_language_or_status")
    angle=payload.get("angle")
    if type(angle) not in (int,float) or not math.isfinite(angle) or abs(angle)>0.001:
        raise ValueError("invalid_angle")
    lines=payload.get("lines")
    if not isinstance(lines,list) or len(lines)>200:
        raise ValueError("invalid_lines")
    for line in lines:
        if not isinstance(line,dict) or not isinstance(line.get("text"),str) or not line["text"].strip() or len(line["text"])>2000 or any(ord(c)<32 for c in line["text"]) or not valid_box(line.get("box"),size):
            raise ValueError("invalid_line")
    if sum(len(line["text"]) for line in lines)>4000:
        raise ValueError("ocr_text_limit")
    return {"status":"OK","requested_language":language,"actual_language":actual,"angle":angle,
            "lines":[{"text":line["text"],"box":line["box"]} for line in lines]}


def windows_read(path,language,size,powershell):
    if not powershell:
        return {"status":"BLOCKED","reason":"WINDOWS_OCR_UNAVAILABLE"}
    result=path.with_suffix("."+language+".json")
    try:
        subprocess.run([powershell,"-NoProfile","-NonInteractive","-ExecutionPolicy","Bypass",
                        "-File",str(BRIDGE),"-InputPng",str(path),"-LanguageTag",language,
                        "-ResultPath",str(result)],capture_output=True,timeout=TIMEOUT,check=True,
                       creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        if not result.is_file() or result.stat().st_size>256*1024:
            raise ValueError("invalid_windows_output")
        return parse_result(json.loads(result.read_text(encoding="utf-8-sig")),language,size)
    except subprocess.TimeoutExpired:
        return {"status":"ERROR","reason":"WINDOWS_OCR_TIMEOUT"}
    except (OSError,ValueError,subprocess.SubprocessError):
        return {"status":"ERROR","reason":"WINDOWS_OCR_ENGINE_OR_OUTPUT_ERROR"}


def iou(a,b):
    area=lambda x:(x[2]-x[0])*(x[3]-x[1])
    inter=max(0,min(a[2],b[2])-max(a[0],b[0]))*max(0,min(a[3],b[3])-max(a[1],b[1]))
    return inter/(area(a)+area(b)-inter)


def monotonic(lines):
    # Single-column unrotated synthetic pages; overlapping vertical boxes are ambiguous.
    return all(a["box"][3]<=b["box"][1] for a,b in zip(lines,lines[1:]))


def reconcile(ru,en):
    """No known text, font, reference count or labels enter agreement."""
    if ru["status"]!="OK" or en["status"]!="OK":
        return {"status":"UNAVAILABLE","reason":"ENGINE_UNAVAILABLE","accepted":[],"conflicts":[]}
    a,b=ru["lines"],en["lines"]
    if not a or len(a)!=len(b) or not monotonic(a) or not monotonic(b):
        return {"status":"REVIEW_REQUIRED","reason":"LINE_STRUCTURE_MISMATCH","accepted":[],"conflicts":[]}
    # All pairings must be unique by geometry and compatible with ordinal order.
    matches=[[j for j,y in enumerate(b) if iou(x["box"],y["box"])>=MIN_IOU] for x in a]
    if any(js!=[i] for i,js in enumerate(matches)):
        return {"status":"REVIEW_REQUIRED","reason":"GEOMETRY_MISMATCH","accepted":[],"conflicts":[]}
    accepted=[]; conflicts=[]
    for i,(x,y) in enumerate(zip(a,b),1):
        if x["text"]==y["text"]:
            # Preserve both original boxes and exact string, never construct edited text.
            accepted.append({"index":i,"text":x["text"],"ru_box":x["box"],"en_box":y["box"]})
        else: conflicts.append({"index":i,"ru_text":x["text"],"en_text":y["text"]})
    return {"status":"AGREED" if not conflicts else "REVIEW_REQUIRED","reason":None if not conflicts else "TEXT_CONFLICT",
            "accepted":accepted,"conflicts":conflicts}


def slot(box,size,reference_count):
    # Reference-only evaluator, uses known render_page layout; not used in reconcile.
    center=(box[1]+box[3])/2*900/size[1]
    matches=[i for i in range(reference_count) if 75+i*95<=center<165+i*95]
    return matches[0] if len(matches)==1 else None


def evaluate(expected,size,agreement):
    lines=expected.split("\n")
    buckets={};wrong=0
    for a in agreement["accepted"]:
        r=slot(a["ru_box"],size,len(lines));e=slot(a["en_box"],size,len(lines))
        if r is None or r!=e:
            wrong+=1
        else: buckets.setdefault(r,[]).append(a["text"])
    correct=0;wrong_slots=[]
    for i,values in buckets.items():
        if len(values)==1 and values[0]==lines[i]:
            correct+=1
        else:
            wrong+=len(values);wrong_slots.append(i+1)
    return {"reference_lines":len(lines),"accepted":len(agreement["accepted"]),
            "correct_accept":correct,"wrong_accept":wrong,"uncovered_reference":len(lines)-correct,
            "wrong_reference_line_ids":wrong_slots}


def raw_score(ref,result):
    if result["status"]!="OK":
        return None
    return score(ref,"\n".join(x["text"] for x in result["lines"]),tuple(range(len(ref.split("\n")))))


def summarize(rows):
    expected={(name,p) for name in FIXTURES for p in PROFILES}
    keys=[(r["fixture"],r["profile"]) for r in rows]
    if len(keys)!=len(expected) or set(keys)!=expected:
        raise ValueError("matrix_incomplete")
    groups={lang:{"passed":0,"measured":0,"blocked":0,"errors":0,"cer_sum":0.0,"wer_sum":0.0,"elapsed_s":0.0} for lang in LANGUAGES}
    totals={key:0 for key in ("reference_lines","accepted","correct_accept","wrong_accept","uncovered_reference")}
    unavailable=0; agreed_pages=0; review_pages=0; structure_reviews=0; text_reviews=0
    for row in rows:
        ref=FIXTURES[row["fixture"]][0]
        if row.get("reference_sha256")!=digest(ref.encode()) or any(not re.fullmatch(r"[a-f0-9]{64}",row.get(k,"")) for k in ("input_sha256","pixel_sha256")):
            raise ValueError("invalid_provenance")
        size=row["size"]
        if list(size)!=([1000,643] if row["profile"]=="SMALL_BLUR" else [1400,900]):
            raise ValueError("invalid_size")
        for lang in LANGUAGES:
            r=row["views"][lang]
            g=groups[lang];g["elapsed_s"]+=r["elapsed_s"]
            if r["status"]=="OK":
                parse_result(r,lang,size)
                s=raw_score(ref,r)
                if r.get("metrics")!=s: raise ValueError("raw_score_mismatch")
                g["measured"]+=1;g["passed"]+=s["status"]=="PASS";g["cer_sum"]+=s["cer"];g["wer_sum"]+=s["wer"]
            elif r["status"]=="BLOCKED": g["blocked"]+=1
            elif r["status"]=="ERROR": g["errors"]+=1
            else: raise ValueError("invalid_view_status")
        a=reconcile(*(row["views"][lang] for lang in LANGUAGES))
        if a!=row["agreement"]: raise ValueError("agreement_mismatch")
        ev=evaluate(ref,size,a)
        if ev!=row["evaluation"]: raise ValueError("evaluation_mismatch")
        for k in totals: totals[k]+=ev[k]
        unavailable+=a["status"]=="UNAVAILABLE";agreed_pages+=a["status"]=="AGREED";review_pages+=a["status"]=="REVIEW_REQUIRED"
        structure_reviews+=a["reason"] in ("LINE_STRUCTURE_MISMATCH","GEOMETRY_MISMATCH")
        text_reviews+=a["reason"]=="TEXT_CONFLICT"
    for g in groups.values():
        n=g["measured"];cer=g.pop("cer_sum");wer=g.pop("wer_sum")
        g["cer_macro"]=cer/n if n else None;g["wer_macro"]=wer/n if n else None
        g["elapsed_s"]=round(g["elapsed_s"],3);g["expected"]=len(expected)
    totals["coverage"]=totals["correct_accept"]/totals["reference_lines"] if not unavailable else None
    totals["precision"]=totals["correct_accept"]/totals["accepted"] if totals["accepted"] else None
    candidate=not unavailable and totals["wrong_accept"]==0 and totals["coverage"]>=MIN_COVERAGE
    status="CANDIDATE" if candidate else "ERROR" if any(g["errors"] for g in groups.values()) else "BLOCKED" if unavailable else "FAIL"
    return {"status":status,"language_metrics":groups,"agreement_metrics":totals,
            "pages":{"agreed":agreed_pages,"review":review_pages,"unavailable":unavailable,
                     "structure_review":structure_reviews,"text_review":text_reviews,"expected":len(expected)},
            "eligible_for_further_validation":candidate}


def run_matrix():
    paths=font_paths()
    if any(not p.is_file() or not 0<p.stat().st_size<=32*1024*1024 for p in paths):
        return {"status":"BLOCKED","reason":"font_missing_or_invalid"}
    ps=shutil.which("powershell.exe") if os.name=="nt" else None
    rows=[]
    with tempfile.TemporaryDirectory(prefix="alina-lang-") as directory:
        for name,(expected,fontidx) in FIXTURES.items():
            for profile in PROFILES:
                raw,size,pixel=render_page(expected,paths[fontidx],profile)
                path=Path(directory)/(name+"-"+profile+".png");path.write_bytes(raw)
                views={}
                for lang in LANGUAGES:
                    start=time.perf_counter();v=windows_read(path,lang,size,ps)
                    v["elapsed_s"]=round(time.perf_counter()-start,6)
                    v["metrics"]=raw_score(expected,v);views[lang]=v
                a=reconcile(*[views[lang] for lang in LANGUAGES])
                rows.append({"fixture":name,"profile":profile,"input_sha256":digest(raw),"pixel_sha256":pixel,"size":size,
                             "reference_sha256":digest(expected.encode()),"views":views,"agreement":a,
                             "evaluation":evaluate(expected,size,a)})
    return {**summarize(rows),"rows":rows,"font_hashes":{p.name:digest(p.read_bytes()) for p in paths}}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--run-id",default=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")+"-"+uuid.uuid4().hex[:8])
    args=parser.parse_args()
    if not re.fullmatch(r"[0-9]{8}T[0-9]{6}Z-[a-f0-9]{8}",args.run_id): raise ValueError("invalid_run_id")
    before=git_state()
    try: result=run_matrix()
    except Exception: result={"status":"ERROR","reason":"experiment_processing_error"}
    after=git_state()
    code=1 if result["status"] in ("FAIL","ERROR") else 2
    report={"schema":"alina.reader.lang.ocr.qa.v1","scope":"SYNTHETIC_WINRT_LANGUAGE_AGREEMENT_ONLY",
            "run_id":args.run_id,"qualification":"NOT_PERFORMED","production_promotion":"NOT_PERFORMED",
            "git_before":before,"git_after":after,"system":platform.system(),"platform_version":platform.version(),
            "python":platform.python_version(),"pillow":pillow_version,"thresholds":{"min_iou":MIN_IOU,"min_coverage":MIN_COVERAGE},
            "probe_sha256":digest(Path(__file__).read_bytes()),"bridge_sha256":digest(BRIDGE.read_bytes()),
            "exit_code":code,**result}
    out=ROOT/"data"/"reader-test-evidence"/args.run_id;out.mkdir(parents=True,exist_ok=False)
    (out/"REPORT.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("REPORT:",result["status"],"EXIT:",code)
    if "language_metrics" in result:
        for lang,m in result["language_metrics"].items(): print(lang,json.dumps(m,ensure_ascii=True))
        print("AGREEMENT:",json.dumps(result["agreement_metrics"]))
        print("PAGES:",json.dumps(result["pages"]))
        print("CANDIDATE:",result["eligible_for_further_validation"])
        for row in result["rows"]:
            print(row["fixture"],row["profile"],row["agreement"]["status"],row["agreement"]["reason"],row["evaluation"])
    else: print("REASON:",result["reason"])
    print("LOCAL REPORT:",out/"REPORT.json")
    return code


if __name__=="__main__":
    raise SystemExit(main())
