"""DR-15.03 / DR-FR-15: bounded EPUB 3 text-only spine pilot.
W3C EPUB OCF / reading systems: container -> package -> manifest -> spine.
No extraction to filesystem, network, rendering, encrypted/active resources.
UTF-8 XHTML body units and archive-member/tree locators; repeat + SHA gate.
"""
from __future__ import annotations

import hashlib
import posixpath
import re
import stat
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
from .core import BAD_CONTROL, BLOCK_CHARS, MAX_CHARS, ReaderError, sha256_file, line_count

OCF="{urn:oasis:names:tc:opendocument:xmlns:container}"
OPF="{http://www.idpf.org/2007/opf}"
DC="{http://purl.org/dc/elements/1.1/}"
X="{http://www.w3.org/1999/xhtml}"
EPUB="{http://www.idpf.org/2007/ops}"
XML="{http://www.w3.org/XML/1998/namespace}"
METHOD="epub-stdlib-spine-v1"
MAX_ENTRIES=128
MAX_XML=4*1024*1024
MAX_EXPANDED=32*1024*1024
MAX_NODES=100000
MAX_DEPTH=64
MAX_UNITS=10000
MAX_CHAPTERS=100
MIME=b"application/epub+zip"
PATH=re.compile(r"[A-Za-z0-9_.\-/]+")
UNIT={"p","h1","h2","h3","h4","h5","h6","li","pre","blockquote"}
CONTAINER={"body","main","article","section","div","ul","ol"}
INLINE={"strong","em","b","i","u","s","span","code","sub","sup"}
BASE_ATTRS={"id","lang",XML+"lang"}


def reject(code="EPUB_COMPLEX_CONTENT"):
    raise ReaderError(code, review=True)


def check_header(path):
    with path.open("rb") as f:
        if f.read(4)!=b"PK\x03\x04":
            raise ReaderError("UNSUPPORTED_FORMAT")


def safe_path(name):
    if (not isinstance(name,str) or not name or len(name)>240 or not PATH.fullmatch(name)
        or any(p in {"",".",".."} for p in name.split("/"))):
        reject("EPUB_UNSAFE_PATH")
    return name


def relative(member,href):
    safe_path(href)
    return safe_path(posixpath.join(posixpath.dirname(member),href))


def inspect(z):
    infos=z.infolist()
    if not infos or len(infos)>MAX_ENTRIES or sum(x.file_size for x in infos)>MAX_EXPANDED:
        reject("LIMIT_EXCEEDED")
    names=set(); folded=set(); files=set()
    for x in infos:
        # ZipInfo may normalize backslashes on Windows and truncate at NUL.
        # Validate the archive spelling BEFORE using the normalized name.
        original=x.orig_filename
        n=safe_path(original[:-1] if original.endswith("/") else original)
        if original!=x.filename:
            reject("EPUB_UNSAFE_PATH")
        if n.casefold() in folded:
            reject("EPUB_INVALID")
        names.add(n);folded.add(n.casefold())
        if x.flag_bits&1 or x.compress_type not in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED):
            reject()
        mode=stat.S_IFMT(x.external_attr>>16)
        if mode not in (0,stat.S_IFDIR if x.is_dir() else stat.S_IFREG):
            reject("EPUB_UNSAFE_PATH")
        if x.is_dir():
            if x.file_size:
                reject("EPUB_INVALID")
        else:
            if x.file_size>MAX_XML:
                reject("LIMIT_EXCEEDED")
            files.add(x.filename)
    if any(any("/".join(n.split("/")[:i]) in files for i in range(1,len(n.split("/")))) for n in names):
        reject("EPUB_UNSAFE_PATH")
    first=infos[0]
    if (first.filename!="mimetype" or first.header_offset!=0 or first.compress_type!=zipfile.ZIP_STORED
        or first.extra or z.read("mimetype")!=MIME or "META-INF/container.xml" not in files):
        reject("EPUB_INVALID")
    if any(n.startswith("META-INF/") and n!="META-INF/container.xml" for n in files):
        reject()  # encrypted, DRM, signatures, or unsupported metadata
    return files


