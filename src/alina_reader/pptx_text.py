"""DR-15.05: bounded PresentationML slide text reader; no rendering."""
from __future__ import annotations

import hashlib
import re
import stat
import posixpath
import zipfile
from xml.etree import ElementTree as ET
from .core import BAD_CONTROL, BLOCK_CHARS, MAX_CHARS, ReaderError, sha256_file, line_count

S="{http://schemas.openxmlformats.org/presentationml/2006/main}"
A="{http://schemas.openxmlformats.org/drawingml/2006/main}"
R="{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
P="{http://schemas.openxmlformats.org/package/2006/relationships}"
T="{http://schemas.openxmlformats.org/package/2006/content-types}"
REL=R[1:-1]+"/"
METHOD="pptx-stdlib-slides-v1"
ENCODING="PPTX_OOXML_UTF8"
SCOPE="PPTX_SLIDE_PARAGRAPH_COVERAGE_ONLY"
MAX_XML=4*1024*1024
MAX_UNITS=10000
MAX_SLIDES=64

def reject(code="PPTX_COMPLEX_CONTENT"):
    raise ReaderError(code, review=True)

def check_header(path):
    with path.open("rb") as f:
        if f.read(4)!=b"PK\x03\x04":
            raise ReaderError("UNSUPPORTED_FORMAT")

def safe_name(n):
    if not re.fullmatch(r"[A-Za-z0-9_./\[\]-]{1,240}",n) or any(p in {"",".",".."} for p in n.split("/")):
        reject("PPTX_UNSAFE_PATH")
    return n

def inspect(z):
    infos=z.infolist()
    if not infos or len(infos)>128 or sum(i.file_size for i in infos)>32*1024*1024:
        reject("LIMIT_EXCEEDED")
    names=set()
    for i in infos:
        n=safe_name(i.orig_filename)
        if n!=i.filename or stat.S_IFMT(i.external_attr>>16) not in (0,stat.S_IFREG):
            reject("PPTX_UNSAFE_PATH")
        if n.casefold() in names:
            reject("PPTX_INVALID")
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
        reject("PPTX_INVALID")
    decl=re.match(r"^<\?xml\s+[^?]*\?>",text)
    if decl and re.search(r'encoding\s*=\s*["\'](?!utf-8["\'])',decl.group(),re.I):
        reject("PPTX_INVALID")
    if "<?" in (text[decl.end():] if decl else text):
        reject()
    root=ET.fromstring(text)
    if tag and root.tag!=tag:
        reject("PPTX_INVALID")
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
        reject("PPTX_INVALID")
    return found[0] if found else None

def blocks_for(loc,t,offset):
    return [{"block_id":f"B{offset+i+1:06d}","ordinal":offset+i+1,"kind":"text","method":METHOD,
             "method_version":"0.1.0","raw_text":t[start:start+BLOCK_CHARS],
             "locator":{**loc,"char_start":start,"char_end_exclusive":min(start+BLOCK_CHARS,len(t))}}
            for i,start in enumerate(range(0,len(t),BLOCK_CHARS))]

MAIN="ppt/presentation.xml"
MIME="application/vnd.openxmlformats-officedocument.presentationml."
OFFICE="application/vnd.openxmlformats-officedocument."
PKG="http://schemas.openxmlformats.org/package/2006/relationships/metadata/"
# Closed relationship/part graph; no user-controlled filesystem paths or network.
ROLES={
    "officeDocument":(r"ppt/presentation\.xml",MIME+"presentation.main+xml",S+"presentation"),
    "slide":(r"ppt/slides/slide[1-9][0-9]*\.xml",MIME+"slide+xml",S+"sld"),
    "slideMaster":(r"ppt/slideMasters/slideMaster[1-9][0-9]*\.xml",MIME+"slideMaster+xml",S+"sldMaster"),
    "slideLayout":(r"ppt/slideLayouts/slideLayout[1-9][0-9]*\.xml",MIME+"slideLayout+xml",S+"sldLayout"),
    "theme":(r"ppt/theme/theme[1-9][0-9]*\.xml",OFFICE+"theme+xml",A+"theme"),
    "presProps":(r"ppt/presProps\.xml",MIME+"presProps+xml",S+"presentationPr"),
    "viewProps":(r"ppt/viewProps\.xml",MIME+"viewProps+xml",S+"viewPr"),
    "tableStyles":(r"ppt/tableStyles\.xml",MIME+"tableStyles+xml",A+"tblStyleLst"),
    "printerSettings":(r"ppt/printerSettings/printerSettings[1-9][0-9]*\.bin",MIME+"printerSettings",None),
    "core-properties":(r"docProps/core\.xml","application/vnd.openxmlformats-package.core-properties+xml","{http://schemas.openxmlformats.org/package/2006/metadata/core-properties}coreProperties"),
    "extended-properties":(r"docProps/app\.xml",OFFICE+"extended-properties+xml","{http://schemas.openxmlformats.org/officeDocument/2006/extended-properties}Properties"),
    "thumbnail":(r"docProps/thumbnail\.jpeg","image/jpeg",None),
}
EDGES={
    "root":{"officeDocument","core-properties","extended-properties","thumbnail"},
    "officeDocument":{"slide","slideMaster","theme","presProps","viewProps","tableStyles","printerSettings"},
    "slide":{"slideLayout"},
    "slideMaster":{"slideLayout","theme"},
    "slideLayout":{"slideMaster"},
}

