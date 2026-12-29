"""DR-09.08: bounded dictionary ablation on identical synthetic OCR inputs.

Research only. No changes to the Reader pipeline, no external service,
no reference-driven glyph replacement or candidate assembly.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import io
import json
import math
from pathlib import Path
import platform
import re
import subprocess
import tempfile
import time
import uuid

from src.alina_reader import ocr
from src.alina_reader.core import ReaderError, sha256_file
from src.alina_reader.pdf_mixed import classify
from src.alina_reader.pdf_regions import region_raster
from evals.reader.format_probe import FIXTURE, generate, font_path, digest, ocr_metrics
from evals.reader.run_report import ROOT, bundle, git_state

WORD = ("load_system_dawg", "load_freq_dawg", "load_unambig_dawg",
        "load_bigram_dawg", "tessedit_enable_bigram_correction")
PATTERN = ("load_number_dawg", "load_punc_dawg")
VARIANTS = {"A": (), "B": WORD, "C": PATTERN, "D": WORD + PATTERN}
GOLD_FORMATS = ("PDF_SCAN", "PDF_MIXED", "PDF_REGION", "PNG", "JPEG")
# New fixed contrast cases. Each contains literal S and literal 5.
HOLDOUT = {
    "DICT-REGISTER": "Реестр 508\nКод S5-051.\nКонтроль: S = 15 * 5.\nЗначение: 5 = 5.\nЦена: $ 51.50.\n",
    "DICT-MEASURE": "Измерение / Test\nПрибор 5S-105.\nS = 5 + 15.\nЧисло 55, символ S.\nДопуск: 0.5.\n",
    "DICT-ORDER": "Order 515\nBatch S-50; batch 5-S.\nFormula: 5 = 10 / 2.\nFormula: S = 12 * 4.\nFee: $ 55.05.\n",
    "DICT-LOG": "Журнал / Log\nStatus: SAFE; код 5S.\nТемпература: 5.5 C.\nS = 50 - 5.\nСохранить S и 5.\n",
}


def fixtures():
    gold = json.loads(FIXTURE.read_text(encoding="utf-8"))["text"]
    return {("GOLD-001", fmt): gold for fmt in GOLD_FORMATS} | {
        (name, fmt): ref for name, ref in HOLDOUT.items() for fmt in ("PNG", "JPEG")}


def image_bytes(image):
    ocr.check_pixels(*image.size)
    with image.convert("RGB") as rgb:
        f=io.BytesIO()
        rgb.save(f,format="PNG")
        return f.getvalue(), rgb.size, digest(rgb.tobytes())


def raster_input(path, fmt):
    """Match current production raster route; return direct digital prefix separately."""
    if fmt == "PDF_REGION":
        with region_raster(path) as (text, _, box, image):
            with image.crop(tuple(box)) as crop:
                return text, image_bytes(crop)
    if fmt == "PDF_MIXED":
        import pypdfium2 as pdfium
        routes, _ = classify(path)
        if [r[0] for r in routes] != ["TEXT_LAYER", "OCR_CANDIDATE"]:
            raise ValueError("unexpected_synthetic_routes")
        doc = pdfium.PdfDocument(str(path))
        try:
            page = doc[1]
            try:
                w,h=page.get_size()
                expected=(math.ceil(w*3),math.ceil(h*3))
                ocr.check_pixels(*expected)
                bitmap=page.render(scale=3)
                try:
                    with bitmap.to_pil().convert("RGB") as image:
                        if image.size != expected: raise ValueError("raster_size")
                        return routes[0][1], image_bytes(image)
                finally: bitmap.close()
            finally: page.close()
        finally: doc.close()
    with_images=ocr.raster_pages(path, {"PDF_SCAN":"pdf","PNG":"png","JPEG":"jpeg"}[fmt])
    try:
        with next(with_images) as image:
            result=image_bytes(image)
        try:
            extra=next(with_images)
        except StopIteration:
            return "",result
        extra.close()
        raise ValueError("unexpected_page_count")
    finally: with_images.close()


def setup():
    binary,version=ocr.get_engine(ocr.LANG)
    p=subprocess.run([binary,"--print-parameters"],capture_output=True,timeout=5,check=True)
    names={line.split("\t",1)[0] for line in p.stdout.decode("utf-8","replace").splitlines()}
    if not set(WORD+PATTERN).issubset(names):
        raise ReaderError("OCR_PARAMETERS_UNAVAILABLE",review=True)
    # Resolve language data using engine's actual configured directory (no private paths in evidence).
    p=subprocess.run([binary,"--list-langs"],capture_output=True,timeout=5,check=True)
    line=p.stdout.decode("utf-8","replace").splitlines()[0]
    m=re.search(r'"([^"]+)"',line)
    models={}
    if m:
        for lang in ocr.LANG.split("+"):
            path=Path(m.group(1))/(lang+".traineddata")
            if path.is_file() and 0<path.stat().st_size<=128*1024*1024:
                models[lang]=sha256_file(path)
    return binary,{"version":version,"model_sha256":models,"model_hash_complete":len(models)==2}


def recognize(raw,size,engine,variant):
    args=[engine,"stdin","stdout","-l",ocr.LANG,"--psm","6"]
    for setting in VARIANTS[variant]:
        args+=["-c",setting+"=0"]
    args+=["tsv"]
    try:
        p=subprocess.run(args,input=raw,capture_output=True,timeout=ocr.TIMEOUT,check=True)
        if any(x in p.stderr.lower() for x in (b"could not set",b"unknown parameter",b"failed to load")):
            raise ReaderError("OCR_PARAMETERS_REJECTED",review=True)
        return "".join(t for t,_,_ in ocr.parse_tsv(p.stdout,*size))
    except subprocess.TimeoutExpired:
        raise ReaderError("OCR_TIMEOUT",review=True) from None
    except (OSError,subprocess.SubprocessError):
        raise ReaderError("OCR_ENGINE_ERROR",review=True) from None


def score(ref,actual):
    a,b=ref.splitlines(),actual.splitlines()
    bad=[i+1 for i in range(len(a)) if i>=len(b) or a[i]!=b[i]]
    # Diagnostic only: a mismatch is not necessarily a physically omitted line.
    return {"status":"PASS" if ref==actual else "FAIL", **ocr_metrics(ref,actual),
            "mismatch_line_ids":bad,"extra_lines":max(0,len(b)-len(a)),
            "actual_text":actual}


def summarize(rows, refs, model_hash_complete):
    expected={(v,*case) for v in VARIANTS for case in refs}
    keys=[(r["variant"],r["fixture"],r["format"]) for r in rows]
    if len(keys)!=len(expected) or set(keys)!=expected: raise ValueError("matrix_incomplete")
    by_key=dict(zip(keys,rows))
    groups={}
    for v in VARIANTS:
        group=[r for r in rows if r["variant"]==v]
        measured=[r for r in group if r["status"] in ("PASS","FAIL")]
        paired={"fixed":0,"regressed":0,"unchanged_exact":0,"both_fail":0,"unavailable":0}
        for case,ref in refs.items():
            r=by_key[(v,*case)]; base=by_key[("A",*case)]
            if r["reference_sha256"]!=digest(ref.encode()) or r["disabled"]!=list(VARIANTS[v]):
                raise ValueError("reference_or_config_mismatch")
            if r["status"] in ("PASS","FAIL"):
                if not all(re.fullmatch(r"[a-f0-9]{64}",r.get(k,"")) for k in ("input_sha256","ocr_png_sha256","pixel_sha256")):
                    raise ValueError("missing_input_hash")
                if any(r.get(k)!=x for k,x in score(ref,r["actual_text"]).items()):
                    raise ValueError("score_mismatch")
            elif r["status"] not in ("BLOCKED","ERROR"):
                raise ValueError("invalid_status")
            for key in ("input_sha256","ocr_png_sha256","pixel_sha256"):
                if r.get(key)!=base.get(key): raise ValueError("paired_input_mismatch")
            if r["status"] not in ("PASS","FAIL") or base["status"] not in ("PASS","FAIL"):
                paired["unavailable"]+=1
            elif r["status"]=="PASS" and base["status"]=="FAIL": paired["fixed"]+=1
            elif r["status"]=="FAIL" and base["status"]=="PASS": paired["regressed"]+=1
            elif r["status"]=="PASS": paired["unchanged_exact"]+=1
            else: paired["both_fail"]+=1
        groups[v]={"passed":sum(r["status"]=="PASS" for r in group),"expected":len(group),
                   "gold_passed":sum(r["status"]=="PASS" and r["fixture"]=="GOLD-001" for r in group),
                   "holdout_passed":sum(r["status"]=="PASS" and r["fixture"]!="GOLD-001" for r in group),
                   "blocked":sum(r["status"]=="BLOCKED" for r in group),"errors":sum(r["status"]=="ERROR" for r in group),
                   "cer_macro":sum(r["cer"] for r in measured)/len(measured) if measured else None,
                   "wer_macro":sum(r["wer"] for r in measured)/len(measured) if measured else None,
                   "elapsed_s":round(sum(r["elapsed_s"] for r in group),3),**paired}
    complete=all(r["status"] in ("PASS","FAIL") for r in rows)
    # No variant is promoted; only perfect full-matrix alternatives can proceed to NEW validation.
    candidates=[v for v,g in groups.items() if v!="A" and complete and model_hash_complete and
                g["passed"]==g["expected"] and g["fixed"]>0 and g["regressed"]==0]
    return {"variants":groups,"eligible_for_further_validation":candidates,"production_promotion":"NOT_PERFORMED",
            "status":"ERROR" if any(r["status"]=="ERROR" for r in rows) else "BLOCKED" if not complete or not model_hash_complete else "CANDIDATE" if candidates else "FAIL"}


def run_matrix():
    refs=fixtures()
    try: font_hash=sha256_file(font_path())
    except OSError: font_hash=None
    try: engine,meta=setup(); blocked=None
    except ReaderError as exc: engine=None;meta={};blocked=exc.code
    except (OSError,ValueError,subprocess.SubprocessError): engine=None;meta={};blocked="OCR_SETUP_FAILED"
    rows=[]
    with tempfile.TemporaryDirectory(prefix="alina-dict-") as directory:
        for (name,fmt),ref in refs.items():
            inputs={}
            try:
                raw=generate(fmt,ref)
                path=Path(directory)/(name+"-"+fmt+(".pdf" if fmt.startswith("PDF") else ".png" if fmt=="PNG" else ".jpg"))
                path.write_bytes(raw)
                prefix,(png,size,pixel_hash)=raster_input(path,fmt)
                inputs={"input_sha256":digest(raw),"ocr_png_sha256":digest(png),"pixel_sha256":pixel_hash}
                failure=None
            except (ReaderError,OSError,ValueError,RuntimeError,ImportError):
                failure="SYNTHETIC_RASTER_FAILED"
            for variant,disabled in VARIANTS.items():
                start=time.perf_counter()
                row={"variant":variant,"fixture":name,"format":fmt,"language":ocr.LANG,"psm":6,
                     "model":"INSTALLED","preprocess":"IDENTICAL_RASTER","disabled":list(disabled),
                     "reference_sha256":digest(ref.encode()),**inputs}
                if failure: row.update(status="ERROR",reason=failure)
                elif blocked: row.update(status="BLOCKED",reason=blocked)
                else:
                    try: row.update(score(ref,prefix+recognize(png,size,engine,variant)))
                    except ReaderError as exc: row.update(status="ERROR",reason=exc.code)
                row["elapsed_s"]=round(time.perf_counter()-start,6)
                rows.append(row)
    result=summarize(rows,refs,meta.get("model_hash_complete",False))
    return {**result,"rows":rows,"engine":meta,"font_sha256":font_hash,
            "qualification":"NOT_PERFORMED","knowledge_handoff":"BLOCKED"}


def main():
    parser=argparse.ArgumentParser(description="Synthetic dictionary ablation")
    parser.add_argument("--run-id",default=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")+"-"+uuid.uuid4().hex[:8])
    args=parser.parse_args()
    if not re.fullmatch(r"[0-9]{8}T[0-9]{6}Z-[a-f0-9]{8}",args.run_id): raise ValueError("invalid run ID")
    out=ROOT/"data"/"reader-test-evidence"/args.run_id
    out.mkdir(parents=True,exist_ok=False)
    before=git_state()
    from src.alina_reader.preflight import inventory
    preflight=inventory()
    result=run_matrix()
    after=git_state()
    # Candidate is research-only, even for a clean run.
    if before!=after or before.get("clean") is not True:
        result["eligible_for_further_validation"]=[]
        result["status"]="BLOCKED"
        result["reason"]="GIT_DIRTY_OR_DRIFT"
    code=2 if result["status"] in ("CANDIDATE","BLOCKED") else 1
    rows=result["rows"]
    report={"schema":"alina.reader.qa.v1","run_id":args.run_id,"status":"REVIEW_REQUIRED" if code==2 else "FAIL",
            "exit_code":code,"git_before":before,"git_after":after,"python":platform.python_version(),
            "system":platform.system(),"scope":"SYNTHETIC_OCR_DICTIONARY_ABLATION_ONLY",
            "qualification":"NOT_PERFORMED","preflight":preflight,
            "stages":{"ocr_dict":{"status":result["status"],"passed":sum(r["status"]=="PASS" for r in rows),"expected":len(rows),"reason":result.get("reason","")}},
            "ocr_ab":result}
    bundle(out,report)
    for v,g in result["variants"].items(): print(v,g)
    for row in rows:
        if row["fixture"]=="GOLD-001" and row["status"] in ("PASS","FAIL"):
            lines=row["actual_text"].splitlines()
            print("GOLD",row["variant"],row["format"],row["status"],
                  "line6:",ascii(lines[5]) if len(lines)>5 else "UNAVAILABLE",
                  "mismatches:",row["mismatch_line_ids"])
    print("CANDIDATES:",result["eligible_for_further_validation"])
    print("RESULT:",result["status"],"KB: BLOCKED")
    print("LOCAL REPORT:",out/"REPORT.json")
    return code


if __name__=="__main__":
    raise SystemExit(main())
