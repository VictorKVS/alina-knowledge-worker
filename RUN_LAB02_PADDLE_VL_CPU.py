"""ALINA LAB-02 / DR-09.18D1R: native PaddleOCR-VL CPU element recognition.
Pinned model and identical known synthetic crops. No download, no page parser, no KB admission.
"""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import html
import io
import json
import os
from pathlib import Path
import sys
import time
from uuid import uuid4
import zipfile

import ACQUIRE_LAB02_PADDLE_VL as acq
from RUN_OCR_MODEL_ROUTER_PILOT import LAB as OCR_LAB, PARENT, cases_from, metric
from RUN_ALINA_MODEL_BENCHMARK import aggregate

ACQUISITION="5538f4ba837597a039675b1d596b5fc646f4ef7dc6f298ed6287f22a6200679a"
MODEL="PaddleOCR-VL-1.5 / Transformers CPU float32"
STAGE="DR-09.18D1R"
PROMPT="OCR:"
THREADS=6

def write(path,obj):
    tmp=path.with_suffix(path.suffix+".tmp")
    tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding="utf-8")
    tmp.replace(path)

def find_corpus():
    candidates=sorted((OCR_LAB/"evidence").glob("*/REPORT_BUNDLE.zip"))
    for p in candidates:
        if acq.sha(p)==PARENT:return p
    raise ValueError("Pinned DR-09.13B corpus missing")

def verify_model():
    rows,wheels=acq.load_plans(acq.find_evidence(acq.PLAN_ZIP,"recover-*/REPORT_BUNDLE.zip"),
                               acq.find_evidence(acq.INSTALL_ZIP,"*/REPORT_BUNDLE.zip"))
    r=json.loads(acq.read_evidence(acq.find_evidence(ACQUISITION,"model-*/REPORT_BUNDLE.zip"),ACQUISITION)["REPORT.json"])
    if r["status"]!="MODEL_VERIFIED_INFERENCE_NOT_RUN" or r["revision"]!=acq.REV or r["verified_bytes"]!=acq.TOTAL:
        raise ValueError("Acquisition gate mismatch")
    old={x["name"]:x for x in r["verified"]}
    if len(r["verified"])!=12 or set(old)!=acq.NAMES:raise ValueError("Acquisition manifest mismatch")
    dest=acq.LAB/"models"/acq.REV
    if dest.is_symlink() or {p.name for p in dest.iterdir()}-acq.NAMES-{".cache"}:raise ValueError("Unexpected model directory content")
    verified=[]
    for row in rows:
        item=acq.verify_asset(dest/row["name"],row)
        if any(item[k]!=old[row["name"]][k] for k in ("name","bytes","sha256","source_sha256","source_git_blob_sha1")):
            raise ValueError("Acquisition report differs from local model")
        verified.append(item)
    actual={acq.norm(x.metadata["Name"]):x.version for x in acq.md.distributions()}
    expected={x["name"]:x["version"] for x in wheels}
    if any(actual.get(n)!=v for n,v in expected.items()) or set(actual)-set(expected)-{"pip"}:raise ValueError("Runtime inventory changed")
    return dest,verified

def eos_ids(model,processor):
    value=model.generation_config.eos_token_id
    if value is None:value=processor.tokenizer.eos_token_id
    if isinstance(value,int):value=[value]
    if not isinstance(value,(list,tuple)) or not value or not all(type(x) is int for x in value):
        raise ValueError("Unknown EOS configuration")
    return list(value)

def prepare_inputs(processor,image):
    # Native Transformers processor owns image resizing. Do not mix in
    # min_pixels from a different custom processor implementation.
    messages=[{"role":"user","content":[{"type":"image","image":image},{"type":"text","text":PROMPT}]}]
    return processor.apply_chat_template(messages,add_generation_prompt=True,tokenize=True,
                                         return_dict=True,return_tensors="pt").to("cpu")

def score_case(case,text,ids,eos,elapsed,prompt_count,limit):
    terminated=bool(ids) and ids[-1] in eos
    row={"id":case["id"],"kind":case["kind"],"bbox":case["bbox"],
         "input_sha256":hashlib.sha256(case["png"]).hexdigest(),"reference":case["reference"],
         "actual":text,"prompt":PROMPT,"status":"MEASURED" if terminated else "FAILED",
         "wall_s":round(elapsed,6),"termination":"EOS" if terminated else "NO_EOS",
         "max_new_tokens":limit,"runtime":{"prompt_eval_count":prompt_count,"eval_count":len(ids),"load_duration":None}}
    if terminated:row.update(metric(case["reference"],text))
    else:row["error"]="Generation did not reach EOS (budget/time/other stop); raw output retained, not scored"
    return row

