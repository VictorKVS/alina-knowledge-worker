# DR-08 — паспорт чтения DOCX: абзацы и простые таблицы

27.12.2026 · BOUNDED MAIN-PART PILOT / NOT_QUALIFIED. Связи: DR-01/03/08/10–13; [GOLD-001](GOLDEN_DOCUMENT_PROTOCOL.md), [DR-07](IMPLEMENTATION_PDF_TEXT_V01.md), [план библиотек](DEPENDENCY_PLAN.md).

## Бизнес-аналитик
Цель: читать оригинальный Word DOCX и сохранять взаимосвязь текста документа, строк и столбцов таблиц для будущего извлечения требований. Извлечение знаний, перевод и автоматическое создание RAG не входят в этот блок. Критерий пилота: все семь строк GOLD-001 совпадают, отдельная таблица имеет правильный порядок и координаты, неподдерживаемые структуры не выдаются за готовые.

## Системный аналитик — контракт
Вход: существующий POST /api/reader/jobs, .docx original bytes, hint auto, размер, сессия и токен. Выход READY: SHA-256 исходника, passport.format=docx, extraction.encoding=OOXML_TEXT, массив units и blocks. Unit = абзац основной части word/document.xml; включая абзацы внутри прямоугольных таблиц и пустые абзацы. Locator: part, body_index (1-based), paragraph (1-based внутри ячейки, 1 для обычного абзаца), table/row/column (1-based), style_id, heading_candidate (только конвенциональные Heading1…9), char_start/char_end_exclusive в извлечённом абзаце. Переносы/табуляция из допустимых операций, один LF по завершении абзаца; не физические байты или страницы. Порядок: тело → таблица по строкам → ячейки по столбцам → абзацы в ячейке. Многоабзацные ячейки и несколько таблиц поддержаны. Экспорт JSON сохраняет координаты; UI отображает текстовые блоки с локаторами, не эмулирует Word.
Quality: unit_coverage=1.0, byte_coverage=null, roundtrip_sha256_match=null, repeat_extraction_match=true; семантика NOT_ASSESSED. Coverage означает обработку перечисленных допустимых структур, не полноту всей информации в произвольном документе. Ошибки DOCX_INVALID, DOCX_COMPLEX_CONTENT, DOCX_TEXT_INVALID, LIMIT_EXCEEDED, EMPTY_INPUT, ENCODING_INVALID, PROVENANCE_OR_COVERAGE_INVALID. Нет частичного результата при отказе.

