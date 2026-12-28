"""DR-15.07: bounded OpenDocument Spreadsheet lexical reader, ODF 1.2–1.4."""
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
B="{urn:oasis:names:tc:opendocument:xmlns:table:1.0}"
CALC="{urn:org:documentfoundation:names:experimental:calc:xmlns:calcext:1.0}"
FORM="{urn:oasis:names:tc:opendocument:xmlns:form:1.0}"
METHOD="ods-stdlib-cells-v1"
ENCODING="ODS_XML_UTF8"
SCOPE="ODS_LEXICAL_CELL_COVERAGE_ONLY"
MAX_XML=4*1024*1024
MAX_UNITS=10000
MAX_SHEETS=64
MAX_ROWS=1048576
MAX_COLS=16384

def reject(code="ODS_COMPLEX_CONTENT"):
    raise ReaderError(code, review=True)

def check_header(path):
    with path.open("rb") as f:
        if f.read(4)!=b"PK\x03\x04":
            raise ReaderError("UNSUPPORTED_FORMAT")

def safe_name(n):
    if not re.fullmatch(r"[A-Za-z0-9_./\[\]-]{1,240}",n) or any(p in {"",".",".."} for p in n.split("/")):
        reject("ODS_UNSAFE_PATH")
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
            reject("ODS_UNSAFE_PATH")
        if n.casefold() in names:
            reject("ODS_INVALID")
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
        reject("ODS_INVALID")
    decl=re.match(r"^<\?xml\s+[^?]*\?>",text)
    if decl and re.search(r'encoding\s*=\s*["\'](?!utf-8["\'])',decl.group(),re.I):
        reject("ODS_INVALID")
    if "<?" in (text[decl.end():] if decl else text):
        reject()
    root=ET.fromstring(text)
    if tag and root.tag!=tag:
        reject("ODS_INVALID")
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
        reject("ODS_INVALID")
    return found[0] if found else None

def blocks_for(loc,t,offset):
    return [{"block_id":f"B{offset+i+1:06d}","ordinal":offset+i+1,"kind":"text","method":METHOD,
             "method_version":"0.1.0","raw_text":t[start:start+BLOCK_CHARS],
             "locator":{**loc,"char_start":start,"char_end_exclusive":min(start+BLOCK_CHARS,len(t))}}
            for i,start in enumerate(range(0,len(t),BLOCK_CHARS))]

MIME="application/vnd.oasis.opendocument.spreadsheet"
PART="content.xml"
SAFE={"content.xml":"text/xml","styles.xml":"text/xml","meta.xml":"text/xml",
      "settings.xml":"text/xml","Thumbnails/thumbnail.png":"image/png",
      "manifest.rdf":"application/rdf+xml","Configurations2/":"application/vnd.sun.xml.ui.configuration"}
REQUIRED={"mimetype","META-INF/manifest.xml",PART}
VERSION={"1.2","1.3","1.4"}

def inert(root):
    # Calc print-template header/footer fields are deliberately outside cell coverage.
    print_nodes={STYLE+x for x in ("header","footer","header-left","footer-left","header-first","footer-first")}
    print_allowed={STYLE+x for x in ("region-left","region-center","region-right")}|{T+x for x in ("p","span","s","tab","line-break","sheet-name","title","page-number","page-count","date","time")}
    def walk(n,printing=False):
        if root.tag==O+"document-styles" and n.tag in print_nodes: printing=True
        elif printing and n.tag not in print_allowed: reject()
        if n.tag.startswith(SCRIPT) or (n.tag.startswith(DRAW) and n.tag!=DRAW+"marker") or n.tag in {O+"scripts",O+"event-listeners",T+"h",T+"section",T+"list"} or (n.tag==T+"p" and not printing):
            reject()
        if n.get(B+"display","true") not in {"true","1"}: reject()
        if any(k.startswith((L,SCRIPT)) for k in n.attrib): reject()
        for c in n: walk(c,printing)
    walk(root)

