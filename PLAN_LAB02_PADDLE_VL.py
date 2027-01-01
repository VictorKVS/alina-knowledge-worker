"""ALINA LAB-02 / DR-09.18B1: resolve isolated PaddleOCR-VL wheels and pinned model metadata.
No package install, no model weights, no inference, no remote model code.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request
from uuid import uuid4
import zipfile

LAB = Path(r"F:\ALINA-LAB02-PADDLE-VL")
VERSION = "5.25.0"
TORCH_VERSION = "2.16.0"
MODEL_ID = "PaddlePaddle/PaddleOCR-VL-1.5"
REVISION = "c58f4eb0888f3eef2be7a5e9b093476b27f4af51"
PYPI = "https://pypi.org/simple"
TARGET = ["transformers[torch,vision]==" + VERSION, "torch==" + TORCH_VERSION, "sentencepiece"]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def normalize(name):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*",name):
        raise ValueError("Invalid distribution name")
    return re.sub(r"[-_.]+","-",name).lower()


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None


def metadata(name,version):
    normalize(name)
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.+!_-]*",version):
        raise ValueError("Invalid version")
    url=f"https://pypi.org/pypi/{urllib.parse.quote(name,safe='')}/{urllib.parse.quote(version,safe='')}/json"
    opener=urllib.request.build_opener(NoRedirect())
    with opener.open(url,timeout=30) as f:
        raw=f.read(16*1024*1024+1)
    if len(raw)>16*1024*1024:
        raise ValueError("Metadata exceeds limit")
    return json.loads(raw)


def validate_plan(plan,fetch=metadata):
    if not isinstance(plan.get("install"),list) or not plan["install"]:
        raise ValueError("No packages in resolver plan")
    manifest=[]
    seen=set()
    for entry in plan["install"]:
        md=entry["metadata"];name=normalize(md["name"]);version=md["version"]
        if name in seen:raise ValueError("Duplicate distribution")
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.+!_-]*",version):raise ValueError("Invalid version")
        seen.add(name)
        dl=entry["download_info"];url=dl["url"];parts=urllib.parse.urlsplit(url)
        if parts.scheme!="https" or parts.netloc!="files.pythonhosted.org" or parts.query or parts.fragment:
            raise ValueError("Unapproved wheel URL: "+url)
        fname=urllib.parse.unquote(parts.path.rsplit("/",1)[-1])
        if not re.fullmatch(r"[A-Za-z0-9_.+!-]+\.whl",fname):raise ValueError("Not a valid wheel filename")
        digest=dl["archive_info"]["hashes"].get("sha256")
        if not isinstance(digest,str) or not re.fullmatch(r"[0-9a-f]{64}",digest):
            raise ValueError("Missing SHA256")
        if entry.get("is_yanked") or entry.get("is_direct"):raise ValueError("Yanked/direct distribution")
        release=fetch(name,version)
        if normalize(release["info"]["name"])!=name or release["info"]["version"]!=version:
            raise ValueError("PyPI release identity mismatch")
        items=[x for x in release["urls"] if x["filename"]==fname]
        if len(items)!=1:raise ValueError("PyPI wheel not uniquely identified")
        w=items[0]
        if w["digests"]["sha256"]!=digest or w["url"]!=url or w["yanked"] or w["packagetype"]!="bdist_wheel":
            raise ValueError("PyPI hash/source mismatch")
        size=w["size"]
        if not isinstance(size,int) or size<=0:raise ValueError("Invalid wheel size")
        manifest.append({"name":name,"version":version,"filename":fname,"sha256":digest,"bytes":size,"url":url})
    versions={x["name"]:x["version"] for x in manifest}
    if versions.get("transformers")!=VERSION or versions.get("torch")!=TORCH_VERSION or "torchvision" not in versions or "sentencepiece" not in versions:
        raise ValueError("Missing requested pins or vision/tokenizer dependencies")
    return sorted(manifest,key=lambda x:x["name"])


def model_plan(fetch=None):
    url=f"https://huggingface.co/api/models/{MODEL_ID}/revision/{REVISION}?blobs=true"
    if fetch is None:
        opener=urllib.request.build_opener(NoRedirect())
        with opener.open(url,timeout=40) as f:
            raw=f.read(4*1024*1024+1)
        if len(raw)>4*1024*1024:raise ValueError("HF metadata too large")
        m=json.loads(raw)
    else:
        m=fetch(url)
    if m.get("id")!=MODEL_ID or m.get("sha")!=REVISION or m.get("private") is not False or m.get("gated") is not False:
        raise ValueError("HF model identity/access mismatch")
    allow={"LICENSE","config.json","generation_config.json","preprocessor_config.json",
           "processor_config.json","tokenizer.json","tokenizer_config.json","tokenizer.model",
           "special_tokens_map.json","added_tokens.json","chat_template.jinja","model.safetensors"}
    required={"LICENSE","config.json","preprocessor_config.json","tokenizer.json","tokenizer_config.json","model.safetensors"}
    files=[];seen=set()
    for x in m["siblings"]:
        n=x["rfilename"]
        if n not in allow:continue
        if n in seen:raise ValueError("Duplicate model filename")
        seen.add(n)
        size=x.get("size")
        if type(size) is not int or size<=0:raise ValueError("Missing model file size")
        lfs=x.get("lfs") or {}
        sha256=lfs.get("sha256")
        blob=x.get("blobId") or x.get("blob_id")
        if sha256 is not None and (not isinstance(sha256,str) or not re.fullmatch(r"[0-9a-f]{64}",sha256) or lfs.get("size")!=size):
            raise ValueError("Invalid LFS metadata")
        if not sha256 and (not isinstance(blob,str) or not re.fullmatch(r"[0-9a-f]{40}",blob)):
            raise ValueError("Missing Git blob identity")
        if n=="model.safetensors" and not sha256:raise ValueError("Missing model weight SHA256")
        files.append({"name":n,"bytes":size,"sha256":sha256,"git_blob_sha1":blob,
                      "url":f"https://huggingface.co/{MODEL_ID}/resolve/{REVISION}/{n}"})
    if not required<=seen:raise ValueError("Missing required model assets")
    return {"id":MODEL_ID,"revision":REVISION,"license":(m.get("cardData") or {}).get("license"),
            "source":url,"files":sorted(files,key=lambda x:x["name"]),"bytes":sum(x["bytes"] for x in files),
            "excluded_remote_python":True}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    if os.name!="nt" or Path(sys.prefix).resolve()!=(LAB/".venv").resolve() or sys.version_info[:2]!=(3,12) or sys.maxsize<2**32:
        print("BLOCKED: use dedicated 64-bit Windows Python 3.12 venv")
        return 1
    root=LAB/"evidence"/(datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")+"-"+uuid4().hex[:8])
    root.mkdir(parents=True,exist_ok=False)
    report={"laboratory":"ALINA LAB-02","stage":"DR-09.18B1","scope":"RESOLVER_ONLY_NO_INSTALL","status":"BLOCKED","target":TARGET,"model_id":MODEL_ID,"revision":REVISION,
        "script_sha256":sha(Path(__file__)),"python":sys.version,"venv":sys.prefix,"pypi_index":PYPI,
        "production_kb":"BLOCKED","qualification":"NOT_PERFORMED","model_download":"NOT_RUN","inference":"NOT_RUN"}
    try:
        model=model_plan()
        (root/"MODEL_PLAN.json").write_text(json.dumps(model,ensure_ascii=False,indent=2),encoding="utf-8")
        report.update(model_bytes=model["bytes"],model_plan_sha256=sha(root/"MODEL_PLAN.json"),license=model["license"])
        # pip dry-run can fetch metadata and wheels; it cannot install packages.
        args=[sys.executable,"-m","pip","--isolated","--disable-pip-version-check","--no-cache-dir",
              "install","--dry-run","--ignore-installed","--only-binary=:all:","--index-url",PYPI,
              "--report",str(root/"PIP_PLAN.json"),*TARGET]
        report["command"]=args
        with (root/"PIP_RESOLVE.log").open("wb") as out:
            subprocess.run(args,stdout=out,stderr=subprocess.STDOUT,check=True,timeout=1800)
        plan=json.loads((root/"PIP_PLAN.json").read_text(encoding="utf-8"))
        manifest=validate_plan(plan)
        (root/"WHEEL_PLAN.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
        (root/"requirements.lock.txt").write_text("".join(f"{r['name']}=={r['version']} --hash=sha256:{r['sha256']}\n" for r in manifest),encoding="ascii")
        total=sum(x["bytes"] for x in manifest)
        report.update(status="PLAN_READY_REVIEW_REQUIRED",package_count=len(manifest),total_wheel_bytes=total,
            free_disk_bytes=shutil.disk_usage(LAB).free,largest_wheels=sorted(manifest,key=lambda x:-x["bytes"])[:10],
            plan_sha256=sha(root/"WHEEL_PLAN.json"),lock_sha256=sha(root/"requirements.lock.txt"))
    except Exception as exc:
        report["error"]=f"{type(exc).__name__}: {exc}"
    finally:
        (root/"REPORT.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
        files=sorted(f for f in root.iterdir() if f.is_file())
        sums=root/"SHA256SUMS.txt"
        sums.write_text("".join(f"{sha(f)}  {f.name}\n" for f in files),encoding="utf-8")
        with zipfile.ZipFile(root/"REPORT_BUNDLE.zip","w",zipfile.ZIP_DEFLATED) as z:
            for f in files+[sums]:z.write(f,f.name)
        print(json.dumps({k:report.get(k) for k in ("laboratory","stage","status","package_count","total_wheel_bytes","model_bytes","free_disk_bytes","error")},indent=2))
        print("Evidence:",root)
        try:os.startfile(str(root))
        except OSError:pass
    return 0 if report["status"]=="PLAN_READY_REVIEW_REQUIRED" else 1


if __name__=="__main__":
    raise SystemExit(main())
