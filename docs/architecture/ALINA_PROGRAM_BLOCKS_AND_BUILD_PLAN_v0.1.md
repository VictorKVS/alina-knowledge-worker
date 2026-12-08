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


## Том 07 — LLD вертикального среза v0.2: функции, состояния и отрицательные оракулы (08.12)
[ТЗ](../04_TECHNICAL_SPECIFICATION.md); интерфейсы ниже — Python domain ports, **проектный контракт**, не новые публичные REST endpoints. Общий ctx = trusted principal/tenant/purpose/policy_revision/epoch/trace. Все защищаемые методы принимают его от server middleware. Ошибка типизирована (DENIED, BLOCKED, INVALID, CONFLICT, REVIEW_REQUIRED, NO_EVIDENCE, TIMEOUT), без раскрытия закрытого объекта. Публичный API error mapping уточняется в томе 09.
| CMP | Метод / I→O | Детерминированный алгоритм и отказ | Инвариант / oracle |
|---|---|---|---|
| 01 | admit(request, ctx) → JobReceipt | validate schema/limit; authorize action+target; bind idempotency key to request hash and tenant; enqueue once. mismatch CONFLICT | TZ-T01/T08: дубликат не создаёт job |
| 02 | decide(ctx, resource, action) → PolicyDecision | check principal validity, tenant, purpose, scope, denies, all dependency labels, epoch; absent → deny; persist decision receipt | TZ-T06/12: deny before read, revoked deny |
| 03 | register(handle, ctx) → SourceVersionRef | admit; immutable bounded copy; SHA256 stream; compare bytes in tenant on digest collision; commit object+intake/outbox | TZ-T01: changed bytes cannot reuse identity |
| 04 | parse(source, profile, ctx) → ContentBlock[], coverage | validate type by content; iterate each page/region; text-first if usable, else OCR; bounded worker; record missing/blank distinction | TZ-T02: mixed PDF no double/omitted page; no execution |
| 05 | extract(blocks, profile, ctx) → ClaimCandidate[] | constrain output schema; classify observation/interpretation; match original substring or mark unresolved; add locator and hash; no automatic verification | TZ-T03: unsupported candidate excluded from verified |
| 06 | apply(delta, revision, ctx) → GraphRevision | normalize within tenant; stable keys from evidence+type; reconcile duplicates; store conflicts as typed edges; derive ACL from all grounds; atomic version publish separate | TZ-T03/T07: cross-scope merge forbidden |
| 07 | build_index(block_ids, revision, ctx) → IndexManifest | authorize each block; batch with bounded token limit; embed pinned model; deterministic index keys incl revision; verify count+digest; commit ready projection | TZ-T04: mismatch count blocks READY |
| 08 | plan(query, kb, ctx, budget) → RetrievalPlan | classify exact/semantic/relational; resolve published binding; select authorized mode, k=10, hops≤2 (candidate), deadline; no hidden failover | TZ-T07/T15: unsupported mode denied |
| 09 | retrieve(plan, ctx) → EvidenceContext | apply policy filter before candidate search; validate graph paths node+edge+ground; score/reorder stable ties; limit tokens; post-check all output metadata and epoch | TZ-T07/T12: no restricted intermediate path |
| 10 | execute(task, config, ctx) → DraftReport | state machine; pin tuple; use allowed tools only; checkpoint receipt after each side effect; context bounded; local LLM; validate schema; stop on limit or revoke | TZ-T08/T11/T16: timeout not DONE |
| 11 | propose_prompt(requirement, kb, ctx) → PromptTemplateVersion | compose approved instructions separate from untrusted data; validate slots and allowed tools; hash canonical version; status CANDIDATE | TZ-T09/T14: input cannot alter tools |
| 12 | propose_rag(requirement, dev, ctx) → RAGProfileVersion | compare lexical/dense/hybrid/graph on DEV; freeze criteria and candidate; submit to CMP13 for TEST; never read TEST labels | TZ-T10/T15: optimizer denied TEST |
| 13 | evaluate(candidate, sealed_test, ctx) → ReviewDecision | check citations against authorized source version; verify independent actor; evaluate thresholds and critical defects; bind receipt to exact candidate digest | TZ-T05/T10/T11: critical defect blocks release |
| 14 | publish(candidate, review, ctx) → KBVersion | check all digests and independent approval, current epoch; CAS active pointer + outbox in SQL; revoke transactionally | TZ-T05/T12: lost receipt, stale index fail closed |
| 15 | bind_config(kb,prompt,rag,model,policy,receipt,ctx) → AgentDesignManifest | compatibility check tuple and hashes; no implicit latest; independent receipt; persist immutable version; rollback requires current authorisation | TZ-T09: one altered field invalidates receipt |
| 16 | query_agent(binding, query, ctx) → ScopedRetrievalResponse | derive identity from auth; check binding tenant/principal/expiry/current revocation; call CMP08/09; finalize no forbidden fields | TZ-T06/T12: cross-agent deny |
| 17 | record(event,ctx) → AuditReceipt | allowlisted event metadata, redaction before sink; durable append/dedup; correlation by trace; authoritative receipt failure blocks protected output | TZ-T13: secret sentinel absent |
| 18 | attest(artifact,build,ctx) → ProvenanceManifest | hash stable artifacts, pin dependencies/model/license, SBOM and provenance; signature verification at release; never claim a hash proves authorship | TZ-T13: modified build/artifact invalidates manifest |
FULL-only: CMP19 curate_profile(role,evidence)→reviewed MethodPackage; CMP20 evaluate_hypotheses(mandates,evidence)→separate opinions, conflict disclosed; CMP21 backtest(data,cutoff,model)→temporal split metrics, no future leakage; CMP22 export(approved_manifest,scope)→signed package only on separate explicit authorization. None part of first-slice acceptance.

