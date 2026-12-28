"""Optional synthetic Chromium smoke. Run from repository root with Playwright.
No network/service/model dependency. Reports outcomes only, no session token or text.
"""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile
import threading
import time

from src.alina_reader.server import ReaderHTTPServer
from src.alina_reader.service import ReaderService


class UnexpectedUIStateError(RuntimeError):
    """The UI reached a terminal state different from the expected one."""


def expect_status(page, expected):
    terminal = page.locator('#status[data-kind="ready"], #status[data-kind="error"]')
    terminal.wait_for(state="visible", timeout=35000)
    if terminal.get_attribute("data-kind") != expected:
        raise UnexpectedUIStateError("terminal_state_mismatch")


def run(chromium, out, channel=None, on_stage=lambda _: None):
    on_stage("smoke_import")
    from playwright.sync_api import sync_playwright
    checks = {}
    started = time.monotonic()
    on_stage("server_start")
    with tempfile.TemporaryDirectory() as d:
        server = ReaderHTTPServer(0, ReaderService(Path(d)/"store"))
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            on_stage("playwright_start")
            with sync_playwright() as p:
                on_stage("browser_launch")
                browser = p.chromium.launch(executable_path=chromium, channel=channel, headless=True,
                                            args=["--no-sandbox"] if chromium else [])
                try:
                    on_stage("page_create")
                    page = browser.new_page(accept_downloads=True, viewport={"width": 1280, "height": 900})
                    remote = []
                    page.on("request", lambda r: remote.append(r.url) if not r.url.startswith(server.origin+"/") and not r.url.startswith("blob:") else None)
                    page_errors = []
                    page.on("pageerror", lambda e: page_errors.append(str(type(e).__name__)))
                    on_stage("page_navigation")
                    page.goto(server.origin+"/#token="+server.token)
                    checks["token_removed_from_address"] = "#" not in page.url
                    text = "Синтетический тест.\r\nHello!\n<img src=x onerror=alert(1)>"
                    raw = text.encode("utf-8")
                    on_stage("utf8_upload")
                    page.locator("#file").set_input_files({"name":"synthetic.txt","mimeType":"text/plain","buffer":raw})
                    page.locator("#run").click()
                    on_stage("utf8_ready")
                    expect_status(page, "ready")
                    # HTML DOM may normalize CRLF on presentation; textContent keeps actual raw.
                    checks["utf8_text_visible"] = page.locator(".block pre").first.text_content() == text
                    checks["markup_inert"] = page.locator("#preview img").count() == 0
                    checks["coverage_100"] = page.locator("#coverage").inner_text() == "100%"
                    checks["sha_matches"] = page.locator("#sha").inner_text() == hashlib.sha256(raw).hexdigest()
                    on_stage("export_download")
                    with page.expect_download() as downloaded:
                        page.locator("#export").click()
                    on_stage("export_decode")
                    exported = json.loads(Path(downloaded.value.path()).read_text(encoding="utf-8"))
                    checks["download_exact_text"] = exported["extraction"]["blocks"][0]["raw_text"] == text
                    # Second file forces explicit Windows-1251 choice and controlled retry.
                    old = "Синтетический пример № 2"
                    on_stage("cp1251_upload")
                    page.locator("#file").set_input_files({"name":"legacy.txt","mimeType":"text/plain","buffer":old.encode("cp1251")})
                    page.locator("#run").click()
                    on_stage("cp1251_review")
                    expect_status(page, "error")
                    checks["ambiguous_encoding_review"] = "Кодировка" in page.locator("#status").inner_text() and not page.locator("#results").is_visible()
                    on_stage("cp1251_retry")
                    page.select_option("#encoding", "cp1251")
                    page.locator("#run").click()
                    expect_status(page, "ready")
                    checks["cp1251_retry"] = page.locator(".block pre").first.text_content() == old
                    from evals.reader.format_probe import generate, FIXTURE
                    gold = json.loads(FIXTURE.read_text(encoding="utf-8"))["text"]
                    pdf = generate("PDF_TEXT",gold)
                    on_stage("pdf_upload")
                    page.locator("#file").set_input_files({"name":"gold.pdf","mimeType":"application/pdf","buffer":pdf})
                    page.locator("#run").click()
                    expect_status(page,"ready")
                    checks["pdf_page_preview"] = page.locator(".block pre").first.text_content()==gold and "страница 1" in page.locator(".locator").first.inner_text() and page.locator("#coverage-label").inner_text()=="Покрытие страниц"
                    on_stage("pdf_export")
                    with page.expect_download() as downloaded:
                        page.locator("#export").click()
                    exported=json.loads(Path(downloaded.value.path()).read_text(encoding="utf-8"))
                    checks["pdf_export_gate"] = exported["quality"]["page_coverage"]==1 and exported["quality"]["byte_coverage"] is None and exported["quality"]["repeat_extraction_match"] is True
                    for case,name,mime,key in [("PDF_SCAN","scan.pdf","application/pdf","pdf_scan_candidate"),("PNG","gold.png","image/png","png_candidate"),("JPEG","gold.jpg","image/jpeg","jpeg_candidate")]:
                        on_stage(key)
                        page.locator("#file").set_input_files({"name":name,"mimeType":mime,"buffer":generate(case,gold)})
                        page.locator("#run").click()
                        expect_status(page,"ready")
                        checks[key] = "OCR" in page.locator("#coverage-label").inner_text() and "не точность" in page.locator(".locator").first.inner_text() and "НЕ подтверждена" in page.locator("#info").inner_text()
                    on_stage("ocr_export")
                    with page.expect_download() as downloaded:
                        page.locator("#export").click()
                    exported=json.loads(Path(downloaded.value.path()).read_text(encoding="utf-8"))
                    checks["ocr_export_gate"] = exported["quality"]["scope"]=="OCR_CANDIDATE_ONLY" and exported["quality"]["recognition_accuracy"]=="NOT_ASSESSED" and exported["quality"]["byte_coverage"] is None
                    from evals.reader.format_probe import archive
                    import io, zipfile
                    docx=generate("DOCX",gold)
                    on_stage("docx_upload")
                    page.locator("#file").set_input_files({"name":"gold.docx","mimeType":"application/vnd.openxmlformats-officedocument.wordprocessingml.document","buffer":docx})
                    page.locator("#run").click()
                    expect_status(page,"ready")
                    checks["docx_unit_preview"] = "".join(page.locator(".block pre").all_text_contents())==gold and "элемент 1" in page.locator(".locator").first.inner_text() and page.locator("#coverage-label").inner_text()=="Покрытие элементов"
                    on_stage("docx_export")
                    with page.expect_download() as downloaded:
                        page.locator("#export").click()
                    exported=json.loads(Path(downloaded.value.path()).read_text(encoding="utf-8"))
                    checks["docx_export_gate"] = exported["quality"]["unit_coverage"]==1 and exported["quality"]["byte_coverage"] is None and exported["quality"]["repeat_extraction_match"] is True
                    on_stage("docx_complex")
                    with zipfile.ZipFile(io.BytesIO(docx)) as z:
                        files={n:z.read(n) for n in z.namelist()}
                    files["word/vbaProject.bin"]=b"synthetic"
                    page.locator("#file").set_input_files({"name":"unsupported.docx","mimeType":"application/vnd.openxmlformats-officedocument.wordprocessingml.document","buffer":archive(files)})
                    page.locator("#run").click()
                    expect_status(page,"error")
                    checks["docx_complex_refused"]="Структура DOCX" in page.locator("#status").inner_text() and not page.locator("#results").is_visible()
                    checks["no_external_requests"] = not remote
                    checks["no_page_errors"] = not page_errors
                    on_stage("page_reload")
                    page.reload()
                    checks["reload_without_token_denied"] = page.locator("#run").is_disabled()
                    result = {"scope":"SYNTHETIC_HEADLESS_CHROMIUM","browser_version":browser.version,
                              "checks":checks,"passed":sum(checks.values()),"total":len(checks),
                              "elapsed_s":round(time.monotonic()-started,3),
                              "qualification":"NOT_PERFORMED"}
                finally:
                    browser.close()
        finally:
            server.shutdown()
            server.server_close()
            thread.join(2)
    on_stage("result_write")
    if out:
        Path(out).write_text(json.dumps(result, indent=2, ensure_ascii=False)+"\n",encoding="utf-8")
    print(json.dumps(result,ensure_ascii=False))
    return 0 if all(checks.values()) else 1


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--chromium")
    parser.add_argument("--out")
    args=parser.parse_args()
    raise SystemExit(run(args.chromium,args.out))
