"""DR-QA-FORMAT-001: generate one synthetic document in multiple containers.

Inputs are generated locally; the real ReaderService receives the original
format, not a pre-extracted TXT. No external conversion services or LLM.
"""
from __future__ import annotations

import codecs
import difflib
import hashlib
import html
import io
import json
import os
from pathlib import Path
import tempfile
import time
import zipfile
import importlib.metadata

from src.alina_reader.service import ReaderService
from src.alina_reader.core import ReaderError

FIXTURE = Path(__file__).with_name("fixtures") / "GOLD-001.json"
CASES = {
    "TXT_UTF8": (".txt", "auto"), "TXT_UTF8_BOM": (".txt", "auto"),
    "TXT_CP1251": (".txt", "cp1251"), "TXT_UTF16LE": (".txt", "auto"),
    "DOCX": (".docx", "auto"), "RTF": (".rtf", "auto"),
    "HTML": (".html", "auto"), "EPUB": (".epub", "auto"), "XLSX": (".xlsx", "auto"), "PPTX": (".pptx", "auto"), "ODT": (".odt", "auto"), "ODS": (".ods", "auto"), "ODP": (".odp", "auto"),
    "PDF_TEXT": (".pdf", "auto"), "PDF_SCAN": (".pdf", "auto"), "PDF_MIXED": (".pdf", "auto"), "PDF_REGION": (".pdf", "auto"),
    "PNG": (".png", "auto"), "JPEG": (".jpg", "auto"),
}
OCR_CASES = {"PDF_SCAN","PNG","JPEG","PDF_MIXED","PDF_REGION"}
TXT_CASES = {k for k in CASES if k.startswith("TXT_")}
READ_ERRORS = {"UNSUPPORTED_FORMAT", "ENCODING_UNKNOWN", "ENCODING_INVALID",
               "ENCODING_CONFLICT", "BINARY_OR_CONTROL_CONTENT", "EMPTY_INPUT",
               "LIMIT_EXCEEDED", "WORKER_TIMEOUT", "WORKER_FAILED",
               "STORE_OR_RUNTIME_ERROR", "PROVENANCE_OR_COVERAGE_INVALID", "PDF_OCR_REQUIRED",
               "PDF_DEPENDENCY_MISSING", "PDF_INVALID", "PDF_COMPLEX_CONTENT", "PDF_ENCRYPTED", "PDF_TEXT_INVALID", "DOCX_INVALID", "DOCX_COMPLEX_CONTENT", "DOCX_TEXT_INVALID", "HTML_INVALID", "HTML_COMPLEX_CONTENT", "HTML_TEXT_INVALID", "RTF_INVALID", "RTF_COMPLEX_CONTENT", "RTF_TEXT_INVALID", "EPUB_INVALID", "EPUB_COMPLEX_CONTENT", "EPUB_TEXT_INVALID", "EPUB_UNSAFE_PATH", "XLSX_INVALID", "XLSX_COMPLEX_CONTENT", "XLSX_TEXT_INVALID", "XLSX_UNSAFE_PATH", "PPTX_INVALID", "PPTX_COMPLEX_CONTENT", "PPTX_TEXT_INVALID", "PPTX_UNSAFE_PATH", "ODT_INVALID", "ODT_COMPLEX_CONTENT", "ODT_TEXT_INVALID", "ODT_UNSAFE_PATH", "ODS_INVALID", "ODS_COMPLEX_CONTENT", "ODS_TEXT_INVALID", "ODS_UNSAFE_PATH", "ODP_INVALID", "ODP_COMPLEX_CONTENT", "ODP_TEXT_INVALID", "ODP_UNSAFE_PATH", "OCR_DEPENDENCY_MISSING", "OCR_LANGUAGE_MISSING", "OCR_EMPTY", "OCR_INVALID_OUTPUT", "OCR_INVALID_IMAGE", "OCR_COMPLEX_IMAGE", "OCR_TIMEOUT", "OCR_ENGINE_ERROR"}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def archive(files):
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w") as z:
        for name, content in files.items():
            entry = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            z.writestr(entry, content)
    return out.getvalue()


