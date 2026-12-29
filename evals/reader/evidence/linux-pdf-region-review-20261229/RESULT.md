# DR-09.07D — локальные синтетические испытания Linux

База 1a2e8b4cd41c99558d7f78dfd0570142a1cc4565.

Windows OWNER_REPORTED, SHA 1a2e8b4cd41c99558d7f78dfd0570142a1cc4565, clean True, Python 3.12.10: reader 278/278, reporting 102/102, browser 20/20 PASS, formats 14/19 FAIL exit 1. PDF_REGION generation PASS 65488 B, read 3.818384 s, similarity 0.994764, missing reference line 6, CER 0.005235602094240838, WER 0.03125 (такие же метрики PDF_SCAN/PDF_MIXED); PNG/JPEG CER 0.010471204188481676, WER 0.09375. PDF_TEXT exact. Полный JSON/GUI demo не предоставлялись; причины ошибки конкретного символа именно в этом run не подтверждены.

- PDF reader subset 86/86 PASS (12 новых).
- Reporting subset 4/4 PASS.
- CLI help PASS, --region-demo присутствует.
- Реальные синтетические PDF и рендер, OCR mock; подготовка и подтверждение без повторного OCR.
- Отрицательные тесты: подмена digital/draft/PNG/manifest/geometry даже при обновлении receipt, отсутствие подтверждения, отмена подтверждения при редактировании, лимит пикселей.
- Windows новая ревизия, GUI, live OCR, полная регрессия, реальная нагрузка и квалификация: NOT_RUN.
- DR-DEF-009-01 OPEN, knowledge_handoff BLOCKED.