def package(z):
    names=inspect(z);infos=z.infolist()
    if not REQUIRED<=names or names-REQUIRED-set(SAFE): reject()
    first=infos[0]
    if first.filename!="mimetype" or first.header_offset!=0 or first.compress_type!=zipfile.ZIP_STORED or first.extra:
        reject("ODS_INVALID")
    # Validate local ZIP header extra field too, not only central directory metadata.
    z.fp.seek(first.header_offset)
    header=z.fp.read(30)
    if len(header)!=30 or header[:4]!=b"PK\x03\x04" or int.from_bytes(header[28:30],"little")!=0:
        reject("ODS_INVALID")
    if z.read("mimetype")!=MIME.encode("ascii"): reject()
    manifest=xml(z,"META-INF/manifest.xml",M+"manifest")
    children(manifest,{M+"file-entry"})
    if manifest.get(M+"version") not in VERSION: reject()
    entries={}
    for e in manifest:
        if len(e) or set(e.attrib)-{M+"full-path",M+"media-type",M+"version"}: reject()
        n=e.attrib[M+"full-path"]
        if n not in {"/","Configurations2/"}: safe_name(n)
        if n in entries: reject("ODS_INVALID")
        entries[n]=e.attrib[M+"media-type"]
        if e.get(M+"version",manifest.get(M+"version")) not in VERSION: reject()
    if entries.get("/")!=MIME or set(entries)!=(names-{"mimetype","META-INF/manifest.xml"})|{"/"}:
        reject("ODS_INVALID")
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
    body=one(root,O+"body");children(body,{O+"spreadsheet"})
    content=one(body,O+"spreadsheet")
    if content.attrib: reject()
    children(content,{B+"table",B+"calculation-settings",B+"named-expressions"})
    settings=one(content,B+"calculation-settings",False)
    if settings is not None:
        children(settings,{B+"iteration"})
        if any(not k.startswith(B) for k in settings.attrib): reject()
        iteration=one(settings,B+"iteration",False)
        if iteration is not None and (len(iteration) or (iteration.text or "").strip() or set(iteration.attrib)-{B+"status",B+"steps",B+"maximum-difference"}): reject()
    named=one(content,B+"named-expressions",False)
    if named is not None and (len(named) or named.attrib or (named.text or "").strip()): reject()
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
                    if set(c.attrib)-{T+"c"} or not re.fullmatch(r"[1-9][0-9]{0,6}",n): reject("ODS_INVALID")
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
    if BAD_CONTROL.search(t) or "\ufffd" in t: reject("ODS_TEXT_INVALID")
    return t


TYPES={"string":O+"string-value","float":O+"value","percentage":O+"value","currency":O+"value","boolean":O+"boolean-value"}
VALUE_ATTRS=set(TYPES.values())|{O+"date-value",O+"time-value"}
NUMBER=re.compile(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[Ee][+-]?[0-9]+)?")

def repeat(e,key,limit):
    v=e.get(B+key,"1")
    if not re.fullmatch(r"[1-9][0-9]{0,7}",v): reject("ODS_INVALID")
    n=int(v)
    if n>limit: reject("LIMIT_EXCEEDED")
    return n

def safe_text(v):
    if v is not None and (BAD_CONTROL.search(v) or "\ufffd" in v): reject("ODS_TEXT_INVALID")
    if v is not None and len(v)>32767: reject("LIMIT_EXCEEDED")
    return v

def address(r,c):
    out=""
    while c:
        c,x=divmod(c-1,26);out=chr(65+x)+out
    return out+str(r)

def cell(c,max_chars):
    allowed={B+"style-name",B+"number-columns-repeated",B+"formula",O+"value-type",O+"currency",CALC+"value-type"}|VALUE_ATTRS
    if set(c.attrib)-allowed: reject()
    children(c,{T+"p"})
    pars=[];remaining=min(max_chars,32768)
    for p in c:
        if set(p.attrib)-{T+"style-name"}: reject()
        t=paragraph(p,remaining);remaining-=len(t);pars.append(t)
    display=safe_text("".join(pars)[:-1]) if pars else None
    kind=c.get(O+"value-type")
    formula=safe_text(c.get(B+"formula"))
    if formula is not None and (not formula.startswith("of:=") or len(formula)<=4 or "\n" in formula or "\r" in formula): reject()
    if c.get(CALC+"value-type",kind)!=kind: reject()
    present={k for k in VALUE_ATTRS if k in c.attrib}
    currency=safe_text(c.get(O+"currency"))
    if kind is None:
        if present or currency is not None or display is not None: reject("ODS_INVALID")
        if formula is None: return None
        kind="untyped";value=None
    else:
        if kind not in TYPES: reject()
        key=TYPES[kind]
        if present-{key}: reject("ODS_INVALID")
        value=safe_text(c.get(key))
        if kind=="string":
            if value is None: value=display
        elif value is not None:
            if kind=="boolean":
                if value not in {"true","false","1","0"}: reject("ODS_INVALID")
            elif not NUMBER.fullmatch(value): reject("ODS_INVALID")
        if kind=="currency":
            if currency is None or not re.fullmatch(r"[A-Z]{3}",currency): reject("ODS_INVALID")
        elif currency is not None: reject("ODS_INVALID")
        if value is None and (formula is None or display is not None): reject("ODS_INVALID")
    # Keep formula/cache distinct; display text is an uninterpreted observation, not a recalculation.
    if formula is not None:
        return kind,formula,value,display,currency,formula+"\n"
    return kind,None,None,display if display!=value else None,currency,value+"\n"

