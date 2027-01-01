"""ALINA LAB-01 / L01-EXP-001: pinned Cyrillic PP-OCRv5 line OCR, CPU only."""
import argparse
import csv
import hashlib
import html
import importlib.metadata as md
import io
import json
import math
import os
from pathlib import Path
import subprocess
import sys
import time
import zipfile
from datetime import datetime, timezone
from uuid import uuid4

LAB = 'ALINA LAB-01'
BRANCH = 'feature/alina-lab-01-reader-classical'
REPO = 'PaddlePaddle/cyrillic_PP-OCRv5_mobile_rec_onnx'
REV = '2cef88145434beb8afa9dd82d77d799eb1ad7b29'
WEIGHT = '5371ee1ddaa7983cc62d0818d99e982b6804638c85e4f960d59a574094e172e5'
PARENT = '832baa52e7b2ab91dd4c251eebb0134daa8ed6b62fd3fee5baa4e3485d6820aa'
MAX_FILE = 12_000_000
CRITICAL = {'MIXED', 'NUM', 'DATE', 'MATH', 'SYMBOL', 'LITERAL'}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def sha(path):
    with path.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def git(*args):
    return subprocess.check_output(['git', *args], cwd=Path(__file__).resolve().parent, text=True, timeout=15).strip()


def score(reference, actual):
    from RUN_OCR_LINE_PILOT import distance, changes
    return {'exact': reference == actual, 'cer': distance(reference, actual)/len(reference),
            'wer': distance(reference.split(), actual.split())/len(reference.split()),
            'changes': changes(reference, actual)}


def load_parent(archive, expected_sha=PARENT):
    from RUN_OCR_LINE_PILOT import CASES, FONTS
    expected = {f'{c}-{Path(f).stem}': t for c,t in CASES for f in FONTS}
    if archive.stat().st_size > 50_000_000 or sha(archive) != expected_sha:
        raise ValueError('LAB-01: parent SHA/size mismatch')
    with zipfile.ZipFile(archive) as z:
        infos = z.infolist()
        if len(infos) > 100 or sum(x.file_size for x in infos) > 80_000_000 or len({x.filename for x in infos}) != len(infos) or z.testzip() is not None:
            raise ValueError('LAB-01: invalid parent ZIP')
        data = json.loads(z.read('REPORT.json'))
        if data['stage'] != 'DR-09.12C' or data['status'] != 'FAIL_LINE_PILOT':
            raise ValueError('LAB-01: wrong parent stage')
        cases = {x['id']: x for x in data['cases']}
        small_rows = [x for x in data['rows'] if x['model'] == 'small']
        small = {x['id']: x for x in small_rows}
        if len(data['cases']) != 16 or len(small_rows) != 16 or set(cases) != set(expected) or set(small) != set(expected):
            raise ValueError('LAB-01: incomplete parent fixture set')
        result = []
        for name, ref in expected.items():
            blob = z.read('inputs/' + name + '.png')
            if cases[name]['reference'] != ref or digest(blob) != cases[name]['png_sha256']:
                raise ValueError('LAB-01: raster/reference mismatch')
            historical = small[name]['actual']
            if small[name]['exact'] != (historical == ref):
                raise ValueError('LAB-01: parent exact mismatch')
            result.append((name, ref, blob, historical))
        return result


def chars_from_yaml(raw, classes):
    import yaml
    if len(raw) > 100_000:
        raise ValueError('LAB-01: oversized YAML')
    obj = yaml.safe_load(raw)
    if obj['Global']['model_name'] != 'cyrillic_PP-OCRv5_mobile_rec' or obj['PostProcess']['name'] != 'CTCLabelDecode':
        raise ValueError('LAB-01: wrong model config')
    chars = obj['PostProcess']['character_dict']
    if not isinstance(chars, list) or not all(isinstance(x, str) and len(x) == 1 for x in chars) or len(set(chars)) != len(chars):
        raise ValueError('LAB-01: invalid dictionary')
    # PaddleOCR CTC blank at zero, optional space appended only when class count requires it.
    if ' ' not in chars and len(chars) + 2 == classes:
        chars = chars + [' ']
    if len(chars) + 1 != classes:
        raise ValueError('LAB-01: CTC dictionary/class count mismatch')
    return ['<CTC_BLANK>'] + chars


