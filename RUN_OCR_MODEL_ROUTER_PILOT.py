"""DR-09.17A: compare installed local vision models on identical known PDF rasters.
No downloads, no real data, no production changes or automatic KB admission.
"""
import argparse
import base64
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import statistics
import time
from uuid import uuid4
import zipfile

from RUN_OCR_CRITICAL_REGION_PILOT import LAB, PARENT, PROMPTS, api, load_parent, distance

# Manifest identity: full existing baseline pin; registry short pins for new candidates.
# Record full local digest before/after. Registry tags may change; fail closed.
MODELS = {
    "qwen3-vl:8b-instruct-q4_K_M": "0533d74300e4f9bc367d675d4e64ffd073d50ff16a2b4096cc2e8a1cf8c96319",
    "deepseek-ocr:3b": "0e7b018b8a22",
    "qwen3-vl:4b-instruct-q4_K_M": "84f7ed8042fa",
    "gemma3:4b": "68ceab7e468a",
    "minicpm-v:8b": "c92bfad01205",
}
PAGE_PROMPT = "Transcribe all visible text in reading order verbatim. Return only the text, one line per source line, without commentary or Markdown."


def sha(b):
    return hashlib.sha256(b).hexdigest()


def installed():
    tags=api("/api/tags")
    return {m["name"]:m for m in tags["models"] if isinstance(m.get("name"),str)}


def identity(tags, name):
    if name not in tags:
        raise ValueError(f"Local model missing: {name}; no download attempted")
    entry=tags[name]
    digest=entry.get("digest","")
    if not isinstance(digest,str) or not re.fullmatch(r"[a-f0-9]{64}",digest) or not digest.startswith(MODELS[name]):
        raise ValueError(f"Unexpected digest for {name}; review registry/tag before testing")
    return entry


def cases_from(path):
    lines=load_parent(path)  # pinned parent SHA, complete local manifest and CRC
    cases=[]
    for i,(l,e,png) in enumerate(lines,1):
        cases.append({"id":e["id"],"kind":"line","name":f"line-{i:02}.png","png":png,
                      "reference":e["reference"],"bbox":l["page_bbox"],"small":e["actual"],"tesseract":l["tesseract_words"]})
    with zipfile.ZipFile(path) as z:
        png=z.read("mixed-crop.png")
        parent=json.loads(z.read("REPORT.json"))
    cases.append({"id":"SCAN-REGION","kind":"page_region","name":"mixed-crop.png","png":png,
                  "reference":"\n".join(x["reference"] for x in cases),
                  "bbox":parent["routes"]["mixed"]["crop_box"]})
    return cases


def request(model,case):
    # Specialized model uses its documented OCR prompt, not a generic chat prompt.
    # This compares complete recognition configurations, not pure model ablation.
    prompt="Free OCR." if model.startswith("deepseek-ocr:") else (PROMPTS["A"] if case["kind"]=="line" else PAGE_PROMPT)
    options={"temperature":0,"seed":42,"num_ctx":4096,
             "num_predict":192 if case["kind"]=="line" else 1024}
    return {"model":model,"prompt":prompt,"images":[base64.b64encode(case["png"]).decode("ascii")],
            "stream":False,"keep_alive":"2m","options":options}


def metric(ref,actual):
    return {"raw_exact":ref==actual,"cer":distance(ref,actual)/len(ref),
            "line_order_exact":actual.splitlines()==ref.splitlines()}


