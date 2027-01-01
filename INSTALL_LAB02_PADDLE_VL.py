"""ALINA LAB-02 / DR-09.18B2: acquire exact reviewed wheels, then install offline.
No model downloads, no document handling, no production changes.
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
import urllib.error
import time
from uuid import uuid4
import zipfile

LAB=Path(r"F:\ALINA-LAB02-PADDLE-VL")
PARENT="4b5b5759057151f49c9765a36ef2508c8406977e4ccdb0a7de3cfe526ccd8135"
PLAN="c5062aab91bc31ee70598f24a86d1973e123ecf826d518f71da6ccf177ecc07b"
LOCK="ab4100ba22a765a34ae21b76986782794a6130fa73da80953a3cce23471857b4"
TOTAL=198121532

def digest(data):
    return hashlib.sha256(data).hexdigest()

def sha(path):
    with path.open("rb") as f:return hashlib.file_digest(f,"sha256").hexdigest()

def norm(name):
    if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*",name):raise ValueError("Invalid name")
    return re.sub(r"[-_.]+","-",name).lower()

def load_plan(archive):
    if sha(archive)!=PARENT:raise ValueError("Parent ZIP hash mismatch")
    with zipfile.ZipFile(archive) as z:
        if z.testzip() is not None:raise ValueError("CRC mismatch")
        pairs=[s.split("  ",1) for s in z.read("SHA256SUMS.txt").decode().splitlines()]
        names=[n for _,n in pairs]
        if len(set(names))!=len(names) or set(names)!=set(z.namelist())-{"SHA256SUMS.txt"}:raise ValueError("Manifest coverage")
        if any(digest(z.read(n))!=h for h,n in pairs):raise ValueError("Manifest hash")
        raw=z.read("WHEEL_PLAN.json");lock=z.read("requirements.lock.txt")
        if digest(raw)!=PLAN or digest(lock)!=LOCK:raise ValueError("Plan/lock hash")
        rows=json.loads(raw);pip=json.loads(z.read("PIP_PLAN.json"));report=json.loads(z.read("REPORT.json"))
        if report.get("stage")!="DR-09.18B1R" or report.get("status")!="PLAN_READY_REVIEW_REQUIRED":raise ValueError("Parent status mismatch")
        if digest(z.read("MODEL_PLAN.json"))!="036bec97e07498f4357df78a24960ec0b3cf4b75a21848f674290dd77182175b":raise ValueError("Model plan mismatch")
    entries={norm(e["metadata"]["name"]):e for e in pip["install"]}
    if len(rows)!=46 or len(entries)!=46 or len({r["name"] for r in rows})!=46 or len({r["filename"] for r in rows})!=46:raise ValueError("Plan count")
    for r in rows:
        n=norm(r["name"]);v=r["version"];fn=r["filename"];h=r["sha256"];url=r["url"]
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.+!_-]*",v) or not re.fullmatch(r"[A-Za-z0-9_.+!-]+\.whl",fn) or not re.fullmatch(r"[a-f0-9]{64}",h):raise ValueError("Invalid wheel metadata")
        u=urllib.parse.urlsplit(url)
        if u.scheme!="https" or u.netloc!="files.pythonhosted.org" or u.query or u.fragment or urllib.parse.unquote(u.path.rsplit("/",1)[-1])!=fn:raise ValueError("Invalid wheel URL")
        e=entries[n]
        if e["metadata"]["version"]!=v or e["download_info"]["url"]!=url or e["download_info"]["archive_info"]["hashes"]["sha256"]!=h or e.get("is_yanked") or e.get("is_direct"):raise ValueError("Resolver mismatch")
        if not isinstance(r["bytes"],int) or r["bytes"]<=0:raise ValueError("Invalid wheel size")
    expected=[f"{r['name']}=={r['version']} --hash=sha256:{r['sha256']}" for r in rows]
    if lock.decode("ascii").splitlines()!=expected or sum(r["bytes"] for r in rows)!=TOTAL:raise ValueError("Lock or byte total mismatch")
    versions={r["name"]:r["version"] for r in rows}
    if versions.get("transformers")!="5.25.0" or versions.get("torch")!="2.16.0" or versions.get("torchvision")!="0.29.2":raise ValueError("Runtime pin mismatch")
    return rows,lock

class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,*a,**kw):return None

def acquire(row,dest):
    opener=urllib.request.build_opener(NoRedirect())
    part=dest.with_suffix(".part")
    size=0;h=hashlib.sha256()
    try:
        with opener.open(row["url"],timeout=60) as response,part.open("xb") as out:
            while True:
                chunk=response.read(1024*1024)
                if not chunk:break
                size+=len(chunk)
                if size>row["bytes"]:raise ValueError("Oversized wheel")
                h.update(chunk);out.write(chunk)
        if size!=row["bytes"] or h.hexdigest()!=row["sha256"]:raise ValueError("Wheel size/hash mismatch")
        part.rename(dest)
    finally:
        if part.exists():part.unlink()

def acquire_retry(row,dest):
    for i in range(1,5):
        try:
            acquire(row,dest);return
        except OSError as exc:
            if isinstance(exc,urllib.error.HTTPError) and exc.code not in (408,429,500,502,503,504):raise
            if i==4 or dest.exists():raise
            print(f"{row['name']} attempt {i}: {type(exc).__name__}; retry",flush=True)
            time.sleep(2**i)

def run(args,log,env=None,timeout=900):
    with log.open("wb") as out:subprocess.run(args,stdout=out,stderr=subprocess.STDOUT,check=True,timeout=timeout,env=env)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan-run",help="Optional exact recovered evidence directory")
    args=parser.parse_args()
    if os.name!="nt" or Path(sys.prefix).resolve()!=(LAB/".venv").resolve() or sys.version_info[:2]!=(3,12) or sys.maxsize<2**32:
        print("BLOCKED: use dedicated 64-bit Windows Python 3.12 venv");return 1
    if args.plan_run:
        parent=Path(args.plan_run).resolve()
    else:
        matches=[p.parent.resolve() for p in (LAB/"evidence").glob("recover-*/REPORT_BUNDLE.zip") if sha(p)==PARENT]
        if not matches:
            print("BLOCKED: exact recovered B1R evidence ZIP not found");return 1
        parent=sorted(matches)[0]
    if parent.parent!=(LAB/"evidence").resolve():
        print("BLOCKED: use ALINA LAB-02 evidence subdirectory");return 1
    root=LAB/"evidence"/(datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")+"-"+uuid4().hex[:8])
    root.mkdir(parents=True,exist_ok=False)
    report={"laboratory":"ALINA LAB-02","stage":"DR-09.18B2","scope":"WHEEL_ACQUISITION_OFFLINE_INSTALL_IMPORT_ONLY","status":"BLOCKED",
            "production_kb":"BLOCKED","qualification":"NOT_PERFORMED","model_download":"NOT_RUN","inference":"NOT_RUN",
            "parent_sha256":PARENT,"script_sha256":sha(Path(__file__)),"verified":[]}
    try:
        rows,lock=load_plan(parent/"REPORT_BUNDLE.zip")
        if shutil.disk_usage(LAB).free<5*1024**3:raise ValueError("Less than 5 GiB free; review storage")
        base=[sys.executable,"-I","-m","pip","--isolated","--disable-pip-version-check"]
        inventory=subprocess.check_output(base+["list","--format=json"],timeout=60)
        (root/"BEFORE.json").write_bytes(inventory)
        if any(norm(x["name"]) not in {"pip","setuptools"} for x in json.loads(inventory)):
            raise ValueError("Venv not fresh; inspect before retry")
        wheels=root/"wheelhouse";wheels.mkdir()
        (root/"requirements.lock.txt").write_bytes(lock)
        for i,row in enumerate(rows,1):
            dest=wheels/row["filename"]
            acquire_retry(row,dest)
            report["verified"].append({"name":row["name"],"version":row["version"],"filename":row["filename"],"sha256":sha(dest),"bytes":dest.stat().st_size})
            print(f"{i}/{len(rows)} {row['name']} VERIFIED",flush=True)
        if len(report["verified"])!=46 or any(sha(wheels/r["filename"])!=r["sha256"] for r in rows):
            raise ValueError("Wheelhouse not verified")
        # No resolver network or new dependencies. All wheels explicitly in the lock.
        report["status"]="WHEELS_VERIFIED_INSTALL_PENDING"
        run(base+["install","--no-index","--find-links",str(wheels),"--only-binary=:all:","--require-hashes","--no-deps",
                  "--report",str(root/"PIP_INSTALL.json"),"-r",str(root/"requirements.lock.txt")],root/"INSTALL.log")
        run(base+["check"],root/"PIP_CHECK.log")
        actual=json.loads(subprocess.check_output(base+["list","--format=json"],timeout=60))
        (root/"AFTER.json").write_text(json.dumps(actual,indent=2),encoding="utf-8")
        expected={r["name"]:r["version"] for r in rows};installed={norm(x["name"]):x["version"] for x in actual}
        if any(installed.get(n)!=v for n,v in expected.items()) or set(installed)-set(expected)-{"pip","setuptools"}:raise ValueError("Installed versions mismatch")
        env=os.environ.copy();env.update(HF_HUB_OFFLINE="1",TRANSFORMERS_OFFLINE="1",HF_HUB_DISABLE_TELEMETRY="1",DO_NOT_TRACK="1")
        smoke=("import json,importlib.metadata as m,torch;"
               "from transformers import AutoModelForImageTextToText, AutoProcessor, PaddleOCRVLForConditionalGeneration;"
               "import torchvision, sentencepiece;"
               "x=torch.tensor([1,2],device='cpu');assert int(x.sum())==3;"
               "print(json.dumps({'transformers':m.version('transformers'),'torch':torch.__version__,'torchvision':m.version('torchvision'),'native_paddleocr_vl_import':'PASS',"
               "'torch_cuda_build':torch.version.cuda,'device':str(x.device),'cpu_tensor_test':'PASS'}))")
        run([sys.executable,"-I","-B","-c",smoke],root/"IMPORT.log",env=env,timeout=180)
        report["status"]="IMPORT_PASS_MODEL_NOT_RUN"
    except Exception as exc:
        report["error"]=f"{type(exc).__name__}: {exc}"
    finally:
        (root/"REPORT.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
        files=sorted(f for f in root.iterdir() if f.is_file())
        sums=root/"SHA256SUMS.txt"
        sums.write_text("".join(f"{sha(f)}  {f.name}\n" for f in files),encoding="utf-8")
        with zipfile.ZipFile(root/"REPORT_BUNDLE.zip","w",zipfile.ZIP_DEFLATED) as z:
            for f in files+[sums]:z.write(f,f.name)
        print(json.dumps({"laboratory":"ALINA LAB-02","stage":"DR-09.18B2","status":report["status"],"verified":len(report["verified"]),"error":report.get("error")},indent=2))
        print("Evidence:",root/"REPORT_BUNDLE.zip")
        try:os.startfile(str(root))
        except OSError:pass
    return 0 if report["status"]=="IMPORT_PASS_MODEL_NOT_RUN" else 1

if __name__=="__main__":
    raise SystemExit(main())
