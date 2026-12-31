"""DR-09.17B / ALINA MODEL BENCHMARK v0.1.
Sequential local model configurations, resumable evidence and comparative reports.
Known synthetic PDF crops only. Never admits to production KB.
"""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import html
import http.client
import json
import os
from pathlib import Path
import shutil
import statistics
import subprocess
import time
from uuid import uuid4
import zipfile

from RUN_OCR_MODEL_ROUTER_PILOT import LAB, PARENT, MODELS, cases_from, request, metric, identity

SIZES_GB = dict(zip(MODELS, (6.2, 6.7, 3.3, 3.4, 5.5)))
DEFERRED = {"Docling/TableFormer": "ADAPTER_PENDING: B2/B3 environment/model verification",
            "PaddleOCR-VL": "ADAPTER_PENDING: separate runtime/model qualification",
            "UniMERNet": "ADAPTER_PENDING: formula-specific corpus"}
SCHEMA = "ALINA_MODEL_BENCHMARK_0.1"
CRITICAL = {"MIXED-arial","MATH-arial","SYMBOL-arial","LITERAL-arial"}
BASE_FILES = ("RUN_ALINA_MODEL_BENCHMARK.py", "RUN_OCR_MODEL_ROUTER_PILOT.py", "RUN_OCR_CRITICAL_REGION_PILOT.py")


def digest(b):
    return hashlib.sha256(b).hexdigest()


