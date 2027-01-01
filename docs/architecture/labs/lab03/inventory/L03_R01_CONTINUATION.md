# ALINA LAB-03 — L03-R01 продолжение инвентаризации, 01.01.2027
Статус: REVIEW_REQUIRED. Продолжение L03-INV-001 v0.1; исходный коммит b016cfd4b54fc1839ba577b8895e742a8528d24a. Не реализация алгоритмов, не квалификация.

## 1. SecGraph (чтение, без изменений)
Снимок [d0158de](https://github.com/VictorKVS/SecGraph/tree/d0158defee777f1592a53e4334596b7fd6c7d9b8), 4 записи корневого каталога. Backend содержит requirements.txt и .venv; виртуальное окружение не сканировалось и не запускалось. В docs найдены:
- [001_kb_core_spec.md](https://github.com/VictorKVS/SecGraph/blob/d0158defee777f1592a53e4334596b7fd6c7d9b8/docs/001_kb_core_spec.md), blob 1765d2dc7af13d17caa56e5b60e55d570c42d1c2: kb_nodes, kb_edges, audit_log, context_rules; типы, RBAC, история. REFERENCE_DESIGN.
- [002_kb_core_tests.md](https://github.com/VictorKVS/SecGraph/blob/d0158defee777f1592a53e4334596b7fd6c7d9b8/docs/002_kb_core_tests.md), blob 07f37c516c873b3ae59e0f85619cbcb2965b14d6: TC01–TC07, именно проект тестов, не результаты. REFERENCE_TEST_DESIGN.
- Risk-management: рекурсивное дерево 66 записей, не усечено, отраслевые кейсы, CSV, схемы JSON и методические материалы. Возможный отдельный предметный корпус после разрешения, проверка источников и независимая разметка; не готовая программа извлечения.
Готового NLP-извлекателя в просмотренных каталогах не найдено. Результат закрывает ошибку доступа к проектным каталогам предыдущего шага, но не удаленную историю и локальные артефакты.

## 2. KNOWLEDGE_CORE — дополнительный слой
Семь выбранных указателей веток, 12 уникальных рекурсивных поддеревьев по направлениям tools/runtime/father/algorithms/research/docs/claims/sources. 202 записи поддеревьев, 89 строк кандидатов по фильтру имени, возможны дубли между снимками. Все эти поддеревья получены без усечения. Не все 70 веток и не все каталоги обследованы.
Снимок [440c9ae](https://github.com/VictorKVS/KNOWLEDGE_CORE/tree/440c9ae39827920a5daf882aff9cf978e1d4092c) содержит:
| Файл и blob | Наблюдение | Решение |
|---|---|---|
| father/agent-factory/translation/glossary/core_en_ru.tsv — 16525fdbc38c91fe39317abcd2d71875058e0ab8 | 80 строк терминов, 80 уникальных EN-ключей по casefold; есть примечания, но нет эталонных spans/дефиниций | REFERENCE_GLOSSARY; связать с проверенными источниками и лицензиями, не считать gold |
| father/agent-factory/translation/README.md — 63d919111b6f60c19e2694a5d20dccdad55a3494 | разделение ORIGINAL, TRANSLATION, KNOWLEDGE, правила сохранения идентификаторов, SHA-256 | REUSE_CONTRACT_AFTER_REVIEW; LLM-переводчик исключен из LAB-03 |
| father/agent-factory/translation/translation-factory.yaml — ce7d447c0f362fb59a622e3da8ef9c111d3a6b82 | glossary_required, quality gates и policy; локальный LLM endpoint | REFERENCE, не запускать |
| father/agent-factory/knowledge/schema/father_knowledge_v1.sql — 74e2251dac8c57bff2f1926b36542a3e55a8b8d3 | документы, фрагменты, переводы, типизированные узлы и ребра; candidate/review/KB_READY | REUSE_SCHEMA_AFTER_REVIEW; schema NOT_RUN; проверить совместимость KnowledgeCandidate и не повышать статус автоматически |
| father/agent-factory/knowledge/streams/S2_INGEST_EVIDENCE.md — 7a2c1c98d48f9fdfc5f04f32fde3ab61ad428c62 | источники, page/section/block/bbox, original/translation | REFERENCE_CONTRACT |
| father/agent-factory/knowledge/streams/S3_GRAPH_WEIGHTS_ROLE_VIEWS.md — 25ea6f6f1ef6547609fab6bc36fec548a6c8922a | типы узлов/ребер, веса, provenance, role views | REFERENCE_DESIGN; веса не вероятность истины |
Файлы не копировались, данные книг не переносились. Права на код/данные и лицензии зависимостей остаются OPEN. Снимки и пути — L03_R01_SCOPE_EXTENSION.json.

## 3. Локальный preflight (L03-R01)
RUN_LAB_03_PREFLIGHT.py проверяет восемь закрепленных компонентов из предыдущего smoke, сопоставляя commit:path → blob SHA-1 → SHA-256 содержимого. Не читает текущие рабочие файлы на месте исторических объектов. Использует Git только для чтения; lazy fetch отключен, протоколы запрещены, никакие модули прежнего проекта не импортируются. Не сканирует книги, базы, пароли, .venv, секреты; только заранее известные Git-объекты и каталоги первого уровня. Отчёт содержит имена локальных путей (перед передачей проверить конфиденциальность); в zip нет исходников.
Ожидаемый выход 0 при 8/8, но статус PINNED_SOURCES_AVAILABLE_REVIEW_REQUIRED (проверка прав и запуск baseline еще впереди), 2 при недоступном/несовпадающем pin. Неверная ветка блокирует запуск до записи отчета. Внешний каталог evidence обязателен. Пример для Windows, из корня собственного worktree:
```powershell
# ALINA LAB-03 — L03-R01-PREFLIGHT — проверка исторических Git-объектов
py -3.12 -I -S -B .\RUN_LAB_03_PREFLIGHT.py --scan-root "F:\" --scan-root "G:\1" --evidence-root "F:\ALINA-LAB-03\evidence"
```
При нестандартном имени репозитория можно повторить --repo "Librarian-AI=F:\точный_каталог". Допустимые имена: alina-knowledge-worker, Librarian-AI, BOOKCRAFT-SITE, ALINA-OTUS-AI-ARCHITECT-2026. Сканирование только одного уровня; не гарантирует обнаружение всех локальных хранилищ. При отсутствующих объектах не делать автоматический fetch/checkout; согласовать список необходимых refs. Пользователь передает только REPORT_BUNDLE.zip после проверки.
## 4. Испытания и ограничения
Команда python -I -S -B test_lab03_preflight.py -v — 7/7 PASS на синтетических временных репозиториях в Linux/Python 3.12.16/Git 2.56.1. Покрыты точный pin, измененный рабочий файл, неверный blob, неверный SHA-256, отсутствующий commit, отсутствующий repo, отчет и zip, коды 0/2. Evidence L03_PREFLIGHT_TEST_RESULT.txt. Windows и фактические локальные исходники NOT_RUN. Алгоритмы не запускались, их F1/время/Wh в этом шаге NOT_RUN/N/A. Время в REPORT.json — только продолжительность инвентаризации, не скорость алгоритмов. Новые покупки 0 ₽, вызовы моделей 0.
## 5. RTM, журнал, решение
L03-R01 PARTIAL: расширен реестр; проверка локальных объектов и необследованных веток остаётся. L03-R02/R03: будущий пилот существующих словарей и лексического поиска; L03-R04: определения и exact offsets; L03-R05: взять taxonomy из старой схемы, не переписывать; L03-R06–08 без новых алгоритмических испытаний. ADR о повторном использовании пока proposed, архитектурный gate открывается после инвентаризации, подтверждения прав и baseline. ZERO AGENT — проверка метрик; POLYGON — отдельная квалификация. KB admission BLOCKED.
Дневник 01.01.2027: прочитаны проектные каталоги SecGraph и ранний переводческий слой; зафиксированы пути и хэши; реализован исключительно исполняемый инвентаризатор, тесты проверены; никаких изменений прежних алгоритмов и чужих веток.
