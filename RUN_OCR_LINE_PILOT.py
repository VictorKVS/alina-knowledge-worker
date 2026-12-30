"""DR-09.12C: isolated recognition-only pilot, not PDF/page OCR.
Pinned ONNX weights, publisher resize recipe, CTC, CPU, synthetic lines only.
No network, package install, model auto-download, correction or production changes.
References: https://github.com/RapidAI/RapidOCR/blob/main/python/rapidocr/ch_ppocr_rec/main.py
https://github.com/RapidAI/RapidOCR/blob/main/python/rapidocr/ch_ppocr_rec/utils.py
"""
import argparse
from datetime import datetime, timezone
from difflib import SequenceMatcher
import hashlib
import importlib.metadata
import json
import math
import os
from pathlib import Path
import sys
import time
from uuid import uuid4
import zipfile

from SETUP_OCR_MODELS import LAB, PINS, sha256

CASES = (
    ("CYR", "Акт проверки оборудования № 017-2026"),
    ("MIXED", "Код AB-007; серия АБ-009; C-17; С-18"),
    ("NUM", "Сумма 001 234,50 руб. НДС 20%"),
    ("DATE", "30.12.2026; 08:05; 000019; 12,05"),
    ("MATH", "12 × 3 = 36; 48 ÷ 6 = 8; −5 + 2 = −3"),
    ("SYMBOL", "S5 $50; l1 I1; CС; ОO0; № 001"),
    ("REPEAT", "масса 11,00 кг; ООО; 100001; 2026"),
    ("LITERAL", "Не исправлять текст: x = 007; C = С."),
)
FONTS = ("arial.ttf", "times.ttf")


def distance(a, b):
    row = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        next_row = [i]
        for j, y in enumerate(b, 1):
            next_row.append(min(row[j] + 1, next_row[-1] + 1, row[j - 1] + (x != y)))
        row = next_row
    return row[-1]


def decode(indices, characters):
    result = []
    previous = None
    for index in indices:
        index = int(index)
        if not 0 <= index < len(characters):
            raise ValueError("CTC index out of range")
        if index != 0 and index != previous:
            result.append(characters[index])
        previous = index
    return "".join(result)


def dictionary(raw, classes):
    chars = raw.splitlines()
    # RapidOCR convention: prepend CTC blank, append space.
    if len(chars) + 2 != classes or "" in chars or " " in chars:
        raise ValueError(f"Dictionary convention mismatch: {len(chars)} + 2 != {classes}, or empty/space entry")
    return ["<CTC_BLANK>"] + chars + [" "]


def render(text, font):
    from PIL import Image, ImageDraw
    l, t, r, b = font.getbbox(text)
    im = Image.new("RGB", (r - l + 16, b - t + 16), "white")
    ImageDraw.Draw(im).text((8 - l, 8 - t), text, font=font, fill="black")
    return im


def tensor(im):
    import cv2
    import numpy as np
    # Publisher recipe: target ratio >=640/48 and 1.5 * crop ratio.
    h, w = im.height, im.width
    actual_width = math.ceil(48 * w / h)
    padded_width = int(48 * max(640 / 48, 1.5 * w / h))
    if actual_width > padded_width or padded_width > 4096:
        raise ValueError("Unexpected recognition width")
    # Grayscale text rendered in RGB: channels identical. Convert to BGR explicitly.
    bgr = cv2.cvtColor(np.asarray(im), cv2.COLOR_RGB2BGR)
    resized = cv2.resize(bgr, (actual_width, 48), interpolation=cv2.INTER_LINEAR)
    image = (resized.astype(np.float32).transpose(2, 0, 1) / 255.0 - 0.5) / 0.5
    output = np.zeros((1, 3, 48, padded_width), dtype=np.float32)
    output[0, :, :, :actual_width] = image
    return output