def tensor(blob, fixed_width=None):
    import cv2
    import numpy as np
    from PIL import Image
    with Image.open(io.BytesIO(blob)) as im:
        w, h = im.size
        if im.format != 'PNG' or not (0 < w <= 8192 and 0 < h <= 1024 and w*h <= 4_000_000):
            raise ValueError('LAB-01: invalid raster')
        image = cv2.cvtColor(np.asarray(im.convert('RGB')), cv2.COLOR_RGB2BGR)
    actual = math.ceil(48*w/h)
    width = fixed_width if fixed_width else max(320, actual)
    if actual > width or width > 3200:
        raise ValueError('LAB-01: width unsupported without clipping')
    resized = cv2.resize(image, (actual, 48), interpolation=cv2.INTER_LINEAR)
    result = np.zeros((1,3,48,width), dtype=np.float32)
    result[0,:,:,:actual] = (resized.astype(np.float32).transpose(2,0,1)/255-0.5)/0.5
    return result


def summarize(rows):
    if not rows:
        return {'measured': 0, 'exact': 0, 'critical_exact': 0, 'critical_total': 0, 'macro_cer': None, 'macro_wer': None}
    critical = [r for r in rows if r['critical']]
    return {'measured': len(rows), 'exact': sum(r['exact'] for r in rows), 'critical_exact': sum(r['exact'] for r in critical),
            'critical_total': len(critical), 'macro_cer': sum(r['cer'] for r in rows)/len(rows),
            'macro_wer': sum(r['wer'] for r in rows)/len(rows), 'inference_seconds': sum(r['inference_seconds'] for r in rows),
            'fixed_vs_small': [r['id'] for r in rows if r['exact'] and not r['historical_exact']],
            'regressed_vs_small': [r['id'] for r in rows if not r['exact'] and r['historical_exact']]}


