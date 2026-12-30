"""DR-09.12E: Small-only isolated preprocessing A/B on the same 16 line rasters.
A: original, B1: remove extra right tensor padding, B2: reduce vertical white margin.
Not a holdout, never qualify; no network/new models/production changes.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import io
import json
import math
import os
from pathlib import Path
import sys
import time
from uuid import uuid4
import zipfile

from SETUP_OCR_MODELS import LAB, PINS, sha256
from RUN_OCR_LINE_PILOT import CASES, FONTS, tensor, dictionary, decode, distance, changes

PARENT_ZIP_SHA = "832baa52e7b2ab91dd4c251eebb0134daa8ed6b62fd3fee5baa4e3485d6820aa"
VARIANTS = ("A", "B1", "B2")


def variants(image):
    import numpy as np
    base = tensor(image)
    # B1 changes only the right-padding width; resized content stays identical.
    width = max(640, math.ceil(48 * image.width / image.height))
    if width > base.shape[-1]:
        raise ValueError("Unexpected baseline padding")
    # B2 changes only crop margins; verify no ink was cut.
    a = np.asarray(image)
    if image.height <= 12 or not (np.all(a[:6] == 255) and np.all(a[-6:] == 255)):
        raise ValueError("Cannot safely trim vertical margins")
    return {"A": base, "B1": np.ascontiguousarray(base[..., :width]),
            "B2": tensor(image.crop((0, 6, image.width, image.height - 6)))}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model-run", required=True)
    p.add_argument("--line-run", required=True)
    args = p.parse_args()
    if os.name != "nt" or Path(sys.prefix).resolve() != (LAB / ".venv").resolve():
        print("BLOCKED: use OCR lab Windows venv")
        return 1
    model_root, line_root = (Path(s).resolve() for s in (args.model_run, args.line_run))
    if any(x.parent != (LAB / "evidence").resolve() for x in (model_root, line_root)):
        print("BLOCKED: use lab evidence folders")
        return 1
    root = LAB / "evidence" / (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid4().hex[:8])
    root.mkdir(parents=True, exist_ok=False)
    report = {"stage": "DR-09.12E", "scope": "SAME_16_SYNTHETIC_LINE_CROPS_NOT_HOLDOUT",
              "status": "BLOCKED", "rows": [], "summary": {},
              "production_kb": "BLOCKED", "qualification": "NOT_PERFORMED",
              "script_sha256": sha256(Path(__file__))}
    try:
        import importlib.metadata
        import numpy as np
        import onnxruntime as ort
        from PIL import Image
        versions = {n: importlib.metadata.version(n) for n in ("rapidocr", "onnxruntime", "numpy", "opencv-python-headless", "Pillow")}
        report["versions"] = versions
        if versions["rapidocr"] != "3.10.1" or versions["onnxruntime"] != "1.32.0":
            raise ValueError("Version mismatch")
        archive = line_root / "REPORT_BUNDLE.zip"
        report["parent_zip_sha256"] = sha256(archive)
        if report["parent_zip_sha256"] != PARENT_ZIP_SHA:
            raise ValueError("Parent ZIP differs from independently checked archive")
        with zipfile.ZipFile(archive) as z:
            if z.testzip() is not None:
                raise ValueError("ZIP CRC mismatch")
            parent = json.loads(z.read("REPORT.json"))
            if parent["stage"] != "DR-09.12C" or parent["status"] != "FAIL_LINE_PILOT":
                raise ValueError("Unexpected parent report")
            expected = {f"{c}-{Path(f).stem}": t for c,t in CASES for f in FONTS}
            fixtures = {x["id"]: x for x in parent["cases"]}
            previous = {x["id"]: x for x in parent["rows"] if x["model"] == "small"}
            if len(fixtures) != 16 or set(fixtures) != set(expected) or set(previous) != set(expected):
                raise ValueError("Unexpected parent fixtures")
            inputs = []
            for name, reference in expected.items():
                fixture = fixtures[name]
                blob = z.read("inputs/" + name + ".png")
                if fixture["reference"] != reference or hashlib.sha256(blob).hexdigest() != fixture["png_sha256"]:
                    raise ValueError("Parent input mismatch")
                with Image.open(io.BytesIO(blob)) as im:
                    rgb = im.convert("RGB")
                data = variants(rgb)
                if hashlib.sha256(data["A"].tobytes()).hexdigest() != fixture["tensor_sha256"]:
                    raise ValueError("Baseline tensor differs: " + name)
                inputs.append((name, reference, fixture["png_sha256"], data))
            parent_dictionary = z.read("small-dictionary.txt")
        _, revision, digest = PINS["small"]
        if parent["models"]["small"]["revision"] != revision or parent["models"]["small"]["model_sha256"] != digest:
            raise ValueError("Model pin differs")
        model = (model_root / "small" / "inference.onnx").read_bytes()
        if hashlib.sha256(model).hexdigest() != digest:
            raise ValueError("Weight SHA mismatch")
        report["model_sha256"] = digest
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = 2
        opts.inter_op_num_threads = 1
        sess = ort.InferenceSession(model, sess_options=opts, providers=["CPUExecutionProvider"])
        del model
        if sess.get_providers() != ["CPUExecutionProvider"]:
            raise ValueError("Unexpected execution providers")
        report["providers"] = sess.get_providers()
        raw = sess.get_modelmeta().custom_metadata_map["character"]
        if raw.encode("utf-8") != parent_dictionary:
            raise ValueError("Dictionary differs")
        chars = dictionary(raw, 852)
        for variant in VARIANTS:
            for name, reference, png_sha, data in inputs:
                sample = data[variant]
                start = time.perf_counter()
                output = sess.run(None, {sess.get_inputs()[0].name: sample})[0]
                elapsed = time.perf_counter() - start
                if output.ndim != 3 or output.shape[0] != 1 or output.shape[-1] != len(chars) or not np.isfinite(output).all():
                    raise ValueError("Unexpected output")
                ids = output[0].argmax(axis=-1)
                actual = decode(ids, chars)
                # Raw top-two scores per frame; not calibrated probabilities.
                scores = np.take_along_axis(output[0], np.argsort(output[0], axis=-1)[:, -2:], axis=-1)
                order = np.argsort(output[0], axis=-1)[:, -2:]
                row = {"variant": variant, "id": name, "png_sha256": png_sha,
                       "tensor_sha256": hashlib.sha256(sample.tobytes()).hexdigest(), "shape": list(sample.shape),
                       "reference": reference, "actual": actual, "exact": actual == reference,
                       "cer": distance(reference, actual) / len(reference),
                       "wer": distance(reference.split(), actual.split()) / len(reference.split()),
                       "changes": changes(reference, actual), "inference_seconds": round(elapsed, 6),
                       "frame_top2_ids": order.tolist(), "frame_top2_raw_scores": scores.tolist()}
                report["rows"].append(row)
                print(variant, name, "PASS" if row["exact"] else "FAIL", flush=True)
            if variant == "A":
                if any(r["actual"] != previous[r["id"]]["actual"] for r in report["rows"]):
                    raise ValueError("Baseline output not reproducible; B1/B2 blocked")
        baseline = {r["id"]: r for r in report["rows"] if r["variant"] == "A"}
        for variant in VARIANTS:
            rows = [r for r in report["rows"] if r["variant"] == variant]
            report["summary"][variant] = {
                "exact": sum(r["exact"] for r in rows), "total": len(rows),
                "cer": sum(r["cer"] for r in rows) / len(rows),
                "wer": sum(r["wer"] for r in rows) / len(rows),
                "fixed": [r["id"] for r in rows if r["exact"] and not baseline[r["id"]]["exact"]],
                "regressed": [r["id"] for r in rows if not r["exact"] and baseline[r["id"]]["exact"]],
                "seconds": sum(r["inference_seconds"] for r in rows)}
        report["status"] = "COMPLETE_REVIEW_REQUIRED"
    except Exception as exc:
        report["status"] = "BLOCKED"
        report["error"] = f"{type(exc).__name__}: {exc}"
    finally:
        path = root / "REPORT.json"
        path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        sums = root / "SHA256SUMS.txt"
        sums.write_text(f"{sha256(path)}  REPORT.json\n", encoding="utf-8")
        with zipfile.ZipFile(root / "REPORT_BUNDLE.zip", "w", zipfile.ZIP_DEFLATED) as z:
            z.write(path, "REPORT.json")
            z.write(sums, "SHA256SUMS.txt")
        print(json.dumps({"status": report["status"], "summary": report["summary"], "error": report.get("error")}, ensure_ascii=True, indent=2))
        print("Evidence:", root)
        try:
            os.startfile(str(root))
        except OSError:
            pass
    return 0 if report["status"] == "COMPLETE_REVIEW_REQUIRED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
