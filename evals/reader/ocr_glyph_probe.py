"""DR-09.04: isolated glyph challenger, synthetic only; no document correction."""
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
import string
import subprocess
import time
import uuid

from PIL import Image, ImageChops, ImageDraw, ImageFont, ImageFilter, ImageOps, __version__ as pillow_version

ROOT = Path(__file__).resolve().parents[2]
TARGETS = "S5$"
# Distractors are genuine alternatives, not silently mapped to a target.
ALPHABET = string.ascii_letters + string.digits + string.punctuation + (
    "АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯ"
    "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"
    "§¥€£₽№"
)
SIZE = 32
MAX_DISTANCE = 0.12
MIN_MARGIN = 0.02
PROFILES = ("PNG", "JPEG", "BLUR_SMALL")


def font_groups():
    if os.name == "nt":
        root = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
        train = [root / n for n in ("calibri.ttf", "times.ttf")]
        test = [root / n for n in ("arial.ttf", "cour.ttf")]
    else:
        root = Path("/usr/share/fonts/truetype")
        lib = root / "liberation2"
        if not lib.is_dir():
            lib = root / "liberation"
        train = [root / "noto/NotoSans-Regular.ttf", lib / "LiberationSerif-Regular.ttf"]
        test = [root / "dejavu/DejaVuSans.ttf", Path("/usr/share/fonts/opentype/urw-base35/NimbusMonoPS-Regular.otf")]
    return train, test


def fingerprint(path):
    if not path.is_file() or not 0 < path.stat().st_size <= 32 * 1024 * 1024:
        raise ValueError("font_missing_or_invalid")
    return hashlib.sha256(path.read_bytes()).hexdigest()


def validate_fonts(train, test):
    if len(train) != 2 or len(test) != 2:
        raise ValueError("font_set_incomplete")
    names = [fingerprint(p) for p in train + test]
    if len(set(names)) != 4:
        raise ValueError("font_overlap")
    return {"train": names[:2], "holdout": names[2:]}


