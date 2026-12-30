"""DR-09.15A: synthetic ruled PDF table geometry/cell OCR and glyph collision.
Lab only. No external documents, network, new packages or production writes.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import statistics
import subprocess
import time
from uuid import uuid4
import zipfile

from PIL import Image, ImageChops, ImageOps
from pypdf import PdfReader
import pypdfium2 as pdfium
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import ImageReader

LAB = Path(r"F:\ALINA-OCR-LAB")
SCALE = 2
PAGE = (600, 320)
XS = (30, 165, 295, 430, 570)
YS = (45, 98, 151, 204, 257)
ROWS = [
    ["Код", "Количество", "Цена, руб.", "Примечание"],
    ["AB-007", "00012", "001 234,50", "Проверено"],
    ["С-018", "005", "12,05", "48 ÷ 6 = 8"],
    ["I1-l1", "001", "0,50", "−5 + 2 = −3"],
]
PINS = {
    "exe": "babb405f4366b480d02cd8ff2bac8d497170f6c1711ce6f3d5d8bf0fb7fa6ed9",
    "rus": "e16e5e036cce1d9ec2b00063cf8b54472625b9e14d893a169e2b0dedeb4df225",
    "eng": "7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2",
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def distance(a, b):
    row = list(range(len(b)+1))
    for i, x in enumerate(a, 1):
        nxt = [i]
        for j, y in enumerate(b, 1):
            nxt.append(min(nxt[-1]+1,row[j]+1,row[j-1]+(x!=y)))
        row=nxt
    return row[-1]


def draw_table(path, rows, broken=False):
    c = canvas.Canvas(str(path), pagesize=PAGE)
    c.setLineWidth(1)
    for y in YS:
        c.line(XS[0], PAGE[1]-y, XS[-1], PAGE[1]-y)
    for i,x in enumerate(XS):
        if broken and i==2:
            c.line(x,PAGE[1]-YS[0],x,PAGE[1]-125)
            c.line(x,PAGE[1]-145,x,PAGE[1]-YS[-1])
        else:
            c.line(x,PAGE[1]-YS[0],x,PAGE[1]-YS[-1])
    c.setFont("Fixture", 14)
    for r,row in enumerate(rows):
        for col,s in enumerate(row):
            c.drawString(XS[col]+10, PAGE[1]-YS[r]-32, s)
    c.showPage()
    c.save()


def render(path):
    doc=pdfium.PdfDocument(str(path))
    try:
        if len(doc)!=1: raise ValueError("Expected one page")
        page=doc[0]
        try:
            bmp=page.render(scale=SCALE)
            try: return bmp.to_pil().convert("RGB").copy()
            finally: bmp.close()
        finally: page.close()
    finally: doc.close()


def image_pdf(path, img):
    c=canvas.Canvas(str(path),pagesize=PAGE)
    c.drawImage(ImageReader(img),0,0,width=PAGE[0],height=PAGE[1])
    c.showPage()
    c.save()


def same(a,b):
    return a.size==b.size and ImageChops.difference(a,b).getbbox() is None


def bands(indices):
    result=[]
    for i in indices:
        if result and result[-1][1]==i: result[-1][1]=i+1
        else: result.append([i,i+1])
    return result


def detect(img):
    # No fixture rows, columns or expected positions in this detector.
    dark=img.convert("L").point(lambda x: 255 if x<96 else 0)
    w,h=dark.size
    horizontal=bands(y for y in range(h) if dark.crop((0,y,w,y+1)).histogram()[255] >= .6*w)
    vertical=bands(x for x in range(w) if dark.crop((x,0,x+1,h)).histogram()[255] >= .55*h)
    out={"horizontal_bands":horizontal,"vertical_bands":vertical,"status":"BLOCKED"}
    if not (2<=len(horizontal)<=12 and 2<=len(vertical)<=12):
        out["reason"]="UNSUPPORTED_GRID";return out
    if any(b-a>8 for a,b in horizontal+vertical):
        out["reason"]="THICK_OR_AMBIGUOUS_GRID";return out
    x0,x1=vertical[0][0],vertical[-1][1]
    y0,y1=horizontal[0][0],horizontal[-1][1]
    for axis,grid in (("x",vertical),("y",horizontal)):
        for a,b in grid:
            # At least one continuous dark center line in each band.
            best=max(dark.crop((i,y0,i+1,y1) if axis=="x" else (x0,i,x1,i+1)).histogram()[255] for i in range(a,b))
            span=(y1-y0) if axis=="x" else (x1-x0)
            if best/span < .98:
                out["reason"]="INTERRUPTED_GRID";return out
    cells=[]
    for r,(top,bottom) in enumerate(zip(horizontal,horizontal[1:])):
        for col,(left,right) in enumerate(zip(vertical,vertical[1:])):
            box=[left[1]+2,top[1]+2,right[0]-2,bottom[0]-2]
            if box[2]-box[0]<20 or box[3]-box[1]<20:
                out["reason"]="CELL_TOO_SMALL";return out
            cells.append({"row":r,"column":col,"bbox":box})
    out.update(status="GRID_CANDIDATE",rows=len(horizontal)-1,columns=len(vertical)-1,cells=cells)
    return out


def ink_crop(img):
    gray=img.convert("L")
    bounds=gray.point(lambda x: 255 if x<180 else 0).getbbox()
    if bounds is None:
        raise ValueError("Empty cell unsupported in this pilot")
    return ImageOps.expand(img.crop(bounds),border=12,fill="white")


def ocr(exe, data, path):
    start=time.perf_counter()
    p=subprocess.run([str(exe),str(path),"stdout","--tessdata-dir",str(data),"-l","rus+eng","--oem","1","--psm","7"],capture_output=True,check=True,timeout=30)
    raw=p.stdout.decode("utf-8",errors="strict")
    actual=raw[:-2] if raw.endswith("\r\n") else raw[:-1] if raw.endswith("\n") else raw
    return raw,actual,round(time.perf_counter()-start,6)


def run_geometry(root,font):
    pdfmetrics.registerFont(TTFont("Fixture",str(font)))
    twin=[row.copy() for row in ROWS]
    twin[1][0]="АВ-007"
    result={}
    for name,rows,broken in [("table",ROWS,False),("twin",twin,False),("broken",ROWS,True)]:
        native=root/f"{name}-native.pdf";scan=root/f"{name}-scan.pdf"
        draw_table(native,rows,broken)
        img=render(native);img.save(root/f"{name}-source.png")
        image_pdf(scan,img);raster=render(scan);raster.save(root/f"{name}-render.png")
        native_text=PdfReader(native,strict=True).pages[0].extract_text() or ""
        scan_text=PdfReader(scan,strict=True).pages[0].extract_text() or ""
        route=detect(raster)
        result[name]={"native_raw":native_text,"native_exact":native_text.splitlines()==[s for row in rows for s in row],
                      "scan_has_no_text":not scan_text.strip(),"pixel_exact":same(img,raster),"route":route}
        if not result[name]["pixel_exact"] or not result[name]["scan_has_no_text"]:
            raise ValueError("Invalid generated scan")
    a,b=result["table"]["route"],result["twin"]["route"]
    if a["status"]!="GRID_CANDIDATE" or b["status"]!="GRID_CANDIDATE" or result["broken"]["route"]["status"]!="BLOCKED":
        raise ValueError("Geometry gate failed")
    # Independent evaluator checks fixture geometry, not passed to detector.
    for q in (a,b):
        q["geometry_exact"]=(q["rows"]==len(ROWS) and q["columns"]==len(ROWS[0]) and
            all(abs((band[0]+band[1]-1)/2-v*SCALE)<=2 for band,v in zip(q["horizontal_bands"],YS)) and
            all(abs((band[0]+band[1]-1)/2-v*SCALE)<=2 for band,v in zip(q["vertical_bands"],XS)))
    if not a["geometry_exact"] or not b["geometry_exact"]:
        raise ValueError("Grid evaluation failed")
    with Image.open(root/"table-render.png") as im:
        original=im.convert("RGB")
    with Image.open(root/"twin-render.png") as im:
        alternative=im.convert("RGB")
    box=a["cells"][4]["bbox"]
    twin_box=b["cells"][4]["bbox"]
    left=original.crop(box);right=alternative.crop(twin_box)
    left.save(root/"collision-A.png");right.save(root/"collision-B.png")
    result["collision"]={"reference_a":ROWS[1][0],"reference_b":twin[1][0],"bbox_a":box,"bbox_b":twin_box,
                         "different_unicode":ROWS[1][0]!=twin[1][0],"same_cell_pixels":same(left,right),
                         "same_page_pixels":same(original,alternative)}
    return result


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--font",default=str(Path(os.getenv("WINDIR",r"C:\Windows"))/"Fonts"/"arial.ttf"))
    parser.add_argument("--tesseract")
    parser.add_argument("--tessdata-dir")
    parser.add_argument("--geometry-only",action="store_true")
    args=parser.parse_args()
    root=LAB/"evidence"/(datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")+"-"+uuid4().hex[:8])
    root.mkdir(parents=True,exist_ok=False)
    report={"stage":"DR-09.15A","scope":"SYNTHETIC_RULED_TABLE_NOT_HOLDOUT","status":"BLOCKED","production_kb":"BLOCKED",
            "qualification":"NOT_PERFORMED","script_sha256":sha(Path(__file__)),"reference_rows":ROWS,"cells":[]}
    try:
        font=Path(args.font)
        report["font_sha256"]=sha(font)
        report["geometry"]=run_geometry(root,font)
        if args.geometry_only:
            report["status"]="GEOMETRY_ONLY"
        else:
            if not args.tesseract or not args.tessdata_dir: raise ValueError("Explicit Tesseract paths required")
            exe=Path(args.tesseract).resolve();data=Path(args.tessdata_dir).resolve()
            paths={"exe":exe,"rus":data/"rus.traineddata","eng":data/"eng.traineddata"}
            report["tesseract_pins"]={k:sha(v) for k,v in paths.items()}
            if report["tesseract_pins"]!=PINS:raise ValueError("Tesseract pins mismatch")
            with Image.open(root/"table-render.png") as im: page=im.convert("RGB")
            for c in report["geometry"]["table"]["route"]["cells"]:
                r,col=c["row"],c["column"]
                crop=page.crop(c["bbox"])
                crop.save(root/f"cell-{r}-{col}.png")
                inp=root/f"ocr-{r}-{col}.png";ink_crop(crop).save(inp)
                raw,actual,elapsed=ocr(exe,data,inp)
                ref=ROWS[r][col]
                report["cells"].append({**c,"reference":ref,"raw":raw,"actual":actual,"exact":ref==actual,
                    "cer":distance(ref,actual)/len(ref),"elapsed_s":elapsed,"input_sha256":sha(inp)})
                print(r,col,"PASS" if ref==actual else "FAIL",flush=True)
            if any(sha(p)!=PINS[k] for k,p in paths.items()):raise ValueError("Tesseract pins changed")
            report["status"]="COMPLETE_REVIEW_REQUIRED"
    except Exception as exc:
        report["error"]=f"{type(exc).__name__}: {exc}"
    finally:
        rows=report["cells"]
        report["summary"]={"expected_cells":16,"measured":len(rows),"exact":sum(r["exact"] for r in rows),
            "macro_cer":statistics.mean(r["cer"] for r in rows) if rows else None}
        (root/"REPORT.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
        files=sorted(f for f in root.iterdir() if f.is_file())
        sums=root/"SHA256SUMS.txt"
        sums.write_text("".join(f"{sha(f)}  {f.name}\n" for f in files),encoding="utf-8")
        with zipfile.ZipFile(root/"REPORT_BUNDLE.zip","w",zipfile.ZIP_DEFLATED) as z:
            for f in files+[sums]:z.write(f,f.name)
        print(json.dumps({"status":report["status"],"summary":report["summary"],"error":report.get("error")},ensure_ascii=True,indent=2))
        print("Evidence:",root)
        if os.name=="nt":
            try:os.startfile(str(root))
            except OSError:pass
    return 0 if report["status"] in ("COMPLETE_REVIEW_REQUIRED","GEOMETRY_ONLY") else 1


if __name__=="__main__":
    raise SystemExit(main())