def font_path():
    windir = Path(os.environ.get("WINDIR", "C:/Windows"))
    candidates = [windir/"Fonts"/"arial.ttf",
                  Path("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"),
                  Path("/usr/share/fonts/truetype/liberation2/LiberationSans-Regular.ttf")]
    for path in candidates:
        if path.is_file():
            return path
    raise FileNotFoundError("font_missing")


def make_image(text):
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype(str(font_path()), 30)
    lines = text.splitlines()
    width = max(int(font.getlength(line)) for line in lines) + 100
    image = Image.new("RGB", (max(width, 1200), 80 + 52*len(lines)), "white")
    draw = ImageDraw.Draw(image)
    for i, line in enumerate(lines):
        draw.text((40, 32+52*i), line, font=font, fill="black")
    return image


def generate(case, text):
    lines = text.splitlines()
    paragraphs = "".join("<p>"+html.escape(line)+"</p>" for line in lines)
    if case == "TXT_UTF8":
        return text.encode("utf-8")
    if case == "TXT_UTF8_BOM":
        return codecs.BOM_UTF8 + text.encode("utf-8")
    if case == "TXT_CP1251":
        return text.encode("cp1251")
    if case == "TXT_UTF16LE":
        return codecs.BOM_UTF16_LE + text.encode("utf-16-le")
    if case == "HTML":
        return ('<!doctype html><html lang="ru"><meta charset="utf-8"><body>'+paragraphs+"</body></html>").encode()
    if case == "RTF":
        def rtf(s):
            units = s.encode("utf-16-le")
            return "".join(chr(n) if 32<=n<127 and n not in (92,123,125) else
                           r"\u"+str(n if n<32768 else n-65536)+"?"
                           for n in (int.from_bytes(units[i:i+2],"little") for i in range(0,len(units),2)))
        return (r"{\rtf1\ansi\uc1 " + r"\par ".join(rtf(line) for line in lines) + r"\par}").encode("ascii")
    if case == "DOCX":
        w = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
        body = "".join('<w:p><w:r><w:t xml:space="preserve">'+html.escape(line)+'</w:t></w:r></w:p>' for line in lines)
        return archive({
            "[Content_Types].xml": '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>',
            "_rels/.rels": '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/></Relationships>',
            "word/document.xml": f'<w:document xmlns:w="{w}"><w:body>{body}</w:body></w:document>'})
    if case == "ODP":
        o="urn:oasis:names:tc:opendocument:xmlns:office:1.0"
        t="urn:oasis:names:tc:opendocument:xmlns:text:1.0"
        d="urn:oasis:names:tc:opendocument:xmlns:drawing:1.0"
        m="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0"
        mime="application/vnd.oasis.opendocument.presentation"
        pars="".join(f'<text:p>{html.escape(line)}</text:p>' for line in lines)
        return archive({
            "mimetype":mime,
            "META-INF/manifest.xml":f'<manifest:manifest xmlns:manifest="{m}" manifest:version="1.3"><manifest:file-entry manifest:full-path="/" manifest:media-type="{mime}" manifest:version="1.3"/><manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/></manifest:manifest>',
            "content.xml":f'<office:document-content xmlns:office="{o}" xmlns:text="{t}" xmlns:draw="{d}" office:version="1.3"><office:body><office:presentation><draw:page draw:name="GOLD-001"><draw:frame draw:name="Text"><draw:text-box>{pars}</draw:text-box></draw:frame></draw:page></office:presentation></office:body></office:document-content>'})
    if case == "ODS":
        o="urn:oasis:names:tc:opendocument:xmlns:office:1.0"
        t="urn:oasis:names:tc:opendocument:xmlns:text:1.0"
        b="urn:oasis:names:tc:opendocument:xmlns:table:1.0"
        m="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0"
        mime="application/vnd.oasis.opendocument.spreadsheet"
        rows="".join(f'<table:table-row><table:table-cell office:value-type="string"><text:p>{html.escape(line)}</text:p></table:table-cell></table:table-row>' for line in lines)
        return archive({
            "mimetype":mime,
            "META-INF/manifest.xml":f'<manifest:manifest xmlns:manifest="{m}" manifest:version="1.3"><manifest:file-entry manifest:full-path="/" manifest:media-type="{mime}" manifest:version="1.3"/><manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/></manifest:manifest>',
            "content.xml":f'<office:document-content xmlns:office="{o}" xmlns:text="{t}" xmlns:table="{b}" office:version="1.3"><office:body><office:spreadsheet><table:table table:name="GOLD-001">{rows}</table:table></office:spreadsheet></office:body></office:document-content>'})
    if case == "ODT":
        o="urn:oasis:names:tc:opendocument:xmlns:office:1.0"
        t="urn:oasis:names:tc:opendocument:xmlns:text:1.0"
        m="urn:oasis:names:tc:opendocument:xmlns:manifest:1.0"
        mime="application/vnd.oasis.opendocument.text"
        pars="".join(f'<text:p>{html.escape(line)}</text:p>' for line in lines)
        return archive({
            "mimetype":mime,
            "META-INF/manifest.xml":f'<manifest:manifest xmlns:manifest="{m}" manifest:version="1.3"><manifest:file-entry manifest:full-path="/" manifest:media-type="{mime}" manifest:version="1.3"/><manifest:file-entry manifest:full-path="content.xml" manifest:media-type="text/xml"/></manifest:manifest>',
            "content.xml":f'<office:document-content xmlns:office="{o}" xmlns:text="{t}" office:version="1.3"><office:body><office:text>{pars}</office:text></office:body></office:document-content>'})
    if case == "PPTX":
        w="http://schemas.openxmlformats.org/presentationml/2006/main"
        a="http://schemas.openxmlformats.org/drawingml/2006/main"
        r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
        p="http://schemas.openxmlformats.org/package/2006/relationships"
        m="application/vnd.openxmlformats-officedocument.presentationml."
        pars="".join(f'<a:p><a:r><a:t>{html.escape(line)}</a:t></a:r></a:p>' for line in lines)
        return archive({
            "[Content_Types].xml": f'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/ppt/presentation.xml" ContentType="{m}presentation.main+xml"/><Override PartName="/ppt/slides/slide1.xml" ContentType="{m}slide+xml"/></Types>',
            "_rels/.rels": f'<Relationships xmlns="{p}"><Relationship Id="rId1" Type="{r}/officeDocument" Target="ppt/presentation.xml"/></Relationships>',
            "ppt/presentation.xml": f'<p:presentation xmlns:p="{w}" xmlns:r="{r}"><p:sldIdLst><p:sldId id="256" r:id="rId1"/></p:sldIdLst><p:sldSz cx="9144000" cy="6858000"/><p:notesSz cx="6858000" cy="9144000"/></p:presentation>',
            "ppt/_rels/presentation.xml.rels": f'<Relationships xmlns="{p}"><Relationship Id="rId1" Type="{r}/slide" Target="slides/slide1.xml"/></Relationships>',
            "ppt/slides/slide1.xml": f'<p:sld xmlns:p="{w}" xmlns:a="{a}"><p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr/><p:sp><p:nvSpPr><p:cNvPr id="2" name="Text"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr><p:spPr/><p:txBody><a:bodyPr/><a:lstStyle/>{pars}</p:txBody></p:sp></p:spTree></p:cSld></p:sld>'})
    if case == "XLSX":
        w="http://schemas.openxmlformats.org/spreadsheetml/2006/main"
        r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"
        p="http://schemas.openxmlformats.org/package/2006/relationships"
        m="application/vnd.openxmlformats-officedocument.spreadsheetml."
        rows="".join(f'<row r="{i}"><c r="A{i}" t="inlineStr"><is><t xml:space="preserve">{html.escape(line)}</t></is></c></row>' for i,line in enumerate(lines,1))
        return archive({
            "[Content_Types].xml": f'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="{m}sheet.main+xml"/><Override PartName="/xl/worksheets/sheet1.xml" ContentType="{m}worksheet+xml"/></Types>',
            "_rels/.rels": f'<Relationships xmlns="{p}"><Relationship Id="rId1" Type="{r}/officeDocument" Target="xl/workbook.xml"/></Relationships>',
            "xl/workbook.xml": f'<workbook xmlns="{w}" xmlns:r="{r}"><sheets><sheet name="GOLD-001" sheetId="1" r:id="rId1"/></sheets></workbook>',
            "xl/_rels/workbook.xml.rels": f'<Relationships xmlns="{p}"><Relationship Id="rId1" Type="{r}/worksheet" Target="worksheets/sheet1.xml"/></Relationships>',
            "xl/worksheets/sheet1.xml": f'<worksheet xmlns="{w}"><sheetData>{rows}</sheetData></worksheet>'})
    if case == "EPUB":
        return archive({
            "mimetype": "application/epub+zip",
            "META-INF/container.xml": '<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="book.opf" media-type="application/oebps-package+xml"/></rootfiles></container>',
            "book.opf": '<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="id"><metadata xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:identifier id="id">urn:alina:gold001</dc:identifier><dc:title>GOLD-001</dc:title><dc:language>ru</dc:language><meta property="dcterms:modified">2026-12-27T00:00:00Z</meta></metadata><manifest><item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/><item id="doc" href="doc.xhtml" media-type="application/xhtml+xml"/></manifest><spine><itemref idref="doc"/></spine></package>',
            "nav.xhtml": '<html xmlns="http://www.w3.org/1999/xhtml" xmlns:epub="http://www.idpf.org/2007/ops"><head><title>Contents</title></head><body><nav epub:type="toc"><ol><li><a href="doc.xhtml">GOLD-001</a></li></ol></nav></body></html>',
            "doc.xhtml": '<html xmlns="http://www.w3.org/1999/xhtml"><head><title>GOLD-001</title></head><body>'+paragraphs+'</body></html>'})
    out = io.BytesIO()
    if case in {"PNG", "JPEG"}:
        make_image(text).save(out, format=case, **({"quality":95} if case=="JPEG" else {}))
    elif case in {"PDF_MIXED","PDF_REGION"}:
        from reportlab.pdfgen import canvas
        from reportlab.lib.utils import ImageReader
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        # Same GOLD-001, first four lines digital, remaining three on a scan.
        pdfmetrics.registerFont(TTFont("GoldFont", str(font_path())))
        c = canvas.Canvas(out, pagesize=(595,842), invariant=1)
        c.setFont("GoldFont", 12)
        for i,line in enumerate(lines[:4]):
            c.drawString(35, 800-i*24, line)
        if case=="PDF_MIXED":
            c.showPage()
        image = make_image("\n".join(lines[4:])+"\n")
        try:
            c.drawImage(ImageReader(image), 20, (822 if case=="PDF_MIXED" else 650)-555*image.height/image.width,
                        width=555, height=555*image.height/image.width)
        finally:
            image.close()
        c.showPage()
        c.save()
    elif case in {"PDF_TEXT","PDF_SCAN"}:
        from reportlab.pdfgen import canvas
        from reportlab.lib.utils import ImageReader
        from reportlab.pdfbase import pdfmetrics
        from reportlab.pdfbase.ttfonts import TTFont
        if case == "PDF_TEXT":
            pdfmetrics.registerFont(TTFont("GoldFont", str(font_path())))
            c = canvas.Canvas(out, pagesize=(595,842), invariant=1)
            c.setFont("GoldFont", 12)
            for i,line in enumerate(lines):
                c.drawString(35, 800-i*24, line)
        else:
            image = make_image(text)
            c = canvas.Canvas(out, pagesize=(595,842), invariant=1)
            c.drawImage(ImageReader(image), 20, (822 if case=="PDF_MIXED" else 650)-555*image.height/image.width,
                        width=555, height=555*image.height/image.width)
        c.showPage()
        c.save()
    else:
        raise ValueError("unknown case")
    return out.getvalue()


