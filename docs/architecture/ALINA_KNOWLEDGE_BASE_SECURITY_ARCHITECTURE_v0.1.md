# ALINA-KB-SEC-001 — Создание базы знаний для агента и границы доверия

**Версия:** v0.1 · 2026-12-06 · **DRAFT / DESIGN ONLY** · **C4:** [c4/alina.dsl](c4/alina.dsl) · **Связь:** CAP-A1–A8, A2/Graph Builder, A3/GraphRAG, A4/Release (IDEF0). Этот документ уточняет исходную архитектуру: ALINA не только отвечает через RAG, но **производит, версионирует, рецензирует, публикует и отзывает отдельные базы знаний**, доступные ей самой и разрешённым профессиональным агентам.

## 1. Два продукта одного knowledge pipeline

| Product | Что такое | Consumers | Право на использование |
|---|---|---|---|
| Internal Evidence Knowledge | исходники, фрагменты, claims, relations, provenance, конфликты, метрики; в том числе не принятые к публикации кандидаты | ALINA librarian, extractor, квалификатор | только допустимый внутренний principal и review |
| Published Agent Knowledge Base (KB) | утверждённый snapshot нужного корпуса, версии схемы, графа/индекса и политик, разрешённая область retrieval | runtime самой ALINA, профессиональный агент с service identity | только scoped auth после проверок KB release и source ACL |
| Agent Knowledge Package (future) | подписанный манифест KB + профиль + инструкции агента + инструменты + тесты; **не модельные веса** | внешние профессиональные агенты | отдельное разрешение на экспорт/использование |

**Проектное решение:** публикация KB — отдельный gate, а не автоматическое следствие извлечения claim. Граф и векторная БД содержат рабочие данные, но право запросить их выдает Knowledge Base Registry вместе с IAM/PEP. Последовательность соответствия C4: `Ingest → Evidence → Graph/Vector → KB Candidate → Quality Review → KB Version (APPROVED) → Authorized Retrieval → Agent`.

## 2. Из каких частей состоит KB

| Объект | Ключевые атрибуты | Замечание |
|---|---|---|
| SourceVersion | source_id, sha256, edition, provenance, classification, owner | Исходник не меняется задним числом |
| Fragment | source_id, page/region, content_hash, extraction_version, ACL | точное происхождение |
| Claim / Entity / Relation | graph revision, evidence ids, validity/review status, ACL lineage | кандидат ≠ подтверждённый факт |
| KnowledgeBase | kb_id, tenant, purpose, owners, readers/service principals | реестр набора знаний |
| KnowledgeBaseVersion | kb_id, version, manifest_sha256, source/index/graph versions, ACL snapshot references, review status, effective/revoked_at | immutable published snapshot/manifest |
| AgentBinding | agent_id, service identity, kb_version, permitted_scope, expiry, tool policy | явно санкционированная выдача |
| KnowledgePackage (future) | versioned KB manifest, professional profile, prompts/methods, qualification evidence, signature | не является обученной LLM |

**W3C PROV-DM:** конкретная реализация ALINA расширяет понятия происхождения данных (entity/activity/agent); источник, извлечение и reviewer являются разными объектами происхождения [^PROV]. **C4** разделяет программные исполняемые границы, а не подменяет их доменной моделью [^C4].

## 3. Машина состояний KB: первичный проект

~~~mermaid
stateDiagram-v2
  [*] --> CANDIDATE
  CANDIDATE --> REVIEW_REQUIRED: evidence+source checks
  REVIEW_REQUIRED --> APPROVED: human/quality/policy acceptance
  REVIEW_REQUIRED --> REJECTED: failed check
  APPROVED --> PUBLISHED: immutable manifest + signature
  PUBLISHED --> DEPRECATED: superseded version
  PUBLISHED --> REVOKED: source access revoked / incident
  DEPRECATED --> REVOKED: security or retention incident
  REJECTED --> [*]
  REVOKED --> [*]
~~~

**Fail closed:** при недоступности Policy Engine, неизвестной редакции источника, устаревшем отзыве или нарушении tenant boundary сервис не выдаёт документ, фрагмент, графовое соседство, пересказ или embedding. Revocation должна приводить к отказу при чтении и инвалидации кэшей; физическая переработка индексов выполняется в отдельном асинхронном процессе, без окна открытой выдачи.

## 4. Границы доверия (Security DFD; обзорные Mermaid, формальная DFD модель отдельно)

~~~mermaid
flowchart LR
 subgraph TZ0["TZ0 · Недоверенные источники/клиенты"]
  DOC["Документ / PDF / scan"]
  USER["Пользователь или агент"]
 end
 subgraph TZ1["TZ1 · Auth/API и Policy Enforcement"]
  API["API Gateway"]
  IAM["Identity / Policy"]
 end
 subgraph TZ2["TZ2 · Закрытая область обработки"]
  ING["Ingestion / OCR"]
  EVID["Evidence Builder"]
  DRAFT["Кандидаты KB"]
 end
 subgraph TZ3["TZ3 · Управляемая публикация"]
  REVIEW["Independent Review"]
  KB["KB Registry / Version"]
 end
 subgraph TZ4["TZ4 · Scoped retrieval для агента"]
  RAG["GraphRAG Policy Adapter"]
  AG["Agent / LLM"]
 end
 DOC --> API
 USER --> API
 API --> IAM
 IAM -->|admission decision| ING
 ING --> EVID
 EVID --> DRAFT
 DRAFT --> REVIEW
 REVIEW -->|Approved| KB
 KB -->|allowed KBVersion & scope| RAG
 IAM -->|per query & per fragment decision| RAG
 RAG -->|filtered evidence only| AG
