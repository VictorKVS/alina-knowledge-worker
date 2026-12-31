# ALINA MODEL BENCHMARK — DR-09.17B / v0.1

Статус: PREPARED, Windows live NOT_RUN. Связь: [ADR](ALINA_ADR_READER_HYBRID_001.md), [дневник](09_DIARY.md). Назначение — сравнение конфигураций для выбора маршрута, не production router.

## Контракт стенда

Вход: pinned DR-09.13B archive SHA 13a1e3a81fc15f50e0468ba2a41023315c4c59859ac1c4540b366ebffe59fe53, 8 known line crops + 1 whole raster region, exact reference and coordinate provenance only in evaluator. Model selection whitelist in RUN_OCR_MODEL_ROUTER_PILOT.py, reference not included in prompts.

Алгоритм: inventory/version and idle check -> one model (explicit optional pull, estimated download budget, pinned digest check) -> 9 requests on loopback -> checkpoint raw per case -> compare digest -> unload only tested model and wait idle -> next model -> publish JSON/CSV/MD/HTML/ZIP. If unload or idle check fails, stop following inference. Missing model or failed configuration with idle confirmed does not block others. No model removal. Separate lab. Resumption requires identical scripts/inputs/model list and valid local attempt hashes/raw metrics; incomplete attempts remain as evidence. Unsigned hashes are integrity checks, not independent tamper-proof attestation.

## Scope / registry

| Configuration | Status |
|---|---|
| Qwen3-VL 8B / Qwen3-VL 4B / DeepSeek-OCR 3B / Gemma3 4B / MiniCPM-V 8B | LIVE via Ollama adapter; 45 cases total |
| Tesseract TSV words / PP-OCRv6 Small | historical DR-09.13B same source regions, not rerun or timing-comparable |
| Docling/TableFormer | adapter pending B2/B3 |
| PaddleOCR-VL | isolated runtime/model evidence pending |
| UniMERNet / formula recognition | specialized corpus/adapter pending |

Model-specific prompt (DeepSeek Free OCR.) vs generic for others: compare end-to-end config, not model-only ablation. Tokens depend on tokenizer/vision compression; model loading included in wall time. Sampled resident VRAM from /api/ps is not hardware peak. Unknown measurement N/A, not 0. No automatic release. Actual rankings only after measured evidence; diagnostic candidate if 8/8 complete exact and page raw exact, independent corpus still required. Critical rows MIXED/MATH/SYMBOL/LITERAL measured separately; ambiguity must not be silently corrected.

## Execution

RUN_ALINA_MODEL_BENCHMARK.ps1 (defaults installed models only). Optional -PullMissing -DownloadBudgetGB 25 allows downloads one by one; registry estimate, not enforced network byte limit or exact server model-store free space. If 8B baseline already installed, estimated four additional ~18.9 GB; if all missing ~25.1 GB. No paid API, no new purchases. Close other Ollama jobs before launch. No unrelated model unload. If interrupted: -Resume with printed benchmark directory and same model list/code, optional new per-invocation budget; no re-run of validated completed attempts. Failed cases may be retried on new attempt.

Outputs REPORT.json, COMPARISON.csv (semicolon, UTF-8 BOM), REPORT.md, REPORT.html (escaped raw text, no JS), SESSION.json, ENV*.json, per-model attempt and raw response JSON, SHA256SUMS.txt, REPORT_BUNDLE.zip. Bundle excludes weights. Production KB BLOCKED, qualification NOT_PERFORMED.

## Verification and further work

Linux compile; mocked five models 45 calls, sequential unload five, resume zero extra calls, missing model continued 36 calls, budget/foreign resident denial, HTML escape, bundle manifest PASS. Static PS launcher checks; actual Windows PowerShell, Ollama inference, downloads, model bytes, real VRAM/peak RAM and corpus NOT_RUN. No independent corpus or security qualification. Future: pluggable adapter contract for Docling/PaddleOCR/MER and fresh corpus including table/merged/borderless/formula; calibrate risk, energy/latency/coverage, decide router policies. Do not copy recognized text automatically to KB.

Sources: https://docs.ollama.com/faq ; https://docs.ollama.com/cli ; https://docs.ollama.com/api/generate ; candidate registry links in DR-09.17A diary.
