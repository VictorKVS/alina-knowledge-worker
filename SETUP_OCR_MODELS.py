"""DR-09.12B: acquire pinned Cyrillic recognition models; CPU load only.

No OCR, no document inputs, no installation or production configuration changes.
Source: https://huggingface.co/metrika-labs/PP-OCRv6_medium_rec_cyrillic_onnx
Source: https://huggingface.co/metrika-labs/PP-OCRv6_small_rec_cyrillic_onnx
"""
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import sys
import time
from datetime import datetime, timezone
from urllib.parse import urlparse
from uuid import uuid4

LAB = Path(r"F:\ALINA-OCR-LAB")
PINS = {
    "medium": ("metrika-labs/PP-OCRv6_medium_rec_cyrillic_onnx",
               "ec1ce04049f2ef20125e9d0b2f38177b2a87d79e",
               "7783d40db0a9a09a6c8bdd35bc707132b1308d6ad03e03e5ec174b8c14ca0920"),
    "small": ("metrika-labs/PP-OCRv6_small_rec_cyrillic_onnx",
              "38d4ce346f2308f392bda631ace4046ad977fb67",
              "2a65cb1e61be839195045783d6d85413374232cbaa7c9713a0c163c0ebf76e53"),
}
FILES = ("inference.onnx", "inference.yml", "LICENSE", "NOTICE", "README.md")


def sha256(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def allowed(url):
    p = urlparse(url)
    host = p.hostname or ""
    return (p.scheme == "https" and not p.username and not p.password
            and p.port in (None, 443)
            and any(host == d or host.endswith("." + d)
                    for d in ("huggingface.co", "hf.co")))


def fetch(session, url, path, limit, expected=None):
    from urllib.parse import urljoin

    tmp = path.with_suffix(path.suffix + ".part")
    try:
        for _ in range(8):
            if not allowed(url):
                raise RuntimeError("Unexpected download destination")
            with session.get(url, stream=True, timeout=(20, 90),
                             allow_redirects=False) as response:
                if response.is_redirect:
                    url = urljoin(url, response.headers["Location"])
                    continue
                response.raise_for_status()
                if response.status_code != 200:
                    raise RuntimeError("Unexpected download status")
                size = 0
                with tmp.open("xb") as f:
                    for block in response.iter_content(chunk_size=1024 * 1024):
                        size += len(block)
                        if size > limit:
                            raise RuntimeError("Download exceeds size limit")
                        f.write(block)
                if size == 0:
                    raise RuntimeError("Empty file")
                break
        else:
            raise RuntimeError("Too many redirects")
        digest = sha256(tmp)
        if expected and digest != expected:
            raise RuntimeError("Pinned SHA256 mismatch: " + path.name)
        tmp.rename(path)
        return {"name": path.name, "bytes": size, "sha256": digest,
                "verification": "PINNED_SHA256" if expected else "REVISION_URL_SHA256_RECORDED"}
    finally:
        if tmp.exists():
            tmp.unlink()


def write_json(path, obj):
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=True) + "\n", encoding="utf-8")


def main():
    if os.name != "nt" or Path(sys.prefix).resolve() != (LAB / ".venv").resolve():
        print("BLOCKED: run with F:\\ALINA-OCR-LAB\\.venv\\Scripts\\python.exe")
        return 1
    run = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid4().hex[:8]
    root = LAB / "evidence" / run
    root.mkdir(parents=True, exist_ok=False)
    report = {"stage": "DR-09.12B", "status": "BLOCKED", "run_id": run,
              "python": sys.version, "script_sha256": sha256(Path(__file__)),
              "inference": "NOT_RUN", "ocr": "NOT_RUN", "qualification": "NOT_PERFORMED",
              "production_kb": "BLOCKED", "models": {}}
    try:
        import requests
        import onnxruntime as ort

        versions = {p: importlib.metadata.version(p) for p in ("rapidocr", "onnxruntime")}
        report["versions"] = versions
        if versions != {"rapidocr": "3.10.1", "onnxruntime": "1.32.0"}:
            raise RuntimeError("DR-09.12A version mismatch")
        if "CPUExecutionProvider" not in ort.get_available_providers():
            raise RuntimeError("CPU provider unavailable")
        with requests.Session() as session:
            session.trust_env = False
            for name, (repo, revision, digest) in PINS.items():
                dest = root / name
                dest.mkdir()
                entry = {"repo": repo, "revision": revision, "expected_model_sha256": digest,
                         "artifacts": [], "load": "NOT_RUN"}
                report["models"][name] = entry
                for file in FILES:
                    url = f"https://huggingface.co/{repo}/resolve/{revision}/{file}"
                    print(f"Downloading {name}/{file}", flush=True)
                    item = fetch(session, url, dest / file,
                                 150_000_000 if file == "inference.onnx" else 1_000_000,
                                 digest if file == "inference.onnx" else None)
                    item["source"] = url
                    entry["artifacts"].append(item)
                write_json(root / "MODEL_PREFLIGHT.json", report)
        # No network requests in the load phase. No RapidOCR auto-download.
        for name, entry in report["models"].items():
            model = root / name / "inference.onnx"
            options = ort.SessionOptions()
            options.intra_op_num_threads = 2
            options.inter_op_num_threads = 1
            if sha256(model) != entry["expected_model_sha256"]:
                raise RuntimeError("Model changed before session load")
            start = time.perf_counter()
            # Bytes, not path: no implicit relative external tensor file lookup.
            session_cpu = ort.InferenceSession(model.read_bytes(), sess_options=options,
                                               providers=["CPUExecutionProvider"])
            if session_cpu.get_providers() != ["CPUExecutionProvider"]:
                raise RuntimeError("Unexpected execution providers")
            entry["providers"] = session_cpu.get_providers()
            entry["inputs"] = [{"name": t.name, "shape": t.shape, "type": t.type}
                               for t in session_cpu.get_inputs()]
            entry["outputs"] = [{"name": t.name, "shape": t.shape, "type": t.type}
                                for t in session_cpu.get_outputs()]
            entry["metadata_keys"] = sorted(session_cpu.get_modelmeta().custom_metadata_map)
            entry["load_seconds"] = round(time.perf_counter() - start, 6)
            entry["load"] = "CPU_SESSION_LOAD_PASS"
            del session_cpu
            write_json(root / "MODEL_PREFLIGHT.json", report)
        report["status"] = "MODEL_LOAD_PASS"
    except Exception as exc:
        report["status"] = "FAIL"
        report["error"] = f"{type(exc).__name__}: {exc}"
    finally:
        write_json(root / "MODEL_PREFLIGHT.json", report)
        hashes = [f"{sha256(p)}  {p.relative_to(root).as_posix()}"
                  for p in sorted(root.rglob("*")) if p.is_file()]
        (root / "SHA256SUMS.txt").write_text("\n".join(hashes) + "\n", encoding="utf-8")
        print(json.dumps(report, ensure_ascii=True, indent=2))
        print("Evidence:", root)
        try:
            os.startfile(str(root))
        except OSError:
            pass
    return 0 if report["status"] == "MODEL_LOAD_PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
