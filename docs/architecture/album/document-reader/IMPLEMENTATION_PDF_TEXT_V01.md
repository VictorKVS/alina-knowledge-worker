# DR-07 — паспорт реализации чтения текстового PDF

27.12.2026 · BOUNDED TEXT-LAYER PILOT / NOT_QUALIFIED. Связи: DR-01/03/07/10/11/12/13; [GOLD-001](GOLDEN_DOCUMENT_PROTOCOL.md), [DR-QA-FORMAT-001](FORMAT_TEST_PROTOCOL.md), [план библиотек](DEPENDENCY_PLAN.md). Реализация расширяет локальный reader, не заменяет архитектуру ALINA и не закрывает G1b/DR-19–24.

## Бизнес-аналитик
Цель: читать текстовый слой PDF без потери содержания эталона и связывать извлечённые сведения с физическими страницами оригинала. Если присутствует скан/форма/изображение либо пустая страница, не выдавать документ за полностью прочитанный. Путь пользователя: загрузка PDF → результат или понятная причина отказа → просмотр страницы/смещений → JSON. Не извлекаем знания, не переводим, не публикуем в БЗ.

## Системный аналитик
Вход: POST /api/reader/jobs, неизменённые байты, extension .pdf, hint auto, объявленный размер; локальная сессия и токен существующего интерфейса. Выход READY: SHA-256 исходника, passport.format=pdf, массив страниц (1-based physical number, chars, SHA-256 текста), блоки до 4096 Unicode символов с page/char_start/char_end_exclusive (не физический байтовый адрес), имя и версия парсера, качество, receipt. Страницы с текстом обрабатываются в порядке PDF page tree; порядок текста внутри — результат алгоритма pypdf, не доказанный визуальный порядок. JSON schema v0.1 расширена условными полями; TXT сохраняет прежний контракт. PDF coverage_kind=pages, quality.page_coverage=1, quality.byte_coverage=null, roundtrip_sha256_match=null. Не подменять покрытие страниц побайтовой полнотой.
Отказ: UNSUPPORTED_FORMAT (не PDF signature), ENCODING_INVALID (не auto), PDF_DEPENDENCY_MISSING, PDF_ENCRYPTED, PDF_COMPLEX_CONTENT, PDF_OCR_REQUIRED, PDF_TEXT_INVALID, PDF_INVALID, LIMIT_EXCEEDED, WORKER_TIMEOUT, PROVENANCE_OR_COVERAGE_INVALID. Все PDF-specific исключения требуют review, никакого частичного preview/export. Исходные данные выдаются только после READY по общему механизму; оригинал сохраняется локально, не отдается HTTP.

