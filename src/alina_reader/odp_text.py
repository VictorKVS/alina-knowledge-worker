"""DR-15.08: bounded OpenDocument Presentation text reader, ODF 1.2–1.4."""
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
P="{urn:oasis:names:tc:opendocument:xmlns:presentation:1.0}"
SVG="{urn:oasis:names:tc:opendocument:xmlns:svg-compatible:1.0}"
SMIL="{urn:oasis:names:tc:opendocument:xmlns:smil-compatible:1.0}"
XML="{http://www.w3.org/XML/1998/namespace}"
LOEXT="{urn:org:documentfoundation:names:experimental:office:xmlns:loext:1.0}"
METHOD="odp-stdlib-slides-v1"
ENCODING="ODP_XML_UTF8"
SCOPE="ODP_SLIDE_PARAGRAPH_COVERAGE_ONLY"
MAX_XML=4*1024*1024
MAX_UNITS=10000
MAX_SLIDES=64

def reject(code="ODP_COMPLEX_CONTENT"):
    raise ReaderError(code, review=True)

def check_header(path):
    with path.open("rb") as f:
        if f.read(4)!=b"PK\x03\x04":
            raise ReaderError("UNSUPPORTED_FORMAT")

def safe_name(n):
    if not re.fullmatch(r"[A-Za-z0-9_./\[\]-]{1,240}",n) or any(p in {"",".",".."} for p in n.split("/")):
        reject("ODP_UNSAFE_PATH")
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
            reject("ODP_UNSAFE_PATH")
        if n.casefold() in names:
            reject("ODP_INVALID")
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
        reject("ODP_INVALID")
    decl=re.match(r"^<\?xml\s+[^?]*\?>",text)
    if decl and re.search(r'encoding\s*=\s*["\'](?!utf-8["\'])',decl.group(),re.I):
        reject("ODP_INVALID")
    if "<?" in (text[decl.end():] if decl else text):
        reject()
    root=ET.fromstring(text)
    if tag and root.tag!=tag:
        reject("ODP_INVALID")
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
        reject("ODP_INVALID")
    return found[0] if found else None

def blocks_for(loc,t,offset):
    return [{"block_id":f"B{offset+i+1:06d}","ordinal":offset+i+1,"kind":"text","method":METHOD,
             "method_version":"0.1.0","raw_text":t[start:start+BLOCK_CHARS],
             "locator":{**loc,"char_start":start,"char_end_exclusive":min(start+BLOCK_CHARS,len(t))}}
            for i,start in enumerate(range(0,len(t),BLOCK_CHARS))]

MIME="application/vnd.oasis.opendocument.presentation"
PART="content.xml"
SAFE={"content.xml":"text/xml","styles.xml":"text/xml","meta.xml":"text/xml",
      "settings.xml":"text/xml","Thumbnails/thumbnail.png":"image/png",
      "manifest.rdf":"application/rdf+xml","Configurations2/":"application/vnd.sun.xml.ui.configuration"}
REQUIRED={"mimetype","META-INF/manifest.xml",PART}
VERSION={"1.2","1.3","1.4"}

def inert(root):
    # Master/handout/notes layout text is outside slide paragraph coverage.
    # Known passive placeholders only; no external links, active markup or media.
    template_roots={STYLE+"master-page",STYLE+"handout-master"}
    geometry={DRAW+x for x in ("gradient","marker","layer-set","layer")}
    template_tags={DRAW+x for x in ("frame","text-box","page-thumbnail")}|{P+"notes"}|{T+x for x in ("p","h","span","s","tab","line-break","list","list-item","list-header","page-number","page-count","date","time","title","sheet-name")} | {P+x for x in ("date-time","footer","header")}|{LOEXT+x for x in ("theme","theme-colors","color")}
    def walk(n,template=False):
        if root.tag==O+"document-styles" and n.tag in template_roots: template=True
        elif template and n.tag not in template_tags: reject()
        if n.tag.startswith((SCRIPT,SMIL)) or (n.tag.startswith(DRAW) and n.tag not in geometry and not template) or n.tag in {O+"scripts",O+"event-listeners",O+"forms"} or (n.tag in {T+"p",T+"h",T+"section",T+"list"} and not template):
            reject()
        if n.get(DRAW+"display","always") not in {"always","true","1"} or n.get(P+"visibility","visible")!="visible": reject()
        if any(k.startswith((L,SCRIPT,SMIL)) for k in n.attrib): reject()
        for c in n: walk(c,template)
    walk(root)

