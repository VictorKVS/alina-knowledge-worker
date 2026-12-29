"""DR-07.02: one page, digital text above one isolated image; draft only."""
from __future__ import annotations
import math
from contextlib import contextmanager
from . import ocr
from .core import BAD_CONTROL, BLOCK_CHARS, MAX_BYTES, MAX_CHARS, ReaderError, line_count, sha256_file
from .pdf_text import check_header, page_blocks, MAX_PAGE_CONTENT_BYTES

ENCODING = "PDF_REGION_CANDIDATE"
SCOPE = "PDF_REGION_OCR_CANDIDATE_ONLY"


def reject(code="PDF_OCR_REQUIRED"):
    raise ReaderError(code, review=True)


def inspect_source(path, max_chars):
    check_header(path)
    try:
        from pypdf import PdfReader, __version__
        from pypdf.generic import ContentStream
    except ImportError:
        reject("PDF_DEPENDENCY_MISSING")
    with path.open("rb") as f:
        doc = PdfReader(f, strict=True)
        if doc.is_encrypted:
            reject("PDF_ENCRYPTED")
        if len(doc.pages) != 1:
            reject()
        root = doc.trailer["/Root"]
        page = doc.pages[0]
        if any(k in root for k in ("/OpenAction", "/AA", "/AcroForm", "/Names", "/Perms", "/Collection", "/OCProperties")) or any(k in page for k in ("/Annots", "/AA", "/Group")):
            reject("PDF_COMPLEX_CONTENT")
        if page.rotation != 0 or page.get("/UserUnit", 1) != 1 or list(page.mediabox) != list(page.cropbox) or list(page.mediabox)[:2] != [0, 0]:
            reject()
        contents = page.get_contents()
        if contents is None:
            reject()
        if len(contents.get_data()) > MAX_PAGE_CONTENT_BYTES:
            reject("LIMIT_EXCEEDED")
        ops = ContentStream(contents, doc).operations
        allowed = {b"cm", b"BT", b"ET", b"Tf", b"TL", b"Tm", b"Tj", b"T*", b"q", b"Q"}
        draws = [args for args, op in ops if op == b"Do"]
        if len(draws) != 1 or any(op not in allowed | {b"Do"} for _, op in ops):
            reject()
        x = page["/Resources"]["/XObject"][draws[0][0]].get_object()
        if x.get("/Subtype") != "/Image" or any(k in x for k in ("/Mask", "/SMask", "/ImageMask", "/OC")):
            reject()
        ocr.check_pixels(int(x["/Width"]), int(x["/Height"]))
        fonts = page["/Resources"].get("/Font", {}).get_object() if "/Font" in page["/Resources"] else {}
        if any(font.get_object().get("/Subtype") == "/Type3" for font in fonts.values()):
            reject()
        text = page.extract_text(extraction_mode="plain")
        if not isinstance(text, str) or not text.strip() or BAD_CONTROL.search(text) or "\ufffd" in text or not text.endswith("\n"):
            reject("PDF_TEXT_INVALID")
        if len(text) > max_chars:
            reject("LIMIT_EXCEEDED")
        return text, __version__


@contextmanager
def region_raster(path, max_chars=MAX_CHARS):
    """Validate original geometry and render once; no OCR dependency call."""
    if not 0 < path.stat().st_size <= MAX_BYTES:
        reject("LIMIT_EXCEEDED")
    try:
        text, parser_version = inspect_source(path, max_chars)
        import pypdfium2 as pdfium
        from pypdfium2.raw import FPDF_PAGEOBJ_TEXT, FPDF_PAGEOBJ_IMAGE
        doc = pdfium.PdfDocument(str(path))
        try:
            if len(doc) != 1:
                reject()
            page = doc[0]
            try:
                w, h = page.get_size()
                if not all(math.isfinite(v) and v > 0 for v in (w, h)):
                    reject("PDF_INVALID")
                pw, ph = math.ceil(w * 3), math.ceil(h * 3)
                ocr.check_pixels(pw, ph)
                objects = list(page.get_objects(max_depth=1))
                images = [o for o in objects if o.type == FPDF_PAGEOBJ_IMAGE]
                texts = [o for o in objects if o.type == FPDF_PAGEOBJ_TEXT]
                if len(images) != 1 or not texts or len(objects) != 1 + len(texts):
                    reject()
                def bounds(obj):
                    l, b, r, t = obj.get_bounds()
                    mat = obj.get_matrix()
                    if not all(math.isfinite(v) for v in (l, b, r, t, mat.a, mat.b, mat.c, mat.d)) or not (0 <= l < r <= w and 0 <= b < t <= h) or mat.a <= 0 or mat.d <= 0 or abs(mat.b) > 1e-6 or abs(mat.c) > 1e-6:
                        reject()
                    return l, b, r, t
                l, b, r, t = bounds(images[0])
                # Restricted single-column reading order: all text objects above image, descending.
                previous_bottom = h + 1
                for item in texts:
                    _, tb, _, tt = bounds(item)
                    if tb < t + 2 or tt > previous_bottom:
                        reject()
                    previous_bottom = tb
                box = [math.floor(l*3), math.floor((h-t)*3), math.ceil(r*3), math.ceil((h-b)*3)]
                x, y, right, bottom = box
                if not 0 <= x < right <= pw or not 0 <= y < bottom <= ph:
                    reject()
                bitmap = page.render(scale=3)
                try:
                    with bitmap.to_pil().convert("RGB") as image:
                        if image.size != (pw, ph):
                            reject("PDF_INVALID")
                        yield text, parser_version, box, image
                finally:
                    bitmap.close()
            finally:
                page.close()
        finally:
            doc.close()
    except ReaderError:
        raise
    except ImportError:
        reject("OCR_DEPENDENCY_MISSING")
    except Exception:
        reject("PDF_INVALID")

