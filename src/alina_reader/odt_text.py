"""DR-15.06: bounded OpenDocument Text lexical reader, ODF 1.2–1.4."""
from __future__ import annotations

import hashlib
import re
import stat
import zipfile
from xml.etree import ElementTree as ET
from .core import BAD_CONTROL, BLOCK_CHARS, MAX_CHARS, ReaderError, sha256_file, line_count

O="{urn:oasis:names:tc:opendocument:xmlns:office:1.0}"
T="{urn:oasis:names:tc:opendocument:xmlns:text:1.0}"
M="{urn:oasis:names:tc:opendocument:xmlns:manifest:1.0}"
L="{http://www.w3.org/1999/xlink}"
STYLE="{urn:oasis:names:tc:opendocument:xmlns:style:1.0}"
DRAW="{urn:oasis:names:tc:opendocument:xmlns:drawing:1.0}"
SCRIPT="{urn:oasis:names:tc:opendocument:xmlns:script:1.0}"
METHOD="odt-stdlib-paragraphs-v1"
ENCODING="ODT_XML_UTF8"
SCOPE="ODT_BODY_PARAGRAPH_COVERAGE_ONLY"
MAX_XML=4*1024*1024
MAX_UNITS=10000

def reject(code="ODT_COMPLEX_CONTENT"):
    raise ReaderError(code, review=True)

def check_header(path):
    with path.open("rb") as f:
        if f.read(4)!=b"PK\x03\x04":
            raise ReaderError("UNSUPPORTED_FORMAT")

def safe_name(n):
    if not re.fullmatch(r"[A-Za-z0-9_./\[\]-]{1,240}",n) or any(p in {"",".",".."} for p in n.split("/")):
        reject("ODT_UNSAFE_PATH")
    return n

def inspect(z):
    infos=z.infolist()
    if not infos or len(infos)>128 or sum(i.file_size for i in infos)>32*1024*1024:
        reject("LIMIT_EXCEEDED")
    names=set()
    for i in infos:
        # Known empty LibreOffice configuration directory, never read/extracted.
        empty_dir=i.orig_filename=="Configurations2/" and i.file_size==0
        n=i.orig_filename if empty_dir else safe_name(i.orig_filename)
        if n!=i.filename or stat.S_IFMT(i.external_attr>>16) not in ((0,stat.S_IFDIR) if empty_dir else (0,stat.S_IFREG)):
            reject("ODT_UNSAFE_PATH")
        if n.casefold() in names:
            reject("ODT_INVALID")
        names.add(n.casefold())
        if i.file_size>MAX_XML:
            reject("LIMIT_EXCEEDED")
        if i.flag_bits & 1 or i.compress_type not in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED):
            reject()
    return {i.filename for i in infos}

def xml(z,name,tag=None):
    raw=z.read(name)
    if len(raw)>MAX_XML:
        reject("LIMIT_EXCEEDED")
    text=raw.decode("utf-8-sig")
    if re.search(r"<!\s*(DOCTYPE|ENTITY)",text,re.I) or BAD_CONTROL.search(text) or "\ufffd" in text:
        reject("ODT_INVALID")
    decl=re.match(r"^<\?xml\s+[^?]*\?>",text)
    if decl and re.search(r'encoding\s*=\s*["\'](?!utf-8["\'])',decl.group(),re.I):
        reject("ODT_INVALID")
    if "<?" in (text[decl.end():] if decl else text):
        reject()
    root=ET.fromstring(text)
    if tag and root.tag!=tag:
        reject("ODT_INVALID")
    stack=[(root,1)]; count=0
    while stack:
        node,dep=stack.pop();count+=1
        if count>100000 or dep>64:
            reject("LIMIT_EXCEEDED")
        stack.extend((c,dep+1) for c in node)
    return root

def children(e,allowed):
    if any(c.tag not in allowed for c in e) or (e.text or "").strip() or any((c.tail or "").strip() for c in e):
        reject()

def one(e,tag,required=True):
    found=e.findall(tag)
    if len(found)>1 or (required and not found):
        reject("ODT_INVALID")
    return found[0] if found else None

def blocks_for(loc,t,offset):
    return [{"block_id":f"B{offset+i+1:06d}","ordinal":offset+i+1,"kind":"text","method":METHOD,
             "method_version":"0.1.0","raw_text":t[start:start+BLOCK_CHARS],
             "locator":{**loc,"char_start":start,"char_end_exclusive":min(start+BLOCK_CHARS,len(t))}}
            for i,start in enumerate(range(0,len(t),BLOCK_CHARS))]

MIME="application/vnd.oasis.opendocument.text"
PART="content.xml"
SAFE={"content.xml":"text/xml","styles.xml":"text/xml","meta.xml":"text/xml",
      "settings.xml":"text/xml","Thumbnails/thumbnail.png":"image/png",
      "manifest.rdf":"application/rdf+xml","Configurations2/":"application/vnd.sun.xml.ui.configuration"}
