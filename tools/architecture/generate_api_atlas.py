import json,yaml
from pathlib import Path
p=Path(__file__).resolve().parents[2]/'docs/architecture/contracts'
s=json.loads((p/'alina-core-draft.schema.json').read_text())['$defs']
a=yaml.safe_load((p/'alina-architecture.openapi.yaml').read_text())
m={x['id']:x for x in json.loads((p/'alina-component-models.json').read_text())['components']}
ports=sum([json.loads((p/f).read_text())['ports'] for f in ('alina-domain-ports.json','alina-full-ports.json')],[])
def anchor(k): return '#'+k.lower()
def link(k): return f'[{k}]({anchor(k)})'
def desc(v):
 if '$ref' in v:
  k=v['$ref'].split('/')[-1]; return link(k) if k in s else v['$ref']
 if 'oneOf' in v: return ' / '.join(desc(x) for x in v['oneOf'])
 if 'anyOf' in v: return ' / '.join(desc(x) for x in v['anyOf'])
 t=v.get('type','any')
 if t=='array': t='array of '+desc(v.get('items',{}))
 if isinstance(t,list): t=', '.join(t)
 if 'enum' in v: t+='; enum: '+', '.join(map(str,v['enum']))
 if 'const' in v:t+='; const: '+str(v['const'])
 for k in ['minLength','maxLength','minimum','maximum','minItems','maxItems','pattern','format','additionalProperties']:
  if k in v:t+=f'; {k}={v[k]}'
 return str(t).replace('|','&#124;')
def table(v):
 if '$ref' in v:return 'Ссылка: '+desc(v)+'\n'
 if 'properties' not in v:return desc(v)+'\n'
 req=set(v.get('required',[]))
 return '| Поле | Тип и ограничения | Обязательно |\n|---|---|---|\n'+''.join(f'| `{k}` | {desc(x)} | {"Да" if k in req else "Нет"} |\n' for k,x in v['properties'].items())
out=['# ALINA/FATHER — единый атлас API и контрактов данных v0.1\n\n09.12.2026 · DESIGN / REVIEW_REQUIRED. Источник истины — [OpenAPI](alina-architecture.openapi.yaml), [JSON Schema](alina-core-draft.schema.json), [MVP ports](alina-domain-ports.json), [FULL ports](alina-full-ports.json), [реестр моделей](alina-component-models.json). Схемы ниже — логическая топология, не доказательство реализации. HTTP DTO не равен внутреннему порту; 4 FULL не публикуются.\n\n## 1. Контекст и маршрутизация\n\n']
def diagram(lines):
 out.append('\n```mermaid\nflowchart TD\n'+'\n'.join(lines)+'\n```\n\n')
diagram([' U["Web UI / permitted clients"] -->|"HTTP DTO"| G["CMP-01 Gateway"]',' G -->|"Trusted identity"| P["CMP-02 Policy"]',' P -->|"PolicyDecision"| G',' G -->|"CMP01Request"| J["Job orchestration"]',' J --> K["Knowledge pipeline"]',' J --> R["Retrieval and agent pipeline"]',' J --> C["Configuration and lifecycle"]',' G -->|"AuditEvent"| A["CMP-17 Audit"]',' C -->|"Artifact metadata"| V["CMP-18 Provenance"]'])
out.append('**Граница доверия:** ctx, principal, tenant membership, policy revision, revocation epoch и trace определяются сервером. Внешние поля, совпадающие с внутренними именами, не становятся авторитетными. Все вызовы имеют typed result; отказ не заменяется пустым успешным результатом.\n\n')
diagram([' A["CMP-03 register"] -->|"IntakeReceipt / source reference"| B["CMP-04 parse"]',' B -->|"Content blocks"| C["CMP-05 extract"]',' C -->|"Claim candidates"| D["CMP-06 apply"]',' D -->|"GraphRevision"| E["CMP-07 build_index"]',' E -->|"IndexManifest"| F["CMP-14 publish gate"]'])
diagram([' A["CMP-16 query_agent"] -->|"Authorized scoped query"| B["CMP-08 plan"]',' B -->|"RetrievalPlan"| C["CMP-09 retrieve"]',' C -->|"EvidenceContext"| D["CMP-10 execute"]',' D -->|"DraftReport"| E["Review and release gate"]'])
diagram([' A["CMP-11 propose_prompt"] -->|"PromptTemplateVersion"| D["CMP-15 bind_config"]',' B["CMP-12 propose_rag"] -->|"RAGProfileVersion"| D',' C["CMP-13 evaluate"] -->|"EvaluationReceipt"| D',' E["CMP-14 publish"] -->|"KBVersion"| D',' D -->|"AgentDesignManifest"| F["CMP-16 query_agent"]'])
diagram([' A["CMP-19 curate_profile"] -->|"MethodPackage"| B["CMP-20 evaluate_hypotheses"]',' B -->|"ExpertLabResult"| C["CMP-22 export gate"]',' D["CMP-21 backtest"] -->|"BacktestResult"| C',' E["CMP-18 attest"] -->|"ProvenanceManifest"| C'])
out.append('Стрелки показывают логическую передачу через orchestration/адаптеры, не прямое присваивание целого результата запросу. Binding полей, права и версия проверяются на каждом переходе. Mandatory audit CMP-17 и policy CMP-02 действуют на защищённых операциях всех конвейеров.\n\n## 2. HTTP API — существующие операции\n\n')
for path,ops in a['paths'].items():
 for verb,o in ops.items():
  if verb not in ('get','post','patch','put','delete'):continue
  out.append(f'### {verb.upper()} {path}\n\nКомпонент: {o.get("x-father-cmp")}; operationId: `{o["operationId"]}`. {o.get("summary","")}\n\n')
  for param in o.get('parameters',[]):
   if '$ref' in param:param=a['components']['parameters'][param['$ref'].split('/')[-1]]
   out.append('Path parameter: `'+param['name']+'` — '+desc(param['schema'])+'; required='+str(param.get('required',False))+'\n\n')
  v=o.get('requestBody',{}).get('content',{}).get('application/json',{}).get('schema')
  out.append('**Вход:**\n\n'+(table(v) if v else 'Тело не описано.\n')+'\n**Выходы:**\n\n| HTTP | Контракт | Описание |\n|---|---|---|\n')
  for status,r in o['responses'].items():
   if '$ref' in r:r=a['components']['responses'][r['$ref'].split('/')[-1]]
   v=r.get('content',{}).get('application/json',{}).get('schema')
   out.append(f'| {status} | {desc(v) if v else "Тело не задано"} | {r.get("description","").replace("|","&#124;")} |\n')
  out.append('\n'+('**Граница:** публичная команда отделена от внутреннего ctx.\n\n' if path in ('/v1/jobs','/v1/policy/decisions') or path.startswith(('/v1/kb/','/v1/agents/')) else '**Открыто:** транспортный binding к внутреннему порту, валидация серверных полей и lifecycle требуют согласования; не использовать DTO как доверенный контекст.\n\n'))
