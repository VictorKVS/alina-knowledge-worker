# FATHER-CMP-08/09-ARCH-001 — Retrieval Planner + Authorized Graph/Vector Retrieval

**Версия 0.1 · 07.12.2026 · DRAFT / PROPOSED / NOT_IMPLEMENTED / TESTS NOT_RUN.** Область: MVP + FULL. Обязательный документ архитектора по [FATHER History & Evidence Standard](FATHER_ARCHITECTURE_HISTORY_AND_EVIDENCE_STANDARD_v0.1.md), [реестр блоков](ALINA_PROGRAM_BLOCKS_AND_BUILD_PLAN_v0.1.md) и [план проекта](FATHER_ALINA_ENGINEERING_MASTER_PLAN_v0.1.md).

## 0. Паспорт и история разработки

| Поле | Значение |
|---|---|
| Component-ID | CMP-08/09 |
| Причина появления | Аналитические запросы требуют точного пункта НПА, отношений между документами и фактических доказательств; простого LLM-ответа без retrieval недостаточно. |
| Источник постановки | Уточнение концепции ALINA по KB+Agent Prompt/RAG, 06–07.12.2026; исходные BR-21-19/SYS-G19 (PR #8) |
| Подлинная история старых версий | Ранее обсуждавшиеся IDEF0/C4/KB паспорта; старые конкретные решения требуют документального восстановления, не выдумывать |
| Decision owner / reviewer | TBD — архитектор / ИБ / product owner / независимый QA |
| Status | PROPOSED; код/развёртывание/квалификация отсутствуют |

**Хронология:** 1) бизнес-заказ профессионального агента; 2) архитектура Evidence/GraphRAG; 3) выявленная необходимость самостоятельной KBVersion и AgentDesignManifest; 4) ревизия security+source provenance; 5) текущий проектный выбор с альтернативами. Точные Git изменения сохраняются отдельным журналом; утверждения о согласовании без reviewer не делать.

## 1. Постановка инженерной задачи

Определить лучший для типа вопроса способ поиска: lexical, dense vector, hybrid, graph traversal; одновременно обеспечить ACL по узлам, ребрам и производным суммаризациям.

**Входные требования и связи:** BR-21-19, SYS-G19; новые BR-KB/SYS-KB ещё PROPOSED; IDEF0 A1–A4, CAP-A1–A8, C4 L2. Профиль ГИС/КИИ/ПДн требуется определять юридически, а не считать уже подтверждённым.

## 2. Исследование существующих подходов и альтернатив

| Вариант | Суть | Преимущество | Риски и ограничения |
|---|---|---|---|
| ALT-1 | A: lexical/BM25 с метаданными | точные имена/номера нормативных пунктов, объяснимость | семантические варианты вопроса |
| ALT-2 | B: Vector RAG | семантика, простой baseline | числа/точные пункты/отношения могут теряться |
| ALT-3 | C: Hybrid+rerank | сочетание exact и semantic | дополнительная задержка, нужен offline benchmark |
| ALT-4 | D: graph traversal + hybrid / GraphRAG | multi-hop и структурные зависимости | дорогой граф/инференс, edge leakage, graph drift |

**Аргументированное решение архитектора (пока проектное):** PROPOSED adaptive routing с A+B baseline и C/D только если независимый benchmark на вопросах заказчика даёт подтверждённый прирост. GraphRAG не объявлять заведомо лучше. Все кандидаты используют один и тот же security boundary.

**Что опровергнет выбор:** провал отрицательных тестов, несоответствие источнику, измеренный рост latency/cost выше принятого бизнес-порога, новая редакция нормы или изменение threat model. При таком событии открыть ADR revision и пересчитать альтернативы.

## 3. Алгоритм, компоненты и данные

**Интерфейсы:** plan(QueryContext{principal,kb_version,query_type,token_budget})->RetrievalPlan{mode,filters,k,graph_hops,latency_budget}; execute(plan, AuthorizedKBManifest)->EvidenceContext{source_refs,page_region,graph_path,ACL_receipt,retrieval_trace}; no evidence→ABSTAIN.