### Critical path specification
```mermaid
stateDiagram-v2
 [*] --> CREATED
 CREATED --> ADMITTED: authorize
 CREATED --> BLOCKED: deny
 ADMITTED --> RUNNING
 RUNNING --> REVIEW_REQUIRED: insufficient evidence
 RUNNING --> READY_DRAFT: complete validated candidate
 RUNNING --> FAILED: fault or timeout
 RUNNING --> CANCELLED: cancel
 READY_DRAFT --> RELEASED: policy recheck and receipt
 READY_DRAFT --> BLOCKED: revoke or denial
 REVIEW_REQUIRED --> BLOCKED: reject
 REVIEW_REQUIRED --> RUNNING: new reviewed attempt
```
RELEASED means allowed draft delivery or finalized report with required human decision; distinguish result_kind. Any retry creates separate run ID and references previous run, reuses idempotent keys for action, rechecks permissions. Do not continue after cancellation. No partial sensitive token streaming. Limits: max raw file 10 MiB, max 1000 pages/corpus; query 180s incl timeout, max 10 tool calls and 2 retries (proposed), max 2048 context tokens for retrieval benchmark; inference concurrency 1. Resource exhaustion → safe receipt/blocked. 
### LLD concurrency pseudocode: publish and release 
```text
publish(candidate_id, review_id, server_ctx):
  authorize(server_ctx, candidate_id, "publish")
  check immutable graph/index/source digests and independent review
  begin SQL transaction
  lock relevant tenant policy epoch and KB registry
  recheck actor, dependencies, review fingerprint, current epoch
  compare-and-swap expected version; insert published manifest
  insert required audit/outbox receipt, commit
  return published ref only after commit
release(draft, ctx):
  begin short SQL transaction locking policy epoch
  recheck all dependencies and current binding; if deny return safe refusal
  verify exact approved config, output schema, evidence and required human review
  persist delivery receipt and grant single bounded delivery; commit
  recheck at actual output boundary; revoke before emission -> deny
```
Output boundary and revoke serialize on implementation-defined gate with no protected bytes sent before authorization; lock duration and network backpressure bounded, otherwise abort. Earlier delivered bytes cannot be recalled. Crash tests at each durable stage and parallel operations are mandatory. Full per-component formal IDEF0/Class/Sequence/ER, exact schemas, source algorithm complexity, independent executable tests still OPEN; not claim 25/25. Design choices refer ADR-FTH-009–011 and baseline documents, no code changed.


## Том 07 — ICOM и декомпозиция функций CMP-01–22 (редакция 0.3)
Проектные листы IDEF0 на уровне компонентов: I = преобразуемый вход, C = управляющие ограничения, O = выход, M = механизм. Каждый подпроцесс последовательно использует только разрешённые выходы предыдущего, не получает права из данных. Это текстовые ICOM-листы, а не утверждённые графические модели. MVP-порты и их точная типизация: [реестр](contracts/alina-domain-ports.json), [канонические схемы](contracts/alina-core-draft.schema.json). FULL не входит в испытания MVP.

