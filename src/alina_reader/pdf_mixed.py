"""DR-07.01 / DR-09 — bounded mixed-page PDF pilot.

Only documents with both separate text-layer pages and single-image scan
pages. Same-page text+image, blank pages, forms and active content refused.
OCR is a candidate; no semantic verification or knowledge release.
"""
from __future__ import annotations

import hashlib
import math
from pathlib import Path

from . import ocr
from .core import BAD_CONTROL, BLOCK_CHARS, MAX_BYTES, MAX_CHARS, ReaderError, line_count, sha256_file
from .pdf_text import MAX_PAGE_CONTENT_BYTES, MAX_TOTAL_CONTENT_BYTES, check_header, page_blocks

ENCODING = "PDF_MIXED_CANDIDATE"
SCOPE = "MIXED_PDF_OCR_CANDIDATE_ONLY"
# Keep the existing OCR pilot limit for the entire mixed document.
MAX_PAGES = ocr.MAX_PAGES


def reject(code="PDF_OCR_REQUIRED"):
    raise ReaderError(code, review=True)


def classify(path, max_chars=MAX_CHARS):
    """Classify all pages before rendering; run in the bounded worker."""
    check_header(path)
    try:
        from pypdf import PdfReader, __version__
        from pypdf.generic import ContentStream
    except ImportError:
        reject("PDF_DEPENDENCY_MISSING")
    try:
        with path.open("rb") as stream:
            doc = PdfReader(stream, strict=True)
            if doc.is_encrypted:
                reject("PDF_ENCRYPTED")
            root = doc.trailer["/Root"]
            if any(k in root for k in ("/OpenAction", "/AA", "/AcroForm", "/Names", "/Perms", "/Collection")):
                reject("PDF_COMPLEX_CONTENT")
            if not 1 <= len(doc.pages) <= MAX_PAGES:
                reject("LIMIT_EXCEEDED")
            routes = []
            decoded_total = digital_chars = 0
            for page in doc.pages:
                if any(k in page for k in ("/Annots", "/AA")):
                    reject("PDF_COMPLEX_CONTENT")
                contents = page.get_contents()
                if contents is None:
                    reject()
                length = len(contents.get_data())
                decoded_total += length
                if length > MAX_PAGE_CONTENT_BYTES or decoded_total > MAX_TOTAL_CONTENT_BYTES:
                    reject("LIMIT_EXCEEDED")
                ops = ContentStream(contents, doc).operations
                if any(op == b"INLINE IMAGE" for _, op in ops):
                    reject()
                draws = [args for args, op in ops if op == b"Do"]
                text = page.extract_text(extraction_mode="plain")
                if not isinstance(text, str) or BAD_CONTROL.search(text) or "\ufffd" in text:
                    reject("PDF_TEXT_INVALID")
                if not draws:
                    if not text.strip():
                        reject()
                    digital_chars += len(text)
                    if digital_chars > max_chars:
                        reject("LIMIT_EXCEEDED")
                    routes.append(("TEXT_LAYER", text))
                else:
                    if text.strip() and len(doc.pages)==1 and len(draws)==1:
                        reject("PDF_REGION_REQUIRED")
                    # Reject combined visible/hidden text and images, forms, and other drawing ops.
                    if text.strip() or len(draws) != 1 or any(
                            op not in (b"q", b"Q", b"cm", b"Do", b"BT", b"ET", b"Tf", b"TL") for _, op in ops):
                        reject()
                    x = page["/Resources"]["/XObject"][draws[0][0]].get_object()
                    if x.get("/Subtype") != "/Image":
                        reject("PDF_COMPLEX_CONTENT")
                    ocr.check_pixels(int(x["/Width"]), int(x["/Height"]))
                    routes.append(("OCR_CANDIDATE", None))
            if {r[0] for r in routes} != {"TEXT_LAYER", "OCR_CANDIDATE"}:
                reject()
            return routes, __version__
    except ReaderError:
        raise
    except Exception:
        reject("PDF_INVALID")