def package(z):
    names=inspect(z);infos=z.infolist()
    if not REQUIRED<=names or names-REQUIRED-set(SAFE): reject()
    first=infos[0]
    if first.filename!="mimetype" or first.header_offset!=0 or first.compress_type!=zipfile.ZIP_STORED or first.extra:
        reject("ODP_INVALID")
    # Validate local ZIP header extra field too, not only central directory metadata.
    z.fp.seek(first.header_offset)
    header=z.fp.read(30)
    if len(header)!=30 or header[:4]!=b"PK\x03\x04" or int.from_bytes(header[28:30],"little")!=0:
        reject("ODP_INVALID")
    if z.read("mimetype")!=MIME.encode("ascii"): reject()
    manifest=xml(z,"META-INF/manifest.xml",M+"manifest")
    children(manifest,{M+"file-entry"})
    if manifest.get(M+"version") not in VERSION: reject()
    entries={}
    for e in manifest:
        if len(e) or set(e.attrib)-{M+"full-path",M+"media-type",M+"version"}: reject()
        n=e.attrib[M+"full-path"]
        if n not in {"/","Configurations2/"}: safe_name(n)
        if n in entries: reject("ODP_INVALID")
        entries[n]=e.attrib[M+"media-type"]
        if e.get(M+"version",manifest.get(M+"version")) not in VERSION: reject()
    if entries.get("/")!=MIME or set(entries)!=(names-{"mimetype","META-INF/manifest.xml"})|{"/"}:
        reject("ODP_INVALID")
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
    body=one(root,O+"body");children(body,{O+"presentation"})
    content=one(body,O+"presentation")
    if content.attrib: reject()
    children(content,{DRAW+"page",P+"settings"})
    settings=one(content,P+"settings",False)
    if settings is not None and (len(settings) or (settings.text or "").strip() or set(settings.attrib)-{P+"mouse-visible"}): reject()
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
                    if set(c.attrib)-{T+"c"} or not re.fullmatch(r"[1-9][0-9]{0,6}",n): reject("ODP_INVALID")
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
    if BAD_CONTROL.search(t) or "\ufffd" in t: reject("ODP_TEXT_INVALID")
    return t


FRAME_ATTR={DRAW+x for x in ("name","style-name","text-style-name","layer","transform","id","z-index")} | {SVG+x for x in ("x","y","width","height")} | {P+x for x in ("style-name","class","user-transformed","placeholder")} | {XML+"id"}
PAGE_ATTR={DRAW+x for x in ("name","style-name","master-page-name","id")} | {P+"presentation-page-layout-name",P+"visibility",XML+"id"}

def safe_label(n):
    if n is not None and (len(n)>240 or BAD_CONTROL.search(n) or "\ufffd" in n or any(c in n for c in "\r\n\t")): reject("ODP_TEXT_INVALID")
    return n

def frame_attrs(n):
    if set(n.attrib)-FRAME_ATTR or n.get(DRAW+"layer","layout") not in {"layout","backgroundobjects","background","controls","measurelines"}: reject()
    # Explicit placeholder is allowed but fields inside are not evaluated.
    if n.get(P+"placeholder","false") not in {"true","false","0","1"}: reject("ODP_INVALID")

