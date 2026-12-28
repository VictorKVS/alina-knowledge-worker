"""DR-ENV-01: read-only startup probe; no package installation or server startup."""
from __future__ import annotations
import argparse
import hashlib
import importlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "requirements" / "reader-runtime.json"
SAFE_VERSION = re.compile(r"[A-Za-z0-9][A-Za-z0-9.+_:-]{0,79}\Z")

def result(status, version=None, reason=None, **extra):
    return {"status": status, "version": version if version and SAFE_VERSION.fullmatch(version) else None,
            "reason": reason, **extra}

def configure_local_ocr(root=ROOT):
    """Only operator configuration; do not modify machine/user environment."""
    if os.environ.get("TESSDATA_PREFIX"):
        return "EXPLICIT_ENV"
    data = root / "data" / "ocr-tessdata"
    if all((data / filename).is_file() for filename in ("eng.traineddata","rus.traineddata","configs/tsv")):
        os.environ["TESSDATA_PREFIX"] = str(data)
        return "PROJECT_LOCAL"
    return "ENGINE_DEFAULT"

def tesseract_binary():
    binary = shutil.which("tesseract")
    if not binary and os.name == "nt":
        for key in ("ProgramFiles", "ProgramFiles(x86)", "LOCALAPPDATA"):
            if not os.environ.get(key):
                continue
            parent = Path(os.environ[key])
            if key == "LOCALAPPDATA":
                parent /= "Programs"
            candidate = parent / "Tesseract-OCR" / "tesseract.exe"
            if candidate.is_file():
                return str(candidate)
    return binary

def command_output(binary, flag):
    p = subprocess.run([binary, flag], capture_output=True, timeout=5, check=True)
    return p.stdout.decode("utf-8", "replace")

def probe_package(c):
    try:
        version = importlib.metadata.version(c.get("distribution", c["name"]))
    except importlib.metadata.PackageNotFoundError:
        return result("MISSING", reason="distribution_not_installed")
    except Exception:
        return result("ERROR", reason="metadata_unreadable")
    try:
        importlib.import_module(c["module"])
    except Exception:
        return result("ERROR", version, "import_failed")
    return result("VERSION_MISMATCH" if c.get("expected") and version != c["expected"] else "AVAILABLE", version)

def probe_ocr():
    rows = {}
    binary = tesseract_binary()
    if not binary:
        return {k: result("MISSING", reason="tesseract_not_found") for k in ("tesseract","rus","eng")}
    try:
        ver = re.match(r"tesseract\s+(\S+)", command_output(binary,"--version"), re.I)
        if not ver or not SAFE_VERSION.fullmatch(ver.group(1)):
            raise ValueError()
        rows["tesseract"] = result("AVAILABLE", ver.group(1))
    except (OSError,ValueError,subprocess.SubprocessError):
        return {k: result("ERROR", reason="tesseract_version_failed") for k in ("tesseract","rus","eng")}
    try:
        langs = command_output(binary,"--list-langs").splitlines()
        for k in ("rus","eng"):
            rows[k] = result("AVAILABLE" if k in langs else "MISSING", reason=None if k in langs else "language_not_listed")
    except (OSError,subprocess.SubprocessError):
        for k in ("rus","eng"):
            rows[k] = result("ERROR", reason="language_list_failed")
    return rows

def probe_browser():
    if importlib.util.find_spec("playwright") is None:
        return result("MISSING", reason="playwright_not_installed")
    try:
        # Keep Playwright driver initialization and stderr isolated from startup.
        script = ("from pathlib import Path; from playwright.sync_api import sync_playwright\n"
                  "with sync_playwright() as p: print('FOUND' if Path(p.chromium.executable_path).is_file() else 'MISSING')")
        child = subprocess.run([sys.executable,"-B","-c",script],capture_output=True,timeout=10,check=True)
        if child.stdout.decode("utf-8","replace").strip()=="FOUND":
            return result("AVAILABLE", reason="binary_found_not_launched")
        if sys.platform == "win32":
            if any((Path(os.environ[k])/"Microsoft/Edge/Application/msedge.exe").is_file()
                   for k in ("ProgramFiles(x86)","ProgramFiles","LOCALAPPDATA") if os.environ.get(k)):
                return result("AVAILABLE", reason="edge_found_not_launched")
        return result("MISSING", reason="browser_binary_not_found")
    except ImportError:
        return result("MISSING", reason="playwright_not_installed")
    except Exception:
        return result("ERROR", reason="browser_probe_failed")

