"""DR-15.04: bounded SpreadsheetML lexical cell reader; no calculation."""
from __future__ import annotations

import hashlib
import re
import stat
import zipfile
from xml.etree import ElementTree as ET
from .core import BAD_CONTROL, BLOCK_CHARS, MAX_CHARS, ReaderError, sha256_file, line_count

S="{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
R="{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
P="{http://schemas.openxmlformats.org/package/2006/relationships}"
T="{http://schemas.openxmlformats.org/package/2006/content-types}"
REL=R[1:-1]+"/"
METHOD="xlsx-stdlib-cells-v1"
ENCODING="XLSX_OOXML_UTF8"
SCOPE="XLSX_LEXICAL_CELL_COVERAGE_ONLY"
MAX_XML=4*1024*1024
MAX_CELLS=10000
MAX_SHEETS=64

def reject(code="XLSX_COMPLEX_CONTENT"):
    raise ReaderError(code, review=True)

def check_header(path):
    with path.open("rb") as f:
        if f.read(4)!=b"PK\x03\x04":
            raise ReaderError("UNSUPPORTED_FORMAT")

def safe_name(n):
    if not re.fullmatch(r"[A-Za-z0-9_./\[\]-]{1,240}",n) or any(p in {"",".",".."} for p in n.split("/")):
        reject("XLSX_UNSAFE_PATH")
    return n

def inspect(z):
    infos=z.infolist()
    if not infos or len(infos)>128 or sum(i.file_size for i in infos)>32*1024*1024:
        reject("LIMIT_EXCEEDED")
    names=set()
    for i in infos:
        n=safe_name(i.orig_filename)
        if n!=i.filename or stat.S_IFMT(i.external_attr>>16) not in (0,stat.S_IFREG):
            reject("XLSX_UNSAFE_PATH")
        if n.casefold() in names:
            reject("XLSX_INVALID")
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
        reject("XLSX_INVALID")
    decl=re.match(r"^<\?xml\s+[^?]*\?>",text)
    if decl and re.search(r'encoding\s*=\s*["\'](?!utf-8["\'])',decl.group(),re.I):
        reject("XLSX_INVALID")
    if "<?" in (text[decl.end():] if decl else text):
        reject()
    root=ET.fromstring(text)
    if tag and root.tag!=tag:
        reject("XLSX_INVALID")
    stack=[(root,1)]; count=0
    while stack:
        node,dep=stack.pop();count+=1
        if count>100000 or dep>64:
            reject("LIMIT_EXCEEDED")
        stack.extend((c,dep+1) for c in node)
    return root

def rels(z,name,prefix):
    out={}
    for e in xml(z,name,P+"Relationships"):
        if e.tag!=P+"Relationship" or set(e.attrib)-{"Id","Type","Target","TargetMode"}:
            reject("XLSX_INVALID")
        if e.get("TargetMode","Internal")!="Internal":
            reject()
        ident=e.attrib["Id"];kind=e.attrib["Type"];target=e.attrib["Target"]
        if not ident or ident in out:
            reject("XLSX_INVALID")
        target=safe_name(target[1:] if target.startswith("/") else prefix+target)
        out[ident]=(kind,target)
    return out

def children(e,allowed):
    if any(c.tag not in allowed for c in e) or (e.text or "").strip() or any((c.tail or "").strip() for c in e):
        reject()

def one(e,tag,required=True):
    found=e.findall(tag)
    if len(found)>1 or (required and not found):
        reject("XLSX_INVALID")
    return found[0] if found else None

def plain(e):
    if len(e):
        reject()
    t=e.text or ""
    if len(t)>32767: reject("LIMIT_EXCEEDED")
    if BAD_CONTROL.search(t) or "\ufffd" in t or re.search(r"_x[0-9a-fA-F]{4}_",t):
        reject("XLSX_TEXT_INVALID")
    return t

def string(e):
    children(e,{S+"t"})
    return plain(one(e,S+"t"))

