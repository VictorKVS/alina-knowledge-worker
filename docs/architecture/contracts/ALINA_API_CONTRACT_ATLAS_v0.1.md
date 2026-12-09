# ALINA/FATHER — единый атлас API и контрактов данных v0.1

09.12.2026 · DESIGN / REVIEW_REQUIRED. Источник истины — [OpenAPI](alina-architecture.openapi.yaml), [JSON Schema](alina-core-draft.schema.json), [MVP ports](alina-domain-ports.json), [FULL ports](alina-full-ports.json), [реестр моделей](alina-component-models.json). Схемы ниже — логическая топология, не доказательство реализации. HTTP DTO не равен внутреннему порту; 4 FULL не публикуются.

## 1. Контекст и маршрутизация


```mermaid
flowchart TD
 U["Web UI / permitted clients"] -->|"HTTP DTO"| G["CMP-01 Gateway"]
 G -->|"Trusted identity"| P["CMP-02 Policy"]
 P -->|"PolicyDecision"| G
 G -->|"CMP01Request"| J["Job orchestration"]
 J --> K["Knowledge pipeline"]
 J --> R["Retrieval and agent pipeline"]
 J --> C["Configuration and lifecycle"]
 G -->|"AuditEvent"| A["CMP-17 Audit"]
 C -->|"Artifact metadata"| V["CMP-18 Provenance"]
```

**Граница доверия:** ctx, principal, tenant membership, policy revision, revocation epoch и trace определяются сервером. Внешние поля, совпадающие с внутренними именами, не становятся авторитетными. Все вызовы имеют typed result; отказ не заменяется пустым успешным результатом.


```mermaid
flowchart TD
 A["CMP-03 register"] -->|"IntakeReceipt / source reference"| B["CMP-04 parse"]
 B -->|"Content blocks"| C["CMP-05 extract"]
 C -->|"Claim candidates"| D["CMP-06 apply"]
 D -->|"GraphRevision"| E["CMP-07 build_index"]
 E -->|"IndexManifest"| F["CMP-14 publish gate"]
```


```mermaid
flowchart TD
 A["CMP-16 query_agent"] -->|"Authorized scoped query"| B["CMP-08 plan"]
 B -->|"RetrievalPlan"| C["CMP-09 retrieve"]
 C -->|"EvidenceContext"| D["CMP-10 execute"]
 D -->|"DraftReport"| E["Review and release gate"]
```


```mermaid
flowchart TD
 A["CMP-11 propose_prompt"] -->|"PromptTemplateVersion"| D["CMP-15 bind_config"]
 B["CMP-12 propose_rag"] -->|"RAGProfileVersion"| D
 C["CMP-13 evaluate"] -->|"EvaluationReceipt"| D
 E["CMP-14 publish"] -->|"KBVersion"| D
 D -->|"AgentDesignManifest"| F["CMP-16 query_agent"]
```


```mermaid
flowchart TD
 A["CMP-19 curate_profile"] -->|"MethodPackage"| B["CMP-20 evaluate_hypotheses"]
 B -->|"ExpertLabResult"| C["CMP-22 export gate"]
 D["CMP-21 backtest"] -->|"BacktestResult"| C
 E["CMP-18 attest"] -->|"ProvenanceManifest"| C
```

Стрелки показывают логическую передачу через orchestration/адаптеры, не прямое присваивание целого результата запросу. Binding полей, права и версия проверяются на каждом переходе. Mandatory audit CMP-17 и policy CMP-02 действуют на защищённых операциях всех конвейеров.

## 2. HTTP API — существующие операции

### POST /v1/jobs

Компонент: CMP-01; operationId: `admitJob`. Admit an authenticated job, not execute or release its result

**Вход:**

