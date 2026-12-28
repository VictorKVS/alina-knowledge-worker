"""DR-15.02 / DR-FR-15: bounded RTF1 ANSI/Unicode lexical pilot.
MS-OXRTFEX Encoding Plain Text into RTF (Microsoft); limited profile,
not a layout engine. No OLE, fields, bin, font tables or destinations.
Original-byte spans identify paragraph units; repeated extraction + SHA gate.
"""
from __future__ import annotations

import hashlib
import re
from pathlib import Path
from .core import BAD_CONTROL, BLOCK_CHARS, MAX_CHARS, ReaderError, line_count, sha256_file

MAX_SOURCE_BYTES = 8 * 1024 * 1024
MAX_DEPTH = 64
MAX_UNITS = 10000
METHOD = "rtf-stdlib-lexical-v1"
CODEPAGES = {1251: "cp1251", 1252: "cp1252"}
WORD = re.compile(rb"[A-Za-z]+")
NUMBER = re.compile(rb"-?[0-9]+")
PLAIN = re.compile(rb"[^{}\\\r\n]+")
HEX = re.compile(rb"[0-9a-fA-F]{2}")
ESCAPES = {92: "\\", 123: "{", 125: "}", 126: "\u00a0", 95: "\u2011"}
FLAGS = {"b", "i", "ul", "strike"}
RESET = {"plain", "pard", "ulnone"}


def reject(code="RTF_COMPLEX_CONTENT"):
    raise ReaderError(code, review=True)


def check_header(path: Path):
    with path.open("rb") as f:
        if not f.read(6) == b"{\\rtf1":
            raise ReaderError("UNSUPPORTED_FORMAT")
    if path.stat().st_size > MAX_SOURCE_BYTES:
        reject("LIMIT_EXCEEDED")


def control(raw, start):
    """Return kind/name, parameter, next source byte; strict token bounds."""
    i = start+1
    if i >= len(raw):
        reject("RTF_INVALID")
    c = raw[i]
    if c == 39:
        if not HEX.fullmatch(raw[i+1:i+3]):
            reject("RTF_INVALID")
        return "@hex", int(raw[i+1:i+3],16), i+3
    if c in ESCAPES:
        return "@symbol", c, i+1
    m = WORD.match(raw,i)
    if not m:
        reject()
    if m.end()-i > 32:
        reject("LIMIT_EXCEEDED")
    name=m.group().decode("ascii");i=m.end()
    n=NUMBER.match(raw,i)
    param=None
    if n:
        if n.end()-i > 7:
            reject("LIMIT_EXCEEDED")
        param=int(n.group());i=n.end()
    if i<len(raw) and raw[i]==32:
        i+=1
    return name,param,i


def fallback(raw, i):
    """One explicit single-byte fallback token; no group/control-word skips."""
    if i >= len(raw):
        reject("RTF_INVALID")
    if raw[i] == 92:
        kind, _, end = control(raw,i)
        if kind not in {"@hex","@symbol"}:
            reject()
        return end
    if not 32 <= raw[i] <= 126 or raw[i] in (123,125):
        reject("RTF_INVALID")
    return i+1


