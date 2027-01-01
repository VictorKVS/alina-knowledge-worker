"""LAB-01 L01-R01: read-only inventory of existing Windows OCR assets.

Run with Python 3.12+ -I -S -B. No downloads, installs, inference, or invocation of
third-party runtimes. Only the explicit output directory is written.
"""
import argparse
import hashlib
import json
import platform
import sys
import tempfile
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

PINS = {
    "small": "2a65cb1e61be839195045783d6d85413374232cbaa7c9713a0c163c0ebf76e53",
    "medium": "7783d40db0a9a09a6c8bdd35bc707132b1308d6ad03e03e5ec174b8c14ca0920",
}
FILES = ("inference.onnx", "inference.yml", "LICENSE", "NOTICE", "README.md")
DEFAULT_RUN = "20261230T124240Z-1403ad1d"
ARCHIVES = {
    "REPORT_BUNDLE(20261230-142753).zip": "177dc97fef8c610d4d13bd662e9085bb11ecb23de1fd74573b6e44c7d7298503",
    "REPORT_BUNDLE(20261230-183217).zip": "13a1e3a81fc15f50e0468ba2a41023315c4c59859ac1c4540b366ebffe59fe53",
    "REPORT_BUNDLE(20261230-202549).zip": "249b5cc58812a3200c7f4250bb62043b204203a5ae1fd660c00e18bcd3046d7b",
    "REPORT_BUNDLE(20261231-120212).zip": "f4ce507f459b4d6ce1504b711651602d7d8dab48be62a7f5ab768ca3c41fe677",
}


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def asset(path, expected=None, limit=1024**3):
    result = {"path": str(path), "status": "MISSING", "expected_sha256": expected}
    try:
        if path.is_symlink():
            result["status"] = "SYMLINK_REVIEW_REQUIRED"
        elif path.is_file():
            before = path.stat()
            result["bytes"] = before.st_size
            if not 0 < before.st_size <= limit:
                result["status"] = "SIZE_REVIEW_REQUIRED"
                return result
            result["sha256"] = digest(path)
            after = path.stat()
            if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
                result["status"] = "CHANGED_DURING_READ"
            elif expected is None:
                result["status"] = "HASH_RECORDED_UNPINNED"
            else:
                result["status"] = "PIN_MATCH" if result["sha256"] == expected else "PIN_MISMATCH"
    except OSError as exc:
        result.update(status="READ_ERROR", error=str(exc))
    return result


def metadata(venv):
    # Inspect dist-info, not import or execute the packages or the venv interpreter.
    root = venv / "Lib" / "site-packages"
    result = {"root": str(venv), "python": asset(venv / "Scripts" / "python.exe"),
              "pyvenv_cfg": asset(venv / "pyvenv.cfg", limit=65536), "packages": []}
    if not root.is_dir():
        result["status"] = "SITE_PACKAGES_MISSING"
        return result
    paths = sorted(root.glob("*.dist-info/METADATA"))
    if len(paths) > 2000:
        result["status"] = "INVENTORY_LIMIT"
        return result
    for p in paths:
        a = asset(p, limit=2*1024**2)
        row = {"metadata": a}
        if a["status"] == "HASH_RECORDED_UNPINNED":
            try:
                from email.parser import BytesHeaderParser
                with p.open("rb") as f:
                    header = BytesHeaderParser().parse(f)
                row.update(name=header.get("Name"), version=header.get("Version"))
            except (OSError, ValueError) as exc:
                row["error"] = str(exc)
        result["packages"].append(row)
    result["status"] = "METADATA_INVENTORIED"
    return result