def sha(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def now_id():
    return datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")+"-"+uuid4().hex[:8]


def write_json(path, data):
    tmp=path.with_suffix(path.suffix+".tmp")
    tmp.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
    tmp.replace(path)


def api(path, payload=None):
    if path not in ("/api/version","/api/tags","/api/ps","/api/generate"):
        raise ValueError("Unexpected endpoint")
    conn=http.client.HTTPConnection("127.0.0.1",11434,timeout=180 if path=="/api/generate" else 15)
    try:
        conn.request("GET" if payload is None else "POST",path,
                     body=None if payload is None else json.dumps(payload).encode(),
                     headers={"Content-Type":"application/json"})
        res=conn.getresponse();raw=res.read(2*1024*1024+1)
        if res.status!=200 or len(raw)>2*1024*1024:
            raise ValueError(f"Ollama HTTP {res.status} or oversized response")
        data=json.loads(raw)
        if not isinstance(data,dict) or data.get("error"):raise ValueError("Invalid Ollama response")
        return data
    finally:
        conn.close()


def tags():
    return {m["name"]:m for m in api("/api/tags")["models"]}


def active():
    models=api("/api/ps")["models"]
    if not isinstance(models,list):raise ValueError("Invalid /api/ps")
    return models


def snapshot(model):
    m=[x for x in active() if x.get("name",x.get("model"))==model]
    return {k:m[0].get(k) for k in ("name","digest","size","size_vram","context_length")} if len(m)==1 else None


def wait_idle(model=None):
    # Never unload unrelated models. A foreign resident model blocks the next test.
    for _ in range(30):
        resident=active()
        if not resident:return True
        if model is None or any(x.get("name",x.get("model"))!=model for x in resident):return False
        time.sleep(1)
    return False


def unload(model):
    # Official Ollama empty generate + keep_alive=0.
    resident=active()
    if any(x.get("name",x.get("model"))!=model for x in resident):
        return False
    if resident:
        api("/api/generate",{"model":model,"keep_alive":0,"stream":False})
    return wait_idle(model)


def acquire(model,log):
    exe=shutil.which("ollama")
    if not exe:raise ValueError("Ollama CLI missing")
    env=os.environ.copy();env["OLLAMA_HOST"]="127.0.0.1:11434"
    with log.open("wb") as out:
        subprocess.run([exe,"pull",model],env=env,stdout=out,stderr=subprocess.STDOUT,check=True,timeout=2700)


def make_session(cases,models):
    directory=Path(__file__).resolve().parent
    return {"schema":SCHEMA,"scope":"SYNTHETIC_KNOWN_CROPS_NOT_HOLDOUT","parent_sha256":PARENT,
            "scripts":{name:sha(directory/name) for name in BASE_FILES},
            "models":models,"manifest_pins":{m:MODELS[m] for m in models},
            "cases":[{"id":c["id"],"kind":c["kind"],"name":c["name"],"image_sha256":digest(c["png"]),
                      "reference_sha256":digest(c["reference"].encode())} for c in cases]}


def aggregate(model,result):
    rows=result.get("rows",[])
    lines=[r for r in rows if r["kind"]=="line" and r["status"]=="MEASURED"]
    pages=[r for r in rows if r["kind"]=="page_region" and r["status"]=="MEASURED"]
    valid=lines+pages
    critical=[r for r in lines if r["id"] in CRITICAL]
    def add(key):
        v=[r.get("runtime",{}).get(key) for r in valid]
        return sum(v) if v and all(type(x) is int and x>=0 for x in v) else None
    vrams=[r.get("resident",{}).get("size_vram") for r in valid if isinstance(r.get("resident"),dict)]
    vrams=[x for x in vrams if type(x) is int and x>=0]
    return {"model":model,"status":result["status"],"source":"LIVE_VLM",
            "line_exact":sum(r["raw_exact"] for r in lines),"line_measured":len(lines),"line_expected":8,
            "line_cer":statistics.mean(r["cer"] for r in lines) if lines else None,
            "critical_exact":sum(r["raw_exact"] for r in critical),"critical_measured":len(critical),
            "page_exact":pages[0]["raw_exact"] if pages else None,"page_cer":pages[0]["cer"] if pages else None,
            "page_order_exact":pages[0]["line_order_exact"] if pages else None,
            "wall_s":round(sum(r["wall_s"] for r in valid),6) if valid else None,
            "first_line_wall_s":lines[0]["wall_s"] if lines else None,
            "later_line_median_s":statistics.median(r["wall_s"] for r in lines[1:]) if len(lines)>1 else None,
            "load_duration_ns":add("load_duration"),
            "prompt_tokens":add("prompt_eval_count"),"output_tokens":add("eval_count"),
            "observed_vram_bytes":max(vrams) if vrams else None,
            "model_digest":result.get("digest"),"reason":result.get("reason"),
            "attempt":result.get("attempt")}


def historical(cases):
    out=[]
    lines=[c for c in cases if c["kind"]=="line"]
    for k,name in (("tesseract","Tesseract TSV words"),("small","PP-OCRv6 Small")):
        m=[metric(c["reference"],c[k]) for c in lines]
        out.append({"model":name,"status":"HISTORICAL_BASELINE","source":"DR-09.13B",
                    "line_exact":sum(r["raw_exact"] for r in m),"line_measured":len(m),"line_expected":8,
                    "line_cer":statistics.mean(r["cer"] for r in m),
                    "critical_exact":sum(x["raw_exact"] for c,x in zip(lines,m) if c["id"] in CRITICAL),
                    "critical_measured":sum(c["id"] in CRITICAL for c in lines),"page_exact":None,"page_cer":None,
                    "page_order_exact":None,"wall_s":None,"prompt_tokens":None,"output_tokens":None,
                    "observed_vram_bytes":None,"reason":"Historical same source regions; Tesseract page TSV, not new line OCR."})
    return out


def seal(folder):
    files=sorted(p for p in folder.iterdir() if p.is_file() and p.name!="SHA256SUMS.txt")
    (folder/"SHA256SUMS.txt").write_text("".join(f"{sha(p)}  {p.name}\n" for p in files),encoding="utf-8")


def resume_result(folder,model,cases):
    # Only complete, locally hash-consistent attempts can be reused.
    for attempt in sorted(folder.glob("attempt-*"),reverse=True):
        try:
            manifest=[s.split("  ",1) for s in (attempt/"SHA256SUMS.txt").read_text(encoding="utf-8").splitlines()]
            names=[n for _,n in manifest]
            if len(set(names))!=len(names) or set(names)!={p.name for p in attempt.iterdir() if p.is_file() and p.name!="SHA256SUMS.txt"}:continue
            if any(sha(attempt/n)!=h for h,n in manifest):continue
            r=json.loads((attempt/"RESULT.json").read_text(encoding="utf-8"))
            if r["status"]!="MEASURED" or r["model"]!=model or r.get("unloaded") is not True:continue
            if len(r["rows"])!=len(cases) or not r["digest"].startswith(MODELS[model]):continue
            for i,(row,c) in enumerate(zip(r["rows"],cases),1):
                raw=json.loads((attempt/f"response-{i:02}.json").read_text(encoding="utf-8"))
                if row["id"]!=c["id"] or row["input_sha256"]!=digest(c["png"]) or row["reference"]!=c["reference"]:raise ValueError("Resume case mismatch")
                if row["actual"]!=raw["response"] or raw["done"] is not True or raw.get("done_reason") not in (None,"stop"):raise ValueError("Resume raw output mismatch")
                if not all(row[k]==v for k,v in metric(c["reference"],row["actual"]).items()):raise ValueError("Resume metric mismatch")
            return r
        except (OSError,ValueError,KeyError,AssertionError,TypeError):
            continue
    return None


def attempt_model(model,folder,cases,allow_pull,remaining_gb):
    a=folder/("attempt-"+now_id());a.mkdir(parents=True,exist_ok=False)
    r={"model":model,"status":"BLOCKED","rows":[],"attempt":str(a.relative_to(folder.parent)),"unloaded":None}
    started=False;used=0.0;safe=True
    try:
        if not wait_idle():raise ValueError("Ollama has a resident model; close other sessions before test")
        local=tags()
        if model not in local:
            if not allow_pull:
                r["status"]="NOT_INSTALLED";raise ValueError("Enable --pull-missing to download")
            estimate=SIZES_GB[model]
            if estimate>remaining_gb+1e-8:raise ValueError("Estimated remaining download budget exceeded")
            store=Path(os.environ.get("OLLAMA_MODELS") or (Path.home()/".ollama"/"models")).expanduser()
            while not store.exists() and store.parent!=store:store=store.parent
            if shutil.disk_usage(store).free < (estimate+5)*1e9:raise ValueError("Insufficient disk space (estimated store + reserve)")
            used=estimate  # budget counts attempted downloads, including failed ones
            print(f"Downloading {model} (estimated {estimate} GB)",flush=True)
            acquire(model,a/"PULL.log")
            local=tags()
        before=identity(local,model);r["digest"]=before["digest"];r["model_before"]=before
        if not wait_idle():raise ValueError("Ollama not idle after preflight")
        started=True
        for i,c in enumerate(cases,1):
            req=request(model,c);req["keep_alive"]="5m"
            row={"id":c["id"],"kind":c["kind"],"input_sha256":digest(c["png"]),"reference":c["reference"],
                 "bbox":c["bbox"],"prompt":req["prompt"],"options":req["options"],"status":"FAILED"}
            t=time.perf_counter()
            try:
                raw=api("/api/generate",req);row["wall_s"]=round(time.perf_counter()-t,6)
                write_json(a/f"response-{i:02}.json",raw)
                if raw.get("done") is not True or raw.get("done_reason") not in (None,"stop") or not isinstance(raw.get("response"),str):
                    raise ValueError("Incomplete generation")
                actual=raw["response"];row.update(status="MEASURED",actual=actual,**metric(c["reference"],actual))
                row["runtime"]={k:raw.get(k) for k in ("total_duration","load_duration","prompt_eval_count","eval_count","eval_duration")}
                try:row["resident"]=snapshot(model)
                except Exception as exc:row["resident_error"]=str(exc)
            except Exception as exc:
                row["error"]=f"{type(exc).__name__}: {exc}";row.setdefault("wall_s",round(time.perf_counter()-t,6))
            r["rows"].append(row);write_json(a/"RESULT.json",r)
            print(model,c["id"],row["status"],row.get("raw_exact"),flush=True)
            if row["status"]!="MEASURED":break
        after=identity(tags(),model);r["model_after"]=after
        if after["digest"]!=before["digest"]:raise ValueError("Model changed during run")
        r["status"]="MEASURED" if len(r["rows"])==len(cases) and all(x["status"]=="MEASURED" for x in r["rows"]) else "INCOMPLETE"
    except Exception as exc:
        r["reason"]=f"{type(exc).__name__}: {exc}"
    finally:
        if started:
            try:r["unloaded"]=unload(model)
            except Exception as exc:r["unloaded"]=False;r["unload_error"]=str(exc)
            if not r["unloaded"]:
                safe=False;r["status"]="INCOMPLETE";r["reason"]="Unload/idle check failed; following inference paused"
        else:
            try:safe=not active()
            except Exception:safe=False
        r["estimated_download_gb"]=used
        write_json(a/"RESULT.json",r);seal(a)
    return r,used,safe


def publish(root,session,results,cases,error=None):
    rows=[aggregate(m,results.get(m,{"status":"NOT_RUN"})) for m in session["models"]]
    rows+=historical(cases)
    rows += [{"model":m,"status":"ADAPTER_PENDING","source":"PLANNED","reason":reason} for m,reason in DEFERRED.items()]
    complete=all(results.get(m,{}).get("status")=="MEASURED" for m in session["models"]) and not error
    r={"stage":"DR-09.17B","schema":SCHEMA,"status":"COMPLETE_REVIEW_REQUIRED" if complete else "INCOMPLETE",
       "scope":session["scope"],"production_kb":"BLOCKED","qualification":"NOT_PERFORMED",
       "session":session,"error":error,"summary":rows,"results":results,
       "diagnostic_candidates":[x["model"] for x in rows if x["status"]=="MEASURED" and x["line_exact"]==8 and x["page_exact"] is True]}
    write_json(root/"REPORT.json",r)
    fields=["model","status","source","line_exact","line_measured","line_expected","line_cer","critical_exact","critical_measured","page_exact","page_cer",
            "page_order_exact","wall_s","first_line_wall_s","later_line_median_s","load_duration_ns","prompt_tokens","output_tokens","observed_vram_bytes","model_digest","reason","attempt"]
    with (root/"COMPARISON.csv").open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction="ignore",delimiter=";");w.writeheader();w.writerows(rows)
    def val(x):
        if x is None:return "—"
        if isinstance(x,float):return f"{x:.5f}"
        return str(x)
    keys=["model","status","line_exact","line_measured","line_cer","critical_exact","critical_measured","page_exact","page_cer","wall_s","prompt_tokens","output_tokens","observed_vram_bytes"]
    head=["Model","Status","Exact lines","Measured lines","Line CER","Critical exact","Critical measured","Page exact","Page CER","Seconds","Input tokens","Output tokens","Observed VRAM bytes"]
    md=["# ALINA MODEL BENCHMARK",f"Status: {r['status']} — known synthetic cases, no qualification.", "",
        "| "+" | ".join(head)+" |","|"+"|".join(["---"]*len(head))+"|"]
    md += ["| "+" | ".join(val(x.get(k)).replace("|","\\|").replace("\n"," ") for k in keys)+" |" for x in rows]
    md += ["","Historical OCR baseline is not a new inference run. VRAM is sampled resident size, not peak. Wall time includes loading. Missing values are not zero. No automatic release."]
    (root/"REPORT.md").write_text("\n".join(md)+"\n",encoding="utf-8")
    esc=lambda x:html.escape(val(x))
    table="<table><thead><tr>"+"".join("<th>"+esc(x)+"</th>" for x in head)+"</tr></thead><tbody>"
    table+="".join("<tr>"+"".join("<td>"+esc(x.get(k))+"</td>" for k in keys)+"</tr>" for x in rows)+"</tbody></table>"
    details=[]
    for m in session["models"]:
        rr=results.get(m,{})
        details.append("<h2>"+esc(m)+"</h2><p>"+esc(rr.get("status"))+" — "+esc(rr.get("reason"))+"</p>")
        for row in rr.get("rows",[]):
            details.append("<details><summary>"+esc(row["id"])+" | "+esc(row["status"])+" | exact: "+esc(row.get("raw_exact"))+"</summary><p>Reference</p><pre>"+esc(row["reference"])+"</pre><p>Output</p><pre>"+esc(row.get("actual",row.get("error")))+"</pre></details>")
    page="<!doctype html><html lang='en'><meta charset='utf-8'><title>ALINA Model Benchmark</title><style>body{font:15px system-ui;margin:2rem;color:#17233a;background:#f8fafc}table{border-collapse:collapse;background:white;width:100%}td,th{border:1px solid #d6deea;padding:8px;text-align:left}th{background:#e2e8f0}tr:nth-child(even){background:#f1f5f9}pre{white-space:pre-wrap;background:white;padding:10px}details{margin:.5rem 0}main{overflow-x:auto}</style><main><h1>ALINA Model Benchmark</h1><p>"+esc(r["status"])+" — known synthetic cases; production blocked.</p>"+table+"<p>Historical baselines not rerun. Observed VRAM is sampled, not peak. Different model prompts/tokenizers; times include model loading. No qualification.</p>"+"".join(details)+"</main></html>"
    (root/"REPORT.html").write_text(page,encoding="utf-8")
    return r


