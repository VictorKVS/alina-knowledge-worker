#!/usr/bin/env python3
"""Check all Mermaid diagrams in the ALINA album. Requires mmdc on PATH for rendering."""
import argparse
import pathlib
import re
import shutil
import subprocess
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
ALBUM = ROOT / "docs/architecture/ALINA_COMPONENT_DETAILED_MODELS_v0.4.md"

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lint-only", action="store_true", help="Static checks only, not rendering")
    parser.add_argument("--mmdc", default="mmdc", help="Path to installed Mermaid CLI")
    parser.add_argument("file", nargs="?", type=pathlib.Path, default=ALBUM)
    args = parser.parse_args()
    text = args.file.read_text(encoding="utf-8")
    blocks = list(re.finditer(r"(?m)^\s*```mermaid[ \t]*\n([\s\S]*?)^\s*```[ \t]*$", text))
    openings = len(re.findall(r"(?m)^\s*```mermaid[ \t]*$", text))
    if not blocks or len(blocks) != openings:
        raise SystemExit("FAIL: missing or unclosed Mermaid blocks")
    errors = []
    cli = shutil.which(args.mmdc)
    if not args.lint_only and not cli:
        raise SystemExit("FAIL: install a version-pinned Mermaid CLI (mmdc); lint-only is not render evidence")
    with tempfile.TemporaryDirectory() as tmp:
        for i, block in enumerate(blocks, 1):
            source = block.group(1).strip()
            line = text.count("\n", 0, block.start(1)) + 1
            label = f"diagram {i}, line {line}"
            if ";" in source:
                errors.append(f"{label}: semicolon prohibited")
            if re.search(r"<\/?[A-Za-z][^>]*>|%%\{|(?m:^[ \t]*click\s)", source):
                errors.append(f"{label}: HTML or directive prohibited")
            if not args.lint_only:
                inp = pathlib.Path(tmp) / f"{i}.mmd"
                out = inp.with_suffix(".svg")
                inp.write_text(source + "\n", encoding="utf-8")
                try:
                    result = subprocess.run([cli, "-i", str(inp), "-o", str(out)],
                                            capture_output=True, text=True, timeout=120)
                    if result.returncode or not out.is_file() or not out.stat().st_size:
                        errors.append(f"{label}: render failed: {result.stderr[-1000:]}")
                except subprocess.TimeoutExpired:
                    errors.append(f"{label}: render timeout")
    for error in errors:
        print(error)
    print(f"{len(blocks)} diagrams, {len(errors)} errors, mode={'lint-only' if args.lint_only else 'render'}")
    return int(bool(errors))

if __name__ == "__main__":
    raise SystemExit(main())