out.append('''## 2.1. Матрица транспортных преобразований (проектная)
 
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
 
''')
out.append('''## 2.2. CMP-02 — точный транспортный контракт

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

''')
out.append('''## 2.3. CMP-14 — контракты жизненного цикла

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

''')
out.append('''## 2.4. CMP-16/08/09 — поиск агента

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

''')
out.append('## 3. Реестр всех 22 внутренних API\n\n| Компонент | Метод | Вход | Выход | Область |\n|---|---|---|---|---|\n')
for x in ports:out.append(f'| [{x["component"]}](#{x["component"].lower()}) | `{x["method"]}` | {link(x["request"])} | {link(x["result"])} | {m[x["component"]]["scope"]} |\n')
for x in ports:
 k=x['component']; c=m[k]; out.append(f'\n### {k}\n\n**{c["name"]}** · `{x["method"]}({x["request"]}) -> {x["result"]}` · {c["scope"]}.\n\nТребования: {", ".join(x["requirements"])}; тесты: {", ".join(x["tests"])}. ADR: {", ".join(c["adr"])}.\n\n')
 diagram([f' A["{c["caller"]}"] -->|"{x["request"]}"| B["{k}"]',f' B -->|"Scoped operation"| C["{c["adapter"]}"]',f' B -->|"Persist or read"| D[("{c["store"]}")]',f' B -->|"{x["result"]}"| A'])
 req=s[x['request']]; req=s[req['$ref'].split('/')[-1]] if '$ref' in req else req
 out.append('**Вход:**\n\n'+table(req)+'\n**Успех:** '+desc(s[x['result']]['oneOf'][0]['properties']['value'])+'; **отказ:** '+link('DomainError')+'.\n\n')
 out.append(f'Предусловие: {c["precondition"]}. Действие: {c["action"]}. Фиксация: {c["commit"]}. Отказ: {c["failure"]}. Хранилище: `{c["store"]}`, ключ: `{c["key"]}`, partition: `{c["partition"]}`.\n')
out.append('\n## 4. Словарь всех моделей данных\n\nВложенные типы раскрываются ссылками на отдельные модели. Условные ограничения allOf/if/then/oneOf и точные правила остаются нормативными в машинной JSON Schema; ниже не замена валидатору.\n')
for k,v in s.items():
 out.append(f'\n### {k}\n\n'+table(v)+'\n')
 if 'description' in v:out.append(v['description']+'\n\n')
 if 'oneOf' in v and all('properties' in x for x in v['oneOf']):
  for i,x in enumerate(v['oneOf']):out.append(f'Вариант {i+1}:\n\n'+table(x)+'\n')
 if any(k in v for k in ('allOf','if','then','not','dependentRequired','anyOf')):out.append('Условные ограничения: см. точную машинную схему.\n\n')
(p/'ALINA_API_CONTRACT_ATLAS_v0.1.md').write_text(''.join(out),encoding='utf8')