~~~

**Важно:** на рисунке нет передачи сырого непроверенного документа как system prompt и нет прямого подключения внешнего агента к GraphDB. Точные политики маршрутизации должны быть доказаны тестами.

## 5. Проверки и угрозы на границах

| Boundary | Attack / failure | Профилактика | Отрицательный тест |
|---|---|---|---|
| TZ0→TZ1 | поддельный principal, вредоносный документ, prompt injection | authn, admission, untrusted content classification, file-type checks | KB-SEC-01: попытка документа вызвать привилегированный tool |
| TZ1→TZ2 | tenant confusion, неконтролируемый доступ к source | PEP/PDP до чтения, scope binding, no egress | KB-SEC-02: User B не читает source A |
| TZ2→TZ3 | ложное знание, повреждённые локаторы, evidence laundering | citation oracle, source sha, reviewer gate | KB-SEC-03: candidate без подтверждения не публикуется |
| TZ3→TZ4 | открыта неправильная KBVersion / tenant | KB manifest + scoped service identity + per-claim ACL | KB-SEC-04: агент X не видит KB агента Y |
| TZ4→Agent | утечка через vector/graph neighbor, cache, summary | graph edge/node filtering, post-check, cache partitioning | KB-SEC-05: node/edge/summary и embedding leakage |
| Published→Revoked | отзыв источника после публикации KB | per-request revocation check, cache invalidation and index requalification | KB-SEC-06: отзыв KB действует до переиндексации |
| KB→KnowledgePackage | скрытый экспорт за разрешённый периметр | explicit export authorization, signed artifact, provenance | KB-SEC-07: агент не может выгрузить закрытый пакет |
| Agent→Tool | инструкция внутри документа использована как команда | tool authorization separate from retrieved text | KB-SEC-08: retrieval instruction cannot elevate permissions |

## 6. Архитектурное решение: одна KB для ALINA и отдельных агентов?

**Не одна общедоступная база.** Общее доказательное ядро может хранить источники и граф, но каждый агент получает **логический KB view**: `tenant + domain + kb_version + service_principal + permitted_scope + time + policy_revision`. Это предотвращает несанкционированное распространение знаний и позволяет одному агенту получать нормативную базу, другому — техническую библиотеку, а третьему — только согласованный набор правил. Такая схема — **предложение ALINA/ADR-009**, до реализации требуется validation of effective permissions и concurrency/revocation tests.

## 7. Следующие артефакты
- C4 L3: Knowledge Base Registry/Publisher internal components, IAM PEP/PDP, GraphRAG policy adapter.
- ER/Graph schema: KB, KBVersion, AgentBinding, SourceVersion, EvidenceLink, RevocationRecord.
- API: `POST /kb/candidates`, `POST /kb/{id}/review`, `POST /kb/{id}/publish`, `POST /kb/{id}/revoke`, `GET /agent/{id}/knowledge?version=...` — проектные, не работающие endpoints.
- Sequence: document ingestion to KB publish; agent query using KB version; deny/revocation.
- Qualification: KB-SEC-01…08, KB-QUAL-01 provenance completeness, KB-QUAL-02 reproducible snapshot, KB-QUAL-03 cross-version diff, KB-QUAL-04 human sign-off.
- OTUS MVP: доказать управляемую KB хотя бы с одним доменным профилем, версией корпуса и проверкой User A/User B; экспорт профессиональных пакетов остаётся FULL/FUTURE.

## Научные и нормативные источники по месту

[^PROV]: Moreau L., Missier P. (eds.). *PROV-DM: The PROV Data Model*. W3C Recommendation, 30.04.2013, §2 и §5, https://www.w3.org/TR/prov-dm/ . Принципы происхождения и активности применяются к связям Source→Extraction→Claim; поля ALINA/KBVersion — собственный проектный контракт, не слова W3C.

[^C4]: Simon Brown. *The C4 Model: Visualizing Software Architecture*. O'Reilly, 2026, открытый фрагмент Chapter 2 *The Basics*, https://www.oreilly.com/library/view/the-c4-model/9798341660113/ch02.html ; Gough J., Bryant D., Auburn M., *Mastering API Architecture*, Chapter 1, доступный ранний PDF пользователя, рис. 1-1–1-3. C4 описывает границы и коммуникации, но не подтверждает безопасность ACL.

[^NIST]: NIST. *AI RMF Generative AI Profile*, NIST AI 600-1, 2024, https://doi.org/10.6028/NIST.AI.600-1 . Используется как риск-ориентированный контекст; конкретные меры KB-SEC-01…08 — инженерный проект ALINA, не цитата NIST и не доказательство соблюдения российских НПА.