def publish(root,report):
    report["summary"]=aggregate(MODEL,{"status":report["status"],"rows":report["rows"],
                                      "digest":acq.REV,"reason":report.get("error") or next((r.get("error") for r in report["rows"] if r["status"]=="FAILED"),None)})
    report["summary"]["source"]="LIVE_TRANSFORMERS_CPU"
    report["summary"]["device"]="CPU"
    report["summary"]["model_load_s"]=report.get("model_load_s")
    report["summary"]["observed_vram_bytes"]=None
    report["diagnostic_candidates"]=[]
    write(root/"REPORT.json",report)
    summary=report["summary"]
    with (root/"COMPARISON.csv").open("w",encoding="utf-8-sig",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(summary),delimiter=";");writer.writeheader();writer.writerow(summary)
    title="ALINA LAB-02 — DR-09.18D1R PaddleOCR-VL"
    md=[f"# {title}","",report["status"],"", "Known synthetic crops; CPU float32. Not qualification.",
        "","| Metric | Value |","|---|---|"]+[f"| {k} | {v} |" for k,v in summary.items()]
    for row in report["rows"]:
        md.extend(["",f"## {row['id']} — {row['status']}","","Reference:",row["reference"],"","Output:",row.get("actual","")])
        if row.get("error"):md.extend(["","Phase: "+str(row.get("phase","generation")),"Error: "+row["error"]])
    (root/"REPORT.md").write_text("\n".join(md)+"\n",encoding="utf-8")
    (root/"REPORT.html").write_text("<!doctype html><meta charset=utf-8><title>"+html.escape(title)+"</title><h1>"+html.escape(title)+"</h1><pre>"+html.escape("\n".join(md[2:]))+"</pre>",encoding="utf-8")
    files=sorted(p for p in root.iterdir() if p.is_file() and p.name not in {"SHA256SUMS.txt","REPORT_BUNDLE.zip"})
    sums=root/"SHA256SUMS.txt";sums.write_text("".join(f"{acq.sha(p)}  {p.name}\n" for p in files),encoding="utf-8")
    with zipfile.ZipFile(root/"REPORT_BUNDLE.zip","w",zipfile.ZIP_DEFLATED) as z:
        for p in files+[sums]:z.write(p,p.name)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",action="store_true",required=True)
    parser.parse_args()
    if os.name!="nt" or Path(sys.prefix).resolve()!=(acq.LAB/".venv").resolve() or sys.version_info[:2]!=(3,12) or sys.maxsize<2**32:
        print("BLOCKED: use dedicated 64-bit Windows Python 3.12 venv");return 1
    root=acq.LAB/"evidence"/("cpu-"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")+"-"+uuid4().hex[:8])
    root.mkdir(parents=True,exist_ok=False)
    report={"laboratory":"ALINA LAB-02","stage":STAGE,"status":"BLOCKED","scope":"SYNTHETIC_KNOWN_CROPS_NOT_HOLDOUT",
            "model":MODEL,"revision":acq.REV,"parent_sha256":PARENT,"acquisition_sha256":ACQUISITION,
            "script_sha256":acq.sha(Path(__file__)),"helper_sha256":{n:acq.sha(Path(__file__).with_name(n)) for n in
                ("ACQUIRE_LAB02_PADDLE_VL.py","RUN_OCR_MODEL_ROUTER_PILOT.py","RUN_OCR_CRITICAL_REGION_PILOT.py","RUN_ALINA_MODEL_BENCHMARK.py")},
            "production_kb":"BLOCKED","qualification":"NOT_PERFORMED","device":"cpu","dtype":"float32",
            "threads":THREADS,"preprocessing":"native processor defaults (no manual min_pixels override)","rows":[],"timing_note":"Model load separate; wall_s sum excludes load; CPU vs Ollama GPU not like-for-like",
            "source":"https://huggingface.co/PaddlePaddle/PaddleOCR-VL-1.5"}
    print("ALINA LAB-02 Evidence:",root,flush=True)
    started=time.perf_counter()
    try:
        # Set offline before importing torch/transformers; no model repository access in this stage.
        os.environ.update(HF_HOME=str(acq.LAB/"hf-cache"),HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1",
                          HF_HUB_DISABLE_TELEMETRY="1",HF_HUB_DISABLE_IMPLICIT_TOKEN="1",HF_HUB_DISABLE_UPDATE_CHECK="1",
                          DO_NOT_TRACK="1")
        dest,verified=verify_model()
        report["verified_model"]=verified
        cases=cases_from(find_corpus())
        for c in cases:(root/c["name"]).write_bytes(c["png"])
        import torch
        import psutil
        from PIL import Image
        from transformers import AutoModelForImageTextToText,AutoProcessor
        torch.set_num_threads(THREADS);torch.set_num_interop_threads(1);torch.manual_seed(42)
        process=psutil.Process()
        print("Loading verified model on CPU...",flush=True)
        t=time.perf_counter()
        processor=AutoProcessor.from_pretrained(str(dest),local_files_only=True,trust_remote_code=False)
        model=AutoModelForImageTextToText.from_pretrained(str(dest),local_files_only=True,trust_remote_code=False,
                                                         use_safetensors=True,dtype=torch.float32).to("cpu").eval()
        report["model_load_s"]=round(time.perf_counter()-t,6)
        report["runtime"]={"torch":torch.__version__,"transformers":acq.md.version("transformers"),
                           "torch_cuda_build":torch.version.cuda,"model_class":type(model).__name__,
                           "processor_class":type(processor).__name__,"image_processor_class":type(processor.image_processor).__name__,
                           "image_processor_size":str(getattr(processor.image_processor,"size",None)),
                           "rss_after_load_bytes":process.memory_info().rss}
        eos=eos_ids(model,processor);report["eos_token_ids"]=eos
        for i,c in enumerate(cases,1):
            t=time.perf_counter()
            phase="PREPROCESS"
            input_info=None
            try:
                # Official element-level OCR prompt; evaluator reference never passed to model.
                image=Image.open(io.BytesIO(c["png"])).convert("RGB")
                inputs=prepare_inputs(processor,image)
                input_info={k:{"shape":list(v.shape),"dtype":str(v.dtype)} for k,v in inputs.items() if hasattr(v,"shape")}
                phase="GENERATE"
                prompt_count=int(inputs["input_ids"].shape[-1])
                cap=192 if c["kind"]=="line" else 1024
                limit_s=180 if c["kind"]=="line" else 600
                with torch.inference_mode():
                    outputs=model.generate(**inputs,max_new_tokens=cap,max_time=limit_s,do_sample=False)
                ids=outputs[0][prompt_count:].tolist()
                phase="DECODE"
                actual=processor.decode(ids,skip_special_tokens=True,clean_up_tokenization_spaces=False)
                elapsed=time.perf_counter()-t
                write(root/f"response-{i:02}.json",{"id":c["id"],"generated_token_ids":ids,"response":actual,
                     "prompt_tokens":prompt_count,"eos_token_ids":eos,"max_time_s":limit_s,"wall_s":elapsed})
                row=score_case(c,actual,ids,eos,elapsed,prompt_count,cap)
                row["sampled_rss_bytes"]=process.memory_info().rss
                row["input_info"]=input_info
                row["phase"]="COMPLETE" if row["status"]=="MEASURED" else "GENERATION_STOP"
            except Exception as exc:
                row={"id":c["id"],"kind":c["kind"],"status":"FAILED","reference":c["reference"],
                     "error":f"{type(exc).__name__}: {exc}","phase":phase,"input_info":input_info,"wall_s":round(time.perf_counter()-t,6)}
            report["rows"].append(row);write(root/"REPORT.json",report)
            print(c["id"],row["status"],row.get("raw_exact"),row.get("wall_s"),flush=True)
            if row["status"]!="MEASURED":break
        report["status"]="COMPLETE_REVIEW_REQUIRED" if len(report["rows"])==9 and all(r["status"]=="MEASURED" for r in report["rows"]) else "INCOMPLETE"
    except KeyboardInterrupt:
        report["status"]="INCOMPLETE";report["error"]="Interrupted by operator"
    except Exception as exc:
        report["error"]=f"{type(exc).__name__}: {exc}"
    finally:
        report["total_wall_s"]=round(time.perf_counter()-started,6)
        publish(root,report)
        print(json.dumps({"laboratory":"ALINA LAB-02","status":report["status"],"summary":report["summary"],"error":report.get("error")},ensure_ascii=False,indent=2))
        print("Evidence:",root/"REPORT_BUNDLE.zip")
        try:os.startfile(str(root/"REPORT.html"))
        except OSError:pass
    return 0 if report["status"]=="COMPLETE_REVIEW_REQUIRED" else 1

if __name__=="__main__":
    raise SystemExit(main())