## Архитектор / ADR-DR-07-01
Выбран pypdf 6.21.4: локальный парсер, установлен в испытательном окружении, поддерживает извлечение текста страниц; точная версия в отдельном requirements/reader-pdf.txt (не обновлять глобальный Python). Альтернативы: PDFium для рендера (отложен до OCR/сравнения визуального слоя); Docling для сложной структуры (будущий challenger, дополнительные зависимости); OCR всех страниц — избыточен для текстового слоя и может внести ошибки. Официальное основание: [pypdf — Extract Text from a PDF](https://pypdf.readthedocs.io/en/latest/user/extract-text.html), разделы ограничения извлечения, память и OCR; документация не является доказательством безопасности или качества данной версии. Выбран повторный парсинг в отдельном child process и строгая проверка идентичности payload + локаторов и оригинального SHA; это проверка повторяемости одним алгоритмом, а не независимая верификация видимого содержания. Ограничения: 50 MiB вход, 300 страниц, 5 млн символов, 8 MiB decoded content/page и 32 MiB на весь документ (проверка после декодирования, не hard RSS/decompression cap), 48 MiB worker JSON; до 300 s на каждый из двух worker calls. Не обеспечены общий wall-time бюджет, sandbox, защита от OOM, антивирус, CVE/лицензионный допуск, полный egress policy; не принимать недоверенные документы в production. Нужен DR-21. Анализ не исполняет JavaScript, формы и внешние ссылки; проверка некоторых root/page keys не исчерпывает угрозы. Отклоняются шифрование, аннотации и перечисленные сложные root features, любые Do/INLINE IMAGE (изображение или форма), пустой/невалидный текст. Это сознательно консервативный режим: даже обычный PDF с логотипом/формой или пустой страницей может быть отклонён. Визуальный текст, скрытые слои, колонки, таблицы и формулы не гарантированы.

```mermaid
flowchart TD
 A[Оригинал PDF и SHA256] --> B[Проверка сигнатуры и hint]
 B --> C[Worker: PDF parse, страницы и лимиты]
 C --> D{Все страницы с допустимым текстом?}
 D -->|Нет| E[REVIEW_REQUIRED без экспорта]
 D -->|Да| F[Блоки и локаторы страниц]
 F --> G[Повторный worker]
 G --> H{Идентичность и SHA исходника?}
 H -->|Нет| E
 H -->|Да| I[Receipt, атомарное сохранение, preview JSON]
```

## Программист
- [pdf_text.py](../../../../src/alina_reader/pdf_text.py): check_header / extract_pdf / page_blocks / verify_pdf.
- [service.py](../../../../src/alina_reader/service.py): format router, получение и повторная сверка payload в worker; существующий fail-closed gate, атомарная публикация.
- [worker.py](../../../../src/alina_reader/worker.py): dispatch pdf/txt.
- [ui.html](../../../../src/alina_reader/ui.html): загрузка PDF, локатор страницы, метрика покрытия страниц и отдельное пояснение ограничений.
- [requirements](../../../../requirements/reader-pdf.txt): точная версия парсера для воспроизводимости узкого пилота.

## Испытатель
[14 новых тестов](../../../../tests/reader/test_pdf.py): точное чтение русского/английского GOLD-001; 2 страницы; blank page; scan; encrypted; invalid; hint; char/page/decoded content limits; annotation; повторное расхождение; locator tamper; HTTP upload/preview/export и отказ без токена. Плюс 3 browser checks PDF (preview, export, scan denial), пока не исполнены в Linux из-за отсутствия исполняемого Chromium.
[Полный отчёт](../../../../evals/reader/evidence/linux-pdf-20261227/REPORT.json): чистый локальный временный snapshot 51708e913e6158c970bd043b34a8b8e8723f2161 (не GitHub SHA). 73/73 reader, 30/30 reporting, 6/6 load PASS; 5/12 format PASS, 7/12 UNSUPPORTED; 12/12 генерация. PDF_TEXT: 192/192 символа, 7/7 строк, SHA canonical совпал, 0.330653 s (двойной parse + сохранение, одна повторность); PDF_SCAN: REVIEW_REQUIRED PDF_OCR_REQUIRED, safe rejection. Browser BLOCKED, итог REVIEW_REQUIRED/2. TXT load регрессия не выявлена на данном наборе, Windows NOT_RUN. Не считать 100% на синтетическом GOLD-001 гарантией реальных PDF.

## Экономика и следующее действие
0 ₽ дополнительных закупок; время/электричество пользователя не измерены. Пакеты только в QA venv. Повторить Windows -Load -Formats (73+30+14+6+12=135 сценариев), ожидаемо 7 неподдержанных вариантов; затем DR-08 DOCX, DR-09 OCR, G1b hard resource isolation и corpus/held-out.

## Windows — подтверждение 27.12.2026
[Отчёт владельца](../../../../evals/reader/evidence/windows-pdf-20261227/REPORT.json), SHA c69c212dd81198c9f6bc8caea00910705a930114, clean до/после по отчёту, Python 3.12.10, pypdf 6.21.4. Сверены CRC, SHA двух отчётов, манифеста, эталона и канонического UTF-8, 103 unit IDs. 73/73 reader, 30/30 reporting, 14/14 browser (включая PDF preview/export/scan refusal), 6/6 load, 5/12 format. Всего 128/135 PASS; 7 UNSUPPORTED, 12/12 генерация, REVIEW_REQUIRED/2. PDF_TEXT exact 192/192, 7/7 строк, нулевые расхождения, read 0.661129 s. PDF_SCAN: PDF_OCR_REQUIRED, safe rejection по отчёту. TXT 5 млн символов 0.667334 s. Это один синтетический прогон, не SLA/визуальная полнота или квалификация. Следом DR-08 DOCX, открытые ограничения PDF сохранены.
