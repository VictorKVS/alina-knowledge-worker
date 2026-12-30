# DR-09.12D — диагностика ошибок PP-OCRv6

Дата 30.12.2026. ADR: [ALINA-ADR-READER-HYBRID-001](ALINA_ADR_READER_HYBRID_001.md). DR-DEF-009-01 OPEN. Статус DIAGNOSTIC_COMPLETE, qualification NOT_PERFORMED, KB BLOCKED.

## Evidence

REPORT_BUNDLE(20261230-132451).zip из F:\ALINA-OCR-LAB\evidence\20261230T132139Z-9c829435, SHA256 832baa52e7b2ab91dd4c251eebb0134daa8ed6b62fd3fee5baa4e3485d6820aa. ZIP CRC PASS; 20/20 SHA256 manifest, 16/16 PNG SHA, 32/32 exact/CER/WER/Unicode diff independently recalculated; script SHA256 3308327d4d60be778f4a3efc5eb9df9633d169dcd2d6b213511a480a2e9a77fd verified against GitHub source with CRLF. Parent model weights/font files/tensors/actual runtime not independently verified. Tensor SHA reported; not recomputed in DR-09.12D. Synthetic only, 16 paired line crops, selected two fonts.

## Findings

Both dictionary files match byte-for-byte, SHA 2de016b31edd687acfc1bf72170f4feff9f0c4893edac87cef30b2c5a82443ec, 850 entries, no duplicates, 852 classes with blank and space per decoder; no missing reference characters. Model output pairs: 12/16 equal (8 both exact, 4 identical wrong), 4 both wrong but different. All 16 failed readings contain non-space error; digit-run list differs in all four SYMBOL readings. CER/WER independently verified: Medium 0.10578304597701149/0.3055555555555556, Small 0.09363026819923372/0.2972222222222222, 8/16 each. Sum inference 4.091746/0.610113 s. Not end-to-end.

- All MIXED: AB→АВ and C→С (Latin to Cyrillic). Also x→х, C→С in LITERAL, O→О in SYMBOL. Homoglyphs can be visually indistinguishable; specific mechanism not proved.
- All MATH: ÷→+ (48 ÷ 6 = 8 becomes 48+6=8); −→hyphen/en dash/em dash, one dropped sign (Medium Times: 5+2=–3). Spaces removed. Changes mathematical meaning.
- SYMBOL: l/I→1 or deletion; digit sequences change. Not just formatting.
- All LITERAL: spacing and homoglyph errors, instruction is literal text, no action.

## Engineering decision and next experiment

No model selected for production. Small prioritized for low-cost diagnostic A/B because observed latency is lower, not a qualification decision. DR-09.12E [RUN_OCR_PREPROCESS_AB.py](../../../../RUN_OCR_PREPROCESS_AB.py), commit 7c87aed39f4a6f9de02de72c82d2d89b6d562413: A reproduce original small output on exact 16 PNG/tensors; B1 change only right padding width to max(640, ceil(48*w/h)); B2 trim 6px vertical margins each side only if all white, original resize policy. 48 max measurements, block alternatives if baseline differs. Record raw top-two class scores per frame (not calibrated confidence), exact, CER/WER, fixed/regressed. Same diagnostic set, not new holdout; no approval even if improvement. Next independent set and standard RapidOCR integration verification; compare exact same DR-09.10 raster after detection. Candidate specialized mathematical recognition; semantic validation flags discrepancies but cannot infer intended source. For native PDF preserve codepoints via text layer and provenance where validated; scanned ambiguous glyphs must be marked for review, not silently replaced. No synthetic results extrapolated to all PDFs. No new purchases, production config or RTM changes. Compile PASS; 16 images guarded and B1 slicing checked using mock tensor; actual cv2/ORT/Windows NOT_RUN.
