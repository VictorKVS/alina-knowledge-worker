# FATHER-ALINA-PROGRAM-DESIGN-001 — Полное проектирование программных блоков и интерфейсов

**Редакция v0.1 / 07.12.2026 / DRAFT (not implemented).** Цель — преобразовать функциональные возможности полной ALINA в независимые **контракты модулей**, с указанием размещения, входов/выходов, алгоритмов, безопасности и испытаний. Документ — следующий инженерный слой после [C4](c4/alina.dsl), [AR-plan](ALINA_ARCHITECTURE_WORKPLAN_v0.1.md), [паспорта блока](ALINA_BLOCK_PASSPORT_CONTRACT_v0.1.md). Не путать «модуль», «C4 container» и «отдельный Docker-контейнер».

## 1. Архитектурная дисциплина FATHER

Каждый блок имеет Component-ID, requirements/ADR/source ID, назначенного владельца, контракты data/functional/security/qualification, версию API/schema, ошибки и запреты, оценку ресурсов, observability, evidence и тесты; релиз не допускается без подписанного решения. Определение технических способов, а не только схем: `BR/REQ → алгоритм → component/port → data schema → error/security → test → evidence → release`.

### Композиция, не 20 микросервисов
Первый локальный MVP разумно рассматривать как модульный FastAPI/Python контур с выделенными boundary **API/IAM**, **Ingest/Knowledge**, **Retrieval/Agent**, **Review/KB Release**, локальным **LLM engine** и внешними data stores. Выделение дополнительного процесса допускается по независимому масштабированию, fault/security boundary и измеренной стоимости. Это **кандидат ADR-FTH-001**, а не уже принятое технологическое решение. Полная C4 L2 модель содержит логические способности; количество физических процессов определяет Deployment/ADR отдельно.

## 2. Реестр программных блоков FULL и MVP

| ID | Программный блок / ответственная функция | Вход → результат (контракт-кандидат) | Важнейшая граница ИБ | MVP / FULL |
|---|---|---|---|---|
| CMP-01 | User/API Gateway | UserRequest/Upload → JobReceipt, Report | identity, rate, tenant, payload admission | MVP |
| CMP-02 | Identity / Policy Engine | Principal+Resource+Action+Context → PolicyDecision | deny by default, versioned ACL, auth independent from LLM | MVP |
| CMP-03 | Source Registry | SourceArtifact+labels → SourcePassport/SourceVersion | source rights, editions, SHA-256, immutable raw | MVP |
| CMP-04 | Multimodal Parser | SourcePassport → ContentBlock+Locator+Defects | sandbox parser, no document execution, coverage | MVP |
| CMP-05 | Evidence Extractor | ContentBlocks+DomainProfile → ClaimCandidate+EvidenceLink | untrusted evidence never VERIFIED automatically | MVP |
| CMP-06 | Graph Builder | Claims/relations → GraphDelta+Snapshot | node/edge labels, no permission widening, idempotency | MVP |
| CMP-07 | Embedding / Indexer | Authorized fragment snapshot → IndexManifest | original ACL lineage, revocation, batch isolation | MVP |
| CMP-08 | Retrieval Planner | Query+principal+KBVersion → RetrievalPlan | policy checked before and after retrieval, budgets | MVP |
| CMP-09 | Graph/Vector Retriever | Plan → EvidenceContext+GraphPathProof | forbid inaccessible neighbor/summary/cache | MVP |
| CMP-10 | Agent Workflow / Planner | UserTask+EvidenceContext → AgentRun+DraftReport | bounded steps/tools, checkpoints, prompt boundary | MVP |
| CMP-11 | Prompt Designer | AgentRequirement+KBVersion → PromptCandidate | system-level rule authoring requires approval | MVP minimal |
| CMP-12 | RAG Profile Designer | KB+benchmark+goal → RAGProfileCandidate+EvalPlan | fixed TEST set, candidate not published | MVP minimal |
| CMP-13 | Quality/Evidence Validator | Draft+citations+policy → ReviewCandidate+Defects | source verification and refusal, no unsupported claims | MVP |
| CMP-14 | KB Lifecycle Manager | KB Candidate+EvidencePassport+Review → KBVersion/Release/Revocation | maker-checker, immutable version, scoped access | MVP minimal |
| CMP-15 | Agent Config Registry | KB+Prompt+RAG+Model+Policy → AgentDesignManifest | signed approval, compatibility and rollback | MVP minimal |
| CMP-16 | Agent Knowledge API | AgentBinding+Question → ScopedEvidence | agent service auth, no raw GraphDB access | MVP minimal |
| CMP-17 | Observability / Audit | Events+Trace → AuditReceipt/Metrics | minimization, no sensitive prompts in logs | MVP |
| CMP-18 | Source/Model/Build Provenance | hash+dependency+release → SBOM/ProvenanceManifest | integrity, ownership, approved tools | MVP |
| CMP-19 | Professional Profile Factory | Role/competency/studies → DomainProfile/MethodPackage | reviewer mandate and licensing | FULL |
| CMP-20 | Expert Commissions and Research Lab | ExpertGoal+evidence → competing hypotheses/results | independence, conflict of interest | FULL |
| CMP-21 | Forecast/Backtesting | Dataset+hypotheses → Forecast+Validation | temporal leakage and reproducibility | FULL |
| CMP-22 | Knowledge Package Export | Approved agent profile/config/KB → controlled package | signed export, data segregation, license/ACL | FULL |