| CMP | I — вход | C — управление | O — выход | M — механизм | Декомпозиция функции / внутренние подпроцессы |
|---|---|---|---|---|---|
| 01 | запрос/доставка | TZ-M01/08, admission limit, identity | JobReceipt/ошибка | API middleware, durable job queue | проверить форму → авторизовать → сопоставить ключ доставки → записать job/receipt |
| 02 | principal, resource, action | tenant, deny, ACL, purpose, epoch | PolicyDecision/receipt | policy repository, evaluator, audit sink | проверка principal → пересечение scope всех оснований → проверка отзыва → фиксация решения |
| 03 | разрешённый handle, bytes | TZ-M01, размер ≤10 MiB, SHA256, лицензия | IntakeReceipt, SourceVersionRef | bounded stream, immutable object store, SQL | принять поток → вычислить digest → сравнить существующий объект → записать версию и delivery |
| 04 | версия источника | sandbox, timeout, bounded page range | ParseResult, ContentBlock, defects | локальный text parser/OCR, page enumerator | проверить тип → выбрать parser из allowlist → извлечь по страницам → reconcile coverage |
| 05 | блоки и профиль | источник неизменяем, exact locator, no auto-verified | ClaimCandidate[] | local model/rule extractor, substring checker | выделить утверждение → классифицировать → привязать evidence → проверить локатор или пометить дефект |
| 06 | GraphDelta, base revision | ACL intersection, stable keys, conflict retention | GraphRevision | deterministic normalizer, versioned graph store | разрешить grounds → нормализовать узлы → выделить тип связей → записать новую ревизию |
| 07 | блоки, graph revision, model | pinned weights, ACL lineage, count/digest | IndexManifest | bounded batch embedder, staging projection | отфильтровать до embedding → вычислить векторы → записать staging → сверить count/digest |
| 08 | вопрос, KBVersion, budget | published KB, binding, top_k/hops/context/time | RetrievalPlan | deterministic router, policy snapshot | проверить версию → классифицировать запрос → выбрать разрешённый режим → закрепить budget/epoch |
| 09 | RetrievalPlan | pre/post ACL, all path grounds, bounded k | EvidenceContext | FTS/vector/graph adapters, context packer | prefilter → search → validate path and grounds → stable ranking → final policy recheck |
| 10 | задача, config, memory | pinned manifest, tool allowlist, no egress, step limit | DraftReport | state machine, local inference, durable receipts | pin config → retrieve → invoke allowed tool → validate draft → persist receipt |
| 11 | requirement, KBVersion | author cannot grant tools, versioned policy | PromptTemplateVersion CANDIDATE | template registry, slot validator | разделить system/data → проверить slots/tools → digest → сохранить кандидат |
| 12 | requirement, KB, DEV split hash | DEV only, frozen criteria, no TEST labels | RAGProfileVersion CANDIDATE | evaluation harness, candidate registry | выбрать параметры → сравнить DEV режимы → закрепить candidate → передать независимому evaluator |
| 13 | candidate digest, sealed TEST handle | reviewer mandate, test isolation, critical defects | EvaluationReceipt | independent evaluation runner, rubric, reviewer registry | проверить независимость → запуск frozen TEST → подсчитать метрики → связать decision с digest |
| 14 | candidate, review, expected version | current policy, maker/checker, CAS, audit | KBVersion | SQL transaction, registry, outbox | reconcile projection → verify receipt → lock epoch/CAS → commit pointer + audit |
| 15 | KB/prompt/RAG/model, review | exact hashes, compatibility, current approvals | AgentDesignManifest | config registry, verifier | проверить tuple → проверить receipt → закрепить manifest → предоставить immutable version |
| 16 | binding, query | authenticated agent, scope/purpose/expiry, no raw storage | ScopedRetrievalResponse | service auth, CMP08/09, response filter | resolve identity → validate binding → retrieve → final filter/receipt |
| 17 | allowlisted event | redaction, fail-closed mandatory audit, dedup | AuditReceipt | durable append store, trace correlator | allowlist event → redact → dedup/append → return receipt |
| 18 | artifact, digest, build | pinned dependency/model, license, hash not identity | ProvenanceManifest | manifest generator, SBOM, signer/verifier | hash artifact → resolve dependency/license → build manifest → verify signature at release |
| 19 | role, competence evidence | mandate, licenses, reviewed methods | MethodPackage | taxonomy registry, human reviewer | classify role → select competence → link evidence → review package |
| 20 | hypotheses, mandates, evidence | conflicts of interest, independent opinions | research report + dissent | research ledger, human commission | check mandate → parallel independent evaluation → compare → record divergence |
| 21 | dataset, cutoff, model | event-time split, no future features | backtest validation | temporal splitter, scoring harness | freeze timestamp → fit prior data → predict held-out periods → quantify errors/uncertainty |
| 22 | approved manifest, scope | explicit export authorization, rights/license, no silent sharing | signed knowledge package | export boundary, redaction checker, signer | resolve dependencies → authorize all → redact/serialize → sign and audit |