## Архитектор — ADR-DR-08-01
Основание: [ECMA-376 Office Open XML, части 1 и 2](https://ecma-international.org/publications-and-standards/standards/ecma-376/), [официальный обзор OOXML §5.1–5.2](https://www.ecma-international.org/wp-content/uploads/Office-Open-XML-White-Paper.pdf), [Python zipfile](https://docs.python.org/3/library/zipfile.html), [ElementTree](https://docs.python.org/3/library/xml.etree.elementtree.html). Стандарт определяет контейнер и структурное представление; реализация не сертифицирована на полное соответствие ECMA-376.
Выбран прямой ограниченный анализ ZIP/XML средствами Python: нет новых зависимостей, явный контроль структуры и отказов, сохраняются точные локаторы. Альтернативы: python-docx — удобный API для более сложной структуры, отложен до сравнения; Docling — challenger для комплексного layout. Word/LibreOffice conversion — не используется, чтобы не скрывать потери при преобразовании. Стандартная библиотека не делает парсер автоматически безопасным. Два worker с повторной сверкой, тот же алгоритм, не независимый visual oracle.
Безопасность: 50 MiB вход, 128 записей ZIP, 32 MiB заявленный expanded total, 8 MiB XML на part (дополнительное ограничение фактического чтения), 20 тыс. units, 100 столбцов, 5 млн символов, 4096 символов на блок; существующий worker JSON 48 MiB и до 300 s на каждый worker. Только ZIP store/deflate, без распаковки на диск, allowlist частей, проверка типов главной части и отношений, отказ при DTD/entity, внешних отношениях, шифровании ZIP, macros/unknown parts; игнорируем разрешённые вспомогательные metadata/styles/customXml части, не анализируем их содержание и не следуем их ссылкам. Не доказаны защита от OOM/всех ZIP/XML атак, OS sandbox, антивирус, общая квота дерева процессов или полная OPC validation; DR-21 остаётся открытым. Только локальный синтетический пилот.
Ограничения: простые прямоугольные таблицы, без merged cells, nested tables, встроенных картинок, явной нумерации, ссылок, сносок, комментариев, колонтитулов, полей, revisions. Стилевые/наследуемые списки и стили не вычисляются, номер списка может отсутствовать; style_id сохраняется как подсказка, а не утверждение о семантике. Визуальный layout/формулы/цвет/макет/пагинация не воспроизводятся. Часть обычных документов может быть отвергнута; нужен отдельный held-out корпус и расширение адаптера.

```mermaid
flowchart TD
 A[Оригинал DOCX и SHA256] --> B[ZIP и контроль пакета]
 B --> C[XML основной части]
 C --> D{Допустимые элементы?}
 D -->|Нет| E[REVIEW_REQUIRED без экспорта]
 D -->|Да| F[Абзацы и ячейки в исходном порядке]
 F --> G[Структурные локаторы + текст]
 G --> H[Повторный worker и сверка SHA]
 H --> I{Совпадение?}
 I -->|Нет| E
 I -->|Да| J[Receipt и атомарное сохранение]
 J --> K[Preview и JSON]
```

## Программист
- [docx_text.py](../../../../src/alina_reader/docx_text.py): check_header, inspect_package, safe_xml, paragraph, units_from_doc, unit_blocks, extract_docx, verify_docx.
- [service.py](../../../../src/alina_reader/service.py) и [worker.py](../../../../src/alina_reader/worker.py): dispatch DOCX и повторное извлечение; прежние TXT/PDF контракты сохранены.
- [ui.html](../../../../src/alina_reader/ui.html): загрузка, структурные локаторы, coverage label элементов.
- [test_docx.py](../../../../tests/reader/test_docx.py): 19 проверок, в том числе golden; порядок и координаты таблицы; несколько таблиц и абзацев; стиль заголовка; tabs/breaks; merged/numbering/footnote/external relation/macro/DTD/bad zip/format/limits; повторная сверка, locator tamper, HTTP и запрет без токена.

## QA и результаты
[Linux evidence](../../../../evals/reader/evidence/linux-docx-20261227/REPORT.json): чистый локальный временный snapshot b0bf18c79d9457d1a7caaa196f70dd542833a882 (не GitHub SHA). 92/92 reader, 30/30 reporting, 6/6 load PASS. 12/12 генерация, 6/12 format PASS и 6 UNSUPPORTED. DOCX 192/192 символа, 7/7 строк, SHA canonical совпал, 0.13248 s один прогон service.read. Табличные сценарии проверены отдельно, не увеличивают число форматов. 3 новых browser checks: preview, export, safe отказ сложного пакета; Chromium отсутствует, browser BLOCKED, итог REVIEW_REQUIRED/2. Windows нового профиля не испытан; независимая квалификация не выполнена.
Дополнительно при разработке вручную прочитан простой DOCX, созданный установленным python-docx, с заголовком, абзацем и 2×2 таблицей; не включён в формальное evidence, не зависимость runtime. Новых закупок 0 ₽. Далее Windows (92+30+17+6+12=157 сценариев), затем DR-09 OCR и расширение сложных DOCX отдельными задачами.

## Windows — подтверждение 27.12.2026
[Отчёт владельца](../../../../evals/reader/evidence/windows-docx-20261227/REPORT.json), SHA 363b2f7c20c2f15b6adebe6b541fa60b3563b2b8, clean до/после по отчёту, Python 3.12.10. CRC, SHA двух отчётов, манифеста, эталона и канонического UTF-8, 122 unit IDs сверены. 92/92 reader, 30/30 reporting, 17/17 browser (DOCX preview/export/complex refusal), 6/6 load, 6/12 format; 151/157 PASS, 6 UNSUPPORTED, 12/12 генерация, REVIEW_REQUIRED/2. DOCX exact 192/192, 7/7 строк, нулевые расхождения, read 0.45541 s. PDF_TEXT также exact, 0.616313 s; 5 млн символов TXT 0.661027 s. Один синтетический прогон, не SLA, не доказательство визуальной полноты, независимая квалификация и сложные документы открыты. Следующий DR-09 OCR.
