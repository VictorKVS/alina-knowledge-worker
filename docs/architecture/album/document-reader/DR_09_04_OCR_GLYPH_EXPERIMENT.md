# DR-09.04 — отдельное визуальное распознавание символов S, 5, $
28.12.2026 | DR-FR-09 / DR-T09A / DR-T09B | DR-ADR-DEV-09D | DR-DEF-009-01 OPEN

## Причина
Windows DR-09.03 OWNER_REPORTED A/B/C/D 5/9, 3/9, 3/9, 3/9, candidates []; коррелированные представления допускают одинаковую ошибку. Windows bc9ab9cac1afb25318de1ae3e063f15b50f2b7cc OWNER_REPORTED clean: Python 3.12.10, 218/218 reader, 65/65 reporting, 20/20 browser, 14/17 formats; ODP 1577 bytes/0.430048 s, similarity 1.0, missing lines []; OCR PDF_SCAN/PNG/JPEG FAIL, CER 0.005235602094240838, WER 0.03125, missing reference line 6. Полный архив не проверялся. Не считать низкий CER гарантией точного текста.

## Метод и граница
Challenger использует только визуальную форму изолированного глифа, без Tesseract, LLM и словаря. 166 классов: ASCII letters/digits/punctuation, русский алфавит и специальные знаки; только S/5/$ могут выдаваться как результат, иные классы — отказ. Шаблоны строятся из двух установленных шрифтов, проверочные изображения из двух других файлов (SHA-256 различны). Linux NotoSans/LiberationSerif → DejaVuSans/NimbusMonoPS; Windows Calibri/Times New Roman → Arial/Courier New; межплатформенные результаты не объединять. PNG, JPEG quality 45, downsample + blur; 996 изображений. Фиксированные пороги до испытания: расстояние ≤0.12, отрыв от второго класса ≥0.02. Ink bounding box + aspect-preserving 28px fit within 32px canvas, mean normalized absolute pixel difference, минимум по шаблонам класса. Отказ при пустом/слишком большом crop, близких классах или большой дистанции. Пороги не калибровались на holdout. Документация: Pillow ImageChops.difference (absolute pixel difference), https://pillow.readthedocs.io/en/stable/reference/ImageChops.html. Альтернативы: обучаемый CNN с отдельными train/validation/test, независимый OCR, ручная верификация. Простой дешёвый challenger выбран для измерения осуществимости, не замена OCR.

## Приёмка опыта
18 target observations; 978 non-target; 0 wrong accepts AND 18/18 correct -> CANDIDATE только для дальнейшей проверки на crop; не production promotion. REVIEW по целевому символу не является успешным чтением. Linux 5/18 target correct (S 0/6, 5 2/6, $ 3/6), 13 review, 0 wrong accept из 996 случаев, 978 safe rejection; FAIL. 8/8 новых контрактных тестов PASS. Production OCR unchanged, DR-DEF-009-01 OPEN. Windows/full-regression NOT_RUN; qualification NOT_PERFORMED. Без проверки полноты cmap шрифтов возможен glyph fallback в distractor; это ограниченный синтетический опыт, не доказательство отсутствия ошибок. Изолированные глифы не проверяют сегментацию, реальные документы, полноценные сканы, наклон, рукописи, нагрузку. Не изменять пороги по holdout, не заменять S/5/$ автоматически. Новый независимый корпус необходим для следующего метода.

## Запуск
```powershell
Set-Location "F:\ALINA-DOC-READER"
git pull --ff-only origin feature/document-reader-txt-v0.1
powershell -NoProfile -ExecutionPolicy Bypass -File .\RUN_DOCUMENT_READER.ps1 -OcrGlyph
```
Локальный REPORT.json: font hashes, pixel hashes, thresholds, probe hash, Python/Pillow/OS, git state, outcomes. Печатать только сводку и ошибочные/сомнительные synthetic glyphs; пакет пользовательских документов не нужен. При отсутствии шрифта BLOCKED, без скачивания. FAIL exit 1; CANDIDATE/BLOCKED exit 2, не production PASS. Никаких изменений рабочего OCR, 0 ₽ новых закупок, существующий Pillow.

[Локальная сводка evidence](../../../../evals/reader/evidence/linux-ocr-glyph-20261228/RESULT.json); 3.383 s на 996 наблюдений, полный отчёт локален, SHA исходного probe записан. Локальный изолированный каталог не являлся Git checkout; Windows SHA в evidence отсутствует.
