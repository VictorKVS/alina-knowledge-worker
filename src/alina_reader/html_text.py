"""DR-15.01 / DR-FR-15: bounded static HTML/HTM lexical pilot.
Input: immutable HTML bytes; output: unit text, tag and source line/column.
Oracle: repeated worker parse, source hash, unit/block reconstruction.
No rendering, network, active content or silent complex-structure omission.
Scope: explicit balanced HTML/body, simple headings, paragraphs, lists,
inline formatting, title and pre; NOT full HTML5, layout or link extraction.
"""
from __future__ import annotations

import hashlib
from html.parser import HTMLParser
from html.entities import html5
from pathlib import Path
from .core import (BAD_CONTROL, BLOCK_CHARS, MAX_BYTES, MAX_CHARS, ReaderError,
                   detect_codec, line_count, sha256_file)

METHOD = "html-stdlib-static-v1"
MAX_UNITS = 10000
MAX_DEPTH = 64
UNITS = {"p", "h1", "h2", "h3", "h4", "h5", "h6", "li", "pre", "title", "blockquote"}
CONTAINERS = {"body", "main", "article", "section", "div", "ul", "ol"}
INLINE = {"strong", "em", "b", "i", "u", "s", "span", "code", "sub", "sup"}
CHARSETS = {"utf-8": "utf-8", "windows-1251": "cp1251", "cp1251": "cp1251",
            "utf-16le": "utf-16-le", "utf-16be": "utf-16-be",
            "utf-32le": "utf-32-le", "utf-32be": "utf-32-be"}


def reject(code="HTML_COMPLEX_CONTENT"):
    raise ReaderError(code, review=True)


class StaticHTML(HTMLParser):
    def __init__(self, encoding, max_chars):
        super().__init__(convert_charrefs=False)
        self.encoding, self.max_chars = encoding, max_chars
        self.stack, self.units = [], []
        self.pending = None
        self.total = 0
        self.seen_html = self.seen_body = self.seen_head = self.seen_title = False

    def handle_decl(self, decl):
        if self.seen_html or decl.lower().strip() != "doctype html":
            reject("HTML_INVALID")

    def unknown_decl(self, data):
        reject("HTML_INVALID")

    def handle_pi(self, data):
        reject("HTML_INVALID")

    def handle_comment(self, data):
        # Comments are explicitly outside lexical text scope; no execution.
        pass

    def _append(self, data):
        if BAD_CONTROL.search(data) or "\ufffd" in data:
            reject("HTML_TEXT_INVALID")
        self.total += len(data)
        if self.total > self.max_chars:
            reject("LIMIT_EXCEEDED")
        self.pending[1].append(data)

    def handle_data(self, data):
        if self.pending is not None:
            self._append(data)
        elif data.strip():
            reject()

    def handle_entityref(self, name):
        value = html5.get(name+";")
        if value is None:
            reject("HTML_TEXT_INVALID")
        self.handle_data(value)

    def handle_charref(self, name):
        try:
            value = int(name[1:], 16) if name.lower().startswith("x") else int(name, 10)
            if value == 0 or 0xD800 <= value <= 0xDFFF:
                raise ValueError()
            char = chr(value)
        except (ValueError, OverflowError):
            reject("HTML_TEXT_INVALID")
        self.handle_data(char)

    def handle_startendtag(self, tag, attrs):
        if tag not in {"meta", "br"}:
            reject()
        self.handle_starttag(tag, attrs)

    def handle_starttag(self, tag, attrs):
        if len(attrs) != len(dict(attrs)):
            reject()
        a = dict(attrs)
        parent = self.stack[-1] if self.stack else None
        if tag == "meta":
            if parent not in {"html", "head"} or self.seen_body or set(a) != {"charset"}:
                reject()
            if CHARSETS.get((a["charset"] or "").lower()) != self.encoding:
                reject("ENCODING_CONFLICT")
            return
        if a and not (tag == "html" and set(a) == {"lang"} and a["lang"]):
            reject()  # includes CSS, src, href, event handlers, hidden
        if tag == "br":
            if self.pending is None:
                reject()
            self._append("\n")
            return
        if len(self.stack) >= MAX_DEPTH:
            reject("LIMIT_EXCEEDED")
        if tag == "html":
            if parent is not None or self.seen_html:
                reject("HTML_INVALID")
            self.seen_html = True
        elif tag == "head":
            if parent != "html" or self.seen_head or self.seen_body:
                reject("HTML_INVALID")
            self.seen_head = True
        elif tag == "body":
            if parent != "html" or self.seen_body:
                reject("HTML_INVALID")
            self.seen_body = True
        elif tag in UNITS:
            if self.pending is not None:
                reject()
            if tag == "title":
                if parent != "head" or self.seen_title:
                    reject()
                self.seen_title = True
            elif tag == "li":
                if parent not in {"ul", "ol"}:
                    reject()
            elif parent not in CONTAINERS - {"ul", "ol"}:
                reject()
            if len(self.units) >= MAX_UNITS:
                reject("LIMIT_EXCEEDED")
            line, col = self.getpos()
            self.pending = ({"unit_id": f"H{len(self.units)+1:06d}", "html_tag": tag,
                             "source_line": line, "source_column": col+1}, [])
        elif tag in INLINE:
            if self.pending is None or self.pending[0]["html_tag"] == "title":
                reject()
        elif tag in CONTAINERS - {"body"}:
            if self.pending is not None or parent not in CONTAINERS - {"ul", "ol"}:
                reject()
        else:
            reject()
        self.stack.append(tag)

    def handle_endtag(self, tag):
        if not self.stack or self.stack[-1] != tag:
            reject("HTML_INVALID")
        if tag in UNITS:
            self._append("\n")
            loc, parts = self.pending
            self.units.append((loc, "".join(parts)))
            self.pending = None
        self.stack.pop()

    def finish(self):
        self.close()
        if self.stack or not self.seen_html or not self.seen_body or self.pending is not None:
            reject("HTML_INVALID")
        if not any(loc["html_tag"] != "title" and t.strip() for loc, t in self.units):
            reject("EMPTY_INPUT")
        return self.units