class Parser:
    def __init__(self, raw, max_chars):
        self.raw=raw
        self.max_chars=max_chars
        self.stack=[1]  # uc scoped per group, default 1
        self.ansi=False
        self.header_open=True
        self.codepage=1252
        self.explicit_page=False
        self.parts=[]
        self.units=[]
        self.start=None
        self.end=None
        self.total=0
        self.high=None
        self.nonempty=False

    def append(self, text, start, end):
        if self.high is not None:
            reject("RTF_TEXT_INVALID")
        if BAD_CONTROL.search(text) or "\ufffd" in text or any(0xD800<=ord(x)<=0xDFFF for x in text):
            reject("RTF_TEXT_INVALID")
        if not text:
            return
        self.total+=len(text)
        if self.total>self.max_chars:
            reject("LIMIT_EXCEEDED")
        self.header_open=False
        self.nonempty |= bool(text.strip())
        if self.start is None:
            self.start=start
        self.end=end
        self.parts.append(text)

    def decode(self, raw):
        try:
            return raw.decode(CODEPAGES[self.codepage],errors="strict")
        except UnicodeError:
            reject("RTF_TEXT_INVALID")

    def unicode(self, value, start, end):
        if value is None or not -32768<=value<=32767:
            reject("RTF_TEXT_INVALID")
        value &= 0xffff
        if 0xD800<=value<=0xDBFF:
            if self.high is not None:
                reject("RTF_TEXT_INVALID")
            self.high=(value,start)
            self.header_open=False
        elif 0xDC00<=value<=0xDFFF:
            if self.high is None:
                reject("RTF_TEXT_INVALID")
            hi,start=self.high
            self.high=None
            self.append(chr(0x10000+((hi-0xD800)<<10)+(value-0xDC00)),start,end)
        else:
            self.append(chr(value),start,end)

    def flush(self):
        if self.high is not None:
            reject("RTF_TEXT_INVALID")
        if self.start is None:
            return
        if len(self.units)>=MAX_UNITS:
            reject("LIMIT_EXCEEDED")
        idx=len(self.units)+1
        self.units.append(({"unit_id":f"R{idx:06d}","rtf_paragraph":idx,
                            "source_byte_start":self.start,"source_byte_end_exclusive":self.end},
                           "".join(self.parts)))
        self.parts=[];self.start=self.end=None

    def parse(self):
        raw=self.raw
        name,n,i=control(raw,1)
        if name!="rtf" or n!=1:
            reject("RTF_INVALID")
        while i<len(raw):
            c=raw[i]
            if c in (13,10):
                i+=1;continue  # source formatting CR/LF, not paragraph marks
            if c in (123,125):
                if self.high is not None:
                    reject("RTF_TEXT_INVALID")
                if c==123:
                    if not self.ansi:
                        reject("RTF_INVALID")
                    self.header_open=False
                    if len(self.stack)>=MAX_DEPTH:
                        reject("LIMIT_EXCEEDED")
                    self.stack.append(self.stack[-1])
                else:
                    self.stack.pop()
                    if not self.stack:
                        if raw[i+1:].strip(b" \r\n\t") or not self.ansi:
                            reject("RTF_INVALID")
                        self.flush()
                        if not self.nonempty:
                            reject("EMPTY_INPUT")
                        return self.units
                i+=1;continue
            if c==92:
                start=i
                name,n,i=control(raw,i)
                if self.high is not None and name!="u":
                    reject("RTF_TEXT_INVALID")
                if name=="ansi":
                    if len(self.stack)!=1 or not self.header_open or self.ansi or n is not None:
                        reject("RTF_INVALID")
                    self.ansi=True
                    continue
                if not self.ansi:
                    reject("RTF_INVALID")
                if name=="ansicpg":
                    if len(self.stack)!=1 or not self.header_open or self.explicit_page or n not in CODEPAGES:
                        reject()
                    self.codepage=n;self.explicit_page=True
                elif name=="uc":
                    if n not in (0,1):
                        reject()
                    self.stack[-1]=n
                elif name=="u":
                    if self.stack[-1]:
                        i=fallback(raw,i)
                    self.unicode(n,start,i)
                elif name=="@hex":
                    self.append(self.decode(bytes([n])),start,i)
                elif name=="@symbol":
                    self.append(ESCAPES[n],start,i)
                elif name in {"par","line","tab"}:
                    if n is not None:
                        reject("RTF_INVALID")
                    self.append("\t" if name=="tab" else "\n",start,i)
                    if name=="par":
                        self.flush()
                elif name in FLAGS or name in RESET or name=="fs":
                    if ((name in FLAGS and n not in (None,0,1)) or
                        (name in RESET and n is not None) or
                        (name=="fs" and (n is None or not 1<=n<=1000))):
                        reject()
                    self.header_open=False
                else:
                    reject()
                continue
            if not self.ansi:
                reject("RTF_INVALID")
            m=PLAIN.match(raw,i)
            if not m:
                reject("RTF_INVALID")
            self.append(self.decode(m.group()),i,m.end());i=m.end()
        reject("RTF_INVALID")