Ссылка: [JobAdmissionCommand](#jobadmissioncommand)

**Выходы:**

| HTTP | Контракт | Описание |
|---|---|---|
| 202 | [JobReceipt](#jobreceipt) | Durable admission receipt or authorized idempotent replay |
| 400 | [DomainError](#domainerror) | Redacted domain error, no raw command or credential |
| 401 | Тело не задано | Authentication required |
| 403 | [DomainError](#domainerror) | Redacted domain error, no raw command or credential |
| 408 | [DomainError](#domainerror) | Redacted domain error, no raw command or credential |
| 409 | [DomainError](#domainerror) | Redacted domain error, no raw command or credential |
| 413 | Тело не задано | Request exceeds configured byte limit |
| 415 | Тело не задано | Unsupported media type or content encoding |
| 431 | Тело не задано | Request headers exceed configured limit |
| 503 | [DomainError](#domainerror) | Redacted domain error, no raw command or credential |

**Граница:** публичная команда отделена от внутреннего ctx.

### POST /v1/policy/decisions

Компонент: CMP-02; operationId: `evaluatePolicy`. Evaluate own scoped access, not a transferable authorization token

**Вход:**

Ссылка: [PolicyCheckCommand](#policycheckcommand)

**Выходы:**

| HTTP | Контракт | Описание |
|---|---|---|
| 200 | [PolicyCheckReceipt](#policycheckreceipt) | Current audited ALLOW or DENY for the authenticated caller only |
| 400 | [DomainError](#domainerror) | Redacted domain error, no raw command or credential |
| 401 | Тело не задано | Authentication required |
| 403 | [DomainError](#domainerror) | Redacted domain error, no raw command or credential |
| 503 | [DomainError](#domainerror) | Redacted domain error, no raw command or credential |

**Граница:** публичная команда отделена от внутреннего ctx.

### POST /v1/kb/candidates

Компонент: CMP-14; operationId: `createKBCandidate`. Construct a candidate KB manifest only, never publish

**Вход:**

Ссылка: [KBCreateCommand](#kbcreatecommand)

**Выходы:**

| HTTP | Контракт | Описание |
|---|---|---|
| 202 | [KBCandidateReceipt](#kbcandidatereceipt) | Candidate accepted for validation |
| 403 | Тело не задано | Authenticated caller lacks permission; no sensitive details |
| 409 | Тело не задано | Invalid version, lifecycle transition, or configuration fingerprint |
| 400 | [DomainError](#domainerror) | Redacted domain error, no raw command or credential |
| 401 | Тело не задано | Authentication required |
| 503 | Тело не задано | Policy cannot be evaluated; never allow unrestricted fallback |

**Граница:** публичная команда отделена от внутреннего ctx.

### POST /v1/kb/{kb_id}/versions/{version}/review

Компонент: CMP-14; operationId: `reviewKBVersion`. Record independent reviewer decision; never infer approval from role text

Path parameter: `kb_id` — string; minLength=1; required=True

Path parameter: `version` — string; minLength=1; required=True

**Вход:**

Ссылка: [KBReviewCommand](#kbreviewcommand)

**Выходы:**

| HTTP | Контракт | Описание |
|---|---|---|
| 200 | [ReviewDecision](#reviewdecision) | Human review receipt |
| 403 | Тело не задано | Authenticated caller lacks permission; no sensitive details |
| 409 | Тело не задано | Invalid version, lifecycle transition, or configuration fingerprint |
| 400 | [DomainError](#domainerror) | Redacted domain error, no raw command or credential |
| 401 | Тело не задано | Authentication required |
| 503 | Тело не задано | Policy cannot be evaluated; never allow unrestricted fallback |

**Граница:** публичная команда отделена от внутреннего ctx.

### POST /v1/kb/{kb_id}/versions/{version}/publish

Компонент: CMP-14; operationId: `publishKBVersion`. Publish immutable approved KBVersion after policy and evidence gate

Path parameter: `kb_id` — string; minLength=1; required=True

Path parameter: `version` — string; minLength=1; required=True

**Вход:**

Ссылка: [KBPublishCommand](#kbpublishcommand)

**Выходы:**

| HTTP | Контракт | Описание |
|---|---|---|
| 200 | [KBVersion](#kbversion) | Published version manifest |
| 403 | Тело не задано | Authenticated caller lacks permission; no sensitive details |
| 409 | Тело не задано | Invalid version, lifecycle transition, or configuration fingerprint |
| 503 | Тело не задано | Policy cannot be evaluated; never allow unrestricted fallback |
| 400 | [DomainError](#domainerror) | Redacted domain error, no raw command or credential |
| 401 | Тело не задано | Authentication required |

**Граница:** публичная команда отделена от внутреннего ctx.

### POST /v1/kb/{kb_id}/versions/{version}/revoke

Компонент: CMP-14; operationId: `revokeKBVersion`. Deny-at-read immediately and coordinate cache/index invalidation

Path parameter: `kb_id` — string; minLength=1; required=True

Path parameter: `version` — string; minLength=1; required=True

**Вход:**

Ссылка: [KBRevokeCommand](#kbrevokecommand)

**Выходы:**

| HTTP | Контракт | Описание |
|---|---|---|
| 200 | [KBRevocationReceipt](#kbrevocationreceipt) | Revocation receipt |
| 403 | Тело не задано | Authenticated caller lacks permission; no sensitive details |
| 409 | Тело не задано | Invalid version, lifecycle transition, or configuration fingerprint |
| 400 | [DomainError](#domainerror) | Redacted domain error, no raw command or credential |
| 401 | Тело не задано | Authentication required |
| 503 | Тело не задано | Policy cannot be evaluated; never allow unrestricted fallback |

**Граница:** публичная команда отделена от внутреннего ctx.

### POST /v1/agents/knowledge/query

Компонент: CMP-16/08/09; operationId: `scopedAgentKnowledgeQuery`. Agent-scoped retrieval; never allow direct DB access

**Вход:**

Ссылка: [AgentQueryCommand](#agentquerycommand)

**Выходы:**

| HTTP | Контракт | Описание |
|---|---|---|
| 200 | [ScopedRetrievalResponse](#scopedretrievalresponse) | Policy-filtered evidence with versioned provenance or empty |
| 403 | Тело не задано | Authenticated caller lacks permission; no sensitive details |
| 409 | Тело не задано | Invalid version, lifecycle transition, or configuration fingerprint |
| 503 | Тело не задано | Policy cannot be evaluated; never allow unrestricted fallback |
| 400 | [DomainError](#domainerror) | Redacted domain error, no raw command or credential |
| 401 | Тело не задано | Authentication required |

**Граница:** публичная команда отделена от внутреннего ctx.

### POST /v1/agents/designs

Компонент: CMP-11/12; operationId: `proposeAgentDesign`. Store draft Prompt and RAG candidates; no auto deployment

**Вход:**

Ссылка: [AgentDesignCommand](#agentdesigncommand)

**Выходы:**

| HTTP | Контракт | Описание |
|---|---|---|
| 202 | [AgentDesignCandidateReceipt](#agentdesigncandidatereceipt) | Candidate design; not approved for agent runtime |
| 403 | Тело не задано | Authenticated caller lacks permission; no sensitive details |
| 409 | Тело не задано | Invalid version, lifecycle transition, or configuration fingerprint |
| 400 | [DomainError](#domainerror) | Redacted domain error, no raw command or credential |
| 401 | Тело не задано | Authentication required |
| 503 | Тело не задано | Policy cannot be evaluated; never allow unrestricted fallback |

**Граница:** публичная команда отделена от внутреннего ctx.

## 2.1. Матрица транспортных преобразований (проектная)
 
| HTTP operationId | Внутренний порт / владелец | Преобразование | Необходимый контроль |
|---|---|---|---|
| admitJob | CMP-01 admit | action/resource_id/idempotency_key → CMP01Request, ctx и digest серверные | IAM, canonicalization, replay, audit |
| evaluatePolicy | CMP-02 decide | action/resource_id → CMP02Request; ctx из IAM; PolicyDecision → PolicyCheckReceipt | self-check, current epoch, audit; binding DESIGN |
| createKBCandidate | CMP-14 lifecycle | KBCreateCommand → server candidate + assigned version | серверная сборка digest и tenant; binding DESIGN |
| reviewKBVersion | CMP-14 lifecycle | path + KBReviewCommand → ReviewDecision | reviewer из IAM, independent mandate; binding DESIGN |
| publishKBVersion | CMP-14 publish | path + KBPublishCommand → CMP14Request | CAS, review and audit; binding DESIGN |
| revokeKBVersion | CMP-14 lifecycle | path + KBRevokeCommand → RevocationRecord → KBRevocationReceipt | actor/epoch/time server-owned; binding DESIGN |
| scopedAgentKnowledgeQuery | CMP-16 query_agent → CMP-08/09 | AgentQueryCommand → trusted binding + ctx → plan/evidence | exact KB and scope, budget, current epoch, audit; binding DESIGN |
| proposeAgentDesign | CMP-11/12 | AgentDesignCommand → prompt/RAG candidates | CMP-15 only after separate evaluation; binding DESIGN |
 
Различия не маскируются: существующая HTTP схема сохраняется до согласования DTO, а перечисленные преобразования — требования к будущим адаптерам. 
 
## 2.2. CMP-02 — точный транспортный контракт

```mermaid
sequenceDiagram
 participant U as Authenticated caller
 participant G as Gateway
 participant P as CMP-02
 participant A as CMP-17
 U->>G: PolicyCheckCommand
 G->>G: Validate IAM context and self-check mandate
 G->>P: CMP02Request
 P->>A: Persist scoped decision
 A-->>P: AuditReceipt
 P-->>G: CMP02Result
 alt Current audited decision
  G-->>U: 200 PolicyCheckReceipt
 else Indeterminate or stale
  G-->>U: 503 DomainError
 end
```

| Поле внутреннего запроса | Источник | Правило |
|---|---|---|
| action | PolicyCheckCommand.action | Непустая строка, известность действия проверяет PDP |
| resource_id | PolicyCheckCommand.resource_id | Точный серверный локатор в tenant, не произвольный URL |
| ctx.principal_id | IAM | Только подтверждённая личность |
| ctx.tenant_id | IAM membership | Не из тела запроса |
| ctx.purpose | Серверный мандат | Не из тела запроса |
| ctx.policy_revision | Policy snapshot | Текущая версия |
| ctx.revocation_epoch | Policy snapshot | Текущий epoch |
| ctx.trace_id | Gateway | Серверная корреляция |

| Поле ответа | Источник | Ограничение |
|---|---|---|
| decision | CMP02Result.value.decision | ALLOW/DENY только после проверки текущего epoch, revision, principal, resource и audit |
| trace_id | ctx.trace_id | Серверный trace |
| audit_id | CMP02Result.value.audit_id | Подтверждённая долговечная квитанция |

INDETERMINATE, отсутствие epoch, несовпадение scope/identity/resource, недоступность policy или аудита: 503 BLOCKED; нет успешного ответа. Нет мандата на проверку: 403 DENIED; неверный DTO: 400 INVALID; нет аутентификации: 401. Не раскрывать effective_scope, reason_code, наличие запрещённого объекта или идентичность другого субъекта. DENY для недоступного и несуществующего ресурса неразличим на внешней границе. ALLOW не заменяет авторизацию последующей операции. Точные лимиты и реальный адаптер остаются OPEN. Изменение draft API несовместимо с прежним телом, но не меняет внутренний CMP02Request; старые поля отклоняются, legacy fallback запрещён.

Обоснование: NIST SP 800-162 (Vincent Hu, David Ferraiolo, Richard Kuhn и соавторы), https://csrc.nist.gov/pubs/sp/800/162/upd2/final — ABAC; минимальная проекция вместо выдачи внутренних policy деталей. ADR-FTH-004/009. Структурные тесты проверяют DTO и binding shape, runtime PDP и audit NOT_RUN.

## 2.3. CMP-14 — контракты жизненного цикла

```mermaid
flowchart TD
 A["KBCreateCommand"] --> B["Immutable candidate"]
 B --> C["Independent review"]
 C --> D{"Approved and current?"}
 D -->|No| E["Review required"]
 D -->|Yes| F["Publish with CAS"]
 F --> G["Published version"]
 G --> H["Revoke with epoch increment"]
 H --> I["Deny at read"]
```

| Операция | Вход и преобразование | Серверные поля и ограничения | Выход |
|---|---|---|---|
| Create | kb_id, sources, graph_revision, index_revision → KBCandidate | ctx.tenant_id, policy_revision, verified evidence_links, candidate_sha256, status=CANDIDATE; version назначается сервером; точные ссылки на зависимости | KBCandidateReceipt |
| Review | path kb_id/version + candidate_sha256, evaluation_receipt_id, decision | reviewer_id из IAM, policy_revision из текущей политики; receipt принадлежит кандидату, независимому рецензенту и точному критерию; APPROVED только при нуле критических дефектов | ReviewDecision |
| Publish | path kb_id/version + candidate_sha256, review_receipt_id, expected_active_version | CMP14Request.ctx из IAM; candidate по exact path/digest; review как EvaluationReceipt из доверенного реестра, подтверждённая ReviewDecision для этого digest; expected_active_version из команды для CAS | KBVersion PUBLISHED |
| Revoke | path kb_id/version + expected_manifest_sha256, reason | actor_id из IAM, revoked_at серверное время, revocation_epoch атомарно увеличивается; ID и version из path; deny-at-read до успешного ответа | KBRevocationReceipt |

Первичная публикация: зарезервированный expected_active_version=NONE, запрещённый как фактическая версия; CAS сравнивает с отсутствием активной версии. Повтор exact command разрешён только при действующем мандате, неизменном digest и подтверждённой квитанции. Смена тела при той же идентичности — CONFLICT. Создание версии использует уникальный серверный ID; повтор создания без delivery key не гарантирует идемпотентность, gateway transport binding требует отдельного решения. Review и revoke — операции lifecycle, а не несуществующие публичные внутренние порты. Только publish имеет CMP14Request/CMP14Result; остальные локальные операции CMP-14 требуют собственных внутренних интерфейсов при детализации блоков.

Ошибки: 400 invalid DTO; 401 authentication; 403 denied; 409 stale version/digest or invalid lifecycle transition; 503 policy/audit unavailable. Не выдавать данные чужого tenant. Отзыв не означает удаление исторических данных: сначала атомарный запрет чтения, затем инвалидация кэша и индекса, повторная авторизация при выдаче. Контракты структурно проверяются, фактические транзакции и независимая экспертиза NOT_RUN. ADR-FTH-004/009; источники ABAC NIST SP 800-162 и PROV-DM W3C.

## 2.4. CMP-16/08/09 — поиск агента

```mermaid
sequenceDiagram
 participant U as Authenticated agent
 participant G as Gateway
 participant K as CMP-16
 participant P as CMP-08
 participant R as CMP-09
 U->>G: AgentQueryCommand
 G->>K: CMP16Request with trusted binding
 K->>P: CMP08Request with exact KB and budget
 P-->>K: RetrievalPlan
 K->>R: CMP09Request with same context
 R-->>K: EvidenceContext
 K->>K: Recheck policy and durable audit
 K-->>G: CMP16Result
 G-->>U: ScopedRetrievalResponse
```

| Вход | Источник и преобразование |
|---|---|
| agent_id, kb_id, kb_version | Клиентские ссылки, разрешить ровно одну текущую запись AgentBinding по tenant, principal, purpose и точной версии |
| query | Клиент, UTF-8 bounded, 1..16384 символов; не трактовать как полномочия |
| ctx | IAM, policy snapshot и gateway trace |
| binding | Доверенный реестр, проверка expiry, scope и policy; не принимать от клиента |
| kb | CMP-14, точная PUBLISHED версия, не latest |
| budget | CMP-15 pinned policy, не клиент; не выше RetrievalBudget и оценённого профиля |
| plan | CMP-08 результат, текущий epoch, exact KB и scope |
| evidence | CMP-09 результат, только разрешённые ссылки и версии |

CMP16Result.value → ScopedRetrievalResponse: trace_id из ctx, status FOUND/NO_EVIDENCE/REVIEW_REQUIRED, evidence только после проверки каждой ссылки, policy_revision и kb_version из текущего snapshot. NO_EVIDENCE требует пустого массива; FOUND требует непустого. Не выдавать скрытые counts, пути или сырые векторы. При DENIED → 403, stale versions → 409, недоступном policy/audit → 503; не маскировать отказ пустым результатом. Реальные полномочия и транзакция остаются runtime NOT_RUN. ADR и условия портов CMP-08/09/16 сохраняются.

## 2.5. CMP-11/12 — проектирование агента

```mermaid
flowchart TD
 A["AgentDesignCommand"] --> B["Resolve trusted ctx and exact KB"]
 B --> C["CMP-11 Prompt candidate"]
 B --> D["CMP-12 RAG candidate"]
 C --> E["Store candidate pair and audit"]
 D --> E
 E --> F["202 Candidate receipt"]
 F --> G["Separate CMP-13 evaluation"]
 G --> H["CMP-15 binding gate"]
```

| Поле | Источник и преобразование |
|---|---|
| requirement_id | Клиентская ссылка на точное утверждённое требование; сервер проверяет доступ |
| kb_id, kb_version | Клиентские ссылки; сервер разрешает точную версию KBVersion |
| ctx | IAM и актуальная policy |
| dev_split_sha256 | Доверенный реестр экспериментальных выборок CMP-12; отдельная dev выборка, не sealed test |
| prompt | CMP11Result.value, только CANDIDATE |
| rag | CMP12Result.value, только CANDIDATE, KB и policy совпадают |
| design_id | Сервер, уникальная идентичность кандидата |
| status | Сервер, неизменяемое CANDIDATE в ответе 202 |

Нельзя принимать готовый AgentDesignManifest или выдуманную evaluation receipt от клиента. Два кандидата фиксируются вместе с точными revision, digest, мандатом и обязательной квитанцией; при частичном отказе не выдавать 202. После независимой CMP-13 оценки отдельный внутренний CMP15Request получает ctx, exact KB, утверждённые prompt/RAG, model_revision и доверенный EvaluationReceipt. Публичный proposeAgentDesign не вызывает автоматическую активацию и не объявляет APPROVED. Повтор create без delivery key не гарантирует идемпотентность, требуется отдельный transport binding. 400 invalid, 401 unauthenticated, 403 denied, 409 conflict, 503 blocked. Источники ABAC, PROV-DM и NIST AI 600-1 из основного альбома; runtime NOT_RUN.

**Итог транспортного проектирования:** 8/8 HTTP операций имеют выделенный входной контракт и проектное отображение полей. Статус DESIGN / REVIEW_REQUIRED, не утверждённая или работающая реализация. Открыты runtime binding, отдельные внутренние lifecycle операции, idempotency, точные лимиты, интеграция и независимая квалификация.

## 3. Реестр всех 22 внутренних API

| Компонент | Метод | Вход | Выход | Область |
|---|---|---|---|---|
| [CMP-01](#cmp-01) | `admit` | [CMP01Request](#cmp01request) | [CMP01Result](#cmp01result) | MVP |
| [CMP-02](#cmp-02) | `decide` | [CMP02Request](#cmp02request) | [CMP02Result](#cmp02result) | MVP |
| [CMP-03](#cmp-03) | `register` | [CMP03Request](#cmp03request) | [CMP03Result](#cmp03result) | MVP |
| [CMP-04](#cmp-04) | `parse` | [CMP04Request](#cmp04request) | [CMP04Result](#cmp04result) | MVP |
| [CMP-05](#cmp-05) | `extract` | [CMP05Request](#cmp05request) | [CMP05Result](#cmp05result) | MVP |
| [CMP-06](#cmp-06) | `apply` | [CMP06Request](#cmp06request) | [CMP06Result](#cmp06result) | MVP |
| [CMP-07](#cmp-07) | `build_index` | [CMP07Request](#cmp07request) | [CMP07Result](#cmp07result) | MVP |
| [CMP-08](#cmp-08) | `plan` | [CMP08Request](#cmp08request) | [CMP08Result](#cmp08result) | MVP |
| [CMP-09](#cmp-09) | `retrieve` | [CMP09Request](#cmp09request) | [CMP09Result](#cmp09result) | MVP |
| [CMP-10](#cmp-10) | `execute` | [CMP10Request](#cmp10request) | [CMP10Result](#cmp10result) | MVP |
| [CMP-11](#cmp-11) | `propose_prompt` | [CMP11Request](#cmp11request) | [CMP11Result](#cmp11result) | MVP |
| [CMP-12](#cmp-12) | `propose_rag` | [CMP12Request](#cmp12request) | [CMP12Result](#cmp12result) | MVP |
| [CMP-13](#cmp-13) | `evaluate` | [CMP13Request](#cmp13request) | [CMP13Result](#cmp13result) | MVP |
| [CMP-14](#cmp-14) | `publish` | [CMP14Request](#cmp14request) | [CMP14Result](#cmp14result) | MVP |
| [CMP-15](#cmp-15) | `bind_config` | [CMP15Request](#cmp15request) | [CMP15Result](#cmp15result) | MVP |
| [CMP-16](#cmp-16) | `query_agent` | [CMP16Request](#cmp16request) | [CMP16Result](#cmp16result) | MVP |
| [CMP-17](#cmp-17) | `record` | [CMP17Request](#cmp17request) | [CMP17Result](#cmp17result) | MVP |
| [CMP-18](#cmp-18) | `attest` | [CMP18Request](#cmp18request) | [CMP18Result](#cmp18result) | MVP |
| [CMP-19](#cmp-19) | `curate_profile` | [CMP19Request](#cmp19request) | [CMP19Result](#cmp19result) | FULL |
| [CMP-20](#cmp-20) | `evaluate_hypotheses` | [CMP20Request](#cmp20request) | [CMP20Result](#cmp20result) | FULL |
| [CMP-21](#cmp-21) | `backtest` | [CMP21Request](#cmp21request) | [CMP21Result](#cmp21result) | FULL |
| [CMP-22](#cmp-22) | `export` | [CMP22Request](#cmp22request) | [CMP22Result](#cmp22result) | FULL |

### CMP-01

**API Gateway** · `admit(CMP01Request) -> CMP01Result` · MVP.

Требования: TZ-M01, TZ-M08; тесты: TZ-T01, TZ-T08. ADR: ADR-FTH-001, ADR-FTH-002.


```mermaid
flowchart TD
 A["UserClient"] -->|"CMP01Request"| B["CMP-01"]
 B -->|"Scoped operation"| C["IAM"]
 B -->|"Persist or read"| D[("JobStore")]
 B -->|"CMP01Result"| A
```

**Вход:**

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `request_sha256` | [Sha256](#sha256) | Да |
| `idempotency_key` | string; minLength=1 | Да |
| `action` | any; enum: INGEST, QUERY | Да |
| `resource_id` | string; minLength=1 | Да |

**Успех:** [JobReceipt](#jobreceipt); **отказ:** [DomainError](#domainerror).

Предусловие: validate request limits and trusted identity. Действие: authorize action. Фиксация: create once with digest and receipt. Отказ: CONFLICT on reused key with different SHA; DENIED before read. Хранилище: `JobStore`, ключ: `job_id`, partition: `tenant_id + delivery_key`.

### CMP-02

**Identity Policy** · `decide(CMP02Request) -> CMP02Result` · MVP.

Требования: TZ-M01, TZ-M06, TZ-M12, TZ-M14; тесты: TZ-T01, TZ-T06, TZ-T12, TZ-T14. ADR: ADR-FTH-004, ADR-FTH-009.


```mermaid
flowchart TD
 A["Authenticated service"] -->|"CMP02Request"| B["CMP-02"]
 B -->|"Scoped operation"| C["PolicyRepository"]
 B -->|"Persist or read"| D[("PolicyStore")]
 B -->|"CMP02Result"| A
```

**Вход:**

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `resource_id` | string; minLength=1 | Да |
| `action` | string; minLength=1 | Да |

**Успех:** [PolicyDecision](#policydecision); **отказ:** [DomainError](#domainerror).

Предусловие: load current mandate and dependency labels. Действие: evaluate deny/default, scope and epoch. Фиксация: persist redacted decision receipt. Отказ: unknown or stale revision → DENIED; no data read. Хранилище: `PolicyStore`, ключ: `policy_revision`, partition: `tenant_id + principal_id + resource_id`.

### CMP-03

**Source Registry** · `register(CMP03Request) -> CMP03Result` · MVP.

Требования: TZ-M01; тесты: TZ-T01. ADR: ADR-FTH-009.


```mermaid
flowchart TD
 A["API Gateway"] -->|"CMP03Request"| B["CMP-03"]
 B -->|"Scoped operation"| C["ObjectStore"]
 B -->|"Persist or read"| D[("SourceStore")]
 B -->|"CMP03Result"| A
```

**Вход:**

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `handle` | [SourceHandle](#sourcehandle) | Да |

**Успех:** [IntakeReceipt](#intakereceipt); **отказ:** [DomainError](#domainerror).

Предусловие: authorize handle, bounded read and hash stable bytes. Действие: compare digest and bytes, write immutable object. Фиксация: atomic source/intake/outbox commit. Отказ: hash mismatch or changed bytes → CONFLICT, remove staged object if orphaned. Хранилище: `SourceStore`, ключ: `source_id + edition_id`, partition: `tenant_id + delivery_key`.

### CMP-04

**Parser** · `parse(CMP04Request) -> CMP04Result` · MVP.

Требования: TZ-M02, TZ-M14; тесты: TZ-T02, TZ-T14. ADR: ADR-FTH-004.


```mermaid
flowchart TD
 A["Source Registry"] -->|"CMP04Request"| B["CMP-04"]
 B -->|"Scoped operation"| C["SandboxParser"]
 B -->|"Persist or read"| D[("RepresentationStore")]
 B -->|"CMP04Result"| A
```

**Вход:**

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `source` | [SourceVersionRef](#sourceversionref) | Да |
| `profile_revision` | string; minLength=1 | Да |

**Успех:** [ParseResult](#parseresult) / [TextParseResult](#textparseresult); **отказ:** [DomainError](#domainerror).

Предусловие: verify source hash and media; bounded worker. Действие: PDF enumerate page, text/scan OCR; TXT/MD normalize UTF-8. Фиксация: write blocks and coverage; report defects. Отказ: missing page → REVIEW_REQUIRED; timeout/invalid media no DONE. Хранилище: `RepresentationStore`, ключ: `source_id + edition_id + parser_revision`, partition: `tenant_id + source + edition`.

### CMP-05

**Evidence Extractor** · `extract(CMP05Request) -> CMP05Result` · MVP.

Требования: TZ-M03; тесты: TZ-T03. ADR: ADR-FTH-003.


```mermaid
flowchart TD
 A["Parser"] -->|"CMP05Request"| B["CMP-05"]
 B -->|"Scoped operation"| C["LocalExtractor"]
 B -->|"Persist or read"| D[("ClaimStore")]
 B -->|"CMP05Result"| A
```

**Вход:**

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `blocks` | array of [ContentBlock](#contentblock) / [TextContentBlock](#textcontentblock); minItems=1 | Да |
| `profile_revision` | string; minLength=1 | Да |

**Успех:** array of [ClaimCandidate](#claimcandidate); minItems=0; **отказ:** [DomainError](#domainerror).

Предусловие: validate fragment digest, scope, pinned schema. Действие: propose claims with locator and exact substring check. Фиксация: record candidate and distinct evidence links. Отказ: unresolved ground → REVIEW_REQUIRED; no automatic VERIFIED. Хранилище: `ClaimStore`, ключ: `claim_id`, partition: `tenant_id + claim_id`.

### CMP-06

**Graph Builder** · `apply(CMP06Request) -> CMP06Result` · MVP.

Требования: TZ-M03; тесты: TZ-T03, TZ-T07. ADR: ADR-FTH-003, ADR-FTH-009.


```mermaid
flowchart TD
 A["Evidence Extractor"] -->|"CMP06Request"| B["CMP-06"]
 B -->|"Scoped operation"| C["GraphProjection"]
 B -->|"Persist or read"| D[("GraphStore")]
 B -->|"CMP06Result"| A
```

**Вход:**

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `delta` | [GraphDelta](#graphdelta) | Да |
| `expected_revision` | string; minLength=1 | Да |

**Успех:** [GraphRevision](#graphrevision); **отказ:** [DomainError](#domainerror).

Предусловие: check base revision and ground visibility. Действие: upsert stable claim keys and typed edges; retain contradiction. Фиксация: stage graph revision and count/digest. Отказ: cross-tenant merge or orphan edge → reject; no partial publication. Хранилище: `GraphStore`, ключ: `revision`, partition: `tenant_id + revision`.

### CMP-07

**Embedding Indexer** · `build_index(CMP07Request) -> CMP07Result` · MVP.

Требования: TZ-M04, TZ-M15; тесты: TZ-T04, TZ-T15. ADR: ADR-FTH-005, ADR-FTH-009.


```mermaid
flowchart TD
 A["Graph Builder"] -->|"CMP07Request"| B["CMP-07"]
 B -->|"Scoped operation"| C["VectorProjection"]
 B -->|"Persist or read"| D[("IndexStore")]
 B -->|"CMP07Result"| A
```

**Вход:**

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `block_ids` | array of string; minLength=1; minItems=1 | Да |
| `graph_revision` | string; minLength=1 | Да |
| `model_revision` | string; minLength=1 | Да |

**Успех:** [IndexManifest](#indexmanifest); **отказ:** [DomainError](#domainerror).

Предусловие: filter blocks first and pin embedding model. Действие: embed bounded batches and stage deterministic keys. Фиксация: verify expected/indexed count and digest. Отказ: inaccessible block or count mismatch → not READY. Хранилище: `IndexStore`, ключ: `revision`, partition: `tenant_id + revision + block_id`.

### CMP-08

**Retrieval Planner** · `plan(CMP08Request) -> CMP08Result` · MVP.

Требования: TZ-M07, TZ-M15; тесты: TZ-T07, TZ-T15. ADR: ADR-FTH-005, ADR-FTH-011.


```mermaid
flowchart TD
 A["Agent Workflow / Knowledge API"] -->|"CMP08Request"| B["CMP-08"]
 B -->|"Scoped operation"| C["ModeRouter"]
 B -->|"Persist or read"| D[("PlanStore")]
 B -->|"CMP08Result"| A
```

**Вход:**

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `query` | string; minLength=1; maxLength=16384 | Да |
| `kb` | [KBVersion](#kbversion) | Да |
| `budget` | [RetrievalBudget](#retrievalbudget) | Да |

**Успех:** [RetrievalPlan](#retrievalplan); **отказ:** [DomainError](#domainerror).

Предусловие: resolve published immutable KB and current policy. Действие: select lexical/dense/hybrid/graph under allowed mode/limits. Фиксация: bind query digest, scope, epoch and budget. Отказ: stale KB or unsupported mode → DENIED/INVALID. Хранилище: `PlanStore`, ключ: `plan_id`, partition: `tenant_id + plan_id`.

### CMP-09

**Retriever** · `retrieve(CMP09Request) -> CMP09Result` · MVP.

Требования: TZ-M07, TZ-M11, TZ-M15; тесты: TZ-T07, TZ-T11, TZ-T12, TZ-T15. ADR: ADR-FTH-004, ADR-FTH-005, ADR-FTH-011.


```mermaid
flowchart TD
 A["Retrieval Planner"] -->|"CMP09Request"| B["CMP-09"]
 B -->|"Scoped operation"| C["SearchProjection"]
 B -->|"Persist or read"| D[("EvidenceContextStore")]
 B -->|"CMP09Result"| A
```

**Вход:**

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `plan` | [RetrievalPlan](#retrievalplan) | Да |

**Успех:** [EvidenceContext](#evidencecontext); **отказ:** [DomainError](#domainerror).

Предусловие: verify plan, prefilter permitted candidates. Действие: search only authorized subgraph; validate nodes/edges/grounds; stable ranking. Фиксация: postcheck epoch and emit evidence, paths and token count. Отказ: forbidden intermediate node or stale epoch → no context. Хранилище: `EvidenceContextStore`, ключ: `plan_id`, partition: `tenant_id + plan_id`.

### CMP-10

**Agent Workflow** · `execute(CMP10Request) -> CMP10Result` · MVP.

Требования: TZ-M08, TZ-M11, TZ-M14, TZ-M16; тесты: TZ-T08, TZ-T11, TZ-T14, TZ-T16. ADR: ADR-FTH-010, ADR-FTH-011.


```mermaid
flowchart TD
 A["API Gateway"] -->|"CMP10Request"| B["CMP-10"]
 B -->|"Scoped operation"| C["ToolGateway"]
 B -->|"Persist or read"| D[("RunStore")]
 B -->|"CMP10Result"| A
```

**Вход:**

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `task` | string; minLength=1; maxLength=16384 | Да |
| `config` | [AgentDesignManifest](#agentdesignmanifest) | Да |
| `budget` | [RetrievalBudget](#retrievalbudget) | Да |
| `memory` | array of [SessionMemory](#sessionmemory); minItems=0 | Да |

**Успех:** [DraftReport](#draftreport); **отказ:** [DomainError](#domainerror).

Предусловие: admit run and pin model/prompt/KB/policy. Действие: bounded local retrieval/inference with allowlist; checkpoint each side effect. Фиксация: schema validate, record draft and receipt; no authoritative release. Отказ: cancel/timeout/revoke → BLOCKED; no invented evidence. Хранилище: `RunStore`, ключ: `run_id`, partition: `tenant_id + run_id`.

### CMP-11

**Prompt Designer** · `propose_prompt(CMP11Request) -> CMP11Result` · MVP.

Требования: TZ-M09; тесты: TZ-T09, TZ-T14. ADR: ADR-FTH-006.


```mermaid
flowchart TD
 A["Agent Requirement Owner"] -->|"CMP11Request"| B["CMP-11"]
 B -->|"Scoped operation"| C["TemplateValidator"]
 B -->|"Persist or read"| D[("PromptStore")]
 B -->|"CMP11Result"| A
```

**Вход:**

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `requirement_id` | string; minLength=1 | Да |
| `kb` | [KBVersion](#kbversion) | Да |

**Успех:** [PromptTemplateVersion](#prompttemplateversion); **отказ:** [DomainError](#domainerror).

Предусловие: separate approved instructions and untrusted context. Действие: validate placeholders, output schema and tool policy. Фиксация: digest immutable CANDIDATE; submit for independent evaluation. Отказ: unapproved tool or data as system instruction → INVALID. Хранилище: `PromptStore`, ключ: `prompt_id + version`, partition: `tenant_id + prompt_id + version`.

### CMP-12

**RAG Designer** · `propose_rag(CMP12Request) -> CMP12Result` · MVP.

Требования: TZ-M09; тесты: TZ-T09, TZ-T10, TZ-T15. ADR: ADR-FTH-005, ADR-FTH-006, ADR-FTH-011.


```mermaid
flowchart TD
 A["Agent Requirement Owner"] -->|"CMP12Request"| B["CMP-12"]
 B -->|"Scoped operation"| C["ExperimentRunner"]
 B -->|"Persist or read"| D[("ProfileStore")]
 B -->|"CMP12Result"| A
```

**Вход:**

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `requirement_id` | string; minLength=1 | Да |
| `kb` | [KBVersion](#kbversion) | Да |
| `dev_split_sha256` | [Sha256](#sha256) | Да |

**Успех:** [RAGProfileVersion](#ragprofileversion); **отказ:** [DomainError](#domainerror).

Предусловие: freeze DEV splits, criteria and candidate options. Действие: compare lexical/dense/hybrid/graph under same budgets; record all runs. Фиксация: freeze candidate; hand off sealed TEST to CMP13. Отказ: TEST readable by optimizer or budget mismatch → invalidate trial. Хранилище: `ProfileStore`, ключ: `profile_id + version`, partition: `tenant_id + profile_id + version`.

### CMP-13

**Quality Validator** · `evaluate(CMP13Request) -> CMP13Result` · MVP.

Требования: TZ-M05, TZ-M10, TZ-M11, TZ-M15; тесты: TZ-T05, TZ-T10, TZ-T11, TZ-T15. ADR: ADR-FTH-006, ADR-FTH-009.


```mermaid
flowchart TD
 A["Agent / RAG Designer"] -->|"CMP13Request"| B["CMP-13"]
 B -->|"Scoped operation"| C["CitationVerifier"]
 B -->|"Persist or read"| D[("ReviewStore")]
 B -->|"CMP13Result"| A
```

**Вход:**

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `candidate_sha256` | [Sha256](#sha256) | Да |
| `sealed_test_handle` | string; minLength=1 | Да |
| `criterion_sha256` | [Sha256](#sha256) | Да |

**Успех:** [EvaluationReceipt](#evaluationreceipt); **отказ:** [DomainError](#domainerror).

Предусловие: check reviewer mandate and separation from author. Действие: compare source bytes, locators, benchmark and critical defects. Фиксация: bind review receipt to exact candidate and policy. Отказ: unsupported claim or self-review → REJECTED/REVIEW_REQUIRED. Хранилище: `ReviewStore`, ключ: `receipt_id`, partition: `tenant_id + receipt_id`.

### CMP-14

**KB Lifecycle** · `publish(CMP14Request) -> CMP14Result` · MVP.

Требования: TZ-M05, TZ-M12; тесты: TZ-T05, TZ-T12. ADR: ADR-FTH-003, ADR-FTH-004, ADR-FTH-009.


```mermaid
flowchart TD
 A["Quality Validator"] -->|"CMP14Request"| B["CMP-14"]
 B -->|"Scoped operation"| C["PublicationRepository"]
 B -->|"Persist or read"| D[("KBStore")]
 B -->|"CMP14Result"| A
```

**Вход:**

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `candidate` | [KBCandidate](#kbcandidate) | Да |
| `review` | [EvaluationReceipt](#evaluationreceipt) | Да |
| `expected_active_version` | string; minLength=1 | Да |

**Успех:** [KBVersion](#kbversion); **отказ:** [DomainError](#domainerror).

Предусловие: verify candidate, review and staged graph/index digests. Действие: CAS active pointer with policy epoch and receipt/outbox in one transaction. Фиксация: expose only published version; revoke marks dependent reads denied. Отказ: lost review/epoch mismatch → no visible publication. Хранилище: `KBStore`, ключ: `kb_id + version`, partition: `tenant_id + kb_id + version`.

### CMP-15

**Config Registry** · `bind_config(CMP15Request) -> CMP15Result` · MVP.

Требования: TZ-M09, TZ-M16; тесты: TZ-T09, TZ-T16. ADR: ADR-FTH-006, ADR-FTH-009, ADR-FTH-010.


```mermaid
flowchart TD
 A["Agent Designers"] -->|"CMP15Request"| B["CMP-15"]
 B -->|"Scoped operation"| C["ManifestVerifier"]
 B -->|"Persist or read"| D[("ConfigStore")]
 B -->|"CMP15Result"| A
```

**Вход:**

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `kb` | [KBVersion](#kbversion) | Да |
| `prompt` | [PromptTemplateVersion](#prompttemplateversion) | Да |
| `rag` | [RAGProfileVersion](#ragprofileversion) | Да |
| `model_revision` | string; minLength=1 | Да |
| `receipt` | [EvaluationReceipt](#evaluationreceipt) | Да |

**Успех:** [AgentDesignManifest](#agentdesignmanifest); **отказ:** [DomainError](#domainerror).

Предусловие: validate tuple, immutable versions and matching eval digest. Действие: check compatibility; canonicalize and hash tuple. Фиксация: store approved binding only with approval; rollback rechecks current policy. Отказ: modified tuple or revoked KB → DENIED. Хранилище: `ConfigStore`, ключ: `agent_id + manifest_sha256`, partition: `tenant_id + agent_id + manifest_sha256`.

### CMP-16

**Knowledge API** · `query_agent(CMP16Request) -> CMP16Result` · MVP.

Требования: TZ-M06, TZ-M12; тесты: TZ-T06, TZ-T12. ADR: ADR-FTH-004, ADR-FTH-009.


```mermaid
flowchart TD
 A["Bound agent"] -->|"CMP16Request"| B["CMP-16"]
 B -->|"Scoped operation"| C["RetrievalPlanner"]
 B -->|"Persist or read"| D[("BindingStore")]
 B -->|"CMP16Result"| A
```

**Вход:**

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `binding` | [AgentBinding](#agentbinding) | Да |
| `query` | string; minLength=1; maxLength=16384 | Да |

**Успех:** [ScopedRetrievalResponse](#scopedretrievalresponse); **отказ:** [DomainError](#domainerror).

Предусловие: derive service identity from trusted context; check expiry/scope. Действие: call CMP08/09 with bound KB and budgets. Фиксация: recheck current epoch and emit filtered response with receipt. Отказ: cross-agent or expired binding → DENIED without metadata. Хранилище: `BindingStore`, ключ: `agent_id + kb_id + kb_version`, partition: `tenant_id + agent_id + principal_id`.

### CMP-17

**Audit Telemetry** · `record(CMP17Request) -> CMP17Result` · MVP.

Требования: TZ-M13; тесты: TZ-T13. ADR: ADR-FTH-004, ADR-FTH-009.


```mermaid
flowchart TD
 A["All protected components"] -->|"CMP17Request"| B["CMP-17"]
 B -->|"Scoped operation"| C["AppendOnlySink"]
 B -->|"Persist or read"| D[("AuditStore")]
 B -->|"CMP17Result"| A
```

**Вход:**

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `event` | [AuditEvent](#auditevent) | Да |

**Успех:** [AuditReceipt](#auditreceipt); **отказ:** [DomainError](#domainerror).

Предусловие: validate metadata allowlist and omit content/secrets. Действие: dedup event_id+digest; persist durable append. Фиксация: return trace-correlated receipt only after durability. Отказ: sink failure blocks protected output; mismatch CONFLICT. Хранилище: `AuditStore`, ключ: `event_id`, partition: `tenant_id + event_id`.

### CMP-18

**Provenance** · `attest(CMP18Request) -> CMP18Result` · MVP.

Требования: TZ-M13; тесты: TZ-T13. ADR: ADR-FTH-002, ADR-FTH-009.


```mermaid
flowchart TD
 A["Build or Source Owner"] -->|"CMP18Request"| B["CMP-18"]
 B -->|"Scoped operation"| C["ManifestSigner"]
 B -->|"Persist or read"| D[("ProvenanceStore")]
 B -->|"CMP18Result"| A
```

**Вход:**

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `artifact_id` | string; minLength=1 | Да |
| `artifact_sha256` | [Sha256](#sha256) | Да |
| `build_revision` | string; minLength=1 | Да |

**Успех:** [ProvenanceManifest](#provenancemanifest); **отказ:** [DomainError](#domainerror).

Предусловие: validate authorized builder and immutable artifact input. Действие: hash artifact and dependencies; bind SBOM/model/license metadata. Фиксация: verify signature at release; record manifest and receipt. Отказ: tampered build or unknown signer → no release. Хранилище: `ProvenanceStore`, ключ: `artifact_id + artifact_sha256`, partition: `tenant_id + artifact_id + artifact_sha256`.

### CMP-19

**Profile Factory** · `curate_profile(CMP19Request) -> CMP19Result` · FULL.

Требования: SYS-G13, SYS-G18, SYS-G16, SYS-G22; тесты: FULL-T19. ADR: ADR-FTH-006, ADR-FTH-008.


```mermaid
flowchart TD
 A["Profile Owner"] -->|"CMP19Request"| B["CMP-19"]
 B -->|"Scoped operation"| C["MethodReviewer"]
 B -->|"Persist or read"| D[("MethodStore")]
 B -->|"CMP19Result"| A
```

**Вход:**

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `profile_id` | string; minLength=1 | Да |
| `version` | string; minLength=1 | Да |
| `role` | string; minLength=1 | Да |
| `required_competency_ids` | array of string; minLength=1; minItems=1 | Да |
| `methods` | array of [MethodRecord](#methodrecord); minItems=1 | Да |
| `author_id` | string; minLength=1 | Да |

**Успех:** [MethodPackage](#methodpackage); **отказ:** [DomainError](#domainerror).

Предусловие: verify owner, source rights and competency criteria. Действие: assemble traceable methods, limits and independent review. Фиксация: issue CANDIDATE or REVIEW_REQUIRED; never claim competence from model text. Отказ: missing source or reviewer conflict → REVIEW_REQUIRED. Хранилище: `MethodStore`, ключ: `profile_id + version`, partition: `tenant_id + profile_id + version`.

### CMP-20

**Expert Lab** · `evaluate_hypotheses(CMP20Request) -> CMP20Result` · FULL.

Требования: SYS-G09, SYS-G10, SYS-G11, SYS-G12, SYS-G16, SYS-G22; тесты: FULL-T20. ADR: ADR-FTH-006, ADR-FTH-008.


```mermaid
flowchart TD
 A["Research Owner"] -->|"CMP20Request"| B["CMP-20"]
 B -->|"Scoped operation"| C["IndependentExperts"]
 B -->|"Persist or read"| D[("OpinionStore")]
 B -->|"CMP20Result"| A
```

**Вход:**

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `experiment_id` | string; minLength=1 | Да |
| `hypothesis_ids` | array of string; minLength=1; minItems=1 | Да |
| `context_sha256` | [Sha256](#sha256) | Да |
| `evidence` | array of [EvidenceLink](#evidencelink); minItems=1 | Да |
| `mandates` | array of [ExpertMandate](#expertmandate); minItems=2 | Да |
| `author_id` | string; minLength=1 | Да |

**Успех:** [ExpertLabResult](#expertlabresult); **отказ:** [DomainError](#domainerror).

Предусловие: freeze hypotheses, context and authorized evidence; verify mandates. Действие: collect separate opinions before aggregation; preserve dissent. Фиксация: record opinion hashes, conflicts and separate review. Отказ: missing mandate or common author masquerading as independent → BLOCKED. Хранилище: `OpinionStore`, ключ: `experiment_id`, partition: `tenant_id + experiment_id`.

### CMP-21

**Backtesting** · `backtest(CMP21Request) -> CMP21Result` · FULL.

Требования: SYS-G14, SYS-G20; тесты: FULL-T21. ADR: ADR-FTH-006, ADR-FTH-011.


```mermaid
flowchart TD
 A["Research Owner"] -->|"CMP21Request"| B["CMP-21"]
 B -->|"Scoped operation"| C["TemporalEvaluator"]
 B -->|"Persist or read"| D[("ExperimentStore")]
 B -->|"CMP21Result"| A
```

**Вход:**

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `run_id` | string; minLength=1 | Да |
| `dataset_sha256` | [Sha256](#sha256) | Да |
| `algorithm_sha256` | [Sha256](#sha256) | Да |
| `baseline_sha256` | [Sha256](#sha256) | Да |
| `split_sha256` | [Sha256](#sha256) | Да |
| `origin` | string; format=date-time | Да |
| `horizon_end` | string; format=date-time | Да |
| `train` | array of [TemporalRecord](#temporalrecord); minItems=1 | Да |
| `test` | array of [TemporalRecord](#temporalrecord); minItems=1 | Да |

**Успех:** [BacktestResult](#backtestresult); **отказ:** [DomainError](#domainerror).

Предусловие: freeze dataset, cutoff, horizon, algorithm and baseline. Действие: rolling-origin train only earlier known records; score later observed truth. Фиксация: record predictions, split, baseline metrics and uncertainty. Отказ: future availability or TEST tuning → INVALID; missing truth → UNKNOWN. Хранилище: `ExperimentStore`, ключ: `run_id`, partition: `tenant_id + run_id`.

### CMP-22

**Knowledge Export** · `export(CMP22Request) -> CMP22Result` · FULL.

Требования: SYS-G15, SYS-G17, SYS-G19, SYS-G22; тесты: FULL-T22. ADR: ADR-FTH-003, ADR-FTH-004, ADR-FTH-009.


```mermaid
flowchart TD
 A["Authorized Package Owner"] -->|"CMP22Request"| B["CMP-22"]
 B -->|"Scoped operation"| C["PackageBuilder"]
 B -->|"Persist or read"| D[("ExportStore")]
 B -->|"CMP22Result"| A
```

**Вход:**

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `package_id` | string; minLength=1 | Да |
| `manifest_sha256` | [Sha256](#sha256) | Да |
| `review_receipt_id` | string; minLength=1 | Да |
| `recipient_id` | string; minLength=1 | Да |
| `export_scope` | array of string; minLength=1; minItems=1 | Да |
| `expires_at` | string; format=date-time | Да |
| `members` | array of [ExportMember](#exportmember); minItems=1 | Да |

**Успех:** [ExportResult](#exportresult); **отказ:** [DomainError](#domainerror).

Предусловие: check separate export mandate and license for all dependencies. Действие: allowlist files; manifest digests; scope minimization; sign exact payload. Фиксация: recheck epoch; record delivery receipt, destination and expiry. Отказ: revoked scope, disallowed license or digest mismatch → BLOCKED; no raw graph export. Хранилище: `ExportStore`, ключ: `package_id`, partition: `tenant_id + package_id`.

## 4. Словарь всех моделей данных

Вложенные типы раскрываются ссылками на отдельные модели. Условные ограничения allOf/if/then/oneOf и точные правила остаются нормативными в машинной JSON Schema; ниже не замена валидатору.

### PolicyDecision

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `decision` | any; enum: ALLOW, DENY, INDETERMINATE | Да |
| `policy_revision` | string; minLength=1 | Да |
| `audit_id` | string; minLength=1 | Да |
| `principal_id` | string; minLength=1 | Да |
| `resource_id` | string; minLength=1 | Да |
| `effective_scope` | array of string | Нет |
| `reason_code` | string | Нет |
| `revocation_epoch` | integer; minimum=0 | Нет |


### SourceVersionRef

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `source_id` | string; minLength=1 | Да |
| `edition_id` | string; minLength=1 | Да |
| `sha256` | [Sha256](#sha256) | Да |
| `classification` | string; minLength=1 | Да |
| `policy_revision` | string; minLength=1 | Да |


### Sha256

string; pattern=^[a-f0-9]{64}$


### EvidenceLink

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `claim_id` | string; minLength=1 | Да |
| `source_id` | string; minLength=1 | Да |
| `edition_id` | string; minLength=1 | Да |
| `locator` | string; minLength=1 | Да |
| `fragment_sha256` | [Sha256](#sha256) | Да |
| `verification_status` | any; enum: CANDIDATE, REVIEW_REQUIRED, VERIFIED, REJECTED | Нет |


### KBCandidate

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `kb_id` | string; minLength=1 | Да |
| `tenant_id` | string; minLength=1 | Да |
| `sources` | array of [SourceVersionRef](#sourceversionref); minItems=1 | Да |
| `evidence_links` | array of [EvidenceLink](#evidencelink) | Нет |
| `graph_revision` | string; minLength=1 | Да |
| `index_revision` | string; minLength=1 | Да |
| `policy_revision` | string; minLength=1 | Да |
| `candidate_sha256` | [Sha256](#sha256) | Да |
| `status` | any; const: CANDIDATE | Да |


### KBVersion

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `kb_id` | string; minLength=1 | Да |
| `tenant_id` | string; minLength=1 | Да |
| `version` | string; minLength=1 | Да |
| `manifest_sha256` | [Sha256](#sha256) | Да |
| `policy_revision` | string; minLength=1 | Да |
| `status` | any; enum: APPROVED, PUBLISHED, DEPRECATED, REVOKED | Да |
| `revocation_epoch` | integer; minimum=0 | Да |
| `review_receipt_id` | string; minLength=1 | Нет |
| `source_versions` | array of [SourceVersionRef](#sourceversionref); minItems=1 | Нет |

Условные ограничения: см. точную машинную схему.


### AgentBinding

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `agent_id` | string; minLength=1 | Да |
| `principal_id` | string; minLength=1 | Да |
| `tenant_id` | string; minLength=1 | Да |
| `kb_id` | string; minLength=1 | Да |
| `kb_version` | string; minLength=1 | Да |
| `permitted_scope` | array of string | Да |
| `purpose` | string; minLength=1 | Да |
| `expires_at` | string; format=date-time | Да |
| `policy_revision` | string; minLength=1 | Да |


### PromptTemplateVersion

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `prompt_id` | string; minLength=1 | Да |
| `version` | string; minLength=1 | Да |
| `sha256` | [Sha256](#sha256) | Да |
| `status` | any; enum: CANDIDATE, EVALUATED, APPROVED, REVOKED | Да |
| `output_schema_ref` | string; minLength=1 | Да |
| `tool_policy_ref` | string; minLength=1 | Да |


### RAGProfileVersion

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `profile_id` | string; minLength=1 | Да |
| `version` | string; minLength=1 | Да |
| `kb_id` | string; minLength=1 | Да |
| `kb_version` | string; minLength=1 | Да |
| `retrieval_mode` | any; enum: LEXICAL, VECTOR, HYBRID, GRAPH_HYBRID | Да |
| `max_hops` | integer; minimum=0; maximum=10 | Да |
| `top_k` | integer; minimum=1; maximum=100 | Да |
| `max_context_tokens` | integer; minimum=1 | Да |
| `policy_revision` | string; minLength=1 | Да |
| `status` | any; enum: CANDIDATE, EVALUATED, APPROVED, REVOKED | Нет |


### AgentDesignManifest

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `agent_id` | string; minLength=1 | Да |
| `kb_version` | [KBVersion](#kbversion) | Да |
| `prompt_version` | [PromptTemplateVersion](#prompttemplateversion) | Да |
| `rag_profile_version` | [RAGProfileVersion](#ragprofileversion) | Да |
| `model_revision` | string; minLength=1 | Да |
| `policy_revision` | string; minLength=1 | Да |
| `evaluation_receipt_id` | string; minLength=1 | Да |
| `manifest_sha256` | [Sha256](#sha256) | Да |
| `status` | any; enum: CANDIDATE, APPROVED, REVOKED | Да |

Условные ограничения: см. точную машинную схему.


### ScopedRetrievalRequest

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `principal_id` | string; minLength=1 | Да |
| `tenant_id` | string; minLength=1 | Да |
| `kb_id` | string; minLength=1 | Да |
| `kb_version` | string; minLength=1 | Да |
| `query` | string; minLength=1 | Да |
| `purpose` | string; minLength=1 | Да |
| `trace_id` | string; minLength=1 | Да |


### ScopedRetrievalResponse

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `trace_id` | string | Да |
| `status` | any; enum: FOUND, NO_EVIDENCE, REVIEW_REQUIRED | Да |
| `evidence` | array of [EvidenceLink](#evidencelink) | Да |
| `policy_revision` | string | Нет |
| `kb_version` | string | Нет |

Условные ограничения: см. точную машинную схему.


### ReviewDecision

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `reviewer_id` | string; minLength=1 | Да |
| `decision` | any; enum: APPROVED, REJECTED, REVIEW_REQUIRED | Да |
| `candidate_sha256` | [Sha256](#sha256) | Да |
| `evidence_receipt_id` | string; minLength=1 | Да |
| `policy_revision` | string; minLength=1 | Да |


### RevocationRecord

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `kb_id` | string; minLength=1 | Да |
| `kb_version` | string; minLength=1 | Да |
| `actor_id` | string; minLength=1 | Да |
| `reason` | string; minLength=1 | Да |
| `revocation_epoch` | integer; minimum=1 | Да |
| `revoked_at` | string; format=date-time | Да |


### ServerContext

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `principal_id` | string; minLength=1 | Да |
| `tenant_id` | string; minLength=1 | Да |
| `purpose` | string; minLength=1 | Да |
| `policy_revision` | string; minLength=1 | Да |
| `revocation_epoch` | integer; minimum=0 | Да |
| `trace_id` | string; minLength=1 | Да |

Server-derived only; never trust fields from public clients.


### DomainError

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `code` | any; enum: DENIED, BLOCKED, INVALID, CONFLICT, REVIEW_REQUIRED, NO_EVIDENCE, TIMEOUT | Да |
| `trace_id` | string; minLength=1 | Да |


### JobReceipt

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `job_id` | string; minLength=1 | Да |
| `request_sha256` | [Sha256](#sha256) | Да |
| `tenant_id` | string; minLength=1 | Да |
| `status` | any; enum: ADMITTED, RUNNING, READY_DRAFT, FAILED, CANCELLED, BLOCKED, REVIEW_REQUIRED, RELEASED | Да |
| `audit_id` | string; minLength=1 | Да |
| `trace_id` | string; minLength=1 | Да |


### SourceHandle

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `authorized_handle` | string; minLength=1 | Да |
| `delivery_key` | string; minLength=1 | Да |
| `expected_sha256` | [Sha256](#sha256) | Да |
| `size_bytes` | integer; minimum=1; maximum=10485760 | Да |
| `media_type` | any; enum: text/plain, text/markdown, application/pdf | Да |


### IntakeReceipt

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `source` | [SourceVersionRef](#sourceversionref) | Да |
| `tenant_id` | string; minLength=1 | Да |
| `intake_id` | string; minLength=1 | Да |
| `delivery_key` | string; minLength=1 | Да |
| `audit_id` | string; minLength=1 | Да |


### ContentBlock

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `block_id` | string; minLength=1 | Да |
| `source` | [SourceVersionRef](#sourceversionref) | Да |
| `locator` | string; minLength=1 | Да |
| `page` | integer; minimum=1; maximum=1000 | Да |
| `kind` | any; enum: TEXT, OCR, TABLE, FIGURE | Да |
| `fragment_sha256` | [Sha256](#sha256) | Да |
| `text` | string; minLength=1; maxLength=16384 | Нет |
| `acl_scope` | array of string; minLength=1; minItems=1 | Да |


### PageCoverage

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `page` | integer; minimum=1; maximum=1000 | Да |
| `status` | any; enum: PARSED, BLANK_VERIFIED, REVIEW_REQUIRED | Да |
| `block_ids` | array of string; minLength=1; minItems=0 | Да |
| `defect_codes` | array of string; minLength=1; minItems=0 | Да |


### ParseResult

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `source` | [SourceVersionRef](#sourceversionref) | Да |
| `pages_total` | integer; minimum=1; maximum=1000 | Да |
| `pages` | array of [PageCoverage](#pagecoverage); minItems=1; maxItems=1000 | Да |
| `blocks` | array of [ContentBlock](#contentblock); minItems=0 | Да |
| `status` | any; enum: COMPLETE, REVIEW_REQUIRED | Да |
| `parser_revision` | string; minLength=1 | Да |


### ClaimCandidate

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `claim_id` | string; minLength=1 | Да |
| `kind` | any; enum: OBSERVATION, INTERPRETATION, UNKNOWN | Да |
| `statement` | string; minLength=1; maxLength=16384 | Да |
| `status` | any; enum: CANDIDATE, REVIEW_REQUIRED | Да |
| `evidence` | array of [EvidenceLink](#evidencelink); minItems=0 | Да |
| `acl_scope` | array of string; minLength=1; minItems=1 | Да |

Условные ограничения: см. точную машинную схему.


### GraphEdge

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `edge_id` | string; minLength=1 | Да |
| `from_claim_id` | string; minLength=1 | Да |
| `to_claim_id` | string; minLength=1 | Да |
| `relation` | any; enum: SUPPORTS, REFUTES, RELATED | Да |
| `ground_claim_ids` | array of string; minLength=1; minItems=1 | Да |
| `acl_scope` | array of string; minLength=1; minItems=1 | Да |


### GraphDelta

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `base_revision` | string; minLength=1 | Да |
| `claims` | array of [ClaimCandidate](#claimcandidate); minItems=1 | Да |
| `edges` | array of [GraphEdge](#graphedge); minItems=0 | Да |


### GraphRevision

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `revision` | string; minLength=1 | Да |
| `tenant_id` | string; minLength=1 | Да |
| `digest` | [Sha256](#sha256) | Да |
| `claim_count` | integer; minimum=0 | Да |
| `edge_count` | integer; minimum=0 | Да |
| `policy_revision` | string; minLength=1 | Да |


### IndexManifest

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `revision` | string; minLength=1 | Да |
| `graph_revision` | string; minLength=1 | Да |
| `tenant_id` | string; minLength=1 | Да |
| `model_revision` | string; minLength=1 | Да |
| `expected_count` | integer; minimum=0 | Да |
| `indexed_count` | integer; minimum=0 | Да |
| `digest` | [Sha256](#sha256) | Да |
| `status` | any; enum: READY, REVIEW_REQUIRED | Да |
| `policy_revision` | string; minLength=1 | Да |


### RetrievalBudget

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `top_k` | integer; minimum=1; maximum=10 | Да |
| `max_hops` | integer; minimum=0; maximum=2 | Да |
| `max_context_tokens` | integer; minimum=1; maximum=2048 | Да |
| `timeout_ms` | integer; minimum=1; maximum=180000 | Да |


### RetrievalPlan

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `plan_id` | string; minLength=1 | Да |
| `kb` | [KBVersion](#kbversion) | Да |
| `query_sha256` | [Sha256](#sha256) | Да |
| `mode` | any; enum: LEXICAL, VECTOR, HYBRID, GRAPH_HYBRID | Да |
| `budget` | [RetrievalBudget](#retrievalbudget) | Да |
| `policy_revision` | string; minLength=1 | Да |
| `revocation_epoch` | integer; minimum=0 | Да |
| `scope` | array of string; minLength=1; minItems=1 | Да |


### GraphPathProof

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `node_ids` | array of string; minLength=1; minItems=1 | Да |
| `edge_ids` | array of string; minLength=1; minItems=0 | Да |
| `grounds` | array of [EvidenceLink](#evidencelink); minItems=1 | Да |
| `policy_revision` | string; minLength=1 | Да |
| `revocation_epoch` | integer; minimum=0 | Да |


### EvidenceContext

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `plan_id` | string; minLength=1 | Да |
| `evidence` | array of [EvidenceLink](#evidencelink); minItems=0; maxItems=10 | Да |
| `paths` | array of [GraphPathProof](#graphpathproof); minItems=0; maxItems=10 | Да |
| `context_tokens` | integer; minimum=0; maximum=2048 | Да |
| `policy_revision` | string; minLength=1 | Да |
| `revocation_epoch` | integer; minimum=0 | Да |
| `status` | any; enum: FOUND, NO_EVIDENCE, REVIEW_REQUIRED | Да |

Условные ограничения: см. точную машинную схему.


### ReportClaim

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `claim_id` | string; minLength=1 | Да |
| `kind` | any; enum: OBSERVATION, INTERPRETATION, UNKNOWN | Да |
| `statement` | string; minLength=1; maxLength=16384 | Да |
| `evidence` | array of [EvidenceLink](#evidencelink); minItems=0 | Да |

Условные ограничения: см. точную машинную схему.


### DraftReport

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `run_id` | string; minLength=1 | Да |
| `config_sha256` | [Sha256](#sha256) | Да |
| `trace_id` | string; minLength=1 | Да |
| `policy_revision` | string; minLength=1 | Да |
| `revocation_epoch` | integer; minimum=0 | Да |
| `claims` | array of [ReportClaim](#reportclaim); minItems=0 | Да |
| `status` | any; enum: READY_DRAFT, REVIEW_REQUIRED, FAILED, CANCELLED, BLOCKED | Да |
| `audit_id` | string; minLength=1 | Да |
| `tool_calls` | integer; minimum=0; maximum=10 | Да |
| `retry_count` | integer; minimum=0; maximum=2 | Да |


### SessionMemory

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `session_id` | string; minLength=1 | Да |
| `tenant_id` | string; minLength=1 | Да |
| `principal_id` | string; minLength=1 | Да |
| `purpose` | string; minLength=1 | Да |
| `scope` | array of string; minLength=1; minItems=1 | Да |
| `policy_revision` | string; minLength=1 | Да |
| `expires_at` | string; format=date-time | Да |
| `content_sha256` | [Sha256](#sha256) | Да |
| `kind` | any; const: UNVERIFIED_CONTEXT | Да |


### AuditEvent

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `event_id` | string; minLength=1 | Да |
| `event_type` | any; enum: ADMIT, DECIDE, READ, BUILD, RUN, REVIEW, PUBLISH, REVOKE, DELIVER, ATTEST | Да |
| `object_ref` | string; minLength=1 | Да |
| `trace_id` | string; minLength=1 | Да |
| `tenant_id` | string; minLength=1 | Да |
| `outcome` | any; enum: ALLOW, DENY, BLOCKED, COMPLETED | Да |
| `policy_revision` | string; minLength=1 | Да |
| `revocation_epoch` | integer; minimum=0 | Да |


### AuditReceipt

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `event_id` | string; minLength=1 | Да |
| `audit_id` | string; minLength=1 | Да |
| `event_sha256` | [Sha256](#sha256) | Да |
| `recorded_at` | string; format=date-time | Да |
| `trace_id` | string; minLength=1 | Да |


### ProvenanceManifest

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `artifact_id` | string; minLength=1 | Да |
| `artifact_sha256` | [Sha256](#sha256) | Да |
| `build_revision` | string; minLength=1 | Да |
| `dependencies_sha256` | [Sha256](#sha256) | Да |
| `sbom_sha256` | [Sha256](#sha256) | Да |
| `model_revision` | string; minLength=1 | Да |
| `license_ref` | string; minLength=1 | Да |
| `manifest_sha256` | [Sha256](#sha256) | Да |


### EvaluationReceipt

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `receipt_id` | string; minLength=1 | Да |
| `candidate_sha256` | [Sha256](#sha256) | Да |
| `author_id` | string; minLength=1 | Да |
| `reviewer_id` | string; minLength=1 | Да |
| `split_sha256` | [Sha256](#sha256) | Да |
| `criterion_sha256` | [Sha256](#sha256) | Да |
| `policy_revision` | string; minLength=1 | Да |
| `status` | any; enum: APPROVED, REJECTED, REVIEW_REQUIRED | Да |
| `critical_defects` | integer; minimum=0 | Да |

Условные ограничения: см. точную машинную схему.


### CMP01Request

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `request_sha256` | [Sha256](#sha256) | Да |
| `idempotency_key` | string; minLength=1 | Да |
| `action` | any; enum: INGEST, QUERY | Да |
| `resource_id` | string; minLength=1 | Да |


### CMP01Result

object; additionalProperties=False / object; additionalProperties=False

Вариант 1:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: True | Да |
| `value` | [JobReceipt](#jobreceipt) | Да |

Вариант 2:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: False | Да |
| `error` | [DomainError](#domainerror) | Да |


### CMP02Request

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `resource_id` | string; minLength=1 | Да |
| `action` | string; minLength=1 | Да |


### CMP02Result

object; additionalProperties=False / object; additionalProperties=False

Вариант 1:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: True | Да |
| `value` | [PolicyDecision](#policydecision) | Да |

Вариант 2:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: False | Да |
| `error` | [DomainError](#domainerror) | Да |


### CMP03Request

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `handle` | [SourceHandle](#sourcehandle) | Да |


### CMP03Result

object; additionalProperties=False / object; additionalProperties=False

Вариант 1:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: True | Да |
| `value` | [IntakeReceipt](#intakereceipt) | Да |

Вариант 2:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: False | Да |
| `error` | [DomainError](#domainerror) | Да |


### CMP04Request

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `source` | [SourceVersionRef](#sourceversionref) | Да |
| `profile_revision` | string; minLength=1 | Да |


### CMP04Result

object; additionalProperties=False / object; additionalProperties=False

Вариант 1:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: True | Да |
| `value` | [ParseResult](#parseresult) / [TextParseResult](#textparseresult) | Да |

Вариант 2:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: False | Да |
| `error` | [DomainError](#domainerror) | Да |


### CMP05Request

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `blocks` | array of [ContentBlock](#contentblock) / [TextContentBlock](#textcontentblock); minItems=1 | Да |
| `profile_revision` | string; minLength=1 | Да |


### CMP05Result

object; additionalProperties=False / object; additionalProperties=False

Вариант 1:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: True | Да |
| `value` | array of [ClaimCandidate](#claimcandidate); minItems=0 | Да |

Вариант 2:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: False | Да |
| `error` | [DomainError](#domainerror) | Да |


### CMP06Request

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `delta` | [GraphDelta](#graphdelta) | Да |
| `expected_revision` | string; minLength=1 | Да |


### CMP06Result

object; additionalProperties=False / object; additionalProperties=False

Вариант 1:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: True | Да |
| `value` | [GraphRevision](#graphrevision) | Да |

Вариант 2:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: False | Да |
| `error` | [DomainError](#domainerror) | Да |


### CMP07Request

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `block_ids` | array of string; minLength=1; minItems=1 | Да |
| `graph_revision` | string; minLength=1 | Да |
| `model_revision` | string; minLength=1 | Да |


### CMP07Result

object; additionalProperties=False / object; additionalProperties=False

Вариант 1:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: True | Да |
| `value` | [IndexManifest](#indexmanifest) | Да |

Вариант 2:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: False | Да |
| `error` | [DomainError](#domainerror) | Да |


### CMP08Request

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `query` | string; minLength=1; maxLength=16384 | Да |
| `kb` | [KBVersion](#kbversion) | Да |
| `budget` | [RetrievalBudget](#retrievalbudget) | Да |


### CMP08Result

object; additionalProperties=False / object; additionalProperties=False

Вариант 1:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: True | Да |
| `value` | [RetrievalPlan](#retrievalplan) | Да |

Вариант 2:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: False | Да |
| `error` | [DomainError](#domainerror) | Да |


### CMP09Request

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `plan` | [RetrievalPlan](#retrievalplan) | Да |


### CMP09Result

object; additionalProperties=False / object; additionalProperties=False

Вариант 1:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: True | Да |
| `value` | [EvidenceContext](#evidencecontext) | Да |

Вариант 2:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: False | Да |
| `error` | [DomainError](#domainerror) | Да |


### CMP10Request

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `task` | string; minLength=1; maxLength=16384 | Да |
| `config` | [AgentDesignManifest](#agentdesignmanifest) | Да |
| `budget` | [RetrievalBudget](#retrievalbudget) | Да |
| `memory` | array of [SessionMemory](#sessionmemory); minItems=0 | Да |


### CMP10Result

object; additionalProperties=False / object; additionalProperties=False

Вариант 1:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: True | Да |
| `value` | [DraftReport](#draftreport) | Да |

Вариант 2:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: False | Да |
| `error` | [DomainError](#domainerror) | Да |


### CMP11Request

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `requirement_id` | string; minLength=1 | Да |
| `kb` | [KBVersion](#kbversion) | Да |


### CMP11Result

object; additionalProperties=False / object; additionalProperties=False

Вариант 1:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: True | Да |
| `value` | [PromptTemplateVersion](#prompttemplateversion) | Да |

Вариант 2:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: False | Да |
| `error` | [DomainError](#domainerror) | Да |


### CMP12Request

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `requirement_id` | string; minLength=1 | Да |
| `kb` | [KBVersion](#kbversion) | Да |
| `dev_split_sha256` | [Sha256](#sha256) | Да |


### CMP12Result

object; additionalProperties=False / object; additionalProperties=False

Вариант 1:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: True | Да |
| `value` | [RAGProfileVersion](#ragprofileversion) | Да |

Вариант 2:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: False | Да |
| `error` | [DomainError](#domainerror) | Да |


### CMP13Request

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `candidate_sha256` | [Sha256](#sha256) | Да |
| `sealed_test_handle` | string; minLength=1 | Да |
| `criterion_sha256` | [Sha256](#sha256) | Да |


### CMP13Result

object; additionalProperties=False / object; additionalProperties=False

Вариант 1:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: True | Да |
| `value` | [EvaluationReceipt](#evaluationreceipt) | Да |

Вариант 2:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: False | Да |
| `error` | [DomainError](#domainerror) | Да |


### CMP14Request

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `candidate` | [KBCandidate](#kbcandidate) | Да |
| `review` | [EvaluationReceipt](#evaluationreceipt) | Да |
| `expected_active_version` | string; minLength=1 | Да |


### CMP14Result

object; additionalProperties=False / object; additionalProperties=False

Вариант 1:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: True | Да |
| `value` | [KBVersion](#kbversion) | Да |

Вариант 2:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: False | Да |
| `error` | [DomainError](#domainerror) | Да |


### CMP15Request

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `kb` | [KBVersion](#kbversion) | Да |
| `prompt` | [PromptTemplateVersion](#prompttemplateversion) | Да |
| `rag` | [RAGProfileVersion](#ragprofileversion) | Да |
| `model_revision` | string; minLength=1 | Да |
| `receipt` | [EvaluationReceipt](#evaluationreceipt) | Да |


### CMP15Result

object; additionalProperties=False / object; additionalProperties=False

Вариант 1:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: True | Да |
| `value` | [AgentDesignManifest](#agentdesignmanifest) | Да |

Вариант 2:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: False | Да |
| `error` | [DomainError](#domainerror) | Да |


### CMP16Request

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `binding` | [AgentBinding](#agentbinding) | Да |
| `query` | string; minLength=1; maxLength=16384 | Да |


### CMP16Result

object; additionalProperties=False / object; additionalProperties=False

Вариант 1:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: True | Да |
| `value` | [ScopedRetrievalResponse](#scopedretrievalresponse) | Да |

Вариант 2:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: False | Да |
| `error` | [DomainError](#domainerror) | Да |


### CMP17Request

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `event` | [AuditEvent](#auditevent) | Да |


### CMP17Result

object; additionalProperties=False / object; additionalProperties=False

Вариант 1:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: True | Да |
| `value` | [AuditReceipt](#auditreceipt) | Да |

Вариант 2:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: False | Да |
| `error` | [DomainError](#domainerror) | Да |


### CMP18Request

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `artifact_id` | string; minLength=1 | Да |
| `artifact_sha256` | [Sha256](#sha256) | Да |
| `build_revision` | string; minLength=1 | Да |


### CMP18Result

object; additionalProperties=False / object; additionalProperties=False

Вариант 1:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: True | Да |
| `value` | [ProvenanceManifest](#provenancemanifest) | Да |

Вариант 2:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: False | Да |
| `error` | [DomainError](#domainerror) | Да |


### TextContentBlock

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `block_id` | string; minLength=1 | Да |
| `source` | [SourceVersionRef](#sourceversionref) | Да |
| `locator` | string; minLength=1 | Да |
| `kind` | any; enum: TEXT | Да |
| `fragment_sha256` | [Sha256](#sha256) | Да |
| `text` | string; minLength=1; maxLength=16384 | Нет |
| `acl_scope` | array of string; minLength=1; minItems=1 | Да |
| `offset_start` | integer; minimum=0 | Да |
| `offset_end` | integer; minimum=1 | Да |


### TextParseResult

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `source` | [SourceVersionRef](#sourceversionref) | Да |
| `blocks` | array of [TextContentBlock](#textcontentblock) | Да |
| `status` | any; enum: COMPLETE, REVIEW_REQUIRED | Да |
| `defect_codes` | array of string; minLength=1 | Да |
| `parser_revision` | string; minLength=1 | Да |


### MethodSource

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `source` | [SourceVersionRef](#sourceversionref) | Да |
| `locator` | string; minLength=1 | Да |
| `license_ref` | string; minLength=1 | Да |


### MethodRecord

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `method_id` | string; minLength=1 | Да |
| `version` | string; minLength=1 | Да |
| `competency_id` | string; minLength=1 | Да |
| `source` | [MethodSource](#methodsource) | Да |
| `limitations` | string; minLength=1 | Да |
| `method_sha256` | [Sha256](#sha256) | Да |


### ProfileRequest

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `profile_id` | string; minLength=1 | Да |
| `version` | string; minLength=1 | Да |
| `role` | string; minLength=1 | Да |
| `required_competency_ids` | array of string; minLength=1; minItems=1 | Да |
| `methods` | array of [MethodRecord](#methodrecord); minItems=1 | Да |
| `author_id` | string; minLength=1 | Да |


### MethodPackage

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `profile_id` | string; minLength=1 | Да |
| `version` | string; minLength=1 | Да |
| `methods` | array of [MethodRecord](#methodrecord); minItems=1 | Да |
| `missing_competency_ids` | array of string; minLength=1; minItems=0 | Да |
| `candidate_sha256` | [Sha256](#sha256) | Да |
| `status` | any; enum: CANDIDATE, REVIEW_REQUIRED | Да |


### ExpertMandate

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `expert_id` | string; minLength=1 | Да |
| `mandate_id` | string; minLength=1 | Да |
| `independence_group` | string; minLength=1 | Да |
| `purpose` | string; minLength=1 | Да |
| `expires_at` | string; format=date-time | Да |
| `conflict_declared` | boolean | Да |


### ExpertLabRequest

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `experiment_id` | string; minLength=1 | Да |
| `hypothesis_ids` | array of string; minLength=1; minItems=1 | Да |
| `context_sha256` | [Sha256](#sha256) | Да |
| `evidence` | array of [EvidenceLink](#evidencelink); minItems=1 | Да |
| `mandates` | array of [ExpertMandate](#expertmandate); minItems=2 | Да |
| `author_id` | string; minLength=1 | Да |


### ExpertOpinion

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `expert_id` | string; minLength=1 | Да |
| `hypothesis_id` | string; minLength=1 | Да |
| `stance` | any; enum: SUPPORT, REFUTE, UNKNOWN | Да |
| `evidence` | array of [EvidenceLink](#evidencelink); minItems=0 | Да |
| `opinion_sha256` | [Sha256](#sha256) | Да |
| `limitations` | string; minLength=1 | Да |


### ExpertLabResult

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `experiment_id` | string; minLength=1 | Да |
| `context_sha256` | [Sha256](#sha256) | Да |
| `opinions` | array of [ExpertOpinion](#expertopinion); minItems=2 | Да |
| `candidate_sha256` | [Sha256](#sha256) | Да |
| `status` | any; enum: REVIEW_REQUIRED, CANDIDATE | Да |


### TemporalRecord

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `record_id` | string; minLength=1 | Да |
| `event_at` | string; format=date-time | Да |
| `available_at` | string; format=date-time | Да |
| `value` | number | Да |


### BacktestRequest

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `run_id` | string; minLength=1 | Да |
| `dataset_sha256` | [Sha256](#sha256) | Да |
| `algorithm_sha256` | [Sha256](#sha256) | Да |
| `baseline_sha256` | [Sha256](#sha256) | Да |
| `split_sha256` | [Sha256](#sha256) | Да |
| `origin` | string; format=date-time | Да |
| `horizon_end` | string; format=date-time | Да |
| `train` | array of [TemporalRecord](#temporalrecord); minItems=1 | Да |
| `test` | array of [TemporalRecord](#temporalrecord); minItems=1 | Да |


### ForecastPair

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `record_id` | string; minLength=1 | Да |
| `event_at` | string; format=date-time | Да |
| `predicted` | number | Да |
| `baseline_predicted` | number | Да |
| `actual` | number | Да |


### BacktestResult

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `run_id` | string; minLength=1 | Да |
| `dataset_sha256` | [Sha256](#sha256) | Да |
| `split_sha256` | [Sha256](#sha256) | Да |
| `algorithm_sha256` | [Sha256](#sha256) | Да |
| `baseline_sha256` | [Sha256](#sha256) | Да |
| `origin` | string; format=date-time | Да |
| `horizon_end` | string; format=date-time | Да |
| `pairs` | array of [ForecastPair](#forecastpair); minItems=1 | Да |
| `mae` | number; minimum=0 | Да |
| `baseline_mae` | number; minimum=0 | Да |
| `status` | any; enum: CANDIDATE, REVIEW_REQUIRED | Да |


### ExportMember

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `artifact_id` | string; minLength=1 | Да |
| `sha256` | [Sha256](#sha256) | Да |
| `relative_path` | string; minLength=1 | Да |
| `size_bytes` | integer; minimum=0 | Да |
| `license_ref` | string; minLength=1 | Да |
| `scope` | array of string; minLength=1; minItems=1 | Да |


### ExportRequest

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ctx` | [ServerContext](#servercontext) | Да |
| `package_id` | string; minLength=1 | Да |
| `manifest_sha256` | [Sha256](#sha256) | Да |
| `review_receipt_id` | string; minLength=1 | Да |
| `recipient_id` | string; minLength=1 | Да |
| `export_scope` | array of string; minLength=1; minItems=1 | Да |
| `expires_at` | string; format=date-time | Да |
| `members` | array of [ExportMember](#exportmember); minItems=1 | Да |


### ExportResult

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `package_id` | string; minLength=1 | Да |
| `manifest_sha256` | [Sha256](#sha256) | Да |
| `payload_sha256` | [Sha256](#sha256) | Да |
| `signature_ref` | string; minLength=1 | Да |
| `delivery_receipt_id` | string; minLength=1 | Да |
| `recipient_id` | string; minLength=1 | Да |
| `expires_at` | string; format=date-time | Да |
| `status` | any; enum: DELIVERED | Да |


### CMP19Request

Ссылка: [ProfileRequest](#profilerequest)


### CMP19Result

object; additionalProperties=False / object; additionalProperties=False

Вариант 1:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: True | Да |
| `value` | [MethodPackage](#methodpackage) | Да |

Вариант 2:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: False | Да |
| `error` | [DomainError](#domainerror) | Да |


### CMP20Request

Ссылка: [ExpertLabRequest](#expertlabrequest)


### CMP20Result

object; additionalProperties=False / object; additionalProperties=False

Вариант 1:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: True | Да |
| `value` | [ExpertLabResult](#expertlabresult) | Да |

Вариант 2:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: False | Да |
| `error` | [DomainError](#domainerror) | Да |


### CMP21Request

Ссылка: [BacktestRequest](#backtestrequest)


### CMP21Result

object; additionalProperties=False / object; additionalProperties=False

Вариант 1:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: True | Да |
| `value` | [BacktestResult](#backtestresult) | Да |

Вариант 2:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: False | Да |
| `error` | [DomainError](#domainerror) | Да |


### CMP22Request

Ссылка: [ExportRequest](#exportrequest)


### CMP22Result

object; additionalProperties=False / object; additionalProperties=False

Вариант 1:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: True | Да |
| `value` | [ExportResult](#exportresult) | Да |

Вариант 2:

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `ok` | any; const: False | Да |
| `error` | [DomainError](#domainerror) | Да |


### JobAdmissionCommand

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `action` | any; enum: INGEST, QUERY | Да |
| `resource_id` | string; minLength=1 | Да |
| `idempotency_key` | string; minLength=1 | Да |

Public command only. ServerContext and request_sha256 are derived by gateway. Runtime limits are pinned configuration.


### PolicyCheckCommand

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `action` | string; minLength=1 | Да |
| `resource_id` | string; minLength=1 | Да |

Caller supplies a requested action and resource reference only. Identity, tenant, purpose and policy snapshot come from the trusted server context. Unknown actions are denied by CMP-02.


### PolicyCheckReceipt

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `decision` | any; enum: ALLOW, DENY | Да |
| `trace_id` | string; minLength=1 | Да |
| `audit_id` | string; minLength=1 | Да |

Minimal public projection of a current, audited policy decision. Not an authorization token; every protected operation rechecks policy.


### KBCreateCommand

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `kb_id` | string; minLength=1 | Да |
| `sources` | array of [SourceVersionRef](#sourceversionref); minItems=1 | Да |
| `graph_revision` | string; minLength=1 | Да |
| `index_revision` | string; minLength=1 | Да |


### KBCandidateReceipt

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `kb_id` | string; minLength=1 | Да |
| `version` | string; minLength=1 | Да |
| `candidate_sha256` | [Sha256](#sha256) | Да |
| `status` | any; const: CANDIDATE | Да |


### KBReviewCommand

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `candidate_sha256` | [Sha256](#sha256) | Да |
| `evaluation_receipt_id` | string; minLength=1 | Да |
| `decision` | any; enum: APPROVED, REJECTED, REVIEW_REQUIRED | Да |


### KBPublishCommand

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `candidate_sha256` | [Sha256](#sha256) | Да |
| `review_receipt_id` | string; minLength=1 | Да |
| `expected_active_version` | string; minLength=1 | Да |


### KBRevokeCommand

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `expected_manifest_sha256` | [Sha256](#sha256) | Да |
| `reason` | string; minLength=1 | Да |


### KBRevocationReceipt

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `kb_id` | string; minLength=1 | Да |
| `version` | string; minLength=1 | Да |
| `revocation_epoch` | integer; minimum=1 | Да |
| `status` | any; const: REVOKED | Да |


### AgentQueryCommand

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `agent_id` | string; minLength=1 | Да |
| `kb_id` | string; minLength=1 | Да |
| `kb_version` | string; minLength=1 | Да |
| `query` | string; minLength=1; maxLength=16384 | Да |


### AgentDesignCommand

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `requirement_id` | string; minLength=1 | Да |
| `kb_id` | string; minLength=1 | Да |
| `kb_version` | string; minLength=1 | Да |


### AgentDesignCandidateReceipt

| Поле | Тип и ограничения | Обязательно |
|---|---|---|
| `design_id` | string; minLength=1 | Да |
| `prompt` | any | Да |
| `rag` | any | Да |
| `status` | any; const: CANDIDATE | Да |