def model_summary(rows):
    line=[r for r in rows if r["kind"]=="line" and r["status"]=="MEASURED"]
    page=[r for r in rows if r["kind"]=="page_region" and r["status"]=="MEASURED"]
    valid=line+page
    return {"line_measured":len(line),"line_expected":8,"line_exact":sum(r["raw_exact"] for r in line),
            "line_macro_cer":statistics.mean(r["cer"] for r in line) if line else None,
            "page_measured":len(page),"page_raw_exact":page[0]["raw_exact"] if page else None,
            "page_line_order_exact":page[0]["line_order_exact"] if page else None,
            "page_cer":page[0]["cer"] if page else None,
            "sum_wall_s":round(sum(r["wall_s"] for r in valid),6),
            "median_wall_s":statistics.median(r["wall_s"] for r in valid) if valid else None,
            "failed":len(rows)-len(valid)}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mixed-run",required=True)
    parser.add_argument("--models",nargs="+",choices=list(MODELS),required=True)
    args=parser.parse_args()
    if len(set(args.models))!=len(args.models):parser.error("Duplicate models")
    parent=Path(args.mixed_run).resolve()
    if parent.parent!=(LAB/"evidence").resolve():
        print("BLOCKED: parent must be an OCR lab evidence directory");return 1
    root=LAB/"evidence"/(datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")+"-"+uuid4().hex[:8])
    root.mkdir(parents=True,exist_ok=False)
    report={"stage":"DR-09.17A","scope":"SYNTHETIC_KNOWN_CROPS_NOT_HOLDOUT","status":"BLOCKED",
            "production_kb":"BLOCKED","qualification":"NOT_PERFORMED","parent_sha256":PARENT,
            "script_sha256":sha(Path(__file__).read_bytes()),"helper_sha256":sha(Path(__file__).with_name("RUN_OCR_CRITICAL_REGION_PILOT.py").read_bytes()),
            "expected_manifest_pins":{m:MODELS[m] for m in args.models},"models":args.models,"rows":[]}
    try:
        cases=cases_from(parent/"REPORT_BUNDLE.zip")
        report["ollama_version"]=api("/api/version")
        tags=installed()
        report["model_before"]={m:identity(tags,m) for m in args.models}
        for c in cases:
            (root/c["name"]).write_bytes(c["png"])
        for j,m in enumerate(args.models,1):
            # Sequential: no concurrent inference or implicit pull.
            if identity(installed(),m)["digest"]!=report["model_before"][m]["digest"]:
                raise ValueError("Model changed before inference")
            for i,c in enumerate(cases,1):
                req=request(m,c)
                row={"model":m,"id":c["id"],"kind":c["kind"],"bbox":c["bbox"],"input_sha256":sha(c["png"]),
                     "reference":c["reference"],"prompt":req["prompt"],"prompt_sha256":sha(req["prompt"].encode()),
                     "options":req["options"],"status":"FAILED"}
                if c["kind"]=="line":row.update(small=c["small"],tesseract=c["tesseract"])
                start=time.perf_counter()
                try:
                    res=api("/api/generate",req)
                    row["wall_s"]=round(time.perf_counter()-start,6)
                    (root/f"response-{j:02}-{i:02}.json").write_text(json.dumps(res,ensure_ascii=False,indent=2),encoding="utf-8")
                    if res.get("done") is not True or res.get("done_reason") not in (None,"stop") or not isinstance(res.get("response"),str):
                        raise ValueError("Incomplete generation")
                    text=res["response"]
                    row.update(actual=text,status="MEASURED",**metric(c["reference"],text))
                    row["runtime"]={k:res.get(k) for k in ("total_duration","load_duration","prompt_eval_count","eval_count","eval_duration")}
                except Exception as exc:
                    row["error"]=f"{type(exc).__name__}: {exc}"
                    row.setdefault("wall_s",round(time.perf_counter()-start,6))
                report["rows"].append(row)
                print(m,c["id"],row["status"],row.get("raw_exact"),flush=True)
                # A failed request ends this model; avoids repeating expensive failures.
                if row["status"]!="MEASURED":break
            if identity(installed(),m)["digest"]!=report["model_before"][m]["digest"]:
                raise ValueError("Model changed during inference")
        report["model_after"]={m:identity(installed(),m) for m in args.models}
        if any(report["model_after"][m]["digest"]!=report["model_before"][m]["digest"] for m in args.models):
            raise ValueError("Model changed after inference")
        report["status"]="COMPLETE_REVIEW_REQUIRED" if len(report["rows"])==9*len(args.models) and all(r["status"]=="MEASURED" for r in report["rows"]) else "INCOMPLETE"
    except Exception as exc:
        report["error"]=f"{type(exc).__name__}: {exc}"
    finally:
        report["summary"]={m:model_summary([r for r in report["rows"] if r["model"]==m]) for m in args.models}
        report["diagnostic_candidates"]=[m for m,s in report["summary"].items() if report["status"]=="COMPLETE_REVIEW_REQUIRED" and s["line_exact"]==8 and s["page_raw_exact"]]
        (root/"REPORT.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
        files=sorted(f for f in root.iterdir() if f.is_file())
        sums=root/"SHA256SUMS.txt"
        sums.write_text("".join(f"{sha(f.read_bytes())}  {f.name}\n" for f in files),encoding="utf-8")
        with zipfile.ZipFile(root/"REPORT_BUNDLE.zip","w",zipfile.ZIP_DEFLATED) as z:
            for f in files+[sums]:z.write(f,f.name)
        print(json.dumps({"status":report["status"],"summary":report["summary"],"error":report.get("error")},ensure_ascii=True,indent=2))
        print("Evidence:",root)
        if os.name=="nt":
            try:os.startfile(str(root))
            except OSError:pass
    return 0 if report["status"]=="COMPLETE_REVIEW_REQUIRED" else 1


if __name__=="__main__":
    raise SystemExit(main())