def render(char, font, profile):
    # No path or document is accepted; generated crop is the oracle's input.
    im = Image.new("L", (96, 96), 255)
    draw = ImageDraw.Draw(im)
    l, t, r, b = draw.textbbox((0, 0), char, font=font)
    draw.text(((96-r+l)//2-l, (96-b+t)//2-t), char, font=font, fill=0)
    if profile == "PNG":
        buf = io.BytesIO()
        im.save(buf, format="PNG")
        with Image.open(buf) as decoded:
            return decoded.copy()
    if profile == "JPEG":
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=45)
        with Image.open(buf) as decoded:
            return decoded.copy()
    if profile == "BLUR_SMALL":
        return im.resize((48, 48), Image.Resampling.BILINEAR).filter(ImageFilter.GaussianBlur(0.65))
    raise ValueError("unknown_profile")


def normalize(im):
    if min(im.size) < 1 or max(im.size) > 256:
        return None
    ink = ImageOps.invert(im.convert("L"))
    bounds = ink.point(lambda p: 255 if p >= 96 else 0).getbbox()
    if bounds is None:
        return None
    glyph = ink.crop(bounds)
    if min(glyph.size) < 2:
        return None
    # Preserve aspect ratio; normalize both large and small crops.
    w, h = glyph.size
    scale = 28 / max(w, h)
    glyph = glyph.resize((max(1, round(w*scale)), max(1, round(h*scale))), Image.Resampling.LANCZOS)
    canvas = Image.new("L", (SIZE, SIZE))
    canvas.paste(glyph, ((SIZE-glyph.width)//2, (SIZE-glyph.height)//2))
    return canvas


def distance(a, b):
    histogram = ImageChops.difference(a, b).histogram()
    return sum(i*n for i, n in enumerate(histogram))/(255*SIZE*SIZE)


def fit(paths):
    out = {}
    for path in paths:
        font = ImageFont.truetype(str(path), 52)
        # Missing-glyph fallback can be identical to an unsupported symbol.
        # Keep competing classes rather than mislabeling a fallback as a target.
        for char in ALPHABET:
            crop = normalize(render(char, font, "PNG"))
            if crop is not None:
                out.setdefault(char, []).append(crop)
    if not set(TARGETS).issubset(out) or len(out) < 100:
        raise ValueError("template_set_incomplete")
    return out


def predict(im, templates):
    sample = normalize(im)
    if sample is None:
        return None, None, None
    if len(templates) < 2:
        raise ValueError("alternatives_missing")
    ranked = sorted((min(distance(sample, template) for template in group), label)
                    for label, group in templates.items())
    best, label = ranked[0]
    margin = ranked[1][0] - best
    # Compare against every class, not merely S/5/$.
    if label not in TARGETS or best > MAX_DISTANCE or margin < MIN_MARGIN:
        return None, best, margin
    return label, best, margin


def classify(expected, predicted):
    if predicted is None:
        return "REVIEW" if expected in TARGETS else "SAFE_REJECTION"
    return "CORRECT" if expected == predicted else "WRONG_ACCEPT"


def summarize(rows, holdout_count=2):
    expected = {(i, p, c) for i in range(holdout_count) for p in PROFILES for c in ALPHABET}
    ids = [(r["font_index"], r["profile"], r["expected"]) for r in rows]
    if len(ids) != len(expected) or set(ids) != expected:
        raise ValueError("matrix_incomplete")
    if any((r["predicted"] is not None and r["predicted"] not in TARGETS) or
           r["status"] != classify(r["expected"], r["predicted"]) for r in rows):
        raise ValueError("invalid_classification")
    target_total = sum(r["expected"] in TARGETS for r in rows)
    correct = sum(r["status"] == "CORRECT" for r in rows)
    wrong = sum(r["status"] == "WRONG_ACCEPT" for r in rows)
    review = sum(r["status"] == "REVIEW" for r in rows)
    safe = sum(r["status"] == "SAFE_REJECTION" for r in rows)
    return dict(total=len(rows), target_total=target_total, correct=correct, wrong_accept=wrong,
                review=review, safe_rejection=safe, coverage=correct/target_total,
                # No promotion; even perfect crops say nothing about segmentation.
                candidate_for_crop_validation=(wrong == 0 and correct == target_total))


def run_matrix():
    train, test = font_groups()
    try:
        hashes = validate_fonts(train, test)
        templates = fit(train)
    except (OSError, ValueError):
        return {"status": "BLOCKED", "reason": "font_or_template_set_unavailable"}
    rows = []
    start = time.perf_counter()
    for i, path in enumerate(test):
        try:
            font = ImageFont.truetype(str(path), 44)
        except OSError:
            return {"status": "BLOCKED", "reason": "holdout_font_unavailable"}
        for profile in PROFILES:
            for char in ALPHABET:
                im = render(char, font, profile)
                predicted, best, margin = predict(im, templates)
                rows.append(dict(font_index=i, profile=profile, expected=char, predicted=predicted,
                                 distance=None if best is None else round(best, 6),
                                 margin=None if margin is None else round(margin, 6),
                                 status=classify(char, predicted),
                                 pixel_sha256=hashlib.sha256(f"{im.mode}:{im.width}:{im.height}:".encode()+im.tobytes()).hexdigest()))
    summary = summarize(rows)
    return dict(status="CANDIDATE" if summary["candidate_for_crop_validation"] else "FAIL",
                summary=summary, rows=rows, font_hashes=hashes,
                font_names={"train":[p.name for p in train], "holdout":[p.name for p in test]},
                elapsed_s=round(time.perf_counter()-start, 3))


def git_state():
    try:
        sha=subprocess.check_output(["git","rev-parse","HEAD"], cwd=ROOT, timeout=5, text=True, stderr=subprocess.DEVNULL).strip()
        dirty=bool(subprocess.check_output(["git","status","--porcelain"],cwd=ROOT,timeout=5,text=True,stderr=subprocess.DEVNULL))
        return {"sha":sha, "clean":not dirty}
    except (OSError, subprocess.SubprocessError):
        return {"sha":None, "clean":None}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", default=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")+"-"+uuid.uuid4().hex[:8])
    args = parser.parse_args()
    if not re.fullmatch(r"[0-9]{8}T[0-9]{6}Z-[a-f0-9]{8}", args.run_id):
        raise ValueError("invalid_run_id")
    before=git_state()
    result=run_matrix()
    after=git_state()
    code=1 if result["status"]=="FAIL" else 2
    report=dict(schema="alina.reader.glyph.qa.v1",run_id=args.run_id, scope="SYNTHETIC_ISOLATED_GLYPH_ONLY",
                qualification="NOT_PERFORMED",production_promotion="NOT_PERFORMED",
                git_before=before,git_after=after,python=platform.python_version(),system=platform.system(),
                pillow=pillow_version, probe_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                thresholds={"max_distance":MAX_DISTANCE,"min_margin":MIN_MARGIN},
                exit_code=code,**result)
    out=ROOT/"data"/"reader-test-evidence"/args.run_id
    out.mkdir(parents=True,exist_ok=False)
    (out/"REPORT.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("REPORT:",result["status"],"EXIT:",code)
    if "summary" in result:
        print(json.dumps(result["summary"],ensure_ascii=True))
        for row in result["rows"]:
            if row["status"] in ("WRONG_ACCEPT","REVIEW"):
                print(row["font_index"],row["profile"],ascii(row["expected"]),ascii(row["predicted"]),row["status"])
    else:
        print("REASON:",result["reason"])
    print("LOCAL REPORT:",out/"REPORT.json")
    return code


if __name__=="__main__":
    raise SystemExit(main())
