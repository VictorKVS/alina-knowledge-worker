"""DR-09.13B: bounded mixed-region PDF laboratory pilot.
Native text + one image strictly below it; overlap negative case. No production edits.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from uuid import uuid4
import zipfile

from SETUP_OCR_MODELS import LAB, PINS, sha256
from RUN_OCR_LINE_PILOT import tensor, dictionary, decode, distance
from RUN_OCR_CROSS_ENGINE import resolve_tesseract, run
from RUN_OCR_PAGE_LAYOUT_PILOT import boxes

PARENT_SHA="177dc97fef8c610d4d13bd662e9085bb11ecb23de1fd74573b6e44c7d7298503"
HEADERS=["Код AB-107; серия АБ-109; C-27; С-28",
         "Формула: 48 ÷ 6 = 8; −5 + 2 = −3"]

PDF_WORKER="""
import sys,json,math
from pathlib import Path
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from pypdf import PdfReader
import pypdfium2 as pdfium
root=Path(sys.argv[1]);font=sys.argv[2];headers=json.loads(sys.argv[3])
pdfmetrics.registerFont(TTFont('FixtureFont',font))
with Image.open(root/'scan-source.png') as im:
    w,h=im.size
    for name in ('mixed','overlap'):
        c=canvas.Canvas(str(root/(name+'.pdf')),pagesize=(w+32,h+96))
        c.drawImage(ImageReader(im),16,16,width=w,height=h)
        c.setFont('FixtureFont',16)
        for i,line in enumerate(headers):
            c.drawString(16,h+62-i*24,line)
        if name=='overlap':c.drawString(24,16+h/2,'OVERLAP')
        c.showPage();c.save()
routes={}
for name in ('mixed','overlap'):
    path=root/(name+'.pdf'); r=PdfReader(path,strict=True);doc=pdfium.PdfDocument(str(path))
    try:
        if len(r.pages)!=1 or len(doc)!=1:raise ValueError('page count')
        page=doc[0]
        try:
            w,h=page.get_size()
            objs=[{'type':o.type,'bbox':list(o.get_bounds())} for o in page.get_objects(max_depth=1)]
            images=[o['bbox'] for o in objs if o['type']==pdfium.raw.FPDF_PAGEOBJ_IMAGE]
            texts=[o['bbox'] for o in objs if o['type']==pdfium.raw.FPDF_PAGEOBJ_TEXT]
            entry={'objects':objs,'page_size':[w,h],'status':'BLOCKED'}
            routes[name]=entry
            if len(images)!=1 or not texts or len(objs)!=len(images)+len(texts):
                entry['reason']='UNSUPPORTED_OBJECTS';continue
            if any(not all(math.isfinite(v) for v in b) or b[0]<0 or b[1]<0 or b[2]>w or b[3]>h or b[0]>=b[2] or b[1]>=b[3] for b in images+texts):
                entry['reason']='INVALID_BOUNDS';continue
            image=images[0]
            if any(b[1]<image[3] for b in texts):
                entry['reason']='TEXT_NOT_STRICTLY_ABOVE_IMAGE';continue
            native=r.pages[0].extract_text() or ''
            if not native.strip():entry['reason']='MISSING_NATIVE_TEXT';continue
            bitmap=page.render(scale=1)
            try:
                render=bitmap.to_pil().convert('RGB').copy()
            finally:bitmap.close()
            render.save(root/(name+'-render.png'))
            l,b,rr,t=image
            box=(math.floor(l),math.floor(h-t),math.ceil(rr),math.ceil(h-b))
            if not (0<=box[0]<box[2]<=render.width and 0<=box[1]<box[3]<=render.height):
                entry['reason']='INVALID_CROP';continue
            render.crop(box).save(root/(name+'-crop.png'))
            entry.update(status='MIXED_REGION_CANDIDATE',native_raw=native,crop_box=list(box))
        finally:page.close()
    finally:doc.close()