def safe_xml(z,name):
    with z.open(name) as f:
        raw=f.read(MAX_XML+1)
    if len(raw)>MAX_XML:
        reject("LIMIT_EXCEEDED")
    try:
        text=raw.decode("utf-8-sig",errors="strict")
        if re.search(r"<!\s*(DOCTYPE|ENTITY)",text,re.I) or BAD_CONTROL.search(text) or "\ufffd" in text:
            reject("EPUB_INVALID")
        decl=re.match(r"^<\?xml\s+[^?]*\?>",text)
        if decl and re.search(r'encoding\s*=\s*["\'](?!utf-8["\'])',decl.group(),re.I):
            reject("EPUB_INVALID")
        if "<?" in (text[decl.end():] if decl else text):
            reject()
        root=ET.fromstring(text)
    except (UnicodeError,ET.ParseError):
        reject("EPUB_INVALID")
    stack=[(root,1)];total=0
    while stack:
        node,dep=stack.pop()
        total+=1
        if total>MAX_NODES or dep>MAX_DEPTH:
            reject("LIMIT_EXCEEDED")
        stack.extend((child,dep+1) for child in node)
    return root


def structural(node):
    if (node.text or "").strip() or any((c.tail or "").strip() for c in node):
        reject()


def only_attrs(node,allowed):
    if not set(node.attrib)<=allowed:
        reject()


def package(z,files):
    root=safe_xml(z,"META-INF/container.xml")
    if (root.tag!=OCF+"container" or root.get("version")!="1.0" or
        len(root)!=1 or root[0].tag!=OCF+"rootfiles" or len(root[0])!=1):
        reject("EPUB_INVALID")
    only_attrs(root,{"version"});structural(root)
    only_attrs(root[0],set());structural(root[0])
    rf=root[0][0]
    if rf.tag!=OCF+"rootfile" or rf.get("media-type")!="application/oebps-package+xml" or len(rf):
        reject("EPUB_INVALID")
    only_attrs(rf,{"full-path","media-type"});structural(rf)
    opf=safe_path(rf.get("full-path"))
    if opf not in files or not opf.endswith(".opf") or opf.startswith("META-INF/"):
        reject("EPUB_INVALID")
    p=safe_xml(z,opf)
    if p.tag!=OPF+"package" or p.get("version")!="3.0" or [c.tag for c in p]!=[OPF+x for x in ("metadata","manifest","spine")]:
        reject()
    only_attrs(p,{"version","unique-identifier",XML+"lang"});structural(p)
    meta,manifest,spine=p
    only_attrs(meta,{"id"});structural(meta)
    titles=[];ids=[];languages=[]
    for node in meta:
        only_attrs(node,{"id","property","refines","scheme",XML+"lang"})
        if len(node) or not (node.tag.startswith(DC) or node.tag==OPF+"meta"):
            reject()
        t=node.text or ""
        if BAD_CONTROL.search(t) or "\ufffd" in t:
            reject("EPUB_TEXT_INVALID")
        if node.tag==DC+"title": titles.append(t)
        if node.tag==DC+"identifier": ids.append((node.get("id"),t))
        if node.tag==DC+"language": languages.append(t)
    if (not titles or not titles[0].strip() or len(titles[0])>1000 or not p.get("unique-identifier")
        or len([t for i,t in ids if i==p.get("unique-identifier") and t.strip()])!=1 or not languages or not languages[0].strip()):
        reject("EPUB_INVALID")
    only_attrs(manifest,{"id"});structural(manifest)
    entries={};used=set();navs=[]
    for node in manifest:
        if node.tag!=OPF+"item" or len(node):
            reject("EPUB_INVALID")
        only_attrs(node,{"id","href","media-type","properties"});structural(node)
        ident=node.get("id");name=relative(opf,node.get("href"))
        if not ident or ident in entries or name in used or name not in files or name in {"mimetype",opf,"META-INF/container.xml"}:
            reject("EPUB_INVALID")
        if node.get("media-type")!="application/xhtml+xml" or not name.endswith((".xhtml",".html")):
            reject()
        props=node.get("properties","").split()
        if props not in ([],["nav"]):
            reject()
        if props: navs.append(name)
        entries[ident]=name;used.add(name)
    if len(navs)!=1 or files!=used|{"mimetype","META-INF/container.xml",opf}:
        reject()
    only_attrs(spine,{"id"});structural(spine)
    if not 1<=len(spine)<=MAX_CHAPTERS:
        reject("LIMIT_EXCEEDED")
    order=[];seen=set()
    for node in spine:
        only_attrs(node,{"idref","linear","id"});structural(node)
        i=node.get("idref")
        if node.tag!=OPF+"itemref" or len(node) or i not in entries or i in seen:
            reject("EPUB_INVALID")
        if node.get("linear","yes")!="yes" or entries[i] in navs:
            reject()
        order.append((i,entries[i]));seen.add(i)
    if {n for _,n in order}!=used-set(navs):
        reject()  # no unprocessed content documents
    return opf,titles[0],navs[0],order


