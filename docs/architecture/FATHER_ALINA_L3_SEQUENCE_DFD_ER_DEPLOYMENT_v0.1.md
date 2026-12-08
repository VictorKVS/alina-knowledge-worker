# FATHER-ALINA-ARCH-DIAGRAMS-001 — C4 L3, Security DFD, UML Sequence, ER, Deployment

**v0.1 · 2026-12-07 · DESIGN / NOT QUALIFIED.** Источник C4 элементов: [канонический workspace](c4/alina.dsl), который дополнен шестью C4 Component views. Ниже — отдельные логические/поведенческие схемы; они не заменяют C4, не являются рисунком физической сертифицированной сети и нуждаются в проверки нотации. Методика C4 component view: [Structurizr cookbook](https://docs.structurizr.com/dsl/cookbook/component-view/), официальная документация, раздел *Component view*, прочитан публичный текст, 07.12.2026. IDEF0 функции A1–A4 остаются функциональной иерархией, не C4 container names.

## 1. C4 Level 3 — указатель шести представлений

| View key в DSL | Компоненты | История / обоснование | Проверка |
|---|---|---|---|
| ALINA-C4-L3-IAM | Identity Context, PDP, Rights/Lineage, Revocation Guard, Audit Adapter | [CMP-02](FATHER_CMP02_IAM_POLICY_ARCHITECT_DECISION_v0.1.md) | policy deny and revoke |
| ALINA-C4-L3-EVIDENCE | Claim Extractor, Provenance Linker, Graph Normalizer, Index Outbox | CMP-05/06 | unsupported claim and source provenance |
| ALINA-C4-L3-RETRIEVAL | Query Gate, Planner, Executors, ACL Filter, Context Composer | [CMP-08/09](FATHER_CMP08_09_GRAPHRAG_ARCHITECT_DECISION_v0.1.md) | deny graph edge/cache |
| ALINA-C4-L3-KB | Candidate, Manifest Registry, Publication Gate, Agent Binding, Revocation | [CMP-14](FATHER_CMP14_KB_LIFECYCLE_ARCHITECT_DECISION_v0.1.md) | immutable version and deny-at-read |
| ALINA-C4-L3-AGENT-DESIGN | Requirement Compiler, Prompt Designer, RAG Designer, Benchmark, Config Registry | [CMP-11/12](FATHER_CMP11_12_PROMPT_RAG_DESIGNER_ARCHITECT_DECISION_v0.1.md) | frozen test, version and review |
| ALINA-C4-L3-QUALITY | Citation Checker, Independent Eval, Human Review, Release Receipt | CMP-13 | no unsupported claim release |

**Статус C4 DSL:** на GitHub есть 28 L3 components, шесть именованных views и модель отношений. Официальный Structurizr CLI validate/export и визуальный review ещё не выполнялись. Наличие элемента в DSL означает только проектную структуру.

## 2. Security DFD — разделение границ доверия

~~~mermaid
flowchart LR
 subgraph TZ0["TZ0: Недоверенная внешняя зона"]
  USR["User / agent principal"]
  DOC["PDF, scan, source"]
 end
 subgraph TZ1["TZ1: Доверенная граница API/IAM"]
  API["API Gateway / PEP"]
  PDP["Identity / PDP + revocation"]
 end
 subgraph TZ2["TZ2: Извлечение и неутвержденное знание"]
  ING["Sandboxed Parser"]
  EV["Evidence Builder"]
  CND["KB Candidates / Graph Index"]
 end
 subgraph TZ3["TZ3: Независимое утверждение"]
  REVIEW["Citation+Independent Test+HITL"]
  KB["Approved KBVersion + AgentBinding"]
 end
 subgraph TZ4["TZ4: Изолированный запрос агента"]
  RAG["Policy-gated GraphRAG"]
  AG["Agent / Local LLM"]
 end
 subgraph TZ5["TZ5: Администрирование и защита"]
  AUD["Redacted audit + policy store"]
 end
 USR --> API
 DOC --> API
 API --> PDP
 PDP -->|admission only if allowed| ING
 ING --> EV
 EV --> CND
 CND --> REVIEW
 REVIEW -->|release decision and evidence| KB
 API -->|authenticated scoped request| RAG
 RAG --> PDP
 RAG --> KB
 RAG --> AG
 PDP --> AUD
 REVIEW --> AUD
~~~

**Trust invariants:**
- TZ0 source text cannot become system/developer role or a tool policy.
- TZ2 holds unreviewed candidate knowledge; no public agent direct access.
- TZ3 publication requires independent evaluation and authorised reviewer decision.
- TZ4 cannot directly read GraphDB/Qdrant; every derived source/node/edge and citation is permission-filtered.
- Revocation epoch checked at read *before* stale index/cache use. Audit does not carry raw PII, prompt secrets or full restricted documents.

**Справка по риску:** OWASP [LLM01 Prompt Injection](https://genai.owasp.org/llm2026/llm012026-prompt-injection/) (группа угроз), не подтверждение выполнения контроля ALINA. Полные меры ГИС/КИИ/ПДн — через [матрицу применимости](ALINA_RU_GIS_KII_PDN_GOST_REQUIREMENTS_v0.1.md).

## 3. Sequence S-KB-01 — документ → утверждённая KBVersion

~~~mermaid
sequenceDiagram
 actor Owner
 participant API
 participant IAM
 participant Ingest
 participant EV as Evidence
 participant KB
 participant QA as Independent Review
 participant Store as Version Store
 Owner->>API: register source with labels and permissions
 API->>IAM: admit principal/source
 alt admission denied
   IAM-->>API: DENY
   API-->>Owner: 403
 else admitted
   API->>Ingest: ingest(SourceVersion)
   Ingest->>EV: ContentBlocks + provenance
   EV->>KB: create KBCandidate(graph/index/source digests)
   KB->>QA: require citation + test + human decision
   alt missing TEST / unsupported source / denied
     QA-->>KB: REJECTED or REVIEW_REQUIRED
     KB-->>API: NOT_PUBLISHED
   else independently approved
     QA-->>KB: ReviewDecision + EvidenceReceipt
     KB->>IAM: authorize publication
     IAM-->>KB: ALLOW
     KB->>Store: commit immutable manifest atomically
     Store-->>KB: KBVersion + sha
     KB-->>API: Published KBVersion receipt
   end
   API-->>Owner: status and redacted receipt
 end
~~~

**Error gate:** if Policy unavailable / index revision mismatch / reviewer absent → no publication. Atomicity between metadata and vector/graph snapshots needs a selected consistency mechanism (ADR; currently OPEN).

## 4. Sequence S-AG-02 — агент → разрешённые знания

~~~mermaid
sequenceDiagram
 actor Agent
 participant API
 participant IAM
 participant KB
 participant RAG
 participant GRAPH as Graph/Vector
 participant LLM as Local LLM
 Agent->>API: query(agent_id, KBVersion, purpose)
 API->>IAM: authenticate and authorize
 alt DENY/unknown
   IAM-->>API: DENY
   API-->>Agent: 403
 else allowed
   API->>KB: resolve approved KBVersion+binding
   KB->>IAM: check policy and revocation epoch
   IAM-->>KB: effective scope
   KB-->>API: scoped manifest
   API->>RAG: bound QueryContext
   RAG->>IAM: authorize source/node/edge
   IAM-->>RAG: ALLOW / restricted scope
   RAG->>GRAPH: constrained retrieval
   GRAPH-->>RAG: candidates
   RAG->>IAM: post-check derived result and citation scope
   alt no evidence or forbidden
     RAG-->>API: NO_EVIDENCE / DENIED
     API-->>Agent: abstain or 403
   else supported
     RAG->>LLM: allowed context + fixed policies
     LLM-->>RAG: draft
     RAG-->>API: output + evidence links
     API-->>Agent: filtered answer + receipt
   end
 end
~~~

**Разграничение ролей:** в данном сценарии API возвращает лишь предварительно policy-filtered результат. Для юридически значимого или требующего экспертного решения отчёта обязательно выполнить независимый Review Gate перед выпуском, как в S-KB-01.

## 5. Sequence S-KB-03 — отзыв источника/KB, запрет до переиндексации

~~~mermaid
sequenceDiagram
 actor Admin
 participant IAM
 participant Registry as KB Registry
 participant Cache
 participant Index as Graph/Vector
 participant Query as Retrieval
 Admin->>IAM: revoke source/KB with reason
 IAM->>Registry: increment revocation epoch atomically
 Registry-->>IAM: receipt(epoch+1)
 IAM-->>Admin: revoked + audit receipt
 par async invalidation
   Registry->>Cache: invalidate old version
 and async index rebuild
   Registry->>Index: reindex affected derived objects
 end
 Query->>IAM: authorize old KBVersion (epoch mismatch)
 IAM-->>Query: DENY
 Note over Query,Index: No stale cache or index read may bypass DENY
~~~

Требует реальной проверки атомарности policy state и отказов сети; визуальный рисунок не доказывает работоспособность.

## 6. ER/Graph — минимальная предметная схема данных

~~~mermaid
erDiagram
 SOURCE_VERSION ||--o{ FRAGMENT : contains
 FRAGMENT ||--o{ EVIDENCE_LINK : anchors
 CLAIM ||--o{ EVIDENCE_LINK : supported_by
 CLAIM ||--o{ GRAPH_RELATION : participates
 KNOWLEDGE_BASE ||--o{ KB_VERSION : versions
 KB_VERSION ||--o{ KB_SOURCE_MEMBER : includes
 SOURCE_VERSION ||--o{ KB_SOURCE_MEMBER : referenced_by
 KB_VERSION ||--o{ AGENT_BINDING : accessible_by
 AGENT_BINDING }o--|| AGENT_DESIGN_MANIFEST : selected_in
 PROMPT_VERSION ||--o{ AGENT_DESIGN_MANIFEST : binds
 RAG_PROFILE_VERSION ||--o{ AGENT_DESIGN_MANIFEST : binds
 KB_VERSION ||--o{ REVOCATION_RECORD : can_be_revoked
 KB_VERSION ||--o{ REVIEW_DECISION : reviewed_as
~~~

Отдельный [JSON Schema contract](contracts/alina-core-draft.schema.json) фиксирует только обменные структуры. Физическая ER, нормализация, composite PK, transactional release, rights lineage и графовая онтология остаются предметом AR-05/ADR, не выведены этим рисунком автоматически.

## 7. Deployment — альтернативы DEP-0, DEP-1, DEP-2/3

~~~mermaid
flowchart TB
 subgraph DEP0["DEP-0 / единый локальный host — учебный MVP"]
  APP0["Modular Python API + IAM + KB + Agent"]
  OCR0["OCR/background worker"]
  GPU0["Local LLM GPU"]
  STORE0["SQL / Graph / Vector / source volumes"]
  APP0 --> OCR0
  APP0 --> GPU0
  APP0 --> STORE0
 end
 subgraph DEP1["DEP-1 / on-prem пилот"]
  IN1["Gateway + IAM"]
  WORK1["Ingestion + GraphRAG + Approval workers"]
  GP1["Isolated GPU Serving"]
  DB1["Versioned data stores + backup"]
  IN1 --> WORK1
  WORK1 --> GP1
  WORK1 --> DB1
 end
 subgraph DEP2["DEP-2/3 / корпоративное масштабирование"]
  LB2["Ingress / quotas"]
  API2["API + policy replicas"]
  WK2["Task queues / OCR / Index / Agent workers"]
  GPU2["GPU pool / scheduler"]
  HA2["HA metadata, graph, vector, object stores"]
  AUD2["Isolated audit / backup / DR"]
  LB2 --> API2
  API2 --> WK2
  WK2 --> GPU2
  WK2 --> HA2
  API2 --> AUD2
 end
~~~

**Нельзя:** считать эту диаграмму реализацией Kubernetes или аттестованной ГИС/КИИ. Инстансы, сети, порты, firewall/СКЗИ, RPO/RTO и реальное количество реплик требуют расчётных и испытательных исходных данных. Профиль regulated DEP-4 добавляется отдельным overlay после точного установления статуса конкретной системы.

## 8. История архитектурного решения и критерии приёмки

**2026-12-06:** C4 L1/L2 и IDEF0 разделены на functional/system views. **2026-12-07:** обнаружена необходимость отдельного KB Producer, Prompt/RAG Designer и всех trust gates; сформированы 28 компонентов на шести C4 L3 views. Теперь добавлены поведенческие схемы S-KB-01, S-AG-02, S-KB-03 и ER/DFD/DEP candidate. Это проектная история по Git/запросам, а не реконструкция коммерческого производства.

**Gate:** независимое моделирование C4 CLI, визуальный review, согласование потоков с SRS/BRD/RTM, реальные API schemas + tests, security+perf benchmark и выпущенный ADR. До этого статус DRAFT / NOT_APPROVED.


## HLD v0.2 — вертикальный срез по единому ТЗ (08.12.2026)
[ТЗ](../04_TECHNICAL_SPECIFICATION.md) TZ-M01–M16. Не изменяются имена C4 контейнеров и CMP. Логические границы сохраняются в модульном монолите; отдельные worker parser и LLM serving для ограничения ресурсов/доверия. SQL + object store authoritative, graph/vector projections закрыты от клиентов. Не публиковать внешние порты БД. Схема — проектное функциональное размещение, не формальный C4/DFD; базовый DSL остаётся неизменным.
```mermaid
flowchart TD
 U[Аналитик или агент] -->|HTTPS scoped request| G[API CMP01]
 G --> P[PDP CMP02]
 G --> W[Workflow CMP10]
 W --> I[Ingest CMP03-04]
 I --> E[Evidence CMP05-07]
 E --> K[KB CMP14]
 K --> Q[Review CMP13]
 Q -->|receipt| K
 W --> R[Retrieval CMP08-09]
 R --> K
 R --> L[Local LLM]
 L --> Q
 Q -->|checked draft| G
 K --> D[(SQL manifest)]
 E --> X[(Closed graph/vector)]
 R --> X
 P -.-> K
 P -.-> R
 P -.-> G
 classDef trust fill:#dbeafe,stroke:#2563eb,color:#172554
 classDef data fill:#ede9fe,stroke:#7c3aed,color:#2e1065
 classDef gate fill:#fef3c7,stroke:#b45309,color:#451a03
 class U,G,P trust
 class I,E,K,D,X,R,L,W data
 class Q gate
```
PDP applies to all resource reads/writes; dotted links show representative checkpoints only. CMP11/12/15/16 produce and bind approved agent tuple; CMP17/18 audit/provenance cross-cutting.
| Flow | Producer → consumer | Contract | Security / fault |
|---|---|---|---|
| H01 | CMP01→02/03 | trusted principal + upload admission | unknown scope: no read |
| H02 | CMP03→04 | SourceVersionRef + bounded file handle | sandbox, no internet, immutable bytes |
| H03 | CMP04→05→06/07 | ContentBlock→Claim/EvidenceLink→Graph/Index revision | derived ACL, candidate only |
| H04 | CMP06/07→14→13 | KBCandidate + pinned digests → ReviewDecision | no independent evidence: reject |
| H05 | CMP14→15/16 | KBVersion + AgentBinding | publish CAS and current epoch |
| H06 | CMP08→09→10 | RetrievalPlan → scoped evidence and bounded context | no forbidden paths / cache / fallback |
| H07 | CMP11/12→13→15 | prompt/RAG profiles + config fingerprint | sealed TEST, no self-approval |
| H08 | CMP10→13→01 | Draft + evidence + reviewer decision | final policy and receipt check; no raw streaming |
| H09 | CMP02/14→17/18 | revocation/manifest/audit event | transactional receipt, deny stale |
Physical design: single host, restricted API endpoint, internal network, workers non-root, read-only base FS with bounded scratch, serving network isolated without external egress, local durable volumes, encrypted backup when operationally applicable. Deployment specifics and security hardening require tomes 09/10/14; no production readiness claim. ADR-FTH-009/010/011 proposed. During restore keep API blocked until source hashes, active manifests, policy epoch and projection revisions reconcile. Existing official CLI validation and architectural CI refer to earlier snapshots; new diagram/render and actual runtime NOT_RUN.


## Детализация всех компонентов v0.4
[детальные модели 22 CMP](ALINA_COMPONENT_DETAILED_MODELS_v0.4.md): 22 DFD, 22 class views, 22 sequence views, 7 ER views. Границы доступа, data-flow и durable receipt в каждой карточке; логические store names не означают физические сервисы. C4 DSL не изменён; [CI 48155111128](https://github.com/VictorKVS/alina-knowledge-worker/actions/runs/48155111128) официально проверил DSL и экспортировал 10 C4 views. Новые Mermaid views проверены структурно по наличию и трассе, их визуальный рендер не подтверждён. Полный runtime deployment/нагрузка/изоляция NOT_RUN.