def coordinates(ref):
    m=re.fullmatch(r"([A-Z]{1,3})([1-9][0-9]{0,6})",ref or "")
    if not m:
        reject("XLSX_INVALID")
    col=0
    for ch in m[1]: col=col*26+ord(ch)-64
    row=int(m[2])
    if col>16384 or row>1048576:
        reject("XLSX_INVALID")
    return row,col

def cell(c,strings):
    if set(c.attrib)-{"r","t","s"} or c.get("s","0")!="0":
        reject()
    children(c,{S+"v",S+"f",S+"is"})
    kind=c.get("t","n");v=one(c,S+"v",False);f=one(c,S+"f",False);inline=one(c,S+"is",False)
    value=plain(v) if v is not None else None
    formula=plain(f) if f is not None else None
    if f is not None and (f.attrib or not formula or kind not in {"n","b","str","e"} or inline is not None):
        reject()
    if kind=="inlineStr":
        if inline is None or v is not None or f is not None: reject("XLSX_INVALID")
        value=string(inline)
    elif inline is not None:
        reject("XLSX_INVALID")
    elif kind=="s":
        if value is None or not re.fullmatch(r"[0-9]{1,5}",value) or int(value)>=len(strings):
            reject("XLSX_INVALID")
        value=strings[int(value)]
    elif kind=="n":
        if value not in (None,"") and not re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[Ee][+-]?[0-9]+)?",value):
            reject("XLSX_INVALID")
    elif kind=="b":
        if value not in ("0","1") and not (f is not None and value in (None,"")):
            reject("XLSX_INVALID")
    elif kind not in {"str","e"}:
        reject()
    if f is not None:
        return kind,formula,None if value=="" and kind!="str" else value,"="+formula+"\n"
    if value is None:
        if kind=="n": return None
        reject("XLSX_INVALID")
    return kind,None,None,value+"\n"

def blocks_for(loc,t,offset):
    return [{"block_id":f"B{offset+i+1:06d}","ordinal":offset+i+1,"kind":"text","method":METHOD,
             "method_version":"0.1.0","raw_text":t[start:start+BLOCK_CHARS],
             "locator":{**loc,"char_start":start,"char_end_exclusive":min(start+BLOCK_CHARS,len(t))}}
            for i,start in enumerate(range(0,len(t),BLOCK_CHARS))]

