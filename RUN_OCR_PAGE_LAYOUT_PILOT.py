"""DR-09.13A: actual two-page synthetic scan PDF -> raster -> lines -> Small.
Tesseract TSV for geometry, PP-OCRv6 Small for text, no production changes.
Same known line content; PDF layout is new diagnostic, NOT holdout.
"""
import argparse
import csv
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
from RUN_OCR_LINE_PILOT import CASES, FONTS, tensor, dictionary, decode, distance
from RUN_OCR_CROSS_ENGINE import PARENT_SHA, resolve_tesseract, run

# Runs only in existing Reader environment, not OCR lab. No package install.
PDF_WORKER = """
import sys
from pathlib import Path
from PIL import Image
from reportlab.pdfgen import canvas
from reportlab.lib.utils import ImageReader
import pypdfium2 as pdfium
from pypdf import PdfReader
root=Path(sys.argv[1])
sources=sorted(root.glob('source-*.png'))
c=canvas.Canvas(str(root/'scan.pdf'))
for src in sources:
    with Image.open(src) as im:
        w,h=im.size
        c.setPageSize((w,h))
        c.drawImage(ImageReader(im),0,0,width=w,height=h)
        c.showPage()
c.save()
r=PdfReader(root/'scan.pdf',strict=True)
assert len(r.pages)==len(sources) and all(not (p.extract_text() or '').strip() for p in r.pages)
doc=pdfium.PdfDocument(str(root/'scan.pdf'))
try:
    for i in range(len(doc)):
        page=doc[i]
        try:
            b=page.render(scale=1)
            try:b.to_pil().convert('RGB').save(root/f'render-{i+1:02}.png')
            finally:b.close()
        finally:page.close()
finally:doc.close()
"""