def notes(n):
    # Only an empty note placeholder and the standard page-thumbnail reference.
    if set(n.attrib)-{DRAW+"style-name",STYLE+"page-layout-name"}: reject()
    children(n,{DRAW+"page-thumbnail",DRAW+"frame"})
    if len(n.findall(DRAW+"page-thumbnail"))>1 or len(n.findall(DRAW+"frame"))>1: reject()
    for c in n:
        if c.tag==DRAW+"page-thumbnail":
            if len(c) or (c.text or "").strip() or set(c.attrib)-(FRAME_ATTR|{DRAW+"page-number"}): reject()
        else:
            frame_attrs(c)
            if c.get(P+"class")!="notes" or c.get(P+"placeholder") not in {"true","1"}: reject()
            children(c,{DRAW+"text-box"})
            box=one(c,DRAW+"text-box")
            if box.attrib: reject()
            children(box,{T+"p"})
            if any(len(p) or (p.text or "").strip() or set(p.attrib)-{T+"style-name"} for p in box): reject()

def paras(node,depth=0):
    # Simple nested text lists: emit body paragraphs, not generated bullet numbers.
    if depth>16: reject("LIMIT_EXCEEDED")
    for p in node:
        if p.tag in {T+"p",T+"h"}:
            allowed={T+"style-name"}
            if p.tag==T+"h": allowed.add(T+"outline-level")
            if set(p.attrib)-allowed: reject()
            if p.tag==T+"h" and not re.fullmatch(r"[1-9]|10",p.get(T+"outline-level","")): reject("ODP_INVALID")
            yield p,depth
        elif p.tag==T+"list":
            if set(p.attrib)-{T+"style-name"}: reject()
            children(p,{T+"list-item"})
            for item in p:
                if item.attrib: reject()
                children(item,{T+"p",T+"h",T+"list"})
                yield from paras(item,depth+1)
        elif p.tag==DRAW+"enhanced-geometry":
            # Geometry is inert, not interpreted or executed. Only simple equations.
            children(p,{DRAW+"equation"})
            if any(not k.startswith((DRAW,SVG)) for k in p.attrib): reject()
            if any(len(e) or (e.text or "").strip() or set(e.attrib)-{DRAW+"name",DRAW+"formula"} for e in p): reject()
        else: reject()

def slide_rows(page):
    if set(page.attrib)-PAGE_ATTR or page.get(P+"visibility","visible")!="visible": reject()
    children(page,{DRAW+"frame",DRAW+"custom-shape",P+"notes"})
    one(page,P+"notes",False)
    i=0
    for shape in page:
        if shape.tag==P+"notes":
            notes(shape);continue
        i+=1;frame_attrs(shape);name=safe_label(shape.get(DRAW+"name"))
        if shape.tag==DRAW+"frame":
            children(shape,{DRAW+"text-box"})
            box=one(shape,DRAW+"text-box")
            if box.attrib: reject()
            children(box,{T+"p",T+"h",T+"list"})
        else:
            children(shape,{T+"p",T+"h",T+"list",DRAW+"enhanced-geometry"})
            one(shape,DRAW+"enhanced-geometry",False);box=shape
        for j,(p,depth) in enumerate(paras(box),1):
            yield i,name,j,depth,p

def extract_odp(path,hint="auto",max_chars=MAX_CHARS):
    check_header(path)
    if hint!="auto": reject("ENCODING_INVALID")
    try:
        with zipfile.ZipFile(path) as z:
            book=package(z);pages=book.findall(DRAW+"page")
            if not 1<=len(pages)<=MAX_SLIDES: reject("LIMIT_EXCEEDED")
            units=[];blocks=[];slides=[];chars=lines=0
            for index,page in enumerate(pages,1):
                name=safe_label(page.get(DRAW+"name"));first=len(units)
                for shape,shape_name,j,depth,p in slide_rows(page):
                    if len(units)>=MAX_UNITS: reject("LIMIT_EXCEEDED")
                    t=paragraph(p,max_chars-chars)
                    loc={"unit_id":f"P{len(units)+1:06d}","slide_index":index,"slide_name":name,"member":PART,
                         "shape_index":shape,"shape_name":shape_name,"paragraph":j,"list_depth":depth}
                    units.append({**loc,"characters":len(t),"text_sha256":hashlib.sha256(t.encode()).hexdigest()})
                    blocks.extend(blocks_for(loc,t,len(blocks)))
                    chars+=len(t);lines+=line_count(t)
                slides.append({"slide_index":index,"slide_name":name,"member":PART,"units":len(units)-first})
            if not units or not any(b["raw_text"].strip() for b in blocks): reject("EMPTY_INPUT")
        return {"format":"odp","encoding":ENCODING,"bom_hex":"","bytes":path.stat().st_size,"input_sha256":sha256_file(path),
                "slide_count":len(slides),"slides":slides,"unit_count":len(units),"units":units,"blocks":blocks,"characters":chars,"lines":lines}
    except ReaderError: raise
    except (zipfile.BadZipFile,RuntimeError,KeyError,OSError,ValueError,TypeError,NotImplementedError,ET.ParseError,UnicodeError):
        reject("ODP_INVALID")

