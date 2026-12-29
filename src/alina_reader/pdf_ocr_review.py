"""DR-09.07A / DR-FR-09: isolated local PDF OCR human-review pilot.

Inputs: completed local Reader job, PDF snapshot and OCR candidate receipt.
Outputs: page images, editable page text, separate human-attestation record.
No web endpoints, KB handoff, automatic correction or OCR accuracy claim.
Local trusted operator only; hashes detect accidental changes, not malicious
operators with write access to all files. DR-DEF-009-01 remains open.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
import os
from pathlib import Path
import shutil
import sys
import tempfile
from datetime import datetime, timezone

from .core import BAD_CONTROL, MAX_BYTES, MAX_CHARS, MAX_RESULT_BYTES, ReaderError, canonical_bytes, sha256_file
from .ocr import raster_pages, verify_ocr, check_pixels, MAX_TOTAL_PIXELS
from .pdf_mixed import SCOPE as MIXED_SCOPE, classify, verify_mixed
from .pdf_regions import SCOPE as REGION_SCOPE, region_raster, verify_regions

SCHEMA = "alina.reader.pdf-ocr-review.v0.1"
MIXED_SCHEMA = "alina.reader.pdf-ocr-review.v0.2"
REGION_SCHEMA = "alina.reader.pdf-ocr-review.v0.3"
LIMIT_PNG = 80 * 1024 * 1024


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def require(ok):
    if not ok:
        raise ReaderError("OCR_REVIEW_INVALID", review=True)


def bounded(path, limit):
    require(path.is_file() and not path.is_symlink())
    with path.open("rb") as f:
        raw = f.read(limit + 1)
    require(len(raw) <= limit)
    return raw


def json_file(path, limit=MAX_RESULT_BYTES):
    return json.loads(bounded(path, limit))


def write_new(path, raw):
    with path.open("xb") as f:
        f.write(raw)
        f.flush()
        os.fsync(f.fileno())


def load_job(job):
    """Check receipt, source byte digest and existing candidate structure."""
    job = Path(job)
    source = job / "original.bin"
    require(source.is_file() and not source.is_symlink() and 0 < source.stat().st_size <= MAX_BYTES)
    meta = json_file(job / "run.json")
    receipt = json_file(job / "receipt.json")
    raw = bounded(job / "representation.json", MAX_RESULT_BYTES)
    rep = json.loads(raw)
    payload = rep["extraction"]
    sha = sha256_file(source)
    scope = receipt["scope"]
    expected_kind = {"OCR_CANDIDATE_ONLY": "ocr_candidates", MIXED_SCOPE: "mixed_pdf_candidates", REGION_SCOPE: "region_pdf_candidates"}.get(scope)
    require(expected_kind is not None and meta["gate"] == "READY" and meta["coverage_kind"] == expected_kind
            and meta["receipt"] == receipt and receipt["gate"] == "READY"
            and receipt["run_id"] == meta["run_id"]
            and receipt["representation_id"] == rep["representation_id"]
            and receipt["source_sha256"] == meta["source_sha256"] == sha
            and receipt["representation_sha256"] == digest(raw)
            and rep["quality"]["scope"] == scope
            and payload["format"] == "pdf")
    # Structural validation only; this does NOT repeat OCR.
    if scope in (MIXED_SCOPE, REGION_SCOPE):
        require(meta.get("knowledge_handoff") == "BLOCKED" and rep["quality"].get("knowledge_handoff") == "BLOCKED"
                and rep["quality"].get("recognition_accuracy") == "NOT_ASSESSED")
        verify = verify_mixed if scope == MIXED_SCOPE else verify_regions
        verify(source, payload, payload, sha, MAX_CHARS)
    else:
        verify_ocr(source, payload, payload, sha, MAX_CHARS)
    return source, payload, receipt


def mixed_review_rasters(source, payload):
    """Render every original physical page for human comparison, never OCR again."""
    routes, _ = classify(source)
    require(len(routes) == payload["page_count"])
    for n, (route, text) in enumerate(routes, 1):
        p = payload["pages"][n - 1]
        require(p["route"] == route)
        if route == "TEXT_LAYER":
            require(digest(text.encode("utf-8")) == p["text_sha256"])
    try:
        import pypdfium2 as pdfium
        pdf = pdfium.PdfDocument(str(source))
        try:
            require(len(pdf) == len(routes))
            total = 0
            for i, (route, _) in enumerate(routes):
                page = pdf[i]
                try:
                    w, h = page.get_size()
                    require(math.isfinite(w) and math.isfinite(h))
                    pw, ph = math.ceil(w * 3), math.ceil(h * 3)
                    check_pixels(pw, ph)
                    total += pw * ph
                    require(total <= MAX_TOTAL_PIXELS)
                    bitmap = page.render(scale=3)
                    try:
                        image = bitmap.to_pil().convert("RGB")
                        try:
                            require(image.size == (pw, ph))
                            yield image
                        finally:
                            image.close()
                    finally:
                        bitmap.close()
                finally:
                    page.close()
        finally:
            pdf.close()
    except ReaderError:
        raise
    except Exception:
        raise ReaderError("OCR_REVIEW_INVALID", review=True) from None


def page_material(job):
    source, payload, receipt = load_job(job)
    sha = receipt["source_sha256"]
    blocks = payload["blocks"]
    pages = []
    if receipt["scope"] == REGION_SCOPE:
        # Recompute geometry and digital text from the immutable source, never OCR again.
        with region_raster(source) as (text, _, box, image):
            n = payload["digital_blocks"]
            require(text == "".join(b["raw_text"] for b in blocks[:n]))
            require(box == payload["region_bbox_pixels"] and image.size == (payload["width"], payload["height"]))
            out = io.BytesIO()
            image.save(out, format="PNG")
            png = out.getvalue()
            require(len(png) <= LIMIT_PNG and image.width * image.height <= MAX_TOTAL_PIXELS)
            digital = text.encode("utf-8")
            draft = "".join(b["raw_text"] for b in blocks[n:]).encode("utf-8")
            p = {"page": 1, "route": "TEXT_LAYER_PLUS_OCR_REGION", "image": "page-001.png",
                 "draft": "page-001-region-draft.txt", "review": "page-001-region-review.txt",
                 "digital": "page-001-digital.txt", "digital_sha256": digest(digital),
                 "region_bbox_pixels": box, "image_sha256": digest(png),
                 "draft_sha256": digest(draft), "width": image.width, "height": image.height}
            yield p, png, draft, receipt, digital
        require(sha256_file(source) == sha)
        return
    mixed = receipt["scope"] == MIXED_SCOPE
    rasters = mixed_review_rasters(source, payload) if mixed else raster_pages(source, "pdf")
    for n, image in enumerate(rasters, 1):
        try:
            require(n <= payload["page_count"])
            p = payload["pages"][n - 1]
            if not mixed or p["route"] == "OCR_CANDIDATE":
                require(image.size == (p["width"], p["height"]))
            w, h = image.size
            out = io.BytesIO()
            image.save(out, format="PNG")
            png = out.getvalue()
            require(len(png) <= LIMIT_PNG)
            draft = "".join(b["raw_text"] for b in blocks if b["locator"]["page"] == n).encode("utf-8")
            name = f"page-{n:03d}"
            pages.append({"page": n, "image": name + ".png", "draft": name + "-draft.txt",
                          "review": name + "-review.txt", "image_sha256": digest(png),
                          "draft_sha256": digest(draft), "width": w, "height": h})
            if mixed:
                pages[-1]["route"] = p["route"]
            yield pages[-1], png, draft, receipt, None
        finally:
            image.close()
    require(len(pages) == payload["page_count"] and sha256_file(source) == sha)


def manifest(receipt, pages):
    scope = receipt["scope"]
    m = {"schema": {MIXED_SCOPE: MIXED_SCHEMA, REGION_SCOPE: REGION_SCHEMA}.get(scope, SCHEMA), "status": "REVIEW_REQUIRED", "run_id": receipt["run_id"],
            "source_sha256": receipt["source_sha256"],
            "representation_sha256": receipt["representation_sha256"],
            "pages": pages, "knowledge_handoff": "BLOCKED"}
    if scope in (MIXED_SCOPE, REGION_SCOPE):
        m["source_scope"] = scope
    return m


def prepare(job, out):
    out = Path(out)
    require(not out.exists() and not out.is_symlink())
    require(out.parent.is_dir())
    require(not out.resolve().is_relative_to(Path(job).resolve()))
    staging = Path(tempfile.mkdtemp(prefix=".pdf-review-", dir=out.parent))
    try:
        pages = []
        for p, png, draft, receipt, digital in page_material(job):
            write_new(staging / p["image"], png)
            write_new(staging / p["draft"], draft)
            write_new(staging / p["review"], draft)
            if digital is not None:
                write_new(staging / p["digital"], digital)
            pages.append(p)
        require(bool(pages) and not out.exists())
        m = manifest(receipt, pages)
        write_new(staging / "manifest.json", canonical_bytes(m))
        staging.rename(out)
        return m
    finally:
        if staging.exists():
            shutil.rmtree(staging)


def approve(job, out, confirmed_pages, operator, *, expected_review_sha256=None):
    """Full-page attestation, even if OCR omitted an entire line.
    All pages must be explicitly confirmed; no per-token substitution.
    Original draft is immutable by contract. No automatic knowledge release.
    """
    out = Path(out)
    require(out.is_dir() and not out.is_symlink())
    require(not out.resolve().is_relative_to(Path(job).resolve()))
    require(isinstance(operator, str) and 0 < len(operator.strip()) <= 128 and
            not BAD_CONTROL.search(operator) and not any(c in operator for c in "\r\n"))
    require(not (out / "approval.json").exists())
    m = json_file(out / "manifest.json")
    pages, reviewed = [], []
    chars = 0
    for p, png, draft, receipt, digital in page_material(job):
        require(bounded(out / p["image"], LIMIT_PNG) == png)
        require(bounded(out / p["draft"], MAX_CHARS * 4) == draft)
        if digital is not None:
            require(bounded(out / p["digital"], MAX_CHARS * 4) == digital)
        raw = bounded(out / p["review"], MAX_CHARS * 4)
        if expected_review_sha256 is not None:
            require(expected_review_sha256.get(p["page"]) == digest(raw))
        txt = raw.decode("utf-8-sig", errors="strict")
        require(bool(txt.strip()) and not BAD_CONTROL.search(txt) and "\ufffd" not in txt
                and "\x0c" not in txt)
        chars += len(txt) + (len(digital.decode("utf-8")) if digital is not None else 0)
        require(chars <= MAX_CHARS)
        pages.append(p)
        reviewed.append({"page": p["page"], "image_sha256": p["image_sha256"],
                         "draft_sha256": p["draft_sha256"], "review_file_sha256": digest(raw),
                         "reviewed_text_sha256": digest(txt.encode("utf-8")),
                         "changed": txt.encode("utf-8") != draft, "reviewed_text": txt})
        if receipt["scope"] in (MIXED_SCOPE, REGION_SCOPE):
            reviewed[-1]["route"] = p["route"]
        if digital is not None:
            reviewed[-1].update(region_bbox_pixels=p["region_bbox_pixels"],
                                digital_sha256=p["digital_sha256"], digital_text=digital.decode("utf-8"),
                                reviewed_text_scope="OCR_REGION_ONLY", corrected_line_locators="NOT_ASSIGNED")
    require(bool(pages) and m == manifest(receipt, pages))
    if expected_review_sha256 is not None:
        require(set(expected_review_sha256) == {p["page"] for p in pages})
    require(isinstance(confirmed_pages, list) and all(type(n) is int for n in confirmed_pages)
            and confirmed_pages == [p["page"] for p in pages])
    result = {"schema": m["schema"], "status": "HUMAN_ATTESTED", "run_id": m["run_id"],
              "source_sha256": m["source_sha256"], "representation_sha256": m["representation_sha256"],
              "manifest_sha256": digest(canonical_bytes(m)), "operator_label": operator,
              "attested_at": datetime.now(timezone.utc).isoformat(),
              "attestation": "FULL_PAGE_VISUAL_COMPARISON_DECLARED_BY_OPERATOR",
              "recognition_accuracy": "NOT_ASSESSED", "qualification": "NOT_PERFORMED",
              "knowledge_handoff": "BLOCKED", "pages": reviewed}
    if m["schema"] in (MIXED_SCHEMA, REGION_SCHEMA):
        result["source_scope"] = m["source_scope"]
    if m["schema"] == REGION_SCHEMA:
        result["attestation"] = "FULL_PAGE_AND_OCR_REGION_VISUAL_COMPARISON_DECLARED_BY_OPERATOR"
    # Exclusive publication; never overwrite a prior decision. File contains private text.
    fd, tmp_name = tempfile.mkstemp(prefix=".approval-", dir=out)
    tmp = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(canonical_bytes(result))
            f.flush()
            os.fsync(f.fileno())
        # Atomic no-overwrite publication; fail closed if hard links unsupported.
        os.link(tmp, out / "approval.json")
    finally:
        tmp.unlink(missing_ok=True)
    return result


def main():
    parser = argparse.ArgumentParser(description="Local PDF OCR review; no knowledge release")
    parser.add_argument("action", choices=("prepare", "approve"))
    parser.add_argument("--job", required=True, type=Path)
    parser.add_argument("--out", required=True, type=Path)
    parser.add_argument("--confirm-pages", nargs="+", type=int)
    parser.add_argument("--operator")
    args = parser.parse_args()
    try:
        if args.action == "prepare":
            m = prepare(args.job, args.out)
        else:
            m = approve(args.job, args.out, args.confirm_pages, args.operator)
        print(m["status"], "PAGES:", len(m["pages"]), "KB:", m["knowledge_handoff"])
        return 0
    except (ReaderError, OSError, ValueError, TypeError, KeyError, AttributeError):
        print("OCR_REVIEW_INVALID", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