def reader_environment(reader):
    """Match the managed environment priority in RUN_DOCUMENT_READER.ps1.
    Report alternatives instead of pretending an ambiguous discovery is resolved.
    No interpreter is executed.
    """
    managed = reader / ".venv-alina-reader"
    candidates = []
    if reader.is_dir():
        candidates = sorted(p for p in reader.iterdir()
                            if p.is_dir() and p.name.lower().startswith((".venv", "venv"))
                            and (p / "Scripts" / "python.exe").is_file())
    if (managed / "Scripts" / "python.exe").is_file():
        result = metadata(managed)
        selection = "MANAGED_READER_ENV"
    elif len(candidates) == 1:
        result = metadata(candidates[0])
        selection = "SINGLE_LOCAL_ENV"
    else:
        result = {"root": str(reader), "packages": [],
                  "status": "MULTIPLE_LOCAL_ENVS" if candidates else "LOCAL_ENV_NOT_FOUND"}
        selection = "REVIEW_REQUIRED"
    result["selection"] = selection
    result["candidate_roots"] = [str(p) for p in candidates]
    return result


def models(run, pins=PINS):
    record = {"parent_report": asset(run / "MODEL_PREFLIGHT.json", limit=4*1024**2), "models": {}}
    parent = {}
    if record["parent_report"]["status"] == "HASH_RECORDED_UNPINNED":
        try:
            candidate = json.loads((run / "MODEL_PREFLIGHT.json").read_text(encoding="utf-8-sig"))
            if isinstance(candidate, dict) and isinstance(candidate.get("models"), dict):
                parent = candidate["models"]
        except (OSError, ValueError):
            pass
    for name, pin in pins.items():
        historical = parent.get(name, {})
        listed = historical.get("artifacts", []) if isinstance(historical, dict) else []
        if not isinstance(listed, list):
            listed = []
        claims = {r.get("name"): r.get("sha256") for r in listed
                  if isinstance(r, dict) and isinstance(r.get("name"), str)
                  and isinstance(r.get("sha256"), str)}
        artifacts = {f: asset(run / name / f, pin if f == "inference.onnx" else claims.get(f))
                     for f in FILES}
        # Only model binary pins are independent of the historical report.
        record["models"][name] = {
            "artifacts": artifacts, "weight_pin": artifacts["inference.onnx"]["status"],
            "auxiliary_hashes_source": "LOCAL_HISTORICAL_REPORT_NOT_INDEPENDENTLY_AUTHENTICATED",
            "license_review": "NOT_PERFORMED", "inference": "NOT_RUN",
        }
    return record


def build(args):
    reader, ocr = args.reader.resolve(), args.ocr.resolve()
    run = ocr / "evidence" / args.model_run
    report = {
        "stage": "LAB01-R01-PREFLIGHT", "status": "INVENTORY_REVIEW_REQUIRED",
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "host_os": platform.system(), "runner_python": sys.version,
        "script_sha256": digest(Path(__file__)),
        "reader": reader_environment(reader), "ocr_lab": metadata(ocr / ".venv"),
        "docling_lab": metadata(args.docling.resolve() / ".venv"),
        "tesseract": {"executable": asset(args.tesseract.resolve()),
                       "fast": {lang: asset(reader / "data" / "ocr-tessdata" / (lang+".traineddata"))
                                for lang in ("rus", "eng")},
                       "best": {lang: asset(reader / "data" / "ocr-tessdata-best" / (lang+".traineddata"))
                                for lang in ("rus", "eng")}},
        "ocr_models": models(run),
        "archives": {name: asset(args.archives.resolve() / name, sha)
                     for name, sha in ARCHIVES.items()} if args.archives else "NOT_REQUESTED",
        "archive_internal_manifest": "NOT_CHECKED",
        "package_metadata_is_not_verified_SBOM": True,
        "third_party_execution": "NOT_RUN", "ocr": "NOT_RUN", "llm_calls_by_script": 0,
        "network_calls_by_script": 0, "os_network_isolation": "NOT_VERIFIED",
        "downloads": 0, "installs": 0, "energy": "NOT_MEASURED",
        "qualification": "NOT_PERFORMED", "production_kb": "BLOCKED",
        "defect": "DR-DEF-009-01 OPEN",
    }
    return report


