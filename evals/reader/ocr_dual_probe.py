"""DR-09.05: independent OCR engines, same synthetic full-page PNG bytes."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import io
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import tempfile
import time
import uuid

from PIL import Image, ImageDraw, ImageFont, ImageFilter, __version__ as pillow_version
from evals.reader.ocr_glyph_probe import git_state

ROOT = Path(__file__).resolve().parents[2]
BRIDGE = Path(__file__).with_name("ocr_dual_windows.ps1")
ENGINES = ("TESSERACT", "WINDOWS_OCR")
PROFILES = ("CLEAN", "JPEG45", "SMALL_BLUR")
TIMEOUT = 25
# Fresh fixed corpus, not the GOLD-001/SYMBOL-001 documents used to select prior variants.
# Critical lines are compared by exact ordinal; never accept substring or replacement.
FIXTURES = {
    "RU-LEDGER": ("ru-RU", "Учетная ведомость\nЗапись 507: сумма $ 315.\nПараметр S = 25.\nНе заменять символ S цифрой 5.\nПроверено 08.12.2026.", (1, 2, 3, 4), 0),
    "EN-ORDER": ("en-US", "Order verification\nOrder S-508, batch 5-S.\nTotal: $ 75.50.\nEquation: S = 5 * 15.\nKeep S and 5 separate.", (1, 2, 3, 4), 1),
    "MIX-CONTROL": ("ru-RU", "Контрольная карта\nStatus: PASS, код S55.\nДавление: 5.25 bar.\nBalance: $ 55; S = 50 + 5.\nСверить оригинал.", (1, 2, 3), 1),
    "MIX-NOTICE": ("ru-RU", "Уведомление / Notice\nИдентификатор: S5-015.\nСрок: 15.01.2027, 05:50.\nFee: $ 105; X = 5 + S.\nНе исправлять исходные данные.", (1, 2, 3, 4), 0),
}


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def font_paths():
    if os.name == "nt":
        root = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
        return [root / "arial.ttf", root / "times.ttf"]
    root = Path("/usr/share/fonts/truetype/dejavu")
    return [root / "DejaVuSans.ttf", root / "DejaVuSerif.ttf"]


def render_page(text, font_path, profile):
    """Same final RGB pixel array/PNG is fed to both engines."""
    font = ImageFont.truetype(str(font_path), 38)
    im = Image.new("RGB", (1400, 900), "white")
    draw = ImageDraw.Draw(im)
    for i, line in enumerate(text.split("\n")):
        x, y = 90, 90 + i * 95
        l,t,r,b = draw.textbbox((x,y), line, font=font)
        if l < 0 or t < 0 or r >= im.width or b >= im.height:
            raise ValueError("fixture_clipped")
        draw.text((x,y), line, fill="black", font=font)
    if profile == "JPEG45":
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=45)
        with Image.open(buf) as source:
            im = source.convert("RGB")
    elif profile == "SMALL_BLUR":
        im = im.resize((1000,643), Image.Resampling.BILINEAR).filter(ImageFilter.GaussianBlur(0.65))
    elif profile != "CLEAN":
        raise ValueError("unknown_profile")
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return buf.getvalue(), im.size, digest(im.tobytes())


def normalize(text):
    # Only platform line endings and a single terminal newline are equivalent.
    return text.replace("\r\n","\n").replace("\r","\n").removesuffix("\n")


def edit_distance(a,b):
    if len(a)*len(b)>10_000_000:
        raise ValueError("metric_budget")
    prev=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        curr=[i]
        for j,y in enumerate(b,1):
            curr.append(min(curr[-1]+1,prev[j]+1,prev[j-1]+(x!=y)))
        prev=curr
    return prev[-1]


def score(expected, actual, critical):
    a,b=normalize(expected),normalize(actual)
    al,bl=a.split("\n"),b.split("\n")
    bad=[i+1 for i in critical if i>=len(bl) or al[i]!=bl[i]]
    return {"status":"PASS" if a==b and not bad else "FAIL",
            "cer":edit_distance(a,b)/len(a),"wer":edit_distance(a.split(),b.split())/len(a.split()),
            "critical_total":len(critical),"critical_exact":len(critical)-len(bad),
            "critical_failed_line_ids":bad,"actual_text":actual,
            "exact_text":a==b}


def tesseract_setup():
    from src.alina_reader.ocr import get_engine
    from src.alina_reader.core import ReaderError
    try:
        engine,version=get_engine("rus+eng")
        return engine, {"version":version,"language":"rus+eng","psm":6}
    except ReaderError as exc:
        return None, {"reason":exc.code}


def tesseract_read(raw, size, engine):
    from src.alina_reader.ocr import parse_tsv
    from src.alina_reader.core import ReaderError
    try:
        p=subprocess.run([engine,"stdin","stdout","-l","rus+eng","--psm","6","tsv"],
                         input=raw,capture_output=True,timeout=TIMEOUT,check=True)
        return {"status":"OK","text":"".join(t for t,_,_ in parse_tsv(p.stdout,*size))}
    except subprocess.TimeoutExpired:
        return {"status":"ERROR","reason":"OCR_TIMEOUT"}
    except ReaderError as exc:
        return {"status":"ERROR","reason":exc.code}
    except (OSError,subprocess.SubprocessError):
        return {"status":"ERROR","reason":"OCR_ENGINE_ERROR"}


def parse_windows_result(payload, language):
    if not isinstance(payload,dict) or payload.get("requested_language")!=language:
        raise ValueError("invalid_windows_result")
    status=payload.get("status")
    if status=="BLOCKED" and payload.get("reason") in (
        "WINDOWS_OCR_LANGUAGE_UNAVAILABLE","WINDOWS_OCR_DIMENSION_LIMIT"):
        return {"status":"BLOCKED","reason":payload["reason"]}
    if status!="OK" or not isinstance(payload.get("actual_language"),str):
        raise ValueError("invalid_windows_result")
    actual=payload["actual_language"]
    if actual.lower().split("-")[0]!=language.lower().split("-")[0]:
        raise ValueError("unexpected_language")
    lines=payload.get("lines")
    if not isinstance(lines,list) or len(lines)>200 or any(
        not isinstance(line,str) or "\n" in line or "\r" in line or len(line)>2000
        for line in lines):
        raise ValueError("invalid_windows_lines")
    return {"status":"OK","text":"\n".join(lines),"actual_language":actual}


def windows_read(path, language, powershell):
    if not powershell:
        return {"status":"BLOCKED","reason":"WINDOWS_OCR_UNAVAILABLE"}
    result=path.with_suffix(".ocr.json")
    try:
        subprocess.run([powershell,"-NoProfile","-NonInteractive","-ExecutionPolicy","Bypass",
                        "-File",str(BRIDGE),"-InputPng",str(path),"-LanguageTag",language,
                        "-ResultPath",str(result)],capture_output=True,timeout=TIMEOUT,check=True,
                       creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        if not result.is_file() or result.stat().st_size>64*1024:
            raise ValueError("invalid_windows_output")
        return parse_windows_result(json.loads(result.read_text(encoding="utf-8-sig")),language)
    except subprocess.TimeoutExpired:
        return {"status":"ERROR","reason":"WINDOWS_OCR_TIMEOUT"}
    except (OSError,ValueError,subprocess.SubprocessError):
        return {"status":"ERROR","reason":"WINDOWS_OCR_ENGINE_OR_OUTPUT_ERROR"}


def summarize(rows):
    expected={(engine,name,profile) for engine in ENGINES for name in FIXTURES for profile in PROFILES}
    keys=[(r["engine"],r["fixture"],r["profile"]) for r in rows]
    if len(keys)!=len(expected) or set(keys)!=expected:
        raise ValueError("matrix_incomplete")
    by_key=dict(zip(keys,rows))
    pairs={"same_exact":0,"same_wrong":0,"different":0,"unavailable":0}
    for name in FIXTURES:
        for profile in PROFILES:
            a,b=(by_key[(engine,name,profile)] for engine in ENGINES)
            if a["input_sha256"]!=b["input_sha256"] or a["pixel_sha256"]!=b["pixel_sha256"]:
                raise ValueError("input_mismatch")
            for r in (a,b):
                if r.get("reference_sha256")!=digest(FIXTURES[name][1].encode("utf-8")) or not all(re.fullmatch(r"[a-f0-9]{64}",r.get(k,"")) for k in ("input_sha256","pixel_sha256")):
                    raise ValueError("invalid_provenance")
                if r["status"] in ("PASS","FAIL"):
                    expected_text=FIXTURES[name][1];critical=FIXTURES[name][2]
                    checked=score(expected_text,r["actual_text"],critical)
                    if any(r.get(k)!=v for k,v in checked.items()):
                        raise ValueError("score_mismatch")
                elif r["status"] not in ("BLOCKED","ERROR"):
                    raise ValueError("invalid_status")
            if a["status"] not in ("PASS","FAIL") or b["status"] not in ("PASS","FAIL"):
                pairs["unavailable"]+=1
            elif normalize(a["actual_text"])!=normalize(b["actual_text"]):
                pairs["different"]+=1
            elif a["status"]==b["status"]=="PASS":
                pairs["same_exact"]+=1
            else:
                pairs["same_wrong"]+=1
    engines={}
    for e in ENGINES:
        group=[r for r in rows if r["engine"]==e]
        measured=[r for r in group if r["status"] in ("PASS","FAIL")]
        engines[e]={"passed":sum(r["status"]=="PASS" for r in group),"expected":len(group),
                    "blocked":sum(r["status"]=="BLOCKED" for r in group),
                    "errors":sum(r["status"]=="ERROR" for r in group),
                    "critical_exact":sum(r["critical_exact"] for r in measured),
                    "critical_measured":sum(r["critical_total"] for r in measured),
                    "critical_expected":sum(len(c) for _,_,c,_ in FIXTURES.values())*len(PROFILES),
                    "cer_macro":sum(r["cer"] for r in measured)/len(measured) if measured else None,
                    "wer_macro":sum(r["wer"] for r in measured)/len(measured) if measured else None,
                    "elapsed_s":round(sum(r.get("elapsed_s",0) for r in group),3)}
    complete=not any(r["status"] in ("BLOCKED","ERROR") for r in rows)
    candidates=[e for e,v in engines.items() if complete and v["passed"]==v["expected"]]
    status="CANDIDATE" if candidates else "ERROR" if any(r["status"]=="ERROR" for r in rows) else "BLOCKED" if not complete else "FAIL"
    return {"status":status,"engines":engines,"paired":pairs,"eligible_for_further_validation":candidates}


def run_matrix():
    paths=font_paths()
    if any(not p.is_file() or not 0<p.stat().st_size<=32*1024*1024 for p in paths):
        return {"status":"BLOCKED","reason":"font_missing_or_invalid"}
    font_hashes={p.name:digest(p.read_bytes()) for p in paths}
    engine,meta=tesseract_setup()
    ps=shutil.which("powershell.exe") if os.name=="nt" else None
    rows=[]
    with tempfile.TemporaryDirectory(prefix="alina-dual-") as directory:
        for name,(language,expected,critical,fontidx) in FIXTURES.items():
            for profile in PROFILES:
                raw,size,pixel_hash=render_page(expected,paths[fontidx],profile)
                path=Path(directory)/(name+"-"+profile+".png")
                path.write_bytes(raw)
                for e in ENGINES:
                    start=time.perf_counter()
                    if e=="TESSERACT":
                        result=tesseract_read(raw,size,engine) if engine else {"status":"BLOCKED","reason":meta["reason"]}
                    else:
                        result=windows_read(path,language,ps)
                    row={"engine":e,"fixture":name,"profile":profile,
                         "input_sha256":digest(raw),"pixel_sha256":pixel_hash,"size":size,
                         "reference_sha256":digest(expected.encode("utf-8")),
                         "requested_language":"rus+eng" if e=="TESSERACT" else language,
                         "elapsed_s":round(time.perf_counter()-start,6)}
                    if result["status"]=="OK":
                        row.update(score(expected,result["text"],critical))
                        if "actual_language" in result: row["actual_language"]=result["actual_language"]
                    else:
                        row.update(result)
                    rows.append(row)
    return {**summarize(rows),"rows":rows,"tesseract":meta,"font_hashes":font_hashes}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--run-id",default=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")+"-"+uuid.uuid4().hex[:8])
    args=parser.parse_args()
    if not re.fullmatch(r"[0-9]{8}T[0-9]{6}Z-[a-f0-9]{8}",args.run_id):
        raise ValueError("invalid_run_id")
    before=git_state()
    try:
        result=run_matrix()
    except Exception:
        result={"status":"ERROR","reason":"experiment_processing_error"}
    after=git_state()
    code=1 if result["status"] in ("FAIL","ERROR") else 2
    report={"schema":"alina.reader.dual.ocr.qa.v1","scope":"SYNTHETIC_FULL_PAGE_FIXED_INPUT_ONLY",
            "run_id":args.run_id,"qualification":"NOT_PERFORMED","production_promotion":"NOT_PERFORMED",
            "git_before":before,"git_after":after,"system":platform.system(),"platform_version":platform.version(),
            "python":platform.python_version(),"pillow":pillow_version,
            "probe_sha256":digest(Path(__file__).read_bytes()),"bridge_sha256":digest(BRIDGE.read_bytes()),
            "exit_code":code,**result}
    out=ROOT/"data"/"reader-test-evidence"/args.run_id
    out.mkdir(parents=True,exist_ok=False)
    (out/"REPORT.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("REPORT:",result["status"],"EXIT:",code)
    if "engines" in result:
        for engine,metrics in result["engines"].items(): print(engine,json.dumps(metrics,ensure_ascii=True))
        print("PAIRED:",json.dumps(result["paired"]))
        print("CANDIDATES:",result["eligible_for_further_validation"])
        for r in result["rows"]:
            if r["status"]!="PASS":
                print(r["engine"],r["fixture"],r["profile"],r["status"],r.get("reason",""),r.get("critical_failed_line_ids",[]))
    else: print("REASON:",result["reason"])
    print("LOCAL REPORT:",out/"REPORT.json")
    return code


if __name__=="__main__":
    raise SystemExit(main())