def inventory():
    raw = REGISTRY.read_bytes()
    registry = json.loads(raw)
    mode = configure_local_ocr()
    ocr = probe_ocr()
    rows = []
    for c in registry["components"]:
        kind = c["kind"]
        if kind == "python":
            r = result("AVAILABLE" if sys.version_info >= (3,11) else "VERSION_MISMATCH",platform.python_version())
        elif kind == "package":
            r = probe_package(c)
        elif kind in ("ocr","language"):
            r = ocr[c["id"]]
        elif kind == "browser":
            r = probe_browser()
        elif kind == "optional_model":
            best=ROOT/"data"/"ocr-tessdata-best"
            present=all((best/n).is_file() for n in ("rus.traineddata","eng.traineddata","configs/tsv"))
            r=result("PRESENT" if present else "NOT_FOUND",reason="experimental_files_only")
        elif kind == "presence":
            r = result("PRESENT" if shutil.which(c["command"]) else "NOT_FOUND",reason="path_only_no_service_test")
        elif kind == "command":
            binary = shutil.which(c["command"])
            if not binary:
                r = result("MISSING", reason="command_not_found")
            else:
                try:
                    v = re.search(r"^git version (\S+)",command_output(binary,"--version"))
                    r = result("AVAILABLE",v.group(1)) if v else result("ERROR",reason="version_probe_failed")
                except (OSError,subprocess.SubprocessError):
                    r = result("ERROR",reason="version_probe_failed")
        else:
            raise ValueError("unknown probe kind")
        rows.append({"id":c["id"],"name":c["name"],"profiles":c["profiles"],"expected":c.get("expected"),**r})
    byid = {r["id"]:r["status"] for r in rows}
    groups = {"TXT":["python"],"DOCX":["python"],"HTML":["python"],"RTF":["python"],"EPUB":["python"],"XLSX":["python"],"PPTX":["python"],"ODT":["python"],"ODS":["python"],"ODP":["python"],"PDF":["python","pypdf"],
              "OCR_IMAGE":["python","pillow","tesseract","rus","eng"],
              "OCR_PDF":["python","pypdf","pillow","pdfium","tesseract","rus","eng"],
              "QA_FULL":["python","git","pypdf","pillow","pdfium","tesseract","rus","eng","reportlab","playwright","browser"]}
    capabilities = {name:{"status":"AVAILABLE" if all(byid[i]=="AVAILABLE" for i in ids) else "BLOCKED",
                          "blockers":[i for i in ids if byid[i]!="AVAILABLE"]} for name,ids in groups.items()}
    return {"schema":registry["schema"],"registry_sha256":hashlib.sha256(raw).hexdigest(),
            "checked_at":datetime.now(timezone.utc).isoformat(),"ocr_data_mode":mode,
            "components":rows,"capabilities":capabilities,"scope":"DEPENDENCY_CHECK_ONLY"}

def save(report, path):
    path.parent.mkdir(parents=True,exist_ok=True)
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(report,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    temp.replace(path)

def show(report):
    print("ALINA dependency preflight")
    for row in report["components"]:
        print(f'{row["name"]:22} {row["status"]:18} {row["version"] or "-"}')
    for name,row in report["capabilities"].items():
        print(f'{name:12} {row["status"]:12} {", ".join(row["blockers"])}')

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out",type=Path, default=ROOT/"data"/"reader-preflight"/"LATEST.json")
    args = parser.parse_args()
    report = inventory()
    save(report,args.out)
    show(report)
    return 0 if report["capabilities"]["QA_FULL"]["status"]=="AVAILABLE" else 2

if __name__ == "__main__":
    raise SystemExit(main())