def unit_blocks(loc,text,ordinal):
    rows=[]
    for offset in range(0,len(text),BLOCK_CHARS):
        raw=text[offset:offset+BLOCK_CHARS];idx=ordinal+len(rows)+1
        rows.append({"block_id":f"B{idx:06d}","ordinal":idx,"kind":"text","method":METHOD,
                     "method_version":"0.1.0","raw_text":raw,
                     "locator":{**loc,"char_start":offset,"char_end_exclusive":offset+len(raw)}})
    return rows


def extract_rtf(path: Path,hint="auto",max_chars=MAX_CHARS):
    check_header(path)
    if hint!="auto":
        reject("ENCODING_INVALID")
    raw=path.read_bytes()
    parser=Parser(raw,max_chars)
    units=parser.parse()
    manifest=[];blocks=[];chars=lines=0
    for loc,t in units:
        manifest.append({**loc,"characters":len(t),"text_sha256":hashlib.sha256(t.encode()).hexdigest()})
        blocks.extend(unit_blocks(loc,t,len(blocks)))
        chars+=len(t);lines+=line_count(t)
    return {"format":"rtf","encoding":"RTF_TEXT","bom_hex":"","codepage":parser.codepage,
            "bytes":len(raw),"input_sha256":hashlib.sha256(raw).hexdigest(),
            "characters":chars,"lines":lines,"unit_count":len(manifest),"units":manifest,"blocks":blocks}


def verify_rtf(path,payload,repeated,expected_sha,max_chars):
    try:
        if (payload!=repeated or payload["format"]!="rtf" or payload["encoding"]!="RTF_TEXT"
            or payload["bom_hex"]!="" or payload["codepage"] not in CODEPAGES
            or payload["input_sha256"]!=expected_sha or sha256_file(path)!=expected_sha
            or payload["bytes"]!=path.stat().st_size):
            raise ValueError()
        count=payload["unit_count"]
        if type(count) is not int or not 1<=count<=MAX_UNITS or count!=len(payload["units"]):
            raise ValueError()
        blocks=payload["blocks"];cursor=chars=lines=0;previous=0;report=[]
        for i,u in enumerate(payload["units"],1):
            loc={k:v for k,v in u.items() if k not in ("characters","text_sha256")}
            if set(loc)!={"unit_id","rtf_paragraph","source_byte_start","source_byte_end_exclusive"}:
                raise ValueError()
            lo,hi=loc["source_byte_start"],loc["source_byte_end_exclusive"]
            if (loc["unit_id"]!=f"R{i:06d}" or type(loc["rtf_paragraph"]) is not int or loc["rtf_paragraph"]!=i
                or type(lo) is not int or type(hi) is not int or not previous<=lo<hi<=payload["bytes"]):
                raise ValueError()
            previous=hi;start=cursor
            while cursor<len(blocks) and blocks[cursor]["locator"]["unit_id"]==loc["unit_id"]:
                cursor+=1
            t="".join(b["raw_text"] for b in blocks[start:cursor])
            if (not t or (i<count and not t.endswith("\n")) or BAD_CONTROL.search(t) or "\ufffd" in t
                or u["characters"]!=len(t) or u["text_sha256"]!=hashlib.sha256(t.encode()).hexdigest()
                or blocks[start:cursor]!=unit_blocks(loc,t,start)):
                raise ValueError()
            chars+=len(t);lines+=line_count(t)
            report.append({"unit_id":loc["unit_id"],"required":True,"state":"EXTRACTED"})
        if cursor!=len(blocks) or chars!=payload["characters"] or chars>max_chars or lines!=payload["lines"]:
            raise ValueError()
    except (KeyError,TypeError,ValueError,UnicodeError,OSError,AttributeError):
        reject("PROVENANCE_OR_COVERAGE_INVALID")
    return {"expected_units":count,"processed_units":count,"missing_units":[],"units":report,
            "unit_coverage":1.0,"byte_coverage":None,"roundtrip_sha256_match":None,
            "repeat_extraction_match":True,"locators_valid":True,"lines":lines,"characters":chars,
            "scope":"RTF_LEXICAL_PARAGRAPH_COVERAGE_ONLY","semantic_quality":"NOT_ASSESSED"}
