"""DR-09.07B: single-operator desktop PDF scan review, no HTTP or KB API.

Tk UI is an optional presentation of the DR-09.07A contract. No OCR model
change; an attestation records a declaration, not measured OCR accuracy.
"""
from __future__ import annotations

import argparse
import io
import os
from pathlib import Path
import tempfile
import uuid
from .core import BAD_CONTROL, MAX_BYTES, MAX_CHARS, ReaderError
from .pdf_ocr_review import (
    LIMIT_PNG, approve, bounded, digest, prepare, require,
)
from .service import ReaderService


class ReviewSession:
    """Fresh, non-resumable in-memory review state over an existing PDF job."""

    def __init__(self, job, out):
        self.job, self.out = Path(job), Path(out)
        self.manifest = prepare(self.job, self.out)
        self.pages = self.manifest["pages"]
        self.texts = {}
        self.digital_texts = {}
        self.confirmed = {}
        self.finished = False
        for p in self.pages:
            raw = bounded(self.out / p["draft"], MAX_CHARS * 4)
            require(digest(raw) == p["draft_sha256"])
            self.texts[p["page"]] = raw.decode("utf-8")
            if "digital" in p:
                digital = bounded(self.out / p["digital"], MAX_CHARS * 4)
                require(digest(digital) == p["digital_sha256"])
                self.digital_texts[p["page"]] = digital.decode("utf-8")

    def _active(self):
        require(not self.finished and not (self.out / "approval.json").exists())

    def page_png(self, page):
        p = self.pages[page - 1] if type(page) is int and 1 <= page <= len(self.pages) else None
        require(p is not None)
        raw = bounded(self.out / p["image"], LIMIT_PNG)
        require(digest(raw) == p["image_sha256"])
        return raw

    def edit(self, page, text):
        self._active()
        require(type(page) is int and page in self.texts and isinstance(text, str))
        require(len(text) <= MAX_CHARS)
        require(sum(len(t) for n, t in self.texts.items() if n != page) + len(text) + sum(map(len, self.digital_texts.values())) <= MAX_CHARS)
        if self.texts[page] != text:
            self.texts[page] = text
            self.confirmed.pop(page, None)

    def confirm(self, page):
        self._active()
        require(type(page) is int and page in self.texts)
        text = self.texts[page]
        require(bool(text.strip()) and not BAD_CONTROL.search(text)
                and "\ufffd" not in text and "\x0c" not in text and not text.startswith("\ufeff"))
        self.page_png(page)
        self.confirmed[page] = digest(text.encode("utf-8"))

    @property
    def ready(self):
        return not self.finished and set(self.confirmed) == set(self.texts)

    def submit(self, operator):
        self._active()
        require(self.ready)
        require(isinstance(operator, str) and 0 < len(operator.strip()) <= 128 and
                not BAD_CONTROL.search(operator) and not any(c in operator for c in "\r\n"))
        for p in self.pages:
            n = p["page"]
            raw = self.texts[n].encode("utf-8")
            require(digest(raw) == self.confirmed[n])
            dest = self.out / p["review"]
            require(dest.is_file() and not dest.is_symlink())
            fd, tmp_name = tempfile.mkstemp(prefix=".edit-", dir=self.out)
            tmp = Path(tmp_name)
            try:
                with os.fdopen(fd, "wb") as stream:
                    stream.write(raw)
                    stream.flush()
                    os.fsync(stream.fileno())
                os.replace(tmp, dest)
            finally:
                tmp.unlink(missing_ok=True)
        result = approve(self.job, self.out, list(self.texts), operator,
                         expected_review_sha256=dict(self.confirmed))
        self.finished = True
        return result


def create_from_pdf(path, workspace):
    """Read a local PDF with the existing isolated Reader worker."""
    path, workspace = Path(path), Path(workspace)
    require(path.is_file() and path.suffix.lower() == ".pdf")
    require(0 < path.stat().st_size <= MAX_BYTES)
    service = ReaderService(workspace / "runs")
    with path.open("rb") as stream:
        m = service.read(stream, path.stat().st_size, ".pdf", "auto")
    require(m["gate"] == "READY" and m.get("coverage_kind") in {"ocr_candidates", "mixed_pdf_candidates", "region_pdf_candidates"})
    return service.root / m["run_id"]