def compare(text, actual, critical):
    # Only newline conventions and one terminal line break may differ in
    # structured formats. Exact TXT is checked independently.
    def normalized(s):
        return s.replace("\r\n","\n").replace("\r","\n").removesuffix("\n")
    a,b = normalized(text),normalized(actual)
    if len(b)>10000: raise ValueError("unexpected golden output size")
    seq = difflib.SequenceMatcher(None, a, b, autojunk=False)
    edits = {k:0 for k in ("deleted","inserted","replaced_expected","replaced_actual")}
    for op,i,j,k,l in seq.get_opcodes():
        if op == "delete": edits["deleted"] += j-i
        elif op == "insert": edits["inserted"] += l-k
        elif op == "replace":
            edits["replaced_expected"] += j-i
            edits["replaced_actual"] += l-k
    found = [i+1 for i,line in enumerate(critical) if line in b.splitlines()]
    return {"exact_text":text==actual,"normalized_equal":a==b,
            "expected_characters":len(text),"actual_characters":len(actual),
            "character_similarity":round(seq.ratio(),6),"critical_lines_found":len(found),
            "critical_lines_total":len(critical),"missing_line_ids":[i+1 for i in range(len(critical)) if i+1 not in found],
            "edits":edits,"text_sha256":digest(actual.encode("utf-8"))}


