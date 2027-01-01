"""ALINA LAB-02 / DR-09.18B1R: recover pinned resolver evidence, without repeat pip resolution.
No installation, no weights, no inference. Only official PyPI release metadata.
"""
import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import shutil
import sys
import time
import urllib.error
from uuid import uuid4
import zipfile

import PLAN_LAB02_PADDLE_VL as base

SOURCE = "20270101T202121Z-746deb77"
PINS = {
    "MODEL_PLAN.json": "036bec97e07498f4357df78a24960ec0b3cf4b75a21848f674290dd77182175b",
    "PIP_PLAN.json": "cde15111a32dd20d2cb497ae9df26feb068292321c39dfdc49049191ab4bfb1d",
    "PIP_RESOLVE.log": "a2c48333d864ed3df5617e64c99e776f38d22e941e0adcbedc3d07f49af29111",
    "REPORT.json": "65d200ec1f97c0c741a4ecbc74dfd0cadd023b5344997e501d90765886460a6c",
}


def source_plan(parent):
    if any(not (parent/n).is_file() or base.sha(parent/n)!=h for n,h in PINS.items()):
        raise ValueError("Pinned parent files missing or changed")
    old=json.loads((parent/"REPORT.json").read_text(encoding="utf-8"))
    model=json.loads((parent/"MODEL_PLAN.json").read_text(encoding="utf-8"))
    plan=json.loads((parent/"PIP_PLAN.json").read_text(encoding="utf-8"))
    if (old.get("stage")!="DR-09.18B1" or old.get("status")!="BLOCKED"
        or old.get("model_plan_sha256")!=PINS["MODEL_PLAN.json"]
        or model.get("id")!=base.MODEL_ID or model.get("revision")!=base.REVISION
        or model.get("bytes")!=1930288786 or len(model.get("files",[]))!=12
        or len(plan.get("install",[]))!=46
        or plan.get("environment",{}).get("sys_platform")!="win32"):
        raise ValueError("Parent identity mismatch")
    return plan,model


def retry_metadata(name,version,log,fetch=base.metadata,pause=time.sleep):
    for i in range(1,5):
        try:
            result=fetch(name,version)
            log.write(f"{name}=={version} attempt={i} OK\n");log.flush()
            return result
        except (OSError,urllib.error.URLError) as exc:
            log.write(f"{name}=={version} attempt={i} {type(exc).__name__}: {exc}\n");log.flush()
            if isinstance(exc,urllib.error.HTTPError) and exc.code not in (408,429,500,502,503,504):
                raise
            if i==4:raise
            pause(2**i)


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    if os.name!="nt" or Path(sys.prefix).resolve()!=(base.LAB/".venv").resolve() or sys.version_info[:2]!=(3,12) or sys.maxsize<2**32:
        print("BLOCKED: use dedicated 64-bit Windows Python 3.12 venv");return 1
    parent=base.LAB/"evidence"/SOURCE
    root=base.LAB/"evidence"/("recover-"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")+"-"+uuid4().hex[:8])
    root.mkdir(parents=True,exist_ok=False)
    report={"laboratory":"ALINA LAB-02","stage":"DR-09.18B1R","status":"BLOCKED",
            "scope":"METADATA_RETRY_ONLY_NO_INSTALL","parent":str(parent),"parent_pins":PINS,
            "script_sha256":base.sha(Path(__file__)),"planner_sha256":base.sha(Path(base.__file__)),
            "python":sys.version,"venv":sys.prefix,"model_download":"NOT_RUN","inference":"NOT_RUN",
            "production_kb":"BLOCKED","qualification":"NOT_PERFORMED"}
    try:
        plan,model=source_plan(parent)
        shutil.copyfile(parent/"MODEL_PLAN.json",root/"MODEL_PLAN.json")
        shutil.copyfile(parent/"PIP_PLAN.json",root/"PIP_PLAN.json")
        with (root/"METADATA_CHECK.log").open("w",encoding="utf-8") as log:
            manifest=base.validate_plan(plan,fetch=lambda n,v:retry_metadata(n,v,log))
        (root/"WHEEL_PLAN.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
        (root/"requirements.lock.txt").write_text("".join(f"{r['name']}=={r['version']} --hash=sha256:{r['sha256']}\n" for r in manifest),encoding="ascii")
        report.update(status="PLAN_READY_REVIEW_REQUIRED",package_count=len(manifest),
                      total_wheel_bytes=sum(x["bytes"] for x in manifest),model_bytes=model["bytes"],
                      free_disk_bytes=shutil.disk_usage(base.LAB).free,
                      model_plan_sha256=base.sha(root/"MODEL_PLAN.json"),
                      plan_sha256=base.sha(root/"WHEEL_PLAN.json"),lock_sha256=base.sha(root/"requirements.lock.txt"))
    except Exception as exc:
        report["error"]=f"{type(exc).__name__}: {exc}"
    finally:
        (root/"REPORT.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
        files=sorted(f for f in root.iterdir() if f.is_file())
        sums=root/"SHA256SUMS.txt"
        sums.write_text("".join(f"{base.sha(f)}  {f.name}\n" for f in files),encoding="utf-8")
        with zipfile.ZipFile(root/"REPORT_BUNDLE.zip","w",zipfile.ZIP_DEFLATED) as z:
            for f in files+[sums]:z.write(f,f.name)
        print(json.dumps({k:report.get(k) for k in ("laboratory","stage","status","package_count","total_wheel_bytes","model_bytes","error")},indent=2))
        print("Evidence:",root/"REPORT_BUNDLE.zip")
        try:os.startfile(str(root))
        except OSError:pass
    return 0 if report["status"]=="PLAN_READY_REVIEW_REQUIRED" else 1


if __name__=="__main__":
    raise SystemExit(main())
