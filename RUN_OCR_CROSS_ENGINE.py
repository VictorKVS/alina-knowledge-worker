"""DR-09.12F: independent Tesseract comparison on pinned 16 OCR line crops.
No new installation, network, automatic correction, qualification or production changes.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import time
from uuid import uuid4
import zipfile

from SETUP_OCR_MODELS import LAB, sha256
from RUN_OCR_LINE_PILOT import CASES, FONTS, distance, changes

PARENT_SHA = "832baa52e7b2ab91dd4c251eebb0134daa8ed6b62fd3fee5baa4e3485d6820aa"
LANGUAGES = ("rus+eng", "eng+rus")


def remove_line_terminator(raw):
    # Only CLI framing. Preserve all interior Unicode, spaces and punctuation.
    if raw.endswith("\r\n"):
        return raw[:-2]
    if raw.endswith("\n"):
        return raw[:-1]
    return raw


def run(argv, timeout=30):
    return subprocess.run([str(x) for x in argv], capture_output=True, check=True, timeout=timeout)


def resolve_tesseract(args, report):
    """Probe only bounded known locations; explicit paths remain authoritative."""
    def unique(paths):
        result = []
        for raw in paths:
            if raw:
                path = Path(raw).resolve()
                if path not in result:
                    result.append(path)
        return result

    bases = [os.environ.get("ProgramFiles"), os.environ.get("ProgramFiles(x86)"),
             os.environ.get("LOCALAPPDATA")]
    candidates = unique([args.tesseract] if args.tesseract else [
        os.environ.get("TESSERACT_CMD"), os.environ.get("TESSERACT_EXE"),
        shutil.which("tesseract"),
        *[Path(x) / "Tesseract-OCR" / "tesseract.exe" for x in bases if x],
        Path(os.environ.get("LOCALAPPDATA", r"C:\Users\Default\AppData\Local")) / "Programs" / "Tesseract-OCR" / "tesseract.exe",
        Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe"),
    ])
    report["discovery"] = []
    for exe in candidates:
        probe = {"exe": str(exe), "exe_exists": exe.is_file(), "directories": []}
        report["discovery"].append(probe)
        if not exe.is_file():
            continue
        if args.tessdata_dir:
            dirs = unique([args.tessdata_dir])
        else:
            prefix = os.environ.get("TESSDATA_PREFIX")
            dirs = unique([prefix, Path(prefix) / "tessdata" if prefix else None,
                           Path(__file__).resolve().parent / "data" / "ocr-tessdata",
                           exe.parent / "tessdata"])
            try:
                result = run([exe, "--list-langs"], timeout=10)
                output = (result.stdout + result.stderr).decode("utf-8", errors="replace")
                # Current Tesseract lists directory in quotes; also support single quotes.
                match = re.search(r'List of available languages in ["\x27]([^"\x27]+)["\x27]', output)
                if match:
                    dirs = unique(dirs + [match.group(1)])
            except (OSError, subprocess.SubprocessError):
                probe["list_langs_probe"] = "FAILED"
        for data in dirs:
            flags = {"path": str(data), "rus": (data / "rus.traineddata").is_file(),
                     "eng": (data / "eng.traineddata").is_file()}
            probe["directories"].append(flags)
            if flags["rus"] and flags["eng"]:
                return exe, data
    raise ValueError("Existing Tesseract/rus/eng not found; see discovery and use --tesseract / --tessdata-dir")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--line-run", required=True)
    parser.add_argument("--tesseract")
    parser.add_argument("--tessdata-dir")
    args = parser.parse_args()
    if os.name != "nt" or Path(sys.prefix).resolve() != (LAB / ".venv").resolve():
        print("BLOCKED: use lab Windows venv")
        return 1
    line_root = Path(args.line_run).resolve()
    if line_root.parent != (LAB / "evidence").resolve():
        print("BLOCKED: parent must be lab evidence")
        return 1
    root = LAB / "evidence" / (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid4().hex[:8])
    root.mkdir(parents=True, exist_ok=False)
    report = {"stage": "DR-09.12F", "scope": "SAME_16_LINE_CROPS_NOT_HOLDOUT",
              "status": "BLOCKED", "rows": [], "summary": {},
              "production_kb": "BLOCKED", "qualification": "NOT_PERFORMED",
              "script_sha256": sha256(Path(__file__))}
    try:
        exe, data = resolve_tesseract(args, report)
        pins = {str(f): sha256(f) for f in (exe, data / "rus.traineddata", data / "eng.traineddata")}
        report["binary_and_language_hashes"] = pins
        report["tesseract_version"] = run([exe, "--version"]).stdout.decode("utf-8", errors="replace")
        report["languages"] = run([exe, "--tessdata-dir", data, "--list-langs"]).stdout.decode("utf-8", errors="replace")
        archive = line_root / "REPORT_BUNDLE.zip"
        report["parent_zip_sha256"] = sha256(archive)
        if report["parent_zip_sha256"] != PARENT_SHA:
            raise ValueError("Parent ZIP hash mismatch")
        with zipfile.ZipFile(archive) as z:
            if z.testzip() is not None:
                raise ValueError("Parent CRC error")
            parent = json.loads(z.read("REPORT.json"))
            if parent["stage"] != "DR-09.12C" or parent["status"] != "FAIL_LINE_PILOT":
                raise ValueError("Wrong parent report")
            fixtures = {x["id"]: x for x in parent["cases"]}
            previous = {x["id"]: x for x in parent["rows"] if x["model"] == "small"}
            expected = {f"{c}-{Path(f).stem}": t for c,t in CASES for f in FONTS}
            if set(fixtures) != set(expected) or set(previous) != set(expected):
                raise ValueError("Fixture set mismatch")
            raster = root / "inputs"
            raster.mkdir()
            for name, reference in expected.items():
                fixture = fixtures[name]
                blob = z.read("inputs/" + name + ".png")
                if fixture["reference"] != reference or hashlib.sha256(blob).hexdigest() != fixture["png_sha256"]:
                    raise ValueError("Raster mismatch")
                (raster / (name + ".png")).write_bytes(blob)
        for lang in LANGUAGES:
            for name, reference in expected.items():
                path = raster / (name + ".png")
                if sha256(path) != fixtures[name]["png_sha256"]:
                    raise ValueError("Raster changed")
                start = time.perf_counter()
                process = run([exe, path, "stdout", "--tessdata-dir", data, "-l", lang, "--oem", "1", "--psm", "7"])
                elapsed = time.perf_counter() - start
                raw = process.stdout.decode("utf-8", errors="strict")
                actual = remove_line_terminator(raw)
                small = previous[name]["actual"]
                row = {"language_order": lang, "id": name, "png_sha256": fixtures[name]["png_sha256"],
                       "reference": reference, "raw_stdout": raw, "actual": actual, "small_baseline": small,
                       "exact": actual == reference, "cer": distance(reference, actual)/len(reference),
                       "wer": distance(reference.split(), actual.split())/len(reference.split()),
                       "changes": changes(reference, actual), "agrees_with_small": actual == small,
                       "seconds": round(elapsed, 6), "stderr": process.stderr.decode("utf-8", errors="replace")}
                report["rows"].append(row)
                print(lang, name, "PASS" if row["exact"] else "FAIL", flush=True)
        for filename, digest in pins.items():
            if sha256(Path(filename)) != digest:
                raise ValueError("Tesseract artifact changed during test")
        for lang in LANGUAGES:
            rows = [r for r in report["rows"] if r["language_order"] == lang]
            report["summary"][lang] = {
                "exact": sum(r["exact"] for r in rows), "total": len(rows),
                "cer": sum(r["cer"] for r in rows)/len(rows),
                "wer": sum(r["wer"] for r in rows)/len(rows),
                "seconds": sum(r["seconds"] for r in rows),
                "same_correct": sum(r["agrees_with_small"] and r["exact"] for r in rows),
                "same_wrong": sum(r["agrees_with_small"] and not r["exact"] for r in rows),
                "disagreements": sum(not r["agrees_with_small"] for r in rows),
                "tesseract_only_correct": [r["id"] for r in rows if r["exact"] and not previous[r["id"]]["exact"]],
                "small_only_correct": [r["id"] for r in rows if not r["exact"] and previous[r["id"]]["exact"]],
                "oracle_union_exact": sum(r["exact"] or previous[r["id"]]["exact"] for r in rows)}
        report["status"] = "COMPLETE_REVIEW_REQUIRED"
    except Exception as exc:
        report["error"] = f"{type(exc).__name__}: {exc}"
    finally:
        path = root / "REPORT.json"
        path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        files = sorted(f for f in root.rglob("*") if f.is_file())
        sums = root / "SHA256SUMS.txt"
        sums.write_text("\n".join(f"{sha256(f)}  {f.relative_to(root).as_posix()}" for f in files) + "\n", encoding="utf-8")
        with zipfile.ZipFile(root / "REPORT_BUNDLE.zip", "w", zipfile.ZIP_DEFLATED) as z:
            for f in files + [sums]:
                z.write(f, f.relative_to(root).as_posix())
        print(json.dumps({"status": report["status"], "summary": report["summary"], "error": report.get("error")}, ensure_ascii=True, indent=2))
        print("Evidence:", root)
        try:
            os.startfile(str(root))
        except OSError:
            pass
    return 0 if report["status"] == "COMPLETE_REVIEW_REQUIRED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