def edit_distance(a,b):
    if len(a)*len(b)>10_000_000: raise ValueError("metric budget exceeded")
    prev=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        curr=[i]
        for j,y in enumerate(b,1):
            curr.append(min(curr[-1]+1,prev[j]+1,prev[j-1]+(x!=y)))
        prev=curr
    return prev[-1]


def ocr_metrics(expected,actual):
    def norm(s): return s.replace("\r\n","\n").replace("\r","\n").removesuffix("\n")
    a,b=norm(expected),norm(actual)
    return {"cer":edit_distance(a,b)/len(a),"wer":edit_distance(a.split(),b.split())/len(a.split())}


def run_case(case, gold, folder):
    extension,hint = CASES[case]
    row = {"id":case,"extension":extension,"encoding_hint":hint,"generation":"NOT_RUN",
           "status":"ERROR","reader_error":None,"comparison":None}
    start = time.perf_counter()
    try:
        raw = generate(case,gold["text"])
    except (ImportError,FileNotFoundError):
        return dict(row,generation="BLOCKED",status="BLOCKED",reason="fixture_dependency_or_font_missing")
    except Exception:
        return dict(row,generation="ERROR",reason="fixture_generation_failed")
    row.update(generation="PASS",generation_s=round(time.perf_counter()-start,6),
               input_sha256=digest(raw),input_bytes=len(raw))
    source = folder/(case+extension)
    source.write_bytes(raw)
    root = folder/(case+"-store")
    svc = ReaderService(root)
    start=time.perf_counter()
    meta=svc.read(io.BytesIO(source.read_bytes()),len(raw),extension,hint)
    row.update(read_s=round(time.perf_counter()-start,6),gate=meta.get("gate"),
               reader_error=meta.get("error") if meta.get("error") in READ_ERRORS else None)
    if meta.get("gate")!="READY":
        try:
            svc.representation_bytes(meta["run_id"])
            denied=False
        except ReaderError:
            denied=True
        row["safe_rejection"]=denied and not (root/meta["run_id"]/"original.bin").exists() and not any(root.glob(".stage-*"))
        row["status"]="UNSUPPORTED" if row["safe_rejection"] and ((case not in TXT_CASES and row["reader_error"]=="UNSUPPORTED_FORMAT")) else "FAIL"
        if row["safe_rejection"] and row["reader_error"] in {"PDF_DEPENDENCY_MISSING","OCR_DEPENDENCY_MISSING","OCR_LANGUAGE_MISSING"}:
            row["status"]="BLOCKED"
        return row
    rep=json.loads(svc.representation_bytes(meta["run_id"]))
    actual="".join(block["raw_text"] for block in rep["extraction"]["blocks"])
    m=compare(gold["text"],actual,gold["critical_lines"])
    row.update(comparison=m,source_sha_match=meta.get("source_sha256")==digest(raw))
    ok=(m["exact_text"] if case in TXT_CASES or case in {"HTML","RTF","EPUB","XLSX","PPTX","ODT","ODS","ODP"} else m["normalized_equal"]) and not m["missing_line_ids"] and row["source_sha_match"]
    if case in TXT_CASES:
        ok=ok and meta.get("coverage")==1 and rep["quality"].get("roundtrip_sha256_match") is True
    if case=="PDF_TEXT":
        q=rep["quality"]
        row["pdf_page_gate"]=q.get("page_coverage")==1 and q.get("repeat_extraction_match") is True and q.get("byte_coverage") is None and meta.get("pages")==1
        row["pdf_parser_version"]=rep["extraction"]["parser_version"]
        ok=ok and row["pdf_page_gate"]
    if case=="DOCX":
        q=rep["quality"]
        row["docx_unit_gate"]=q.get("unit_coverage")==1 and q.get("repeat_extraction_match") is True and q.get("byte_coverage") is None and meta.get("units")==len(gold["critical_lines"])
        ok=ok and row["docx_unit_gate"]
    if case=="HTML":
        q=rep["quality"]
        row["html_unit_gate"]=q.get("scope")=="HTML_STATIC_LEXICAL_UNIT_COVERAGE_ONLY" and q.get("unit_coverage")==1 and q.get("repeat_extraction_match") is True and q.get("byte_coverage") is None and meta.get("units")==len(gold["critical_lines"])
        ok=ok and row["html_unit_gate"]
    if case=="RTF":
        q=rep["quality"]
        row["rtf_unit_gate"]=q.get("scope")=="RTF_LEXICAL_PARAGRAPH_COVERAGE_ONLY" and q.get("unit_coverage")==1 and q.get("repeat_extraction_match") is True and q.get("byte_coverage") is None and meta.get("units")==len(gold["critical_lines"])
        ok=ok and row["rtf_unit_gate"]
    if case=="EPUB":
        q=rep["quality"];e=rep["extraction"]
        row["epub_unit_gate"]=q.get("scope")=="EPUB_SPINE_LEXICAL_UNIT_COVERAGE_ONLY" and q.get("unit_coverage")==1 and q.get("repeat_extraction_match") is True and q.get("byte_coverage") is None and meta.get("units")==len(gold["critical_lines"]) and e.get("chapter_count")==1 and [c["member"] for c in e.get("chapters",[])]==["doc.xhtml"]
        ok=ok and row["epub_unit_gate"]
    if case=="XLSX":
        q=rep["quality"];e=rep["extraction"]
        row["xlsx_unit_gate"]=q.get("scope")=="XLSX_LEXICAL_CELL_COVERAGE_ONLY" and q.get("unit_coverage")==1 and q.get("repeat_extraction_match") is True and q.get("byte_coverage") is None and q.get("formula_evaluation")=="NOT_PERFORMED" and meta.get("units")==len(gold["critical_lines"]) and e.get("sheet_count")==1 and [u["cell"] for u in e["units"]]==[f"A{i}" for i in range(1,len(gold["critical_lines"])+1)]
        ok=ok and row["xlsx_unit_gate"]
    if case=="PPTX":
        q=rep["quality"];e=rep["extraction"]
        row["pptx_unit_gate"]=q.get("scope")=="PPTX_SLIDE_PARAGRAPH_COVERAGE_ONLY" and q.get("unit_coverage")==1 and q.get("repeat_extraction_match") is True and q.get("byte_coverage") is None and q.get("visual_layout")=="NOT_ASSESSED" and meta.get("units")==len(gold["critical_lines"]) and e.get("slide_count")==1 and [(u["slide_index"],u["shape_index"],u["paragraph"]) for u in e["units"]]==[(1,1,i) for i in range(1,len(gold["critical_lines"])+1)]
        ok=ok and row["pptx_unit_gate"]
    if case=="ODT":
        q=rep["quality"];e=rep["extraction"]
        row["odt_unit_gate"]=q.get("scope")=="ODT_BODY_PARAGRAPH_COVERAGE_ONLY" and q.get("unit_coverage")==1 and q.get("repeat_extraction_match") is True and q.get("byte_coverage") is None and q.get("visual_layout")=="NOT_ASSESSED" and meta.get("units")==len(gold["critical_lines"]) and [u["body_index"] for u in e["units"]]==list(range(1,len(gold["critical_lines"])+1))
        ok=ok and row["odt_unit_gate"]
    if case=="ODS":
        q=rep["quality"];e=rep["extraction"]
        row["ods_unit_gate"]=q.get("scope")=="ODS_LEXICAL_CELL_COVERAGE_ONLY" and q.get("unit_coverage")==1 and q.get("repeat_extraction_match") is True and q.get("byte_coverage") is None and q.get("formula_evaluation")=="NOT_PERFORMED" and meta.get("units")==len(gold["critical_lines"]) and e.get("sheet_count")==1 and [u["cell"] for u in e["units"]]==[f"A{i}" for i in range(1,len(gold["critical_lines"])+1)]
        ok=ok and row["ods_unit_gate"]
    if case=="ODP":
        q=rep["quality"];e=rep["extraction"]
        row["odp_unit_gate"]=q.get("scope")=="ODP_SLIDE_PARAGRAPH_COVERAGE_ONLY" and q.get("unit_coverage")==1 and q.get("repeat_extraction_match") is True and q.get("byte_coverage") is None and q.get("visual_layout")=="NOT_ASSESSED" and meta.get("units")==len(gold["critical_lines"]) and e.get("slide_count")==1 and [(u["slide_index"],u["shape_index"],u["paragraph"]) for u in e["units"]]==[(1,1,i) for i in range(1,len(gold["critical_lines"])+1)]
        ok=ok and row["odp_unit_gate"]
    if case in OCR_CASES:
        q=rep["quality"];e=rep["extraction"]
        row["ocr_gate"]=q.get("scope")==({"PDF_MIXED":"MIXED_PDF_OCR_CANDIDATE_ONLY","PDF_REGION":"PDF_REGION_OCR_CANDIDATE_ONLY"}.get(case,"OCR_CANDIDATE_ONLY")) and q.get("page_coverage")==1 and q.get("byte_coverage") is None and q.get("recognition_accuracy")=="NOT_ASSESSED" and q.get("repeat_extraction_match") is True
        if case=="PDF_MIXED":
            row["mixed_page_gate"]=(meta.get("pages")==2 and meta.get("coverage_kind")=="mixed_pdf_candidates"
                and q.get("knowledge_handoff")=="BLOCKED" and meta.get("knowledge_handoff")=="BLOCKED"
                and [u["state"] for u in q.get("units",[])]==["EXTRACTED","OCR_CANDIDATE"]
                and [p["route"] for p in e.get("pages",[])]==["TEXT_LAYER","OCR_CANDIDATE"])
            row["page_routes"]=[p["route"] for p in e.get("pages",[])]
            ok=ok and row["mixed_page_gate"]
        if case=="PDF_REGION":
            row["region_gate"]=(meta.get("pages")==1 and meta.get("coverage_kind")=="region_pdf_candidates"
                and q.get("knowledge_handoff")=="BLOCKED" and meta.get("knowledge_handoff")=="BLOCKED"
                and q.get("locators_valid") is True and e.get("digital_blocks",0)>0
                and len(e.get("region_bbox_pixels",[]))==4)
            ok=ok and row["region_gate"]
        row["ocr_version"]=e["ocr_version"]
        row["ocr_languages"]=e["ocr_languages"]
        row.update(ocr_metrics(gold["text"],actual))
        ok=ok and row["ocr_gate"] and row["cer"]==0 and row["wer"]==0
    row["status"]="PASS" if ok else "FAIL"
    return row


def run_suite():
    gold=json.loads(FIXTURE.read_text(encoding="utf-8"))
    if gold["id"]!="GOLD-001" or gold["text"].splitlines()!=gold["critical_lines"]:
        raise ValueError("invalid golden fixture")
    versions={}
    for package in ("Pillow","reportlab"):
        try: versions[package]=importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError: versions[package]=None
    with tempfile.TemporaryDirectory(prefix="alina-format-") as directory:
        rows=[run_case(case,gold,Path(directory)) for case in CASES]
    return {"profile":"DR-QA-FORMAT-001","fixture_sha256":digest(FIXTURE.read_bytes()),
            "canonical_utf8_sha256":digest(gold["text"].encode("utf-8")),
            "generator_dependencies":versions,"rows":rows}

