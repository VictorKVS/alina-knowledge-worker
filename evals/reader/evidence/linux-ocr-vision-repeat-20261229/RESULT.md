# DR-09.10 — Linux targeted evidence

Base 749c60db79fee09820d74d287d44e19cd527161a.

- 41/41 reporting subset PASS (12 new), 86/86 PDF reader subset PASS; CLI help PASS.
- 8 real synthetic raster inputs generated (2 fonts, profile and source hashes); blocked simulation 24/24: 8 OCR_LANGUAGE_MISSING, 16 BASELINE_INCOMPLETE_OR_HASH_UNVERIFIED, zero vision calls.
- Tests: exact repeat, raw discrepancies despite normalized equality, same wrong, model drift, fixture/geometry hashes, missing rows, regression, instruction-as-text, report presentation.
- No live inference, CER/WER unavailable, Windows new revision, full regression, real documents, security qualification NOT_RUN. DR-DEF-009-01 OPEN, KB BLOCKED.