def extract_ods(path,hint="auto",max_chars=MAX_CHARS):
    check_header(path)
    if hint!="auto": reject("ENCODING_INVALID")
    try:
        with zipfile.ZipFile(path) as z:
            book=package(z)
            sheets=book.findall(B+"table")
            if not 1<=len(sheets)<=MAX_SHEETS: reject("LIMIT_EXCEEDED")
            units=[];blocks=[];summary=[];seen=set();chars=lines=metadata=0
            for index,sh in enumerate(sheets,1):
                if set(sh.attrib)-{B+"name",B+"style-name",B+"print",B+"print-ranges"}: reject()
                name=safe_text(sh.attrib[B+"name"])
                if not 1<=len(name)<=128 or name.casefold() in seen or "\n" in name or "\t" in name: reject("ODS_INVALID")
                seen.add(name.casefold())
                children(sh,{B+"table-column",B+"table-row",O+"forms"})
                form=one(sh,O+"forms",False)
                if form is not None and (len(form) or (form.text or "").strip() or set(form.attrib)-{FORM+"automatic-focus",FORM+"apply-design-mode"} or any(v not in {"false","0"} for v in form.attrib.values())): reject()
                rownum=0;declared=0;first=len(units);started=False
                for item in sh:
                    if item.tag==O+"forms": continue
                    if item.tag==B+"table-column":
                        if started or len(item) or (item.text or "").strip() or set(item.attrib)-{B+"number-columns-repeated",B+"style-name",B+"default-cell-style-name",B+"visibility"} or item.get(B+"visibility","visible")!="visible": reject()
                        declared+=repeat(item,"number-columns-repeated",MAX_COLS)
                        if declared>MAX_COLS: reject("LIMIT_EXCEEDED")
                        continue
                    started=True
                    if set(item.attrib)-{B+"number-rows-repeated",B+"style-name",B+"default-cell-style-name",B+"visibility"} or item.get(B+"visibility","visible")!="visible": reject()
                    nr=repeat(item,"number-rows-repeated",MAX_ROWS)
                    if rownum+nr>MAX_ROWS: reject("LIMIT_EXCEEDED")
                    children(item,{B+"table-cell"})
                    col=0;entries=[];count=0
                    for c in item:
                        nc=repeat(c,"number-columns-repeated",MAX_COLS)
                        if col+nc>MAX_COLS: reject("LIMIT_EXCEEDED")
                        result=cell(c,max_chars)
                        if result is not None:
                            if result[1] is not None and (nr!=1 or nc!=1): reject()
                            entries.append((col+1,nc,result));count+=nc
                        col+=nc
                    if len(units)+nr*count>MAX_UNITS: reject("LIMIT_EXCEEDED")
                    # Never materialize trailing empty rows/cells (only coordinate arithmetic).
                    if entries:
                        for r in range(rownum+1,rownum+nr+1):
                            for c,nc,result in entries:
                                kind,formula,cached,display,currency,t=result
                                for colnum in range(c,c+nc):
                                    chars+=len(t);lines+=line_count(t)
                                    metadata+=len(formula or "")+len(cached or "")+len(display or "")
                                    if chars>max_chars or metadata>max_chars: reject("LIMIT_EXCEEDED")
                                    loc={"unit_id":f"C{len(units)+1:06d}","sheet_index":index,"sheet_name":name,"member":PART,"cell":address(r,colnum),
                                         "row":r,"column":colnum,"cell_type":kind,"formula":formula,"cached_value":cached,"display_text":display,"currency":currency}
                                    units.append({**loc,"characters":len(t),"text_sha256":hashlib.sha256(t.encode()).hexdigest()})
                                    blocks.extend(blocks_for(loc,t,len(blocks)))
                    rownum+=nr
                summary.append({"sheet_index":index,"sheet_name":name,"member":PART,"units":len(units)-first})
            if not units: reject("EMPTY_INPUT")
        return {"format":"ods","encoding":ENCODING,"bom_hex":"","bytes":path.stat().st_size,"input_sha256":sha256_file(path),
                "sheet_count":len(summary),"sheets":summary,"unit_count":len(units),"units":units,"blocks":blocks,"characters":chars,"lines":lines}
    except ReaderError: raise
    except (zipfile.BadZipFile,RuntimeError,KeyError,OSError,ValueError,TypeError,NotImplementedError,ET.ParseError,UnicodeError):
        reject("ODS_INVALID")

