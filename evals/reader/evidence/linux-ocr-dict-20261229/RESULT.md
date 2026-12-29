# DR-09.08 — Linux targeted evidence

База 0b46ce04a0f2f623576186eab6612b4ed1651c8c.

Windows OWNER_REPORTED, SHA 0b46ce04a0f2f623576186eab6612b4ed1651c8c, clean True, Python 3.12.10: reader 290/290, reporting 102/102, browser 20/20 PASS, formats 14/19 FAIL exit 1. PDF_REGION 65488 B, read 3.128903 s, similarity 0.994764, missing reference line 6, CER 0.005235602094240838, WER 0.03125 (такие же метрики PDF_SCAN/PDF_MIXED); PNG/JPEG CER 0.010471204188481676, WER 0.09375. PDF_TEXT exact. Полное фактическое OCR-содержимое и GUI demo не предоставлялись; причина дефекта в данной ревизии не доказана.

- 16/16 reporting subset PASS (12 новых); 86/86 PDF reader subset PASS.
- 13 synthetic raster inputs generated; 52/52 BLOCKED OCR_LANGUAGE_MISSING, 0 ERROR, no CER/WER. PNG and source/pixel hashes populated for each pair.
- `tesseract --print-parameters` 5.5.0: supplied switches found; smoke on installed eng only, one English synthetic page DICT-ORDER PNG, all four variants FAIL CER 0.022727272727272728. This is not a bilingual result or evidence of causation.
- CLI help PASS. Production code unchanged; Windows new run and independent qualification NOT_RUN.