REQUIRED={"mimetype","META-INF/manifest.xml",PART}
VERSION={"1.2","1.3","1.4"}

def inert(root):
    # No scripts, links, header/footer body or embedded objects hidden in ancillary parts.
    for n in root.iter():
        if n.tag.startswith((SCRIPT,DRAW)) or n.tag in {O+"scripts",O+"event-listeners",T+"p",T+"h",T+"section",T+"list"}:
            reject()
        if any(k.startswith((L,SCRIPT)) for k in n.attrib):
            reject()

def package(z):
    names=inspect(z);infos=z.infolist()
    if not REQUIRED<=names or names-REQUIRED-set(SAFE): reject()
    first=infos[0]
    if first.filename!="mimetype" or first.header_offset!=0 or first.compress_type!=zipfile.ZIP_STORED or first.extra:
        reject("ODT_INVALID")
    # Validate local ZIP header extra field too, not only central directory metadata.
    z.fp.seek(first.header_offset)
    header=z.fp.read(30)
    if len(header)!=30 or header[:4]!=b"PK\x03\x04" or int.from_bytes(header[28:30],"little")!=0:
        reject("ODT_INVALID")
    if z.read("mimetype")!=MIME.encode("ascii"): reject()
    manifest=xml(z,"META-INF/manifest.xml",M+"manifest")
    children(manifest,{M+"file-entry"})
    if manifest.get(M+"version") not in VERSION: reject()
    entries={}
    for e in manifest:
        if len(e) or set(e.attrib)-{M+"full-path",M+"media-type",M+"version"}: reject()
        n=e.attrib[M+"full-path"]
        if n not in {"/","Configurations2/"}: safe_name(n)
        if n in entries: reject("ODT_INVALID")
        entries[n]=e.attrib[M+"media-type"]
        if e.get(M+"version",manifest.get(M+"version")) not in VERSION: reject()
    if entries.get("/")!=MIME or set(entries)!=(names-{"mimetype","META-INF/manifest.xml"})|{"/"}:
        reject("ODT_INVALID")
    for n,k in entries.items():
        if n=="/": continue
        if SAFE.get(n)!=k: reject()
        if n==PART: continue
        if n in {"Thumbnails/thumbnail.png","Configurations2/"}: continue  # bounded inert bytes, never decoded
        root_tag={"styles.xml":O+"document-styles","meta.xml":O+"document-meta",
                  "settings.xml":O+"document-settings","manifest.rdf":"{http://www.w3.org/1999/02/22-rdf-syntax-ns#}RDF"}[n]
        inert(xml(z,n,root_tag))
    root=xml(z,PART,O+"document-content")
    if root.get(O+"version") not in VERSION: reject()
    children(root,{O+"body",O+"automatic-styles",O+"font-face-decls",O+"scripts"})
    scripts=one(root,O+"scripts",False)
    if scripts is not None and (len(scripts) or scripts.attrib or (scripts.text or "").strip()): reject()
    for n in root:
        if n.tag not in {O+"body",O+"scripts"}: inert(n)
    body=one(root,O+"body");children(body,{O+"text"})
    content=one(body,O+"text")
    if content.attrib: reject()
    children(content,{T+"p",T+"h",T+"sequence-decls"})
    seq=one(content,T+"sequence-decls",False)
    if seq is not None:
        children(seq,{T+"sequence-decl"})
        if any(len(x) or (x.text or "").strip() or set(x.attrib)-{T+"name",T+"display-outline-level",T+"separation-character"} for x in seq):
            reject()
    return content

def paragraph(p,max_chars):
    """ODF 1.3 §6.1.2–5: collapse normal XML whitespace, expand explicit markers."""
    parts=[];pending=[];size=0
    def add(t):
        nonlocal size
        size+=len(t)
        if size>max_chars: reject("LIMIT_EXCEEDED")
        parts.append(t)
    def flush(last=False):
        if not pending: return
        t=re.sub(r"[ \t\r\n]+"," ","".join(pending));pending.clear()
        if not parts: t=t.lstrip(" ")
        if last: t=t.rstrip(" ")
        if t: add(t)
    def walk(e):
        pending.append(e.text or "")
        for c in e:
            if c.tag==T+"span":
                if set(c.attrib)-{T+"style-name"}: reject()
                walk(c)
            elif c.tag in {T+"s",T+"tab",T+"line-break"}:
                if len(c) or c.text: reject()
                flush()
                if c.tag==T+"s":
                    n=c.get(T+"c","1")
                    if set(c.attrib)-{T+"c"} or not re.fullmatch(r"[1-9][0-9]{0,6}",n): reject("ODT_INVALID")
                    count=int(n)
                    if count>max_chars-size: reject("LIMIT_EXCEEDED")
                    add(" "*count)
                elif c.tag==T+"tab":
                    if set(c.attrib)-{T+"tab-ref"}: reject()
                    add("\t")
                else:
                    if c.attrib: reject()
                    add("\n")
            else: reject()
            pending.append(c.tail or "")
    walk(p);flush(last=True);add("\n")
    t="".join(parts)
    if BAD_CONTROL.search(t) or "\ufffd" in t: reject("ODT_TEXT_INVALID")
    return t

