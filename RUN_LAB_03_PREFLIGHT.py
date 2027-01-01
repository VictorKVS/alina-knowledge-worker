# ALINA LAB-03 — Classical knowledge extraction without LLM
# L03-R01-PREFLIGHT — local pinned-source inventory; no algorithm execution.
# No Git fetch/checkout, no dependency installation, no model calls.
"""ALINA LAB-03: verify historical Git object identity, not algorithm quality."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
import time
import uuid
import zipfile
from datetime import datetime, timezone

LAB = "ALINA LAB-03"
BRANCH = "feature/alina-lab-03-knowledge-classical"
PINS = json.loads(r'''[
  {
    "id": "L03-I001",
    "repo": "alina-knowledge-worker",
    "commit": "2818716fd53265afcd6147dad95ad5f3f76ffabe",
    "path": "library/labs/2026_document_search/search.py",
    "blob": "83f2536810772e289203abb29ba3209f5424fa22",
    "sha256": "d8ac8956d922e8ee42adaf17b56604b6aa0951c1e4299adae9cc1cd55ff9db48"
  },
  {
    "id": "L03-I002",
    "repo": "alina-knowledge-worker",
    "commit": "2818716fd53265afcd6147dad95ad5f3f76ffabe",
    "path": "library/labs/2026_document_search/test_search.py",
    "blob": "c54f5a59f8bc60059421da7b0c9e6d529ea49ecc",
    "sha256": "2a92abc60be8d675b1c85b537bf757e67b108068b66aad691891db697fc776d9"
  },
  {
    "id": "L03-I003",
    "repo": "alina-knowledge-worker",
    "commit": "0d36d9fedbaee89b6b0d758c3f4a198b7d652f20",
    "path": "ak01/parser.py",
    "blob": "e89898ed5ed9c5af285c474e5f5da98c177af7f7",
    "sha256": "211089b8545c5663bb92040da1c4254355c632860264884bd47cfd9aee09c6d8"
  },
  {
    "id": "L03-I010",
    "repo": "alina-knowledge-worker",
    "commit": "0d36d9fedbaee89b6b0d758c3f4a198b7d652f20",
    "path": "ak01/contradictions.py",
    "blob": "c4107e2868e1bf29160ba90dd1c7d66e08f4a33f",
    "sha256": "b3c90e90473a84ebcd8a1be898b1feb028fc07cfffb8b3756e313c354dc8e67a"
  },
  {
    "id": "L03-I044",
    "repo": "Librarian-AI",
    "commit": "46fa2efe9d6a3bd62eb679cae4f2a4d2a0ece76f",
    "path": "core/1/entity_extractor_advanced.py",
    "blob": "c7e321ee54fa8c45d1056d4811de7db112ea9bd5",
    "sha256": "d89d07a4bb36091e00bd119c56d0d08d383dfa59cda51118abb50497562d88ff"
  },
  {
    "id": "L03-I047",
    "repo": "Librarian-AI",
    "commit": "46fa2efe9d6a3bd62eb679cae4f2a4d2a0ece76f",
    "path": "core/services/keyword_Search.py",
    "blob": "28ddf71d06db8f5fff73934b5d3b0dccc920fb6e",
    "sha256": "da4e92346014389edbc5daaccdd72070142cbbc36016cc37ca2daaca8ca1ebdb"
  },
  {
    "id": "L03-I055",
    "repo": "BOOKCRAFT-SITE",
    "commit": "cc8480e2a333304bbbc2fb129f1b3185b1132a22",
    "path": "alina_book2_contradiction_engine_mvp14b3.py",
    "blob": "7e289cd1bfa769803d914969c797e2a1dd4488c8",
    "sha256": "f0eed9fdc59c04c1d13a61d1f76e5e6abcdc96a8778ca0e9d032201457e3c38d"
  },
  {
    "id": "L03-I063",
    "repo": "ALINA-OTUS-AI-ARCHITECT-2026",
    "commit": "04fc98e00428a7eb6b2e45d97e94ed26f1183c48",
    "path": "mvp/graphrag/src/demo_grounding.py",
    "blob": "554b6af50ec9bbf03dd2758a41b69773080e11dc",
    "sha256": "56695a459833682116ed746a12b8b6558cdfa56d910b99f049e996e2465b4ed5"
  }
]''')
NAMES = sorted({p["repo"] for p in PINS})
HERE = Path(__file__).resolve().parent


def git_read(repo, *args):
    env = os.environ.copy()
    # Do not let inherited git context select a different repository.
    for key in list(env):
        if key.startswith("GIT_"):
            env.pop(key)
    env.update(GIT_NO_LAZY_FETCH="1", GIT_TERMINAL_PROMPT="0",
               GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL=os.devnull,
               GIT_OPTIONAL_LOCKS="0", GIT_NO_REPLACE_OBJECTS="1")
    cmd = ["git", "--no-optional-locks", "-c", "protocol.allow=never",
           "-c", "protocol.file.allow=never", "-C", str(repo), *args]
    try:
        p = subprocess.run(cmd, env=env, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, timeout=15, check=False)
        return p.returncode, p.stdout
    except (OSError, subprocess.TimeoutExpired):
        return 125, b""


def sha(data):
    return hashlib.sha256(data).hexdigest()


def probe(repo, pin):
    """No working-tree source read, no import; require commit:path AND bytes."""
    if not (repo / ".git").exists():
        return "NOT_A_LOCAL_GIT_WORKTREE"
    rc, actual = git_read(repo, "rev-parse", "--verify",
                          pin["commit"] + ":" + pin["path"])
    if rc:
        return "PIN_NOT_AVAILABLE_LOCALLY"
    if actual.decode("ascii", errors="replace").strip() != pin["blob"]:
        return "BLOB_MISMATCH"
    rc, data = git_read(repo, "cat-file", "blob", pin["blob"])
    if rc:
        return "BLOB_UNREADABLE"
    if sha(data) != pin["sha256"]:
        return "SHA256_MISMATCH"
    return "VERIFIED_PIN"


def candidates(roots, overrides):
    found = {name: [] for name in NAMES}
    def add(name, p):
        try:
            p = p.resolve()
            if (p / ".git").exists() and p not in found[name]:
                found[name].append(p)
        except OSError:
            pass
    add("alina-knowledge-worker", HERE)
    aliases = {"alina-knowledge-worker": {"alina-knowledge-worker","alina-doc-reader","alina-lab03-worktree","alina-lab-03-worktree","alina-lab01-worktree"}}
    for root in roots:
        try:
            entries = [root, *root.iterdir()]
        except OSError:
            continue
        for p in entries:
            for name in NAMES:
                if p.name.casefold() in aliases.get(name, {name.casefold()}):
                    add(name, p)
    for name, p in overrides:
        add(name, p)
    return found


def run(args):
    started = time.perf_counter()
    found = candidates(args.scan_root, args.repo)
    rc, branch = git_read(HERE, "branch", "--show-current")
    if rc or branch.decode(errors="replace").strip() != BRANCH:
        raise SystemExit("ALINA LAB-03: wrong branch or no worktree; nothing written.")
    rc, head = git_read(HERE, "rev-parse", "HEAD")
    if rc:
        raise SystemExit("ALINA LAB-03: cannot identify HEAD.")
    results = []
    for pin in PINS:
        attempts = [{"worktree": str(p), "status": probe(p, pin)}
                    for p in found[pin["repo"]]]
        verified = any(a["status"] == "VERIFIED_PIN" for a in attempts)
        results.append({**pin, "attempts": attempts,
                        "status": "VERIFIED_PIN" if verified else "REVIEW_REQUIRED"})
    count = sum(x["status"] == "VERIFIED_PIN" for x in results)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ") + "-" + uuid.uuid4().hex[:8]
    out = args.evidence_root.resolve() / stamp
    if out.is_relative_to(HERE):
        raise SystemExit("ALINA LAB-03: evidence must be outside repository.")
    out.mkdir(parents=True, exist_ok=False)
    report = {"laboratory": LAB, "experiment": "L03-R01-PREFLIGHT",
              "status": "PINNED_SOURCES_AVAILABLE_REVIEW_REQUIRED" if count == len(PINS)
                        else "INVENTORY_REVIEW_REQUIRED",
              "git_head": head.decode().strip(), "branch": BRANCH,
              "environment": {"python": sys.version, "platform": platform.platform()},
              "scope": "exact historical source pins; no algorithms executed; no network fetch",
              "verified": count, "total": len(PINS), "results": results,
              "elapsed_s": round(time.perf_counter()-started, 6),
              "algorithm_quality": "NOT_RUN", "energy_Wh": None,
              "energy_status": "N/A_NO_MEASUREMENT", "model_calls": 0,
              "new_purchases_rub": 0, "qualification": "NOT_PERFORMED",
              "kb_admission": "BLOCKED"}
    data = (json.dumps(report, ensure_ascii=False, indent=2)+"\n").encode("utf-8")
    (out / "REPORT.json").write_bytes(data)
    (out / "SHA256SUMS.txt").write_text(sha(data)+"  REPORT.json\n", encoding="ascii")
    bundle = out / "REPORT_BUNDLE.zip"
    with zipfile.ZipFile(bundle, "x", compression=zipfile.ZIP_DEFLATED) as z:
        for name in ("REPORT.json", "SHA256SUMS.txt"):
            z.write(out / name, name)
    print(f"{LAB} — {report['status']}: {count}/{len(PINS)}; {bundle}")
    return 0 if count == len(PINS) else 2


def repo_arg(value):
    name, sep, path = value.partition("=")
    if not sep or name not in NAMES or not path:
        raise argparse.ArgumentTypeError("use NAME=PATH with known repository name")
    return name, Path(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scan-root", type=Path, action="append", default=[])
    parser.add_argument("--repo", type=repo_arg, action="append", default=[])
    parser.add_argument("--evidence-root", type=Path, required=True)
    args = parser.parse_args()
    if not shutil.which("git"):
        parser.error("Git executable not found")
    return run(args)


if __name__ == "__main__":
    sys.exit(main())