def extract_regions(path, hint="auto", max_chars=MAX_CHARS):
    if hint != "auto":
        reject("ENCODING_INVALID")
    if not 0 < path.stat().st_size <= MAX_BYTES:
        reject("LIMIT_EXCEEDED")
    sha = sha256_file(path)
    with region_raster(path, max_chars) as (text, parser_version, box, image):
        pw, ph = image.size
        x, y, _, _ = box
        engine, version = ocr.get_engine()
        with image.crop(tuple(box)) as crop:
            found = ocr.recognize_image(crop, engine)
    if not found:
        reject("OCR_EMPTY")
    blocks = page_blocks(text, 1, 0)
    digital_blocks = len(blocks)
    for j, (s, (a, c, e, f), conf) in enumerate(found, 1):
        i = len(blocks) + 1
        blocks.append({"block_id": f"B{i:06d}", "ordinal": i, "kind": "text",
                       "method": ocr.METHOD, "method_version": "0.1.0", "raw_text": s,
                       "locator": {"unit_id": "P000001", "page": 1, "ocr_line": j,
                                   "bbox_pixels": [a+x, c+y, e+x, f+y], "image_width": pw,
                                   "image_height": ph, "confidence": conf}})
    combined = "".join(b["raw_text"] for b in blocks)
    if len(combined) > max_chars:
        reject("LIMIT_EXCEEDED")
    if sha256_file(path) != sha:
        reject("PROVENANCE_OR_COVERAGE_INVALID")
    return {"format": "pdf", "encoding": ENCODING, "bom_hex": "", "bytes": path.stat().st_size,
            "input_sha256": sha, "characters": len(combined), "lines": line_count(text)+len(found),
            "page_count": 1, "digital_blocks": digital_blocks, "region_bbox_pixels": box,
            "width": pw, "height": ph, "blocks": blocks, "parser_version": parser_version,
            "ocr_engine": "tesseract", "ocr_version": version, "ocr_languages": ocr.LANG, "ocr_psm": 6}


def verify_regions(path, payload, repeated, expected_sha, max_chars):
    try:
        p = payload
        if p != repeated or p["format"] != "pdf" or p["encoding"] != ENCODING or p["bom_hex"] != "" or p["input_sha256"] != expected_sha or sha256_file(path) != expected_sha or p["bytes"] != path.stat().st_size or p["page_count"] != 1 or p["ocr_languages"] != ocr.LANG or p["ocr_psm"] != 6 or p["ocr_engine"] != "tesseract" or not isinstance(p["ocr_version"], str) or not p["ocr_version"]:
            raise ValueError()
        w, h = p["width"], p["height"]
        ocr.check_pixels(w, h)
        x,y,r,d = p["region_bbox_pixels"]
        if not all(type(v) is int for v in (x,y,r,d)) or not 0 <= x < r <= w or not 0 <= y < d <= h:
            raise ValueError()
        blocks = p["blocks"]
        n = p["digital_blocks"]
        if type(n) is not int or not 0 < n < len(blocks):
            raise ValueError()
        digital = "".join(b["raw_text"] for b in blocks[:n])
        if not digital.strip() or not digital.endswith("\n") or blocks[:n] != page_blocks(digital, 1, 0):
            raise ValueError()
        for j,b in enumerate(blocks[n:],1):
            loc = b["locator"]
            a,c,e,f = loc["bbox_pixels"]
            t = b["raw_text"]
            i = n+j
            if (b["ordinal"] != i or b["block_id"] != f"B{i:06d}" or b["kind"] != "text" or b["method"] != ocr.METHOD or b["method_version"] != "0.1.0" or loc["page"] != 1 or loc["unit_id"] != "P000001" or loc["ocr_line"] != j or loc["image_width"] != w or loc["image_height"] != h or not all(type(v) is int for v in (a,c,e,f)) or not x <= a < e <= r or not y <= c < f <= d or not math.isfinite(loc["confidence"]) or not 0 <= loc["confidence"] <= 100 or not t.strip() or len(t)>BLOCK_CHARS or not t.endswith("\n") or line_count(t)!=1):
                raise ValueError()
        combined = "".join(b["raw_text"] for b in blocks)
        if BAD_CONTROL.search(combined) or "\ufffd" in combined or len(combined)!=p["characters"] or len(combined)>max_chars or line_count(digital)+len(blocks)-n!=p["lines"]:
            raise ValueError()
    except (ValueError, KeyError, TypeError, AttributeError, OSError, UnicodeError, ReaderError):
        reject("PROVENANCE_OR_COVERAGE_INVALID")
    return {"expected_units":1,"processed_units":1,"missing_units":[],"units":[{"unit_id":"P000001","page":1,"required":True,"state":"OCR_CANDIDATE"}],
            "page_coverage":1.0,"byte_coverage":None,"roundtrip_sha256_match":None,
            "repeat_extraction_match":True,"locators_valid":True,"lines":p["lines"],"characters":p["characters"],
            "scope":SCOPE,"semantic_quality":"NOT_ASSESSED","recognition_accuracy":"NOT_ASSESSED","knowledge_handoff":"BLOCKED"}
