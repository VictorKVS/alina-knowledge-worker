"""DR-09.02: compare model family and preprocessing, synthetic direct adapter."""
from __future__ import annotations
import argparse
import base64
from contextlib import contextmanager
import hashlib
import os
from pathlib import Path
import tempfile
import time
import uuid
from datetime import datetime, timezone
import json
import platform
import re
from PIL import Image, ImageOps

from src.alina_reader.core import ReaderError, sha256_file
from src.alina_reader.ocr import get_engine, raster_pages, recognize_image, check_pixels
from src.alina_reader.preflight import inventory
from evals.reader.format_probe import FIXTURE, generate, digest, font_path
from evals.reader.ocr_ab_probe import CHALLENGE, FORMATS, compare_candidate, summarize
from evals.reader.run_report import ROOT, bundle, git_state

PROFILES={"A":("FAST","ORIGINAL"),"B":("FAST","UPSCALE2_CONTRAST"),
          "C":("BEST","ORIGINAL"),"D":("BEST","UPSCALE2_CONTRAST")}
DIRS={"FAST":ROOT/"data"/"ocr-tessdata","BEST":ROOT/"data"/"ocr-tessdata-best"}

@contextmanager
def model_environment(directory):
    old=os.environ.get("TESSDATA_PREFIX")
    os.environ["TESSDATA_PREFIX"]=str(directory)
    try: yield
    finally:
        if old is None: os.environ.pop("TESSDATA_PREFIX",None)
        else: os.environ["TESSDATA_PREFIX"]=old

def model_hashes(directory):
    names=("rus.traineddata","eng.traineddata","configs/tsv")
    if not all((directory/n).is_file() for n in names):
        return None
    if any((directory/n).stat().st_size>100_000_000 or (directory/n).stat().st_size==0 for n in names):
        return None
    return {n:sha256_file(directory/n) for n in names}

def prepare(image, method):
    if method=="ORIGINAL":
        return image.copy()
    if method!="UPSCALE2_CONTRAST":
        raise ValueError("invalid preprocessing")
    w,h=image.size
    check_pixels(w*2,h*2)
    with image.convert("L") as gray:
        with ImageOps.autocontrast(gray) as contrast:
            return contrast.resize((w*2,h*2),Image.Resampling.LANCZOS)

def run_matrix():
    gold=json.loads(FIXTURE.read_text(encoding="utf-8"))
    fixtures={"GOLD-001":gold["text"],"SYMBOL-001":CHALLENGE}
    models={}; rows=[]; visual=None
    for model,directory in DIRS.items():
        try:
            hashes=model_hashes(directory)
            if hashes is None:
                models[model]={"status":"BLOCKED","reason":"model_files_missing_or_invalid"};continue
            with model_environment(directory):
                _,version=get_engine("rus+eng")
            models[model]={"status":"AVAILABLE","hashes":hashes,"version":version}
        except (ReaderError,OSError) as exc:
            models[model]={"status":"BLOCKED","reason":exc.code if isinstance(exc,ReaderError) else "model_read_error"}
    with tempfile.TemporaryDirectory(prefix="alina-ocr-model-") as d:
        for doc,expected in fixtures.items():
            for case,(fmt,ext) in FORMATS.items():
                source=Path(d)/(doc+"-"+case+ext)
                generation_error=None
                try:
                    raw=generate(case,expected)
                    source.write_bytes(raw)
                    input_sha=digest(raw)
                    if doc=="SYMBOL-001" and case=="PNG" and len(raw)<=250_000:
                        visual=base64.b64encode(raw).decode("ascii")
                except Exception:
                    generation_error="fixture_generation_failed"
                for variant,(model,method) in PROFILES.items():
                    row={"variant":variant,"fixture":doc,"format":case,"model":model,"preprocess":method,
                         "language":"rus+eng","psm":6,"reference_sha256":digest(expected.encode())}
                    if generation_error:
                        rows.append(dict(row,status="ERROR",reason=generation_error));continue
                    row["input_sha256"]=input_sha
                    if models[model]["status"]!="AVAILABLE":
                        rows.append(dict(row,status="BLOCKED",reason=models[model]["reason"]));continue
                    start=time.perf_counter()
                    try:
                        with model_environment(DIRS[model]):
                            engine,version=get_engine("rus+eng")
                            parts=[]
                            for image in raster_pages(source,fmt):
                                try:
                                    with prepare(image,method) as candidate:
                                        parts.extend(t for t,_,_ in recognize_image(candidate,engine,"rus+eng",6))
                                finally: image.close()
                            row.update(ocr_version=version,**compare_candidate(expected,"".join(parts)))
                    except ReaderError as exc:
                        row.update(status="ERROR",reason=exc.code)
                    except Exception:
                        row.update(status="ERROR",reason="experiment_processing_error")
                    row["elapsed_s"]=round(time.perf_counter()-start,6)
                    rows.append(row)
    result=summarize(rows)
    return {"scope":"SYNTHETIC_MODEL_PREPROCESS_2X2","rows":rows,**result,"models":models,
            "font_sha256":sha256_file(font_path()),"symbol_preview_png_base64":visual,
            "fixture_sha256":digest(FIXTURE.read_bytes()),"qualification":"NOT_PERFORMED"}

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--run-id",default=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")+"-"+uuid.uuid4().hex[:8])
    args=parser.parse_args()
    if not re.fullmatch(r"[0-9]{8}T[0-9]{6}Z-[a-f0-9]{8}",args.run_id): raise ValueError("invalid run ID")
    out=ROOT/"data"/"reader-test-evidence"/args.run_id
    out.mkdir(parents=True,exist_ok=False)
    before=git_state()
    preflight=inventory(); ab=run_matrix(); after=git_state()
    rows=ab["rows"]
    error=any(r["status"]=="ERROR" for r in rows)
    stage={"status":"ERROR" if error else "BLOCKED" if any(r["status"]=="BLOCKED" for r in rows) else "PASS" if ab["eligible_for_further_validation"] else "FAIL",
           "passed":sum(r["status"]=="PASS" for r in rows),"expected":len(rows)}
    status="FAIL" if error or stage["status"]=="FAIL" else "REVIEW_REQUIRED"
    code=1 if status=="FAIL" else 2
    report={"schema":"alina.reader.qa.v1","run_id":args.run_id,"status":status,"exit_code":code,
            "git_before":before,"git_after":after,"python":platform.python_version(),"system":platform.system(),
            "scope":"SYNTHETIC_OCR_MODEL_AB_ONLY","qualification":"NOT_PERFORMED","preflight":preflight,
            "stages":{"ocr_model_ab":stage},"ocr_ab":ab}
    bundle(out,report)
    for v,r in ab["variants"].items(): print(v,r)
    print("CANDIDATES:",ab["eligible_for_further_validation"])
    print("SHARE ONLY:",out/"REPORT_BUNDLE.zip")
    return code

if __name__=="__main__":
    raise SystemExit(main())