def verify_odp(path,payload,repeated,expected_sha,max_chars):
    try:
        if (payload!=repeated or payload["format"]!="odp" or payload["encoding"]!=ENCODING or payload["bom_hex"]!=""
            or payload["input_sha256"]!=expected_sha or sha256_file(path)!=expected_sha or payload["bytes"]!=path.stat().st_size): raise ValueError()
        units=payload["units"];blocks=payload["blocks"];slides=payload["slides"]
        if not 1<=len(units)==payload["unit_count"]<=MAX_UNITS or not 1<=len(slides)==payload["slide_count"]<=MAX_SLIDES: raise ValueError()
        cursor=chars=lines=idx=0;report=[]
        for si,sl in enumerate(slides,1):
            if sl["slide_index"]!=si or sl["member"]!=PART or type(sl["units"]) is not int or sl["units"]<0: raise ValueError()
            safe_label(sl["slide_name"]);prev=(0,0);shapes={}
            for _ in range(sl["units"]):
                u=units[idx];idx+=1;loc={k:v for k,v in u.items() if k not in ("characters","text_sha256")}
                coord=(loc["shape_index"],loc["paragraph"])
                if (set(loc)!={"unit_id","slide_index","slide_name","member","shape_index","shape_name","paragraph","list_depth"}
                    or loc["unit_id"]!=f"P{idx:06d}" or any(loc[k]!=sl[k] for k in ("slide_index","slide_name","member"))
                    or any(type(v) is not int or v<1 for v in coord) or coord<=prev
                    or (coord[0]==prev[0] and coord[1]!=prev[1]+1) or (coord[0]!=prev[0] and coord[1]!=1)
                    or (coord[0] in shapes and shapes[coord[0]]!=loc["shape_name"])
                    or type(loc["list_depth"]) is not int or not 0<=loc["list_depth"]<=16): raise ValueError()
                safe_label(loc["shape_name"]);prev=coord;shapes[coord[0]]=loc["shape_name"];start=cursor
                while cursor<len(blocks) and blocks[cursor]["locator"]["unit_id"]==loc["unit_id"]: cursor+=1
                t="".join(b["raw_text"] for b in blocks[start:cursor])
                if (not t.endswith("\n") or BAD_CONTROL.search(t) or "\ufffd" in t or len(t)!=u["characters"]
                    or hashlib.sha256(t.encode()).hexdigest()!=u["text_sha256"] or blocks[start:cursor]!=blocks_for(loc,t,start)): raise ValueError()
                chars+=len(t);lines+=line_count(t);report.append({"unit_id":loc["unit_id"],"required":True,"state":"EXTRACTED"})
        if idx!=len(units) or cursor!=len(blocks) or chars!=payload["characters"] or chars>max_chars or lines!=payload["lines"]: raise ValueError()
    except (ReaderError,KeyError,IndexError,TypeError,ValueError,UnicodeError,OSError,AttributeError): reject("PROVENANCE_OR_COVERAGE_INVALID")
    return {"expected_units":idx,"processed_units":idx,"missing_units":[],"units":report,"unit_coverage":1.0,
            "byte_coverage":None,"roundtrip_sha256_match":None,"repeat_extraction_match":True,"locators_valid":True,
            "lines":lines,"characters":chars,"scope":SCOPE,"semantic_quality":"NOT_ASSESSED","visual_layout":"NOT_ASSESSED"}
