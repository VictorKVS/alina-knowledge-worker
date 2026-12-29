"""DR-01–06/10–13 orchestrator for a SINGLE-USER local lexical pilot.

Explicit steps and receipts. No multi-tenant ACL, no KB handoff, no model.
A child worker is bounded by wall time, not a certified sandbox.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import threading
import time
import uuid
from datetime import datetime, timezone
from typing import BinaryIO

from . import VERSION
from .core import (MAX_BYTES, MAX_CHARS, MAX_RESULT_BYTES, CODECS, ReaderError,
                   snapshot, detect_codec, canonical_bytes, verify_result)

STEPS = ("read_intake", "read_passport", "read_plan", "read_extract", "read_structure",
         "read_canonical", "read_gate", "read_receipt")
ROOT = Path(__file__).resolve().parents[2]


def utc():
    return datetime.now(timezone.utc).isoformat()


def write_json(path: Path, obj: dict):
    with path.open("xb") as f:
        f.write(canonical_bytes(obj))
        f.flush()
        os.fsync(f.fileno())


class ReaderService:
    def __init__(self, root: Path, *, max_bytes: int = MAX_BYTES, max_chars: int = MAX_CHARS,
                 timeout: float = 300):
        if not (0 < max_bytes <= MAX_BYTES and 0 < max_chars <= MAX_CHARS and 0 < timeout <= 300):
            raise ValueError("invalid pilot limits")
        self.root = Path(root).resolve()
        self.root.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.max_bytes, self.max_chars, self.timeout = max_bytes, max_chars, timeout
        self.slot = threading.Lock()
        self.jobs_lock = threading.Lock()
        # Capability registry only for this server process. Old disk data are not re-exposed.
        self.jobs: dict[str, dict] = {}

    def _run_worker(self, source: Path, result: Path, hint: str, format_name="txt") -> dict:
        try:
            proc = subprocess.run([sys.executable, "-B", "-m", "src.alina_reader.worker",
                                   str(source), str(result), hint, str(self.max_chars)] + ([format_name] if format_name in ("pdf","docx","html","rtf","epub","xlsx","pptx","odt","ods","odp","png","jpeg","ocr-pdf","mixed-pdf","region-pdf") else []),
                                  cwd=ROOT, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
                                  stderr=subprocess.DEVNULL, timeout=self.timeout, check=False)
        except subprocess.TimeoutExpired:
            raise ReaderError("WORKER_TIMEOUT", review=True) from None
        if proc.returncode or not result.is_file() or result.stat().st_size > MAX_RESULT_BYTES:
            raise ReaderError("WORKER_FAILED")
        try:
            outcome = json.loads(result.read_text(encoding="utf-8"))
            if not isinstance(outcome, dict):
                raise ValueError()
        except (ValueError, OSError):
            raise ReaderError("WORKER_RESULT_INVALID") from None
        if outcome.get("ok") is not True:
            # Trust only the closed list of safe codes, not arbitrary worker error text.
            code = outcome.get("code")
            allowed_review = {"ENCODING_UNKNOWN", "ENCODING_INVALID", "ENCODING_CONFLICT",
                              "EMPTY_INPUT", "LIMIT_EXCEEDED", "PDF_DEPENDENCY_MISSING", "PDF_ENCRYPTED",
                              "PDF_COMPLEX_CONTENT", "PDF_REGION_REQUIRED", "PDF_OCR_REQUIRED", "PDF_TEXT_INVALID", "PDF_INVALID", "DOCX_INVALID", "DOCX_COMPLEX_CONTENT", "DOCX_TEXT_INVALID", "HTML_INVALID", "HTML_COMPLEX_CONTENT", "HTML_TEXT_INVALID", "RTF_INVALID", "RTF_COMPLEX_CONTENT", "RTF_TEXT_INVALID", "EPUB_INVALID", "EPUB_COMPLEX_CONTENT", "EPUB_TEXT_INVALID", "EPUB_UNSAFE_PATH", "XLSX_INVALID", "XLSX_COMPLEX_CONTENT", "XLSX_TEXT_INVALID", "XLSX_UNSAFE_PATH", "PPTX_INVALID", "PPTX_COMPLEX_CONTENT", "PPTX_TEXT_INVALID", "PPTX_UNSAFE_PATH", "ODT_INVALID", "ODT_COMPLEX_CONTENT", "ODT_TEXT_INVALID", "ODT_UNSAFE_PATH", "ODS_INVALID", "ODS_COMPLEX_CONTENT", "ODS_TEXT_INVALID", "ODS_UNSAFE_PATH", "ODP_INVALID", "ODP_COMPLEX_CONTENT", "ODP_TEXT_INVALID", "ODP_UNSAFE_PATH", "OCR_DEPENDENCY_MISSING", "OCR_LANGUAGE_MISSING", "OCR_INVALID_OUTPUT", "OCR_EMPTY", "OCR_TIMEOUT", "OCR_ENGINE_ERROR", "OCR_COMPLEX_IMAGE", "OCR_INVALID_IMAGE"}
            allowed_block = {"UNSUPPORTED_FORMAT", "BINARY_OR_CONTROL_CONTENT", "WORKER_FAILED"}
            if isinstance(code, str) and code in allowed_review | allowed_block:
                raise ReaderError(code, review=code in allowed_review)
            raise ReaderError("WORKER_RESULT_INVALID")
        if not isinstance(outcome.get("result"), dict):
            raise ReaderError("WORKER_RESULT_INVALID")
        return outcome["result"]

    def read(self, stream: BinaryIO, size: int, extension: str, hint: str = "auto") -> dict:
        if not self.slot.acquire(blocking=False):
            raise ReaderError("READER_BUSY")
        try:
            return self._read(stream, size, extension, hint)
        finally:
            self.slot.release()

    def _read(self, stream: BinaryIO, size: int, extension: str, hint: str) -> dict:
        run_id = "RUN-" + uuid.uuid4().hex
        staging = self.root / (".stage-" + run_id)
        final = self.root / run_id
        staging.mkdir(mode=0o700)
        trace = []
        steps = [{"step_id": name, "status": "PENDING"} for name in STEPS]
        started = time.monotonic()
        sha = None
        active = 0
        format_name = extension.lower().lstrip(".")
        if format_name=="jpg": format_name="jpeg"
        if format_name=="htm": format_name="html"
        worker_format=format_name

        def mark(index, status, reason=None):
            step = steps[index]
            step["status"] = status
            if reason:
                step["reason"] = reason
            trace.append({"step_id": step["step_id"], "status": status,
                          "elapsed_ms": round((time.monotonic()-started)*1000), **({"code": reason} if reason else {})})

        def begin(index):
            nonlocal active
            active = index
            mark(index, "IN_PROGRESS")

        def done(index):
            mark(index, "DONE")

        def publish_meta(status, gate, error=None):
            meta = {"schema": "alina.reader.run.v0.1", "run_id": run_id, "status": status,
                    "gate": gate, "trace": trace, "steps": steps, "scope": {"pdf":"SINGLE_USER_LOCAL_PDF_PILOT","docx":"SINGLE_USER_LOCAL_DOCX_PILOT","html":"SINGLE_USER_LOCAL_HTML_PILOT","rtf":"SINGLE_USER_LOCAL_RTF_PILOT","epub":"SINGLE_USER_LOCAL_EPUB_PILOT","xlsx":"SINGLE_USER_LOCAL_XLSX_PILOT","pptx":"SINGLE_USER_LOCAL_PPTX_PILOT","odt":"SINGLE_USER_LOCAL_ODT_PILOT","ods":"SINGLE_USER_LOCAL_ODS_PILOT","odp":"SINGLE_USER_LOCAL_ODP_PILOT","png":"SINGLE_USER_LOCAL_OCR_PILOT","jpeg":"SINGLE_USER_LOCAL_OCR_PILOT"}.get(format_name,"SINGLE_USER_LOCAL_TXT_PILOT"),
                    "reader_version": VERSION, "created_at": utc(), "source_sha256": sha,
                    "elapsed_ms": round((time.monotonic()-started)*1000),
                    "error": error, "qualification": "NOT_PERFORMED"}
            return meta

        try:
            begin(0)
            if extension.lower() not in (".txt",".pdf",".docx",".html",".htm",".rtf",".epub",".xlsx",".pptx",".odt",".ods",".odp",".png",".jpg",".jpeg"):
                raise ReaderError("UNSUPPORTED_FORMAT")
            if hint not in CODECS:
                raise ReaderError("ENCODING_INVALID", review=True)
            source = staging / "original.bin"
            sha = snapshot(stream, source, size, self.max_bytes)
            if format_name=="pdf":
                from .pdf_text import check_header
                check_header(source)
                if hint!="auto":
                    raise ReaderError("ENCODING_INVALID",review=True)
                detected,bom="PDF_TEXT_LAYER",b""
            elif format_name=="docx":
                from .docx_text import check_header
                check_header(source)
                if hint!="auto":
                    raise ReaderError("ENCODING_INVALID",review=True)
                detected,bom="OOXML_TEXT",b""
            elif format_name=="rtf":
                from .rtf_text import check_header
                check_header(source)
                if hint!="auto":
                    raise ReaderError("ENCODING_INVALID",review=True)
                detected,bom="RTF_TEXT",b""
            elif format_name=="epub":
                from .epub_text import check_header
                check_header(source)
                if hint!="auto":
                    raise ReaderError("ENCODING_INVALID",review=True)
                detected,bom="EPUB_XHTML_UTF8",b""
            elif format_name=="xlsx":
                from .xlsx_text import check_header, ENCODING
                check_header(source)
                if hint!="auto":
                    raise ReaderError("ENCODING_INVALID",review=True)
                detected,bom=ENCODING,b""
            elif format_name=="pptx":
                from .pptx_text import check_header, ENCODING
                check_header(source)
                if hint!="auto":
                    raise ReaderError("ENCODING_INVALID",review=True)
                detected,bom=ENCODING,b""
            elif format_name=="odt":
                from .odt_text import check_header, ENCODING
                check_header(source)
                if hint!="auto":
                    raise ReaderError("ENCODING_INVALID",review=True)
                detected,bom=ENCODING,b""
            elif format_name=="ods":
                from .ods_text import check_header, ENCODING
                check_header(source)
                if hint!="auto":
                    raise ReaderError("ENCODING_INVALID",review=True)
                detected,bom=ENCODING,b""
            elif format_name=="odp":
                from .odp_text import check_header, ENCODING
                check_header(source)
                if hint!="auto":
                    raise ReaderError("ENCODING_INVALID",review=True)
                detected,bom=ENCODING,b""
            elif format_name in ("png","jpeg"):
                from .ocr import check_image_header
                check_image_header(source,format_name)
                if hint!="auto":
                    raise ReaderError("ENCODING_INVALID",review=True)
                detected,bom="OCR_TEXT",b""
            else:
                detected, bom = detect_codec(source, hint)
            done(0)
            begin(1)
            passport = {"source_version_id": run_id, "sha256": sha, "format": format_name,
                        "author": {"state": "unknown", "value": None},
                        "language": {"state": "unknown", "value": None},
                        "encoding_candidate": detected, "bom_hex": bom.hex()}
            done(1)
            begin(2)
            plan = {"plan_id": run_id + "-P", "version": VERSION, "adapter": {"pdf":"pypdf-text-v1","docx":"ooxml-stdlib-v1","html":"html-stdlib-static-v1","rtf":"rtf-stdlib-lexical-v1","epub":"epub-stdlib-spine-v1","xlsx":"xlsx-stdlib-cells-v1","pptx":"pptx-stdlib-slides-v1","odt":"odt-stdlib-paragraphs-v1","ods":"ods-stdlib-cells-v1","odp":"odp-stdlib-slides-v1","png":"tesseract-tsv-v1","jpeg":"tesseract-tsv-v1"}.get(format_name,"strict-codec"),
                    "encoding_hint": hint, "max_bytes": self.max_bytes,
                    "max_chars": self.max_chars, "worker_timeout_s": self.timeout,
                    "mode": "pilot", "model": None}
            done(2)
            begin(3)
            worker_out = staging / "worker.json"
            try:
                payload = self._run_worker(source, worker_out, hint, worker_format) if worker_format!="txt" else self._run_worker(source, worker_out, hint)
            except ReaderError as exc:
                if format_name!="pdf" or exc.code!="PDF_OCR_REQUIRED":
                    raise
                # Fallback only from the explicit text-layer diagnostic. No
                # fallback from encrypted, malformed, or otherwise rejected PDF.
                worker_out.unlink(missing_ok=True)
                worker_format="ocr-pdf"
                try:
                    payload=self._run_worker(source,worker_out,hint,worker_format)
                    detected="OCR_TEXT"
                    plan["adapter"]="tesseract-tsv-v1"
                except ReaderError as ocr_exc:
                    if ocr_exc.code!="PDF_OCR_REQUIRED":
                        raise
                    worker_out.unlink(missing_ok=True)
                    worker_format="mixed-pdf"
                    from .pdf_mixed import ENCODING
                    try:
                        payload=self._run_worker(source,worker_out,hint,worker_format)
                        detected=ENCODING
                        plan["adapter"]="pdf-mixed-page-v1"
                    except ReaderError as mixed_exc:
                        if mixed_exc.code!="PDF_REGION_REQUIRED":
                            raise
                        worker_out.unlink(missing_ok=True)
                        worker_format="region-pdf"
                        from .pdf_regions import ENCODING
                        payload=self._run_worker(source,worker_out,hint,worker_format)
                        detected=ENCODING
                        plan["adapter"]="pdf-region-v1"
                passport["encoding_candidate"]=detected
                plan["fallback_reason"]="PDF_OCR_REQUIRED"
            done(3)
            begin(4)
            # Structural inspection before mechanical gate.
            if not isinstance(payload.get("blocks"), list) or not payload["blocks"]:
                raise ReaderError("PROVENANCE_OR_COVERAGE_INVALID", review=True)
            done(4)
            begin(5)
            if payload.get("encoding") != detected or payload.get("bom_hex") != bom.hex():
                raise ReaderError("PROVENANCE_OR_COVERAGE_INVALID", review=True)
            rep = {"schema": "alina.reader.representation.v0.1", "representation_id": run_id + "-R",
                   "source_version_id": run_id, "source_passport": passport,
                   "processing_plan": plan, "extraction": payload}
            done(5)
            begin(6)
            if worker_format in ("ocr-pdf","png","jpeg"):
                from .ocr import verify_ocr
                second=staging/"worker-repeat.json"
                repeated=self._run_worker(source,second,hint,worker_format)
                coverage=verify_ocr(source,payload,repeated,sha,self.max_chars)
                second.unlink()
            elif worker_format=="region-pdf":
                from .pdf_regions import verify_regions
                second=staging/"worker-repeat.json"
                repeated=self._run_worker(source,second,hint,worker_format)
                coverage=verify_regions(source,payload,repeated,sha,self.max_chars)
                second.unlink()
            elif worker_format=="mixed-pdf":
                from .pdf_mixed import verify_mixed
                second=staging/"worker-repeat.json"
                repeated=self._run_worker(source,second,hint,worker_format)
                coverage=verify_mixed(source,payload,repeated,sha,self.max_chars)
                second.unlink()
            elif format_name=="pdf":
                from .pdf_text import verify_pdf
                second = staging/"worker-repeat.json"
                repeated = self._run_worker(source, second, hint, "pdf")
                coverage = verify_pdf(source,payload,repeated,sha,self.max_chars)
                second.unlink()
            elif format_name=="docx":
                from .docx_text import verify_docx
                second=staging/"worker-repeat.json"
                repeated=self._run_worker(source,second,hint,"docx")
                coverage=verify_docx(source,payload,repeated,sha,self.max_chars)
                second.unlink()
            elif format_name=="html":
                from .html_text import verify_html
                second=staging/"worker-repeat.json"
                repeated=self._run_worker(source,second,hint,"html")
                coverage=verify_html(source,payload,repeated,sha,self.max_chars)
                second.unlink()
            elif format_name=="rtf":
                from .rtf_text import verify_rtf
                second=staging/"worker-repeat.json"
                repeated=self._run_worker(source,second,hint,"rtf")
                coverage=verify_rtf(source,payload,repeated,sha,self.max_chars)
                second.unlink()
            elif format_name=="epub":
                from .epub_text import verify_epub
                second=staging/"worker-repeat.json"
                repeated=self._run_worker(source,second,hint,"epub")
                coverage=verify_epub(source,payload,repeated,sha,self.max_chars)
                second.unlink()
            elif format_name=="xlsx":
                from .xlsx_text import verify_xlsx
                second=staging/"worker-repeat.json"
                repeated=self._run_worker(source,second,hint,"xlsx")
                coverage=verify_xlsx(source,payload,repeated,sha,self.max_chars)
                second.unlink()
            elif format_name=="pptx":
                from .pptx_text import verify_pptx
                second=staging/"worker-repeat.json"
                repeated=self._run_worker(source,second,hint,"pptx")
                coverage=verify_pptx(source,payload,repeated,sha,self.max_chars)
                second.unlink()
            elif format_name=="odt":
                from .odt_text import verify_odt
                second=staging/"worker-repeat.json"
                repeated=self._run_worker(source,second,hint,"odt")
                coverage=verify_odt(source,payload,repeated,sha,self.max_chars)
                second.unlink()
            elif format_name=="ods":
                from .ods_text import verify_ods
                second=staging/"worker-repeat.json"
                repeated=self._run_worker(source,second,hint,"ods")
                coverage=verify_ods(source,payload,repeated,sha,self.max_chars)
                second.unlink()
            elif format_name=="odp":
                from .odp_text import verify_odp
                second=staging/"worker-repeat.json"
                repeated=self._run_worker(source,second,hint,"odp")
                coverage=verify_odp(source,payload,repeated,sha,self.max_chars)
                second.unlink()
            else:
                coverage = verify_result(source, payload, sha, self.max_chars)
            rep["quality"] = coverage
            rep_digest = hashlib.sha256(canonical_bytes(rep)).hexdigest()
            done(6)
            begin(7)
            receipt = {"representation_id": rep["representation_id"], "run_id": run_id,
                       "source_sha256": sha, "representation_sha256": rep_digest,
                       "schema": rep["schema"], "gate": "READY", "commit_method": "atomic_directory_rename",
                       "scope": coverage["scope"], "created_at": utc()}
            # Internal files are not HTTP-accessible paths.
            write_json(staging / "representation.json", rep)
            write_json(staging / "receipt.json", receipt)
            worker_out.unlink()
            # Build the prospective terminal metadata separately; it becomes visible
            # only if the atomic publish succeeds. A failed commit never emits DONE.
            meta = publish_meta("DONE", "READY")
            meta["steps"] = [dict(step) for step in steps]
            meta["steps"][7]["status"] = "DONE"
            meta["trace"] = trace + [{"step_id": STEPS[7], "status": "DONE",
                                    "elapsed_ms": round((time.monotonic()-started)*1000)}]
            meta.update({"receipt": receipt, "encoding": payload["encoding"], "bytes": size,
                         "characters": coverage["characters"], "lines": coverage["lines"],
                         "blocks": len(payload["blocks"]), "coverage": coverage["page_coverage"] if worker_format in ("pdf","ocr-pdf","mixed-pdf","region-pdf","png","jpeg") else coverage["unit_coverage"] if format_name in ("docx","html","rtf","epub","xlsx","pptx","odt","ods","odp") else coverage["byte_coverage"]})
            if worker_format in ("ocr-pdf","png","jpeg"):
                meta.update(coverage_kind="ocr_candidates", pages=payload["page_count"],scope="SINGLE_USER_LOCAL_OCR_PILOT",recognition_accuracy="NOT_ASSESSED")
            elif worker_format=="region-pdf":
                meta.update(coverage_kind="region_pdf_candidates", pages=1,
                            scope="SINGLE_USER_LOCAL_PDF_REGION_PILOT", recognition_accuracy="NOT_ASSESSED",
                            knowledge_handoff="BLOCKED")
            elif worker_format=="mixed-pdf":
                meta.update(coverage_kind="mixed_pdf_candidates", pages=payload["page_count"],
                            scope="SINGLE_USER_LOCAL_MIXED_PDF_PILOT", recognition_accuracy="NOT_ASSESSED",
                            knowledge_handoff="BLOCKED")
            elif format_name=="pdf":
                meta.update(coverage_kind="pages", pages=payload["page_count"])
            elif format_name in ("docx","html","rtf","epub","xlsx","pptx","odt","ods","odp"):
                meta.update(coverage_kind="units", units=payload["unit_count"])
            write_json(staging / "run.json", meta)
            # Publish whole completed directory before returning READY.
            # fsync files + same-volume rename; no power-loss durability claim.
            os.replace(staging, final)
            with self.jobs_lock:
                self.jobs[run_id] = meta
            return meta
        except (ReaderError, OSError, ValueError, TypeError, KeyError, AttributeError) as exc:
            code = exc.code if isinstance(exc, ReaderError) else "STORE_OR_RUNTIME_ERROR"
            review = isinstance(exc, ReaderError) and exc.review
            terminal = "REVIEW_REQUIRED" if review else "BLOCKED"
            mark(active, terminal, code)
            for i in range(active+1, len(steps)):
                mark(i, "NOT_APPLICABLE", "DEPENDENCY_NOT_COMPLETED")
            meta = publish_meta(terminal, terminal, code)
            # No partial source/results are made available for failed jobs.
            # Failure evidence contains metadata only. If storage itself fails, return in memory.
            shutil.rmtree(staging, ignore_errors=True)
            try:
                final.mkdir(mode=0o700)
                write_json(final / "run.json", meta)
            except OSError:
                meta["evidence_persisted"] = False
            with self.jobs_lock:
                self.jobs[run_id] = meta
            return meta
        finally:
            shutil.rmtree(staging, ignore_errors=True)

    def metadata(self, run_id: str) -> dict | None:
        with self.jobs_lock:
            return self.jobs.get(run_id)

    def representation_bytes(self, run_id: str) -> bytes:
        meta = self.metadata(run_id)
        if not meta or meta["gate"] != "READY":
            raise ReaderError("NOT_FOUND")
        path = self.root / run_id / "representation.json"
        if path.stat().st_size > MAX_RESULT_BYTES:
            raise ReaderError("PROVENANCE_OR_COVERAGE_INVALID")
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != meta["receipt"]["representation_sha256"]:
            raise ReaderError("PROVENANCE_OR_COVERAGE_INVALID")
        return raw

    def preview(self, run_id: str, start: int, count: int = 20) -> dict:
        if start < 0 or not 1 <= count <= 20:
            raise ReaderError("INVALID_PAGE")
        rep = json.loads(self.representation_bytes(run_id))
        blocks = rep["extraction"]["blocks"]
        return {"run_id": run_id, "start": start, "total": len(blocks),
                "blocks": blocks[start:start+count]}

