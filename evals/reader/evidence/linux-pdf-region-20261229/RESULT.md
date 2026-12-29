# DR-07.02 — локальные синтетические испытания Linux

База: 0f4d30eed6cf5dfd558154db258993950b57ac3d.

Windows OWNER_REPORTED, SHA 0f4d30eed6cf5dfd558154db258993950b57ac3d, clean tree True, Python 3.12.10: reader 267/267, reporting 100/100, browser 20/20 PASS, formats 14/18 FAIL, exit 1. PDF_TEXT exact (0.658937 s); PDF_SCAN/PDF_MIXED CER 0.005235602094240838, WER 0.03125; PNG/JPEG CER 0.010471204188481676, WER 0.09375; missing reference line 6 во всех четырех. Полный JSON/GUI demo не предоставлялись; qualification NOT_PERFORMED.

- reader PDF subset: 74/74 PASS (63 прежних +11 новых); реальные PDF-объекты и рендер, распознавание mock.
- reporting subset: 4/4 PASS (2 прежних +2 новых).
- Node JS syntax PASS.
- GOLD-001 PDF_REGION: generation PASS, 42528 bytes, gate REVIEW_REQUIRED, status BLOCKED, OCR_LANGUAGE_MISSING, safe_rejection true. SHA256 f67a9d475d119354a2f06e8b614746dd131b3091e79bbc0eff6526c2590909f4. CER/WER отсутствуют.
- Windows новая ревизия, full regression, actual browser run, ручная проверка региона, реальные документы: NOT_RUN. Qualification NOT_PERFORMED.
- DR-DEF-009-01 OPEN; сравнение не ослаблено, передача в базу знаний BLOCKED.
