"""ALINA LAB-02 / DR-09.18D2: paired prompt diagnostic on known arithmetic crops."""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import html
import io
import json
import os
from pathlib import Path
import re
import sys
import time
from uuid import uuid4
import zipfile

import RUN_LAB02_PADDLE_VL_CPU as cpu

STAGE = "DR-09.18D2"
PROMPTS = ("OCR:", "Formula Recognition:")
# Coordinates on the exact pinned 522x57 line-05.png, manually selected.
PARTS = (((0, 0, 170, 57), "12 × 3 = 36"),
         ((180, 0, 333, 57), "48 ÷ 6 = 8"),
         ((345, 0, 522, 57), "−5 + 2 = −3"))

def normalized(text):
    """Restricted notation conversion, NOT a general LaTeX parser or equivalence test."""
    s = text.strip()
    for left, right in ((r"\(", r"\)"), (r"\[", r"\]"), ("$$", "$$"), ("$", "$")):
        if s.startswith(left) and s.endswith(right) and len(s) > len(left)+len(right):
            s = s[len(left):-len(right)].strip()
            break
    s = re.sub(r"\\(times|div)(?![A-Za-z])", lambda m: {"times":"×","div":"÷"}[m[1]], s)
    s = s.replace("-", "−")
    # Grammar deliberately forbids spaces inside numeric literals, decimals,
    # unknown macros, braces, surrounding chatter and changes of digits.
    m = re.fullmatch(r"\s*(−?[0-9]+)\s*([×÷+−])\s*(−?[0-9]+)\s*=\s*(−?[0-9]+)\s*", s)
    return "".join(m.groups()[:3]) + "=" + m[4] if m else None

def crops(parent):
    from PIL import Image
    case = next(c for c in cpu.cases_from(parent) if c["id"] == "MATH-arial")
    if case["reference"] != "; ".join(ref for _, ref in PARTS):
        raise ValueError("Pinned mathematical text differs")
    image = Image.open(io.BytesIO(case["png"])).convert("RGB")
    if image.size != (522,57):
        raise ValueError("Unexpected source geometry")
    cases=[]
    for i,(box,ref) in enumerate(PARTS,1):
        output=io.BytesIO()
        image.crop(box).save(output,format="PNG")
        png=output.getvalue()
        cases.append({"id":f"FORMULA-{i:02}","bbox_on_line":box,"reference":ref,
                      "png":png,"input_sha256":hashlib.sha256(png).hexdigest(),
                      "parent_line_sha256":hashlib.sha256(case["png"]).hexdigest()})
    return cases,case["png"]

def score(reference, actual):
    n = normalized(actual)
    return {**cpu.metric(reference,actual), "normalized":n,
            "notation_match":n is not None and n == normalized(reference)}

