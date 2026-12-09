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
  out.append('\n'+('**Граница:** публичная команда отделена от внутреннего ctx.\n\n' if path in ('/v1/jobs','/v1/policy/decisions') else '**Открыто:** транспортный binding к внутреннему порту, валидация серверных полей и lifecycle требуют согласования; не использовать DTO как доверенный контекст.\n\n'))
out.append('''## 2.1. Матрица транспортных преобразований (проектная)
 
| HTTP operationId | Внутренний порт / владелец | Преобразование | Необходимый контроль |
|---|---|---|---|
| admitJob | CMP-01 admit | action/resource_id/idempotency_key → CMP01Request, ctx и digest серверные | IAM, canonicalization, replay, audit |
| evaluatePolicy | CMP-02 decide | action/resource_id → CMP02Request; ctx из IAM; PolicyDecision → PolicyCheckReceipt | self-check, current epoch, audit; binding DESIGN |
| createKBCandidate | CMP-14 lifecycle | candidate DTO → проверяемая запись кандидата; отдельного внутреннего порта create нет | серверная сборка digest и tenant; binding OPEN |
| reviewKBVersion | CMP-14 lifecycle | path kb/version + review DTO → проверяемая квитанция | reviewer из IAM, independent mandate; binding OPEN |
| publishKBVersion | CMP-14 publish | path → exact candidate/review/expected_active_version + ctx | CAS, review and audit; binding OPEN |
| revokeKBVersion | CMP-14 lifecycle | path + revoke DTO → server-side revocation record | actor/epoch/time server-owned; binding OPEN |
| scopedAgentKnowledgeQuery | CMP-08 plan / CMP-09 retrieve | query + exact KB → plan and evidence; ctx from IAM, budgets server config | scoped retrieval, recheck, no direct DB; binding OPEN |
| proposeAgentDesign | CMP-11/12 + CMP-15 | requirement and exact KB → prompt/RAG candidates → reviewed binding | existing manifest DTO is not the internal request; binding OPEN |
 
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