def changes(expected, actual):
    return [{"op": op, "reference": expected[i:j], "actual": actual[k:l],
             "reference_codepoints": [f"U+{ord(c):04X}" for c in expected[i:j]],
             "actual_codepoints": [f"U+{ord(c):04X}" for c in actual[k:l]]}
            for op, i, j, k, l in SequenceMatcher(None, expected, actual, autojunk=False).get_opcodes()
            if op != "equal"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--model-run", required=True, help="DR-09.12B evidence folder")
    args = parser.parse_args()
    if os.name != "nt" or Path(sys.prefix).resolve() != (LAB / ".venv").resolve():
        print("BLOCKED: use the OCR lab venv on Windows")
        return 1
    model_root = Path(args.model_run).resolve()
    if model_root.parent != (LAB / "evidence").resolve():
        print("BLOCKED: model-run must be a direct child of lab evidence")
        return 1
    root = LAB / "evidence" / (datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid4().hex[:8])
    root.mkdir(parents=True, exist_ok=False)
    report = {"stage": "DR-09.12C", "scope": "SYNTHETIC_KNOWN_LINE_CROPS_ONLY",
              "status": "BLOCKED", "model_run": str(model_root), "qualification": "NOT_PERFORMED",
              "production_kb": "BLOCKED", "script_sha256": sha256(Path(__file__)),
              "cases": [], "models": {}, "rows": []}
    try:
        import numpy as np
        import onnxruntime as ort
        from PIL import ImageFont
        report["versions"] = {p: importlib.metadata.version(p) for p in
                              ("rapidocr", "onnxruntime", "numpy", "opencv-python-headless", "Pillow")}
        if report["versions"]["rapidocr"] != "3.10.1" or report["versions"]["onnxruntime"] != "1.32.0":
            raise ValueError("Version mismatch")
        if "CPUExecutionProvider" not in ort.get_available_providers():
            raise ValueError("CPU provider unavailable")
        preflight = model_root / "MODEL_PREFLIGHT.json"
        report["parent_preflight_sha256"] = sha256(preflight)
        parent = json.loads(preflight.read_text(encoding="utf-8"))
        if parent.get("status") != "MODEL_LOAD_PASS":
            raise ValueError("Parent model load did not pass")
        # Validate both model artifacts before any inference.
        for name, (_, revision, digest) in PINS.items():
            entry = parent["models"][name]
            if entry["revision"] != revision or entry["load"] != "CPU_SESSION_LOAD_PASS":
                raise ValueError(f"Parent model provenance mismatch: {name}")
            if sha256(model_root / name / "inference.onnx") != digest:
                raise ValueError(f"Pinned weight SHA256 mismatch: {name}")
        inputs = root / "inputs"
        inputs.mkdir()
        images = []
        for font_name in FONTS:
            path = Path(os.environ["WINDIR"]) / "Fonts" / font_name
            font = ImageFont.truetype(str(path), 32)
            for case, expected in CASES:
                name = f"{case}-{path.stem}"
                image = render(expected, font)
                file = inputs / (name + ".png")
                image.save(file)
                data = tensor(image)
                fixture = {"id": name, "reference": expected, "font": font_name,
                           "font_sha256": sha256(path), "png_sha256": sha256(file),
                           "tensor_sha256": hashlib.sha256(data.tobytes()).hexdigest(),
                           "tensor_shape": list(data.shape)}
                report["cases"].append(fixture)
                images.append((fixture, data))
        for name, (_, revision, digest) in PINS.items():
            entry = {"revision": revision, "model_sha256": digest, "status": "NOT_RUN"}
            report["models"][name] = entry
            try:
                opts = ort.SessionOptions()
                opts.intra_op_num_threads = 2
                opts.inter_op_num_threads = 1
                model_bytes = (model_root / name / "inference.onnx").read_bytes()
                if hashlib.sha256(model_bytes).hexdigest() != digest:
                    raise ValueError("Model changed before session load")
                session = ort.InferenceSession(model_bytes, sess_options=opts, providers=["CPUExecutionProvider"])
                del model_bytes
                if session.get_providers() != ["CPUExecutionProvider"]:
                    raise ValueError("Unexpected provider")
                ins, outs = session.get_inputs(), session.get_outputs()
                if len(ins) != 1 or len(outs) != 1 or ins[0].shape[1:3] != [3, 48] or outs[0].shape[-1] != 852:
                    raise ValueError("Unexpected model I/O contract")
                raw = session.get_modelmeta().custom_metadata_map["character"]
                (root / f"{name}-dictionary.txt").write_bytes(raw.encode("utf-8"))
                entry["dictionary_raw_sha256"] = hashlib.sha256(raw.encode("utf-8")).hexdigest()
                entry["dictionary_raw_line_count"] = len(raw.splitlines())
                chars = dictionary(raw, outs[0].shape[-1])
                entry["classes"] = len(chars)
                entry["providers"] = session.get_providers()
                alphabet = set("".join(chars[1:]))
                entry["missing_reference_characters"] = sorted(set("".join(x["reference"] for x, _ in images)) - alphabet)
                for fixture, data in images:
                    start = time.perf_counter()
                    output = session.run(None, {ins[0].name: data})[0]
                    elapsed = time.perf_counter() - start
                    if output.ndim != 3 or output.shape[0] != 1 or output.shape[-1] != len(chars) or not np.isfinite(output).all():
                        raise ValueError("Unexpected/nonfinite output")
                    actual = decode(output[0].argmax(axis=-1), chars)
                    expected = fixture["reference"]
                    row = {"model": name, "id": fixture["id"], "actual": actual,
                           "exact": actual == expected, "cer": distance(expected, actual) / len(expected),
                           "wer": distance(expected.split(), actual.split()) / len(expected.split()),
                           "inference_seconds": round(elapsed, 6), "changes": changes(expected, actual)}
                    report["rows"].append(row)
                    print(name, fixture["id"], "PASS" if row["exact"] else "FAIL", flush=True)
                entry["status"] = "COMPLETE"
                del session
            except Exception as exc:
                entry["status"] = "ERROR"
                entry["error"] = f"{type(exc).__name__}: {exc}"
        report["candidates"] = []
        for name, entry in report["models"].items():
            rows = [r for r in report["rows"] if r["model"] == name]
            entry["exact_count"] = sum(r["exact"] for r in rows)
            entry["total_expected"] = len(images)
            if rows:
                entry["macro_cer"] = sum(r["cer"] for r in rows) / len(rows)
                entry["macro_wer"] = sum(r["wer"] for r in rows) / len(rows)
                entry["total_inference_seconds"] = sum(r["inference_seconds"] for r in rows)
            if entry["status"] == "COMPLETE" and len(rows) == len(images) and all(r["exact"] for r in rows):
                report["candidates"].append(name)
        report["status"] = ("PASS_LINE_PILOT" if report["candidates"] else "FAIL_LINE_PILOT") if all(
            e["status"] == "COMPLETE" for e in report["models"].values()) else "INCOMPLETE"
    except Exception as exc:
        report["error"] = f"{type(exc).__name__}: {exc}"
    finally:
        (root / "REPORT.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
        lines = [f"# DR-09.12C: {report['status']}", "", "Synthetic known line crops only; no PDF detection or qualification.", "",
                 "| Model | Status | Exact/expected | CER | WER | Inference seconds |",
                 "|---|---|---|---|---|---|"]
        for name, entry in report["models"].items():
            lines.append(f"| {name} | {entry.get('status')} | {entry.get('exact_count', 0)}/{entry.get('total_expected', 16)} | {entry.get('macro_cer', '-')} | {entry.get('macro_wer', '-')} | {entry.get('total_inference_seconds', '-')} |")
        for name, entry in report["models"].items():
            if "error" in entry:
                lines.append(f"\n{name}: {entry['error']}")
        if "error" in report:
            lines.append(report["error"])
        (root / "REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        files = sorted(p for p in root.rglob("*") if p.is_file())
        sums = root / "SHA256SUMS.txt"
        sums.write_text("\n".join(f"{sha256(p)}  {p.relative_to(root).as_posix()}" for p in files) + "\n", encoding="utf-8")
        with zipfile.ZipFile(root / "REPORT_BUNDLE.zip", "w", zipfile.ZIP_DEFLATED) as z:
            for p in files + [sums]:
                z.write(p, p.relative_to(root).as_posix())
        print("\n".join(lines))
        print("Evidence:", root)
        try:
            os.startfile(str(root))
        except OSError:
            pass
    return 0 if report["status"] == "PASS_LINE_PILOT" else 1


if __name__ == "__main__":
    raise SystemExit(main())
