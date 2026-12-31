"""DR-09.15B2: acquire exact approved wheels, verify, then install offline in lab.
No model download, no document handling, no production environment changes.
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

LAB=Path(r"F:\ALINA-DOCLING-LAB")
PARENT="f4ce507f459b4d6ce1504b711651602d7d8dab48be62a7f5ab768ca3c41fe677"
PLAN="c860cfe0790a5a5d78e2dad7204a480aa3b23ca28f69c144004d30aad7f29c4b"
LOCK="82de7565e235cce7d54a25402a533562b9f25abb3f549ef1e43fa5e1d7f924c7"
TOTAL=359194788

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
        rows=json.loads(raw);pip=json.loads(z.read("PIP_PLAN.json"))
    entries={norm(e["metadata"]["name"]):e for e in pip["install"]}
    if len(rows)!=110 or len(entries)!=110 or len({r["name"] for r in rows})!=110 or len({r["filename"] for r in rows})!=110:raise ValueError("Plan count")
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

def run(args,log,env=None,timeout=900):
    with log.open("wb") as out:subprocess.run(args,stdout=out,stderr=subprocess.STDOUT,check=True,timeout=timeout,env=env)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan-run",required=True)
    args=parser.parse_args()
    if os.name!="nt" or Path(sys.prefix).resolve()!=(LAB/".venv").resolve() or sys.version_info[:2]!=(3,12) or sys.maxsize<2**32:
        print("BLOCKED: use dedicated 64-bit Windows Python 3.12 venv");return 1
    parent=Path(args.plan_run).resolve()
    if parent.parent!=(LAB/"evidence").resolve():
        print("BLOCKED: use Docling lab evidence subdirectory");return 1
    root=LAB/"evidence"/(datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")+"-"+uuid4().hex[:8])
    root.mkdir(parents=True,exist_ok=False)
    report={"stage":"DR-09.15B2","scope":"WHEEL_ACQUISITION_OFFLINE_INSTALL_IMPORT_ONLY","status":"BLOCKED",
            "production_kb":"BLOCKED","qualification":"NOT_PERFORMED","model_download":"NOT_RUN","inference":"NOT_RUN",
            "parent_sha256":PARENT,"script_sha256":sha(Path(__file__)),"verified":[]}
    try:
        rows,lock=load_plan(parent/"REPORT_BUNDLE.zip")
        if shutil.disk_usage(LAB).free<5*1024**3:raise ValueError("Less than 5 GiB free; review storage")
        base=[sys.executable,"-m","pip","--isolated","--disable-pip-version-check"]
        inventory=subprocess.check_output(base+["list","--format=json"],timeout=60)
        (root/"BEFORE.json").write_bytes(inventory)
        if any(norm(x["name"]) not in {"pip","setuptools"} for x in json.loads(inventory)):
            raise ValueError("Venv not fresh; inspect before retry")
        wheels=root/"wheelhouse";wheels.mkdir()
        (root/"requirements.lock.txt").write_bytes(lock)
        for i,row in enumerate(rows,1):
            dest=wheels/row["filename"]
            acquire(row,dest)
            report["verified"].append({"name":row["name"],"version":row["version"],"filename":row["filename"],"sha256":sha(dest),"bytes":dest.stat().st_size})
            print(f"{i}/{len(rows)} {row['name']} VERIFIED",flush=True)
        if len(report["verified"])!=110 or any(sha(wheels/r["filename"])!=r["sha256"] for r in rows):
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
               "from docling.document_converter import DocumentConverter;"
               "from docling.datamodel.pipeline_options import PdfPipelineOptions;"
               "x=torch.tensor([1,2],device='cpu');assert int(x.sum())==3;"
               "print(json.dumps({'docling':m.version('docling'),'torch':torch.__version__,"
               "'torch_cuda_build':torch.version.cuda,'device':str(x.device),'cpu_tensor_test':'PASS'}))")
        run([sys.executable,"-c",smoke],root/"IMPORT.log",env=env,timeout=180)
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
        print(json.dumps({"status":report["status"],"verified":len(report["verified"]),"error":report.get("error")},indent=2))
        print("Evidence:",root)
        try:os.startfile(str(root))
        except OSError:pass
    return 0 if report["status"]=="IMPORT_PASS_MODEL_NOT_RUN" else 1

if __name__=="__main__":
    raise SystemExit(main())
