"""DR-08: bounded OOXML paragraph and rectangular-table pilot.

No package extraction, network requests, Office execution or macro execution.
Physical page numbers are unavailable; locators describe the main document tree.
Unsupported structure fails closed rather than silently dropping content.
"""
from __future__ import annotations
import hashlib
import re
import zipfile
from pathlib import Path
from xml.etree import ElementTree as ET
from .core import BLOCK_CHARS, MAX_CHARS, BAD_CONTROL, ReaderError, sha256_file, line_count

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
REL = "{http://schemas.openxmlformats.org/package/2006/relationships}"
CT = "{http://schemas.openxmlformats.org/package/2006/content-types}"
METHOD = "ooxml-stdlib-v1"
PART = "word/document.xml"
MAX_XML = 8*1024*1024
MAX_EXPANDED = 32*1024*1024
MAX_ENTRIES = 128
MAX_UNITS = 20000
MAX_COLS = 100
SAFE_PARTS = {"[Content_Types].xml","_rels/.rels",PART,"word/_rels/document.xml.rels",
              "word/styles.xml","word/stylesWithEffects.xml","word/settings.xml","word/fontTable.xml",
              "word/numbering.xml","word/webSettings.xml","word/theme/theme1.xml",
              "docProps/core.xml","docProps/app.xml","docProps/thumbnail.jpeg",
              "customXml/item1.xml","customXml/itemProps1.xml","customXml/_rels/item1.xml.rels"}
MAIN_TYPE = "application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"
SAFE_REL_SUFFIXES = {"officeDocument","styles","stylesWithEffects","settings","fontTable","numbering",
                     "webSettings","theme","core-properties","extended-properties","thumbnail","customXml","customXmlProps"}


def reject(code="DOCX_COMPLEX_CONTENT"):
    raise ReaderError(code, review=True)


def check_header(path):
    with path.open("rb") as f:
        if f.read(4)!=b"PK\x03\x04":
            raise ReaderError("UNSUPPORTED_FORMAT")


def safe_xml(z,name):
    with z.open(name) as f:
        raw=f.read(MAX_XML+1)
    if len(raw)>MAX_XML:
        reject("LIMIT_EXCEEDED")
    try:
        # Force UTF-8 (or its BOM) before XML parsing; reject any DTD/entity declarations.
        text=raw.decode("utf-8-sig",errors="strict")
        if re.search(r"<!\s*(DOCTYPE|ENTITY)",text,re.I) or "\x00" in text:
            reject("DOCX_INVALID")
        if re.search(r'<\?xml[^?]*encoding\s*=\s*["\'](?!utf-8["\'])',text,re.I):
            reject("DOCX_INVALID")
        return ET.fromstring(text)
    except (UnicodeError,ET.ParseError):
        reject("DOCX_INVALID")


def inspect_package(z):
    infos=z.infolist()
    if not infos or len(infos)>MAX_ENTRIES or sum(x.file_size for x in infos)>MAX_EXPANDED:
        reject("LIMIT_EXCEEDED")
    names=[x.filename for x in infos]
    if len(names)!=len(set(names)) or any(x.flag_bits&1 or x.compress_type not in (zipfile.ZIP_STORED,zipfile.ZIP_DEFLATED) for x in infos):
        reject("DOCX_INVALID")
    if any(n not in SAFE_PARTS for n in names):
        reject()
    if not {PART,"[Content_Types].xml","_rels/.rels"}.issubset(names):
        reject("DOCX_INVALID")
    if any(x.file_size>MAX_XML and x.filename.endswith((".xml",".rels")) for x in infos):
        reject("LIMIT_EXCEEDED")
    types=safe_xml(z,"[Content_Types].xml")
    if types.tag!=CT+"Types":
        reject("DOCX_INVALID")
    main=[x for x in types if x.tag==CT+"Override" and x.get("PartName")=="/"+PART]
    if len(main)!=1 or main[0].get("ContentType")!=MAIN_TYPE:
        reject("DOCX_INVALID")
    main_targets=[]
    for name in names:
        if not name.endswith(".rels"):
            continue
        rels=safe_xml(z,name)
        if rels.tag!=REL+"Relationships":
            reject("DOCX_INVALID")
        ids=set()
        for item in rels:
            typ=item.get("Type","").rsplit("/",1)[-1]
            target=item.get("Target","")
            ident=item.get("Id")
            if item.tag!=REL+"Relationship" or not ident or ident in ids:
                reject("DOCX_INVALID")
            ids.add(ident)
            if item.get("TargetMode","Internal")!="Internal" or typ not in SAFE_REL_SUFFIXES:
                reject()
            if typ=="officeDocument":
                main_targets.append((name,target))
    if main_targets not in [[("_rels/.rels",PART)],[("_rels/.rels","/"+PART)]]:
        reject("DOCX_INVALID")