def unit_blocks(loc, text, ordinal):
    rows = []
    for offset in range(0, len(text), BLOCK_CHARS):
        raw = text[offset:offset+BLOCK_CHARS]
        i = ordinal+len(rows)+1
        rows.append({"block_id": f"B{i:06d}", "ordinal": i, "kind": "text",
                     "method": METHOD, "method_version": "0.1.0", "raw_text": raw,
                     "locator": {**loc, "char_start": offset, "char_end_exclusive": offset+len(raw)}})
    return rows


def extract_html(path: Path, hint="auto", max_chars=MAX_CHARS):
    encoding, bom = detect_codec(path, hint)
    if path.stat().st_size > MAX_BYTES:
        reject("LIMIT_EXCEEDED")
    try:
        text = path.read_bytes()[len(bom):].decode(encoding, errors="strict")
    except UnicodeError:
        reject("ENCODING_UNKNOWN" if hint == "auto" and not bom else "ENCODING_INVALID")
    if len(text) > MAX_CHARS:
        reject("LIMIT_EXCEEDED")
    if BAD_CONTROL.search(text) or "\ufffd" in text:
        reject("HTML_TEXT_INVALID")
    parser = StaticHTML(encoding, max_chars)
    parser.feed(text)
    units = parser.finish()
    manifest, blocks = [], []
    chars = lines = 0
    for loc, t in units:
        manifest.append({**loc, "characters": len(t), "text_sha256": hashlib.sha256(t.encode()).hexdigest()})
        blocks.extend(unit_blocks(loc, t, len(blocks)))
        chars += len(t)
        lines += line_count(t)
    return {"format": "html", "encoding": encoding, "bom_hex": bom.hex(),
            "bytes": path.stat().st_size, "input_sha256": sha256_file(path),
            "characters": chars, "lines": lines, "unit_count": len(manifest),
            "units": manifest, "blocks": blocks}


def verify_html(path, payload, repeated, expected_sha, max_chars):
    try:
        if (payload != repeated or payload["format"] != "html" or
                payload["input_sha256"] != expected_sha or sha256_file(path) != expected_sha
                or payload["bytes"] != path.stat().st_size):
            raise ValueError()
        count = payload["unit_count"]
        if type(count) is not int or not 1 <= count <= MAX_UNITS or count != len(payload["units"]):
            raise ValueError()
        cursor = chars = lines = 0
        previous = (0, 0)
        blocks = payload["blocks"]
        report = []
        for i, u in enumerate(payload["units"], 1):
            loc = {k:v for k,v in u.items() if k not in ("characters", "text_sha256")}
            if set(loc) != {"unit_id", "html_tag", "source_line", "source_column"}:
                raise ValueError()
            pos = (loc["source_line"], loc["source_column"])
            if (loc["unit_id"] != f"H{i:06d}" or loc["html_tag"] not in UNITS or
                    any(type(x) is not int or x < 1 for x in pos) or pos <= previous):
                raise ValueError()
            previous = pos
            start = cursor
            while cursor < len(blocks) and blocks[cursor]["locator"]["unit_id"] == loc["unit_id"]:
                cursor += 1
            t = "".join(b["raw_text"] for b in blocks[start:cursor])
            if (not t.endswith("\n") or BAD_CONTROL.search(t) or "\ufffd" in t or
                    u["characters"] != len(t) or u["text_sha256"] != hashlib.sha256(t.encode()).hexdigest()
                    or blocks[start:cursor] != unit_blocks(loc, t, start)):
                raise ValueError()
            chars += len(t)
            lines += line_count(t)
            report.append({"unit_id":loc["unit_id"], "required":True, "state":"EXTRACTED"})
        if cursor != len(blocks) or chars != payload["characters"] or chars > max_chars or lines != payload["lines"]:
            raise ValueError()
    except (KeyError, TypeError, ValueError, UnicodeError, OSError, AttributeError):
        reject("PROVENANCE_OR_COVERAGE_INVALID")
    return {"expected_units":count, "processed_units":count, "missing_units":[], "units":report,
            "unit_coverage":1.0, "byte_coverage":None, "roundtrip_sha256_match":None,
            "repeat_extraction_match":True, "locators_valid":True, "lines":lines, "characters":chars,
            "scope":"HTML_STATIC_LEXICAL_UNIT_COVERAGE_ONLY", "semantic_quality":"NOT_ASSESSED"}
