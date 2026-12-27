"""DR-QA-LOAD-001: bounded synthetic client-side load, no user documents.

One fresh process and temporary store per case. No parallel load or LLM.
Peak RSS is per process (Linux also reports largest waited-for child).
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import math
import re
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from src.alina_reader.core import MAX_BYTES, MAX_CHARS
from src.alina_reader.service import ReaderService

CASES = {
    "GOLD-002": (10_000, "READY"),
    "GOLD-003": (100_000, "READY"),
    "GOLD-004": (1_000_000, "READY"),
    "GOLD-005": (5_000_000, "READY"),
    "GOLD-006-CHAR": (5_000_001, "REJECT"),
    "GOLD-006-BYTE": (None, "REJECT"),
}
MARKERS = ("[ALINA-START-0123]", "[ALINA-MID-4567]", "[ALINA-END-8901]")
PATTERN = "Проверка 12 записей. Запрещено изменять оригинал. English verification. S=12*4=48.\n"
READY_CHECKS = {"gate", "source_hash", "text_hash", "coverage", "characters", "markers", "roundtrip"}
REJECT_CHECKS = {"limit_rejected", "no_published_source", "no_export", "no_staging"}


def generate(n):
    if n < 100 or n > MAX_CHARS + 1:
        raise ValueError("fixture_size_not_supported")
    text = (PATTERN * (n // len(PATTERN) + 1))[:n]
    for marker, pos in zip(MARKERS, (0, n // 2, n - len(MARKERS[-1]))):
        text = text[:pos] + marker + text[pos+len(marker):]
    assert len(text) == n
    return text


def hash_bytes(raw):
    return hashlib.sha256(raw).hexdigest()


def memory_metrics():
    # Windows peak working set of the current probe only, not the worker tree.
    try:
        if sys.platform == "win32":
            import ctypes as c
            from ctypes import wintypes as w
            class Counters(c.Structure):
                _fields_ = [("cb", w.DWORD), ("PageFaultCount", w.DWORD)] + [
                    (n, c.c_size_t) for n in ("PeakWorkingSetSize", "WorkingSetSize",
                    "QuotaPeakPagedPoolUsage", "QuotaPagedPoolUsage", "QuotaPeakNonPagedPoolUsage",
                    "QuotaNonPagedPoolUsage", "PagefileUsage", "PeakPagefileUsage")]
            kernel = c.WinDLL("kernel32", use_last_error=True)
            kernel.GetCurrentProcess.restype = w.HANDLE
            psapi = c.WinDLL("psapi", use_last_error=True)
            psapi.GetProcessMemoryInfo.argtypes = [w.HANDLE, c.POINTER(Counters), w.DWORD]
            psapi.GetProcessMemoryInfo.restype = w.BOOL
            cnt = Counters(); cnt.cb = c.sizeof(cnt)
            if psapi.GetProcessMemoryInfo(kernel.GetCurrentProcess(), c.byref(cnt), cnt.cb):
                return {"method":"windows_peak_working_set_self", "self_peak_bytes":int(cnt.PeakWorkingSetSize),
                        "child_peak_bytes":None}
        elif sys.platform.startswith("linux") or sys.platform == "darwin":
            import resource
            scale = 1 if sys.platform == "darwin" else 1024
            return {"method":"posix_ru_maxrss_self_and_max_child",
                    "self_peak_bytes":int(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)*scale,
                    "child_peak_bytes":int(resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss)*scale}
    except (OSError, ImportError, AttributeError, ValueError):
        pass
    return {"method":"unavailable", "self_peak_bytes":None, "child_peak_bytes":None}


def run_case(case_id):
    count, target = CASES[case_id]
    text = generate(count) if count is not None else ""
    raw = text.encode("utf-8")
    declared = len(raw) if count is not None else MAX_BYTES + 1
    with tempfile.TemporaryDirectory(prefix="alina-load-") as tmp:
        root = Path(tmp)/"store"
        svc = ReaderService(root)
        t0 = time.perf_counter()
        meta = svc.read(io.BytesIO(raw), declared, ".txt")
        read_s = time.perf_counter()-t0
        checks = {}
        if target == "READY":
            checks["gate"] = meta.get("gate") == "READY"
            export = b""
            if checks["gate"]:
                export = svc.representation_bytes(meta["run_id"])
                representation = json.loads(export)
                actual = "".join(b["raw_text"] for b in representation["extraction"]["blocks"])
                checks.update(source_hash=meta.get("source_sha256")==hash_bytes(raw),
                              text_hash=hash_bytes(actual.encode("utf-8"))==hash_bytes(raw) and actual==text,
                              coverage=meta.get("coverage")==1,
                              characters=meta.get("characters")==count and len(actual)==count,
                              markers=all(actual.count(m)==1 for m in MARKERS),
                              roundtrip=representation["quality"].get("roundtrip_sha256_match") is True)
            else:
                checks.update(dict.fromkeys(READY_CHECKS-{"gate"},False))
            exported_bytes = len(export)
        else:
            final = root/meta["run_id"]
            checks["limit_rejected"] = meta.get("gate")!="READY" and meta.get("error")=="LIMIT_EXCEEDED"
            checks["no_published_source"] = not (final/"original.bin").exists() and not (final/"receipt.json").exists()
            try:
                svc.representation_bytes(meta["run_id"])
                checks["no_export"] = False
            except Exception as exc:
                from src.alina_reader.core import ReaderError
                checks["no_export"] = isinstance(exc,ReaderError)
            checks["no_staging"] = not any(root.glob(".stage-*"))
            exported_bytes=0
        total_s=time.perf_counter()-t0
        disk_bytes=sum(p.stat().st_size for p in root.rglob("*") if p.is_file())
        error=meta.get("error")
        return {"id":case_id,"expected_gate":target,"characters":count,"declared_bytes":declared,
                "body_bytes":len(raw),"input_sha256":hash_bytes(raw) if count is not None else None,
                "checks":checks,"read_s":round(read_s,6),"verified_s":round(total_s,6),
                "export_bytes":exported_bytes,"retained_store_bytes":disk_bytes,
                "memory":memory_metrics(),
                "reader_error":error if error in {"LIMIT_EXCEEDED","WORKER_TIMEOUT","STORE_OR_RUNTIME_ERROR",
                                                  "PROVENANCE_OR_COVERAGE_INVALID","WORKER_FAILED"} else
                                                  ("OTHER_ERROR" if error else None)}


def numeric(value):
    return type(value) in (int,float) and math.isfinite(value) and value>=0


def valid_case(row):
    if not isinstance(row,dict) or not isinstance(row.get("id"),str) or row["id"] not in CASES:
        return False
    count,target=CASES[row["id"]]
    checks=row.get("checks")
    if (row.get("characters")!=count or row.get("expected_gate")!=target
        or not isinstance(checks,dict) or set(checks)!=(READY_CHECKS if target=="READY" else REJECT_CHECKS)
        or not all(v is True for v in checks.values())):
        return False
    if not all(numeric(row.get(k)) for k in ("read_s","verified_s","declared_bytes","body_bytes",
                                            "export_bytes","retained_store_bytes")):
        return False
    if row["verified_s"]<row["read_s"]:
        return False
    h=row.get("input_sha256")
    if count is None:
        if row["declared_bytes"]!=MAX_BYTES+1 or row["body_bytes"]!=0 or h is not None:
            return False
    elif (row["body_bytes"]!=row["declared_bytes"] or not isinstance(h,str)
          or not re.fullmatch(r"[a-f0-9]{64}",h) or row["body_bytes"]<count):
        return False
    return (target=="REJECT" and row["export_bytes"]==0 and row.get("reader_error")=="LIMIT_EXCEEDED"
            or target=="READY" and row["export_bytes"]>0 and row.get("reader_error") is None)


def verify_rows(rows):
    return (isinstance(rows,list) and len(rows)==len(CASES) and all(valid_case(row) for row in rows)
            and set(r["id"] for r in rows)==set(CASES))


def safe_case(row):
    # Allowlist all fields, including failure telemetry.
    cid=row["id"]
    count,target=CASES[cid]
    checks=row.get("checks",{})
    out={"id":cid,"characters":count,"expected_gate":target,
         "status":"PASS" if valid_case(row) else "FAIL",
         "checks":{k:v for k,v in checks.items() if k in READY_CHECKS|REJECT_CHECKS and type(v) is bool}
         if isinstance(checks,dict) else {}}
    for key in ("read_s","verified_s","declared_bytes","body_bytes","export_bytes","retained_store_bytes"):
        out[key]=row.get(key) if numeric(row.get(key)) else None
    h=row.get("input_sha256")
    out["input_sha256"]=h if isinstance(h,str) and re.fullmatch(r"[a-f0-9]{64}",h) else None
    error=row.get("reader_error")
    out["reader_error"]=error if isinstance(error,str) and error in {"LIMIT_EXCEEDED","WORKER_TIMEOUT",
        "STORE_OR_RUNTIME_ERROR","PROVENANCE_OR_COVERAGE_INVALID","WORKER_FAILED","OTHER_ERROR"} else None
    m=row.get("memory")
    if isinstance(m,dict):
        method=m.get("method")
        out["memory"]={"method":method if isinstance(method,str) and method in
                       {"windows_peak_working_set_self","posix_ru_maxrss_self_and_max_child","unavailable"} else "unavailable"}
        for k in ("self_peak_bytes","child_peak_bytes"):
            out["memory"][k]=m.get(k) if numeric(m.get(k)) else None
    return out


def run_suite():
    rows=[]
    for cid in CASES:
        try:
            proc=subprocess.run([sys.executable,"-B","-m","evals.reader.load_probe","--case",cid],
                                capture_output=True,text=True,encoding="utf-8",timeout=340)
            row=json.loads(proc.stdout)
            if proc.returncode!=0 or not isinstance(row,dict) or row.get("id")!=cid:
                raise ValueError("invalid_case_report")
            rows.append(row)
        except (OSError, ValueError, subprocess.SubprocessError):
            # No exception message/path/document enters shared evidence.
            rows.append({"id":cid,"checks":{},"reason":"case_process_error"})
    return {"profile":"DR-QA-LOAD-001","repetitions":1,"rows":rows}


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--case",choices=CASES)
    args=parser.parse_args()
    if args.case:
        print(json.dumps(run_case(args.case),ensure_ascii=True))
    else:
        print(json.dumps(run_suite(),ensure_ascii=True))
    return 0


if __name__=="__main__":
    raise SystemExit(main())