def create_demo(workspace):
    """Generate an image-only two-page synthetic PDF locally, without downloads."""
    from PIL import Image, ImageDraw, ImageFont
    workspace = Path(workspace)
    workspace.mkdir(parents=True, exist_ok=True)
    target = workspace / ("demo-" + uuid.uuid4().hex + ".pdf")
    font = ImageFont.load_default(size=34)
    pages = []
    try:
        for i, lines in enumerate((
            ("ALINA synthetic page 1", "Parameter S = 4.", "Formula: S = 12 * 4 = 48."),
            ("ALINA synthetic page 2", "Fee: $ 56; X = 5 * 8.", "English: S and $ are different."),
        ), 1):
            image = Image.new("RGB", (900, 550), "white")
            pages.append(image)
            draw = ImageDraw.Draw(image)
            for n, line in enumerate(lines):
                draw.text((40, 45 + n * 68), line, font=font, fill="black")
            draw.text((40, 450), f"Page {i} / 2", font=font, fill="black")
        with target.open("xb") as stream:
            pages[0].save(stream, "PDF", save_all=True, append_images=pages[1:])
        return target
    finally:
        for image in pages:
            image.close()


def create_mixed_demo(workspace):
    """Two separate physical pages: one digital, one scan. Synthetic only."""
    from reportlab.pdfgen import canvas
    from reportlab.lib.utils import ImageReader
    from PIL import Image, ImageDraw, ImageFont
    workspace = Path(workspace)
    workspace.mkdir(parents=True, exist_ok=True)
    target = workspace / ("mixed-demo-" + uuid.uuid4().hex + ".pdf")
    out = io.BytesIO()
    c = canvas.Canvas(out, pagesize=(300, 180), invariant=1)
    c.drawString(20, 150, "ALINA digital page 1")
    c.drawString(20, 125, "Parameter S = 4.")
    c.showPage()
    with Image.new("RGB", (900, 540), "white") as image:
        draw = ImageDraw.Draw(image)
        font = ImageFont.load_default(size=34)
        for i, line in enumerate(("ALINA scan page 2", "Formula: S = 12 * 4 = 48.", "Fee: $ 56; X = 5 * 8.")):
            draw.text((40, 45 + i * 75), line, font=font, fill="black")
        c.drawImage(ImageReader(image), 0, 0, width=300, height=180)
    c.showPage()
    c.save()
    with target.open("xb") as stream:
        stream.write(out.getvalue())
    return target


def create_region_demo(workspace):
    """Single synthetic page, digital text above a separate raster."""
    from reportlab.pdfgen import canvas
    from reportlab.lib.utils import ImageReader
    from PIL import Image, ImageDraw, ImageFont
    workspace = Path(workspace)
    workspace.mkdir(parents=True, exist_ok=True)
    target = workspace / ("region-demo-" + uuid.uuid4().hex + ".pdf")
    out = io.BytesIO()
    c = canvas.Canvas(out, pagesize=(300, 300), invariant=1)
    c.drawString(20, 260, "ALINA digital text")
    c.drawString(20, 235, "Parameter S = 4.")
    with Image.new("RGB", (780, 300), "white") as image:
        draw = ImageDraw.Draw(image)
        font = ImageFont.load_default(size=34)
        for i, line in enumerate(("ALINA raster region", "Formula: S = 12 * 4 = 48.", "Fee: $ 56; X = 5 * 8.")):
            draw.text((20, 25 + i * 75), line, font=font, fill="black")
        c.drawImage(ImageReader(image), 20, 40, width=260, height=100)
    c.showPage()
    c.save()
    with target.open("xb") as stream:
        stream.write(out.getvalue())
    return target


