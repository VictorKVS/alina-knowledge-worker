# DEV — план реализации и контрольные точки

24.12.2026 · DRAFT. Базовый разработческий контур FATHER. Не устанавливать новые сервисы без основания и не переписывать исходники OTUS. Все задачи ниже открыты; 18 паспортов и 36 групп тестов заданы как документы, но тесты и адаптеры не выполнены.

| Gate | Выполнить | Результат / отказ |
|---|---|---|
| DEV-G0 / BA SA ARCH | владелец подтверждает форматы, лимиты, перечень обязательных частей; обновить формальные BPMN/DMN BP-01.01–06 на новую ревизию, XSD/FEEL/walkthrough; выпустить строгие JSON Schema, OpenAPI и таблицу возможностей, сверить RTM и source citations | согласованный дизайн; не объявлять BA/SA-GATE PASS по текстам |
| DEV-G1 | DR-01–06, DR-10–13 для TXT: spool, strict encoding, unit map, preview API; отдельно secure worker | первый работающий вертикальный срез TXT, unit/integration + real local demo |
| DEV-G2 | DR-07/09 PDF digital+scan, true OCR, mixed, coverage | golden pages, сравнение A/B |
| DEV-G3 | DR-08 DOCX, таблицы и порядок, пробелы явно; собрать все P0 UI | тесты всех 4 режимов, безопасность, regression |
| DEV-G4 | пройти независимый held-out и POLYGON, подготовить portable launch и две-три команды запуска | выпуск bounded demo с evidence, без промышленной квалификации |
| DEV-G5 | DR-14–16: перевод, office/ebooks/визуальные объекты, отдельно выпуск каждого | измерение/регрессия |
| DEV-G6 | DR-17/18: web acquisition + media | отдельный threat model и scope |

Предлагаемая структура новой реализации согласно рекомендации преподавателя (на этой стадии не создаём пустые модули):
- src/alina_reader/ (control, model, parsers, quality, store, api); prompts/ только для последующих семантических операций.
- infra/ (локальный профиль, worker sandbox, lock, Compose при необходимости); корневой .env.example без секретов.
- tests/reader/ unit и integration; evals/reader/ synthetic fixtures, manifest, scripts и отчёты; docs/ текущие архитектурные артефакты.
- README: реальный путь запуска; без обещания универсальной обработки.
 
DEV-G1 — первое практическое действие: реализовать TXT без модели и проверить UTF-8, BOM, CP1251, UTF-16, длинный и неподдержанный файл, все ошибки, карту строк, просмотр source. Затем только PDF/DOCX. Существующий базовый CLI сохраняется до регрессии.

## Обновление DEV-G1a

- [x] Реализован узкий TXT pilot, 48/48 unit/HTTP Linux, локальный preview/export и lexical gate.
- [x] Windows unit/HTTP 48/48 по [предоставленным отчётам](WINDOWS_TEST_RESULT_20261226.md), независимый запуск не выполнен.
- [ ] Реальный браузер, полный DEV-G0, full corpus/held-out, независимая квалификация; см. [паспорт реализации](IMPLEMENTATION_TXT_V01.md).
- [ ] DR-07/09 PDF/OCR, DR-08 DOCX, далее по плану.

## Дополнение 25.12.2026 — большие документы и зависимости
[DEV-LIB-001 — план и порядок допуска библиотек](DEPENDENCY_PLAN.md) · [Реестр](LIBRARY_REGISTER.csv). Перед DEV-G2 предлагаем G1b (DR-19–24), не повышаем лимиты существующего пилота. Windows browser smoke и формальный delta gate остаются открыты.

## Обновление 26.12.2026 — локальная инвентаризация
- [x] Получен [вывод инвентаризации Windows](WINDOWS_INVENTORY_20261226.md) от владельца; G1a не требует установки пакетов.
- [ ] Windows browser smoke, G1b проектный gate и проверка G2 зависимостей; ничего не квалифицировано по одному pip show.

## DR-QA-001 — 27.12.2026
- [x] Windows единый отчёт: 59/59, CRC/allowlist/SHA сверены, [результат](QA_WINDOWS_RESULT_20261226.md).
- [ ] Browser 11 checks: BLOCKED, Playwright не найден; G1b и независимая квалификация открыты.

Повторный Windows QA: 59/59 PASS, browser ERROR (отчёт не сформирован), [evidence](../../../../evals/reader/evidence/windows-qa-browser-20261226/REPORT.json). Полный gate не закрыт.

