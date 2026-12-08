# 01.05 — Аналоги и обоснование собственной разработки
08.12.2026 | PROPOSED | Первичный сравнительный обзор, не рыночная экспертиза.
## Метод
[ALB-03A](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/ALB-03A_COMPARATIVE_EVIDENCE.md): «Нет найденных сравнений ≠ доказано превосходство». Сначала обязательные барьеры, затем измерения. Рассмотрены официальные документы двух семейств; выборка не исчерпывающая.
## Сравнение
| Вариант | Подтверждено документацией | Открытые вопросы |
|---|---|---|
| Microsoft GraphRAG | Извлечение сущностей, связей, claims, сообщества, summaries, embeddings; Basic/Local/Global/DRIFT | ACL производных, отзыв, локаторы, стоимость на нашем корпусе; maintenance mode |
| Haystack OSS | Компоненты, типизированные связи, ветвления, retrieval, agents | Авторитетная политика и квалификация знаний, интеграция, нагрузка |
| Haystack Enterprise | Заявлены self-host/air-gap, RBAC, SSO, evaluation, версии | Лицензия, доступность, гранулярность ACL, отзыв, фактическое испытание |
| ALINA | Существующий ingestion/FTS5; CI 27/27 и TXT smoke | Целевые GraphRAG/IAM/LLM и квалификация ещё не подтверждены |
## Карточки источников
S01 Microsoft, GraphRAG Indexing, раздел Overview, https://microsoft.github.io/graphrag/index/overview/ , просмотр 08.12.2026, версия страницы не закреплена. Цитата: «extract entities, relationships and claims from raw text». Применение: кандидат CMP05/06; не доказательство качества.
S02 Microsoft GraphRAG, Query, https://microsoft.github.io/graphrag/ ; README Warning https://github.com/microsoft/graphrag : «This project is largely in maintenance mode». Применение: сравнение retrieval и риск сопровождения; версия/commit OPEN.
S03 deepset, Haystack Pipelines, Data Flow, https://docs.haystack.deepset.ai/docs/pipelines : «The output of one component must be compatible with the input» (точная фраза из Components, Input and Output https://docs.haystack.deepset.ai/docs/components ; цитата относится к Components). Применение: контрактные адаптеры; не подтверждает ACL.
S04 deepset, Feature List, https://docs.cloud.deepset.ai/docs/feature-list : «including on-premises and air-gapped environments». Заявление поставщика, не независимый тест. Все веб-источники просмотрены 08.12.2026; фиксированные версии, лицензии, локальные разрешённые снимки OPEN.
## Предложение build/reuse
Собственная доменная логика: паспорт знания, provenance, правила доступа к производным, отзыв, публикация, проверка доказательств, версии Prompt/RAG. Переиспользовать стандартные библиотеки, хранилища, IAM и inference; сравнить Haystack/GraphRAG как адаптеры, не объявлять их неспособными выполнять требования. Не переписывать существующий ingestion до необходимости.
```mermaid
flowchart TD
 A[Готовые библиотеки и модели] --> B[Контрактные адаптеры]
 B --> C[Доменное ядро ALINA]
 P[Политика доступа] --> C
 C --> D[Проверка и публикация]
 D --> E[Квалифицированный результат]
 classDef reuse fill:#dbeafe,stroke:#2563eb,color:#172554
 classDef own fill:#ede9fe,stroke:#7c3aed,color:#2e1065
 classDef qa fill:#fef3c7,stroke:#b45309,color:#451a03
 class A,B reuse
 class C,P own
 class D,E qa
```
Схема ответственности, не runtime topology. Рендер не проверен.
## Эксперимент EXP-CONCEPT-01 (NOT_RUN)
Сравнить FTS5, vector RAG, GraphRAG на одинаковом разрешённом корпусе и вопросах, фиксированной модели, бюджете контекста и эталоне. Ручной процесс — отдельный бизнес-baseline. Метрики: Recall@K, доля верных утверждений, точность локаторов, p95, стоимость принятого ответа, время индексации. Обязательные барьеры: отсутствие наблюдаемых критических утечек, отзыв, отказ при недоступности политики, локальная работа. Пороги и размер подтверждающей выборки до испытаний. Не компенсировать нарушение ИБ скоростью. C05 частично документирован, OPEN до более широкого обзора, лицензий, эксперимента и согласования.
## Фактический baseline
[CI 48140688940](https://github.com/VictorKVS/alina-knowledge-worker/actions/runs/48140688940), job 147741166951, commit 2a1a03a0: 27 unittest, 12.864 s, success; TXT ingestion/SHA256/FTS5/locator smoke PASS. ReportLab 4.4.4 установлен. Это не LLM/GraphRAG/IAM qualification.


## Расширенный обзор 08.12.2026: интеграция вместо переписывания
| Кандидат | Документированная возможность | Решение для ALINA | Неподтверждённое |
|---|---|---|---|
| LlamaIndex Property Graph Index | формирование property graph и сочетание sub-retrievers | адаптер CMP05/06/09 для контролируемого сравнения | право на каждый путь, версионирование, отзыв; лицензия конкретных зависимостей |
| Dify (self-host Knowledge) | отдельные KB по предметной области и выбор KB при подключении к приложению | сравнить UX/agent designer CMP11/12/15, не заменять независимый gate | допуск offline и гранулярный ACL, воспроизводимость |
| Qdrant | условия по payload/id, логические комбинации и индексация полей | использовать как проекцию CMP07/09 за собственным PDP/PEP, не источник прав | тест обхода через cache/graph, задержка и ресурсы |
| Docling adapters | локальная PDF конверсия, OCR, структура таблиц при заданной конфигурации | сравнить с существующим extractor CMP04, предзагрузить модели в offline | разметка страниц, таблиц, русскоязычный OCR, отказ от внешних вызовов |
Источники, прочитанные 08.12: [LlamaIndex, How Each Index Works / Property Graph Index](https://llamaindex.openml.io/python/framework/module_guides/indexing/index_guide/) — «labelled nodes and relations»; [Dify docs, self-host Knowledge / Introduction](https://github.com/langgenius/dify-docs/blob/main/en/self-host/use-dify/knowledge/readme.mdx) — несколько KB для разных задач; [Qdrant Filtering](https://qdrant.tech/documentation/filtering/) — payload conditions; [Docling Context, document conversion settings](https://github.com/docling-project/docling-context/blob/main/docs/conversion.md) — first OCR run may download model weights, поэтому сетевое правило требует офлайн импорта. Документы поставщиков подтверждают функции, не сравнительные метрики. Снимки версий и license review OPEN.
### Протокол сравнения (уточнение EXP-CONCEPT-01)
Матрица допуска: локальность (измерять исходящие соединения), отказ до чтения, scoped retrieval, независимое утверждение, отзыв stale cache, лицензия. Любой FAIL исключает вариант из защищённого MVP независимо от качества. UNKNOWN означает NO_DECISION, не FAIL. После допуска зафиксировать модель, корпус/разбиение, embedding, prompt, k=10, лимит 2048 контекстных токенов (кандидат), n=30 независимых задач; результаты M/D/R/G по одним и тем же запросам, повторять 3 раза с фиксированными seed где возможно, не использовать TEST для настройки. Recall@10 = найденные релевантные доказательства / все релевантные; precision цитат = валидные ссылки / выданные ссылки; no-evidence кейсы считать отдельно. Три повторения дают оценку вариативности, не 90 независимых задач. Время измеряется от входного запроса до возврата принятого черновика, включая отказы, не только inference. Решение об адаптере — по парному сравнению, нулю критических дефектов на тесте и стоимости принятого ответа. Все результаты NOT_RUN.