def extract_xlsx(path,hint="auto",max_chars=MAX_CHARS):
    check_header(path)
    if hint!="auto": reject("ENCODING_INVALID")
    try:
        with zipfile.ZipFile(path) as z:
            names=inspect(z); used={"[Content_Types].xml","_rels/.rels","xl/workbook.xml","xl/_rels/workbook.xml.rels"}
            types=xml(z,"[Content_Types].xml",T+"Types")
            overrides={}
            for t in types:
                if t.tag==T+"Override":
                    part=t.attrib["PartName"];ct=t.attrib["ContentType"]
                    if not part.startswith("/") or part[1:] in overrides: reject("XLSX_INVALID")
                    overrides[safe_name(part[1:])]=ct
                elif t.tag!=T+"Default": reject("XLSX_INVALID")
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml."
            if overrides.get("xl/workbook.xml")!=mime+"sheet.main+xml": reject()
            rootrels=rels(z,"_rels/.rels","")
            if sum(v==(REL+"officeDocument","xl/workbook.xml") for v in rootrels.values())!=1: reject()
            for k,n in rootrels.values():
                if (k,n)==(REL+"officeDocument","xl/workbook.xml"): continue
                metadata={
                    ("http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties","docProps/core.xml"):"application/vnd.openxmlformats-package.core-properties+xml",
                    (REL+"extended-properties","docProps/app.xml"):"application/vnd.openxmlformats-officedocument.extended-properties+xml"}
                if (k,n) not in metadata or overrides.get(n)!=metadata[k,n]: reject()
                xml(z,n);used.add(n)
            book=xml(z,"xl/workbook.xml",S+"workbook")
            children(book,{S+"sheets",S+"bookViews",S+"workbookPr",S+"calcPr",S+"definedNames",S+"workbookProtection"})
            protection=one(book,S+"workbookProtection",False)
            if protection is not None and (len(protection) or protection.attrib or (protection.text or "").strip()): reject()
            defined=one(book,S+"definedNames",False)
            if defined is not None and (len(defined) or (defined.text or "").strip()): reject()
            sheets=one(book,S+"sheets");children(sheets,{S+"sheet"})
            if not 1<=len(sheets)<=MAX_SHEETS: reject("LIMIT_EXCEEDED")
            links=rels(z,"xl/_rels/workbook.xml.rels","xl/")
            if len({v[1] for v in links.values()})!=len(links): reject("XLSX_INVALID")
            # These parts are inert; only raw unstyled lexical cell values are claimed.
            for ident,(k,n) in list(links.items()):
                if k not in {REL+"styles",REL+"theme"}: continue
                expected=mime+"styles+xml" if k==REL+"styles" else "application/vnd.openxmlformats-officedocument.theme+xml"
                if overrides.get(n)!=expected: reject()
                xml(z,n);used.add(n);del links[ident]
            strings=[]; shared=[(i,n) for i,(k,n) in links.items() if k==REL+"sharedStrings"]
            if len(shared)>1: reject("XLSX_INVALID")
            if shared:
                ident,n=shared[0]
                if overrides.get(n)!=mime+"sharedStrings+xml": reject("XLSX_INVALID")
                ss=xml(z,n,S+"sst");children(ss,{S+"si"})
                strings=[string(x) for x in ss];used.add(n);del links[ident]
                if len(strings)>MAX_CELLS: reject("LIMIT_EXCEEDED")
            units=[];blocks=[];summary=[];seen=set();ids=set();chars=lines=metadata_chars=0
            for index,sh in enumerate(sheets,1):
                if set(sh.attrib)-{"name","sheetId",R+"id","state"} or sh.get("state","visible")!="visible" or len(sh):
                    reject()
                name=sh.attrib["name"];sid=sh.attrib["sheetId"]
                if not 1<=len(name)<=31 or BAD_CONTROL.search(name) or name.casefold() in seen or sid in ids:
                    reject("XLSX_INVALID")
                seen.add(name.casefold());ids.add(sid)
                k,member=links.pop(sh.attrib[R+"id"])
                if k!=REL+"worksheet" or overrides.get(member)!=mime+"worksheet+xml": reject()
                used.add(member)
                sheet=xml(z,member,S+"worksheet")
                children(sheet,{S+"sheetData",S+"dimension",S+"sheetViews",S+"sheetFormatPr",S+"pageMargins",S+"sheetPr"})
                data=one(sheet,S+"sheetData");children(data,{S+"row"})
                prevrow=0;first=len(units)
                for row in data:
                    if set(row.attrib)-{"r","spans"}: reject()
                    rn=row.attrib["r"]
                    if not re.fullmatch(r"[1-9][0-9]{0,6}",rn) or not prevrow<int(rn)<=1048576: reject("XLSX_INVALID")
                    prevrow=int(rn);prevcol=0;children(row,{S+"c"})
                    for c in row:
                        ref=c.attrib["r"];r,col=coordinates(ref)
                        if r!=prevrow or col<=prevcol: reject("XLSX_INVALID")
                        prevcol=col
                        result=cell(c,strings)
                        if result is None: continue
                        kind,formula,cached,t=result
                        chars+=len(t);lines+=line_count(t)
                        metadata_chars+=len(formula or "")+len(cached or "")
                        if metadata_chars>max_chars or chars>max_chars or len(units)>=MAX_CELLS: reject("LIMIT_EXCEEDED")
                        loc={"unit_id":f"X{len(units)+1:06d}","sheet_index":index,"sheet_name":name,"member":member,
                             "cell":ref,"cell_type":kind,"formula":formula,"cached_value":cached}
                        units.append({**loc,"characters":len(t),"text_sha256":hashlib.sha256(t.encode()).hexdigest()})
                        blocks.extend(blocks_for(loc,t,len(blocks)))
                summary.append({"sheet_index":index,"sheet_name":name,"member":member,"units":len(units)-first})
            if links or used!=names or set(overrides)!=used-{"[Content_Types].xml","_rels/.rels","xl/_rels/workbook.xml.rels"}:
                reject()
            if not units: reject("EMPTY_INPUT")
        return {"format":"xlsx","encoding":ENCODING,"bom_hex":"","bytes":path.stat().st_size,"input_sha256":sha256_file(path),
                "sheet_count":len(summary),"sheets":summary,"unit_count":len(units),"units":units,"blocks":blocks,"characters":chars,"lines":lines}
    except ReaderError: raise
    except (zipfile.BadZipFile,RuntimeError,KeyError,OSError,ValueError,TypeError,NotImplementedError,ET.ParseError,UnicodeError):
        reject("XLSX_INVALID")

