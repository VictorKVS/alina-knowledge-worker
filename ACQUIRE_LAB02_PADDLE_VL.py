"""ALINA LAB-02 / DR-09.18C: acquire pinned official PaddleOCR-VL assets only.
No inference, no remote model code, no document upload, no package install.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import importlib.metadata as md
import json
import os
from pathlib import Path
import re
import shutil
import sys
from uuid import uuid4
import zipfile

LAB=Path(r"F:\ALINA-LAB02-PADDLE-VL")
ID="PaddlePaddle/PaddleOCR-VL-1.5"
REV="c58f4eb0888f3eef2be7a5e9b093476b27f4af51"
PLAN_ZIP="4b5b5759057151f49c9765a36ef2508c8406977e4ccdb0a7de3cfe526ccd8135"
INSTALL_ZIP="98f56ae04bc6fe6f142311ce3b09243108ff00fcf14c502d96f61652f281d5f3"
MODEL_PLAN="036bec97e07498f4357df78a24960ec0b3cf4b75a21848f674290dd77182175b"
TOTAL=1930288786
NAMES={"LICENSE","added_tokens.json","chat_template.jinja","config.json","generation_config.json",
       "model.safetensors","preprocessor_config.json","processor_config.json","special_tokens_map.json",
       "tokenizer.json","tokenizer.model","tokenizer_config.json"}

def sha(p):
    with p.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def norm(n):return re.sub(r"[-_.]+","-",n).lower()

def find_evidence(pin,pattern):
    found=[p for p in (LAB/"evidence").glob(pattern) if sha(p)==pin]
    if not found:raise ValueError("Pinned evidence archive missing: "+pin)
    return sorted(found)[0]

def read_evidence(p,pin):
    if sha(p)!=pin:raise ValueError("Archive hash mismatch")
    with zipfile.ZipFile(p) as z:
        if z.testzip() is not None:raise ValueError("Archive CRC mismatch")
        pairs=[s.split("  ",1) for s in z.read("SHA256SUMS.txt").decode().splitlines()]
        names=[n for _,n in pairs]
        if len(set(names))!=len(names) or set(names)!=set(z.namelist())-{"SHA256SUMS.txt"}:raise ValueError("Manifest coverage")
        if any(hashlib.sha256(z.read(n)).hexdigest()!=h for h,n in pairs):raise ValueError("Manifest hash")
        return {n:z.read(n) for n in names}

def load_plans(plan_zip,install_zip):
    p=read_evidence(plan_zip,PLAN_ZIP);i=read_evidence(install_zip,INSTALL_ZIP)
    if hashlib.sha256(p["MODEL_PLAN.json"]).hexdigest()!=MODEL_PLAN:raise ValueError("Model plan hash")
    if json.loads(i["REPORT.json"]).get("status")!="IMPORT_PASS_MODEL_NOT_RUN":raise ValueError("Install gate")
    if i["requirements.lock.txt"]!=p["requirements.lock.txt"]:raise ValueError("Install lock mismatch")
    plan=json.loads(p["MODEL_PLAN.json"]);rows=plan["files"]
    if plan["id"]!=ID or plan["revision"]!=REV or plan["license"]!="apache-2.0" or len(rows)!=12 or {r["name"] for r in rows}!=NAMES:
        raise ValueError("Model identity/allowlist mismatch")
    for r in rows:
        n=r["name"];h=r.get("sha256");g=r.get("git_blob_sha1")
        if r["url"]!=f"https://huggingface.co/{ID}/resolve/{REV}/{n}" or type(r["bytes"]) is not int or r["bytes"]<=0:
            raise ValueError("Model asset metadata")
        if h:
            if not re.fullmatch(r"[a-f0-9]{64}",h):raise ValueError("Invalid asset SHA")
        elif not isinstance(g,str) or not re.fullmatch(r"[a-f0-9]{40}",g):raise ValueError("Missing Git blob identity")
    if sum(r["bytes"] for r in rows)!=TOTAL or not next(r for r in rows if r["name"]=="model.safetensors").get("sha256"):
        raise ValueError("Weight/total mismatch")
    return rows,json.loads(p["WHEEL_PLAN.json"])

def verify_asset(p,r):
    if p.is_symlink() or not p.is_file() or p.stat().st_size!=r["bytes"]:raise ValueError("Asset type/size mismatch: "+r["name"])
    sha256=hashlib.sha256();git=hashlib.sha1(b"blob "+str(r["bytes"]).encode()+b"\x00")
    with p.open("rb") as f:
        for chunk in iter(lambda:f.read(1024*1024),b""):
            sha256.update(chunk);git.update(chunk)
    h=sha256.hexdigest()
    if r.get("sha256"):
        if h!=r["sha256"]:raise ValueError("SHA256 mismatch: "+r["name"])
    elif git.hexdigest()!=r["git_blob_sha1"]:raise ValueError("Git blob mismatch: "+r["name"])
    return {"name":r["name"],"bytes":r["bytes"],"sha256":h,"source_sha256":r.get("sha256"),
            "source_git_blob_sha1":r.get("git_blob_sha1")}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--acquire",action="store_true",required=True)
    parser.parse_args()
    if os.name!="nt" or Path(sys.prefix).resolve()!=(LAB/".venv").resolve() or sys.version_info[:2]!=(3,12) or sys.maxsize<2**32:
        print("BLOCKED: use dedicated 64-bit Windows Python 3.12 venv");return 1
    root=LAB/"evidence"/("model-"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")+"-"+uuid4().hex[:8])
    root.mkdir(parents=True,exist_ok=False)
    dest=LAB/"models"/REV
    report={"laboratory":"ALINA LAB-02","stage":"DR-09.18C","scope":"MODEL_ACQUISITION_ONLY","status":"BLOCKED",
            "model_id":ID,"revision":REV,"model_dir":str(dest),"plan_zip":PLAN_ZIP,"install_zip":INSTALL_ZIP,
            "script_sha256":sha(Path(__file__)),"verified":[],"inference":"NOT_RUN","production_kb":"BLOCKED","qualification":"NOT_PERFORMED"}
    try:
        rows,wheels=load_plans(find_evidence(PLAN_ZIP,"recover-*/REPORT_BUNDLE.zip"),find_evidence(INSTALL_ZIP,"*/REPORT_BUNDLE.zip"))
        actual={norm(x.metadata["Name"]):x.version for x in md.distributions()}
        expected={r["name"]:r["version"] for r in wheels}
        if any(actual.get(n)!=v for n,v in expected.items()) or set(actual)-set(expected)-{"pip"}:raise ValueError("Runtime inventory changed")
        if shutil.disk_usage(LAB).free<5*1024**3:raise ValueError("Less than 5 GiB free")
        dest.mkdir(parents=True,exist_ok=True)
        if dest.is_symlink() or any(p.name not in NAMES|{".cache"} for p in dest.iterdir()):raise ValueError("Unexpected model directory content")
        # Process-local only. HF handles official signed CDN transfers; validate file bytes after download.
        os.environ.update(HF_HOME=str(LAB/"hf-cache"),HF_HUB_CACHE=str(LAB/"hf-cache"/"hub"),
                          HF_ENDPOINT="https://huggingface.co",HF_HUB_DISABLE_IMPLICIT_TOKEN="1",
                          HF_HUB_DISABLE_TELEMETRY="1",HF_HUB_DISABLE_UPDATE_CHECK="1",
                          HF_HUB_DISABLE_XET="1",HF_HUB_DOWNLOAD_TIMEOUT="120",HF_HUB_ETAG_TIMEOUT="60",
                          HF_HUB_OFFLINE="0",DO_NOT_TRACK="1")
        from huggingface_hub import hf_hub_download
        for r in sorted(rows,key=lambda x:(x["name"]=="model.safetensors",x["name"])):
            p=dest/r["name"]
            if p.exists() or p.is_symlink():
                item=verify_asset(p,r);item["action"]="REUSED_VERIFIED"
            else:
                got=Path(hf_hub_download(repo_id=ID,filename=r["name"],revision=REV,local_dir=dest,
                                        token=False,endpoint="https://huggingface.co",etag_timeout=60))
                if got.resolve()!=p.resolve():raise ValueError("Unexpected download destination")
                item=verify_asset(p,r);item["action"]="DOWNLOADED_VERIFIED"
            report["verified"].append(item)
            print(f"{len(report['verified'])}/12 {r['name']} {item['action']}",flush=True)
        if {p.name for p in dest.iterdir()}-NAMES-{".cache"}:raise ValueError("Unexpected model files")
        report["status"]="MODEL_VERIFIED_INFERENCE_NOT_RUN"
        report["verified_bytes"]=sum(x["bytes"] for x in report["verified"])
    except Exception as exc:
        # Do not log signed CDN URLs or other credentials from network exceptions.
        report["error_type"]=type(exc).__name__
        report["error"]=str(exc)[:500] if isinstance(exc,ValueError) and "http" not in str(exc).lower() else "See console/Hub status; URL redacted"
    finally:
        (root/"REPORT.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
        files=sorted(p for p in root.iterdir() if p.is_file())
        sums=root/"SHA256SUMS.txt";sums.write_text("".join(f"{sha(p)}  {p.name}\n" for p in files),encoding="utf-8")
        with zipfile.ZipFile(root/"REPORT_BUNDLE.zip","w",zipfile.ZIP_DEFLATED) as z:
            for p in files+[sums]:z.write(p,p.name)
        print(json.dumps({k:report.get(k) for k in ("laboratory","stage","status","verified_bytes","error_type","error")},indent=2))
        print("Evidence:",root/"REPORT_BUNDLE.zip")
        try:os.startfile(str(root))
        except OSError:pass
    return 0 if report["status"]=="MODEL_VERIFIED_INFERENCE_NOT_RUN" else 1

if __name__=="__main__":
    raise SystemExit(main())