**Инвариант:** CMP-ID — логический компонент; может быть реализован как Python пакет внутри одного процесса. CAP/IDEF0/C4 mapping фиксировать отдельно до кода. Контракт-кандидат не означает существующий JSON Schema. Названия компонентов стабильны для дальнейшей RTM.

## 3. Модульный план реализации (разработка, не фиктивная готовность)

| Модуль / proposed path | Контракт и функции | Зависимости | Порядок / gate |
|---|---|---|---|
| `alina/core/contracts` | Pydantic types, JSON Schema, versioning, errors, common IDs | Python, validation | P0: validate schemas and negative fixtures |
| `alina/security/policy` | `authorize(principal, resource, action, ctx)->Decision` | IAM, metadata | P0: deny-first, revocation |
| `alina/intake` | `register(source, policy)->Passport` + parser worker | object/SQL, sandbox | P1: page+table+hash+defect |
| `alina/evidence` | `extract(blocks)->Claims`, `normalize()->GraphDelta` | local LLM, policy | P1: provenance exact locator |
| `alina/knowledge` | `publish(candidate,review)->KBVersion`, `revoke()` | source/index/graph/iam | P2: maker-checker and source revocation |
| `alina/retrieval` | `query(principal,kb,plan)->EvidenceContext` | graph/vector/Policy | P2: graph-path proof and ACL |
| `alina/agent` | stateful agent, tool gateway, limited memory | retrieval, local model | P3: bounded and replayable |
| `alina/agent_designer` | prompt and RAG candidates / evaluation manifest | KB, eval, policy | P3: A/B, TEST isolation |
| `alina/review` | citations, report, human release decision | provenance, policy | P3: unsupported claim refused |
| `alina/platform` | metrics/logging, CI, SBOM, backup, deployment | all runtime | P0–P4 crosscutting |
| `alina/profiles` and `alina/research` | role profiles, method registry, experiments | core services | FULL after MVP qualification |

Paths are proposed; **do not create empty code skeletons** before ADR and contract gate. DevSecOps, threat-modeling and automated tests enter P0; not deferred until production.

## 4. Обязательная последовательность каждого вызова (C4 Dynamic candidate)

~~~mermaid
sequenceDiagram
 actor User
 participant API
 participant IAM
 participant KB
 participant RET as GraphRAG
 participant AG as Stateful Agent
 participant QA as Review
 User->>API: request(principal, KBVersion, task)
 API->>IAM: authorize(query, resource, purpose)
 alt DENY or unknown
  IAM-->>API: DENY
  API-->>User: 403 + redacted audit ID
 else allowed
  API->>KB: resolve published KBVersion + AgentBinding
  KB->>IAM: check version/scope/revocation
  KB-->>API: immutable manifest and permitted scope
  API->>AG: start task / trace ID
  AG->>RET: query + policy + scope
  RET->>IAM: authorize chunks/nodes/edges
  RET-->>AG: allowed EvidenceContext + locators
  AG->>QA: Draft + citation mapping
  QA->>IAM: authorize release
  alt not grounded / not approved
    QA-->>API: REVIEW_REQUIRED or REJECTED
  else approved
    QA-->>API: Report + EvidenceReceipt
  end
  API-->>User: policy filtered response
 end
~~~

**Допущение модели:** внешний агент не получает прямого сетевого соединения с graph/vector stores. Производное знание и summary нельзя публиковать без полномочий всех релевантных первичных источников; требуемая policy algebra фиксируется ADR и тестируется.

## 5. Definition of Done блока

1. Source-local references from OTUS/book/GOST/НПА with applicability and exact locator.
2. IDEF0/C4 L3/component boundary; input+output OpenAPI/JSON Schema; state/error mapping; minimum positive and negative test; resource budget and scaling signal.
3. Traceable test evidence: versioned sample corpus, SHA, policy revision, Git commit, model/quant, benchmark/latency, CI logs.
4. Security gate (no User-B leak/no prompt privilege escalation/no stale revoked KB); change impact and rollback.
5. Human architect/security/QA decision, not just passing unit tests.

## 6. Библиография и проектные ограничения по месту

- Для C4 и разделения логического контейнера/физического процесса: Simon Brown, *The C4 Model*, O'Reilly 2026, [официальный фрагмент Chapter 2](https://www.oreilly.com/library/view/the-c4-model/9798341660113/ch02.html) (SECTION_FRAGMENT_READ). Gough/Bryant/Auburn, *Mastering API Architecture*, ранний PDF пользователя, Chapter 1 Figures 1-1–1-3.
- Provenance at every transformation: W3C PROV-DM Recommendation 2013, [§2–5](https://www.w3.org/TR/prov-dm/) — basis; ALINA's ACL and KnowledgeBaseVersion are own design.
- Retrieval variants: Lewis et al. [RAG, NeurIPS 2020](https://papers.nips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html); Edge et al. [GraphRAG](https://arxiv.org/abs/2404.16130), both ABSTRACT-level references, do not certify effectiveness.
- Security-by-design under GOST 56939-2024 and local Russian applicability: [regulatory register](ALINA_RU_GIS_KII_PDN_GOST_REQUIREMENTS_v0.1.md). Concrete clause mapping TODO.

**Следующее:** C4 L3 для CMP-02, CMP-05/06, CMP-08/09, CMP-11/12, CMP-14/15, затем OpenAPI+JSON Schema + contract-tests and official render. Для масштабирования используйте [ALINA_CAPACITY_ECONOMICS_v0.1.md](ALINA_CAPACITY_ECONOMICS_v0.1.md).