def save(report, output):
    root = output / (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid4().hex[:8])
    root.mkdir(parents=True, exist_ok=False)
    p = root / "REPORT.json"
    p.write_text(json.dumps(report, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    s = root / "SHA256SUMS.txt"
    s.write_text(digest(p)+"  REPORT.json\n", encoding="ascii")
    bundle = root / "REPORT_BUNDLE.zip"
    with zipfile.ZipFile(bundle, "x", compression=zipfile.ZIP_DEFLATED) as z:
        z.write(p, p.name)
        z.write(s, s.name)
    return bundle


def self_test():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        f = root / "test.bin"
        assert asset(f)["status"] == "MISSING"
        f.write_bytes(b"fixture")
        pin = hashlib.sha256(b"fixture").hexdigest()
        assert asset(f, pin)["status"] == "PIN_MATCH"
        assert asset(f, "0"*64)["status"] == "PIN_MISMATCH"
        assert asset(f)["status"] == "HASH_RECORDED_UNPINNED"
        assert asset(f, limit=1)["status"] == "SIZE_REVIEW_REQUIRED"
        assert metadata(root)["status"] == "SITE_PACKAGES_MISSING"
        meta = root / "Lib/site-packages/demo-1.dist-info/METADATA"
        meta.parent.mkdir(parents=True)
        meta.write_text("Name: demo\nVersion: 1\n\n", encoding="ascii")
        assert metadata(root)["packages"][0]["version"] == "1"
        reader = root / "reader"
        reader.mkdir()
        assert reader_environment(reader)["status"] == "LOCAL_ENV_NOT_FOUND"
        alt = reader / "venv-test" / "Scripts"
        alt.mkdir(parents=True)
        (alt / "python.exe").write_bytes(b"fixture")
        assert reader_environment(reader)["selection"] == "SINGLE_LOCAL_ENV"
        other = reader / ".venv" / "Scripts"
        other.mkdir(parents=True)
        (other / "python.exe").write_bytes(b"fixture")
        assert reader_environment(reader)["status"] == "MULTIPLE_LOCAL_ENVS"
        managed = reader / ".venv-alina-reader" / "Scripts"
        managed.mkdir(parents=True)
        (managed / "python.exe").write_bytes(b"fixture")
        assert reader_environment(reader)["selection"] == "MANAGED_READER_ENV"
        (root / "small").mkdir()
        (root / "small/inference.onnx").write_bytes(b"fixture")
        assert models(root, {"small": pin})["models"]["small"]["weight_pin"] == "PIN_MATCH"
        b = save({"fixture": True}, root / "out")
        with zipfile.ZipFile(b) as z:
            assert z.testzip() is None
            assert hashlib.sha256(z.read("REPORT.json")).hexdigest() == z.read("SHA256SUMS.txt").decode().split()[0]
    print("SELF_TEST PASS: 14 assertions; synthetic fixtures, no OCR or LLM")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reader", type=Path, default=Path(r"F:\ALINA-DOC-READER"))
    parser.add_argument("--ocr", type=Path, default=Path(r"F:\ALINA-OCR-LAB"))
    parser.add_argument("--docling", type=Path, default=Path(r"F:\ALINA-DOCLING-LAB"))
    parser.add_argument("--tesseract", type=Path, default=Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe"))
    parser.add_argument("--model-run", default=DEFAULT_RUN)
    parser.add_argument("--archives", type=Path, help="Optional directory containing four named historical ZIPs")
    parser.add_argument("--output", type=Path, default=Path(r"F:\ALINA-LAB-01\evidence"))
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return
    if platform.system() != "Windows":
        parser.error("Actual preflight targets Windows; use --self-test here")
    if len(args.model_run) > 64 or not args.model_run or any(ch not in "0123456789TZ-abcdef" for ch in args.model_run):
        parser.error("Invalid model-run directory ID")
    out = args.output.resolve()
    for protected in (args.reader, args.ocr, args.docling, args.archives):
        if protected is not None and out.is_relative_to(protected.resolve()):
            parser.error("Output must be outside all inspected input roots")
    bundle = save(build(args), out)
    print("INVENTORY_REVIEW_REQUIRED:", bundle)


if __name__ == "__main__":
    main()