def extract_mixed(path: Path, hint="auto", max_chars=MAX_CHARS):
    if hint != "auto":
        reject("ENCODING_INVALID")
    if not 0 < path.stat().st_size <= MAX_BYTES:
        reject("LIMIT_EXCEEDED")
    sha = sha256_file(path)
    routes, parser_version = classify(path, max_chars)
    try:
        import pypdfium2 as pdfium
        from PIL import Image  # noqa: F401
    except ImportError:
        reject("OCR_DEPENDENCY_MISSING")
    engine = version = None
    blocks, pages = [], []
    chars = lines = pixels = 0
    try:
        pdf = pdfium.PdfDocument(str(path))
        try:
            if len(pdf) != len(routes):
                reject("PDF_INVALID")
            for n, (route, text) in enumerate(routes, 1):
                row = {"page": n, "route": route}
                if route == "TEXT_LAYER":
                    blocks.extend(page_blocks(text, n, len(blocks)))
                    lines += line_count(text)
                else:
                    if engine is None:
                        engine, version = ocr.get_engine()
                    page = pdf[n - 1]
                    try:
                        w, h = page.get_size()
                        if not math.isfinite(w) or not math.isfinite(h):
                            reject("PDF_INVALID")
                        pw, ph = math.ceil(w * 3), math.ceil(h * 3)
                        ocr.check_pixels(pw, ph)
                        pixels += pw * ph
                        if pixels > ocr.MAX_TOTAL_PIXELS:
                            reject("LIMIT_EXCEEDED")
                        bitmap = page.render(scale=3)
                        try:
                            image = bitmap.to_pil().convert("RGB")
                            try:
                                w, h = image.size
                                ocr.check_pixels(w, h)
                                if (w, h) != (pw, ph):
                                    reject("PDF_INVALID")
                                found = ocr.recognize_image(image, engine)
                            finally:
                                image.close()
                        finally:
                            bitmap.close()
                    finally:
                        page.close()
                    if not found:
                        reject("OCR_EMPTY")
                    text = "".join(t for t, _, _ in found)
                    for j, (t, box, conf) in enumerate(found, 1):
                        i = len(blocks) + 1
                        blocks.append({"block_id": f"B{i:06d}", "ordinal": i, "kind": "text",
                                       "method": ocr.METHOD, "method_version": "0.1.0", "raw_text": t,
                                       "locator": {"unit_id": f"P{n:06d}", "page": n, "ocr_line": j,
                                                   "bbox_pixels": box, "image_width": w, "image_height": h,
                                                   "confidence": conf}})
                    lines += len(found)
                    row.update(width=w, height=h)
                chars += len(text)
                if chars > max_chars:
                    reject("LIMIT_EXCEEDED")
                row.update(characters=len(text), text_sha256=hashlib.sha256(text.encode("utf-8")).hexdigest())
                pages.append(row)
        finally:
            pdf.close()
    except ReaderError:
        raise
    except Exception:
        reject("PDF_INVALID")
    if sha256_file(path) != sha:
        reject("PROVENANCE_OR_COVERAGE_INVALID")
    return {"format": "pdf", "encoding": ENCODING, "bom_hex": "", "bytes": path.stat().st_size,
            "input_sha256": sha, "characters": chars, "lines": lines, "page_count": len(pages),
            "pages": pages, "blocks": blocks, "parser_version": parser_version,
            "ocr_engine": "tesseract", "ocr_version": version, "ocr_languages": ocr.LANG, "ocr_psm": 6}


