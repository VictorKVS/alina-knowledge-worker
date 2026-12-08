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
