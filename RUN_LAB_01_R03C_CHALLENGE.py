"""ALINA LAB-01 / R03-C: new synthetic challenge, frozen OCR voting policies.
New cases authored by developer, NOT independent holdout. Existing CPU runtimes only.
One degradation factor (JPEG quality 45), paired with clean image per font/text.
No model download, LLM, package install, text correction or production change.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import importlib.metadata
import io
import json
import math
import statistics
import os
from pathlib import Path
import subprocess
import sys
import time
from uuid import uuid4
import zipfile

from RUN_LAB_01_MULTI_OCR_REPLAY import decide, metric, distance
from RUN_LAB_01_PPOCRV5_CYRILLIC import (
    validate_io, validate_shape, EXPECTED_VERSIONS, PIN as V5_PIN,
    MODEL_NAME as V5_NAME, pinned_bytes, MODEL_CAP, ROOT,
)
from RUN_OCR_LINE_PILOT import render, tensor, dictionary, decode, changes
from RUN_OCR_CROSS_ENGINE import remove_line_terminator

CASES = (
    ("C01", "CYR", "Перед выдачей ключа проверьте журнал доступа.", False),
    ("C02", "CYR", "Решение принято; данные ещё не проверены.", False),
    ("C03", "MIXED_ID", "Реестр AB-921; версия 004.", True),
    ("C04", "MIXED_ID", "Реестр АВ-921; версия 004.", True),
    ("C05", "NUM", "Сумма −12 005,70 руб.; НДС 7,5%", True),
    ("C06", "DATE", "05.04.2027; 09:07; 000083", True),
    ("C07", "MATH", "7 × 8 = 56; 81 ÷ 9 = 9", True),
    ("C08", "MATH", "−12 + 5 = −7; 3² = 9", True),
    ("C09", "SYMBOL", "Интерфейс O0О; I1l; № 094; μF", True),
    ("C10", "CYR", "Вход разрешён только после сверки.", True),
    ("C11", "REPEAT", "ООО «Маяк»; 000807; масса 10,05 кг", True),
    ("C12", "LITERAL", "Сохранить: С = C; Н = H; О = O.", True),
    ("C13", "RU_EN", "Server offline; журнал доступов; status OK", False),
    ("C14", "NEGATION", "Пункт 4.2: не удалять запись 000014.", True),
)
FONT_NAMES = ("arial.ttf", "times.ttf")
CONDITIONS = ("clean", "jpeg45")
SMALL = Path(r"F:\ALINA-OCR-LAB\evidence\20261230T124240Z-1403ad1d\small\inference.onnx")
SMALL_PIN = "2a65cb1e61be839195045783d6d85413374232cbaa7c9713a0c163c0ebf76e53"
V5 = ROOT / "models" / "ppocrv5-cyrillic" / V5_NAME
TESS = Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")
TESSDATA = Path(r"F:\ALINA-DOC-READER\data\ocr-tessdata")
TESS_PINS = {
    TESS: "babb405f4366b480d02cd8ff2bac8d497170f6c1711ce6f3d5d8bf0fb7fa6ed9",
    TESSDATA/"rus.traineddata": "e16e5e036cce1d9ec2b00063cf8b54472625b9e14d893a169e2b0dedeb4df225",
    TESSDATA/"eng.traineddata": "7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2",
}
FROZEN_REPLAY_PIN = "eb08c4c117d19fa26cf3c58a030a434b6983439d2680ebb23765ed36b636fed6"
FROZEN_GATE_PIN = "c98c05d9b0b7f3d3715904f681bbf4fcf09ffdec4c2199260f53ffad4080b82c"
N = len(CASES)*len(FONT_NAMES)*len(CONDITIONS)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def file_sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def evidence_hashes():
    base = Path(__file__).parent
    files = ("RUN_LAB_01_MULTI_OCR_REPLAY.py","RUN_LAB_01_SELECTIVE_REPLAY.py",
             "RUN_LAB_01_PPOCRV5_CYRILLIC.py","RUN_OCR_LINE_PILOT.py","RUN_OCR_CROSS_ENGINE.py")
    hashes = {name: file_sha(base/name) for name in files}
    normalized = (base/files[0]).read_bytes().replace(b"\r\n",b"\n")
    gate_normalized = (base/files[1]).read_bytes().replace(b"\r\n",b"\n")
    if sha(normalized) != FROZEN_REPLAY_PIN or sha(gate_normalized) != FROZEN_GATE_PIN:
        raise ValueError("Frozen voting/gate source differs")
    return hashes


def check_assets(fonts):
    versions = {k:importlib.metadata.version(k) for k in EXPECTED_VERSIONS}
    if versions != EXPECTED_VERSIONS:
        raise ValueError(f"OCR package version mismatch: {versions}")
    paths = {SMALL:SMALL_PIN,V5:V5_PIN,**TESS_PINS}
    hashes = {}
    for p,pin in paths.items():
        if not p.is_file() or file_sha(p) != pin:
            raise ValueError(f"Missing/unpinned asset: {p}")
        hashes[str(p)] = pin
    for name,p in fonts.items():
        if not p.is_file():
            raise ValueError(f"Missing font: {name}")
    return {"versions":versions, "asset_sha256":hashes,
            "font_sha256":{n:file_sha(p) for n,p in fonts.items()},
            "source_sha256":evidence_hashes()}


def generate(root, fonts):
    from PIL import Image, ImageFont
    fixtures = []
    inputs = root/"inputs"
    inputs.mkdir()
    for font_name, font_path in fonts.items():
        font = ImageFont.truetype(str(font_path),32)
        for group, category, ref, critical in CASES:
            clean = render(ref, font)
            if clean.width > 3500 or clean.height > 300:
                raise ValueError("Fixture size limit")
            for condition in CONDITIONS:
                case_id = f"{group}-{Path(font_name).stem}-{condition}"
                jpg_hash = None
                if condition == "jpeg45":
                    buf = io.BytesIO()
                    clean.save(buf,format="JPEG",quality=45,subsampling=0,optimize=False,progressive=False)
                    binary = buf.getvalue()
                    jpg_hash = sha(binary)
                    with Image.open(io.BytesIO(binary)) as im:
                        image = im.convert("RGB")
                else:
                    image = clean
                p = inputs/(case_id+".png")
                image.save(p,format="PNG")
                fixtures.append({"id":case_id,"group":group,"category":category,"critical":critical,
                                 "reference":ref,"font":font_name,"condition":condition,
                                 "size_px":list(image.size),"pixel_sha256":sha(image.tobytes()),
                                 "png_sha256":file_sha(p),"jpeg_source_sha256":jpg_hash,
                                 "file":p.relative_to(root).as_posix()})
    return fixtures


def verify_collision(fixtures):
    # Evaluate actual image identity; never assume that a font creates collisions.
    out = []
    by = {(x["group"],x["font"],x["condition"]):x for x in fixtures}
    for font,cond in sorted({(x["font"],x["condition"]) for x in fixtures}):
        a,b = by["C03",font,cond],by["C04",font,cond]
        out.append({"a":a["id"],"b":b["id"],"distinct_reference":a["reference"] != b["reference"],
                    "same_pixels":a["size_px"] == b["size_px"] and a["pixel_sha256"] == b["pixel_sha256"]})
    return out


def result_metrics(ref, raw):
    return {"raw":raw,"exact":raw == ref,"cer":distance(ref,raw)/len(ref),
            "wer":distance(ref.split(),raw.split())/len(ref.split()),
            "changes":changes(ref,raw)}


def latency_stats(values):
    if not values:
        return None
    data = sorted(values)
    return {"n": len(data), "sum_seconds": sum(data), "p50_seconds": statistics.median(data),
            "p95_seconds_nearest_rank": data[math.ceil(0.95*len(data))-1]}


def run_paddle(root, fixtures, model, pin, cap, report, name):
    import numpy as np
    import onnxruntime as ort
    from PIL import Image
    model_bytes = pinned_bytes(model,pin,cap)
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 2
    opts.inter_op_num_threads = 1
    t = time.perf_counter()
    sess = ort.InferenceSession(model_bytes,sess_options=opts,providers=["CPUExecutionProvider"])
    entry = {"load_seconds":time.perf_counter()-t,"model_sha256":pin,"rows":{}}
    report["engines"][name] = entry
    if sess.get_providers() != ["CPUExecutionProvider"]:
        raise ValueError("Unexpected provider")
    ins,outs = sess.get_inputs(),sess.get_outputs()
    entry["io"] = {"input":[{"name":x.name,"shape":x.shape,"type":x.type} for x in ins],
                   "output":[{"name":x.name,"shape":x.shape,"type":x.type} for x in outs]}
    validate_io(ins,outs)
    raw_dict = sess.get_modelmeta().custom_metadata_map.get("character")
    if not raw_dict:
        raise ValueError("Missing embedded CTC dictionary")
    entry["dictionary_sha256"] = sha(raw_dict.encode("utf-8"))
    (root/(name+"-dictionary.txt")).write_bytes(raw_dict.encode("utf-8"))
    for f in fixtures:
        p = root/f["file"]
        if file_sha(p) != f["png_sha256"]:
            raise ValueError("PNG changed")
        t = time.perf_counter()
        with Image.open(p) as im:
            data = tensor(im.convert("RGB"))
        prep = time.perf_counter()-t
        if (data.ndim != 4 or tuple(data.shape[:3]) != (1,3,48)
                or data.dtype != np.float32 or not 1 <= data.shape[3] <= 4096
                or not np.isfinite(data).all()):
            raise ValueError("Invalid input tensor")
        validate_shape(ins[0].shape,tuple(data.shape),"Actual input")
        th = sha(data.tobytes())
        if "tensor_sha256" in f and f["tensor_sha256"] != th:
            raise ValueError("Paddle input tensors differ")
        f["tensor_sha256"] = th
        t = time.perf_counter()
        values = sess.run(None,{ins[0].name:data})[0]
        elapsed = time.perf_counter()-t
        if (values.ndim != 3 or values.shape[0] != 1 or values.shape[1] < 1
                or values.shape[2] < 3 or values.dtype != np.float32
                or not np.isfinite(values).all()):
            raise ValueError("Invalid CTC output")
        validate_shape(outs[0].shape,tuple(values.shape),"Actual output")
        chars = dictionary(raw_dict,values.shape[-1])
        actual = decode(values[0].argmax(axis=-1),chars)
        entry["rows"][f["id"]] = {**result_metrics(f["reference"],actual),
                                  "prep_seconds":prep,"inference_seconds":elapsed}
    del sess, model_bytes
    entry["inference_latency"] = latency_stats([x["inference_seconds"] for x in entry["rows"].values()])
    entry["preprocess_latency"] = latency_stats([x["prep_seconds"] for x in entry["rows"].values()])


def run_tess(root,fixtures,report):
    entry = {"rows":{}}
    report["engines"]["tess"] = entry
    env = os.environ.copy()
    env["OMP_THREAD_LIMIT"] = "2"
    for f in fixtures:
        p = root/f["file"]
        if file_sha(p) != f["png_sha256"]:
            raise ValueError("PNG changed")
        t = time.perf_counter()
        result = subprocess.run([str(TESS),str(p),"stdout","--tessdata-dir",str(TESSDATA),
                                 "-l","rus+eng","--oem","1","--psm","7"], capture_output=True,
                                check=True,timeout=30,env=env)
        elapsed = time.perf_counter()-t
        actual = remove_line_terminator(result.stdout.decode("utf-8",errors="strict"))
        entry["rows"][f["id"]] = {**result_metrics(f["reference"],actual),
                                  "subprocess_seconds":elapsed,
                                  "stderr":result.stderr.decode("utf-8",errors="replace")}
    entry["subprocess_latency"] = latency_stats([x["subprocess_seconds"] for x in entry["rows"].values()])


def aggregates(fixtures,engines):
    ids = {x["id"] for x in fixtures}
    if len(ids) != N or any(set(engines[k]["rows"]) != ids for k in ("v5","small","tess")):
        raise ValueError("Incomplete paired measurements")
    summaries = {}
    answers = {}
    categories = sorted({f["category"] for f in fixtures})
    for name, engine in engines.items():
        summaries[name] = {}
        blocks = [("all",fixtures),("clean",[f for f in fixtures if f["condition"]=="clean"]),
                  ("jpeg45",[f for f in fixtures if f["condition"]=="jpeg45"])]
        blocks.extend(("category:"+cat,[f for f in fixtures if f["category"]==cat]) for cat in categories)
        for label, block in blocks:
            rows = [engine["rows"][f["id"]] for f in block]
            summaries[name][label] = {"n":len(rows),"exact":sum(r["exact"] for r in rows),
                                      "macro_cer":sum(r["cer"] for r in rows)/len(rows),
                                      "macro_wer":sum(r["wer"] for r in rows)/len(rows)}
        pairs = {(f["group"],f["font"],f["condition"]):engine["rows"][f["id"]]["exact"] for f in fixtures}
        base_keys = sorted({(f["group"],f["font"]) for f in fixtures})
        summaries[name]["jpeg_pair_changes"] = {
            "n_pairs":len(base_keys),
            "regressed_count":sum(pairs[g,font,"clean"] and not pairs[g,font,"jpeg45"] for g,font in base_keys),
            "fixed_count":sum(not pairs[g,font,"clean"] and pairs[g,font,"jpeg45"] for g,font in base_keys),
        }
    all_correctable = []
    for f in fixtures:
        outputs = {k:engines[k]["rows"][f["id"]]["raw"] for k in ("v5","small","tess")}
        decisions = decide(outputs)  # Only raw strings; never pass the reference or ID.
        all_correctable.append(any(v == f["reference"] for v in outputs.values()))
        for key,d in decisions.items():
            row = {**d,"id":f["id"],"category":f["category"],"condition":f["condition"],"critical":f["critical"],
                   "exact":d["raw"] == f["reference"]}
            answers.setdefault(key,[]).append(row)
    policy_metrics = {}
    for key,rows in answers.items():
        policy_metrics[key] = {"all":metric(rows),"critical":metric([r for r in rows if r["critical"]]),
                               "clean":metric([r for r in rows if r["condition"]=="clean"]),
                               "jpeg45":metric([r for r in rows if r["condition"]=="jpeg45"]),
                               "by_category":{cat:metric([r for r in rows if r["category"]==cat]) for cat in categories},
                               "wrong_accepted_ids":[r["id"] for r in rows if r["accepted"] and not r["exact"]]}
    return {"engine_summary":summaries,"policy_summary":policy_metrics,"decisions":answers,
            "theoretical_oracle_union":sum(all_correctable),"n":len(fixtures)}


def finalize(root, report):
    p = root/"REPORT.json"
    with p.open("x",encoding="utf-8") as f:
        json.dump(report,f,ensure_ascii=False,indent=2)
    files = sorted(x for x in root.rglob("*") if x.is_file())
    sums = root/"SHA256SUMS.txt"
    sums.write_text("".join(f"{file_sha(p)}  {p.relative_to(root).as_posix()}\n" for p in files),encoding="ascii")
    with zipfile.ZipFile(root/"REPORT_BUNDLE.zip","x",compression=zipfile.ZIP_DEFLATED) as z:
        for p in files+[sums]:
            z.write(p,p.relative_to(root).as_posix())
    print("Evidence:",root/"REPORT_BUNDLE.zip")


def windows_fonts():
    font_dir = Path(os.environ["WINDIR"])/"Fonts"
    return {f:font_dir/f for f in FONT_NAMES}


def self_test(test_fonts):
    from tempfile import TemporaryDirectory
    assert len({x[0] for x in CASES}) == len(CASES) == 14
    assert CASES[2][2] != CASES[3][2]
    assert evidence_hashes()["RUN_LAB_01_MULTI_OCR_REPLAY.py"]
    assert latency_stats([1,2,3])["p50_seconds"] == 2 and latency_stats([1,2,3])["p95_seconds_nearest_rank"] == 3
    with TemporaryDirectory() as temp:
        root = Path(temp)
        fixtures = generate(root,test_fonts)
        assert len(fixtures) == N == 56
        assert len({x["id"] for x in fixtures}) == N
        assert sum(x["condition"] == "clean" for x in fixtures) == N//2
        assert all(file_sha(root/x["file"]) == x["png_sha256"] for x in fixtures)
        assert all(x["jpeg_source_sha256"] for x in fixtures if x["condition"] == "jpeg45")
        assert len(verify_collision(fixtures)) == 4
        # Mock exact recognition only to test complete paths; not a measured OCR result.
        mock = {k:{"rows":{f["id"]:result_metrics(f["reference"],f["reference"]) for f in fixtures}}
                for k in ("v5","small","tess")}
        result = aggregates(fixtures,mock)
        assert result["n"] == N and result["theoretical_oracle_union"] == N
        assert result["policy_summary"]["B_unanimity"]["all"]["accepted"] == N
        assert result["policy_summary"]["E_majority_candidate_gate"]["all"]["accepted"] < N
        del mock["v5"]["rows"][fixtures[0]["id"]]
        try:
            aggregates(fixtures,mock)
        except ValueError:
            pass
        else:
            raise AssertionError("Incomplete paired data accepted")
    print("SELF_TEST PASS: 14 checks; 56 real synthetic PNGs, mock OCR only")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group(required=True)
    modes.add_argument("--self-test",action="store_true")
    modes.add_argument("--plan",action="store_true")
    modes.add_argument("--run",action="store_true")
    parser.add_argument("--test-fonts",nargs=2,type=Path,help="Self-test only, substitute fonts")
    args = parser.parse_args()
    if args.self_test:
        if args.test_fonts:
            f = dict(zip(FONT_NAMES,args.test_fonts))
        elif sys.platform == "win32":
            f = windows_fonts()
        else:
            parser.error("Use --test-fonts Sans.ttf Serif.ttf for non-Windows self-test")
        self_test(f)
        return 0
    if sys.platform != "win32" or args.test_fonts:
        parser.error("Actual trial targets Windows, no substitute test fonts")
    fonts = windows_fonts()
    if args.plan:
        print(json.dumps({"stage":"LAB01-R03-C","cases":len(CASES),"n":N,
                         "engines":3,"planned_ocr_calls":3*N,"assets":check_assets(fonts),
                         "scope":"DEVELOPER_AUTHORED_NEW_CHALLENGE_NOT_INDEPENDENT_HOLDOUT",
                         "inference":"NOT_RUN","downloads":0},indent=2))
        return 0
    root = ROOT/"evidence"/("challenge-"+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")+"-"+uuid4().hex[:8])
    root.mkdir(parents=True,exist_ok=False)
    report = {"stage":"LAB01-R03-C","status":"BLOCKED","scope":"DEVELOPER_AUTHORED_NEW_CHALLENGE_NOT_INDEPENDENT_HOLDOUT",
              "created_utc":datetime.now(timezone.utc).isoformat(),"script_sha256":file_sha(Path(__file__)),
              "planned_n":N,"cases_per_group":4,"degradation":"JPEG quality 45 vs clean, decoded canonical PNG",
              "engines":{},"energy":"NOT_MEASURED","peak_ram_vram":"NOT_MEASURED",
              "network_calls_by_script":0,"llm_calls":0,"downloads":0,"installs":0,
              "os_network_isolation":"NOT_VERIFIED","qualification":"NOT_PERFORMED","production_kb":"BLOCKED"}
    start = time.perf_counter()
    try:
        report["preflight"] = check_assets(fonts)
        fixtures = generate(root,fonts)
        report["fixtures"] = fixtures
        report["collision_controls"] = verify_collision(fixtures)
        print("Fixtures:",len(fixtures),flush=True)
        for name,model,pin,cap in (("v5",V5,V5_PIN,MODEL_CAP),("small",SMALL,SMALL_PIN,32*1024**2)):
            print("Running",name,flush=True)
            run_paddle(root,fixtures,model,pin,cap,report,name)
        print("Running tess",flush=True)
        run_tess(root,fixtures,report)
        report["analysis"] = aggregates(fixtures,report["engines"])
        if any(file_sha(Path(p)) != pin for p,pin in report["preflight"]["asset_sha256"].items()):
            raise ValueError("Asset changed during run")
        report["status"] = "COMPLETE_REVIEW_REQUIRED"
        print(json.dumps({"engine_summary":{k:{kk:vv for kk,vv in v.items() if not kk.startswith("category:")} for k,v in report["analysis"]["engine_summary"].items()},
                          "policy_summary":{k:v["all"] for k,v in report["analysis"]["policy_summary"].items()},
                          "critical":{k:v["critical"] for k,v in report["analysis"]["policy_summary"].items()}},
                         ensure_ascii=False,indent=2))
    except Exception as exc:
        report["error"] = f"{type(exc).__name__}: {exc}"
        print(report["error"],flush=True)
    report["wall_seconds_excluding_report_write"] = time.perf_counter()-start
    finalize(root,report)
    print(report["status"],flush=True)
    return 0 if report["status"]=="COMPLETE_REVIEW_REQUIRED" else 1


if __name__ == "__main__":
    raise SystemExit(main())