**Информационные объекты:** SourceVersion, ChunkEmbedding, Claim, Entity, Relation, GraphPathProof, RetrievalPlan, EvidenceContext, RetrievalReceipt, PolicyDecision. Each result includes exact source locator and version; graph edges include labels and rights.

**Детальный алгоритм (кандидат):**

1. Validate principal, KB version, purpose, data classifications and token/cost budget.
2. Classify query type by tested deterministic rules and optional bounded LLM; avoid arbitrary tool creation.
3. Generate comparable lexical/dense/hybrid/graph candidate plans; enforce common filters.
4. Execute permitted retrieval in policy scope; deny inaccessible node and edge before graph traversal/aggregation.
5. Rerank only allowed hits; bound k, hops, context tokens and time; validate citations against actual fragments.
6. Build EvidenceContext with id+revision and chain-of-evidence; insufficient evidence leads abstention, not fabricated citations.
7. Log retrieval receipt with policy/model/corpus revision; prevent cache key collision across tenants and KB versions.

**Связи C4/IDEF0:** CMP-ID соответствуют логическим компонентам, не обязательно отдельным контейнерам. Формальная UML Sequence + Component view + OpenAPI/JSON Schema остаются отдельными проверяемыми артефактами; изложенный список шагов не считается их заменой.

## 4. Отказы, security и независимые границы

**Определённое поведение:** Empty evidence, policy unavailable, graph revision mismatch, k/hops budget exceeded, timeout, invalid source locator ⇒ evidence-insufficient, DENY or REVIEW_REQUIRED; never fallback to unrestricted search.

При любом вызове: verified identity; source classification; purpose/scope; route+tool allowlist; least privilege; policy decision trace; provenance+versions; bounded latency; audit without secrets. Непроверенное содержимое книги/документа/инструмента не может изменить роль system/developer или расширить права. В случае недоступного IAM запретить доступ, не делать незащищённый fallback.

**Системная безопасность:** угрозы OWASP prompt injection и NIST SSDF используются как основания проектирования тестов, но не доказывают выполнение российского режима ГИС/КИИ/ИСПДн. Необходимо: проверка конкретных пунктов ФСТЭК/ГОСТ и applicability, DFD trust boundaries, privacy impact assessment, software supply chain policy.

## 5. Расчётные модели с размерностями и ограничениями

CALC-RET-01: total time per query L_total = L_auth + L_plan + L_retrieve + L_rerank + L_pack + L_network (per request observed components, not a p95 sum). CALC-RET-02: graph worst traversal frontier ≈ Σ_{i=0..h} d^i (branching d, hops h), but real visited nodes depend on filtering/degree distribution; cap h, visited edges and timeout. CALC-RET-03: storage embedding raw bytes ≈ N_chunks × vector_dimension × bytes_per_component; vector index overhead, copies and metadata must be separately measured.

**Карточка CALC:** исходные данные пометить ASSUMED или MEASURED, вывод формулы — PROJECT_DERIVATION или первоисточник, результат — COMPUTED, а испытание — MEASURED только после фактического запуска. Для чисел, которые не заданы заказчиком, `NOT_CALCULABLE`, а не придуманная нагрузка. Сравнение производительности использовать с [общей моделью](ALINA_CAPACITY_ECONOMICS_v0.1.md), сценариями S0–S3 и профилем реального оборудования.

## 6. Размещение, масштабирование и отказоустойчивость

DEP0 local single policy-aware service; DEP1 retrieval service can scale horizontally with external state; DEP2 cache partitioned tenant/version, replica read consistency and distributed metrics; DEP3 graph shard only after hot subgraph and cross-shard cost measurements.

**Триггеры изменения DEP-уровня:** p95/queue/backlog/growth/MTTR/ACL denial и экономическая целесообразность; репликация только при наблюдаемом bottleneck и доказанной идемпотентности. Для regulated deployment — отдельный анализ оператора, классов/категории, сертификаций, потоков и зон доверия.

## 7. Экономическая оценка вариантов

Compare measured cost/query, latency, citations/evidence relevance, storage and human review per A–D. Graph only justified if incremental accepted outcomes outweigh indexing/storage/model and review costs. Scenario-specific TCO, no invented vendor prices.