def rel_name(source):
    return "_rels/.rels" if not source else posixpath.join(posixpath.dirname(source),"_rels",posixpath.basename(source)+".rels")

def resolve(source,target):
    # OPC internal ../ relationships are legitimate for slide -> layout etc.
    # Resolve components explicitly, never allowing escape from package root.
    if not isinstance(target,str) or not re.fullmatch(r"/?[A-Za-z0-9_./-]{1,240}",target):
        reject("PPTX_UNSAFE_PATH")
    parts=[] if target.startswith("/") else posixpath.dirname(source).split("/") if "/" in source else []
    for p in target.lstrip("/").split("/"):
        if p in ("","."): reject("PPTX_UNSAFE_PATH")
        if p=="..":
            if not parts: reject("PPTX_UNSAFE_PATH")
            parts.pop()
        else: parts.append(p)
    return safe_name("/".join(parts))

def relationships(z,name,source,role):
    root=xml(z,name,P+"Relationships");children(root,{P+"Relationship"})
    out={}
    for e in root:
        if set(e.attrib)-{"Id","Type","Target","TargetMode"} or len(e):
            reject("PPTX_INVALID")
        ident=e.attrib["Id"];kind=e.attrib["Type"]
        if not ident or ident in out or e.get("TargetMode","Internal")!="Internal":
            reject()
        if kind.startswith(REL): k=kind[len(REL):]
        elif kind in (PKG+"core-properties",PKG+"thumbnail"): k=kind[len(PKG):]
        else: reject()
        if k not in EDGES.get(role,set()) or (k in {"core-properties","thumbnail"} and kind!=PKG+k):
            reject()
        member=resolve(source,e.attrib["Target"])
        if not re.fullmatch(ROLES[k][0],member):
            reject()
        out[ident]=(k,member)
    return out

def package(z):
    names=inspect(z);used={"[Content_Types].xml"}
    root=xml(z,"[Content_Types].xml",T+"Types")
    children(root,{T+"Override",T+"Default"});overrides={};defaults={}
    for t in root:
        if len(t): reject("PPTX_INVALID")
        if t.tag==T+"Override":
            n=t.attrib["PartName"]
            if not n.startswith("/") or n[1:] in overrides: reject("PPTX_INVALID")
            overrides[safe_name(n[1:])]=t.attrib["ContentType"]
        else:
            e=t.attrib["Extension"].lower()
            if e in defaults: reject("PPTX_INVALID")
            defaults[e]=t.attrib["ContentType"]
    if not set(overrides)<=names: reject("PPTX_INVALID")
    roles={};parsed={};links={};queue=[("root","")]
    while queue:
        role,source=queue.pop()
        if source in roles:
            if roles[source]!=role: reject("PPTX_INVALID")
            continue
        roles[source]=role
        if source:
            if source not in names: reject("PPTX_INVALID")
            _,content_type,tag=ROLES[role]
            if overrides.get(source,defaults.get(source.rsplit(".",1)[-1].lower()))!=content_type:
                reject()
            used.add(source)
            if tag: parsed[source]=xml(z,source,tag)
        name=rel_name(source)
        rel={}
        if name in names:
            if defaults.get("rels")!="application/vnd.openxmlformats-package.relationships+xml" and overrides.get(name)!="application/vnd.openxmlformats-package.relationships+xml":
                reject("PPTX_INVALID")
            rel=relationships(z,name,source,role);used.add(name)
            if len({v[1] for v in rel.values()})!=len(rel): reject("PPTX_INVALID")
            queue.extend(rel.values())
        elif role in {"root","officeDocument"}: reject("PPTX_INVALID")
        links[source]=rel
    if used!=names or sum(k=="officeDocument" for k,_ in links[""].values())!=1:
        reject()
    pres=parsed[MAIN]
    children(pres,{S+x for x in ("sldMasterIdLst","sldIdLst","sldSz","notesSz","defaultTextStyle")})
    order=[];ids=set();members=set()
    lst=one(pres,S+"sldIdLst");children(lst,{S+"sldId"})
    if not 1<=len(lst)<=MAX_SLIDES: reject("LIMIT_EXCEEDED")
    for e in lst:
        sid=e.attrib["id"]
        if set(e.attrib)!={"id",R+"id"} or len(e) or not re.fullmatch(r"[0-9]{1,10}",sid) or not 256<=int(sid)<2147483648 or int(sid) in ids:
            reject("PPTX_INVALID")
        typ,member=links[MAIN][e.attrib[R+"id"]]
        if typ!="slide" or member in members: reject("PPTX_INVALID")
        ids.add(int(sid));members.add(member);order.append((int(sid),member))
    if members!={n for n,k in roles.items() if k=="slide"}: reject("PPTX_INVALID")
    return order,parsed