(root/'ROUTES.json').write_text(json.dumps(routes,ensure_ascii=False,indent=2),encoding='utf-8')
"""


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model-run",required=True)
    p.add_argument("--page-run",required=True)
    p.add_argument("--reader-python",required=True)
    p.add_argument("--tesseract")
    p.add_argument("--tessdata-dir")
    args=p.parse_args()
    if os.name!="nt" or Path(sys.prefix).resolve()!=(LAB/".venv").resolve():
        print("BLOCKED: use Windows OCR lab venv");return 1
    model_root,page_root=(Path(s).resolve() for s in (args.model_run,args.page_run))
    if any(x.parent!=(LAB/"evidence").resolve() for x in (model_root,page_root)):
        print("BLOCKED: use lab evidence subfolders");return 1
    root=LAB/"evidence"/(datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")+"-"+uuid4().hex[:8])
    root.mkdir(parents=True,exist_ok=False)
    report={"stage":"DR-09.13B","scope":"SYNTHETIC_MIXED_REGION_NOT_HOLDOUT",
            "status":"BLOCKED","production_kb":"BLOCKED","qualification":"NOT_PERFORMED",
            "script_sha256":sha256(Path(__file__))}
    try:
        from PIL import Image,ImageChops
        import numpy as np
        import onnxruntime as ort
        exe,data=resolve_tesseract(args,report)
        pins={str(f):sha256(f) for f in (exe,data/"rus.traineddata",data/"eng.traineddata")}
        report["tesseract_pins"]=pins
        archive=page_root/"REPORT_BUNDLE.zip"
        if sha256(archive)!=PARENT_SHA:raise ValueError("Parent ZIP hash mismatch")
        with zipfile.ZipFile(archive) as z:
            if z.testzip() is not None:raise ValueError("Parent CRC error")
            parent=json.loads(z.read("REPORT.json"))
            source=z.read("source-01.png");targets=parent["pages"][0]["targets"]
            if hashlib.sha256(source).hexdigest()!=parent["pages"][0]["source_sha256"]:
                raise ValueError("Parent source SHA mismatch")
            (root/"scan-source.png").write_bytes(source)
        reader=Path(args.reader_python).resolve()
        font=Path(os.environ["WINDIR"])/"Fonts"/"arial.ttf"
        if not reader.is_file() or not font.is_file():raise ValueError("Reader Python or Arial not found")
        report["font_sha256"]=sha256(font)
        subprocess.run([str(reader),"-c",PDF_WORKER,str(root),str(font),json.dumps(HEADERS,ensure_ascii=False)],
                       capture_output=True,check=True,timeout=60)
        routes=json.loads((root/"ROUTES.json").read_text(encoding="utf-8"))
        report["routes"]=routes
        report["negative_overlap_blocked"]=routes["overlap"]["status"]=="BLOCKED" and not (root/"overlap-crop.png").exists()
        if not report["negative_overlap_blocked"] or routes["mixed"]["status"]!="MIXED_REGION_CANDIDATE":
            raise ValueError("Route gate failed; OCR not run")
        native=routes["mixed"]["native_raw"].splitlines()
        report["native_exact"]=native==HEADERS
        report["native_reference"]=HEADERS
        with Image.open(root/"mixed-crop.png") as im:img=im.convert("RGB")
        with Image.open(root/"scan-source.png") as im:src=im.convert("RGB")
        report["crop_pixel_exact"]=img.size==src.size and ImageChops.difference(img,src).getbbox() is None
        if not report["crop_pixel_exact"]:raise ValueError("Raster crop not identical to source; OCR blocked")
        _,rev,digest=PINS["small"]
        model=(model_root/"small"/"inference.onnx").read_bytes()
        if hashlib.sha256(model).hexdigest()!=digest:raise ValueError("Pinned weights mismatch")
        opts=ort.SessionOptions();opts.intra_op_num_threads=2;opts.inter_op_num_threads=1
        sess=ort.InferenceSession(model,sess_options=opts,providers=["CPUExecutionProvider"]);del model
        if sess.get_providers()!=["CPUExecutionProvider"]:raise ValueError("Unexpected provider")
        raw_dict=sess.get_modelmeta().custom_metadata_map["character"]
        if hashlib.sha256(raw_dict.encode("utf-8")).hexdigest()!="2de016b31edd687acfc1bf72170f4feff9f0c4893edac87cef30b2c5a82443ec":
            raise ValueError("Dictionary mismatch")
        chars=dictionary(raw_dict,852)
        tsv=run([exe,root/"mixed-crop.png","stdout","--tessdata-dir",data,"-l","rus+eng","--oem","1","--psm","6","tsv"]).stdout.decode("utf-8",errors="strict")
        (root/"layout.tsv").write_text(tsv,encoding="utf-8")
        found=boxes(tsv,img.width,img.height)
        report["lines"]=found
        origin=routes["mixed"]["crop_box"]
        for j,line in enumerate(found,1):
            box=line["bbox"];crop=img.crop(tuple(box));crop.save(root/f"line-{j:02}.png")
            out=sess.run(None,{sess.get_inputs()[0].name:tensor(crop)})[0]
            if out.ndim!=3 or out.shape[0]!=1 or out.shape[-1]!=len(chars) or not np.isfinite(out).all():
                raise ValueError("Unexpected output")
            line["small"]=decode(out[0].argmax(axis=-1),chars)
            line["page_bbox"]=[box[0]+origin[0],box[1]+origin[1],box[2]+origin[0],box[3]+origin[1]]
            center=(box[1]+box[3])/2
            matches=[t for t in targets if t["band"][0]<=center<t["band"][1]]
            line["target_id"]=matches[0]["id"] if len(matches)==1 else None
        report["layout_order_count_exact"]=[l["target_id"] for l in found]==[t["id"] for t in targets]
        report["evaluated"]=[]
        for t in targets:
            matches=[l for l in found if l["target_id"]==t["id"]]
            actual=matches[0]["small"] if len(matches)==1 else ""
            report["evaluated"].append({"id":t["id"],"reference":t["reference"],"actual":actual,
                "exact":len(matches)==1 and actual==t["reference"],"cer":distance(t["reference"],actual)/len(t["reference"])})
        if any(sha256(Path(f))!=v for f,v in pins.items()):raise ValueError("Tesseract pins changed")
        report["summary"]={"native_exact":report["native_exact"],"negative_overlap_blocked":report["negative_overlap_blocked"],
            "crop_pixel_exact":report["crop_pixel_exact"],"layout_exact":report["layout_order_count_exact"],
            "ocr_exact":sum(e["exact"] for e in report["evaluated"]),"ocr_expected":len(targets)}
        report["status"]="COMPLETE_REVIEW_REQUIRED"
    except Exception as exc:
        report["error"]=f"{type(exc).__name__}: {exc}"
        if isinstance(exc,subprocess.CalledProcessError):
            report["child_stderr"]=(exc.stderr or b"").decode("utf-8",errors="replace")[-2000:]
    finally:
        path=root/"REPORT.json";path.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
        files=sorted(f for f in root.rglob("*") if f.is_file())
        sums=root/"SHA256SUMS.txt";sums.write_text("\n".join(f"{sha256(f)}  {f.relative_to(root).as_posix()}" for f in files)+"\n",encoding="utf-8")
        with zipfile.ZipFile(root/"REPORT_BUNDLE.zip","w",zipfile.ZIP_DEFLATED) as z:
            for f in files+[sums]:z.write(f,f.relative_to(root).as_posix())
        print(json.dumps({"status":report["status"],"summary":report.get("summary"),"error":report.get("error")},ensure_ascii=True,indent=2));print("Evidence:",root)
        try:os.startfile(str(root))
        except OSError:pass
    return 0 if report["status"]=="COMPLETE_REVIEW_REQUIRED" else 1


if __name__=="__main__":
    raise SystemExit(main())