def verify_xlsx(path,payload,repeated,expected_sha,max_chars):
    try:
        if (payload!=repeated or payload["format"]!="xlsx" or payload["encoding"]!=ENCODING or payload["bom_hex"]!=""
            or payload["input_sha256"]!=expected_sha or sha256_file(path)!=expected_sha or payload["bytes"]!=path.stat().st_size):
            raise ValueError()
        units=payload["units"];blocks=payload["blocks"];sheets=payload["sheets"]
        if not 1<=len(units)==payload["unit_count"]<=MAX_CELLS or not 1<=len(sheets)==payload["sheet_count"]<=MAX_SHEETS:
            raise ValueError()
        cursor=chars=lines=idx=0;report=[];members=set();names=set()
        for si,sh in enumerate(sheets,1):
            if sh["sheet_index"]!=si or sh["member"] in members or sh["sheet_name"].casefold() in names or type(sh["units"]) is not int or sh["units"]<0:
                raise ValueError()
            members.add(sh["member"]);names.add(sh["sheet_name"].casefold());prev=(0,0)
            for _ in range(sh["units"]):
                u=units[idx];idx+=1
                loc={k:v for k,v in u.items() if k not in ("characters","text_sha256")}
                coord=coordinates(loc["cell"])
                if (set(loc)!={"unit_id","sheet_index","sheet_name","member","cell","cell_type","formula","cached_value"}
                    or loc["unit_id"]!=f"X{idx:06d}" or any(loc[k]!=sh[k] for k in ("sheet_index","sheet_name","member")) or coord<=prev
                    or loc["cell_type"] not in {"n","b","s","inlineStr","str","e"}):
                    raise ValueError()
                prev=coord;start=cursor
                while cursor<len(blocks) and blocks[cursor]["locator"]["unit_id"]==loc["unit_id"]: cursor+=1
                t="".join(b["raw_text"] for b in blocks[start:cursor])
                if (not t.endswith("\n") or BAD_CONTROL.search(t) or "\ufffd" in t or len(t)!=u["characters"]
                    or (loc["formula"] is not None and t!="="+loc["formula"]+"\n") or (loc["formula"] is None and loc["cached_value"] is not None)
                    or hashlib.sha256(t.encode()).hexdigest()!=u["text_sha256"] or blocks[start:cursor]!=blocks_for(loc,t,start)):
                    raise ValueError()
                chars+=len(t);lines+=line_count(t);report.append({"unit_id":loc["unit_id"],"required":True,"state":"EXTRACTED"})
        if idx!=len(units) or cursor!=len(blocks) or chars!=payload["characters"] or chars>max_chars or lines!=payload["lines"]: raise ValueError()
    except (ReaderError,KeyError,IndexError,TypeError,ValueError,UnicodeError,OSError,AttributeError):
        reject("PROVENANCE_OR_COVERAGE_INVALID")
    return {"expected_units":idx,"processed_units":idx,"missing_units":[],"units":report,"unit_coverage":1.0,
            "byte_coverage":None,"roundtrip_sha256_match":None,"repeat_extraction_match":True,"locators_valid":True,
            "lines":lines,"characters":chars,"scope":SCOPE,"semantic_quality":"NOT_ASSESSED","formula_evaluation":"NOT_PERFORMED"}