def publish(root, report):
    summary=[]
    for prompt in PROMPTS:
        rows=[r for r in report["rows"] if r["prompt"]==prompt and r["status"]=="MEASURED"]
        summary.append({"prompt":prompt,"measured":len(rows),"expected":3,
                        "raw_exact":sum(r["raw_exact"] for r in rows),
                        "notation_match":sum(r["notation_match"] for r in rows),
                        "wall_s":round(sum(r["wall_s"] for r in rows),6)})
    report["summary"]=summary
    cpu.write(root/"REPORT.json",report)
    with (root/"COMPARISON.csv").open("w",encoding="utf-8-sig",newline="") as f:
        writer=csv.DictWriter(f,fieldnames=list(summary[0]),delimiter=";")
        writer.writeheader();writer.writerows(summary)
    md=[f"# ALINA LAB-02 — {STAGE}",report["status"],
        "Three known arithmetic crops, paired prompts, no qualification.",
        "| Prompt | Measured / expected | Raw exact | Notation match | CPU seconds |",
        "|---|---|---|---|---|"]
    for s in summary:
        md.append(f"| {s['prompt']} | {s['measured']}/3 | {s['raw_exact']} | {s['notation_match']} | {s['wall_s']} |")
    for r in report["rows"]:
        md.extend(["",f"## {r['id']} / {r['prompt']} / {r['status']}",
                   "Reference: "+r["reference"],"Output: "+str(r.get("actual","")),
                   "Notation match: "+str(r.get("notation_match")),"Error: "+str(r.get("error",""))])
    if report.get("error"):md.extend(["","Run error: "+report["error"]])
    body="\n".join(md)+"\n"
    (root/"REPORT.md").write_text(body,encoding="utf-8")
    (root/"REPORT.html").write_text("<!doctype html><meta charset=utf-8><pre>"+html.escape(body)+"</pre>",encoding="utf-8")
    files=sorted(p for p in root.iterdir() if p.is_file() and p.name not in {"SHA256SUMS.txt","REPORT_BUNDLE.zip"})
    sums=root/"SHA256SUMS.txt"
    sums.write_text("".join(f"{cpu.acq.sha(p)}  {p.name}\n" for p in files),encoding="utf-8")
    with zipfile.ZipFile(root/"REPORT_BUNDLE.zip","w",zipfile.ZIP_DEFLATED) as z:
        for p in files+[sums]:z.write(p,p.name)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run",action="store_true",required=True)
    parser.parse_args()
    if os.name!="nt" or Path(sys.prefix).resolve()!=(cpu.acq.LAB/".venv").resolve() or sys.version_info[:2]!=(3,12) or sys.maxsize<2**32:
        print("BLOCKED: use dedicated 64-bit Windows Python 3.12 venv");return 1
    root=cpu.acq.LAB/"evidence"/("formula-"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")+"-"+uuid4().hex[:8])
    root.mkdir(parents=True,exist_ok=False)
    report={"laboratory":"ALINA LAB-02","stage":STAGE,"status":"BLOCKED",
            "scope":"KNOWN_SINGLE_LINE_THREE_MANUAL_ARITHMETIC_CROPS_NOT_HOLDOUT",
            "model":cpu.MODEL,"revision":cpu.acq.REV,"parent_sha256":cpu.PARENT,
            "acquisition_sha256":cpu.ACQUISITION,"production_kb":"BLOCKED",
            "qualification":"NOT_PERFORMED","device":"cpu","dtype":"float32",
            "threads":cpu.THREADS,"max_new_tokens":192,"max_time_s":180,
            "source":"https://huggingface.co/PaddlePaddle/PaddleOCR-VL-1.5",
            "rows":[],"script_sha256":cpu.acq.sha(Path(__file__)),
            "helper_sha256":{n:cpu.acq.sha(Path(__file__).with_name(n)) for n in
                ("RUN_LAB02_PADDLE_VL_CPU.py","ACQUIRE_LAB02_PADDLE_VL.py","RUN_OCR_MODEL_ROUTER_PILOT.py",
                 "RUN_OCR_CRITICAL_REGION_PILOT.py","RUN_ALINA_MODEL_BENCHMARK.py")}}
    start=time.perf_counter()
    print("ALINA LAB-02 Evidence:",root,flush=True)
    try:
        os.environ.update(HF_HOME=str(cpu.acq.LAB/"hf-cache"),HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1",
                          HF_HUB_DISABLE_TELEMETRY="1",HF_HUB_DISABLE_IMPLICIT_TOKEN="1",HF_HUB_DISABLE_UPDATE_CHECK="1",
                          DO_NOT_TRACK="1")
        dest,report["verified_model"]=cpu.verify_model()
        cases,orig=crops(cpu.find_corpus())
        (root/"source-line.png").write_bytes(orig)
        for c in cases:(root/(c["id"]+".png")).write_bytes(c["png"])
        import torch
        from PIL import Image
        from transformers import AutoModelForImageTextToText,AutoProcessor
        torch.set_num_threads(cpu.THREADS);torch.set_num_interop_threads(1);torch.manual_seed(42)
        t=time.perf_counter()
        processor=AutoProcessor.from_pretrained(str(dest),local_files_only=True,trust_remote_code=False)
        model=AutoModelForImageTextToText.from_pretrained(str(dest),local_files_only=True,trust_remote_code=False,
                                                         use_safetensors=True,dtype=torch.float32).to("cpu").eval()
        report["model_load_s"]=round(time.perf_counter()-t,6)
        eos=cpu.eos_ids(model,processor);report["eos_token_ids"]=eos
        for c in cases:
            for prompt in PROMPTS:
                t=time.perf_counter()
                row={k:v for k,v in c.items() if k!="png"}
                row.update(prompt=prompt,status="FAILED")
                try:
                    image=Image.open(io.BytesIO(c["png"])).convert("RGB")
                    messages=[{"role":"user","content":[{"type":"image","image":image},{"type":"text","text":prompt}]}]
                    inputs=processor.apply_chat_template(messages,add_generation_prompt=True,tokenize=True,
                                                         return_dict=True,return_tensors="pt").to("cpu")
                    count=int(inputs["input_ids"].shape[-1])
                    row["input_info"]={k:{"shape":list(v.shape),"dtype":str(v.dtype)} for k,v in inputs.items() if hasattr(v,"shape")}
                    with torch.inference_mode():
                        outputs=model.generate(**inputs,max_new_tokens=192,max_time=180,do_sample=False)
                    ids=outputs[0][count:].tolist()
                    row.update(generated_token_ids=ids,prompt_tokens=count,output_tokens=len(ids))
                    actual=processor.decode(ids,skip_special_tokens=True,clean_up_tokenization_spaces=False)
                    row["actual"]=actual
                    if not ids or ids[-1] not in eos:raise ValueError("NO_EOS: not scored")
                    row.update(score(c["reference"],actual),status="MEASURED")
                except Exception as exc:
                    row["error"]=f"{type(exc).__name__}: {exc}"
                row["wall_s"]=round(time.perf_counter()-t,6)
                report["rows"].append(row);cpu.write(root/"REPORT.json",report)
                print(c["id"],prompt,row["status"],row.get("notation_match"),flush=True)
        report["status"]="COMPLETE_REVIEW_REQUIRED" if len(report["rows"])==6 and all(r["status"]=="MEASURED" for r in report["rows"]) else "INCOMPLETE"
    except KeyboardInterrupt:
        report["status"]="INCOMPLETE";report["error"]="Interrupted by operator"
    except Exception as exc:
        report["error"]=f"{type(exc).__name__}: {exc}"
    finally:
        report["total_wall_s"]=round(time.perf_counter()-start,6)
        publish(root,report)
        print(json.dumps({"laboratory":"ALINA LAB-02","status":report["status"],"summary":report["summary"],"error":report.get("error")},ensure_ascii=False,indent=2))
        print("Evidence:",root/"REPORT_BUNDLE.zip")
        try:os.startfile(str(root/"REPORT.html"))
        except OSError:pass
    return 0 if report["status"]=="COMPLETE_REVIEW_REQUIRED" else 1

if __name__=="__main__":
    raise SystemExit(main())