### Автоматы состояний артефактов (не состояния HTTP)
Начальное состояние каждой операции — NEW; неизвестное/отсутствующее состояние считается недействительным. Успех требует обязательной квитанции там, где защищённый доступ или публикация. Состояния FAILED/BLOCKED являются терминальными для попытки; повтор имеет новый attempt ID и исходный idempotency key для побочных эффектов.

| CMP | Основные переходы и охрана | Недопустимый переход → отказ |
|---|---|---|
| 01 | NEW → ADMITTED (auth + key) → RUNNING → READY_DRAFT → RELEASED (receipt) | NEW → RELEASED; изменённый digest того же key → CONFLICT |
| 02 | NEW → EVALUATED → ALLOW/DENY/INDETERMINATE; только ALLOW grant | INDETERMINATE → ALLOW без новой проверки |
| 03 | NEW → STREAMED → HASH_VERIFIED → REGISTERED (object + delivery commit) | HASH_VERIFIED → REGISTERED при конфликте bytes |
| 04 | NEW → PAGE_PROCESSING → RECONCILED → COMPLETE либо REVIEW_REQUIRED | COMPLETE при непокрытой странице |
| 05 | NEW → EXTRACTED → CANDIDATE либо REVIEW_REQUIRED | CANDIDATE → VERIFIED без независимой проверки |
| 06 | NEW → STAGED → REVISION_WRITTEN (CAS) | смена active KB при staging |
| 07 | NEW → BATCHING → STAGED → READY (count/digest) | READY при несовпадении количества |
| 08 | NEW → AUTHORIZED → VERSION_PINNED → PLAN_READY | разрешение по непубликованной/отозванной KB |
| 09 | NEW → FILTERED → SEARCHED → VERIFIED → FOUND/NO_EVIDENCE/REVIEW_REQUIRED | FOUND при stale epoch/path |
| 10 | NEW → RUNNING → READY_DRAFT/REVIEW_REQUIRED/FAILED/CANCELLED | READY_DRAFT после отмены/timeout |
| 11 | NEW → COMPOSED → CHECKED → CANDIDATE | автоматическое APPROVED |
| 12 | NEW → DEV_EVALUATED → CANDIDATE → SUBMITTED | чтение TEST, автоматическое APPROVED |
| 13 | NEW → INDEPENDENCE_CHECKED → TEST_EVALUATED → APPROVED/REJECTED/REVIEW_REQUIRED | APPROVED при critical_defects >0 |
| 14 | CANDIDATE → REVIEWED → PUBLISHED → REVOKED/DEPRECATED | REVOKED → PUBLISHED без новой версии и проверки |
| 15 | CANDIDATE → COMPATIBLE → APPROVED → REVOKED | замена поля approved manifest |
| 16 | NEW → BINDING_VALID → RETRIEVED → FILTERED → DELIVERED | доставка после отзыва |
| 17 | NEW → REDACTED → DURABLY_RECORDED | receipt до durable write |
| 18 | NEW → HASHED → ATTESTED → VERIFIED | VERIFIED только на основании SHA256 |
| 19 FULL | NEW → DRAFT → REVIEW_REQUIRED → REVIEWED/REJECTED | публикация метода без мандата |
| 20 FULL | NEW → INDEPENDENT_OPINIONS → CONSOLIDATED | удаление несогласного мнения из ledger |
| 21 FULL | NEW → SPLIT_FROZEN → BACKTESTED → REVIEWED | feature после cutoff |
| 22 FULL | NEW → AUTHORIZED → PACKAGED → SIGNED → EXPORTED | экспорт без явного разрешения |

Состояния внутри процесса пока проектные; схемы фиксируют наблюдаемые результирующие статусы. Переходы с авторизацией и durability требуют интеграционных испытаний, а не только проверки структуры JSON. 