def plain(t):
    if len(t) or set(t.attrib)-{"{http://www.w3.org/XML/1998/namespace}space"}:
        reject()
    value=t.text or ""
    if BAD_CONTROL.search(value) or "\ufffd" in value or re.search(r"_x[0-9a-fA-F]{4}_",value):
        reject("PPTX_TEXT_INVALID")
    return value

def para(p):
    children(p,{A+x for x in ("pPr","r","br","endParaRPr")})
    one(p,A+"pPr",False);one(p,A+"endParaRPr",False)
    parts=[]
    for run in p:
        if run.tag==A+"r":
            children(run,{A+"rPr",A+"t"})
            one(run,A+"rPr",False);parts.append(plain(one(run,A+"t")))
        elif run.tag==A+"br":
            children(run,{A+"rPr"});one(run,A+"rPr",False);parts.append("\n")
    return "".join(parts)+"\n"

def slide_rows(root):
    # Only direct text shapes; reject other layer types and active content.
    if root.get("show","1") not in {"1","true"}: reject()
    children(root,{S+"cSld",S+"clrMapOvr"})
    c=one(root,S+"cSld");children(c,{S+"spTree",S+"bg"})
    tree=one(c,S+"spTree");children(tree,{S+"nvGrpSpPr",S+"grpSpPr",S+"sp"})
    one(tree,S+"nvGrpSpPr");one(tree,S+"grpSpPr")
    # Reject fields, links, extensions, images, unsupported alternate markup.
    forbidden={A+x for x in ("hlinkClick","hlinkMouseOver","blip","fld","extLst")}
    forbidden|={S+x for x in ("extLst","oleObj","control","custDataLst","tag","hlinkClick","hlinkMouseOver")}
    for node in root.iter():
        if node.tag in forbidden or any(k.startswith(R) for k in node.attrib) or not node.tag.startswith((S,A)):
            reject()
    ids=set();group=one(tree,S+"nvGrpSpPr");groupid=one(group,S+"cNvPr").attrib["id"]
    ids.add(int(groupid))
    claimed=set()
    for i,sp in enumerate(tree.findall(S+"sp"),1):
        children(sp,{S+"nvSpPr",S+"spPr",S+"style",S+"txBody"})
        if set(sp.attrib)-{"useBgFill"}: reject()
        nv=one(sp,S+"nvSpPr");children(nv,{S+"cNvPr",S+"cNvSpPr",S+"nvPr"})
        pr=one(nv,S+"cNvPr");one(sp,S+"spPr")
        sid=pr.attrib["id"]
        if not re.fullmatch(r"[0-9]{1,10}",sid) or not 1<=int(sid)<=4294967295 or int(sid) in ids:
            reject("PPTX_INVALID")
        if pr.get("hidden","0") not in {"0","false"}: reject()
        ids.add(int(sid));body=one(sp,S+"txBody",False)
        if body is None: continue
        children(body,{A+"bodyPr",A+"lstStyle",A+"p"})
        one(body,A+"bodyPr");one(body,A+"lstStyle",False)
        if not body.findall(A+"p"): reject("PPTX_INVALID")
        for j,p in enumerate(body.findall(A+"p"),1):
            t=para(p)
            claimed.update(p.findall(A+"r/"+A+"t"))
            yield i,int(sid),j,t
    if set(root.iter(A+"t"))!=claimed: reject()