def run_window(root, session):
    import tkinter as tk
    from tkinter import ttk, messagebox
    from PIL import Image, ImageTk

    root.title("ALINA · Сверка PDF")
    root.geometry("1250x800")
    root.minsize(800, 520)
    root.configure(background="#f3f5f8")
    style = ttk.Style(root)
    style.configure("Title.TLabel", font=("Segoe UI", 17, "bold"))
    style.configure("Muted.TLabel", foreground="#536275")
    header = ttk.Frame(root, padding=(18, 12))
    header.pack(fill="x")
    ttk.Label(header, text="Проверка распознанного PDF", style="Title.TLabel").pack(side="left")
    status = tk.StringVar()
    ttk.Label(header, textvariable=status, style="Muted.TLabel").pack(side="right")
    controls = ttk.Frame(root, padding=(18, 4))
    controls.pack(fill="x")
    page = 1
    zoom = 25
    photo = None

    panes = ttk.Panedwindow(root, orient="horizontal")
    panes.pack(fill="both", expand=True, padx=18, pady=8)
    left = ttk.Frame(panes, padding=8)
    right = ttk.Frame(panes, padding=8)
    panes.add(left, weight=1)
    panes.add(right, weight=1)
    ttk.Label(left, text="Исходная страница").pack(anchor="w", pady=(0, 6))
    image_frame = ttk.Frame(left)
    image_frame.pack(fill="both", expand=True)
    image_frame.columnconfigure(0, weight=1)
    image_frame.rowconfigure(0, weight=1)
    canvas = tk.Canvas(image_frame, bg="#e3e7ed", highlightthickness=0)
    canvas.grid(row=0, column=0, sticky="nsew")
    ybar = ttk.Scrollbar(image_frame, orient="vertical", command=canvas.yview)
    xbar = ttk.Scrollbar(image_frame, orient="horizontal", command=canvas.xview)
    ybar.grid(row=0, column=1, sticky="ns")
    xbar.grid(row=1, column=0, sticky="ew")
    canvas.configure(yscrollcommand=ybar.set, xscrollcommand=xbar.set)
    regional = bool(session.digital_texts)
    if regional:
        ttk.Label(right, text="Цифровой текст (только чтение)").pack(anchor="w")
        digital_view = tk.Text(right, wrap="word", height=5, font=("Consolas", 12), padx=10, pady=6)
        digital_view.insert("1.0", session.digital_texts[1])
        digital_view.configure(state="disabled")
        digital_view.pack(fill="x", pady=(0, 10))
    ttk.Label(right, text="Редактируемый OCR области" if regional else "Редактируемый текст").pack(anchor="w", pady=(0, 6))
    editor_frame = ttk.Frame(right)
    editor_frame.pack(fill="both", expand=True)
    editor = tk.Text(editor_frame, wrap="word", undo=True, font=("Consolas", 12), padx=10, pady=10)
    editor.pack(side="left", fill="both", expand=True)
    tbar = ttk.Scrollbar(editor_frame, orient="vertical", command=editor.yview)
    tbar.pack(side="right", fill="y")
    editor.configure(yscrollcommand=tbar.set)
    bottom = ttk.Frame(root, padding=(18, 10))
    bottom.pack(fill="x")
    ttk.Label(bottom, text="Оператор:").pack(side="left")
    operator_value = tk.StringVar()
    operator = ttk.Entry(bottom, width=22, textvariable=operator_value)
    operator.pack(side="left", padx=(6, 14))
    ttk.Label(bottom, text="Передача в базу знаний заблокирована", style="Muted.TLabel").pack(side="left")

    def refresh():
        n = len(session.pages)
        route = session.pages[page - 1].get("route", "OCR_CANDIDATE")
        route_label = {"TEXT_LAYER":"Текстовый слой", "TEXT_LAYER_PLUS_OCR_REGION":"Цифровой текст + OCR-область"}.get(route, "OCR-черновик")
        status.set(f"Страница {page} / {n} · {route_label} · Сверено {len(session.confirmed)} / {n}")
        prev.configure(state="normal" if page > 1 else "disabled")
        next_.configure(state="normal" if page < n else "disabled")
        confirm_btn.configure(text="Страница подтверждена" if page in session.confirmed else "Подтвердить страницу",
                              state="disabled" if page in session.confirmed or session.finished else "normal")
        publish.configure(state="normal" if session.ready and operator.get().strip() else "disabled")
        zoom_label.configure(text=f"{zoom}%")

    def show_image():
        nonlocal photo
        data = session.page_png(page)
        with Image.open(io.BytesIO(data)) as image:
            # At 100% show full raster pixel resolution, with both scrollbars.
            size = (max(1, image.width * zoom // 100), max(1, image.height * zoom // 100))
            require(size[0] * size[1] <= 25_000_000)
            if size != image.size:
                image = image.resize(size, Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(image)
        canvas.delete("all")
        canvas.create_image(0, 0, image=photo, anchor="nw")
        if regional:
            p = session.pages[page - 1]
            x,y,r,b = p["region_bbox_pixels"]
            canvas.create_rectangle(x*photo.width()/p["width"], y*photo.height()/p["height"],
                                    r*photo.width()/p["width"], b*photo.height()/p["height"],
                                    outline="#b45309", width=2)
        canvas.configure(scrollregion=(0, 0, photo.width(), photo.height()))
        canvas.xview_moveto(0)
        canvas.yview_moveto(0)

    def capture():
        if not session.finished:
            session.edit(page, editor.get("1.0", "end-1c"))

    def fail():
        messagebox.showerror("Сверка остановлена", "Операция отклонена. Проверьте целостность файлов и ограничения Reader.", parent=root)

    def changed(_event=None):
        if editor.edit_modified():
            editor.edit_modified(False)
            try:
                capture()
                refresh()
            except (ReaderError, OSError, ValueError, UnicodeError):
                publish.configure(state="disabled")
                fail()

    def move(delta):
        nonlocal page
        try:
            capture()
            new_page = page + delta
            if not 1 <= new_page <= len(session.pages):
                return
            # Validate before exposing the new page. Abort on integrity failures.
            session.page_png(new_page)
            page = new_page
            show_image()
            editor.delete("1.0", "end")
            editor.insert("1.0", session.texts[page])
            editor.edit_reset()
            editor.edit_modified(False)
            refresh()
        except (ReaderError, OSError, ValueError, UnicodeError, tk.TclError):
            fail()
            root.destroy()

    def magnify(delta):
        nonlocal zoom
        old = zoom
        zoom = min(150, max(25, zoom + delta))
        try:
            show_image()
            refresh()
        except (ReaderError, OSError, ValueError, tk.TclError):
            zoom = old
            fail()

    def confirm_current():
        try:
            capture()
            if messagebox.askyesno("Сверка страницы", "Вы сверили цифровой текст и ВСЮ выделенную OCR-область, включая пропущенные строки, цифры и символы?" if regional else "Вы сравнили ВСЮ страницу с текстом, включая пропущенные строки, цифры и символы?", parent=root):
                session.confirm(page)
            refresh()
        except (ReaderError, OSError, ValueError, UnicodeError):
            fail()

    def finalize():
        try:
            capture()
            if not session.ready:
                refresh()
                return
            if messagebox.askyesno("Зафиксировать сверку", "Подтвердить все страницы от имени указанного оператора? Это не выпуск в базу знаний.", parent=root):
                session.submit(operator.get())
                messagebox.showinfo("Квитанция сохранена", "HUMAN_ATTESTED. Точность OCR не оценена. Передача в базу знаний заблокирована.", parent=root)
                root.destroy()
        except (ReaderError, OSError, ValueError, KeyError, TypeError, UnicodeError):
            fail()

    prev = ttk.Button(controls, text="← Назад", command=lambda: move(-1))
    prev.pack(side="left")
    next_ = ttk.Button(controls, text="Далее →", command=lambda: move(1))
    next_.pack(side="left", padx=6)
    ttk.Button(controls, text="−", width=4, command=lambda: magnify(-25)).pack(side="left", padx=(14, 2))
    zoom_label = ttk.Label(controls)
    zoom_label.pack(side="left")
    ttk.Button(controls, text="+", width=4, command=lambda: magnify(25)).pack(side="left", padx=2)
    confirm_btn = ttk.Button(controls, command=confirm_current)
    confirm_btn.pack(side="right")
    publish = ttk.Button(bottom, text="Сохранить квитанцию сверки", command=finalize)
    publish.pack(side="right")
    operator_value.trace_add("write", lambda *_args: refresh())
    editor.insert("1.0", session.texts[page])
    editor.edit_modified(False)
    editor.bind("<<Modified>>", changed)
    show_image()
    refresh()

    def close():
        if session.finished or messagebox.askyesno("Закрыть сверку", "Неподтверждённые правки в памяти будут потеряны. Закрыть?", parent=root):
            root.destroy()

    root.protocol("WM_DELETE_WINDOW", close)


def main():
    import sys
    import threading
    import queue
    parser = argparse.ArgumentParser(description="Локальная сверка PDF OCR")
    input_group = parser.add_mutually_exclusive_group()
    input_group.add_argument("--job", type=Path)
    input_group.add_argument("--demo", action="store_true")
    input_group.add_argument("--mixed-demo", action="store_true")
    input_group.add_argument("--region-demo", action="store_true")
    parser.add_argument("--workspace", type=Path, default=Path("data/pdf-review-ui"))
    args = parser.parse_args()
    try:
        import tkinter as tk
        from tkinter import filedialog, messagebox, ttk
        root = tk.Tk()
    except (ImportError, RuntimeError, OSError) as exc:
        print("PDF_REVIEW_GUI_UNAVAILABLE", file=sys.stderr)
        return 2
    except Exception:
        print("PDF_REVIEW_GUI_UNAVAILABLE", file=sys.stderr)
        return 2
    root.withdraw()
    try:
        pdf = None if args.job or args.demo or args.mixed_demo or args.region_demo else filedialog.askopenfilename(parent=root, title="Выберите локальный PDF со сканами", filetypes=[("PDF", "*.pdf")])
        if not args.job and not args.demo and not args.mixed_demo and not args.region_demo and not pdf:
            root.destroy()
            return 0
        args.workspace.mkdir(parents=True, exist_ok=True)
        out = args.workspace / ("review-" + uuid.uuid4().hex)
        results = queue.Queue(maxsize=1)
        def worker():
            try:
                source = create_region_demo(args.workspace) if args.region_demo else create_mixed_demo(args.workspace) if args.mixed_demo else create_demo(args.workspace) if args.demo else pdf
                job = args.job or create_from_pdf(source, args.workspace)
                results.put(ReviewSession(job, out))
            except Exception:
                results.put(None)
        root.title("ALINA · Подготовка PDF")
        root.geometry("480x130")
        root.resizable(False, False)
        label = ttk.Label(root, text="Локальное чтение и подготовка страниц…", padding=20)
        label.pack()
        root.deiconify()
        root.protocol("WM_DELETE_WINDOW", lambda: None)
        threading.Thread(target=worker, daemon=False).start()
        result_code = 0
        opened_session = None
        def poll():
            nonlocal result_code, opened_session
            try:
                session = results.get_nowait()
            except queue.Empty:
                root.after(100, poll)
                return
            if session is None:
                result_code = 1
                messagebox.showerror("PDF не подготовлен", "Нужен успешно распознанный PDF со сканами в поддерживаемом профиле Reader.", parent=root)
                root.destroy()
                return
            opened_session = session
            label.destroy()
            root.resizable(True, True)
            try:
                run_window(root, session)
            except Exception:
                result_code = 1
                messagebox.showerror("Ошибка интерфейса", "Не удалось открыть страницу для сверки.", parent=root)
                root.destroy()
        root.after(100, poll)
        root.mainloop()
        if opened_session is not None and opened_session.digital_texts:
            print("PDF_REGION_REVIEW:", "HUMAN_ATTESTED" if opened_session.finished else "NOT_ATTESTED", "KB: BLOCKED")
        return result_code
    except (ReaderError, OSError, ValueError, tk.TclError):
        print("PDF_REVIEW_GUI_FAILED", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