def bundle(root):
    files=sorted(p for p in root.rglob("*") if p.is_file() and p.relative_to(root).as_posix() not in ("REPORT_BUNDLE.zip","REPORT_BUNDLE.tmp","SHA256SUMS.txt"))
    sums=root/"SHA256SUMS.txt"
    sums.write_text("".join(f"{sha(p)}  {p.relative_to(root).as_posix()}\n" for p in files),encoding="utf-8")
    tmp=root/"REPORT_BUNDLE.tmp"
    with zipfile.ZipFile(tmp,"w",zipfile.ZIP_DEFLATED) as z:
        for p in files+[sums]:z.write(p,p.relative_to(root).as_posix())
    tmp.replace(root/"REPORT_BUNDLE.zip")


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mixed-run",required=True)
    parser.add_argument("--models",nargs="+",choices=list(MODELS),default=list(MODELS))
    parser.add_argument("--pull-missing",action="store_true")
    parser.add_argument("--download-budget-gb",type=float,default=0)
    parser.add_argument("--resume",help="Existing benchmark run directory")
    args=parser.parse_args()
    if len(set(args.models))!=len(args.models) or not 0<=args.download_budget_gb<=100:parser.error("Invalid model list or budget")
    if args.pull_missing and args.download_budget_gb<=0:parser.error("Explicit positive estimated download budget required")
    parent=Path(args.mixed_run).resolve()
    if parent.parent!=(LAB/"evidence").resolve():parser.error("Parent must be OCR lab evidence directory")
    cases=cases_from(parent/"REPORT_BUNDLE.zip");session=make_session(cases,args.models)
    if args.resume:
        root=Path(args.resume).resolve()
        if root.parent!=(LAB/"evidence").resolve() or json.loads((root/"SESSION.json").read_text(encoding="utf-8"))!=session:
            parser.error("Resume session/corpus/scripts differ; start new run")
        if any(sha(root/"inputs"/c["name"])!=digest(c["png"]) for c in cases):parser.error("Resume inputs changed")
    else:
        root=LAB/"evidence"/("benchmark-"+now_id());root.mkdir(parents=True,exist_ok=False)
        (root/"inputs").mkdir()
        for c in cases:(root/"inputs"/c["name"]).write_bytes(c["png"])
        write_json(root/"SESSION.json",session)
    print("Benchmark evidence:",root,flush=True)
    results={};error=None;remaining=args.download_budget_gb
    try:
        write_json(root/("ENV-"+now_id()+".json"),{"ollama_version":api("/api/version"),"installed":tags(),"resident":active()})
        for i,m in enumerate(args.models,1):
            folder=root/f"model-{i:02}";folder.mkdir(exist_ok=True)
            old=resume_result(folder,m,cases) if args.resume else None
            if old:
                print("REUSE",m,flush=True);results[m]=old
            else:
                r,used,safe=attempt_model(m,folder,cases,args.pull_missing,remaining);remaining-=used;results[m]=r
                if not safe:
                    error="Ollama idle check failed; remaining models not started";break
            publish(root,session,results,cases);bundle(root)
    except KeyboardInterrupt:
        error="Interrupted by operator; completed attempts preserved"
    except Exception as exc:
        error=f"{type(exc).__name__}: {exc}"
    finally:
        report=publish(root,session,results,cases,error);bundle(root)
        print(report["status"],"Evidence:",root,flush=True)
        if os.name=="nt":
            try:os.startfile(str(root/"REPORT.html"))
            except OSError:pass
    return 0 if report["status"]=="COMPLETE_REVIEW_REQUIRED" else 1


if __name__=="__main__":
    raise SystemExit(main())
