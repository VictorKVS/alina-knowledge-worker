"""DR-02/03/06/10/11/12: immutable input, strict decoding and lexical coverage.

Sources: DR-06, ADR-DR-06, Python codecs, W3C PROV-DM.
Contract: original bytes -> bounded ExtractionResult with byte/line locators.
No LLM, source execution, or silent replacement. Scope: plain text only.
"""
from __future__ import annotations

import codecs
import hashlib
import json
import re
from pathlib import Path
from typing import BinaryIO

MAX_BYTES = 50 * 1024 * 1024
MAX_CHARS = 5_000_000
BLOCK_CHARS = 4096
MAX_RESULT_BYTES = 48 * 1024 * 1024
READ_SIZE = 64 * 1024
CODECS = ("auto", "utf-8", "cp1251", "utf-16-le", "utf-16-be", "utf-32-le", "utf-32-be")
BOMS = ((codecs.BOM_UTF32_LE, "utf-32-le"), (codecs.BOM_UTF32_BE, "utf-32-be"),
        (codecs.BOM_UTF8, "utf-8"), (codecs.BOM_UTF16_LE, "utf-16-le"),
        (codecs.BOM_UTF16_BE, "utf-16-be"))
BINARY_MAGIC = (b"%PDF-", b"PK\x03\x04", b"PK\x05\x06", b"\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1",
                b"\x89PNG\r\n\x1a\n", b"\xff\xd8\xff", b"GIF87a", b"GIF89a", b"\x7fELF", b"MZ")
NEWLINE = re.compile(r"\r\n|\r|\n")
BAD_CONTROL = re.compile(r"[\x00-\x08\x0b\x0e-\x1f\x7f-\x9f]")


class ReaderError(Exception):
    """Public error code only, never raw document text or local path."""
    def __init__(self, code: str, review: bool = False):
        super().__init__(code)
        self.code = code
        self.review = review


def snapshot(stream: BinaryIO, dest: Path, size: int, max_bytes: int = MAX_BYTES) -> str:
    """Copy exactly the bounded declared body; hash the copied bytes, not a path."""
    if type(size) is not int or size < 0:
        raise ReaderError("INVALID_LENGTH")
    if size > max_bytes:
        raise ReaderError("LIMIT_EXCEEDED")
    if not size:
        raise ReaderError("EMPTY_INPUT", review=True)
    digest = hashlib.sha256()
    remaining = size
    with dest.open("xb") as target:
        while remaining:
            part = stream.read(min(remaining, READ_SIZE))
            if not part or len(part) > remaining:
                raise ReaderError("INCOMPLETE_UPLOAD")
            target.write(part)
            digest.update(part)
            remaining -= len(part)
        target.flush()
        import os
        os.fsync(target.fileno())
    return digest.hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(READ_SIZE), b""):
            digest.update(chunk)
    return digest.hexdigest()


def detect_codec(path: Path, hint: str) -> tuple[str, bytes]:
    if hint not in CODECS:
        raise ReaderError("ENCODING_INVALID", review=True)
    with path.open("rb") as f:
        prefix = f.read(16)
    if any(prefix.startswith(s) for s in BINARY_MAGIC):
        raise ReaderError("UNSUPPORTED_FORMAT")
    for bom, encoding in BOMS:
        if prefix.startswith(bom):
            if hint != "auto" and hint != encoding:
                raise ReaderError("ENCODING_CONFLICT", review=True)
            return encoding, bom
    return ("utf-8" if hint == "auto" else hint), b""


def line_count(text: str) -> int:
    return len(NEWLINE.findall(text)) + int(bool(text) and not text.endswith(("\r", "\n")))


