# DR-09.15B — Docling / TableFormer: проект сравнительного испытания

Статус: PROPOSED / B1 prepared. ADR: [ALINA_ADR_READER_HYBRID_001](ALINA_ADR_READER_HYBRID_001.md). Не изменяет действующую RTM или production.

## Цель и основание

DR-09.15A: простая сетка 4×4 извлечена точно, 12/16 клеток (75%) raw exact. CER 0.1049242424, критические ошибки в кодах и операторах; twin AB-007 / АВ-007 визуально идентичен. Собственная геометрия пока применима только к прямой непрерывной сетке. Требуется независимый layout/table engine для таблиц без границ, объединённых ячеек и смешанных PDF. Распознавание структуры и текста измерять раздельно.

## Источники и выбор

- https://pypi.org/project/docling/2.159.2/ — фиксированный кандидат, поддержка Python 3.12.
- https://docling-project.github.io/docling/getting_started/installation/ — Windows, PyTorch; документация не является доказательством запуска нашей конфигурации.
- https://docling-project.github.io/docling/usage/model_catalog/ — TableFormer fast/accurate CPU, layout engine отдельно.
- https://docling-project.github.io/docling/usage/advanced_options/ и https://docling-project.github.io/docling/reference/cli/ — предварительная загрузка моделей, local artifacts_path.
- https://docling-project.github.io/docling/reference/pipeline_options/ — options; external plugins/remote services off, подтвердить на установленной версии.
- https://arxiv.org/abs/2203.01017 — TableFormer, архитектурная исходная работа (источник для последующей верификации при реализации).

Альтернативы: собственная геометрия (быстро/узкий класс), Docling + TableFormer (кандидат для сложных таблиц), коммерческие облачные (не рассматриваем передачу документов), VLM (сравнить позднее). Выбор CPU first, не победитель и не выпуск.

## Последовательность B1–B4

| Этап | Действия | Критерий |
|---|---|---|
| B1 | Отдельная venv Python 3.12, pip resolver dry-run с фиксированным Docling 2.159.2, PyPI wheel metadata | Все wheels идентифицированы, lock SHA, объём и диск; ручной review ресурсов до установки |
| B2 | По проверенному плану скачать/перепроверить SHA, локально установить с no-index/require-hashes, pip check, import и CPU profile | Версии совпадают, отсутствуют неожиданные зависимости, фактический import PASS |
| B3 | Выбрать минимальные layout/table artifacts по API установленной версии, зафиксировать источник, ревизию, license, SHA; явная загрузка только разрешённых artifacts | Manifest, CPU load; offline runtime preflight, no external plugins/remote services |
| B4 | Прогон на идентичных PDF, контроль геометрии, ячеек и исходного текста; фиксированный корпус до inference | Сырые результаты и координаты, без скрытых исправлений, независимый evaluator |

## Матрица B4 (план, не выполнено)

- R1: архив DR-09.15A, table-native.pdf и table-scan.pdf (pinned SHA архив).
- R2: twin-native.pdf и twin-scan.pdf; сравнить визуальную коллизию. Дословный результат одного неоднозначного скана не является доказательством выбора исходной кодовой точки.
- R3: broken-scan.pdf; не требовать отказа всех движков, но учитывать необоснованную реконструкцию/неопределённость.
- H1: новый заранее фиксируемый набор native, scan, mixed; ровные и повёрнутые, borderless, merged headers, multi-line, empty cells, multi-page, русский/английский/числа/формулы. Не использовать H1 для настройки; объём/пороги согласовать и freeze до испытания.
- A: действующий геометрический baseline; B: Docling TableFormer fast; C: accurate при совместимости установленного пакета. Для native — OCR off, для scan — отдельно фиксированный OCR backend и язык, чтобы не смешать улучшение geometry с recognition. Сначала подтвердить фактический API и результаты B3.

Метрики: table detection match/IoU; row/col count, ordered cell mapping, rowspan/colspan exact, structure TEDS или GriTS после выбора реализации, cell exact/CER, критические значения отдельно; false accept, coverage/review, timing cold/warm, peak RAM/CPU/диск. Нулевой знаменатель N/A. Не принимать результаты автоматически. Предварительный gate для синтетических простых таблиц: structure exact, raw exact 16/16 для однозначных проверок, явная ambiguity/review для доказанного конфликта (не считать такую ячейку автоматически точной). Порог для реального корпуса не утверждён.

## ИБ и экономика

B1 делает публичные сетевые запросы PyPI и pip resolver; dry-run может скачать wheel для метаданных, но не устанавливает пакеты. Никаких документов/секретов или моделей. B2/B3 отдельно; B4 offline, explicit artifacts path, no remote services/external plugins, лимиты времени/размера, изоляция; offline env flags не заменяют OS network isolation. Закупки 0 ₽, размер, ресурсы и стоимость времени измерить. Не менять production .venv-alina-reader, OCR lab или RTM. DR-DEF-009-01 OPEN, KB BLOCKED, qualification NOT_PERFORMED.