def extract_odt(path,hint="auto",max_chars=MAX_CHARS):
    check_header(path)
    if hint!="auto": reject("ENCODING_INVALID")
    try:
        with zipfile.ZipFile(path) as z:
            content=package(z)
            units=[];blocks=[];chars=lines=0
            for index,p in enumerate(content,1):
                if p.tag==T+"sequence-decls": continue
                kind="heading" if p.tag==T+"h" else "paragraph"
                allowed={T+"style-name"}
                level=None
                if kind=="heading":
                    allowed.add(T+"outline-level")
                    value=p.get(T+"outline-level")
                    if value is None or not re.fullmatch(r"[1-9][0-9]?",value) or not 1<=int(value)<=10: reject("ODT_INVALID")
                    level=int(value)
                if set(p.attrib)-allowed: reject()
                if len(units)>=MAX_UNITS: reject("LIMIT_EXCEEDED")
                t=paragraph(p,max_chars-chars)
                loc={"unit_id":f"O{len(units)+1:06d}","member":PART,"body_index":index,
                     "element":kind,"outline_level":level}
                units.append({**loc,"characters":len(t),"text_sha256":hashlib.sha256(t.encode()).hexdigest()})
                blocks.extend(blocks_for(loc,t,len(blocks)))
                chars+=len(t);lines+=line_count(t)
            if not units or not any(b["raw_text"].strip() for b in blocks): reject("EMPTY_INPUT")
        return {"format":"odt","encoding":ENCODING,"bom_hex":"","bytes":path.stat().st_size,"input_sha256":sha256_file(path),
                "unit_count":len(units),"units":units,"blocks":blocks,"characters":chars,"lines":lines}
    except ReaderError: raise
    except (zipfile.BadZipFile,RuntimeError,KeyError,OSError,ValueError,TypeError,NotImplementedError,ET.ParseError,UnicodeError):
        reject("ODT_INVALID")

def verify_odt(path,payload,repeated,expected_sha,max_chars):
    try:
        if (payload!=repeated or payload["format"]!="odt" or payload["encoding"]!=ENCODING or payload["bom_hex"]!=""
            or payload["input_sha256"]!=expected_sha or sha256_file(path)!=expected_sha or payload["bytes"]!=path.stat().st_size):
            raise ValueError()
        units=payload["units"];blocks=payload["blocks"]
        if not 1<=len(units)==payload["unit_count"]<=MAX_UNITS: raise ValueError()
        cursor=chars=lines=prev=0;report=[]
        for idx,u in enumerate(units,1):
            loc={k:v for k,v in u.items() if k not in ("characters","text_sha256")}
            if (set(loc)!={"unit_id","member","body_index","element","outline_level"}
                or loc["unit_id"]!=f"O{idx:06d}" or loc["member"]!=PART or type(loc["body_index"]) is not int or loc["body_index"]<=prev
                or loc["element"] not in {"paragraph","heading"} or
                (loc["element"]=="paragraph" and loc["outline_level"] is not None) or
                (loc["element"]=="heading" and (type(loc["outline_level"]) is not int or not 1<=loc["outline_level"]<=10))):
                raise ValueError()
            prev=loc["body_index"];start=cursor
            while cursor<len(blocks) and blocks[cursor]["locator"]["unit_id"]==loc["unit_id"]: cursor+=1
            t="".join(b["raw_text"] for b in blocks[start:cursor])
            if (not t.endswith("\n") or BAD_CONTROL.search(t) or "\ufffd" in t or len(t)!=u["characters"]
                or hashlib.sha256(t.encode()).hexdigest()!=u["text_sha256"] or blocks[start:cursor]!=blocks_for(loc,t,start)):
                raise ValueError()
            chars+=len(t);lines+=line_count(t);report.append({"unit_id":loc["unit_id"],"required":True,"state":"EXTRACTED"})
        if cursor!=len(blocks) or chars!=payload["characters"] or chars>max_chars or lines!=payload["lines"]: raise ValueError()
    except (ReaderError,KeyError,IndexError,TypeError,ValueError,UnicodeError,OSError,AttributeError): reject("PROVENANCE_OR_COVERAGE_INVALID")
    return {"expected_units":len(units),"processed_units":len(units),"missing_units":[],"units":report,"unit_coverage":1.0,
            "byte_coverage":None,"roundtrip_sha256_match":None,"repeat_extraction_match":True,"locators_valid":True,
            "lines":lines,"characters":chars,"scope":SCOPE,"semantic_quality":"NOT_ASSESSED","visual_layout":"NOT_ASSESSED"}
