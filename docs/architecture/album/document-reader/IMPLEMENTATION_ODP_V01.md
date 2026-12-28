# DR-15.08 — ODP: ограниченный лексический адаптер
ID DEV-DR-15.08; требование DR-FR-15; ADR-DR-15 / уточнение DR-ADR-DEV-15H. Статус LOCAL_PASS_PENDING_WINDOWS / NOT_QUALIFIED.

## Назначение, вход и выход
Оригинальный .odp (OpenDocument Presentation ZIP, ODF 1.2–1.4) -> mimetype/manifest -> content.xml/office:presentation -> draw:page в XML-порядке, прямые text-box frame и custom-shape с текстом, абзацы/заголовки, простые вложенные списки и явные пробелы/табуляции/переносы. Локаторы slide_index/name, shape_index/name, paragraph, list_depth, member, source SHA; пустые слайды отражены в summary. Стиль, сгенерированные маркеры, мастер/макет/печатный шаблон и визуальный порядок не входят в охват. Геометрия простой фигуры инертна, выражения не вычисляются.

## Граница и ИБ
Python stdlib; без запуска Office/LibreOffice в runtime, конвертации, LLM, сети или исполнения содержимого. ZIP не распаковывается на диск; контроль raw ZIP names до OS normalization, duplicate case, symlink, encryption, max 128 entries/32 MiB expansion/4 MiB member, 100000 nodes/depth 64 per XML, 64 slides/10000 units, bounded text/list depth, existing worker timeout. MIME first/stored/uncompressed/no extra, manifest exact paths/types, UTF-8 XML, no DTD/ENTITY/processing instructions. Известные inert metadata/styles/settings/RDF/thumbnail/empty Configurations2, ограниченные inert master/handout/LO theme/empty note template. Авторские notes, images, charts, grouped/hidden shapes/slides/layers, active links/scripts, animations, embedded/unknown parts, unsupported fields/structures -> REVIEW_REQUIRED; нет частичного READY. Не полная ODF schema validation; worker не OS sandbox.

## Критерий
Checksum + repeat extraction + unit/locator structural verification; scope ODP_SLIDE_PARAGRAPH_COVERAGE_ONLY, unit_coverage=1, byte_coverage=null, visual_layout=NOT_ASSESSED, semantic_quality=NOT_ASSESSED. GOLD-001: исходный ODP, exact_text=true, 7 paragraphs, source SHA. Parent classifier требует odp_unit_gate и exact_text. HTTP preview/export существующим token/JSON; UI textContent. Повторный запуск того же адаптера не независимый oracle. ODP AVAILABLE в preflight проверяет только зависимость Python.

## Основания и альтернативы
- OASIS OpenDocument 1.4 Part 3 §§6.1, 10.2.4, 10.4.3, 16.19: https://docs.oasis-open.org/office/OpenDocument/v1.4/OpenDocument-v1.4-part3-schema.pdf
- OASIS OpenDocument 1.4 Part 2 §3.2–3.3: https://docs.oasis-open.org/office/OpenDocument/v1.4/OpenDocument-v1.4-part2-packages.pdf
- Альтернативы odfpy (более широкая объектная модель/зависимость), LibreOffice (офисный процесс с конверсией/рендерингом). Выбран ограниченный stdlib reader для прямых исходных локаторов. Уже установленные LibreOffice/python-pptx применены только для генерации синтетического smoke. 0 ₽ новых закупок.

## Испытания и ограничения
[Evidence](../../../../evals/reader/evidence/linux-odp-pilot-20261228/RESULT.md). Windows/browser/load новой ревизии NOT_RUN; независимая квалификация NOT_PERFORMED.