### Бизнес-трассировка CMP (BRD → функциональный блок)
Источник: [BRD v0.2, B01–B08 и BR-21-01…22](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/BRD_ALINA_v0.1.md). Это many-to-many связка бизнес-потребностей и функций, не утверждение полного покрытия всех FR/VC родительской группы. MVP-трасса SYS/TZ и типы — в [реестре портов](contracts/alina-domain-ports.json). Все BR ID проверены по исходной таблице. Для FULL связь кандидатная.
| CMP | Бизнес-операция | BR-группа | Конкретный результат |
|---|---|---|---|
| CMP-01 | B01/B02/B06 | BR-21-01, BR-21-03, BR-21-17, BR-21-22 | Приём запроса, мандат и контролируемая доставка. |
| CMP-02 | B01/B04/B08 | BR-21-01, BR-21-03, BR-21-17, BR-21-22 | Проверка области, полномочий и отзыва. |
| CMP-03 | B02 | BR-21-01, BR-21-02, BR-21-21 | Паспорт, редакция и отдельное событие поступления. |
| CMP-04 | B02 | BR-21-04, BR-21-06 | Текст/скан и структурированный локатор; полный мультимодальный анализ вне среза. |
| CMP-05 | B03 | BR-21-07, BR-21-08, BR-21-21 | Evidence-атомы и разделение наблюдения/интерпретации. |
| CMP-06 | B03 | BR-21-07, BR-21-08, BR-21-21 | Сохраняемые связи и конфликты. |
| CMP-07 | B03/B05 | BR-21-07, BR-21-19, BR-21-21 | Производная разрешённая проекция для RAG. |
| CMP-08 | B05/B06 | BR-21-03, BR-21-07, BR-21-19 | Выбор ограниченной стратегии и средств. |
| CMP-09 | B06/B08 | BR-21-07, BR-21-17, BR-21-21 | Доказательства, запрет доступа и отзыв. |
| CMP-10 | B05/B06 | BR-21-03, BR-21-07, BR-21-14, BR-21-19 | Ограниченный рабочий процесс анализа, черновик и проверка гипотезы. |
| CMP-11 | B05 | BR-21-19 | Проект prompt под профиль. |
| CMP-12 | B05 | BR-21-14, BR-21-19, BR-21-20 | Выбор retrieval на DEV, независимый эксперимент. |
| CMP-13 | B04/B07 | BR-21-16, BR-21-20, BR-21-22 | Независимая приёмка и отказ при дефектах. |
| CMP-14 | B04/B08 | BR-21-15, BR-21-16, BR-21-17, BR-21-21 | Публикация и отзыв производных знаний. |
| CMP-15 | B05/B07 | BR-21-18, BR-21-19, BR-21-20 | Версионная конфигурация профессионального агента. |
| CMP-16 | B06/B08 | BR-21-17, BR-21-19, BR-21-22 | Контролируемый доступ агента к scoped KB. |
| CMP-17 | B01/B07/B08 | BR-21-01, BR-21-17, BR-21-20, BR-21-21 | Квитанции операций и обнаружение дефектов. |
| CMP-18 | B04/B07 | BR-21-16, BR-21-20, BR-21-21 | Происхождение артефакта и связь с независимой приёмкой. |
| CMP-19 | FULL | BR-21-13, BR-21-18 | Профили, методы, компетенции. |
| CMP-20 | FULL | BR-21-09, BR-21-10, BR-21-11, BR-21-12, BR-21-16 | Раздельные экспертные мнения и контекст. |
| CMP-21 | FULL | BR-21-14, BR-21-20 | Измерение перспективных гипотез без временной утечки. |
| CMP-22 | FULL | BR-21-15, BR-21-17, BR-21-19, BR-21-22 | Контролируемая выдача переносимого пакета. |
Не включаются без отдельной реализации: перевод BR-21-05 и полный визуальный анализ BR-21-06; многоперспективная экспертиза, полный профиль, прогноз и экспорт. В рамках MVP сохранены минимальные зависимости. Не изменены исторические 389 VC и 22 BR-группы.


## Том 07 — детализация редакции 0.4
[детальные модели 22 CMP](ALINA_COMPONENT_DETAILED_MODELS_v0.4.md) — нормативный для проектной редакции дочерний инженерный артефакт, не новый план. Индивидуальные DFD/Class/Sequence для CMP-01–22, логическая ERD, формулы, источники и ADR; [машинный реестр моделей](contracts/alina-component-models.json) связан с исходными портами и отдельным FULL каталогом. FULL-T19–22 имеют конкретные positive/negative oracles (gap, independence, temporal availability, allowed export members). [Референсные функции](../../tools/architecture/validate_full_oracles.py) и [контрактные проверки](../../tests/architecture/test_full_design_models.py), [CI 48155111128](https://github.com/VictorKVS/alina-knowledge-worker/actions/runs/48155111128) 71 passed. 23 проектные позиции на CMP представлены, 24 (код целевого компонента) и 25 (квалификация) не приняты. Не использовать диаграммы как свидетельство существующих классов/сервисов.