def xhtml_parts(root):
    if root.tag!=X+"html" or [n.tag for n in root] not in ([X+"head",X+"body"],[X+"body"]):
        reject()
    only_attrs(root,BASE_ATTRS);structural(root)
    title=""
    if len(root)==2:
        head=root[0];only_attrs(head,BASE_ATTRS);structural(head)
        seen=False
        for n in head:
            if n.tag==X+"title" and not seen and not len(n):
                only_attrs(n,BASE_ATTRS);title=n.text or "";seen=True
            elif n.tag==X+"meta" and n.attrib=={"charset":"utf-8"} and not len(n):
                structural(n)
            else:
                reject()
    if len(title)>1000 or BAD_CONTROL.search(title) or "\ufffd" in title:
        reject("EPUB_TEXT_INVALID")
    return title,root[-1]


def verify_nav(z,name,chapters):
    root=safe_xml(z,name)
    _,body=xhtml_parts(root)
    toc=links=0
    allowed={"body","nav","ol","ul","li","a","span","p","h1","h2","h3","h4","h5","h6"}
    for node in body.iter():
        tag=node.tag.removeprefix(X)
        if node.tag!=X+tag or tag not in allowed:
            reject()
        attrs=BASE_ATTRS|({EPUB+"type"} if tag=="nav" else {"href"} if tag=="a" else set())
        only_attrs(node,attrs)
        if tag=="nav" and node.get(EPUB+"type")=="toc": toc+=1
        if tag=="a":
            href=node.get("href","");target,_,fragment=href.partition("#")
            if not target or relative(name,target) not in chapters or (fragment and not re.fullmatch(r"[A-Za-z0-9_.:-]+",fragment)):
                reject("EPUB_UNSAFE_PATH")
            links+=1
    if toc!=1 or links<1:
        reject("EPUB_INVALID")


def chapter_units(z,member,index,idref,max_chars,remaining_units):
    title,body=xhtml_parts(safe_xml(z,member))
    rows=[];total=0
    def inline(node):
        tag=node.tag.removeprefix(X)
        if node.tag!=X+tag or tag not in INLINE|{"br"}:
            reject()
        only_attrs(node,BASE_ATTRS)
        if tag=="br":
            if len(node) or (node.text or "").strip(): reject()
            return "\n"
        parts=[node.text or ""]
        for c in node:
            parts.extend((inline(c),c.tail or ""))
        return "".join(parts)
    def walk(node,path,parent):
        nonlocal total
        tag=node.tag.removeprefix(X)
        if node.tag!=X+tag:
            reject()
        only_attrs(node,BASE_ATTRS)
        if tag in UNIT:
            if (tag=="li")!=(parent in {"ul","ol"}):
                reject()
            if len(rows)>=remaining_units:
                reject("LIMIT_EXCEEDED")
            parts=[node.text or ""]
            for c in node:
                parts.extend((inline(c),c.tail or ""))
            t="".join(parts)+"\n"
            if BAD_CONTROL.search(t) or "\ufffd" in t:
                reject("EPUB_TEXT_INVALID")
            total+=len(t)
            if total>max_chars: reject("LIMIT_EXCEEDED")
            rows.append(({"member":member,"spine_index":index,"idref":idref,"chapter_unit":len(rows)+1,
                          "xhtml_tag":tag,"node_path":path},t))
        elif tag in CONTAINER:
            if (tag=="body")!=(parent is None) or parent in {"ul","ol"}:
                reject()
            structural(node)
            for i,c in enumerate(node,1):
                walk(c,path+[i],tag)
        else:
            reject()
    walk(body,[],None)
    if not any(t.strip() for _,t in rows):
        reject("EMPTY_INPUT")
    return title,rows


def unit_blocks(loc,text,ordinal):
    out=[]
    for offset in range(0,len(text),BLOCK_CHARS):
        raw=text[offset:offset+BLOCK_CHARS];idx=ordinal+len(out)+1
        out.append({"block_id":f"B{idx:06d}","ordinal":idx,"kind":"text","method":METHOD,
                    "method_version":"0.1.0","raw_text":raw,
                    "locator":{**loc,"char_start":offset,"char_end_exclusive":offset+len(raw)}})
    return out


