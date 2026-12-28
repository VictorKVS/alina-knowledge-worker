"""DR-09: bounded local OCR candidate extraction, never semantic verification."""
from __future__ import annotations
import csv
import hashlib
import io
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
from collections import OrderedDict

from .core import ReaderError, sha256_file, MAX_CHARS, BLOCK_CHARS, BAD_CONTROL, line_count

METHOD="tesseract-tsv-v1"
MAX_PIXELS=20_000_000
MAX_TOTAL_PIXELS=100_000_000
MAX_PAGES=10
LANG="rus+eng"
TIMEOUT=20


def reject(code):
    raise ReaderError(code,review=True)


def check_image_header(path,format_name):
    with path.open("rb") as f: prefix=f.read(8)
    if not ((format_name=="png" and prefix==b"\x89PNG\r\n\x1a\n") or
            (format_name=="jpeg" and prefix.startswith(b"\xff\xd8\xff"))):
        raise ReaderError("UNSUPPORTED_FORMAT")


def get_engine(language=LANG):
    # Config is operator-controlled, never an upload field.
    from .preflight import tesseract_binary, configure_local_ocr
    configure_local_ocr()
    binary=tesseract_binary()
    if not binary:
        reject("OCR_DEPENDENCY_MISSING")
    try:
        version=subprocess.run([binary,"--version"],capture_output=True,timeout=5,check=True).stdout.decode("utf-8","replace").splitlines()[0]
        lang=subprocess.run([binary,"--list-langs"],capture_output=True,timeout=5,check=True).stdout.decode("utf-8","replace")
        if not set(language.split("+")).issubset(set(lang.splitlines())):
            reject("OCR_LANGUAGE_MISSING")
        m=re.match(r"tesseract\s+(\S+)",version,re.I)
        if not m: reject("OCR_DEPENDENCY_MISSING")
        return binary,m.group(1)
    except ReaderError: raise
    except (OSError,ValueError,IndexError,subprocess.SubprocessError): reject("OCR_DEPENDENCY_MISSING")


def check_pixels(w,h):
    if type(w) is not int or type(h) is not int or w<=0 or h<=0 or w*h>MAX_PIXELS:
        reject("LIMIT_EXCEEDED")


def parse_tsv(raw,w,h):
    """Only level-5 words; preserve reading order and line-local boxes."""
    try:
        if len(raw)>16*1024*1024: reject("LIMIT_EXCEEDED")
        words=OrderedDict()
        for row in csv.DictReader(io.StringIO(raw.decode("utf-8")),delimiter="\t",quoting=csv.QUOTE_NONE):
            if row["level"]!="5": continue
            text=row["text"]
            if not text.strip(): continue
            if BAD_CONTROL.search(text) or "\ufffd" in text: reject("OCR_INVALID_OUTPUT")
            x,y,bw,bh=(int(row[k]) for k in ("left","top","width","height"))
            if x<0 or y<0 or bw<=0 or bh<=0 or x+bw>w or y+bh>h: reject("OCR_INVALID_OUTPUT")
            conf=float(row["conf"])
            if not math.isfinite(conf) or not 0<=conf<=100: reject("OCR_INVALID_OUTPUT")
            key=tuple(int(row[k]) for k in ("block_num","par_num","line_num"))
            if any(k<1 for k in key): reject("OCR_INVALID_OUTPUT")
            words.setdefault(key,[]).append((text,x,y,bw,bh,conf))
        if not words: reject("OCR_EMPTY")
        lines=[]
        for group in words.values():
            l=min(x[1] for x in group); t=min(x[2] for x in group)
            r=max(x[1]+x[3] for x in group); b=max(x[2]+x[4] for x in group)
            text=" ".join(x[0] for x in group)+"\n"
            if len(text)>BLOCK_CHARS: reject("LIMIT_EXCEEDED")
            lines.append((text,[l,t,r,b],round(sum(x[5] for x in group)/len(group),4)))
        return lines
    except ReaderError: raise
    except (ValueError,TypeError,KeyError,UnicodeError,AttributeError): reject("OCR_INVALID_OUTPUT")


