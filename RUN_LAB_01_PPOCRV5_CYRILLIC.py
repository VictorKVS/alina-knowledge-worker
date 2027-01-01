"""ALINA LAB-01 / L01-R03-A: controlled recognition-only PP-OCRv5 comparison.

Plan is read-only. --acquire explicitly permits one bounded model download.
--run is offline, CPU-only, uses the verified historical PNGs and tensors.
No package installation, LLM, document upload or production changes.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import io
import json
from pathlib import Path
import sys
import time
from urllib.parse import urlparse
from urllib.request import build_opener, HTTPRedirectHandler, Request
from uuid import uuid4
import zipfile

ROOT = Path(r"F:\ALINA-LAB-01")
HIST = Path(r"F:\ALINA-OCR-LAB\evidence")
MODEL_NAME = "cyrillic_PP-OCRv5_rec_mobile.onnx"
URL = "https://www.modelscope.cn/models/RapidAI/RapidOCR/resolve/v3.10.0/onnx/PP-OCRv5/rec/" + MODEL_NAME
PIN = "90f761b4bfcce0c8c561c0cb5c887b0971d3ec01c32164bdf7374a35b0982711"
PARENT_PIN = "832baa52e7b2ab91dd4c251eebb0134daa8ed6b62fd3fee5baa4e3485d6820aa"
MODEL_CAP = 16 * 1024**2
ARCHIVE_CAP = 100 * 1024**2
REGISTRY = "https://github.com/RapidAI/RapidOCR/blob/main/python/rapidocr/default_models.yaml"
EXPECTED_VERSIONS = {"rapidocr": "3.10.1", "onnxruntime": "1.32.0",
                     "numpy": "2.6.0", "opencv-python-headless": "5.1.0.95", "Pillow": "13.0.0"}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_bounded(p, cap):
    with p.open("rb") as f:
        data = f.read(cap + 1)
    if not data or len(data) > cap:
        raise ValueError(f"Invalid file size: {p.name}")
    return data


def pinned_bytes(p, pin, cap):
    data = read_bounded(p, cap)
    if digest(data) != pin:
        raise ValueError(f"SHA256 mismatch: {p.name}")
    return data


def allowed(url):
    p = urlparse(url)
    h = p.hostname or ""
    return (p.scheme == "https" and not p.username and not p.password
            and p.port in (None, 443) and
            (h == "modelscope.cn" or h.endswith(".modelscope.cn")))


class Redirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not allowed(newurl):
            raise ValueError("Redirect is outside approved ModelScope domain")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def acquire(path):
    if path.exists():
        return {"status": "ALREADY_PINNED", "bytes": len(pinned_bytes(path, PIN, MODEL_CAP))}
    if not allowed(URL):
        raise ValueError("Invalid source URL")
    request = Request(URL, headers={"User-Agent": "ALINA-LAB-01-ModelAcquisition/1.0"})
    with build_opener(Redirect()).open(request, timeout=60) as response:
        if not allowed(response.geturl()):
            raise ValueError("Final URL denied")
        data = response.read(MODEL_CAP + 1)
    if not data or len(data) > MODEL_CAP or digest(data) != PIN:
        raise ValueError("Download size or SHA256 mismatch; nothing saved")
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as f:
        f.write(data)
    return {"status": "DOWNLOAD_PIN_MATCH", "bytes": len(data), "sha256": PIN, "source": URL}


def locate(root, explicit=None):
    if explicit is not None:
        p = explicit.resolve()
        pinned_bytes(p, PARENT_PIN, ARCHIVE_CAP)
        return p
    if not root.is_dir():
        raise ValueError("Historical evidence directory not found; supply --archive")
    dirs = sorted(p for p in root.iterdir() if p.is_dir() and not p.is_symlink())
    if len(dirs) > 400:
        raise ValueError("Discovery limit; supply --archive explicitly")
    candidates = []
    for folder in dirs:
        report = folder / "REPORT.json"
        archive = folder / "REPORT_BUNDLE.zip"
        if not report.is_file() or not archive.is_file():
            continue
        try:
            meta = json.loads(read_bounded(report, 2 * 1024**2))
            if meta.get("stage") == "DR-09.12C" and meta.get("status") == "FAIL_LINE_PILOT":
                if digest(read_bounded(archive, ARCHIVE_CAP)) == PARENT_PIN:
                    candidates.append(archive)
        except (ValueError, OSError, AttributeError):
            continue
    if not candidates:
        raise ValueError("Pinned DR-09.12C archive not found; supply --archive")
    return candidates[0]


def fixtures(archive):
    # Reuse the established source, metrics and preprocessing, not a new implementation.
    from RUN_OCR_LINE_PILOT import CASES, FONTS
    expected = {f"{c}-{Path(f).stem}": t for c, t in CASES for f in FONTS}
    data = pinned_bytes(archive, PARENT_PIN, ARCHIVE_CAP)
    with zipfile.ZipFile(io.BytesIO(data)) as z:
        if z.testzip() is not None:
            raise ValueError("Parent CRC error")
        meta = json.loads(z.read("REPORT.json"))
        if meta["stage"] != "DR-09.12C" or meta["status"] != "FAIL_LINE_PILOT":
            raise ValueError("Unexpected parent stage")
        case = {x["id"]: x for x in meta["cases"]}
        small = {x["id"]: x for x in meta["rows"] if x["model"] == "small"}
        medium = {x["id"]: x for x in meta["rows"] if x["model"] == "medium"}
        if not (set(case) == set(small) == set(medium) == set(expected)):
            raise ValueError("Unexpected fixture set")
        result = []
        for name, reference in expected.items():
            f = case[name]
            png = z.read("inputs/" + name + ".png")
            if reference != f["reference"] or digest(png) != f["png_sha256"]:
                raise ValueError("Historical PNG mismatch")
            result.append((f, png, small[name]["actual"], medium[name]["actual"]))
    return result


def compare(rows):
    if len(rows) != 16 or len({r["id"] for r in rows}) != 16:
        raise ValueError("Expected 16 paired results")
    out = {}
    for model in ("v5", "small", "medium"):
        out[model] = {"exact": sum(r[model]["exact"] for r in rows), "n": len(rows),
                      "macro_cer": sum(r[model]["cer"] for r in rows)/len(rows),
                      "macro_wer": sum(r[model]["wer"] for r in rows)/len(rows)}
    for base in ("small", "medium"):
        out["v5_vs_" + base] = {
            "fixed": [r["id"] for r in rows if r["v5"]["exact"] and not r[base]["exact"]],
            "regressed": [r["id"] for r in rows if not r["v5"]["exact"] and r[base]["exact"]],
            "same_wrong": [r["id"] for r in rows if r["v5"]["raw"] == r[base]["raw"] and not r["v5"]["exact"]],
            "both_wrong": [r["id"] for r in rows if not r["v5"]["exact"] and not r[base]["exact"]],
            "oracle_union": sum(r["v5"]["exact"] or r[base]["exact"] for r in rows)}
    return out



def validate_shape(declared, required, label):
    """Check ONNX metadata against the known/actual shape; never reshape data."""
    if not isinstance(declared, (list, tuple)) or len(declared) != len(required):
        raise ValueError(f"{label}: expected rank {len(required)}, got {declared!r}")
    symbols = {}
    for axis, (dim, want) in enumerate(zip(declared, required)):
        if type(dim) is int:
            if dim <= 0 or (want is not None and dim != want):
                raise ValueError(f"{label}: axis {axis} static {dim} incompatible with {want}")
        elif dim is None or (isinstance(dim, str) and dim):
            if isinstance(dim, str) and want is not None:
                if dim in symbols and symbols[dim] != want:
                    raise ValueError(f"{label}: repeated symbol {dim!r} incompatible")
                symbols[dim] = want
        else:
            raise ValueError(f"{label}: invalid dimension at axis {axis}: {dim!r}")


def validate_io(ins, outs):
    if len(ins) != 1 or len(outs) != 1:
        raise ValueError(f"Expected 1 input / 1 output, got {len(ins)} / {len(outs)}")
    for node in (ins[0], outs[0]):
        if not isinstance(node.name, str) or not node.name or node.type != "tensor(float)":
            raise ValueError(f"Expected float32 tensor, got {node.name!r}: {node.type!r}")
    validate_shape(ins[0].shape, (1, 3, 48, None), "NCHW metadata")
    validate_shape(outs[0].shape, (1, None, None), "CTC NTC metadata")


def run_trial(model, archive, report, out):
    import numpy as np
    import onnxruntime as ort
    from PIL import Image
    from RUN_OCR_LINE_PILOT import tensor, dictionary, decode, distance, changes
    version = {k: importlib.metadata.version(k) for k in EXPECTED_VERSIONS}
    report["versions"] = version
    if version != EXPECTED_VERSIONS:
        raise ValueError("Installed versions differ from Windows preflight; review required")
    model_bytes = pinned_bytes(model, PIN, MODEL_CAP)
    report["model_bytes"] = len(model_bytes)
    inputs = fixtures(archive)
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 2
    opts.inter_op_num_threads = 1
    t = time.perf_counter()
    session = ort.InferenceSession(model_bytes, sess_options=opts, providers=["CPUExecutionProvider"])
    report["load_seconds"] = time.perf_counter() - t
    if session.get_providers() != ["CPUExecutionProvider"]:
        raise ValueError("Unexpected provider")
    ins, outs = session.get_inputs(), session.get_outputs()
    report["model_io"] = {
        "input": [{"name": x.name, "shape": x.shape, "type": x.type} for x in ins],
        "output": [{"name": x.name, "shape": x.shape, "type": x.type} for x in outs],
    }
    validate_io(ins, outs)
    report["io_contract"] = "DYNAMIC_METADATA_COMPATIBLE_ACTUAL_TENSORS_MUST_MATCH"
    raw = session.get_modelmeta().custom_metadata_map.get("character")
    if not raw:
        raise ValueError("Missing embedded CTC dictionary; no fallback guessing")
    report["dictionary_sha256"] = digest(raw.encode("utf-8"))
    report["dictionary_entries"] = len(raw.splitlines())
    report["reused_helper_sha256"] = digest(Path(__file__).with_name("RUN_OCR_LINE_PILOT.py").read_bytes())
    (out / "dictionary.txt").write_bytes(raw.encode("utf-8"))
    def metrics(expected, actual):
        return {"raw": actual, "exact": expected == actual,
                "cer": distance(expected, actual)/len(expected),
                "wer": distance(expected.split(), actual.split())/len(expected.split())}
    for f, png, small, medium in inputs:
        report["failed_case"] = f["id"]
        with Image.open(io.BytesIO(png)) as image:
            t = time.perf_counter()
            data = tensor(image.convert("RGB"))
            prep = time.perf_counter() - t
        if digest(data.tobytes()) != f["tensor_sha256"] or list(data.shape) != f["tensor_shape"]:
            raise ValueError("Historical tensor changed: " + f["id"])
        if (data.ndim != 4 or tuple(data.shape[:3]) != (1, 3, 48)
                or not 1 <= data.shape[3] <= 4096 or data.dtype != np.float32
                or not np.isfinite(data).all()):
            raise ValueError("Unexpected/nonfinite historical input tensor")
        validate_shape(ins[0].shape, tuple(data.shape), "Actual input")
        t = time.perf_counter()
        values = session.run(None, {ins[0].name: data})[0]
        seconds = time.perf_counter() - t
        if (values.ndim != 3 or values.shape[0] != 1 or values.shape[1] < 1
                or values.shape[2] < 3 or values.dtype != np.float32
                or not np.isfinite(values).all()):
            raise ValueError("Unexpected/nonfinite CTC output")
        validate_shape(outs[0].shape, tuple(values.shape), "Actual CTC output")
        chars = dictionary(raw, values.shape[-1])
        report["output_classes"] = len(chars)
        if "missing_reference_characters" not in report:
            report["missing_reference_characters"] = sorted(set("".join(f["reference"] for f, *_ in inputs)) - set("".join(chars[1:])))
        actual = decode(values[0].argmax(axis=-1), chars)
        expected = f["reference"]
        row = {"id": f["id"], "reference": expected, "png_sha256": f["png_sha256"],
               "tensor_sha256": f["tensor_sha256"], "v5": metrics(expected, actual),
               "small": metrics(expected, small), "medium": metrics(expected, medium),
               "v5_changes": changes(expected, actual), "prep_seconds": prep, "inference_seconds": seconds}
        report["rows"].append(row)
        print(f["id"], "EXACT" if row["v5"]["exact"] else "DIFF", flush=True)
    report.pop("failed_case", None)
    report["summary"] = compare(report["rows"])
    report["total_inference_seconds"] = sum(x["inference_seconds"] for x in report["rows"])


def save_report(report, root):
    root.mkdir(parents=True, exist_ok=True)
    p = root / "REPORT.json"
    with p.open("x", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    files = [p] + ([root/"dictionary.txt"] if (root/"dictionary.txt").exists() else [])
    sums = root / "SHA256SUMS.txt"
    sums.write_text("".join(f"{digest(x.read_bytes())}  {x.name}\n" for x in files), encoding="ascii")
    with zipfile.ZipFile(root / "REPORT_BUNDLE.zip", "x", compression=zipfile.ZIP_DEFLATED) as z:
        for x in files + [sums]:
            z.write(x, x.name)
    print("Evidence:", root / "REPORT_BUNDLE.zip")


def self_test():
    from tempfile import TemporaryDirectory
    assert allowed(URL)
    assert not allowed("http://www.modelscope.cn/a")
    assert not allowed("https://www.modelscope.cn.evil.test/a")
    assert not allowed("https://user@www.modelscope.cn/a")
    with TemporaryDirectory() as tmp:
        p = Path(tmp)/"test"
        p.write_bytes(b"fixture")
        assert pinned_bytes(p, digest(b"fixture"), 10) == b"fixture"
        try:
            pinned_bytes(p, "0"*64, 10)
        except ValueError:
            pass
        else:
            raise AssertionError("Wrong hash accepted")
        try:
            read_bounded(p, 1)
        except ValueError:
            pass
        else:
            raise AssertionError("Oversize accepted")
    rows = []
    for i in range(16):
        rows.append({"id": str(i), "v5":{"raw":"a", "exact":True,"cer":0,"wer":0},
                     "small":{"raw":"b", "exact":False,"cer":1,"wer":1},
                     "medium":{"raw":"a","exact":True,"cer":0,"wer":0}})
    result = compare(rows)
    assert result["v5"]["exact"] == 16 and result["v5_vs_small"]["oracle_union"] == 16
    assert len(result["v5_vs_small"]["fixed"]) == 16 and not result["v5_vs_medium"]["regressed"]
    from types import SimpleNamespace
    def node(shape, kind="tensor(float)"):
        return SimpleNamespace(name="fixture", shape=shape, type=kind)
    validate_io([node([1, 3, 48, "W"])], [node([1, "T", 852])])
    validate_io([node(["N", "C", "H", "W"])], [node(["N", "T", "K"])])
    validate_io([node([None, 3, None, None])], [node([None, None, 852])])
    validate_shape([None, "C", "H", "W"], (1, 3, 48, 640), "dynamic fixture")
    invalid = (
        lambda: validate_io([node([1, 48, 48, "W"])], [node([1, "T", 852])]),
        lambda: validate_io([node([1, 3, 32, "W"])], [node([1, "T", 852])]),
        lambda: validate_io([node([1, 3, 48, 640], "tensor(int64)")], [node([1, "T", 852])]),
        lambda: validate_io([node([1, 3, 48])], [node([1, "T", 852])]),
        lambda: validate_io([node([1, 3, 48, 640])], [node([1, 852])]),
        lambda: validate_io([node([1, 3, 48, 640]), node([1])], [node([1, "T", 852])]),
        lambda: validate_shape([1, 3, 48, 640], (1, 3, 48, 800), "width"),
        lambda: validate_shape(["X", "X", 48, 640], (1, 3, 48, 640), "symbol"),
        lambda: validate_shape([1, 0, 48, 640], (1, 3, 48, 640), "zero"),
        lambda: validate_shape([1, "T", 852], (1, 50, 900), "classes"),
    )
    for test in invalid:
        try:
            test()
        except ValueError:
            pass
        else:
            raise AssertionError("Invalid metadata accepted")
    print("SELF_TEST PASS: 23 checks (synthetic only; actual OCR NOT_RUN)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--plan", action="store_true")
    modes.add_argument("--acquire", action="store_true")
    modes.add_argument("--run", action="store_true")
    modes.add_argument("--self-test", action="store_true")
    parser.add_argument("--archive", type=Path)
    args = parser.parse_args()
    if args.self_test:
        self_test()
        return 0
    if sys.platform != "win32":
        parser.error("Actual trial targets Windows")
    model = ROOT / "models" / "ppocrv5-cyrillic" / MODEL_NAME
    try:
        archive = locate(HIST, args.archive)
    except (OSError, ValueError) as exc:
        print("BLOCKED:", exc)
        return 1
    if args.plan:
        print(json.dumps({"stage":"LAB01-R03-A", "archive":str(archive),
                         "archive_sha256":PARENT_PIN, "model":str(model),
                         "model_status":"PIN_MATCH" if model.exists() and pinned_bytes(model,PIN,MODEL_CAP) else "MISSING",
                         "source":URL, "expected_sha256":PIN, "download_limit_bytes":MODEL_CAP,
                         "network":"NOT_USED", "inference":"NOT_RUN"}, indent=2))
        return 0
    if args.acquire:
        try:
            print(json.dumps(acquire(model), indent=2))
        except (OSError, ValueError) as exc:
            print("ACQUISITION_BLOCKED:", exc)
            return 1
        return 0
    report = {"stage":"LAB01-R03-A", "status":"BLOCKED", "scope":"KNOWN_CROPS_NOT_HOLDOUT",
              "created_utc":datetime.now(timezone.utc).isoformat(), "model_source":URL,
              "registry":REGISTRY, "model_sha256":PIN, "parent_sha256":PARENT_PIN,
              "script_sha256":digest(Path(__file__).read_bytes()), "rows":[],
              "llm_calls":0, "network_calls_by_inference_script":0, "os_network_isolation":"NOT_VERIFIED",
              "energy":"NOT_MEASURED", "qualification":"NOT_PERFORMED", "production_kb":"BLOCKED"}
    out = ROOT / "evidence" / ("ppocrv5-" + datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid4().hex[:8])
    out.mkdir(parents=True, exist_ok=False)
    t = time.perf_counter()
    try:
        run_trial(model, archive, report, out)
        report["status"] = "COMPLETE_REVIEW_REQUIRED"
    except Exception as exc:
        report["error"] = f"{type(exc).__name__}: {exc}"
        if "model_io" in report:
            print("MODEL_IO:", json.dumps(report["model_io"], ensure_ascii=False))
    report["wall_seconds_excluding_report_write"] = time.perf_counter()-t
    save_report(report, out)
    print(report["status"], report.get("summary", report.get("error")))
    return 0 if report["status"] == "COMPLETE_REVIEW_REQUIRED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
