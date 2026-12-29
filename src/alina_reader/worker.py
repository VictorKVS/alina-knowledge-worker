"""DR-06 worker. Child process boundary is not an OS sandbox."""
from __future__ import annotations
import json
import sys
from pathlib import Path
from .core import extract_text, ReaderError


def main():
    source, result, hint, max_chars, *formats = sys.argv[1:]
    try:
        if formats == ["pdf"]:
            from .pdf_text import extract_pdf
            payload = extract_pdf(Path(source), hint, int(max_chars))
        elif formats == ["docx"]:
            from .docx_text import extract_docx
            payload = extract_docx(Path(source), hint, int(max_chars))
        elif formats == ["html"]:
            from .html_text import extract_html
            payload = extract_html(Path(source), hint, int(max_chars))
        elif formats == ["rtf"]:
            from .rtf_text import extract_rtf
            payload = extract_rtf(Path(source), hint, int(max_chars))
        elif formats == ["epub"]:
            from .epub_text import extract_epub
            payload = extract_epub(Path(source), hint, int(max_chars))
        elif formats == ["xlsx"]:
            from .xlsx_text import extract_xlsx
            payload = extract_xlsx(Path(source), hint, int(max_chars))
        elif formats == ["pptx"]:
            from .pptx_text import extract_pptx
            payload = extract_pptx(Path(source), hint, int(max_chars))
        elif formats == ["odt"]:
            from .odt_text import extract_odt
            payload = extract_odt(Path(source), hint, int(max_chars))
        elif formats == ["ods"]:
            from .ods_text import extract_ods
            payload = extract_ods(Path(source), hint, int(max_chars))
        elif formats == ["odp"]:
            from .odp_text import extract_odp
            payload = extract_odp(Path(source), hint, int(max_chars))
        elif formats == ["region-pdf"]:
            from .pdf_regions import extract_regions
            payload = extract_regions(Path(source), hint, int(max_chars))
        elif formats == ["mixed-pdf"]:
            from .pdf_mixed import extract_mixed
            payload = extract_mixed(Path(source), hint, int(max_chars))
        elif formats in (["ocr-pdf"],["png"],["jpeg"]):
            from .ocr import extract_ocr
            payload=extract_ocr(Path(source),"pdf" if formats==["ocr-pdf"] else formats[0],hint,int(max_chars))
        elif not formats:
            payload = extract_text(Path(source), hint, int(max_chars))
        else:
            raise ReaderError("UNSUPPORTED_FORMAT")
        data = {"ok": True, "result": payload}
    except ReaderError as exc:
        data = {"ok": False, "code": exc.code, "review": exc.review}
    except Exception:
        data = {"ok": False, "code": "WORKER_FAILED", "review": False}
    Path(result).write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()