**Общие статьи:** CAPEX (оборудование/резервирование/хранилища), OPEX (инженеры, энергия, поддержка, эксплуатация, патчи, ревью, резервное копирование), цена квалифицированной KB/ответа. Формула `CostPerAccepted = allocated_cost / accepted_outcomes` корректна только при `accepted_outcomes>0`. Где нет исходных данных, статус `PARAMETRIC / QUOTES_REQUIRED`.

## 8. ПМИ: трассируемые положительные и отрицательные испытания

| TEST-ID | Вход / событие | Ожидаемый oracle | Evidence |
|---|---|---|---|
| RET-T01 | exact clause and number | lexical baseline finds true source | NOT_RUN: фикстуры+GitSHA+policy/model+logs |
| RET-T02 | semantic paraphrase | dense/hybrid measured recall | NOT_RUN: фикстуры+GitSHA+policy/model+logs |
| RET-T03 | multi-hop relation with gold path | graph path evidence with valid edge refs | NOT_RUN: фикстуры+GitSHA+policy/model+logs |
| RET-T04 | User B no source rights | no hit, neighbor, citation, summary or trace leak | NOT_RUN: фикстуры+GitSHA+policy/model+logs |
| RET-T05 | revoked KB and warm cache | DENY | NOT_RUN: фикстуры+GitSHA+policy/model+logs |
| RET-T06 | same corpus test queries A/B/C/D | reproducible recall/grounding/p95/expense | NOT_RUN: фикстуры+GitSHA+policy/model+logs |
| RET-T07 | source has no support for answer | abstain rather than unsupported claim | NOT_RUN: фикстуры+GitSHA+policy/model+logs |

**Qualification Gate:** каждый выполненный тест должен хранить параметры, точные версии корпуса/модели/источников и конфигурации, ожидаемый результат, фактический результат, вывод, подпись проверяющего. Учебные стенды не означают аттестацию ГИС/ЗОКИИ.

## 9. Первоисточники непосредственно по решениям и границы доказательства

[Lewis et al., Retrieval-Augmented Generation (NeurIPS 2020)](https://papers.nips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html), **ABSTRACT_READ**; [Edge et al., From Local to Global / GraphRAG](https://arxiv.org/abs/2404.16130), **ABSTRACT_READ**. Их числовые результаты нельзя переносить на нашу выборку. [W3C PROV-DM](https://www.w3.org/TR/prov-dm/) — origin; [OWASP LLM01:2026](https://genai.owasp.org/llm2026/llm012026-prompt-injection/) — retrieved context as untrusted.

**Источник истории:** запрос пользователя и архив проектных документов ALINA, не внешняя техническая публикация. **Нормативная применимость:** [русский реестр ГИС/КИИ/ПДн и ГОСТ](ALINA_RU_GIS_KII_PDN_GOST_REQUIREMENTS_v0.1.md) — актуальные редакции и точные пункты подлежат независимой проверке. **Политика локальных цитат:** [ALINA Citation Policy](ALINA_CITATION_POLICY_v0.1.md). Точная цитата добавляется только после просмотра подлинного фрагмента; в этом документе использованы достоверные ссылки и пересказ, но непроверенные буквальные цитаты не придуманы.

## 10. Решение, открытые работы и история следующей редакции

**Текущий вердикт:** PROPOSED adaptive routing с A+B baseline и C/D только если независимый benchmark на вопросах заказчика даёт подтверждённый прирост. GraphRAG не объявлять заведомо лучше. Все кандидаты используют один и тот же security boundary.

**Блокеры:** точная юридическая applicability; C4 L3 и UML Sequence; машинные JSON Schema/OpenAPI; нагрузочный benchmark на настоящей модели/корпусе; цена развертывания/комплектующие; независимый review. Все TEST — NOT_RUN.

**Журнал HIST:** 2026-12-07 — первый подробный документ с альтернативами и расчетными уравнениями. История ранних вариантов частично реконструирована из связанных документов; доказательства релиза отсутствуют. При следующем изменении сохранять предыдущий ADR и точные причины пересмотра.