def boxes(tsv, width, height):
    groups = {}
    for row in csv.DictReader(io.StringIO(tsv), delimiter="\t"):
        if row.get("level") != "5" or not (row.get("text") or "").strip():
            continue
        x,y,w,h = (int(row[k]) for k in ("left","top","width","height"))
        if min(x,y)<0 or min(w,h)<=0 or x+w>width or y+h>height:
            raise ValueError("Invalid TSV geometry")
        key = tuple(int(row[k]) for k in ("page_num","block_num","par_num","line_num"))
        groups.setdefault(key, []).append((x,y,x+w,y+h,row["text"]))
    result=[]
    for group in groups.values():
        x=min(a[0] for a in group);y=min(a[1] for a in group)
        X=max(a[2] for a in group);Y=max(a[3] for a in group)
        result.append({"bbox":[max(0,x-8),max(0,y-8),min(width,X+8),min(height,Y+8)],
                       "tesseract_words":" ".join(a[4] for a in group)})
    return sorted(result,key=lambda r:(r["bbox"][1],r["bbox"][0]))


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--model-run",required=True)
    p.add_argument("--line-run",required=True)
    p.add_argument("--reader-python",required=True)
    p.add_argument("--tesseract")
    p.add_argument("--tessdata-dir")
    args=p.parse_args()
    if os.name!="nt" or Path(sys.prefix).resolve()!=(LAB/".venv").resolve():
        print("BLOCKED: use Windows OCR lab venv");return 1
    model_root,line_root=(Path(s).resolve() for s in (args.model_run,args.line_run))
    if any(x.parent!=(LAB/"evidence").resolve() for x in (model_root,line_root)):
        print("BLOCKED: use lab evidence subfolders");return 1
    root=LAB/"evidence"/(datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")+"-"+uuid4().hex[:8])
    root.mkdir(parents=True,exist_ok=False)
    report={"stage":"DR-09.13A","scope":"SYNTHETIC_SCAN_PDF_KNOWN_LINES_NOT_HOLDOUT",
            "status":"BLOCKED","pages":[],"production_kb":"BLOCKED","qualification":"NOT_PERFORMED",
            "script_sha256":sha256(Path(__file__))}
    try:
        from PIL import Image
        import numpy as np
        import onnxruntime as ort
        exe,data=resolve_tesseract(args,report)
        pins={str(f):sha256(f) for f in (exe,data/"rus.traineddata",data/"eng.traineddata")}
        report["tesseract_pins"]=pins
        report["tesseract_version"]=run([exe,"--version"]).stdout.decode("utf-8",errors="replace")
        archive=line_root/"REPORT_BUNDLE.zip"
        if sha256(archive)!=PARENT_SHA:raise ValueError("Parent ZIP hash mismatch")
        with zipfile.ZipFile(archive) as z:
            if z.testzip() is not None:raise ValueError("Parent CRC error")
            parent=json.loads(z.read("REPORT.json"))
            fixtures={x["id"]:x for x in parent["cases"]}
            for i,font in enumerate(FONTS,1):
                images=[]
                for name,reference in CASES:
                    case=f"{name}-{Path(font).stem}"
                    raw=z.read(f"inputs/{case}.png")
                    if hashlib.sha256(raw).hexdigest()!=fixtures[case]["png_sha256"] or reference!=fixtures[case]["reference"]:
                        raise ValueError("Fixture mismatch")
                    with Image.open(io.BytesIO(raw)) as im:img=im.convert("RGB")
                    images.append((case,reference,img))
                w=max(img.width for _,_,img in images)+48
                h=sum(img.height+24 for _,_,img in images)+24
                page=Image.new("RGB",(w,h),"white"); y=24;targets=[]
                for case,reference,img in images:
                    page.paste(img,(24,y))
                    targets.append({"id":case,"reference":reference,"band":[y,y+img.height]})
                    y+=img.height+24
                src=root/f"source-{i:02}.png";page.save(src)
                report["pages"].append({"page":i,"source_sha256":sha256(src),"targets":targets})
        worker=Path(args.reader_python).resolve()
        report["reader_python"]=str(worker)
        if not worker.is_file():raise ValueError("Existing reader Python not found")
        subprocess.run([str(worker),"-c",PDF_WORKER,str(root)],capture_output=True,check=True,timeout=60)
        report["pdf_sha256"]=sha256(root/"scan.pdf")
        _,revision,digest=PINS["small"]
        model=(model_root/"small"/"inference.onnx").read_bytes()
        if hashlib.sha256(model).hexdigest()!=digest:raise ValueError("Pinned weights mismatch")
        opts=ort.SessionOptions();opts.intra_op_num_threads=2;opts.inter_op_num_threads=1
        sess=ort.InferenceSession(model,sess_options=opts,providers=["CPUExecutionProvider"]);del model
        if sess.get_providers()!=["CPUExecutionProvider"]:raise ValueError("Unexpected provider")
        raw_dict=sess.get_modelmeta().custom_metadata_map["character"]
        if hashlib.sha256(raw_dict.encode("utf-8")).hexdigest()!=parent["models"]["small"]["dictionary_raw_sha256"]:
            raise ValueError("Dictionary mismatch")
        chars=dictionary(raw_dict,852)
        report["small_model_sha256"]=digest
        for page in report["pages"]:
            i=page["page"];path=root/f"render-{i:02}.png"
            with Image.open(path) as im:img=im.convert("RGB")
            with Image.open(root/f"source-{i:02}.png") as src:
                if src.size!=img.size:raise ValueError("Rendered size differs")
            page["render_sha256"]=sha256(path)
            begin=time.perf_counter()
            tsv=run([exe,path,"stdout","--tessdata-dir",data,"-l","rus+eng","--oem","1","--psm","6","tsv"]).stdout.decode("utf-8",errors="strict")
            page["layout_seconds"]=round(time.perf_counter()-begin,6)
            (root/f"layout-{i:02}.tsv").write_text(tsv,encoding="utf-8")
            found=boxes(tsv,img.width,img.height)
            page["lines"]=found
            for j,line in enumerate(found,1):
                crop=img.crop(tuple(line["bbox"]));crop.save(root/f"crop-{i:02}-{j:02}.png")
                begin=time.perf_counter()
                out=sess.run(None,{sess.get_inputs()[0].name:tensor(crop)})[0]
                if out.ndim!=3 or out.shape[0]!=1 or out.shape[-1]!=len(chars) or not np.isfinite(out).all():
                    raise ValueError("Unexpected inference output")
                line["small"]=decode(out[0].argmax(axis=-1),chars)
                line["inference_seconds"]=round(time.perf_counter()-begin,6)
                # Evaluation only; matching never influences crop or OCR.
                center=(line["bbox"][1]+line["bbox"][3])/2
                matches=[t for t in page["targets"] if t["band"][0]<=center<t["band"][1]]
                line["target_id"]=matches[0]["id"] if len(matches)==1 else None
            expected={x["id"]:x for x in page["targets"]}
            assigned=[l["target_id"] for l in found if l["target_id"] is not None]
            page["layout_exact"]=assigned==list(expected) and len(found)==len(expected)
            page["evaluated"]=[]
            for key,t in expected.items():
                matches=[l for l in found if l["target_id"]==key]
                item={"id":key,"reference":t["reference"],"matches":len(matches)}
                for field in ("small","tesseract_words"):
                    actual=matches[0][field] if len(matches)==1 else ""
                    item[field]={"actual":actual,"exact":len(matches)==1 and actual==t["reference"],
                                 "cer":distance(t["reference"],actual)/len(t["reference"])}
                page["evaluated"].append(item)
        if any(sha256(Path(f))!=v for f,v in pins.items()):raise ValueError("Tesseract artifacts changed")
        report["summary"]={"pages_layout_order_count_pass":sum(p["layout_exact"] for p in report["pages"]),
                           "pages":len(report["pages"]),"expected_lines":16,
                           "small_exact":sum(e["small"]["exact"] for p in report["pages"] for e in p["evaluated"]),
                           "tesseract_exact":sum(e["tesseract_words"]["exact"] for p in report["pages"] for e in p["evaluated"])}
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
