"""Optional actual OCR control, not the bilingual service or qualification."""
import json
import tempfile
from pathlib import Path
from src.alina_reader.ocr import extract_ocr
from src.alina_reader.core import ReaderError
from evals.reader.format_probe import generate,ocr_metrics,digest

def run():
    text="Verification required.\nStore 12 records.\n"
    rows=[]
    with tempfile.TemporaryDirectory() as d:
        for case,fmt,ext in [("PNG","png",".png"),("JPEG","jpeg",".jpg"),("PDF_SCAN","pdf",".pdf")]:
            raw=generate(case,text)
            p=Path(d)/("fixture"+ext);p.write_bytes(raw)
            try:
                a=extract_ocr(p,fmt,language="eng")
                actual="".join(b["raw_text"] for b in a["blocks"])
                m=ocr_metrics(text,actual)
                rows.append(dict(case=case,sha256=digest(raw),version=a["ocr_version"],status="PASS" if m["cer"]==m["wer"]==0 else "FAIL",**m))
            except ReaderError as exc:
                rows.append(dict(case=case,status="BLOCKED" if exc.code in {"OCR_DEPENDENCY_MISSING","OCR_LANGUAGE_MISSING"} else "FAIL",error=exc.code))
    return {"scope":"SYNTHETIC_ENG_DIRECT_ADAPTER_ONLY","language":"eng","reference_sha256":digest(text.encode()),"qualification":"NOT_PERFORMED","rows":rows}

if __name__=="__main__":
    print(json.dumps(run(),indent=2))
