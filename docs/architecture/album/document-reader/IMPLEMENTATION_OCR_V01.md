# DR-09 — локальное распознавание текста, паспорт блока v0.1
28.12.2026 · BOUNDED_SYNTHETIC / NOT_QUALIFIED
## 1. Бизнес-аналитик [BA]
Человек загружает изображение документа или PDF-скан, получает доступный для проверки текст с привязкой к исходной странице. Не надо вручную переносить текст из изображения. Нужен измеряемый результат, а не утверждение «документ прочитан» по HTTP 200. Не извлекаем знания, не переводим, не строим RAG и не обучаем модель на этом этапе.
## 2. Системный аналитик [SA]: контракт
| Поле | Контракт |
|---|---|
| Требование / связь | DR-FR-09, DR-09, DR-QA-FORMAT-001; DR-07 PDF text остается приоритетным |
| Вход | исходные PNG, JPEG, PDF-скан, max 50 МиБ (предел reader), hint=auto |
| Преобразование | PNG/JPEG единственный кадр; PDF ограниченный image-only (одна raster invocation на страницу); до 10 страниц, 20 Мп на страницу, 100 Мп суммарно |
| Выход | OCR-кандидат: исходный SHA256, версия Tesseract, языки rus+eng, упорядоченные строки, page ID, bbox pixels [left,top,right,bottom], ширина/высота растра, confidence |
| Gate | READY означает только доступность кандидата для предпросмотра/экспорта; OCR_CANDIDATE_ONLY; recognition_accuracy NOT_ASSESSED; byte coverage null; 100% page coverage не значит 100% текста |
| Отказ | отсутствующая программа/язык, повреждение, пустая страница, сложный/смешанный PDF, неподходящая кодировка, лимит, тайм-аут, нарушение повторяемости/локатора; без доступного результата |
| Локаторы | пиксели после EXIF ориентации или PDF render scale=3; не байты и не координаты исходного PDF |
| Хранение | оригинал и представление локально, атомарное опубликование после gate прежнего reader; журнал не публикует тексты/пути |
## 3. Архитектор [ARCH] — DR-ADR-DEV-09
```mermaid
flowchart TD
 A[Сигнатура и лимиты] --> B{Формат}
 B -->|PDF| C[DR-07 text-layer]
 C -->|Текст| D[Существующий PDF gate]
 C -->|PDF_OCR_REQUIRED| E[Проверка простого image-only PDF]
 B -->|PNG JPEG| F[Pillow проверка изображения]
 E --> G[PDFium raster]
 F --> H[Tesseract rus+eng локально]
 G --> H
 H --> I[TSV строки bbox confidence]
 I --> J[Повторный worker и проверка SHA/локаторов]
 J -->|PASS| K[OCR candidate ONLY]
 J -->|FAIL| L[Отказ без экспорта]
 C -->|Другой отказ| L
 E -->|Сложный| L
 H -->|Ошибка| L
```
Выбран Tesseract TSV в отдельном subprocess, Pillow для декодирования, PDFium для рендера. Альтернативы: Windows OCR (зависимость от OS), VLM (расход GPU, неоднозначное воспроизведение текста), Docling (более широкий layout, отдельное измерение). Это не сравнительный benchmark, победитель не установлен; выбор обусловлен локальным режимом и доступностью линейных координат. На данный момент не закупаем GPU/облачные API. Внешние зависимости отделены в requirements/reader-ocr.txt.
### Источники и алгоритмическое основание
- Tesseract: https://tesseract-ocr.github.io/tessdoc/Installation — установка и языки; Windows-сборку предоставляет UB Mannheim, указанная в документации.
- Tesseract usage/TSV: https://tesseract-ocr.github.io/tessdoc/Command-Line-Usage.html — PSM 6, TSV.
- Pillow: https://pillow.readthedocs.io/ — decode, EXIF orientation.
- PDFium bindings: https://pypdfium2.readthedocs.io/ — растеризация PDF.
- Метрики: расстояние редактирования (Levenshtein, 1966), CER=(S+D+I)/N символов, WER=(S+D+I)/N слов. Считаем минимальное число замен, удалений и вставок динамическим программированием. Не заменяем CER сходством SequenceMatcher. Нормализация только CR/LF и один завершающий перенос; WER — пробельная токенизация.
## 4. Программист [DEV]
src/alina_reader/ocr.py: get_engine, raster_pages, parse_tsv, recognize_image, extract_ocr, verify_ocr.
worker.py: разбор в отдельном процессе. service.py: fallback только по PDF_OCR_REQUIRED, повторный идентичный результат, хеш, последовательность, bbox, агрегаты, атомарная фиксация. UI: OCR warning, координаты, confidence (не точность). 20 s ограничение OCR на страницу; общий worker timeout по существующему контракту. Код не скачивает модели/документы.
## 5. Испытатель [QA]
12 новых детерминированных reader tests (mock для контрактов, не замена живой OCR); отдельное измерение реального Tesseract 5.5.0 eng: PNG/JPEG/PDF_SCAN — 3/3 точных синтетических результата, CER=WER=0. Этот тест напрямую вызывает адаптер, не двуязычный сервис. [Отчёт](../../../../evals/reader/evidence/OCR_ENGLISH_CONTROL.json).
Неприкосновенный GOLD-001 из 192 символов, 7 строк, 12 форматов. Для OCR PASS только при совпадении нормализованного текста, 7/7 критических строк, CER=WER=0, original SHA, OCR candidate gate. При отсутствии языков результат BLOCKED, не PASS. Отчёт включает версии, форматы, ошибки и метрики. Browser проверяет маркировку кандидата, а не точность. Windows ещё NOT_RUN.
[Linux evidence](../../../../evals/reader/evidence/linux-ocr-20261228/REPORT.json) — чистый локальный снимок d6081bd34030600a54364a4cd24ba63bd732b586; 104/104 reader +31/31 reporting +6/6 load; 6/12 format PASS, 3 BLOCKED (rus отсутствует), 3 UNSUPPORTED; browser BLOCKED (нет Chromium). Локальный SHA не равен GitHub SHA; исходники перенесены из снимка в ветку.
## 6. Ограничения и дальнейшая квалификация [SEC/QA/OWNER]
Повторное извлечение одним движком не доказывает правильность OCR; confidence не измеренная вероятность правильности. Отказ от неподдерживаемых данных безопаснее подмены. PSM6 применим к простому блоку; многоколоночность/таблицы/рукописи/схемы/сложные PDF не квалифицированы. Распознавание не проверяет достоверность документа. На текущем Linux нет rus, Chromium отсутствует. Нужны Windows evidence, настоящий корпус разрешённых документов, сравнение альтернатив, учёт SHA бинаря и traineddata, проверка лицензий/CVE, ограничение RAM/CPU и полноценный OS sandbox (не реализован), измерение производительности OCR, независимая квалификация. G1b и G2 полного scope открыты.
## 7. Запуск владельцем [OPS]
Однократно: Tesseract 5 Windows из ссылки в документации, обученные данные Russian (rus) и English (eng); проверить tesseract --version и tesseract --list-langs. Отдельное окружение Python из предыдущих прогонов. Установка python -m pip install -r requirements/reader-ocr.txt только по команде владельца. Сохранить QA зависимости Pillow, reportlab и Playwright. Далее RUN_DOCUMENT_READER.ps1 -Test -Formats -Load с прежним -PythonPath. Передать только REPORT_BUNDLE.zip, не private.log и не данные пользователя.

## Windows DR-09 — открытый дефект точности
[Windows evidence](../../../../evals/reader/evidence/windows-ocr-20261228/REPORT.json): 3/3 OCR формата дают candidate gate, но CER/WER не нулевые (одна замена S→$; строка 6). Точный исходный SHA и повторяемость не доказывают точность, production qualification NOT_PERFORMED. [Паспорт DR-09.01](DR_09_01_OCR_SYMBOL_EXPERIMENT.md).
