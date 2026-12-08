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


## Том 08 — Информационная модель MVP v0.2 (08.12)
Назначение: проследить каждое утверждение до байтов источника, разрешения и процесса; не путать граф как проекцию с авторитетным реестром. [W3C PROV-DM §2.1.2](https://www.w3.org/TR/prov-dm/): derivation links generated and used entities; ALINA adds domain IDs, validity, rights and receipts. [Канонический контракт](contracts/alina-core-draft.schema.json) — 14 definitions; нижеследующие нормализованные relations — logical design (SQL migration/JSON schema change pending).
```mermaid
erDiagram
 SOURCE ||--o{ SOURCE_VERSION : versions
 SOURCE_VERSION ||--o{ CONTENT_BLOCK : contains
 CONTENT_BLOCK ||--o{ EVIDENCE_LINK : grounds
 CLAIM ||--o{ EVIDENCE_LINK : supported_by
 KB_VERSION ||--o{ KB_MEMBER : includes
 SOURCE_VERSION ||--o{ KB_MEMBER : represented_by
 KB_VERSION ||--o{ AGENT_BINDING : grants
 KB_VERSION ||--o{ AGENT_MANIFEST : pinned_by
 REVIEW_DECISION ||--o{ AGENT_MANIFEST : approved_by
```
| Object / storage | Key and required data | Constraints / lineage |
|---|---|---|
| Tenant, Principal, Policy (SQL) | tenant_id, principal_id, purpose, revision, epoch, validity | all scopes derive server-side; unique scoped principal; deny unknown |
| ContentObject (immutable store+SQL) | tenant_id, object_id, sha256[64 hex], size_bytes ≥0, storage_ref | SHA not identity across tenants; compare bytes on collision; no overwrite |
| IntakeEvent (SQL) | tenant_id, delivery_key, object_id, source metadata, time, receipt | unique(tenant,delivery_key); conflict if key reused for other bytes/purpose |
| Source / SourceVersion (SQL) | scoped source_id, edition_id, object_id, sha256, classification, policy_revision, effective_from/to, status | immutable edition; valid_to > valid_from (if supplied); historical dates and ingestion time separate |
| ContentBlock (SQL/object projection) | source_id, edition_id, block_id, locator_type/page/region/offset, text_hash, extractor_rev, coverage | stable locator within immutable edition; page 1-based, typed structural locators for nonpage; offsets [start,end); no fake page |
| Claim and EvidenceLink (SQL/graph projection) | claim_id, type, text, valid period, status, evidence links; link source_id, edition_id, locator, fragment_sha256 | evidence may SUPPORT/REFUTE/CONTEXT, source evidence mandatory for verified; candidate not fact |
| GraphNode/Edge (graph) | tenant, revision, node_id/edge_id, type, ground_set, validity, status | both edge endpoints same authorized scope; all ground IDs resolvable; no silent merge |
| IndexManifest (SQL + vector projection) | tenant/index_rev, embedding_rev, dimension, count, source digest, status | fixed dimension; per point source/version/hash/ACL lineage; vectors never authoritative for permission |
| KBCandidate/KBVersion (SQL) | kb_id, tenant, sources, graph/index revisions, policy revision, candidate/manifest hash, status, epoch | immutable manifest; published only via review/transaction; KBMember many-to-many source-version |
| AgentBinding (SQL) | agent_id, principal_id, tenant_id, kb_id/version, scope, purpose, expires_at, policy_revision | tenant and purpose match; deny expired, revoked/deprecated (unless explicitly allowed, MVP deny) |
| PromptTemplateVersion/RAGProfileVersion (SQL) | immutable versions and prompt SHA; KB reference, top_k, hops, context budget, policy rev | candidate vs approved separate; prompt output/tool schema references pinned |
| AgentDesignManifest / ReviewDecision (SQL) | tuple KB/prompt/RAG/model/policy, manifest digest, evidence_receipt, status; reviewer, decision, candidate hash | independent reviewer; positive receipt binds exact candidate, not merely same name |
| SessionMemory (SQL) | tenant/principal/agent/session/item, source refs, kind, created/expiry, status | scope and lineage, TTL; no promotion of conversation to source truth |
| Run/Receipt/Revocation (SQL) | trace/run/idempotency, expected/actual or result status, timestamp, actor, revision, hash; revoke epoch/reason | unique operations, durable audit/outbox; append-only history subject to retention |
All primary/foreign keys tenant-scoped even where a UUID is globally unique; database adapters must never accept arbitrary tenant from user JSON. FK reference to original versions, no cascading deletion of audit history without policy. New policy restrictions affect old derived records; effective_read = mandate ∩ current source permissions ∩ derivation grounds ∩ active KB binding. Search index and graph projection never widen ACL. For an edge all endpoint and evidence grounds must permit path exposure; summaries inherit intersections, not unions.
### Жизненный цикл и восстановление
Immutable source/manifest on admission; candidate statuses CANDIDATE/REVIEW_REQUIRED/VERIFIED/REJECTED; KB APPROVED/PUBLISHED separate; revoke epochs monotonic in authority. Projection build state PENDING→BUILDING→READY or FAILED; ready ≠ published. No direct GraphDB/vector API to consumer. Deletion: expire memory logically at deadline; physical deletion follows approved retention, backups accounted; evidence revocation is logical deny first, not pretending erase from prior recipients. Signed backup manifest records hashes and policy epoch; restore denied until reconcile all projections and audit. Migration: version vN+1, reader compatibility check, backfill side-by-side, transactionally flip pointer after verification; rollback to previously compatible allowed version only, no revoked snapshot resurrection. 
### Domain example and oracle
REG-01 v2 p.3 requirement Q monthly; ACT-07 p.1 confirms July, ACT-08 confirms August. Claim C1 requirement; C2/C3 monthly evidence. Edges REQUIRES and SATISFIES scoped to period. September has no evidence, output UNKNOWN. Revoking ACT-08 increments epoch and denies any dependent KB/path/report until re-review and rebuilt revision. Check TZ-T03/T04/T07/T12/T16: source digest mismatch, broken FK, scope collision, stale derived cache, expired memory. Schema semantic tests for previous v0.1 exist in CI; new logical ERD/migrations and reference tests NOT_RUN.


### Машиночитаемая типизация 0.3 и семантические ограничения
[Единая схема](contracts/alina-core-draft.schema.json) дополнена типами SourceHandle/IntakeReceipt, ContentBlock/PageCoverage/ParseResult (PDF), TextContentBlock/TextParseResult (TXT/MD; нормализованные UTF-8 offsets [start,end) без номера страницы), ClaimCandidate, GraphDelta/GraphRevision, IndexManifest, RetrievalPlan/EvidenceContext/GraphPathProof, DraftReport/SessionMemory, AuditEvent/AuditReceipt, EvaluationReceipt/ProvenanceManifest. Оригинальные 14 типов сохранены. [Реестр](contracts/alina-domain-ports.json) связывает 18 портов с ТЗ. JSON Schema проверяет форму, границы и условные поля; следующие межзаписные инварианты проверяются чистыми функциями [reference oracle](../../tools/architecture/validate_domain_invariants.py): полнота страниц, покрытие нормализованного текста, равенство количества индекса, epoch/policy/KB/path/budget, digest и независимость review, память scope/TTL. Hash и нормализованный offset не заменяют ссылку на неизменяемые оригинальные байты: parser_revision должен закреплять способ нормализации и соответствие оригиналу; реальный parser adapter это ещё не доказал. Схемы не моделируют физическое хранилище, криптографическую подпись, фактический IAM, SQL transaction, полный набор графовых типов и FULL. Эти свойства остаются предметом реализации/испытаний. 


## Том 08 — ER-детализация и FULL типизация 0.4
[детальные модели 22 CMP](ALINA_COMPONENT_DETAILED_MODELS_v0.4.md), ER-01–07: tenant-scoped PK/FK; связь версий source/representation/claim/evidence/graph/index/KB/manifest/run/audit; FULL ProfileMethod, ExpertOpinion, TemporalSplit, ForecastPair, ExportMember с отдельными version/hashes. [JSON Schema](contracts/alina-core-draft.schema.json) сохраняет прежние 76 defs, добавляет 23 (99 суммарно). [FULL ports](contracts/alina-full-ports.json) отдельно от MVP. Forecast records различают event_at и available_at; evaluator передаёт predictor только train. Export manifest включает разрешённые относительные имена, digest, license, scope; signature_ref и receipt обязательны, но их криптографическая проверка — runtime gate. Все FK и cardinalities логические; физические миграции, транзакции, restore/reconcile, доступ и purge требуют реализации. [CI 48155111128](https://github.com/VictorKVS/alina-knowledge-worker/actions/runs/48155111128) — 71 статических/контрактных тестов, не SQL/GraphDB/vector runtime.