def paragraph(p):
    parts=[]
    style=None
    for node in p:
        if node.tag==W+"pPr":
            # Safe formatting only; explicit numbering/section breaks/outline overrides
            # require a separate structural adapter.
            allowed={"pStyle","spacing","ind","jc","keepNext","keepLines","pageBreakBefore",
                     "widowControl","tabs","contextualSpacing","rPr","pBdr","shd"}
            if any(x.tag not in {W+y for y in allowed} for x in node):
                reject()
            styles=node.findall(W+"pStyle")
            if len(styles)>1:
                reject("DOCX_INVALID")
            if styles:
                style=styles[0].get(W+"val")
                if not style or len(style)>128:
                    reject("DOCX_INVALID")
        elif node.tag==W+"r":
            for run in node:
                if run.tag==W+"rPr":
                    # Formatting is not interpreted; revisions inside run properties rejected.
                    if any(x.tag==W+"rPrChange" for x in run.iter()):
                        reject()
                elif run.tag==W+"t":
                    if len(run):
                        reject("DOCX_INVALID")
                    parts.append(run.text or "")
                elif run.tag==W+"tab":
                    parts.append("\t")
                elif run.tag in (W+"br",W+"cr") and run.get(W+"type","textWrapping")=="textWrapping":
                    parts.append("\n")
                else:
                    reject()
        else:
            reject()
    t="".join(parts)+"\n"
    if BAD_CONTROL.search(t) or "\ufffd" in t:
        reject("DOCX_TEXT_INVALID")
    return t,style


def units_from_doc(root):
    if root.tag!=W+"document" or len(root)!=1 or root[0].tag!=W+"body":
        reject("DOCX_INVALID")
    units=[]
    table_id=0
    seen_section=False
    def add(p,loc):
        text,style=paragraph(p)
        if len(units)>=MAX_UNITS:
            reject("LIMIT_EXCEEDED")
        # Record raw style identifier. Only conventional Heading1..9 names are
        # labelled as candidates, not an inferred semantic numbering hierarchy.
        level=int(style[-1]) if style and re.fullmatch(r"Heading[1-9]",style) else None
        units.append(({"unit_id":f"D{len(units)+1:06d}","part":PART,**loc,
                       "style_id":style,"heading_candidate":level},text))
    for pos,node in enumerate(root[0],1):
        if seen_section:
            reject("DOCX_INVALID")
        if node.tag==W+"p":
            add(node,{"body_index":pos,"paragraph":1})
        elif node.tag==W+"tbl":
            table_id+=1
            rows=[x for x in node if x.tag==W+"tr"]
            if not rows or any(x.tag not in (W+"tblPr",W+"tblGrid",W+"tr") for x in node):
                reject()
            grid=node.find(W+"tblGrid")
            cols=len(grid) if grid is not None else 0
            if cols>MAX_COLS or (grid is not None and any(x.tag!=W+"gridCol" for x in grid)):
                reject()
            for row_i,row in enumerate(rows,1):
                cells=[x for x in row if x.tag==W+"tc"]
                if any(x.tag not in (W+"trPr",W+"tc") for x in row) or any(row.find(W+"trPr/"+W+k) is not None for k in ("gridBefore","gridAfter","trPrChange")):
                    reject()
                if not cols:
                    cols=len(cells)
                if not 1<=cols<=MAX_COLS or len(cells)!=cols:
                    reject()
                for col_i,cell in enumerate(cells,1):
                    props=cell.find(W+"tcPr")
                    if props is not None and any(x.tag not in {W+y for y in ("tcW","tcBorders","shd","vAlign","tcMar","textDirection","noWrap")} for x in props):
                        reject()
                    paras=[x for x in cell if x.tag==W+"p"]
                    if not paras or any(x.tag not in (W+"tcPr",W+"p") for x in cell):
                        reject()
                    for i,para in enumerate(paras,1):
                        add(para,{"body_index":pos,"table":table_id,"row":row_i,"column":col_i,"paragraph":i})
        elif node.tag==W+"sectPr":
            seen_section=True
            if any(x.tag not in {W+y for y in ("pgSz","pgMar","cols","docGrid","pgNumType","type")} for x in node):
                reject()
        else:
            reject()
    return units