def extract_text(path: Path, hint: str = "auto", max_chars: int = MAX_CHARS) -> dict:
    encoding, bom = detect_codec(path, hint)
    decoder = codecs.getincrementaldecoder(encoding)(errors="strict")
    parts, total = [], 0
    try:
        with path.open("rb") as f:
            f.seek(len(bom))
            while True:
                data = f.read(READ_SIZE)
                decoded = decoder.decode(data, final=not data)
                if BAD_CONTROL.search(decoded):
                    raise ReaderError("BINARY_OR_CONTROL_CONTENT")
                total += len(decoded)
                if total > max_chars:
                    raise ReaderError("LIMIT_EXCEEDED", review=True)
                parts.append(decoded)
                if not data:
                    break
    except UnicodeError:
        raise ReaderError("ENCODING_UNKNOWN" if hint == "auto" and not bom else "ENCODING_INVALID", review=True) from None
    text = "".join(parts)
    if not text.strip():
        raise ReaderError("EMPTY_INPUT", review=True)
    blocks = []
    pos, offset, line = 0, len(bom), 1
    while pos < len(text):
        end = min(pos + BLOCK_CHARS, len(text))
        # Never split CRLF between blocks.
        if end < len(text) and text[end - 1:end + 1] == "\r\n":
            end -= 1
        raw = text[pos:end]
        n_newlines = len(NEWLINE.findall(raw))
        last_line = line + n_newlines - int(raw.endswith(("\r", "\n")))
        byte_end = offset + len(raw.encode(encoding, errors="strict"))
        blocks.append({"block_id": f"B{len(blocks)+1:06d}", "ordinal": len(blocks)+1,
                       "kind": "text", "raw_text": raw, "locator": {
                           "unit_id": f"U{len(blocks)+1:06d}", "byte_start": offset,
                           "byte_end_exclusive": byte_end, "line_start": line, "line_end": last_line},
                       "method": "strict-codec", "method_version": "0.1.0"})
        line += n_newlines
        offset, pos = byte_end, end
    return {"encoding": encoding, "bom_hex": bom.hex(), "bytes": path.stat().st_size,
            "characters": len(text), "lines": line_count(text), "blocks": blocks,
            "input_sha256": sha256_file(path)}


def verify_result(path: Path, payload: dict, expected_sha: str, max_chars: int = MAX_CHARS) -> dict:
    """DR-12 mechanical oracle: reconstruct every byte, check every locator.
    Not a semantic/independent reviewer; does not establish language or legal facts.
    """
    try:
        encoding = payload["encoding"]
        if encoding not in CODECS[1:]:
            raise ValueError()
        bom = bytes.fromhex(payload["bom_hex"])
        if bom and (bom, encoding) not in BOMS:
            raise ValueError()
        if path.stat().st_size > MAX_BYTES or payload["bytes"] != path.stat().st_size:
            raise ValueError()
        if payload["input_sha256"] != expected_sha:
            raise ValueError()
        digest = hashlib.sha256(bom)
        offset, line, chars = len(bom), 1, 0
        all_newlines = 0
        previous = ""
        units = []
        blocks = payload["blocks"]
        if not isinstance(blocks, list) or not blocks:
            raise ValueError()
        for i, block in enumerate(blocks, 1):
            raw, loc = block["raw_text"], block["locator"]
            if not isinstance(raw, str) or not raw or len(raw) > BLOCK_CHARS or BAD_CONTROL.search(raw):
                raise ValueError()
            if previous == "\r" and raw.startswith("\n"):
                raise ValueError()
            n = len(NEWLINE.findall(raw))
            end = offset + len(raw.encode(encoding, errors="strict"))
            if (block["block_id"], block["ordinal"], block["kind"], block["method"], block["method_version"],
                    loc["unit_id"], loc["byte_start"], loc["byte_end_exclusive"], loc["line_start"], loc["line_end"]) != (
                    f"B{i:06d}", i, "text", "strict-codec", "0.1.0", f"U{i:06d}", offset, end,
                    line, line + n - int(raw.endswith(("\r", "\n")))):
                raise ValueError()
            digest.update(raw.encode(encoding, errors="strict"))
            units.append({"unit_id": loc["unit_id"], "state": "EXTRACTED", "required": True,
                          "block_id": block["block_id"]})
            offset, line, chars = end, line+n, chars+len(raw)
            all_newlines += n
            previous = raw[-1]
        lines = all_newlines + int(previous not in ("\r", "\n"))
        if (offset != payload["bytes"] or payload["characters"] != chars or chars > max_chars or
                payload["lines"] != lines or digest.hexdigest() != expected_sha or
                sha256_file(path) != expected_sha):
            raise ValueError()
    except (KeyError, TypeError, ValueError, UnicodeError, OSError, AttributeError):
        raise ReaderError("PROVENANCE_OR_COVERAGE_INVALID", review=True) from None
    return {"expected_units": len(units), "processed_units": len(units), "missing_units": [],
            "units": units, "byte_coverage": 1.0, "roundtrip_sha256_match": True,
            "locators_valid": True, "lines": lines, "characters": chars,
            "scope": "LEXICAL_EXACT_BYTES_ONLY", "semantic_quality": "NOT_ASSESSED"}


def canonical_bytes(obj: dict) -> bytes:
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode("utf-8")
