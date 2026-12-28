# DR-15.06 — ODT: ограниченный лексический адаптер
ID DEV-DR-15.06; требование DR-FR-15; ADR-DR-15 / уточнение DR-ADR-DEV-15F. Статус LOCAL_PASS_PENDING_WINDOWS / NOT_QUALIFIED.

## Назначение, вход и выход
Оригинальный .odt (OpenDocument Text ZIP, bounded ODF 1.2–1.4) -> mimetype/manifest -> content.xml/office:body/office:text -> прямые text:p и text:h в XML-порядке; inline span и text:s/tab/line-break. Заголовок с явным outline level 1–10. ODF §6.1.2–5: нормализация обычных XML пробелов и сохранение explicit white space. Локатор member/body_index/element/outline_level/char spans, source SHA; пустые абзацы сохраняются, полностью нетекстовый документ не READY. Визуальный порядок, стиль, пагинация и семантика заголовка не квалифицированы.

## Граница и ИБ
Python stdlib; без запуска Office/LibreOffice в runtime, конвертации, LLM, сети, макросов. ZIP не распаковывается на диск; контроль raw ZIP names до OS normalization, duplicate case, symlink, encryption, max 128 entries/32 MiB expansion/4 MiB member, 100000 nodes/depth 64 per XML, 10000 paragraph units; max_chars и existing worker timeout. MIME first/stored/uncompressed/без extra, manifest с уникальными точными путями и media types, UTF-8 XML, запрет DTD/ENTITY/processing instructions. Разрешены только content.xml, manifest/mimetype, ограниченные inert styles/meta/settings/RDF/thumbnail и известный пустой Configurations2/ каталог LibreOffice; XML метаданные не рендерятся, вложенный текст/ссылки/скрипты в них запрещены. Неизвестные/зашифрованные части, вложенные документы, изображения, таблицы, списки, секции, tracked changes, поля, hyperlinks, заметки, колонтитулы с текстом, активные скрипты -> REVIEW_REQUIRED; нет частичного READY. ODS/ODP/flat XML и защищённые документы вне этапа. Не полная schema validation или ISO/IEC 26300 conformance; worker не OS sandbox.

## Критерий
Checksum + repeat extraction + unit/locator structural verification; unit_coverage=1, byte_coverage=null, visual_layout=NOT_ASSESSED, semantic_quality=NOT_ASSESSED. GOLD-001: исходный ODT, exact_text=true, 7 paragraphs, source SHA. Parent classifier требует odt_unit_gate и exact_text. HTTP preview/export существующим token/JSON; UI textContent. Повторный запуск того же адаптера не независимый oracle. ODT AVAILABLE в preflight только проверяет зависимость Python.

## Основания и альтернативы
- OASIS OpenDocument 1.3 Part 3, §6.1.2–5: https://docs.oasis-open.org/office/OpenDocument/v1.3/OpenDocument-v1.3-part3-schema.html
- OASIS OpenDocument 1.4 Part 2, §3.2–3.3: https://docs.oasis-open.org/office/OpenDocument/v1.4/OpenDocument-v1.4-part2-packages.pdf
- OASIS OpenDocument 1.4 Part 3, §6.1.1–5: https://docs.oasis-open.org/office/OpenDocument/v1.4/OpenDocument-v1.4-part3-schema.pdf
- Альтернативы odfpy (более широкая объектная модель/дополнительная зависимость), LibreOffice (офисный процесс/конверсия и нагрузка). Выбран ограниченный stdlib reader; уже установленный LibreOffice использован только как независимый генератор синтетического smoke. 0 ₽ новых закупок.

## Испытания и ограничения
[Evidence](../../../../evals/reader/evidence/linux-odt-pilot-20261228/RESULT.md). Windows/browser/load новой ревизии NOT_RUN; независимая квалификация NOT_PERFORMED.