def extract_epub(path:Path,hint="auto",max_chars=MAX_CHARS):
    check_header(path)
    if hint!="auto": reject("ENCODING_INVALID")
    try:
        with zipfile.ZipFile(path) as z:
            files=inspect(z);opf,title,nav,order=package(z,files)
            verify_nav(z,nav,{n for _,n in order})
            units=[];blocks=[];chapters=[];chars=lines=0
            for index,(ident,member) in enumerate(order,1):
                ctitle,rows=chapter_units(z,member,index,ident,max_chars-chars,MAX_UNITS-len(units))
                chapters.append({"spine_index":index,"idref":ident,"member":member,"title":ctitle,"units":len(rows)})
                for loc,t in rows:
                    loc={"unit_id":f"E{len(units)+1:06d}",**loc}
                    units.append({**loc,"characters":len(t),"text_sha256":hashlib.sha256(t.encode()).hexdigest()})
                    blocks.extend(unit_blocks(loc,t,len(blocks)))
                    chars+=len(t);lines+=line_count(t)
        return {"format":"epub","encoding":"EPUB_XHTML_UTF8","bom_hex":"","bytes":path.stat().st_size,
                "input_sha256":sha256_file(path),"package_member":opf,"book_title":title,
                "navigation_member":nav,"chapters":chapters,"chapter_count":len(chapters),
                "unit_count":len(units),"units":units,"blocks":blocks,"characters":chars,"lines":lines}
    except ReaderError: raise
    except (zipfile.BadZipFile,RuntimeError,KeyError,OSError,ValueError,TypeError,NotImplementedError):
        reject("EPUB_INVALID")


def verify_epub(path,payload,repeated,expected_sha,max_chars):
    try:
        if (payload!=repeated or payload["format"]!="epub" or payload["encoding"]!="EPUB_XHTML_UTF8" or payload["bom_hex"]!=""
                or payload["input_sha256"]!=expected_sha or sha256_file(path)!=expected_sha or payload["bytes"]!=path.stat().st_size):
            raise ValueError()
        chapters=payload["chapters"];count=payload["unit_count"]
        if (type(count) is not int or count!=len(payload["units"]) or not 1<=count<=MAX_UNITS
            or not 1<=len(chapters)<=MAX_CHAPTERS or payload["chapter_count"]!=len(chapters)):
            raise ValueError()
        blocks=payload["blocks"];cursor=chars=lines=unit=0;report=[];members=set();ids=set()
        for idx,c in enumerate(chapters,1):
            if (c["spine_index"]!=idx or type(c["units"]) is not int or c["units"]<1 or c["member"] in members or c["idref"] in ids):
                raise ValueError()
            members.add(c["member"]);ids.add(c["idref"]);previous=[]
            for j in range(1,c["units"]+1):
                u=payload["units"][unit];unit+=1
                loc={k:v for k,v in u.items() if k not in ("characters","text_sha256")}
                p=loc["node_path"]
                if (set(loc)!={"unit_id","member","spine_index","idref","chapter_unit","xhtml_tag","node_path"}
                    or loc["unit_id"]!=f"E{unit:06d}" or loc["member"]!=c["member"] or loc["idref"]!=c["idref"]
                    or loc["spine_index"]!=idx or loc["chapter_unit"]!=j or loc["xhtml_tag"] not in UNIT
                    or not isinstance(p,list) or not 1<=len(p)<=MAX_DEPTH or any(type(x) is not int or x<1 for x in p)
                    or p<=previous):
                    raise ValueError()
                previous=p;start=cursor
                while cursor<len(blocks) and blocks[cursor]["locator"]["unit_id"]==loc["unit_id"]: cursor+=1
                t="".join(b["raw_text"] for b in blocks[start:cursor])
                if (not t.endswith("\n") or BAD_CONTROL.search(t) or "\ufffd" in t or u["characters"]!=len(t)
                    or u["text_sha256"]!=hashlib.sha256(t.encode()).hexdigest() or blocks[start:cursor]!=unit_blocks(loc,t,start)):
                    raise ValueError()
                chars+=len(t);lines+=line_count(t);report.append({"unit_id":loc["unit_id"],"required":True,"state":"EXTRACTED"})
        if unit!=count or cursor!=len(blocks) or chars!=payload["characters"] or chars>max_chars or lines!=payload["lines"]:
            raise ValueError()
    except (KeyError,IndexError,TypeError,ValueError,UnicodeError,OSError,AttributeError):
        reject("PROVENANCE_OR_COVERAGE_INVALID")
    return {"expected_units":count,"processed_units":count,"missing_units":[],"units":report,"unit_coverage":1.0,
            "byte_coverage":None,"roundtrip_sha256_match":None,"repeat_extraction_match":True,"locators_valid":True,
            "lines":lines,"characters":chars,"scope":"EPUB_SPINE_LEXICAL_UNIT_COVERAGE_ONLY","semantic_quality":"NOT_ASSESSED"}