def extract_pptx(path,hint="auto",max_chars=MAX_CHARS):
    check_header(path)
    if hint!="auto": reject("ENCODING_INVALID")
    try:
        with zipfile.ZipFile(path) as z:
            order,parsed=package(z)
            units=[];blocks=[];slides=[];chars=lines=0
            for index,(sid,member) in enumerate(order,1):
                first=len(units)
                for shape,shapeid,paragraph,t in slide_rows(parsed[member]):
                    chars+=len(t);lines+=line_count(t)
                    if chars>max_chars or len(units)>=MAX_UNITS: reject("LIMIT_EXCEEDED")
                    loc={"unit_id":f"P{len(units)+1:06d}","slide_index":index,"slide_id":sid,"member":member,
                         "shape_index":shape,"shape_id":shapeid,"paragraph":paragraph}
                    units.append({**loc,"characters":len(t),"text_sha256":hashlib.sha256(t.encode()).hexdigest()})
                    blocks.extend(blocks_for(loc,t,len(blocks)))
                slides.append({"slide_index":index,"slide_id":sid,"member":member,"units":len(units)-first})
            if not units or not any(b["raw_text"].strip() for b in blocks): reject("EMPTY_INPUT")
        return {"format":"pptx","encoding":ENCODING,"bom_hex":"","bytes":path.stat().st_size,"input_sha256":sha256_file(path),
                "slide_count":len(slides),"slides":slides,"unit_count":len(units),"units":units,"blocks":blocks,"characters":chars,"lines":lines}
    except ReaderError: raise
    except (zipfile.BadZipFile,RuntimeError,KeyError,OSError,ValueError,TypeError,NotImplementedError,ET.ParseError,UnicodeError):
        reject("PPTX_INVALID")

def verify_pptx(path,payload,repeated,expected_sha,max_chars):
    try:
        if (payload!=repeated or payload["format"]!="pptx" or payload["encoding"]!=ENCODING or payload["bom_hex"]!=""
            or payload["input_sha256"]!=expected_sha or sha256_file(path)!=expected_sha or payload["bytes"]!=path.stat().st_size):
            raise ValueError()
        units=payload["units"];blocks=payload["blocks"];slides=payload["slides"]
        if not 1<=len(units)==payload["unit_count"]<=MAX_UNITS or not 1<=len(slides)==payload["slide_count"]<=MAX_SLIDES:
            raise ValueError()
        cursor=chars=lines=idx=0;report=[];members=set();ids=set()
        for si,sl in enumerate(slides,1):
            if sl["slide_index"]!=si or sl["member"] in members or sl["slide_id"] in ids or type(sl["units"]) is not int or sl["units"]<0:
                raise ValueError()
            members.add(sl["member"]);ids.add(sl["slide_id"]);prev=(0,0);shapes={}
            for _ in range(sl["units"]):
                u=units[idx];idx+=1;loc={k:v for k,v in u.items() if k not in ("characters","text_sha256")}
                coord=(loc["shape_index"],loc["paragraph"])
                if (set(loc)!={"unit_id","slide_index","slide_id","member","shape_index","shape_id","paragraph"}
                    or loc["unit_id"]!=f"P{idx:06d}" or any(loc[k]!=sl[k] for k in ("slide_index","slide_id","member"))
                    or any(type(v) is not int or v<1 for v in (*coord,loc["shape_id"])) or coord<=prev
                    or (coord[0]==prev[0] and coord[1]!=prev[1]+1) or (coord[0]!=prev[0] and coord[1]!=1)
                    or (coord[0] in shapes and shapes[coord[0]]!=loc["shape_id"])
                    or (coord[0] not in shapes and loc["shape_id"] in shapes.values())):
                    raise ValueError()
                prev=coord;shapes[coord[0]]=loc["shape_id"];start=cursor
                while cursor<len(blocks) and blocks[cursor]["locator"]["unit_id"]==loc["unit_id"]: cursor+=1
                t="".join(b["raw_text"] for b in blocks[start:cursor])
                if (not t.endswith("\n") or BAD_CONTROL.search(t) or "\ufffd" in t or len(t)!=u["characters"]
                    or hashlib.sha256(t.encode()).hexdigest()!=u["text_sha256"] or blocks[start:cursor]!=blocks_for(loc,t,start)):
                    raise ValueError()
                chars+=len(t);lines+=line_count(t);report.append({"unit_id":loc["unit_id"],"required":True,"state":"EXTRACTED"})
        if idx!=len(units) or cursor!=len(blocks) or chars!=payload["characters"] or chars>max_chars or lines!=payload["lines"]: raise ValueError()
    except (ReaderError,KeyError,IndexError,TypeError,ValueError,UnicodeError,OSError,AttributeError):
        reject("PROVENANCE_OR_COVERAGE_INVALID")
    return {"expected_units":idx,"processed_units":idx,"missing_units":[],"units":report,"unit_coverage":1.0,
            "byte_coverage":None,"roundtrip_sha256_match":None,"repeat_extraction_match":True,"locators_valid":True,
            "lines":lines,"characters":chars,"scope":SCOPE,"semantic_quality":"NOT_ASSESSED","visual_layout":"NOT_ASSESSED"}
