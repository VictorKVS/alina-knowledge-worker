# ALINA LAB-04 — Инвентаризация извлечения и верификации знаний v0.1
Дата 01.01.2027 MSK. L04-R01 **PARTIAL / RESEARCH BASELINE / NOT_QUALIFIED**.
[ТЗ LAB-04](LAB_04_TZ.md), [ALINA-LAB-SPLIT-001](../album/document-reader/ALINA_LAB_SPLIT_001.md). Только LAB-04; другие ветви и репозитории читаются, не изменяются.
## 1. Миссия и первый заказчик
ALINA извлекает доказательные знания из разрешённого текста, формирует предварительные KB/RAG/Prompt пакеты по утверждённому профессиональному паспорту; SCHOOL калибрует, POLYGON независимо испытывает, ZERO контролирует измерения. Первый потребитель FATHER AI Product Manager. Не ждать завершения OCR и LAB-03: начать с чистых синтетических текстов и разрешённых электронных источников после проверки прав и версии. Извлечение цитаты не доказывает истинность, интерпретация не равна факту, знания не импортировать автоматически.
## 2. Основание и метод инвентаризации
Ветка LAB-04 на момент чтения ba74932f175632b7bc05c9054df81f88ae8d8185: recursive GitHub tree, 716 blob entries, truncated=false. Изучены AGENTS.md, библиотечный стандарт, выбранные документы/код и два других репозитория read-only. Полный review всех 716 файлов и библиотечных первоисточников NOT_PERFORMED. SHA в таблицах — Git blob SHA, не SHA256.
| Компонент / путь | Blob SHA | Статус и решение |
|---|---|---|
| ../album/ALB-03_EVIDENCE_KNOWLEDGE_EXTRACTION.md | e7d4c5357d22f25a6a5a207a350dceb831ea352b | TO-BE EKE; REUSE методика, не исполняемый pipeline |
| ../album/ALB-04_INTELLIGENCE_PACKAGE.md | ed92fdb8415f87859a6164ef28f0d22143692e2c | TO-BE IP; REUSE архитектура и gate, не готовый пакет |
| docs/knowledge/SCIENTIFIC_PROMPT_RAG_KB_ENGINEERING_V1.md | c9af21090b6557885edf3222d3f6ec933ac7fa86 | REUSE научный протокол, один фактор, train/dev/test/adversarial/regression |
| docs/knowledge/intelligence-package-contract.v1.json | 1b0a5db009537acbbc066000c1c2090f949d2cc4 | REUSE действующая схема пакета; не KnowledgeCandidate schema |
| processes/alina_intelligence_package_design.v1.json | 33fefe9d5b3ea72f18ca37726d045a2f06272026 | 16 обязательных шагов I01–I16; REUSE |
| process_engine.py / test_process_engine.py | 5bba1f37b3cf99d387707d095808ef9b2c5ac28e / 5e4a13192568a0706846353923c0282de18db1e6 | Код FSM и 4 test methods; REUSE после регрессии, текущий прогон NOT_RUN |
| extract.py / study.py | 7b24ab19d6e4e1e0406a117a966744bc921f2d28 / 780265784903b564c84a6a7fac5200295fed7f46 | REUSE границы reader, трассируемые конспекты; не LLM-взвешивание или верификация знаний |
| BOOK-002 alina_kb academy/agent_handoff/prepare.py | fae624bbdca63c638ed04c074866ae104f080e98 | Учебный handoff pre-reviewed metadata; REUSE контрактные идеи, не автоматический допуск |
| библиотечные BOOK-002 и BOOK-003: glossary/algorithms/knowledge_graph | наличие подтверждено деревом | CANDIDATE; происхождение каждого атома и лицензии предстоит проверить; не объявлять книги прочитанными |
## 3. ALINA OTUS: ранее выполненные испытания
Репозиторий [ALINA-OTUS-AI-ARCHITECT-2026](https://github.com/VictorKVS/ALINA-OTUS-AI-ARCHITECT-2026), main tree ref 9c5a289fea5d0b582bb9cc701bef1eb138782c02. Источник: зафиксированный M1 snapshot под sources/demo/docs/defense/M1_BASELINE_20261213-164109-021531/.
| Файл в source_snapshot | Blob SHA | Решение |
|---|---|---|
| demo_knowledge.py | 40059d2535e275dcc0799c70e0f0c1053e13c7ec | REUSE/REPAIR CMP05. Qwen3:8b, local loopback Ollama, JSON relation subject/predicate/object/evidence, substring validation, read-only SQLite и REVIEW_REQUIRED. Недостаточно для типизированного KnowledgeCandidate/точных span offsets, semantic support, ACL входного корпуса, output limits, model digest, timeout/redirect policy. Не переносить без проверки |
| demo_grounding.py | 554b6af50ec9bbf03dd2758a41b69773080e11dc | REUSE/REPAIR CMP13. Точное сопоставление структурированных отношений и хеш цитаты; неоднозначность/нет основания → UNCERTAIN. Не general entailment |
| demo_graphrag.py | 3a8b405254840bcf881fe9d5c00d704809708552 | REUSE кандидат CMP08/09, PostgreSQL/Neo4j/Qdrant и локальная LLM; не разворачивать тяжелый контур в первом пилоте |
| e2e_secure_retrieval.py | e782711f090b1ea2d075d9b3cf50114293251691 | REUSE candidate ACL-filtered retrieval после security/regression |
| evidence/m1_final_report.json | 296c81225382302adee23244e7c9611665f5e793 | Исторический 14/14 PASS, synthetic sequential real HTTP/local models; approved_knowledge=0, qualification NOT_PERFORMED; ранний прогон 3/14. Проверено чтением отчёта, повторный запуск и сверка сырых файлов NOT_RUN |
[Отчет M1](https://github.com/VictorKVS/ALINA-OTUS-AI-ARCHITECT-2026/blob/9c5a289fea5d0b582bb9cc701bef1eb138782c02/sources/demo/docs/defense/M1_BASELINE_20261213-164109-021531/evidence/m1_final_report.json).
Отдельная ветка EXP-20, head 2e4ee11f460c94105d76099ad9f76e49dcea8088 (read-only):
- [PROMPT_RESULT.md](https://github.com/VictorKVS/ALINA-OTUS-AI-ARCHITECT-2026/blob/2e4ee11f460c94105d76099ad9f76e49dcea8088/reviews/EXP-20/PROMPT_RESULT.md), blob 0eac4d794d03004210b049ae14666fb01cf7a40f: 36/36 exact/hard gates, 36 model calls, 3 variants × 12 synthetic cases; 18 supported/18 safe abstentions; P0 сохранен. В каждом варианте 0/3 явное пустое intent на неподдерживаемых вопросах, отказ обеспечен детерминированным resolver/grounding. 12 offline unit tests отдельны от 36 model calls. Не метрика извлечения знаний.
- [CALIBRATION_RESULT.md](https://github.com/VictorKVS/ALINA-OTUS-AI-ARCHITECT-2026/blob/2e4ee11f460c94105d76099ad9f76e49dcea8088/reviews/EXP-20/CALIBRATION_RESULT.md), blob 5cd3084a2805951a85bd0aada3b34a5fa10809c6: Ministral-3:8b, 15/16 matches, 7/8 mirror consistency, 6/6 critical. Human review JG06 PENDING; REJECT LLM judge в роли авторизации/истины, REUSE только калибровочный протокол.
- mvp/graphrag/src/r20_prompt_benchmark.py / test_r20_prompt.py (в tests/) / r20_judge.py: проверено наличие и содержимое; REUSE альтернативы API wrapper/manifest, one-factor comparison, deterministic oracle; новая qualification NOT_PERFORMED.
## 4. Первый промышленно ориентированный потребитель: Product Manager
[FATHER-AI-Product-Manager](https://github.com/VictorKVS/FATHER-AI-Product-Manager), main tree ref 5188d94104bacbc948d892e03c1902875fd6afc5. Чтение только.
| Документ | Blob SHA | Применение |
|---|---|---|
| docs/role/ROLE-PM.md | 713e0104493e0fba2dc219ebab9e998dc0647027 | DRAFT, PM-F01–10, PM-R08–10, target A3 not qualified. Уровни компетенции TBD, не утверждать от имени архитектора |
| docs/research/PROFESSIONAL_KB.md | 6cbcd90c873e45b50bc75eb653407d736f07904d | CANDIDATE / FULLTEXT_PENDING, реестр знаний и источников; не считать содержание книг проверенным |
| docs/research/SOURCES.md | 62648cdb7d121adcf8ed2faffc38f1f26b77931b | Внутренние и внешние основания, проверить редакцию/право/полный текст |
| docs/contracts/ALGORITHM_ALBUM.md | 1cc261574885ea565ca6595cbda68677073149a5 | 31 проектная карточка типов документов, не исполненные алгоритмы |
| docs/cases/PM-CASE-001/ORACLE.md | e8704d18ccf08c0655ea413cdb9e88e00a63ab0e | Synthetic DRAFT NOT_RUN, возможный последующий сценарий потребителя |
Запуск extraction pilot на синтетических данных до обработки книг; методические основания из каталога PM переносить только после проверки полного текста и разрешений. Не изменять PM.
## 5. Первый эксперимент L04-EXP-001 (PROPOSED)
- Цель: отработать извлечение типизированных term/definition/rule/algorithm/relation/fact/formula с точной цитатой и явной неопределенностью; не считать это обучением модели.
- Источник: заранее составленный синтетический корпус PM (требования, потребности, KPI, рынок, экономика, варианты, риски), отрицательные примеры: отсутствующая цитата, подмена числа/смысла, противоречие, повтор одинаковой цитаты, инъекция в тексте, ACL. Сформировать dev и независимый holdout отдельно; не передавать labels в модель.
- Baseline A CMP05 extraction, B адаптация к проектному KnowledgeCandidate. Сначала один установленный текстовый Qwen3:8b при фактической проверке локального digest (исторический тег не подтверждает текущую установку). Фиксировать модель, корпус, алгоритм, отсутствие retrieval, температуру, seed, размер ctx. Сравнение промптов/схем отдельно; не менять одновременно.
- Output candidate_id, source_id/sha256, locator и supporting_span с точными offsets, kind, raw_value, interpreted_value, language, method_id, corroborating_refs, uncertainty, conflicts, verification_status, decision_ref. Особо проверить offset convention и schema до утверждения; общий контракт не изменять. Проверки hash/substring/offset являются механическими; semantic entailment требует oracle/эксперта. Любая неоднозначность REVIEW_REQUIRED, KB BLOCKED.
- Метрики exact provenance + precision/recall/F1 по классам, unsupported claims, false acceptance, error detection recall, human review rate; cold/warm, end-to-end wall, API counters, RAM/VRAM peak (если измерен), Wh N/A без прибора, time operator и cost per accepted atom. Не смешивать с OCR CER/WER.
- RTM: R01 inventory; R02 extraction experiment; R06 adversarial and deterministic gate; R05 later controlled variants; R08 paired frozen text with LAB-03. R03/R04/R07 следующие исследования. Численные пороги и классификация ИБ утверждаются архитектором; предлагается 0 silent critical false acceptance в приемочных negatives, не обещание нулевого риска.
- ИБ/экономика: отдельный каталог LAB-04, venv/lock/SBOM, local loopback only, no tools/remote API/auto pull, не передавать реальные документы, CPU/GPU sequential coordination с LAB-02; 0 новых закупок, энергия/стоимость NOT_MEASURED. Raw synthetic output JSON/CSV/MD/HTML/ZIP, SHA256, Git SHA, clean before/after, registry/manifest, ADR и дневник. Не менять production.
## 6. Итог и ограничения
L04-R01 PARTIAL: прочитаны выбранные файлы и отчеты, а не все прежние ветви/пакеты; исходные ZIP/Windows и реальные модели в текущем шаге не проверены. Эксперименты по LAB-04 NOT_RUN, никакие новые зависимости/модели не скачаны, qualification NOT_PERFORMED. Следующий шаг: согласовать паспорт области PM и минимальный синтетический корпус, затем подготовить автоматизированный read-only preflight и L04-EXP-001.
