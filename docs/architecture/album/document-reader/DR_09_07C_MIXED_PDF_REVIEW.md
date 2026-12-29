# DR-09.07C — ручная сверка смешанных PDF

29.12.2026 | DR-ADR-DEV-09I | DR-FR-07 / DR-FR-09 | DR-T07A/B / DR-T09A/B | DEV-DR-09.07C | DR-DEF-009-01 OPEN

## Основание
Windows OWNER_REPORTED, SHA b62c2a49c1d079c1b4c9894f9fc8cb437012c2fc, clean tree True, Python 3.12.10: reader 257/257, reporting 100/100, browser 20/20 PASS, formats 14/18 FAIL exit 1. PDF_TEXT exact 47698 B/0.720231 s. PDF_MIXED generated 65887 B, read 3.220737 s, similarity 0.994764, missing reference line 6, CER 0.005235602094240838, WER 0.03125; same metrics PDF_SCAN 38716 B/2.874643 s. PNG/JPEG CER 0.010471204188481676, WER 0.09375, similarity 0.992126, missing line 6. Mixed OCR produced text but did not satisfy strict exact gate. Full raw report, pixel and gate detail not received; GUI demo NOT_REPORTED, qualification NOT_PERFORMED.
Источники: [DR-07.01](DR_07_01_MIXED_PDF.md), [DR-09.07A](DR_09_07_PDF_OCR_REVIEW.md), [DR-09.07B](DR_09_07B_PDF_REVIEW_UI.md), ReaderService/verify_mixed. Альтернативы: отдельная программа, коррекция только OCR-страниц, повторный OCR всего документа. Выбран reuse существующего локального review, без повторного OCR, ручная сверка всех физических страниц (цифровые тоже могут содержать визуальные пропуски); не смешивать исправления оператора с исходной репрезентацией.

## Контракт и алгоритм
1. Принимать только локальные READY OCR_CANDIDATE_ONLY (прежний профиль) или MIXED_PDF_OCR_CANDIDATE_ONLY с согласованным coverage_kind, receipt, source/representation SHA, blocked knowledge handoff, структурной сверкой verify_mixed. Уровень доверия — локальный оператор, не криптографическое удостоверение.
2. Для mixed повторно классифицировать оригинал, проверить маршрут и цифровой text SHA. Рендер всех исходных физических страниц PDFium scale 3, 10 pages, 20M pixels/page, 100M total review pixels (включая digital), 80MiB PNG/page. Не повторять OCR. При ошибке неполная папка подготовки не публикуется. Ограничения parser/decompression, wall-time и OS sandbox остаются как у CLI review; только ограниченные доверенные входы.
3. Manifest v0.2 для mixed с source_scope и per-page route, PNG/draft SHA/physical page. Pure scan schema v0.1 не меняется. UI показывает route, zoom, текст и навигацию. Оператор может исправить отдельный review любой страницы, оригинал и OCR draft остается неизменным. Изменение отзываeт подтверждение. 
4. Явное подтверждение всех физических страниц в порядке, label, проверка source/receipt/manifest/PNG/draft и SHA подтвержденного UI текста, отдельная квитанция v0.2 с route и изменениями. HUMAN_ATTESTED (декларация), не automatic PASS. recognition_accuracy NOT_ASSESSED, KB BLOCKED. Нет автоматического продвижения в RAG/KB и изменения format gate.

## Проверка на Windows
```powershell
Set-Location "F:\ALINA-DOC-READER"
git pull --ff-only origin feature/document-reader-txt-v0.1
powershell -NoProfile -ExecutionPolicy Bypass -File .\RUN_DOCUMENT_READER.ps1 -PdfMixedReviewDemo
```
Demo создает synthetic two-page PDF в data/pdf-review-ui (первая цифровая, вторая скан). Реальный OCR локального Reader, не доказательство точности. Проверьте обе страницы, исправьте ошибки при необходимости, подтвердите каждую, укажите метку оператора, сохраните квитанцию. После закрытия launcher открывает папку результатов. Пользовательские документы/квитанции не отправляются. -PdfReview поддерживает выбор local PDF в обоих узких профилях. Прежний -PdfReviewDemo не изменен. Автоматический QA: -Formats. 14/18 предыдущего результата не объявляется исправленным.

## Испытания и границы
DR-09.07C — local mixed PDF review: accept only prior valid MIXED_PDF_OCR_CANDIDATE_ONLY receipt with blocked KB, reclassify physical pages and check digital text SHA, raster all pages under review pixel limits without rerunning OCR. Mixed manifest and approval schema v0.2 with per-page source route; pure scan v0.1 unchanged. Explicit all-page human attestation, edits revoke, source/draft/PNG/manifest/text hashes; no auto release, KB BLOCKED, accuracy NOT_ASSESSED. Desktop labels page route, -PdfMixedReviewDemo generates separate text/scan pages locally. Linux targeted 63/63 PDF reader tests (53 previous +10 new; 5.058 s), real synthetic PDF raster and mock OCR, CLI help/syntax PASS. Windows new SHA, actual GUI, live OCR demo, full regression NOT_RUN. DR-DEF-009-01 OPEN.
Новые тесты: route/order, отсутствующее подтверждение, сохранение исходного draft, редактирование подтвержденной digital страницы, source/PNG/manifest tampering, отказ при измененном gate, общий pixel budget, синтетический demo. 0 ₽ новых закупок. Следом Windows demo и полный regression; следующий инженерный блок: страницы с текстом и изображениями одновременно, отделение визуального содержимого, контроль полноты; автоматическая точность OCR остается незакрытой.