def verify_ods(path,payload,repeated,expected_sha,max_chars):
    try:
        if (payload!=repeated or payload["format"]!="ods" or payload["encoding"]!=ENCODING or payload["bom_hex"]!=""
            or payload["input_sha256"]!=expected_sha or sha256_file(path)!=expected_sha or payload["bytes"]!=path.stat().st_size):
            raise ValueError()
        units=payload["units"];blocks=payload["blocks"];sheets=payload["sheets"]
        if not 1<=len(units)==payload["unit_count"]<=MAX_UNITS or not 1<=len(sheets)==payload["sheet_count"]<=MAX_SHEETS: raise ValueError()
        cursor=chars=lines=idx=metadata=0;report=[];names=set()
        for si,sh in enumerate(sheets,1):
            if sh["sheet_index"]!=si or sh["member"]!=PART or sh["sheet_name"].casefold() in names or type(sh["units"]) is not int or sh["units"]<0: raise ValueError()
            names.add(sh["sheet_name"].casefold());prev=(0,0)
            for _ in range(sh["units"]):
                u=units[idx];idx+=1;loc={k:v for k,v in u.items() if k not in ("characters","text_sha256")}
                coord=(loc["row"],loc["column"])
                if (set(loc)!={"unit_id","sheet_index","sheet_name","member","cell","row","column","cell_type","formula","cached_value","display_text","currency"}
                    or loc["unit_id"]!=f"C{idx:06d}" or any(loc[k]!=sh[k] for k in ("sheet_index","sheet_name","member")) or coord<=prev
                    or any(type(v) is not int or not 1<=v<=limit for v,limit in zip(coord,(MAX_ROWS,MAX_COLS))) or loc["cell"]!=address(*coord)
                    or loc["cell_type"] not in set(TYPES)|{"untyped"}): raise ValueError()
                prev=coord;start=cursor
                while cursor<len(blocks) and blocks[cursor]["locator"]["unit_id"]==loc["unit_id"]: cursor+=1
                t="".join(b["raw_text"] for b in blocks[start:cursor])
                for k in ("formula","cached_value","display_text","currency"): safe_text(loc[k])
                metadata+=len(loc["formula"] or "")+len(loc["cached_value"] or "")+len(loc["display_text"] or "")
                if (not t.endswith("\n") or BAD_CONTROL.search(t) or "\ufffd" in t or len(t)!=u["characters"]
                    or (loc["formula"] is not None and t!=loc["formula"]+"\n") or (loc["formula"] is None and loc["cached_value"] is not None)
                    or hashlib.sha256(t.encode()).hexdigest()!=u["text_sha256"] or blocks[start:cursor]!=blocks_for(loc,t,start)): raise ValueError()
                chars+=len(t);lines+=line_count(t);report.append({"unit_id":loc["unit_id"],"required":True,"state":"EXTRACTED"})
        if idx!=len(units) or cursor!=len(blocks) or chars!=payload["characters"] or chars>max_chars or metadata>max_chars or lines!=payload["lines"]: raise ValueError()
    except (ReaderError,KeyError,IndexError,TypeError,ValueError,UnicodeError,OSError,AttributeError): reject("PROVENANCE_OR_COVERAGE_INVALID")
    return {"expected_units":idx,"processed_units":idx,"missing_units":[],"units":report,"unit_coverage":1.0,
            "byte_coverage":None,"roundtrip_sha256_match":None,"repeat_extraction_match":True,"locators_valid":True,
            "lines":lines,"characters":chars,"scope":SCOPE,"semantic_quality":"NOT_ASSESSED","formula_evaluation":"NOT_PERFORMED"}
