"""DR-07: bounded text-layer PDF pilot, no rendering/OCR or active content.

Page numbers refer to physical PDF pages (1-based), character offsets to
extracted page text, never to original PDF byte offsets. The mechanical gate
checks a repeated extraction, not visual or semantic completeness.
"""
from __future__ import annotations

import hashlib
from pathlib import Path
from .core import BLOCK_CHARS, MAX_CHARS, BAD_CONTROL, ReaderError, sha256_file, line_count

MAX_PAGES = 300
MAX_PAGE_CONTENT_BYTES = 8 * 1024 * 1024
MAX_TOTAL_CONTENT_BYTES = 32 * 1024 * 1024
METHOD = "pypdf-text-v1"


def check_header(path):
    with path.open("rb") as f:
        if not f.read(8).startswith(b"%PDF-"):
            raise ReaderError("UNSUPPORTED_FORMAT")


def page_blocks(text, page, ordinal):
    rows = []
    pos = 0
    while pos < len(text):
        end = min(pos + BLOCK_CHARS, len(text))
        if end < len(text) and text[end-1:end+1] == "\r\n":
            end -= 1
        i = ordinal + len(rows) + 1
        rows.append({"block_id":f"B{i:06d}", "ordinal":i, "kind":"text",
                     "method":METHOD, "method_version":"0.1.0",
                     "raw_text":text[pos:end],
                     "locator":{"unit_id":f"P{page:06d}", "page":page,
                                "char_start":pos,"char_end_exclusive":end}})
        pos = end
    return rows


def extract_pdf(path: Path, hint="auto", max_chars=MAX_CHARS):
    check_header(path)
    if hint != "auto":
        raise ReaderError("ENCODING_INVALID", review=True)
    try:
        from pypdf import PdfReader, __version__
        from pypdf.generic import ContentStream
    except ImportError:
        raise ReaderError("PDF_DEPENDENCY_MISSING", review=True) from None
    try:
        with path.open("rb") as stream:
            doc = PdfReader(stream, strict=True)
            if doc.is_encrypted:
                raise ReaderError("PDF_ENCRYPTED", review=True)
            root = doc.trailer["/Root"]
            # Reject interactive/embedded features instead of interpreting them.
            if any(k in root for k in ("/OpenAction","/AA","/AcroForm","/Names","/Perms","/Collection")):
                raise ReaderError("PDF_COMPLEX_CONTENT", review=True)
            count = len(doc.pages)
            if not count:
                raise ReaderError("PDF_OCR_REQUIRED", review=True)
            if count > MAX_PAGES:
                raise ReaderError("LIMIT_EXCEEDED", review=True)
            blocks, pages, total, lines = [], [], 0, 0
            decoded_total = 0
            for n,page in enumerate(doc.pages,1):
                if any(k in page for k in ("/Annots","/AA")):
                    raise ReaderError("PDF_COMPLEX_CONTENT", review=True)
                contents = page.get_contents()
                if contents is None:
                    raise ReaderError("PDF_OCR_REQUIRED", review=True)
                # This checks decoded size *after* allocation by the parser;
                # it is not a hard memory/decompression bound.
                decoded_size = len(contents.get_data())
                decoded_total += decoded_size
                if decoded_size > MAX_PAGE_CONTENT_BYTES or decoded_total > MAX_TOTAL_CONTENT_BYTES:
                    raise ReaderError("LIMIT_EXCEEDED", review=True)
                # Any image or form invocation is out of this narrow text-only scope.
                ops = ContentStream(contents,doc).operations
                if any(op in (b"Do",b"INLINE IMAGE") for _,op in ops):
                    raise ReaderError("PDF_OCR_REQUIRED", review=True)
                text = page.extract_text(extraction_mode="plain")
                if not isinstance(text,str) or not text.strip():
                    raise ReaderError("PDF_OCR_REQUIRED", review=True)
                if BAD_CONTROL.search(text) or "\ufffd" in text:
                    raise ReaderError("PDF_TEXT_INVALID", review=True)
                total += len(text)
                if total > max_chars:
                    raise ReaderError("LIMIT_EXCEEDED", review=True)
                blocks.extend(page_blocks(text,n,len(blocks)))
                lines += line_count(text)
                pages.append({"page":n,"characters":len(text),"text_sha256":hashlib.sha256(text.encode("utf-8")).hexdigest()})
            return {"format":"pdf","encoding":"PDF_TEXT_LAYER","bom_hex":"",
                    "bytes":path.stat().st_size,"input_sha256":sha256_file(path),
                    "characters":total,"lines":lines,"page_count":count,"pages":pages,
                    "parser_version":__version__,"blocks":blocks}
    except ReaderError:
        raise
    except Exception:
        raise ReaderError("PDF_INVALID", review=True) from None


def verify_pdf(path, payload, repeated, expected_sha, max_chars):
    """Fail closed: exactly two matching bounded parses and page-local locators."""
    try:
        if (payload != repeated or payload["format"]!="pdf" or payload["encoding"]!="PDF_TEXT_LAYER"
                or payload["bom_hex"]!="" or payload["input_sha256"]!=expected_sha
                or sha256_file(path)!=expected_sha or payload["bytes"]!=path.stat().st_size):
            raise ValueError()
        count=payload["page_count"]
        if type(count) is not int or not 1<=count<=MAX_PAGES or len(payload["pages"])!=count:
            raise ValueError()
        blocks=payload["blocks"]
        cursor=0
        chars=lines=0
        units=[]
        for n,p in enumerate(payload["pages"],1):
            start=cursor
            while cursor<len(blocks) and blocks[cursor]["locator"]["page"]==n:
                cursor+=1
            text="".join(b["raw_text"] for b in blocks[start:cursor])
            if (not text.strip() or BAD_CONTROL.search(text) or "\ufffd" in text
                    or p!={"page":n,"characters":len(text),"text_sha256":hashlib.sha256(text.encode()).hexdigest()}
                    or blocks[start:cursor]!=page_blocks(text,n,start)):
                raise ValueError()
            chars+=len(text)
            lines+=line_count(text)
            units.append({"unit_id":f"P{n:06d}","page":n,"required":True,"state":"EXTRACTED"})
        if cursor!=len(blocks) or chars!=payload["characters"] or chars>max_chars or lines!=payload["lines"]:
            raise ValueError()
    except (KeyError,TypeError,ValueError,UnicodeError,OSError,AttributeError):
        raise ReaderError("PROVENANCE_OR_COVERAGE_INVALID",review=True) from None
    return {"expected_units":count,"processed_units":count,"missing_units":[],"units":units,
            "page_coverage":1.0,"byte_coverage":None,"roundtrip_sha256_match":None,
            "repeat_extraction_match":True,"locators_valid":True,"lines":lines,"characters":chars,
            "scope":"PDF_TEXT_LAYER_PAGE_COVERAGE_ONLY","semantic_quality":"NOT_ASSESSED"}
