# DR-15.05 — PPTX: ограниченный лексический адаптер
ID DEV-DR-15.05; требование DR-FR-15; ADR-DR-15 / уточнение DR-ADR-DEV-15E. Статус LOCAL_PASS_PENDING_WINDOWS / NOT_QUALIFIED.

## Назначение, вход и выход
Исходный .pptx (ZIP/PresentationML Transitional, UTF-8 XML) -> ppt/presentation.xml и внутренние relationships -> slide list (порядок показа из sldIdLst, не порядок ZIP) -> прямые text shapes в XML-порядке -> DrawingML paragraphs: concatenate runs, explicit breaks, newline per paragraph. Block locator: slide_index, slide_id, member, shape_index, shape_id, paragraph, char spans, source SHA; пустые слайды отражены в summary, пустые абзацы сохраняются, полностью нетекстовая книга не READY. XML-порядок фигур не равен доказанному визуальному порядку чтения. Без семантической интерпретации заголовков, маркеров и шрифтов.

## Граница и ИБ
Python stdlib, без запуска Office/LibreOffice, сети, конверсии в PDF, LLM и исполнения активного содержимого. ZIP не распаковывается на диск; контроль raw ZIP names до OS normalization, duplicate case, symlink, encryption, max 128 entries/32 MiB expansion/4 MiB member, 100000 nodes/depth 64 per XML, 64 slides/10000 paragraph units; max_chars и existing worker timeout. UTF-8, DTD/ENTITY/processing instructions запрещены. Закрытый relationship graph с проверкой типов и целевых paths; допустимый OPC ../ внутрь пакета разрешается по компонентам, выход за корень запрещён. Неучтённые части отклоняются. Мастер/макеты, темы, pres/view props, table styles, core/app properties, thumbnail и printer settings только известные inert parts, не рендерятся и не интерпретируются; шаблонный текст не входит в lexical coverage. Неподдерживаемые изображения, таблицы/диаграммы, SmartArt, группы, скрытые слайды/фигуры, заметки/комментарии, поля, hyperlinks, external rel, animation/transition, macro/OLE, active controls -> REVIEW_REQUIRED; нет частичного READY. Строковые escapes _xHHHH_ отклоняются. Не поддержаны PPT/PPTM/ODP, OOXML Strict и шифрование. Нет полной schema validation; минимальный GOLD package синтетический, открытие в Office не проверялось. Worker не является OS sandbox.

## Критерий
Checksum + repeat extraction + unit/locator structural verification; unit_coverage=1, byte_coverage=null, visual_layout=NOT_ASSESSED, semantic_quality=NOT_ASSESSED. GOLD-001: исходный PPTX, exact_text=true, 1 slide / 7 paragraphs, source SHA. Parent classifier требует pptx_unit_gate и exact_text. HTTP preview/export существующим token/JSON; UI textContent. Повторное чтение тем же адаптером не независимый oracle. Preflight PPTX AVAILABLE только dependency check.

## Основания и альтернативы
- Microsoft Learn: Structure of a PresentationML document https://learn.microsoft.com/en-us/office/open-xml/presentation/structure-of-a-presentationml-document
- Microsoft Learn: Working with presentations https://learn.microsoft.com/en-us/office/open-xml/presentation/working-with-presentations
- Microsoft Learn: Working with presentation slides https://learn.microsoft.com/en-us/office/open-xml/presentation/working-with-presentation-slides
- Альтернативы python-pptx (широкая модель, зависимость; установленная библиотека использована только в независимом генераторе smoke), LibreOffice/PowerPoint (офисный процесс, визуальная обработка, больше зависимостей). Выбран ограниченный stdlib lexical reader, 0 ₽ новых закупок. Не утверждаем полную ISO/IEC 29500 conformance.

## Испытания
[Evidence](../../../../evals/reader/evidence/linux-pptx-pilot-20261228/RESULT.md). Windows/browser/load новой ревизии NOT_RUN; независимая квалификация NOT_PERFORMED.