def verify_mixed(path, payload, repeated, expected_sha, max_chars):
    """Mechanical repeatability and page-locator gate, not visual accuracy."""
    try:
        if (payload != repeated or payload["encoding"] != ENCODING or payload["format"] != "pdf"
                or payload["bom_hex"] != "" or payload["input_sha256"] != expected_sha
                or sha256_file(path) != expected_sha or payload["bytes"] != path.stat().st_size
                or payload["ocr_engine"] != "tesseract" or payload["ocr_languages"] != ocr.LANG
                or payload["ocr_psm"] != 6 or not isinstance(payload["ocr_version"], str)
                or not payload["ocr_version"]):
            raise ValueError()
        count = payload["page_count"]
        if type(count) is not int or not 1 <= count <= MAX_PAGES or len(payload["pages"]) != count:
            raise ValueError()
        blocks = payload["blocks"]
        cursor = chars = lines = pixels = 0
        units = []
        for n, p in enumerate(payload["pages"], 1):
            start = cursor
            while cursor < len(blocks) and blocks[cursor]["locator"]["page"] == n:
                cursor += 1
            rows = blocks[start:cursor]
            text = "".join(b["raw_text"] for b in rows)
            route = p["route"]
            if (not text.strip() or BAD_CONTROL.search(text) or "\ufffd" in text
                    or p["page"] != n or type(p["page"]) is not int
                    or p["characters"] != len(text)
                    or p["text_sha256"] != hashlib.sha256(text.encode("utf-8")).hexdigest()):
                raise ValueError()
            if route == "TEXT_LAYER":
                if rows != page_blocks(text, n, start) or set(p) != {"page", "route", "characters", "text_sha256"}:
                    raise ValueError()
                lines += line_count(text)
                state = "EXTRACTED"
            elif route == "OCR_CANDIDATE":
                w, h = p["width"], p["height"]
                ocr.check_pixels(w, h)
                pixels += w * h
                if pixels > ocr.MAX_TOTAL_PIXELS or set(p) != {"page", "route", "characters", "text_sha256", "width", "height"}:
                    raise ValueError()
                for j, b in enumerate(rows, 1):
                    i = start + j
                    loc = b["locator"]
                    x, y, r, d = loc["bbox_pixels"]
                    t = b["raw_text"]
                    if (b["ordinal"] != i or b["block_id"] != f"B{i:06d}" or b["kind"] != "text"
                            or b["method"] != ocr.METHOD or b["method_version"] != "0.1.0"
                            or loc["unit_id"] != f"P{n:06d}" or type(loc["page"]) is not int or loc["ocr_line"] != j
                            or loc["image_width"] != w or loc["image_height"] != h
                            or not all(type(v) is int for v in (x, y, r, d)) or not 0 <= x < r <= w or not 0 <= y < d <= h
                            or not math.isfinite(loc["confidence"]) or not 0 <= loc["confidence"] <= 100
                            or not t.strip() or len(t) > BLOCK_CHARS or not t.endswith("\n") or line_count(t) != 1):
                        raise ValueError()
                lines += len(rows)
                state = "OCR_CANDIDATE"
            else:
                raise ValueError()
            chars += len(text)
            units.append({"unit_id": f"P{n:06d}", "page": n, "required": True, "state": state})
        if (cursor != len(blocks) or chars != payload["characters"] or chars > max_chars or lines != payload["lines"]
                or {u["state"] for u in units} != {"EXTRACTED", "OCR_CANDIDATE"}):
            raise ValueError()
    except (KeyError, TypeError, ValueError, UnicodeError, OSError, AttributeError, ReaderError):
        reject("PROVENANCE_OR_COVERAGE_INVALID")
    return {"expected_units": count, "processed_units": count, "missing_units": [], "units": units,
            "page_coverage": 1.0, "byte_coverage": None, "roundtrip_sha256_match": None,
            "repeat_extraction_match": True, "locators_valid": True, "lines": lines, "characters": chars,
            "scope": SCOPE, "semantic_quality": "NOT_ASSESSED", "recognition_accuracy": "NOT_ASSESSED",
            "knowledge_handoff": "BLOCKED"}