27.12.2026: DR-QA-001 rev.2 — безопасная диагностическая детализация browser error; 48/48+15/15 Linux, Windows NOT_RUN. Браузерный gate не закрыт.

[GOLD-001](GOLDEN_DOCUMENT_PROTOCOL.md): сквозной эталон форматов. 11 TXT вариантов проверены на Linux, PDF/DOCX/OCR и дальнейшие адаптеры PLANNED. Browser fix hypothesis NOT_RUN Windows.

Windows QA 87/87 PASS_SYNTHETIC по [пакету владельца](../../../../evals/reader/evidence/windows-gold-20261227/REPORT.json). Браузерный сценарий закрыт в ограниченном синтетическом scope; real corpus/load/qualification открыты. Следующий контроль — объёмные испытания DR-19/21.

[DR-QA-LOAD-001](LOAD_TEST_PROTOCOL.md): baseline 6/6 Linux, 5 млн символов exact, сверхлимит отказ; Windows -Load NOT_RUN. DR-19/21 не реализованы.

Windows -Load 98/98 PASS_SYNTHETIC: [отчёт](../../../../evals/reader/evidence/windows-load-20261227/REPORT.json). [DR-QA-FORMAT-001](FORMAT_TEST_PROTOCOL.md) — автоматическая генерация 12 контейнеров и прогон исходных форматов через reader. Linux 4/12 чтение; 8 неподдержанных, разработка адаптеров открыта. Windows нового профиля предстоит.

Windows -Formats -Load: [результат](../../../../evals/reader/evidence/windows-formats-20261227/REPORT.json), 110/118 PASS, 8 UNSUPPORTED, все 12 контейнеров созданы. Gate REVIEW_REQUIRED/2. Следующий этап DR-07 PDF text, далее DR-08 DOCX, DR-09 OCR; без изменения эталона и с повтором всех сценариев.

DR-07 реализован в ограниченном text-layer пилоте: [паспорт](IMPLEMENTATION_PDF_TEXT_V01.md), [evidence](../../../../evals/reader/evidence/linux-pdf-20261227/REPORT.json). Linux 73+30+6 PASS, форматы 5/12, 7 unsupported, browser BLOCKED. Windows и независимая квалификация открыты; OCR/complex PDF, G1b не закрыты. Следующий DR-08 после Windows.

Windows DR-07: [отчёт](../../../../evals/reader/evidence/windows-pdf-20261227/REPORT.json), 128/135 PASS, browser 14/14, 5/12 format PASS, 7 unsupported, REVIEW_REQUIRED/2. Узкий синтетический text-layer gate подтверждён на двух ОС; G1b/real corpus/OCR/qualification открыты. Следующий DR-08.

DR-08 ограниченный DOCX main-part реализован: [паспорт](IMPLEMENTATION_DOCX_V01.md), [evidence](../../../../evals/reader/evidence/linux-docx-20261227/REPORT.json); Linux 92+30+6 PASS, 6/12 format PASS, 6 unsupported, browser BLOCKED. Windows, сложная структура/реальные документы и независимая квалификация открыты. Следующий DR-09 OCR.

Windows DR-08: [отчёт](../../../../evals/reader/evidence/windows-docx-20261227/REPORT.json), 151/157 PASS, browser 17/17, 6/12 format PASS, 6 unsupported, REVIEW_REQUIRED/2. Узкий синтетический DOCX gate подтверждён на двух ОС, сложная структура/реальные документы и независимая квалификация открыты. Следующий DR-09 OCR.

DR-09: ограниченный OCR-кандидат реализован, [паспорт DR-09](IMPLEMENTATION_OCR_V01.md), [Linux-отчёт](../../../../evals/reader/evidence/linux-ocr-20261228/REPORT.json). Linux 104+31+6 PASS, 6/12 format PASS, 3 BLOCKED (OCR_LANGUAGE_MISSING), 3 UNSUPPORTED, browser BLOCKED, REVIEW_REQUIRED/2. Отдельный английский адаптер 3/3 exact; двуязычная проверка и Windows NOT_RUN. Не считать 9/12 закрытыми до evidence.

Windows DR-09: [Windows evidence](../../../../evals/reader/evidence/windows-ocr-20261228/REPORT.json); 177/183 PASS, OCR 3 FAIL по одной замене S→$, 3 UNSUPPORTED, общий FAIL/1. Среда установки успешно проверена, квалификация открыта. Следом [Паспорт DR-09.01](DR_09_01_OCR_SYMBOL_EXPERIMENT.md), не ослабляем критерии и не объявляем OCR готовым.