def report_bundle(root, report):
    report['summary'] = summarize(report['rows'])
    (root/'REPORT.json').write_text(json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
    with (root/'REPORT.csv').open('w', encoding='utf-8-sig', newline='') as f:
        fields = ['id','reference','actual','exact','critical','cer','wer','historical_actual','historical_exact','inference_seconds','png_sha256','tensor_sha256']
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore'); writer.writeheader(); writer.writerows(report['rows'])
    summary = json.dumps(report['summary'], ensure_ascii=False, indent=2)
    lines = f'# ALINA LAB-01 — L01-EXP-001\n\nStatus: {report["status"]}\n\nKnown regression corpus; no release or qualification.\n\n{summary}\n\n{report.get("error", "")}\n'
    (root/'REPORT.md').write_text(lines, encoding='utf-8')
    (root/'REPORT.html').write_text('<!doctype html><meta charset="utf-8"><title>ALINA LAB-01</title><h1>ALINA LAB-01 — L01-EXP-001</h1><pre>'+html.escape(lines)+'</pre>', encoding='utf-8')
    files = sorted(p for p in root.rglob('*') if p.is_file())
    manifest = root/'SHA256SUMS.txt'
    manifest.write_text(''.join(f'{sha(p)}  {p.relative_to(root).as_posix()}\n' for p in files), encoding='utf-8')
    with zipfile.ZipFile(root/'REPORT_BUNDLE.zip', 'w', compression=zipfile.ZIP_DEFLATED) as z:
        for p in files+[manifest]: z.write(p, p.relative_to(root).as_posix())
    with zipfile.ZipFile(root/'REPORT_BUNDLE.zip') as z:
        if z.testzip() or any(digest(z.read(p.relative_to(root).as_posix())) != sha(p) for p in files+[manifest]):
            raise RuntimeError('LAB-01: evidence ZIP verification failed')


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--lab-root', required=True, type=Path)
    ap.add_argument('--parent', required=True, type=Path)
    ap.add_argument('--acquire', action='store_true', help='LAB-01: explicitly authorize pinned model/config download')
    args = ap.parse_args()
    root = args.lab_root.resolve()/'evidence'/('LAB-01-'+datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid4().hex[:8]); root.mkdir(parents=True, exist_ok=False)
    report = {'lab': LAB, 'experiment': 'L01-EXP-001', 'status':'BLOCKED', 'scope':'KNOWN_16_LINE_REGRESSION_NOT_HOLDOUT', 'rows':[], 'expected':16,
              'model_repo':REPO,'revision':REV,'pinned_weight_sha256':WEIGHT,'qualification':'NOT_PERFORMED','kb':'BLOCKED','energy_Wh':None,'peak_ram':None,'peak_vram':None,'llm_calls':0,'script_sha256':sha(Path(__file__))}
    try:
        report['git_sha'] = git('rev-parse','HEAD'); report['branch'] = git('branch','--show-current'); report['git_clean_before'] = not bool(git('status','--porcelain'))
        if report['branch'] != BRANCH or not report['git_clean_before']: raise ValueError('LAB-01: require clean correct branch')
        fixtures = load_parent(args.parent); report['parent_sha256'] = sha(args.parent)
        import numpy as np
        import onnxruntime as ort
        from RUN_OCR_LINE_PILOT import decode
        report['packages'] = {k: md.version(k) for k in ('onnxruntime','numpy','opencv-python-headless','Pillow','PyYAML')}
        report['python'] = sys.version; report['python_prefix'] = str(sys.prefix)
        (root/'PACKAGES.txt').write_text('\n'.join(sorted(f'{x.metadata["Name"]}=={x.version}' for x in md.distributions()))+'\n', encoding='utf-8')
        model_dir = args.lab_root.resolve()/'models'/REV; model_dir.mkdir(parents=True, exist_ok=True)
        model = model_dir/'inference.onnx'; config = model_dir/'inference.yml'
        if args.acquire:
            from SETUP_OCR_MODELS import fetch
            import requests
            with requests.Session() as session:
                session.trust_env = False
                for p, limit, pin in [(model, MAX_FILE,WEIGHT),(config,100_000,None)]:
                    if not p.exists(): fetch(session, f'https://huggingface.co/{REPO}/resolve/{REV}/{p.name}', p, limit, pin)
        if not model.is_file() or not config.is_file(): raise ValueError('LAB-01: local model/config missing; explicit --acquire required')
        if model.stat().st_size > MAX_FILE or sha(model) != WEIGHT: raise ValueError('LAB-01: model size/SHA mismatch')
        if config.stat().st_size > 100_000: raise ValueError('LAB-01: config size limit')
        raw_config = config.read_bytes(); report['config_sha256'] = digest(raw_config)
        (root/'inference.yml').write_bytes(raw_config)
        opts = ort.SessionOptions(); opts.intra_op_num_threads=2; opts.inter_op_num_threads=1
        start=time.perf_counter(); model_bytes=model.read_bytes()
        if digest(model_bytes)!=WEIGHT: raise ValueError('LAB-01: model changed')
        session=ort.InferenceSession(model_bytes,sess_options=opts,providers=['CPUExecutionProvider']); report['load_seconds']=time.perf_counter()-start
        ins,outs=session.get_inputs(),session.get_outputs()
        if session.get_providers()!=['CPUExecutionProvider'] or len(ins)!=1 or len(outs)!=1 or ins[0].shape[1:3]!=[3,48] or ins[0].type!='tensor(float)' or len(outs[0].shape)!=3 or not isinstance(outs[0].shape[-1],int): raise ValueError('LAB-01: unexpected I/O contract')
        chars=chars_from_yaml(raw_config,outs[0].shape[-1]); report['classes']=len(chars); report['dictionary_sha256']=digest(json.dumps(chars,ensure_ascii=False).encode()); report['missing_reference_characters']=sorted(set(''.join(x[1] for x in fixtures))-set(chars[1:])); report['providers']=session.get_providers(); report['input_shape']=ins[0].shape; report['output_shape']=outs[0].shape
        inputs=root/'inputs'; inputs.mkdir()
        for name,reference,blob,historical in fixtures:
            (inputs/(name+'.png')).write_bytes(blob)
            data=tensor(blob,ins[0].shape[-1] if isinstance(ins[0].shape[-1],int) else None)
            start=time.perf_counter(); out=session.run(None,{ins[0].name:data})[0]; elapsed=time.perf_counter()-start
            if out.ndim!=3 or out.shape[0]!=1 or out.shape[-1]!=len(chars) or not np.isfinite(out).all(): raise ValueError('LAB-01: invalid output')
            indices=out[0].argmax(axis=-1); actual=decode(indices,chars)
            row={'id':name,'reference':reference,'actual':actual,'critical':name.split('-')[0] in CRITICAL,'historical_actual':historical,'historical_exact':historical==reference,'inference_seconds':elapsed,'png_sha256':digest(blob),'tensor_sha256':digest(data.tobytes()),'ctc_indices':indices.tolist(),**score(reference,actual)}
            report['rows'].append(row); print(LAB,name,'EXACT' if row['exact'] else 'REVIEW_REQUIRED',flush=True)
        report['git_clean_after']=not bool(git('status','--porcelain')); report['git_sha_after']=git('rev-parse','HEAD')
        if not report['git_clean_after'] or report['git_sha_after']!=report['git_sha'] or sha(model)!=WEIGHT or sha(config)!=report['config_sha256']: raise ValueError('LAB-01: input or checkout drift')
        report['status']='COMPLETE_REVIEW_REQUIRED' if len(report['rows'])==16 else 'INCOMPLETE'
    except Exception as exc:
        report['error']=f'{type(exc).__name__}: {exc}'
    finally:
        report_bundle(root,report); print(LAB,report['status'],root,flush=True)
    return 0 if report['status']=='COMPLETE_REVIEW_REQUIRED' else 2


if __name__=='__main__': raise SystemExit(main())