def recognize_image(image,engine,language=LANG,psm=6):
    if psm not in (6,7,11): reject("OCR_INVALID_OUTPUT")
    w,h=image.size; check_pixels(w,h)
    f=io.BytesIO();image.convert("RGB").save(f,format="PNG")
    try:
        p=subprocess.run([engine,"stdin","stdout","-l",language,"--psm",str(psm),"tsv"],
                         input=f.getvalue(),capture_output=True,timeout=TIMEOUT,check=True)
        return parse_tsv(p.stdout,w,h)
    except subprocess.TimeoutExpired: reject("OCR_TIMEOUT")
    except (OSError,subprocess.SubprocessError): reject("OCR_ENGINE_ERROR")


def raster_pages(path,format_name):
    try:
        from PIL import Image,ImageOps
    except ImportError: reject("OCR_DEPENDENCY_MISSING")
    if format_name!="pdf":
        check_image_header(path,format_name)
        try:
            with Image.open(path) as im:
                if im.format!={"png":"PNG","jpeg":"JPEG"}[format_name] or getattr(im,"n_frames",1)!=1:
                    reject("OCR_COMPLEX_IMAGE")
                check_pixels(*im.size)
                im.load()
                yield ImageOps.exif_transpose(im).convert("RGB")
        except ReaderError: raise
        except Exception: reject("OCR_INVALID_IMAGE")
        return
    # Only image-only PDF. Preserve preceding PDF text gate for digital text.
    try:
        import pypdfium2 as pdfium
        from pypdf import PdfReader
        from pypdf.generic import ContentStream
        with path.open("rb") as stream:
            doc=PdfReader(stream,strict=True)
            if doc.is_encrypted: reject("PDF_ENCRYPTED")
            root=doc.trailer["/Root"]
            if any(k in root for k in ("/OpenAction","/AA","/AcroForm","/Names","/Perms","/Collection")):
                reject("PDF_COMPLEX_CONTENT")
            count=len(doc.pages)
            if not 1<=count<=MAX_PAGES: reject("LIMIT_EXCEEDED")
            for p in doc.pages:
                if any(k in p for k in ("/Annots","/AA")): reject("PDF_COMPLEX_CONTENT")
                c=p.get_contents()
                if c is None: reject("PDF_OCR_REQUIRED")
                if len(c.get_data())>8*1024*1024: reject("LIMIT_EXCEEDED")
                ops=ContentStream(c,doc).operations
                # Restrict to single raster invocation per page; no forms or inline images.
                draws=[args for args,op in ops if op==b"Do"]
                if len(draws)!=1 or any(op==b"INLINE IMAGE" for _,op in ops) or p.extract_text().strip():
                    reject("PDF_OCR_REQUIRED")
                x=p["/Resources"]["/XObject"][draws[0][0]].get_object()
                if x.get("/Subtype")!="/Image": reject("PDF_COMPLEX_CONTENT")
                check_pixels(int(x["/Width"]),int(x["/Height"]))
        pdf=pdfium.PdfDocument(str(path))
        try:
            if len(pdf)!=count: reject("PDF_INVALID")
            total=0
            for i in range(count):
                page=pdf[i]
                try:
                    w,h=page.get_size()
                    if not math.isfinite(w) or not math.isfinite(h): reject("PDF_INVALID")
                    pw,ph=math.ceil(w*3),math.ceil(h*3);check_pixels(pw,ph)
                    total+=pw*ph
                    if total>MAX_TOTAL_PIXELS: reject("LIMIT_EXCEEDED")
                    bitmap=page.render(scale=3)
                    try: yield bitmap.to_pil().convert("RGB")
                    finally: bitmap.close()
                finally: page.close()
        finally: pdf.close()
    except ReaderError: raise
    except ImportError: reject("OCR_DEPENDENCY_MISSING")
    except Exception: reject("PDF_INVALID")