def unit_blocks(loc,text,ordinal):
    rows=[]
    for offset in range(0,len(text),BLOCK_CHARS):
        raw=text[offset:offset+BLOCK_CHARS]
        i=ordinal+len(rows)+1
        rows.append({"block_id":f"B{i:06d}","ordinal":i,"kind":"text","method":METHOD,
                     "method_version":"0.1.0","raw_text":raw,
                     "locator":{**loc,"char_start":offset,"char_end_exclusive":offset+len(raw)}})
    return rows


def extract_docx(path,hint="auto",max_chars=MAX_CHARS):
    check_header(path)
    if hint!="auto":
        reject("ENCODING_INVALID")
    try:
        with zipfile.ZipFile(path) as z:
            inspect_package(z)
            root=safe_xml(z,PART)
            units=units_from_doc(root)
        blocks=[]; manifest=[]; total=lines=0
        nonempty=False
        for loc,t in units:
            nonempty |= bool(t.strip())
            total+=len(t)
            if total>max_chars:
                reject("LIMIT_EXCEEDED")
            lines+=line_count(t)
            blocks.extend(unit_blocks(loc,t,len(blocks)))
            manifest.append({**loc,"characters":len(t),"text_sha256":hashlib.sha256(t.encode()).hexdigest()})
        if not nonempty:
            reject("EMPTY_INPUT")
        return {"format":"docx","encoding":"OOXML_TEXT","bom_hex":"","bytes":path.stat().st_size,
                "input_sha256":sha256_file(path),"characters":total,"lines":lines,
                "unit_count":len(manifest),"units":manifest,"blocks":blocks}
    except ReaderError:
        raise
    except Exception:
        reject("DOCX_INVALID")


def verify_docx(path,payload,repeated,expected_sha,max_chars):
    try:
        if (payload!=repeated or payload["format"]!="docx" or payload["encoding"]!="OOXML_TEXT"
                or payload["bom_hex"]!="" or payload["input_sha256"]!=expected_sha
                or sha256_file(path)!=expected_sha or payload["bytes"]!=path.stat().st_size):
            raise ValueError()
        count=payload["unit_count"]
        if type(count) is not int or not 1<=count<=MAX_UNITS or count!=len(payload["units"]):
            raise ValueError()
        blocks=payload["blocks"]; cursor=chars=lines=0; report=[]
        previous=(0,0,0,0)
        table_for_body={}
        for i,u in enumerate(payload["units"],1):
            loc={k:v for k,v in u.items() if k not in ("characters","text_sha256")}
            if loc["unit_id"]!=f"D{i:06d}" or loc["part"]!=PART:
                raise ValueError()
            keys={"unit_id","part","body_index","paragraph","style_id","heading_candidate"}
            table_keys={"table","row","column"}
            if set(loc) not in (keys,keys|table_keys):
                raise ValueError()
            values=[loc["body_index"],loc["paragraph"]]+[loc[k] for k in table_keys if k in loc]
            if any(type(x) is not int or x<1 for x in values):
                raise ValueError()
            if "table" in loc:
                if loc["column"]>MAX_COLS:
                    raise ValueError()
                if table_for_body.setdefault(loc["body_index"],loc["table"])!=loc["table"]:
                    raise ValueError()
                order=(loc["body_index"],loc["row"],loc["column"],loc["paragraph"])
            else:
                if loc["paragraph"]!=1:
                    raise ValueError()
                order=(loc["body_index"],0,0,1)
            if order<=previous:
                raise ValueError()
            previous=order
            start=cursor
            while cursor<len(blocks) and blocks[cursor]["locator"]["unit_id"]==loc["unit_id"]:
                cursor+=1
            t="".join(b["raw_text"] for b in blocks[start:cursor])
            if (not t.endswith("\n") or BAD_CONTROL.search(t) or "\ufffd" in t or
                u["characters"]!=len(t) or u["text_sha256"]!=hashlib.sha256(t.encode()).hexdigest()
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
            "scope":"DOCX_MAIN_PART_UNIT_COVERAGE_ONLY","semantic_quality":"NOT_ASSESSED"}