def extract_ocr(path,format_name,hint="auto",max_chars=MAX_CHARS,language=LANG,psm=6):
    if hint!="auto": reject("ENCODING_INVALID")
    engine=version=None
    blocks=[]; pages=[]; chars=0; lines=0
    for n,image in enumerate(raster_pages(path,format_name),1):
        try:
            w,h=image.size
            if engine is None: engine,version=get_engine(language)
            found=recognize_image(image,engine,language,psm)
        finally: image.close()
        text="".join(t for t,_,_ in found); chars+=len(text);lines+=len(found)
        if chars>max_chars: reject("LIMIT_EXCEEDED")
        for j,(t,box,conf) in enumerate(found,1):
            i=len(blocks)+1
            blocks.append({"block_id":f"B{i:06d}","ordinal":i,"kind":"text","method":METHOD,
              "method_version":"0.1.0","raw_text":t,"locator":{"unit_id":f"P{n:06d}","page":n,"ocr_line":j,
              "bbox_pixels":box,"image_width":w,"image_height":h,"confidence":conf}})
        pages.append({"page":n,"width":w,"height":h,"characters":len(text),"text_sha256":hashlib.sha256(text.encode()).hexdigest()})
    if not pages: reject("OCR_EMPTY")
    return {"format":format_name,"encoding":"OCR_TEXT","bom_hex":"","bytes":path.stat().st_size,
            "input_sha256":sha256_file(path),"characters":chars,"lines":lines,"page_count":len(pages),
            "pages":pages,"blocks":blocks,"ocr_engine":"tesseract","ocr_version":version,"ocr_languages":language,"ocr_psm":psm}


def verify_ocr(path,payload,repeated,expected_sha,max_chars):
    try:
        if (payload!=repeated or payload["encoding"]!="OCR_TEXT" or payload["bom_hex"]!="" or
            payload["format"] not in ("pdf","png","jpeg") or payload["ocr_languages"]!=LANG or payload.get("ocr_psm")!=6 or
            payload["ocr_engine"]!="tesseract" or payload["input_sha256"]!=expected_sha or
            sha256_file(path)!=expected_sha or payload["bytes"]!=path.stat().st_size):
            raise ValueError()
        count=payload["page_count"];blocks=payload["blocks"]; cursor=chars=lines=0;units=[]
        if type(count) is not int or not 1<=count<=MAX_PAGES or count!=len(payload["pages"]): raise ValueError()
        for n,p in enumerate(payload["pages"],1):
            start=cursor;w=p["width"];h=p["height"];check_pixels(w,h)
            while cursor<len(blocks) and blocks[cursor]["locator"]["page"]==n:
                b=blocks[cursor];loc=b["locator"];raw=b["raw_text"];x,y,r,d=loc["bbox_pixels"]
                if (b["ordinal"]!=cursor+1 or b["block_id"]!=f"B{cursor+1:06d}" or b["method"]!=METHOD or
                    loc["unit_id"]!=f"P{n:06d}" or loc["ocr_line"]!=cursor-start+1 or
                    loc["image_width"]!=w or loc["image_height"]!=h or not 0<=x<r<=w or not 0<=y<d<=h or
                    not 0<=loc["confidence"]<=100 or not raw.strip() or len(raw)>BLOCK_CHARS or
                    BAD_CONTROL.search(raw) or "\ufffd" in raw or not raw.endswith("\n") or line_count(raw)!=1):
                    raise ValueError()
                cursor+=1
            text="".join(b["raw_text"] for b in blocks[start:cursor])
            if not text.strip() or p["page"]!=n or p["characters"]!=len(text) or p["text_sha256"]!=hashlib.sha256(text.encode()).hexdigest():
                raise ValueError()
            chars+=len(text);lines+=cursor-start;units.append({"unit_id":f"P{n:06d}","page":n,"required":True,"state":"OCR_CANDIDATE"})
        if cursor!=len(blocks) or chars!=payload["characters"] or chars>max_chars or lines!=payload["lines"]: raise ValueError()
    except (KeyError,TypeError,ValueError,UnicodeError,OSError,AttributeError,ReaderError):
        reject("PROVENANCE_OR_COVERAGE_INVALID")
    return {"expected_units":count,"processed_units":count,"missing_units":[],"units":units,
            "page_coverage":1.0,"byte_coverage":None,"roundtrip_sha256_match":None,
            "repeat_extraction_match":True,"locators_valid":True,"lines":lines,"characters":chars,
            "scope":"OCR_CANDIDATE_ONLY","semantic_quality":"NOT_ASSESSED","recognition_accuracy":"NOT_ASSESSED"}
