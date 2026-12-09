# ALINA — детальные модели 22 компонентов (тома 06–08)

> **Контроль отображения Mermaid (FATHER):** каждая схема — отдельный fenced-блок `mermaid`, одна инструкция на строку. В подписях не использовать `;` (заменять запятой), сложные подписи узлов и связей заключать в кавычки; не применять HTML и директивы конфигурации. До коммита проверять все блоки парсером Mermaid и отдельно визуально проверять отображение в GitHub, включая раскрываемые секции. Ошибки синтаксиса блокируют приёмку; проверка парсера не заменяет визуальную проверку и ГОСТ.

Редакция 0.4 · 08.12.2026 · **DESIGN BASELINE / REVIEW_REQUIRED**. Связано с [LLD](ALINA_PROGRAM_BLOCKS_AND_BUILD_PLAN_v0.1.md), [ТЗ](../04_TECHNICAL_SPECIFICATION.md), [HLD](FATHER_ALINA_L3_SEQUENCE_DFD_ER_DEPLOYMENT_v0.1.md), [ADR](FATHER_ALINA_ADR_DECISIONS_BUNDLE_v0.1.md), [информационной моделью](ALINA_KNOWLEDGE_BASE_SECURITY_ARCHITECTURE_v0.1.md), [машинным реестром](contracts/alina-component-models.json). Это детальное проектирование, не UML из реализованного кода. 18 MVP портов используют исходную схему; 4 FULL — отдельный кандидатный контракт, не изменение acceptance scope.

## Навигация по компонентам

Основная DFD каждого компонента видна сразу. Остальные схемы открываются по нажатию на заголовок — это сокращает вертикальные интервалы и сохраняет полный инженерный материал.

| MVP: компоненты 01–11 | MVP/FULL: компоненты 12–22 |
|---|---|
| [CMP-01 — API Gateway (MVP)](#cmp-01--api-gateway-mvp) | [CMP-12 — RAG Designer (MVP)](#cmp-12--rag-designer-mvp) |
| [CMP-02 — Identity Policy (MVP)](#cmp-02--identity-policy-mvp) | [CMP-13 — Quality Validator (MVP)](#cmp-13--quality-validator-mvp) |
| [CMP-03 — Source Registry (MVP)](#cmp-03--source-registry-mvp) | [CMP-14 — KB Lifecycle (MVP)](#cmp-14--kb-lifecycle-mvp) |
| [CMP-04 — Parser (MVP)](#cmp-04--parser-mvp) | [CMP-15 — Config Registry (MVP)](#cmp-15--config-registry-mvp) |
| [CMP-05 — Evidence Extractor (MVP)](#cmp-05--evidence-extractor-mvp) | [CMP-16 — Knowledge API (MVP)](#cmp-16--knowledge-api-mvp) |
| [CMP-06 — Graph Builder (MVP)](#cmp-06--graph-builder-mvp) | [CMP-17 — Audit Telemetry (MVP)](#cmp-17--audit-telemetry-mvp) |
| [CMP-07 — Embedding Indexer (MVP)](#cmp-07--embedding-indexer-mvp) | [CMP-18 — Provenance (MVP)](#cmp-18--provenance-mvp) |
| [CMP-08 — Retrieval Planner (MVP)](#cmp-08--retrieval-planner-mvp) | [CMP-19 — Profile Factory (FULL)](#cmp-19--profile-factory-full) |
| [CMP-09 — Retriever (MVP)](#cmp-09--retriever-mvp) | [CMP-20 — Expert Lab (FULL)](#cmp-20--expert-lab-full) |
| [CMP-10 — Agent Workflow (MVP)](#cmp-10--agent-workflow-mvp) | [CMP-21 — Backtesting (FULL)](#cmp-21--backtesting-full) |
| [CMP-11 — Prompt Designer (MVP)](#cmp-11--prompt-designer-mvp) | [CMP-22 — Knowledge Export (FULL)](#cmp-22--knowledge-export-full) |

## Общие правила
Все данные только в trusted tenant boundary, входные документы/LLM output недоверенные, пользовательский JSON не задаёт principal. DFD — логические потоки, не сеть; хранилища на рисунках — логические владельцы записей (могут быть одной СУБД). Классы — проектные интерфейсы, не существующие Python classes. PK/FK всегда tenant-scoped; результаты после проверки policy/epoch и обязательной квитанции. Методы используют typed result/error, source revision, trace. Все `NOT_RUN` runtime tests не объявляются пройденными. Источники прочитаны по указанным фрагментам 08.12.2026; не подразумевают нормативную применимость или сертификацию. Схемы Mermaid предназначены для GitHub; визуальное рендер-ревью отдельно.

## Источники проектных решений
- **HTTP** — [RFC 9110 §9.2.2](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2). Idempotency semantics; delivery keys and transactions are ALINA design.
- **ABAC** — [NIST SP 800-162 (2019), Abstract](https://csrc.nist.gov/pubs/sp/800/162/upd2/final). Attributes of subject, object, action and environment govern policy; local epoch/tenant rules are own implementation.
- **PROV** — [W3C PROV-DM §5.2.1 Derivation](https://www.w3.org/TR/prov-dm/#term-Derivation). Link derived and used entities with activity; ALINA locators, grants and hashes are additional design.
- **NIST** — [NIST AI 600-1, MS-2.3-002/003, MS-2.5-001](https://doi.org/10.6028/NIST.AI.600-1). Empirical evaluation and release oversight; thresholds and role separation are own design.
- **RAG** — [Lewis et al., NeurIPS 2020, Abstract](https://papers.nips.cc/paper_files/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html). Retrieval-augmented generation is an alternative, not a measured ALINA baseline.
- **GRAPH** — [Edge et al., arXiv:2404.16130v2, Abstract](https://arxiv.org/abs/2404.16130). GraphRAG is a candidate for corpus-level questions; this does not establish ACL or local performance.
- **OWASP** — [OWASP LLM01:2025 Prompt Injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/). Untrusted content can influence model behavior; use isolated tool gateway and explicit authority.
- **JCS** — [RFC 8785 §3](https://www.rfc-editor.org/rfc/rfc8785.html#section-3). Canonical representation for stable digests; use compliant library and test vectors, not ad hoc sorted JSON.
- **BAGIT** — [RFC 8493 §2.1.3](https://www.rfc-editor.org/rfc/rfc8493.html). Package file manifests and integrity; confidentiality, signature, authorization and revoke remain ALINA controls.
- **TIME** — [Hyndman & Athanasopoulos, FPP3 Chapter 5, time series cross-validation](https://otexts.com/fpp3/toolbox.html). Rolling forecast origin; use only data available at origin; no claimed forecast accuracy.

## CMP-01 — API Gateway (MVP)
**Трасса:** TZ-M01, TZ-M08 → TZ-T01, TZ-T08; ADR-FTH-001, ADR-FTH-002; источники: [HTTP](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2), [ABAC](https://csrc.nist.gov/pubs/sp/800/162/upd2/final). Контракт: `CMP01Request` / `CMP01Result`.

### DFD
```mermaid
flowchart TD
  A["UserClient"] -->|"UserRequest"| C["CMP-01 API Gateway"]
  C -->|"authorize action"| X["IAM"]
  X -->|"bounded result"| C
  C -->|"create once with digest and receipt"| D[("JobStore")]
  D -->|"job_id"| C
  C -->|"JobReceipt or DomainError"| A
```
### UML class (проектный интерфейс)
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class APIGatewayService {
  +admit(CMP01Request request) CMP01Result
 }
 class IAM {
  +applyAuthorized()
 }
 class JobStore {
  +readScoped()
  +persistReceipt()
 }
 APIGatewayService --> IAM : invokes
 APIGatewayService --> JobStore : scoped persistence
 APIGatewayService ..> CMP01Request
 APIGatewayService ..> CMP01Result
```

</details>
### UML sequence
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as UserClient
 participant C as CMP-01
 participant P as Policy and Audit
 participant X as IAM
 participant D as JobStore
 A->>C: admit request
 C->>P: verify authority and epoch
 alt denied or stale
  C-->>A: typed error, redacted trace
 else permitted
  C->>X: validate request limits and trusted identity
  X-->>C: authorize action
  C->>P: recheck dependencies and receipt
  alt gate fails
   C-->>A: BLOCKED or REVIEW_REQUIRED
  else gate passes
   C->>D: create once with digest and receipt
   D-->>C: durable result or receipt
   C-->>A: JobReceipt
  end
 end
```

</details>
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + delivery_key`; основная идентичность: `job_id`. Логические PK/FK/кардинальности: Job: (tenant,id); UNIQUE(tenant,delivery_key); receipt FK job.
- Алгоритм: validate request limits and trusted identity → authorize action → create once with digest and receipt.
- Расчёт: L=λW for mean concurrency; cap inflight and payload before admission. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: CONFLICT on reused key with different SHA; DENIED before read.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `JobReceipt`, привязанный к `job_id`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T01, TZ-T08; runtime NOT_RUN.

### Декомпозиция IDEF0/ICOM — A1.1 (CMP-01)
Статус: проектное уточнение 09.12.2026; не runtime. Граница родительского CMP-01: вход — UserRequest, выход — JobReceipt/DomainError; управление — TZ-M01/M08, policy, лимиты и версия контракта; механизм — Gateway, IAM, JobStore, Audit. Никаких прямых обращений клиентского браузера к хранилищам.

<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 U[Клиент] --> A[01.01 Приём запроса]
 A --> B[01.02 Доверенный контекст]
 B --> C[01.03 Проверка контракта]
 C --> D[01.04 Авторизация]
 D --> E[01.05 Идемпотентная запись]
 E --> F[01.06 Квитанция и ответ]
 P[Политика и лимиты] --> A & C & D & E
 I[IAM] --> B & D
 E --> S[(JobStore)]
 F --> U
 A & B & C & D & E -->|отказ| F
```

</details>

| ID | Вход | Управление | Механизм | Выход |
|---|---|---|---|---|
| 01.01 | HTTP запрос | лимиты тела, времени, типа | ingress | ограниченный запрос либо отказ |
| 01.02 | credential, запрос | доверенная конфигурация IAM | identity adapter | ServerContext либо отказ |
| 01.03 | контекст, action, resource_id, key | JSON Schema, JCS, лимиты | validator | CMP01Request с серверным digest |
| 01.04 | CMP01Request | scope, policy revision, epoch | CMP-02 | разрешение либо DENIED |
| 01.05 | разрешённый запрос | уникальность tenant/key, повторная проверка epoch | транзакционный JobStore | ранее созданная или новая квитанция либо CONFLICT |
| 01.06 | результат/ошибка | обязательная квитанция, минимизация данных | CMP-17, response adapter | CMP01Result |

### Схема данных и состояния допуска
<details>
<summary><strong>ERD — модель данных</strong> — раскрыть схему</summary>

```mermaid
erDiagram
 TENANT ||--o{ JOB : owns
 JOB ||--|| ADMISSION_RECEIPT : has
 TENANT {
 string tenant_id PK
 }
 JOB {
 string tenant_id PK
 string job_id PK
 string idempotency_key
 string request_sha256
 }
 ADMISSION_RECEIPT {
 string tenant_id PK
 string job_id PK
 string audit_ref
 }
```

</details>
Уникальность (tenant_id,idempotency_key); FK квитанции (tenant_id,job_id). Логическая модель, не миграция БД. Идентификатор ресурса проверяется в tenant scope; ключ не является секретом или полномочием.

<details>
<summary><strong>UML State — состояния</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Validated: valid context and schema
 Received --> Rejected: invalid
 Validated --> Authorized: allow
 Validated --> Rejected: deny
 Authorized --> Committed: atomic job and receipt
 Authorized --> Replayed: same digest and current permission
 Authorized --> Rejected: conflict or stale policy
 Committed --> Responded
 Replayed --> Responded
 Rejected --> [*]
 Responded --> [*]
```

</details>

### Описание алгоритма допуска
01.01 ограничивает размер до разбора; прекращает чтение при превышении лимита, не создаёт job. 01.02 получает principal и tenant только из проверенного серверного контекста. 01.03 отклоняет неизвестные поля и недопустимые значения; SHA-256 вычисляется сервером от канонического представления семантических полей запроса, не доверяется клиентскому хешу. Точный профиль канонизации и включения полей требует ADR до кода. 01.04 выполняет проверку действия INGEST/QUERY и ресурса через CMP-02 перед поиском прежней записи. 01.05 в транзакции сопоставляет ключ и digest; совпадение возвращает прежнюю квитанцию после проверки текущих полномочий; несовпадение — CONFLICT, без новой записи. При гонке используется уникальное ограничение и повторное чтение в новой транзакции. Отзыв полномочий блокирует выдачу; механизм согласования epoch и commit требует отдельного доказательства, простая повторная проверка не гарантирует атомарности. 01.06 не раскрывает внутренние исключения, содержимое документа, credentials или чужие идентификаторы.

Инварианты: максимум одна запись на tenant/key; нет успешного ответа без durable receipt; запрет доступа действует также при replay; ошибка не инициирует новую обработку; tenant из JSON не заменяет серверный context. При n байтах входа parsing/hash требуют O(n), сортировка k ключей JCS — O(k log k) сравнений на объект; индексированное обращение к БД зависит от выбранного индекса, для B-tree ориентир O(log N), без учёта блокировок и I/O. Лимиты и показатели не измерены.

### Тестовые оракулы по схеме (до кода)
| ID | Стимул | Ожидаемый результат | Статус |
|---|---|---|---|
| GW-01 | тело выше лимита | отказ до parsing и записи | NOT_RUN |
| GW-02 | недоверенный или подменённый context | отказ, ноль job | NOT_RUN |
| GW-03 | неизвестное поле/action | validation failure | NOT_RUN |
| GW-04 | deny scope или revoked epoch | отказ до чтения job | NOT_RUN |
| GW-05 | два параллельных одинаковых запроса | ровно один job, одинаковый ID | NOT_RUN |
| GW-06 | одинаковый ключ, разный digest | CONFLICT, одна запись | NOT_RUN |
| GW-07 | одинаковый ключ у разных tenants | отсутствие cross-tenant disclosure | NOT_RUN |
| GW-08 | отказ записи квитанции | нет успешного ответа | NOT_RUN |
| GW-09 | отзыв после allow перед commit | отсутствие неавторизованного результата | NOT_RUN |
| GW-10 | потерян ответ после commit, повтор | прежний job при действующих полномочиях | NOT_RUN |

Источники: Roy T. Fielding, Mark Nottingham, Julian Reschke, [RFC 9110 §9.2.2](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2) — различие идемпотентного эффекта и повторного HTTP ответа; прикладной ключ — собственное решение ALINA. Anders Rundgren, Bryce Jordan, Samuel Erdtman, [RFC 8785 §3](https://www.rfc-editor.org/rfc/rfc8785.html#section-3) — детерминированная канонизация JSON. [NIST SP 800-162](https://csrc.nist.gov/pubs/sp/800/162/upd2/final) — атрибуты авторизации. Применимость ГОСТ и точные пункты ещё не подтверждены; не заявляется соответствие.

### CMP-01.01 — Приём HTTP-запроса. Описание алгоритма ALINA-CMP01-ALG01
Редакция 0.1, 09.12.2026, проектная документация томов 07–08. Статус REVIEW_REQUIRED. Трасса TZ-M01/M08 → TZ-T01/T08 → GW-01. Владелец результата — CMP-01; обработка каждого запроса синхронна до передачи 01.02. Структура подраздела соответствует пяти разделам ГОСТ Р 59795-2021 п.10.1.2; формальное обозначение документа устанавливает ведомость по ГОСТ 34.201-2020. Код ALINA-CMP01-ALG01 — внутренний, не утверждённое ЕСПД-обозначение.

#### 1. Назначение и характеристики
Преобразовать недоверенное входящее HTTP-сообщение в ограниченный по ресурсам транспортный конверт. Обеспечить ранний отказ без разбора JSON, вызова LLM, IAM, записи jobs или чтения пользовательских данных. Вызов: каждое новое входящее обращение; завершение: корректно полученное сообщение, отказ либо отмена связи. Объект — локальный входной API; обработка самой команды выполняется в 01.02–06. Не подменяет TLS, HTTP parser и авторизацию.

#### 2. Используемая информация
| ID / переменная | Тип, единица | Источник → потребитель | Ограничение и жизненный цикл |
|---|---|---|---|
| I01 method, target | HTTP method, URI | браузер/API-клиент → router | недоверенные; allowlist маршрутов из конфигурации |
| I02 headers | последовательность пар bytes | HTTP adapter → framing/metadata validator | ограничение суммарных байтов и числа полей; не объединять конфликтующие framing headers самостоятельно |
| I03 body_stream | поток bytes | HTTP adapter → bounded reader | одноразовый; HTTP framing подтверждает адаптер |
| I04 declared_length | uint или absent, байт | validated framing → bounded reader | необязателен при разрешённом chunked; не источник фактического размера |
| I05 credential | opaque bytes или absent | header/session adapter → 01.02 | не журналировать; не декодировать в 01.01 |
| I06 start | monotonic instant | серверные часы → deadline guard | устанавливается один раз |
| I07 config | immutable limits snapshot | локальный config manager → все проверки | доверенная версия; валидируется при старте, не задаётся клиентом |

**Условно-постоянные параметры, не прошитые числа:** Bmax (макс. body bytes), Hmax (макс. header bytes), Hcount (число заголовков), Tmax (общий deadline, секунды), Cmax (макс. одновременно принятых запросов), ChunkMax (макс. размер чтения), route_allowlist, media_allowlist, config_revision. Все положительные целые кроме Tmax (положительная длительность), множеств и версии. Численные значения определяются утверждённым профилем маршрута и нагрузочным испытанием, не изобретены. Сжатые тела запрещаются до отдельного решения о безопасной декомпрессии; это кандидатное ограничение, не замена утверждённого ADR.

**Постоянные в алгоритме:** 0 — начальное число принятых байтов; HTTP-классы ошибок определяются RFC. **Переменные исполнения:** n:uint bytes=0, remaining:uint=Bmax-n, chunk:bytes, now:monotonic instant, deadline=start+Tmax, slot:opaque permit/none, buffer: bounded bytes, trace_id:server generated opaque identifier. Ни одна переменная не глобальна на запрос; счётчик permits общий для процесса и атомарный. Конфигурация фиксирована на время запроса.

#### 3. Результаты решения
| ID | Формат | Адресат | Условие выдачи |
|---|---|---|---|
| O01 | TransportEnvelope(method,target,validated metadata,body,credential,trace_id,config_revision) | 01.02 | framing завершён, лимиты соблюдены; это проектный внутренний DTO, не изменение CMP01Request |
| O02 | TransportReject(http_status,trace_id) | 01.06 → клиент | неверный маршрут/формат/размер/время/перегрузка; без raw header/body |
| O03 | AdmissionMetric(outcome,elapsed,bytes) | CMP-17 | минимизированные агрегаты без credentials/body; не квитанция job |
| O04 | release permit | локальный admission limiter | при ошибке/отмене; при success владение permit передаётся pipeline и освобождается в 01.06 |

#### 4. Математическое описание
Для последовательности транспортных фрагментов c_i, n_j=sum_{i=1..j}|c_i|. Допуск требует n_j ≤ Bmax для каждого j, t_j < deadline, а также подтверждённое завершение framing. Проверка длины при наличии L: n_final=L. Инвариант 0≤n≤Bmax и buffer length=n; переполнение исключается сравнением |chunk| > Bmax-n перед сложением. Deadline абсолютный, а не сбрасываемый inactivity timeout. Память одного запроса O(Bmax+Hmax+ChunkMax), суммарно O(Cmax*(Bmax+Hmax+ChunkMax)) при ограничении адаптера и соблюдении владения permit. Время O(H+n) обработки данных без ожидания сети; ожидание ограничено Tmax, если чтение отменяемо. Реальные накладные расходы сервера измеряются отдельно. Для загрузок больше Bmax самостоятельный streaming upload протокол требует отдельного контрактного решения.

#### 5. Алгоритм решения
Схема программы: терминатор (ГОСТ 19.701-90 п.3.4.2), данные (3.1.1.1), процесс (3.2.1.1), решение (3.2.2.4), управляющие линии (3.3). Mermaid — представление этих типов символов для GitHub; проверка графического соответствия ЕСПД отдельна.

<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> I[/Метаданные и поток HTTP/]
 I --> V{Маршрут, framing, заголовки допустимы?}
 V -->|Нет| R[Выбрать код отказа]
 V -->|Да| P{Permit получен?}
 P -->|Нет| R
 P -->|Да| N[n=0, deadline=start+Tmax]
 N --> D{Deadline истёк?}
 D -->|Да| R
 D -->|Нет| C[Прочитать ограниченный фрагмент]
 C --> K{Ошибка чтения или framing?}
 K -->|Да| R
 K -->|Нет| B{Размер больше Bmax-n?}
 B -->|Да| R
 B -->|Нет| A[Добавить фрагмент, увеличить n]
 A --> E{Сообщение завершено?}
 E -->|Нет| D
 E -->|Да| Q{Deadline и длина допустимы?}
 Q -->|Нет| R
 Q -->|Да| O[/Конверт для 01.02, передать permit/]
 R --> F[Очистить буфер, освободить permit если получен]
 F --> X[/Отказ для 01.06/]
 O --> T([Конец])
 X --> T
```

</details>

Псевдокод (не реализация):
```text
validate_headers_route_and_framing()
reject declared_length > Bmax if present
permit = try_acquire() or reject_overload
buffer = bounded_buffer(Bmax)
try:
    while not framing_complete:
        require monotonic_now() < deadline
        chunk = read_at_most(ChunkMax, timeout=deadline-now)
        require valid_progress_or_end(chunk)
        require length(chunk) <= Bmax - n
        buffer.append(chunk); n += length(chunk)
    require monotonic_now() < deadline
    require declared_length absent or n == declared_length
    return transfer_envelope_and_permit_to_01_02()
finally:
    if ownership_not_transferred: clear_buffer_and_release()
```
Обработка ошибок/отмена выполняется даже при сбое адаптера; не возвращать успешный envelope после incomplete framing. Для HTTP/1.1 конфликт Transfer-Encoding/Content-Length отклоняется с закрытием соединения; протокольные ошибки делегируются проверенному HTTP server. Для 400/408/413/415 — RFC 9110 §15.5; перегрузка — 503, §15.6.4; неизвестный маршрут 404; неразрешённый метод 405 с Allow. Если соединение уже потеряно, ответ невозможен, фиксируется только локальный итог. 01.01 не возвращает JobReceipt.

**Выбор:** потоковый ограниченный счётчик вместо чтения всего тела до проверки: ограничивает память и прекращает обработку сразу при превышении; вместо проверки одного Content-Length учитывает chunked и неполный запрос; вместо тайм-аута каждого фрагмента абсолютный deadline исключает бесконечную передачу малыми порциями. Альтернатива: spool на диск с квотами для крупных файлов, требует отдельного жизненного цикла, шифрования и очистки; не выбран для ограниченного конверта.

**Контрольные примеры (до разработки):** T01 n=Bmax, valid EOS → O01; T02 n=Bmax+1 без declared length → 413; T03 declared_length > Bmax → ранний 413; T04 incomplete body → отказ/close; T05 timeout до EOS → 408/close; T06 unsupported media → 415; T07 permit exhausted → 503; T08 отмена → permit freed; T09 invalid HTTP framing → 400/close; T10 success → permit ownership передан 01.02, освобождён 01.06. Все NOT_RUN; в каждом отказе отсутствует job write и downstream dispatch.

**Источники и применимость:** [ГОСТ Р 59795-2021, 10.1.2–10.1.7](https://e-ecolog.ru/docs/jUroNRie3iFWkQwD8TL3f/full) — структура описания алгоритма; [ГОСТ 19.701-90, разделы 3–4](https://www.swrit.ru/doc/espd/19.701-90.pdf) — обозначения схем; [ГОСТ 34.201-2020](https://protect.gost.ru/gost/details/765f2a29-e368-4e1e-9eed-aeb1dc36a924) — комплектность документации; Roy T. Fielding, Mark Nottingham, Julian Reschke, [RFC 9110 §15](https://www.rfc-editor.org/rfc/rfc9110.html#section-15), [RFC 9112 §6.3](https://www.rfc-editor.org/rfc/rfc9112.html#section-6.3) — HTTP семантика и framing. Проектные лимиты и алгоритм bounded reader — инженерное решение ALINA; не нормативные значения. Формальная приёмка схемы/параметров, ADR согласования и испытания не выполнены.

### CMP-01.01 — уточнение моделей и интерфейса
Связь с ALINA-CMP01-ALG01: эталонное ядро admission.py и 10 локальных тестов, commit bccc99de56f6af67c81687b1dca64dcc62c6a01c. Не production.
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 C[HTTP client] -->|message| A[Transport adapter]
 A -->|metadata and bounded read| B[Admission]
 B -->|envelope and lease| I[01.02]
 B -->|transport reject| R[01.06]
```

</details>
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class Admission {
 +admit(Metadata, Read) Envelope
 }
 class Limits
 class Metadata
 class Envelope {
 +release()
 }
 Admission --> Limits
 Admission ..> Metadata
 Admission ..> Envelope
```

</details>
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Transport adapter
 participant B as Admission
 participant I as 01.02
 A->>B: metadata and reader
 loop until complete within deadline
 B->>A: bounded read
 A-->>B: bytes and EOS
 end
 alt accepted
 B-->>I: envelope and permit
 else reject
 B-->>A: safe error and release
 end
```

</details>
<details>
<summary><strong>UML State — состояния</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> MetadataChecked
 MetadataChecked --> Reading: permit acquired
 MetadataChecked --> Rejected: invalid or overload
 Reading --> Reading: valid fragment
 Reading --> Transferred: complete and valid
 Reading --> Rejected: limit or timeout
 Reading --> Cancelled: cancellation
 Rejected --> [*]
 Cancelled --> [*]
 Transferred --> [*]
```

</details>
ERD неприменима: нет персистентных записей; in-memory DTO Metadata/Limits/Envelope, lease привязана к одному принятому запросу. Формальное графическое ревью OPEN.

### CMP-01 — межблочный контракт и сквозная проверка
| Граница | Тип данных | Правило передачи |
|---|---|---|
| UI → 01.01 | HTTP request | Public body не содержит доверенный ServerContext |
| 01.01 → 01.02 | TransportEnvelope + lease | После полного ограниченного чтения |
| 01.02 → 01.03 | ServerContext + envelope | Credential не переносится в domain DTO |
| 01.03 → 01.04 | CMP01Request | Существующий JSON Schema; digest вычислен сервером |
| 01.04 → 01.05 | AuthorizedAdmission | Внутренний кандидатный DTO; scope и epoch |
| 01.05 → 01.06 | JobReceipt | Только после durable commit |
| 01.01–05 → 01.06 | TransportReject / DomainError | Независимые транспортные и доменные ошибки |
| 01.06 → UI / CMP-17 | safe response / audit metric | lease release при любом исходе |

Кандидатный внешний API для обсуждения: POST /v1/jobs (action, resource_id, idempotency_key), GET /v1/jobs/{job_id} только при отдельном scoped read. Действующий OpenAPI не содержит этих маршрутов; не изменён в данной редакции. Внешний response не обязан раскрывать tenant_id или digest; internal JobReceipt не копируется автоматически. Кандидатный mapper: INVALID→400; DENIED→403 (401 только для отсутствующей/невалидной аутентификации, с корректным challenge); CONFLICT→409; BLOCKED→503; TIMEOUT→504 только при upstream timeout, ingress timeout→408; REVIEW_REQUIRED — отдельный бизнес-результат, не автоматически 2xx/4xx. Успешный новый job→202, replay→200/202 после согласования. Неизвестная ошибка→500 без деталей. 405 требует Allow. Корректность HTTP отображения проверить по RFC 9110, UI contract тесты обязательны.

**UI ALINA Workspace:** форма действия и ресурса; ключ повтора сохраняется на одну логическую операцию, после timeout повтор с тем же ключом, изменение содержания — новый ключ; состояния idle/submitting/accepted/conflict/denied/unavailable. Экран задания показывает только разрешённые статусы и trace, не secrets. FATHER Engineering Studio показывает read-only доказательства по CMP, версиям и тестам; доступ к инженерным материалам отдельная policy. Клавиатурная навигация, labels, live status, контраст и адаптивность подлежат E2E/доступности. Нет утверждения о существующей реализации сайта.

**Открытые архитектурные решения:** профиль opaque/JWT и IAM; точный public DTO и digest semantics, включая immutable source/version; согласование policy epoch и транзакционной границы; durable audit/outbox; endpoint/status mapping, лимиты, retention, release check и правовая применимость ГОСТ. Не переходить к production code, пока не согласованы. Никаких изменений действующих ADR/JSON Schema/OpenAPI без отдельного решения.

**Матрица 25 позиций (проектное покрытие, не acceptance):**
| Позиции | 01.01 | 01.02 | 01.03 | 01.04 | 01.05 | 01.06 |
|---|---|---|---|---|---|---|
| 1–4 назначение/ТЗ | P | P | P | P | P | P |
| 5–12 схемы/модели | P | P | P/N-A ERD | P | P | P |
| 13–22 алгоритм, данные, параметры и сложность | P | P | P | P | P | P |
| 23 источники | P | P | P | P | P | P |
| 24 интерфейс и ИБ | P | P | P | P | P | P |
| 25 тестовые сценарии | P | P | P | P | P | P |
P = проектный материал присутствует, полная графическая проверка и независимое принятие OPEN. N/A обосновано отсутствием собственных persistent entities; требует принятия. 01.01 reference unit 10 PASS, остальные runtime NOT_RUN. Не заявляется 150/150 accepted или квалификация. Общая матрица 550 не пересчитана, поскольку её знаменатель — верхнеуровневые позиции, а эта детализация — иной уровень.

### CMP-01 — детальные спецификации 01.02–01.06 (09.12.2026)
Проектная редакция REVIEW_REQUIRED. Все схемы — проектные; UML не извлечён из кода. ГОСТ Р 59795-2021 §10.1.2 задаёт структуру описания алгоритмов; ГОСТ 19.701-90 §§3–4 — условные обозначения. Mermaid — представление для GitHub, графическая формальная приёмка OPEN. Трасса всех блоков TZ-M01/M08 → TZ-T01/T08; код и критерии — FATHER Software Engineering Standard v1.0 §§4–7,9–13.

#### CMP-01.02 — Идентификация и доверенный контекст (ALINA-CMP01-ALG02)

**1. Назначение и характеристики.** Установить личность и разрешённый tenant до обработки команды. Не решает вопрос доступа к конкретному ресурсу. Вызов один раз на попытку допуска; повтор запроса — новая попытка с новым trace. Владелец — CMP-01. Ошибка направляется в 01.06, дальнейшие шаги не исполняются.

**IDEF0 / ICOM:**
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 I["I: вход"] --> A["01.02 Идентификация и доверенный контекст"]
 C["C: правила и ограничения"] --> A
 M["M: механизмы"] --> A
 A --> O["O: выход или отказ"]
```

</details>

| I | C | O | M |
|---|---|---|---|
| TransportEnvelope от 01.01; credential только через доверенный транспортный адаптер; trace_id; запрошенная цель и tenant рассматриваются как недоверенные подсказки. | Доверенный issuer, audience, допустимые алгоритмы, ключи, clock skew, срок сессии, каталог membership, актуальные policy_revision/epoch. | ServerContext в 01.03; отказ в 01.06; минимизированное событие в CMP-17. | IdentityAdapter, CMP-02 / IAM, локальные часы, каталог субъектов. |

**2. Используемая информация.**
| Переменная | Тип | Источник/назначение |
|---|---|---|
| credential | opaque secret | из адаптера; не логировать |
| claims | verified mapping | только результат проверки credential |
| principal_id, tenant_id | nonempty string | каталог IAM, tenant membership |
| purpose | nonempty string | разрешённая сервером цель |
| policy_revision, revocation_epoch | string, uint | актуальный IAM snapshot |
| trace_id | string | серверный идентификатор запроса |
| now, expires_at | instant | проверка срока |

Условно-постоянные параметры: Доверенный issuer, audience, допустимые алгоритмы, ключи, clock skew, срок сессии, каталог membership, актуальные policy_revision/epoch. Значения загружаются из доверенной версионированной конфигурации, не из клиентского JSON. Константы: фиксированные enum/идентификаторы контрактов; начальное состояние отказ при неопределённости. Переменные: перечисленные выше локальны на попытку; общие хранилища принадлежат указанным компонентам. Лимиты длины, таймауты и retention — OPEN, не произвольные production defaults.

**3. Результаты решения.** ServerContext в 01.03; отказ в 01.06; минимизированное событие в CMP-17.

DFD (логические потоки, не сетевые порты):
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 U["Предыдущий блок"] -->|TransportEnvelope| A["IdentityGate"]
 A -->|bounded call| D["IAMAdapter"]
 D -->|typed outcome| A
 A -->|ServerContext| N["Следующий блок"]
 A -->|redacted error| E["01.06 или клиент"]
```

</details>

UML Class (проектные интерфейсы):
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class IdentityGate {
 +execute(TransportEnvelope input) Result
 }
 class IAMAdapter {
 +invoke() TypedResult
 }
 class TransportEnvelope
 class ServerContext
 IdentityGate --> IAMAdapter
 IdentityGate ..> TransportEnvelope
 IdentityGate ..> ServerContext
```

</details>

UML Sequence:
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant P as Previous
 participant S as IdentityGate
 participant D as IAMAdapter
 participant N as Next
 P->>S: TransportEnvelope
 S->>D: bounded call
 D-->>S: typed result
 alt all gates satisfied
 S-->>N: ServerContext
 else rejected
 S-->>P: redacted error
 end
```

</details>

UML State:
<details>
<summary><strong>UML State — состояния</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Verified: credential valid
 Verified --> Bound: membership valid
 Bound --> Ready: snapshot current
 Received --> Rejected: invalid
 Verified --> Rejected: no membership
 Bound --> Rejected: stale or unavailable
 Ready --> [*]

```

</details>

Информационная модель / ERD: Персистентные сущности принадлежат CMP-02: Principal, Tenant, Membership (составной PK tenant/principal), PolicySnapshot. 01.02 не хранит credential; временный ServerContext не является SQL entity.

**4. Математическое описание.** Valid = verified ∧ active ∧ member(principal,tenant) ∧ purpose_allowed ∧ fresh. При отсутствии хотя бы одного факта результат DENIED/BLOCKED, не anonymous fallback.
Сложность и ресурсы: O(s) для разбора credential длиной s плюс стоимость криптографии и запросов IAM; сетевой deadline обязателен, измерения отсутствуют.

**5. Алгоритм решения.**
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A[Проверить credential]
 A --> B{Подтверждён?}
 B -->|Нет| X[DENIED]
 B -->|Да| C[Получить membership]
 C --> D{Допустимо?}
 D -->|Нет| X
 D -->|Да| E[Получить policy snapshot]
 E --> F{Доступен и актуален?}
 F -->|Нет| Y[BLOCKED]
 F -->|Да| O[/ServerContext/]
 O & X & Y --> T([Конец])
```

</details>

Псевдокод: verify credential через утверждённый адаптер; если недействителен — DENIED; resolve principal и membership; если unknown/expired — DENIED; получить policy snapshot; при недоступности — BLOCKED; вернуть immutable ServerContext.

Обоснование и альтернативы: Opaque server-side session и JWT — альтернативы; выбор механизма остаётся ADR. При JWT обязательны проверка подписи, алгоритма, issuer и audience; самостоятельная реализация криптографии запрещена. Локальный IAM вместо внешнего API сохраняет air-gap.

Источник: Yaron Sheffer, Dick Hardt, Michael B. Jones, [RFC 8725 §§3.1, 3.8, 3.9](https://www.rfc-editor.org/rfc/rfc8725.html#section-3) — JWT только при выбранном профиле. Нормативная применимость ГОСТ фиксируется отдельно; ссылка не является аттестацией.

Тестовые оракулы до кода (все NOT_RUN, независимое ревью OPEN):
| ID | Стимул и ожидаемый результат |
|---|---|
| GW-02-T01 | Отсутствие credential → DENIED |
| GW-02-T02 | Просроченный credential → DENIED |
| GW-02-T03 | Недоверенный issuer/audience → DENIED (JWT profile) |
| GW-02-T04 | Подмена tenant → DENIED |
| GW-02-T05 | IAM недоступен → BLOCKED |
| GW-02-T06 | Действительный credential и membership → ServerContext только из IAM |

#### CMP-01.03 — Валидация и канонизация команды (ALINA-CMP01-ALG03)

**1. Назначение и характеристики.** Преобразовать ограниченный запрос и ServerContext в CMP01Request, исключить неизвестные поля, неоднозначную сериализацию и подмену контекста. Вызов один раз на попытку допуска; повтор запроса — новая попытка с новым trace. Владелец — CMP-01. Ошибка направляется в 01.06, дальнейшие шаги не исполняются.

**IDEF0 / ICOM:**
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 I["I: вход"] --> A["01.03 Валидация и канонизация команды"]
 C["C: правила и ограничения"] --> A
 M["M: механизмы"] --> A
 A --> O["O: выход или отказ"]
```

</details>

| I | C | O | M |
|---|---|---|---|
| TransportEnvelope 01.01 и ServerContext 01.02; public command DTO (проектный, action/resource_id/idempotency_key). | JSON Schema draft, action enum INGEST/QUERY, размер/глубина JSON, длины идентификаторов, профиль JCS и SHA-256; численные лимиты требуют согласования. | CMP01Request в 01.04; INVALID в 01.06; raw bytes не передаются в аудит. | Строгий JSON parser, schema validator, JCS library, SHA-256. |

**2. Используемая информация.**
| Переменная | Тип | Источник/назначение |
|---|---|---|
| raw | bounded bytes | из 01.01 |
| ctx | ServerContext | из 01.02 |
| obj | JSON object | строгий декодер, duplicate keys запрещены |
| action | enum | INGEST или QUERY |
| resource_id, idempotency_key | string | непустые, ограниченные |
| canon | bytes | каноническое семантическое представление |
| request_sha256 | 64 lowercase hex | серверный SHA-256 |

Условно-постоянные параметры: JSON Schema draft, action enum INGEST/QUERY, размер/глубина JSON, длины идентификаторов, профиль JCS и SHA-256; численные лимиты требуют согласования. Значения загружаются из доверенной версионированной конфигурации, не из клиентского JSON. Константы: фиксированные enum/идентификаторы контрактов; начальное состояние отказ при неопределённости. Переменные: перечисленные выше локальны на попытку; общие хранилища принадлежат указанным компонентам. Лимиты длины, таймауты и retention — OPEN, не произвольные production defaults.

**3. Результаты решения.** CMP01Request в 01.04; INVALID в 01.06; raw bytes не передаются в аудит.

DFD (логические потоки, не сетевые порты):
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 U["Предыдущий блок"] -->|EnvelopeAndContext| A["CommandValidator"]
 A -->|bounded call| D["Canonicalizer"]
 D -->|typed outcome| A
 A -->|CMP01Request| N["Следующий блок"]
 A -->|redacted error| E["01.06 или клиент"]
```

</details>

UML Class (проектные интерфейсы):
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class CommandValidator {
 +execute(EnvelopeAndContext input) Result
 }
 class Canonicalizer {
 +invoke() TypedResult
 }
 class EnvelopeAndContext
 class CMP01Request
 CommandValidator --> Canonicalizer
 CommandValidator ..> EnvelopeAndContext
 CommandValidator ..> CMP01Request
```

</details>

UML Sequence:
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant P as Previous
 participant S as CommandValidator
 participant D as Canonicalizer
 participant N as Next
 P->>S: EnvelopeAndContext
 S->>D: bounded call
 D-->>S: typed result
 alt all gates satisfied
 S-->>N: CMP01Request
 else rejected
 S-->>P: redacted error
 end
```

</details>

UML State:
<details>
<summary><strong>UML State — состояния</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Parsed: strict JSON
 Parsed --> Validated: schema valid
 Validated --> Ready: digest computed
 Received --> Rejected: invalid JSON
 Parsed --> Rejected: invalid schema
 Validated --> Rejected: canonicalization error
 Ready --> [*]

```

</details>

Информационная модель / ERD: ERD новых таблиц неприменима: преобразование in-memory. Связи DTO: один envelope и один ServerContext → максимум один CMP01Request. Persist только в 01.05.

**4. Математическое описание.** d = SHA256(JCS(S)); S включает версию профиля, action, resource_id и immutable версию целевого содержимого, если предусмотрена контрактом. Точный состав S и привязка resource_id к версии требуют ADR; до этого реализация digest не квалифицируется.
Сложность и ресурсы: O(n) разбор/хеширование плюс сортировка ключей O(k log k) сравнений на объект; память O(n), ограниченная ingress.

**5. Алгоритм решения.**
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A[/Raw bytes и ctx/]
 A --> B[Строгий JSON parse]
 B --> C{Однозначен?}
 C -->|Нет| X[INVALID]
 C -->|Да| D[Проверить DTO и лимиты]
 D --> E{Допустим?}
 E -->|Нет| X
 E -->|Да| F[Канонизация и SHA-256]
 F --> G{Успешно?}
 G -->|Нет| X
 G -->|Да| O[/CMP01Request/]
 O & X --> T([Конец])
```

</details>

Псевдокод: parse strict; reject duplicate keys/NaN/unknown fields; validate public schema; bind trusted ctx; canonicalize semantic command using approved profile; compute digest; validate internal CMP01Request; return.

Обоснование и альтернативы: Сравнение raw bytes создаёт ложные конфликты при перестановке ключей; сортировка строк вручную не гарантирует JCS. Выбрана библиотека RFC 8785 после тестовых векторов. Контекст и digest нельзя принимать от клиента.

Источник: Anders Rundgren, Bryce Jordan, Samuel Erdtman, [RFC 8785 §3](https://www.rfc-editor.org/rfc/rfc8785.html#section-3) — канонизация. Нормативная применимость ГОСТ фиксируется отдельно; ссылка не является аттестацией.

Тестовые оракулы до кода (все NOT_RUN, независимое ревью OPEN):
| ID | Стимул и ожидаемый результат |
|---|---|
| GW-03-T01 | Невалидный UTF-8 → INVALID |
| GW-03-T02 | Повторяющийся JSON key → INVALID |
| GW-03-T03 | Клиент прислал ctx или request_sha256 → INVALID |
| GW-03-T04 | Неизвестный action → INVALID |
| GW-03-T05 | Пустой key → INVALID |
| GW-03-T06 | Порядок ключей различается, семантика та же → одинаковый digest после утверждения профиля |

#### CMP-01.04 — Авторизация действия и ресурса (ALINA-CMP01-ALG04)

**1. Назначение и характеристики.** Проверить право субъекта на действие в tenant scope перед обращением к JobStore; не реализовывать собственный PDP. Вызов один раз на попытку допуска; повтор запроса — новая попытка с новым trace. Владелец — CMP-01. Ошибка направляется в 01.06, дальнейшие шаги не исполняются.

**IDEF0 / ICOM:**
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 I["I: вход"] --> A["01.04 Авторизация действия и ресурса"]
 C["C: правила и ограничения"] --> A
 M["M: механизмы"] --> A
 A --> O["O: выход или отказ"]
```

</details>

| I | C | O | M |
|---|---|---|---|
| CMP01Request из 01.03; доверенное время и актуальный policy snapshot. | CMP-02 policy, deny by default, tenant ACL, purpose, epoch, deadline; право на replay не подразумевается разрешением на создание. | AuthorizedAdmission (внутренний DTO, request + decision binding) в 01.05; DENIED/BLOCKED в 01.06. | PEP API Gateway, PDP CMP-02, policy repository. |

**2. Используемая информация.**
| Переменная | Тип | Источник/назначение |
|---|---|---|
| req | CMP01Request | из 01.03 |
| decision | PolicyDecision | ответ CMP-02 |
| current_epoch | uint | актуальный policy store |
| scope | subject/resource/action/purpose | из доверенного контекста и запроса |
| decision_ref | opaque ID | привязка допуска к запросу |
| deadline | instant | ограничение вызова PDP |

Условно-постоянные параметры: CMP-02 policy, deny by default, tenant ACL, purpose, epoch, deadline; право на replay не подразумевается разрешением на создание. Значения загружаются из доверенной версионированной конфигурации, не из клиентского JSON. Константы: фиксированные enum/идентификаторы контрактов; начальное состояние отказ при неопределённости. Переменные: перечисленные выше локальны на попытку; общие хранилища принадлежат указанным компонентам. Лимиты длины, таймауты и retention — OPEN, не произвольные production defaults.

**3. Результаты решения.** AuthorizedAdmission (внутренний DTO, request + decision binding) в 01.05; DENIED/BLOCKED в 01.06.

DFD (логические потоки, не сетевые порты):
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 U["Предыдущий блок"] -->|CMP01Request| A["AuthorizationGate"]
 A -->|bounded call| D["PolicyPort"]
 D -->|typed outcome| A
 A -->|AuthorizedAdmission| N["Следующий блок"]
 A -->|redacted error| E["01.06 или клиент"]
```

</details>

UML Class (проектные интерфейсы):
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class AuthorizationGate {
 +execute(CMP01Request input) Result
 }
 class PolicyPort {
 +invoke() TypedResult
 }
 class CMP01Request
 class AuthorizedAdmission
 AuthorizationGate --> PolicyPort
 AuthorizationGate ..> CMP01Request
 AuthorizationGate ..> AuthorizedAdmission
```

</details>

UML Sequence:
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant P as Previous
 participant S as AuthorizationGate
 participant D as PolicyPort
 participant N as Next
 P->>S: CMP01Request
 S->>D: bounded call
 D-->>S: typed result
 alt all gates satisfied
 S-->>N: AuthorizedAdmission
 else rejected
 S-->>P: redacted error
 end
```

</details>

UML State:
<details>
<summary><strong>UML State — состояния</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Evaluated: PDP responds
 Evaluated --> Bound: explicit allow
 Bound --> Ready: current epoch
 Received --> Rejected: PDP failure
 Evaluated --> Rejected: deny
 Bound --> Rejected: stale
 Ready --> [*]

```

</details>

Информационная модель / ERD: PolicyDecision и PolicySnapshot принадлежат CMP-02; FK/версионность определяются его ERD. Gateway передаёт временную привязку к scope, не создаёт копию ACL.

**4. Математическое описание.** Allow = explicit_allow ∧ scope_equal ∧ revision_equal ∧ epoch_equal ∧ not_expired. Unknown, error или inconsistent => fail closed.
Сложность и ресурсы: O(1) сверка фиксированного набора атрибутов плюс сложность PDP; число правил и I/O измеряются отдельно.

**5. Алгоритм решения.**
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A[Вызвать CMP-02]
 A --> B{Ответ достоверен?}
 B -->|Нет| X[BLOCKED]
 B -->|Да| C{ALLOW и scope совпадают?}
 C -->|Нет| Y[DENIED]
 C -->|Да| D{Epoch актуален?}
 D -->|Нет| X
 D -->|Да| O[/AuthorizedAdmission/]
 O & X & Y --> T([Конец])
```

</details>

Псевдокод: evaluate(ctx,resource,action); при ошибке BLOCKED; при deny DENIED; bind decision to request digest/scope; verify revision/epoch; return only bounded authorization. 01.05 повторно проверяет полномочия в согласованной транзакционной границе.

Обоснование и альтернативы: Централизованный PDP вместо дублированных проверок в gateway: единообразие policy и ревокации. Кэш разрешений не вводится до ADR, допускающий устаревший кэш небезопасен.

Источник: Vincent C. Hu et al., [NIST SP 800-162, Abstract](https://csrc.nist.gov/pubs/sp/800/162/upd2/final) — ABAC; epoch — собственная модель ALINA. Нормативная применимость ГОСТ фиксируется отдельно; ссылка не является аттестацией.

Тестовые оракулы до кода (все NOT_RUN, независимое ревью OPEN):
| ID | Стимул и ожидаемый результат |
|---|---|
| GW-04-T01 | Explicit deny → DENIED |
| GW-04-T02 | Unknown → BLOCKED |
| GW-04-T03 | Истёкший epoch → BLOCKED |
| GW-04-T04 | Другой resource/tenant → DENIED |
| GW-04-T05 | Сбой PDP → BLOCKED |
| GW-04-T06 | Allow с актуальным scope → admission; JobStore ещё не вызван |

#### CMP-01.05 — Транзакционная запись и идемпотентность (ALINA-CMP01-ALG05)

**1. Назначение и характеристики.** Создать максимум одно задание на tenant/key; обеспечить обязательную durable receipt, безопасный повтор и отсутствие побочного эффекта при конфликте. Вызов один раз на попытку допуска; повтор запроса — новая попытка с новым trace. Владелец — CMP-01. Ошибка направляется в 01.06, дальнейшие шаги не исполняются.

**IDEF0 / ICOM:**
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 I["I: вход"] --> A["01.05 Транзакционная запись и идемпотентность"]
 C["C: правила и ограничения"] --> A
 M["M: механизмы"] --> A
 A --> O["O: выход или отказ"]
```

</details>

| I | C | O | M |
|---|---|---|---|
| AuthorizedAdmission 01.04; актуальная политика; JobStore и обязательный audit mechanism CMP-17. | UNIQUE(tenant_id,idempotency_key), tenant-scoped FK, atomic job+receipt, повторное разрешение, ограничение retries; решение о согласовании epoch/commit не принято. | JobReceipt в 01.06, либо CONFLICT/DENIED/BLOCKED; durable job доступен downstream только после commit. | TransactionManager, JobStore, CMP-02, CMP-17; SQL store кандидат. |

**2. Используемая информация.**
| Переменная | Тип | Источник/назначение |
|---|---|---|
| key | (tenant_id,idempotency_key) | составной ключ |
| digest | SHA-256 | из request |
| existing | Job/none | только scoped lookup после allow |
| job_id, audit_id | opaque ID | серверная генерация |
| epoch | uint | проверяемая ревизия |
| attempt | uint | счётчик ограниченных retry |
| committed | bool | результат DB transaction |

Условно-постоянные параметры: UNIQUE(tenant_id,idempotency_key), tenant-scoped FK, atomic job+receipt, повторное разрешение, ограничение retries; решение о согласовании epoch/commit не принято. Значения загружаются из доверенной версионированной конфигурации, не из клиентского JSON. Константы: фиксированные enum/идентификаторы контрактов; начальное состояние отказ при неопределённости. Переменные: перечисленные выше локальны на попытку; общие хранилища принадлежат указанным компонентам. Лимиты длины, таймауты и retention — OPEN, не произвольные production defaults.

**3. Результаты решения.** JobReceipt в 01.06, либо CONFLICT/DENIED/BLOCKED; durable job доступен downstream только после commit.

DFD (логические потоки, не сетевые порты):
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 U["Предыдущий блок"] -->|AuthorizedAdmission| A["AdmissionTransaction"]
 A -->|bounded call| D["JobStore"]
 D -->|typed outcome| A
 A -->|JobReceipt| N["Следующий блок"]
 A -->|redacted error| E["01.06 или клиент"]
```

</details>

UML Class (проектные интерфейсы):
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class AdmissionTransaction {
 +execute(AuthorizedAdmission input) Result
 }
 class JobStore {
 +invoke() TypedResult
 }
 class AuthorizedAdmission
 class JobReceipt
 AdmissionTransaction --> JobStore
 AdmissionTransaction ..> AuthorizedAdmission
 AdmissionTransaction ..> JobReceipt
```

</details>

UML Sequence:
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant P as Previous
 participant S as AdmissionTransaction
 participant D as JobStore
 participant N as Next
 P->>S: AuthorizedAdmission
 S->>D: bounded call
 D-->>S: typed result
 alt all gates satisfied
 S-->>N: JobReceipt
 else rejected
 S-->>P: redacted error
 end
```

</details>

UML State:
<details>
<summary><strong>UML State — состояния</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Guarded: current policy
 Guarded --> Existing: key found
 Guarded --> New: absent
 Existing --> Ready: same digest and authorized
 Existing --> Rejected: conflict or deny
 New --> Ready: commit confirmed
 New --> Retry: uniqueness race
 Retry --> Guarded: budget remaining
 Retry --> Rejected: exhausted
 New --> Uncertain: commit result lost
 Guarded --> Rejected: policy stale
 Ready --> [*]

```

</details>

Информационная модель / ERD: ERD — родительская CMP-01: JOB (tenant_id,job_id PK; UNIQUE tenant_id,idempotency_key; digest), ADMISSION_RECEIPT (tenant_id,job_id PK/FK, audit_id). Отдельный outbox не утверждён. Retention ключей согласовать, удаление ключа разрешает повторное создание.

**4. Математическое описание.** ∀tenant,key: count(Job)≤1; success ⇒ committed(job∧receipt)∧authorized_at_linearization. Same key and digest ⇒ same job ID, но только при текущих правах. Разный digest ⇒ CONFLICT без insert.
Сложность и ресурсы: Индекс B-tree lookup ориентировочно O(log N); I/O, contention, retry и sync durability определяют фактическую задержку; ограниченная очередь обязательна.

**5. Алгоритм решения.**
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A[Транзакция и policy guard]
 A --> B{Guard действителен?}
 B -->|Нет| X[BLOCKED]
 B -->|Да| C{Ключ существует?}
 C -->|Да| D{Digest совпадает?}
 D -->|Нет| Y[CONFLICT]
 D -->|Да| E{Доступ к job разрешён?}
 E -->|Нет| Z[DENIED]
 E -->|Да| R[Прочитать committed receipt]
 C -->|Нет| F[Insert job и receipt]
 F --> G{Commit подтверждён?}
 G -->|Да| R
 G -->|Нет| H{Гонка и есть retry budget?}
 H -->|Да| A
 H -->|Нет| X
 R --> O[/JobReceipt/]
 O & X & Y & Z --> T([Конец])
```

</details>

Псевдокод: authorize/read within agreed guard; lookup key; if exists: require same digest and current rights to same job, return receipt; else insert job and receipt in one transaction; on uniqueness race rollback and retry scoped lookup, with bounded attempts. On uncertain commit do not claim failure implies no write; retry same key after fresh auth. Outbox candidate for downstream delivery, no exactly-once promise.

Обоснование и альтернативы: DB uniqueness + transaction вместо check-then-insert in memory: конкурентные запросы и restart не ломают уникальность. PostgreSQL serializable либо explicit locking — варианты; атомарность внешнего audit и policy epoch должна быть решена ADR, иначе BLOCKED.

Источник: [PostgreSQL Documentation §13.2](https://www.postgresql.org/docs/current/transaction-iso.html) — isolation/retry; Roy T. Fielding et al., [RFC 9110 §9.2.2](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2) — идемпотентность эффекта. Нормативная применимость ГОСТ фиксируется отдельно; ссылка не является аттестацией.

Тестовые оракулы до кода (все NOT_RUN, независимое ревью OPEN):
| ID | Стимул и ожидаемый результат |
|---|---|
| GW-05-T01 | Два одновременных одинаковых запроса → один job |
| GW-05-T02 | Разный digest при том же key → CONFLICT |
| GW-05-T03 | Одинаковый key в разных tenants → изоляция |
| GW-05-T04 | Отказ receipt → rollback или BLOCKED без ложного success |
| GW-05-T05 | Отзыв до commit → нет неразрешённого результата |
| GW-05-T06 | Потеря commit response → повтор возвращает прежний job при актуальных правах |

#### CMP-01.06 — Ответ, аудит и освобождение ресурсов (ALINA-CMP01-ALG06)

**1. Назначение и характеристики.** Отобразить типизированный результат в безопасный ответ клиенту, сохранить трассируемость и освободить permit при всех исходах. Вызов один раз на попытку допуска; повтор запроса — новая попытка с новым trace. Владелец — CMP-01. Ошибка направляется в 01.06, дальнейшие шаги не исполняются.

**IDEF0 / ICOM:**
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 I["I: вход"] --> A["01.06 Ответ, аудит и освобождение ресурсов"]
 C["C: правила и ограничения"] --> A
 M["M: механизмы"] --> A
 A --> O["O: выход или отказ"]
```

</details>

| I | C | O | M |
|---|---|---|---|
| JobReceipt от 01.05 либо TransportReject/DomainError от 01.01–05; trace_id, permit ownership. | Error mapping, политика минимизации, обязательный durable audit_id для success, текущий access guard, deadline, retention policy. | CMP01Result для внутреннего интерфейса, HTTP response клиенту, минимизированная метрика CMP-17, release permit. | ResponseAdapter, CMP-17 audit/metrics, limiter, HTTP server. |

**2. Используемая информация.**
| Переменная | Тип | Источник/назначение |
|---|---|---|
| result | CMP01Result/TransportReject | из pipeline |
| status | HTTP integer | детерминированное отображение |
| trace_id | opaque id | текущий запрос |
| audit_id | opaque id/none | из committed JobReceipt |
| permit | lease/none | владение 01.01 |
| sent | bool | результат транспорта |
| elapsed | duration | метрика без секретов |

Условно-постоянные параметры: Error mapping, политика минимизации, обязательный durable audit_id для success, текущий access guard, deadline, retention policy. Значения загружаются из доверенной версионированной конфигурации, не из клиентского JSON. Константы: фиксированные enum/идентификаторы контрактов; начальное состояние отказ при неопределённости. Переменные: перечисленные выше локальны на попытку; общие хранилища принадлежат указанным компонентам. Лимиты длины, таймауты и retention — OPEN, не произвольные production defaults.

**3. Результаты решения.** CMP01Result для внутреннего интерфейса, HTTP response клиенту, минимизированная метрика CMP-17, release permit.

DFD (логические потоки, не сетевые порты):
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 U["Предыдущий блок"] -->|PipelineOutcome| A["ResponseGate"]
 A -->|bounded call| D["AuditAndTransport"]
 D -->|typed outcome| A
 A -->|HttpResponse| N["Следующий блок"]
 A -->|redacted error| E["01.06 или клиент"]
```

</details>

UML Class (проектные интерфейсы):
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ResponseGate {
 +execute(PipelineOutcome input) Result
 }
 class AuditAndTransport {
 +invoke() TypedResult
 }
 class PipelineOutcome
 class HttpResponse
 ResponseGate --> AuditAndTransport
 ResponseGate ..> PipelineOutcome
 ResponseGate ..> HttpResponse
```

</details>

UML Sequence:
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant P as Previous
 participant S as ResponseGate
 participant D as AuditAndTransport
 participant N as Next
 P->>S: PipelineOutcome
 S->>D: bounded call
 D-->>S: typed result
 alt all gates satisfied
 S-->>N: HttpResponse
 else rejected
 S-->>P: redacted error
 end
```

</details>

UML State:
<details>
<summary><strong>UML State — состояния</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Validated: typed outcome
 Validated --> Authorized: release guard
 Authorized --> Sent: transport succeeds
 Authorized --> Disconnected: send fails
 Received --> Rejected: invalid receipt
 Validated --> Rejected: revoked
 Sent --> Cleaned
 Disconnected --> Cleaned
 Rejected --> Cleaned
 Cleaned --> [*]

```

</details>

Информационная модель / ERD: AuditEvent принадлежит CMP-17; связь по trace_id и audit_id с ADMISSION_RECEIPT. Никаких отдельных таблиц ответов в CMP-01.06. Логирование не является заменой durable receipt.

**4. Математическое описание.** success_response ⇒ valid_receipt ∧ current_permission; releases(permit)=1 при завершении, включая cancel; audit payload ∩ secrets = ∅. Отказ доставки не отменяет уже совершённый commit.
Сложность и ресурсы: O(r) сериализация bounded response размера r; освобождение permit O(1); storage/transport latency отдельно.

**5. Алгоритм решения.**
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A[Проверить результат]
 A --> B{Успех с durable receipt?}
 B -->|Нет| C[Сформировать безопасную ошибку]
 B -->|Да| D{Выдача разрешена?}
 D -->|Нет| C
 D -->|Да| E[Сериализовать receipt]
 C & E --> F[Отправить если связь доступна]
 F --> G[Записать итог и finally release]
 G --> T([Конец])
```

</details>

Псевдокод: if success require bound receipt and current policy; map result to status; emit bounded response without stack/token/body; record outcome; finally release owned permit exactly once. If send fails, preserve durable job and permit release; do not retry send blindly.

Обоснование и альтернативы: Единый mapper вместо произвольных ошибок каждого блока; стабильный typed error упрощает UI и тесты. RFC 9457 внешний problem details — кандидат; не менять существующий DomainError без ADR.

Источник: Mark Nottingham, Erik Wilde, Sanjay Dalal, [RFC 9457 §§3, 5](https://www.rfc-editor.org/rfc/rfc9457.html#section-3) — machine-readable errors and security considerations. Нормативная применимость ГОСТ фиксируется отдельно; ссылка не является аттестацией.

Тестовые оракулы до кода (все NOT_RUN, независимое ревью OPEN):
| ID | Стимул и ожидаемый результат |
|---|---|
| GW-06-T01 | Receipt отсутствует → BLOCKED, нет success |
| GW-06-T02 | После отзыва → DENIED |
| GW-06-T03 | Ошибка с credential/stack → секрет не в ответе/логах |
| GW-06-T04 | Disconnect после commit → job сохранён, permit released |
| GW-06-T05 | Повторная cleanup → permit освобождён один раз |
| GW-06-T06 | Valid receipt → типизированный ответ, audit_id и trace_id |

## CMP-02 — Identity Policy (MVP)
**Трасса:** TZ-M01, TZ-M06, TZ-M12, TZ-M14 → TZ-T01, TZ-T06, TZ-T12, TZ-T14; ADR-FTH-004, ADR-FTH-009; источники: [ABAC](https://csrc.nist.gov/pubs/sp/800/162/upd2/final). Контракт: `CMP02Request` / `CMP02Result`.

### DFD
```mermaid
flowchart TD
  A["Authenticated service"] -->|"ServerContext + resource/action"| C["CMP-02 Identity Policy"]
  C -->|"evaluate deny/default, scope and epoch"| X["PolicyRepository"]
  X -->|"bounded result"| C
  C -->|"persist redacted decision receipt"| D[("PolicyStore")]
  D -->|"policy_revision"| C
  C -->|"PolicyDecision or DomainError"| A
```
### UML class (проектный интерфейс)
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class IdentityPolicyService {
  +decide(CMP02Request request) CMP02Result
 }
 class PolicyRepository {
  +applyAuthorized()
 }
 class PolicyStore {
  +readScoped()
  +persistReceipt()
 }
 IdentityPolicyService --> PolicyRepository : invokes
 IdentityPolicyService --> PolicyStore : scoped persistence
 IdentityPolicyService ..> CMP02Request
 IdentityPolicyService ..> CMP02Result
```

</details>
### UML sequence
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Authenticated service
 participant C as CMP-02
 participant P as Policy and Audit
 participant X as PolicyRepository
 participant D as PolicyStore
 A->>C: decide request
 C->>P: verify authority and epoch
 alt denied or stale
  C-->>A: typed error, redacted trace
 else permitted
  C->>X: load current mandate and dependency labels
  X-->>C: evaluate deny/default, scope and epoch
  C->>P: recheck dependencies and receipt
  alt gate fails
   C-->>A: BLOCKED or REVIEW_REQUIRED
  else gate passes
   C->>D: persist redacted decision receipt
   D-->>C: durable result or receipt
   C-->>A: PolicyDecision
  end
 end
```

</details>
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + principal_id + resource_id`; основная идентичность: `policy_revision`. Логические PK/FK/кардинальности: PolicyRevision:(tenant,revision); Decision:(tenant,audit_id) FK revision; scope membership FK principal.
- Алгоритм: load current mandate and dependency labels → evaluate deny/default, scope and epoch → persist redacted decision receipt.
- Расчёт: effective scope = intersection of mandate, policy, grounds and binding; empty → deny. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: unknown or stale revision → DENIED; no data read.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `PolicyDecision`, привязанный к `policy_revision`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T01, TZ-T06, TZ-T12, TZ-T14; runtime NOT_RUN.

### CMP-02 — внутреннее проектирование 02.01–02.08 (09.12.2026)

Статус PROPOSED / REVIEW_REQUIRED. Трасса TZ-M01/M06/M12/M14 → TZ-T01/T06/T12/T14, ADR-FTH-004/009, [архитектурное решение CMP-02](FATHER_CMP02_IAM_POLICY_ARCHITECT_DECISION_v0.1.md). Нумерация и интерфейсы ниже — проектные, существующая схема CMP02Request/Result не изменяется. ГОСТ Р 59795-2021 §10.1.2 (пять подразделов), ГОСТ 19.701-90 §§3–4 (графические обозначения), ГОСТ 34.201-2020 (комплектность). Применимость и формальная графическая проверка OPEN. Никакого заявления о соответствии ГИС/КИИ.

<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A[PEP CMP-01] --> B[02.01 Verify identity]
 B --> C[02.02 Resolve roles]
 C --> D[02.03 Resolve attributes]
 D --> E[02.04 Evaluate policy]
 E --> F[02.05 Scope and lineage]
 F --> G[02.06 Freshness guard]
 G --> H[02.07 Assemble decision]
 H --> I[02.08 Audit and release]
 I --> A
 B & C & D & E & F & G -->|reject| H
```

</details>

Повторная аутентификация на каждом внутреннем вызове означает проверку доверенного service context, не повторный ввод пароля. 01.02 использует 02.01/02.02 и не дублирует IAM. Внутренний PEP передаёт verified ServerContext. Недоверенный prompt и JSON не являются источником полномочий. CMP-02 не читает содержимое документов для решения, только авторитетные метаданные.

#### CMP-02.01 — Идентификация и аутентификация / ALINA-CMP02-ALG01

**1. Назначение и характеристики.** Подтвердить субъект, не выдавая полномочия на ресурс. Владелец CMP-02. На каждую попытку проверки создаётся отдельный trace; при отказе не выполняются последующие разрешающие операции, допускается только формирование безопасного результата и аудит.

**IDEF0/ICOM (табличная спецификация границы):**
| Вход I | Управление C | Выход O | Механизм M |
|---|---|---|---|
| credential от доверенного адаптера CMP-01.02 | issuer/audience allowlist, keyset revision, session TTL, clock skew, timeout | VerifiedIdentity в 02.02, отказ в 02.08 | IdentityVerifier, IdentityProvider |

**2. Используемая информация.** 
| Переменная | Тип | Источник и жизненный цикл |
|---|---|---|
| credential | opaque secret | Вход либо результат текущей операции, не глобальная переменная |
| issuer | string | Вход либо результат текущей операции, не глобальная переменная |
| audience | string | Вход либо результат текущей операции, не глобальная переменная |
| now | instant | Вход либо результат текущей операции, не глобальная переменная |
| identity | verified subject | Вход либо результат текущей операции, не глобальная переменная |
| session_id | opaque ID | Вход либо результат текущей операции, не глобальная переменная |
Постоянные: enum ALLOW/DENY/INDETERMINATE; default deny; идентификатор ALG01. Условно-постоянные: issuer/audience allowlist, keyset revision, session TTL, clock skew, timeout. Численные лимиты/TTL/deadline не утверждены, конфигурация неизменяема на попытку; отсутствие параметра блокирует работу. Данные nullable только при явном типе; неизвестное не преобразуется в разрешение.

**3. Результаты решения.** VerifiedIdentity в 02.02, отказ в 02.08. Ошибки — типизированные и без raw secrets.

DFD:
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["CredentialEnvelope"] --> B["IdentityVerifier"]
 B -->|scoped lookup| C["IdentityProvider"]
 C -->|typed result| B
 B -->|VerifiedIdentity| D["Получатель"]
 B -->|deny or indeterminate| E["02.08 Audit"]
```

</details>

UML Class:
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class IdentityVerifier {
 +execute(CredentialEnvelope input) TypedResult
 }
 class IdentityProvider {
 +resolve() TypedResult
 }
 IdentityVerifier --> IdentityProvider
 IdentityVerifier ..> CredentialEnvelope
 IdentityVerifier ..> VerifiedIdentity
```

</details>

UML Sequence:
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant P as Caller
 participant S as IdentityVerifier
 participant D as IdentityProvider
 participant N as Next gate
 P->>S: CredentialEnvelope
 S->>D: Проверить credential
 D-->>S: typed scoped result
 S->>S: Проверить срок и доверие
 S->>S: Связать subject с каталогом
 alt all gates satisfied
 S-->>N: VerifiedIdentity
 else rejected or unavailable
 S-->>P: typed refusal, redacted trace
 end
```

</details>

UML State:
<details>
<summary><strong>UML State — состояния</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: first gate valid
 Checked --> Bound: second gate valid
 Bound --> Ready: third gate valid
 Received --> Rejected: invalid or unavailable
 Checked --> Rejected: gate fails
 Bound --> Rejected: gate fails
 Ready --> [*]
 Rejected --> [*]
```

</details>

Информационная модель: Principal и Session принадлежат IAM, tenant membership проверяется отдельно.

**4. Математическое описание:** V=signature_or_session_valid ∧ issuer_valid ∧ audience_valid ∧ fresh ∧ active. JWT только если выбран ADR, opaque session альтернативна.

**5. Алгоритм решения.** Проектное представление символов ГОСТ 19.701-90 в Mermaid, не формальная графическая приёмка.
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить credential"]
 A --> Q{"Подпись или сессия достоверна?"}
 Q -->|Да| B["Проверить срок и доверие"]
 Q -->|Нет| X["Типизированный отказ"]
 B --> W{"Срок и issuer допустимы?"}
 W -->|Да| C["Связать subject с каталогом"]
 W -->|Нет| X
 C --> E{"Subject существует и активен?"}
 E -->|Да| O[/"VerifiedIdentity"/]
 E -->|Нет| X
 O & X --> T([Конец])
```

</details>

Псевдокод: выполнить проверки в порядке схемы, при неполных данных вернуть INDETERMINATE, при явном запрете DENY, не возвращать положительный результат до выполнения всех применимых проверок. Результат является промежуточным и не даёт разрешения на выполнение операции.

Выбор, альтернативы, сложность: Локальный IdP и библиотека проверки вместо собственной криптографии. Клиентские claims не авторитетны. O(s) разбор токена плюс проверка подписи и lookup.

Источник: NIST SP 800-63B-4, Session Management https://pages.nist.gov/800-63-4/sp800-63b/session/. 

| ID | Оракул (NOT_RUN) |
|---|---|
| IAM-01-T1 | expired token → deny |
| IAM-01-T2 | wrong audience → deny |
| IAM-01-T3 | unknown issuer → deny |
| IAM-01-T4 | IdP unavailable → indeterminate |
| IAM-01-T5 | valid identity → bound subject |
| IAM-01-T6 | revoked session → deny |

#### CMP-02.02 — Пользователи, роли и членство / ALINA-CMP02-ALG02

**1. Назначение и характеристики.** Вывести действующие роли из доверенного каталога, не из текста агента. Владелец CMP-02. На каждую попытку проверки создаётся отдельный trace; при отказе не выполняются последующие разрешающие операции, допускается только формирование безопасного результата и аудит.

**IDEF0/ICOM (табличная спецификация границы):**
| Вход I | Управление C | Выход O | Механизм M |
|---|---|---|---|
| VerifiedIdentity 02.01 и запрошенный tenant как подсказка | tenant membership, role assignment version, separation-of-duties, role hierarchy limits | SubjectScope в 02.03, отказ в 02.08 | RoleResolver, DirectoryRepository |

**2. Используемая информация.** 
| Переменная | Тип | Источник и жизненный цикл |
|---|---|---|
| principal_id | string | Вход либо результат текущей операции, не глобальная переменная |
| tenant_id | string | Вход либо результат текущей операции, не глобальная переменная |
| roles | set RoleID | Вход либо результат текущей операции, не глобальная переменная |
| membership | record | Вход либо результат текущей операции, не глобальная переменная |
| role_revision | string | Авторитетное версионированное хранилище, снимок на запрос |
| active | bool | Вход либо результат текущей операции, не глобальная переменная |
Постоянные: enum ALLOW/DENY/INDETERMINATE; default deny; идентификатор ALG02. Условно-постоянные: tenant membership, role assignment version, separation-of-duties, role hierarchy limits. Численные лимиты/TTL/deadline не утверждены, конфигурация неизменяема на попытку; отсутствие параметра блокирует работу. Данные nullable только при явном типе; неизвестное не преобразуется в разрешение.

**3. Результаты решения.** SubjectScope в 02.03, отказ в 02.08. Ошибки — типизированные и без raw secrets.

DFD:
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["VerifiedIdentity"] --> B["RoleResolver"]
 B -->|scoped lookup| C["DirectoryRepository"]
 C -->|typed result| B
 B -->|SubjectScope| D["Получатель"]
 B -->|deny or indeterminate| E["02.08 Audit"]
```

</details>

UML Class:
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class RoleResolver {
 +execute(VerifiedIdentity input) TypedResult
 }
 class DirectoryRepository {
 +resolve() TypedResult
 }
 RoleResolver --> DirectoryRepository
 RoleResolver ..> VerifiedIdentity
 RoleResolver ..> SubjectScope
```

</details>

UML Sequence:
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant P as Caller
 participant S as RoleResolver
 participant D as DirectoryRepository
 participant N as Next gate
 P->>S: VerifiedIdentity
 S->>D: Найти членство
 D-->>S: typed scoped result
 S->>S: Получить назначенные роли
 S->>S: Проверить ограничения ролей
 alt all gates satisfied
 S-->>N: SubjectScope
 else rejected or unavailable
 S-->>P: typed refusal, redacted trace
 end
```

</details>

UML State:
<details>
<summary><strong>UML State — состояния</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: first gate valid
 Checked --> Bound: second gate valid
 Bound --> Ready: third gate valid
 Received --> Rejected: invalid or unavailable
 Checked --> Rejected: gate fails
 Bound --> Rejected: gate fails
 Ready --> [*]
 Rejected --> [*]
```

</details>

Информационная модель: Membership PK(tenant,principal); RoleAssignment PK(tenant,principal,role); RoleHierarchy tenant-scoped.

**4. Математическое описание:** R_eff=closure(R_assigned) ∩ R_tenant; deny если членство отсутствует или конфликт. Иерархия только утверждённая, циклы запрещены.

**5. Алгоритм решения.** Проектное представление символов ГОСТ 19.701-90 в Mermaid, не формальная графическая приёмка.
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Найти членство"]
 A --> Q{"Членство активно?"}
 Q -->|Да| B["Получить назначенные роли"]
 Q -->|Нет| X["Типизированный отказ"]
 B --> W{"Роли найдены и актуальны?"}
 W -->|Да| C["Проверить ограничения ролей"]
 W -->|Нет| X
 C --> E{"Конфликт полномочий отсутствует?"}
 E -->|Да| O[/"SubjectScope"/]
 E -->|Нет| X
 O & X --> T([Конец])
```

</details>

Псевдокод: выполнить проверки в порядке схемы, при неполных данных вернуть INDETERMINATE, при явном запрете DENY, не возвращать положительный результат до выполнения всех применимых проверок. Результат является промежуточным и не даёт разрешения на выполнение операции.

Выбор, альтернативы, сложность: RBAC для административной управляемости, не заменяет ABAC. Обход DAG O(V+E), кэш только с ревизией.

Источник: Ravi S. Sandhu, Edward J. Coyne, Hal L. Feinstein, Charles E. Youman, Role-Based Access Control Models, IEEE Computer 29(2), 1996, pp.38–47 https://csrc.nist.rip/CSRC/media/Projects/Role-Based-Access-Control/documents/sandhu96.pdf. 

| ID | Оракул (NOT_RUN) |
|---|---|
| IAM-02-T1 | inactive membership → deny |
| IAM-02-T2 | tenant mismatch → deny |
| IAM-02-T3 | role spoof → deny |
| IAM-02-T4 | cycle → indeterminate |
| IAM-02-T5 | conflicting roles → deny |
| IAM-02-T6 | valid roles → exact set |

#### CMP-02.03 — Атрибуты субъекта и ресурса / ALINA-CMP02-ALG03

**1. Назначение и характеристики.** Получить только необходимые атрибуты и provenance из авторитетных реестров. Владелец CMP-02. На каждую попытку проверки создаётся отдельный trace; при отказе не выполняются последующие разрешающие операции, допускается только формирование безопасного результата и аудит.

**IDEF0/ICOM (табличная спецификация границы):**
| Вход I | Управление C | Выход O | Механизм M |
|---|---|---|---|
| SubjectScope 02.02, resource_id/action от PEP, CMP-03/CMP-14 metadata | attribute schema, source authority, classification vocabulary, max lineage size, deadline | AttributeSnapshot в 02.04 и 02.05 | AttributeResolver, AttributeRepository |

**2. Используемая информация.** 
| Переменная | Тип | Источник и жизненный цикл |
|---|---|---|
| subject_attrs | typed map | Вход либо результат текущей операции, не глобальная переменная |
| resource_attrs | typed map | Вход либо результат текущей операции, не глобальная переменная |
| action | string | Вход либо результат текущей операции, не глобальная переменная |
| purpose | string | Вход либо результат текущей операции, не глобальная переменная |
| resource_id | string | Вход либо результат текущей операции, не глобальная переменная |
| lineage_refs | list ID | Вход либо результат текущей операции, не глобальная переменная |
| snapshot_revision | string | Авторитетное версионированное хранилище, снимок на запрос |
Постоянные: enum ALLOW/DENY/INDETERMINATE; default deny; идентификатор ALG03. Условно-постоянные: attribute schema, source authority, classification vocabulary, max lineage size, deadline. Численные лимиты/TTL/deadline не утверждены, конфигурация неизменяема на попытку; отсутствие параметра блокирует работу. Данные nullable только при явном типе; неизвестное не преобразуется в разрешение.

**3. Результаты решения.** AttributeSnapshot в 02.04 и 02.05. Ошибки — типизированные и без raw secrets.

DFD:
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["SubjectScopeAndResource"] --> B["AttributeResolver"]
 B -->|scoped lookup| C["AttributeRepository"]
 C -->|typed result| B
 B -->|AttributeSnapshot| D["Получатель"]
 B -->|deny or indeterminate| E["02.08 Audit"]
```

</details>

UML Class:
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class AttributeResolver {
 +execute(SubjectScopeAndResource input) TypedResult
 }
 class AttributeRepository {
 +resolve() TypedResult
 }
 AttributeResolver --> AttributeRepository
 AttributeResolver ..> SubjectScopeAndResource
 AttributeResolver ..> AttributeSnapshot
```

</details>

UML Sequence:
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant P as Caller
 participant S as AttributeResolver
 participant D as AttributeRepository
 participant N as Next gate
 P->>S: SubjectScopeAndResource
 S->>D: Получить атрибуты субъекта
 D-->>S: typed scoped result
 S->>S: Получить метаданные ресурса
 S->>S: Проверить версию и полноту
 alt all gates satisfied
 S-->>N: AttributeSnapshot
 else rejected or unavailable
 S-->>P: typed refusal, redacted trace
 end
```

</details>

UML State:
<details>
<summary><strong>UML State — состояния</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: first gate valid
 Checked --> Bound: second gate valid
 Bound --> Ready: third gate valid
 Received --> Rejected: invalid or unavailable
 Checked --> Rejected: gate fails
 Bound --> Rejected: gate fails
 Ready --> [*]
 Rejected --> [*]
```

</details>

Информационная модель: ResourceLabel PK(tenant,resource,version), SourceACL и immutable lineage refs; атрибуты не копируются из prompt.

**4. Математическое описание:** A=(S,O,a,e) из единого логического snapshot. unknown mandatory attribute ⇒ INDETERMINATE; tenant mismatch ⇒ DENY.

**5. Алгоритм решения.** Проектное представление символов ГОСТ 19.701-90 в Mermaid, не формальная графическая приёмка.
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Получить атрибуты субъекта"]
 A --> Q{"Источники доверены?"}
 Q -->|Да| B["Получить метаданные ресурса"]
 Q -->|Нет| X["Типизированный отказ"]
 B --> W{"Tenant и версия совпадают?"}
 W -->|Да| C["Проверить версию и полноту"]
 W -->|Нет| X
 C --> E{"Обязательные атрибуты присутствуют?"}
 E -->|Да| O[/"AttributeSnapshot"/]
 E -->|Нет| X
 O & X --> T([Конец])
```

</details>

Псевдокод: выполнить проверки в порядке схемы, при неполных данных вернуть INDETERMINATE, при явном запрете DENY, не возвращать положительный результат до выполнения всех применимых проверок. Результат является промежуточным и не даёт разрешения на выполнение операции.

Выбор, альтернативы, сложность: Typed schema и авторитетные источники вместо свободного текста. O(m) валидация m атрибутов плюс I/O.

Источник: Vincent Hu, David Ferraiolo, Richard Kuhn, Adam Schnitzer, Kenneth Sandlin, Robert Miller, Karen Scarfone, NIST SP 800-162, Abstract https://csrc.nist.gov/pubs/sp/800/162/upd2/final. 

| ID | Оракул (NOT_RUN) |
|---|---|
| IAM-03-T1 | missing classification → indeterminate |
| IAM-03-T2 | foreign tenant → deny |
| IAM-03-T3 | stale metadata → indeterminate |
| IAM-03-T4 | document claims admin → ignored |
| IAM-03-T5 | unknown resource → deny |
| IAM-03-T6 | complete snapshot → typed attributes |

#### CMP-02.04 — Вычисление RBAC/ABAC / ALINA-CMP02-ALG04

**1. Назначение и характеристики.** Вычислить детерминированное решение для действия, цели и окружения. Владелец CMP-02. На каждую попытку проверки создаётся отдельный trace; при отказе не выполняются последующие разрешающие операции, допускается только формирование безопасного результата и аудит.

**IDEF0/ICOM (табличная спецификация границы):**
| Вход I | Управление C | Выход O | Механизм M |
|---|---|---|---|
| AttributeSnapshot 02.03 и доверенная policy revision | immutable PolicySnapshot, deny-overrides candidate, default deny, bounded rule evaluation | RuleOutcome в 02.05 | PolicyEvaluator, PolicyRepository |

**2. Используемая информация.** 
| Переменная | Тип | Источник и жизненный цикл |
|---|---|---|
| rules | list Rule | Вход либо результат текущей операции, не глобальная переменная |
| matched | set RuleID | Вход либо результат текущей операции, не глобальная переменная |
| effect | enum | Вход либо результат текущей операции, не глобальная переменная |
| scope | set ResourceID | Вход либо результат текущей операции, не глобальная переменная |
| revision | string | Авторитетное версионированное хранилище, снимок на запрос |
| deadline | instant | Вход либо результат текущей операции, не глобальная переменная |
Постоянные: enum ALLOW/DENY/INDETERMINATE; default deny; идентификатор ALG04. Условно-постоянные: immutable PolicySnapshot, deny-overrides candidate, default deny, bounded rule evaluation. Численные лимиты/TTL/deadline не утверждены, конфигурация неизменяема на попытку; отсутствие параметра блокирует работу. Данные nullable только при явном типе; неизвестное не преобразуется в разрешение.

**3. Результаты решения.** RuleOutcome в 02.05. Ошибки — типизированные и без raw secrets.

DFD:
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["AttributeSnapshot"] --> B["PolicyEvaluator"]
 B -->|scoped lookup| C["PolicyRepository"]
 C -->|typed result| B
 B -->|RuleOutcome| D["Получатель"]
 B -->|deny or indeterminate| E["02.08 Audit"]
```

</details>

UML Class:
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class PolicyEvaluator {
 +execute(AttributeSnapshot input) TypedResult
 }
 class PolicyRepository {
 +resolve() TypedResult
 }
 PolicyEvaluator --> PolicyRepository
 PolicyEvaluator ..> AttributeSnapshot
 PolicyEvaluator ..> RuleOutcome
```

</details>

UML Sequence:
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant P as Caller
 participant S as PolicyEvaluator
 participant D as PolicyRepository
 participant N as Next gate
 P->>S: AttributeSnapshot
 S->>D: Загрузить snapshot
 D-->>S: typed scoped result
 S->>S: Вычислить применимые правила
 S->>S: Объединить эффекты
 alt all gates satisfied
 S-->>N: RuleOutcome
 else rejected or unavailable
 S-->>P: typed refusal, redacted trace
 end
```

</details>

UML State:
<details>
<summary><strong>UML State — состояния</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: first gate valid
 Checked --> Bound: second gate valid
 Bound --> Ready: third gate valid
 Received --> Rejected: invalid or unavailable
 Checked --> Rejected: gate fails
 Bound --> Rejected: gate fails
 Ready --> [*]
 Rejected --> [*]
```

</details>

Информационная модель: PolicySnapshot immutable revision; Rule FK tenant/revision; результаты вычисления не изменяют политику.

**4. Математическое описание:** ALLOW iff explicit allow ∧ no applicable deny ∧ complete evaluation. Error/unknown ⇒ INDETERMINATE; PEP трактует его как запрет.

**5. Алгоритм решения.** Проектное представление символов ГОСТ 19.701-90 в Mermaid, не формальная графическая приёмка.
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Загрузить snapshot"]
 A --> Q{"Snapshot актуален?"}
 Q -->|Да| B["Вычислить применимые правила"]
 Q -->|Нет| X["Типизированный отказ"]
 B --> W{"Все обязательные проверки определены?"}
 W -->|Да| C["Объединить эффекты"]
 W -->|Нет| X
 C --> E{"Есть явный allow без deny?"}
 E -->|Да| O[/"RuleOutcome"/]
 E -->|Нет| X
 O & X --> T([Конец])
```

</details>

Псевдокод: выполнить проверки в порядке схемы, при неполных данных вернуть INDETERMINATE, при явном запрете DENY, не возвращать положительный результат до выполнения всех применимых проверок. Результат является промежуточным и не даёт разрешения на выполнение операции.

Выбор, альтернативы, сложность: Единый логический PDP вместо дублирования фильтров; deny-overrides кандидат ADR-009. O(R·p) для R правил и p ограниченных предикатов.

Источник: NIST SP 800-162, Abstract https://csrc.nist.gov/pubs/sp/800/162/upd2/final. 

| ID | Оракул (NOT_RUN) |
|---|---|
| IAM-04-T1 | no matching rule → deny |
| IAM-04-T2 | allow and deny → deny |
| IAM-04-T3 | unknown predicate → indeterminate |
| IAM-04-T4 | rule timeout → indeterminate |
| IAM-04-T5 | purpose mismatch → deny |
| IAM-04-T6 | explicit valid allow → scoped allow |

#### CMP-02.05 — Доступ к документам, фрагментам и графам / ALINA-CMP02-ALG05

**1. Назначение и характеристики.** Не допустить расширения прав производным текстом, узлом, ребром, индексом или summary. Владелец CMP-02. На каждую попытку проверки создаётся отдельный trace; при отказе не выполняются последующие разрешающие операции, допускается только формирование безопасного результата и аудит.

**IDEF0/ICOM (табличная спецификация границы):**
| Вход I | Управление C | Выход O | Механизм M |
|---|---|---|---|
| RuleOutcome 02.04, lineage CMP-03/05/06/07/14 | tenant isolation, all-source conjunction, max nodes/edges, complete lineage, deny by default | ScopedOutcome в 02.06; PEP до retrieval и до выдачи | LineageScopeGate, LineageRepository |

**2. Используемая информация.** 
| Переменная | Тип | Источник и жизненный цикл |
|---|---|---|
| sources | set VersionID | Вход либо результат текущей операции, не глобальная переменная |
| visited | set VersionID | Вход либо результат текущей операции, не глобальная переменная |
| stack | list VersionID | Вход либо результат текущей операции, не глобальная переменная |
| effective_scope | set ID | Вход либо результат текущей операции, не глобальная переменная |
| revoked | set ID | Вход либо результат текущей операции, не глобальная переменная |
| complete | bool | Вход либо результат текущей операции, не глобальная переменная |
Постоянные: enum ALLOW/DENY/INDETERMINATE; default deny; идентификатор ALG05. Условно-постоянные: tenant isolation, all-source conjunction, max nodes/edges, complete lineage, deny by default. Численные лимиты/TTL/deadline не утверждены, конфигурация неизменяема на попытку; отсутствие параметра блокирует работу. Данные nullable только при явном типе; неизвестное не преобразуется в разрешение.

**3. Результаты решения.** ScopedOutcome в 02.06; PEP до retrieval и до выдачи. Ошибки — типизированные и без raw secrets.

DFD:
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["RuleOutcomeAndLineage"] --> B["LineageScopeGate"]
 B -->|scoped lookup| C["LineageRepository"]
 C -->|typed result| B
 B -->|ScopedOutcome| D["Получатель"]
 B -->|deny or indeterminate| E["02.08 Audit"]
```

</details>

UML Class:
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class LineageScopeGate {
 +execute(RuleOutcomeAndLineage input) TypedResult
 }
 class LineageRepository {
 +resolve() TypedResult
 }
 LineageScopeGate --> LineageRepository
 LineageScopeGate ..> RuleOutcomeAndLineage
 LineageScopeGate ..> ScopedOutcome
```

</details>

UML Sequence:
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant P as Caller
 participant S as LineageScopeGate
 participant D as LineageRepository
 participant N as Next gate
 P->>S: RuleOutcomeAndLineage
 S->>D: Обойти зависимости с visited
 D-->>S: typed scoped result
 S->>S: Проверить каждый первоисточник
 S->>S: Пересечь допустимые области
 alt all gates satisfied
 S-->>N: ScopedOutcome
 else rejected or unavailable
 S-->>P: typed refusal, redacted trace
 end
```

</details>

UML State:
<details>
<summary><strong>UML State — состояния</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: first gate valid
 Checked --> Bound: second gate valid
 Bound --> Ready: third gate valid
 Received --> Rejected: invalid or unavailable
 Checked --> Rejected: gate fails
 Bound --> Rejected: gate fails
 Ready --> [*]
 Rejected --> [*]
```

</details>

Информационная модель: DerivedACL, LineageEdge PK tenant/derived/source/version; tenant-scoped FK; первоисточники immutable.

**4. Математическое описание:** Allow(derived)=Allow(derived label) ∧ ∀s∈Ancestors Allow(s). S_eff=intersection of comparable scopes; точная алгебра остаётся ADR-009. Цикл/неполнота ⇒ reject.

**5. Алгоритм решения.** Проектное представление символов ГОСТ 19.701-90 в Mermaid, не формальная графическая приёмка.
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Обойти зависимости с visited"]
 A --> Q{"Lineage полный и ограниченный?"}
 Q -->|Да| B["Проверить каждый первоисточник"]
 Q -->|Нет| X["Типизированный отказ"]
 B --> W{"Все источники доступны?"}
 W -->|Да| C["Пересечь допустимые области"]
 W -->|Нет| X
 C --> E{"Scope не пуст и соответствует действию?"}
 E -->|Да| O[/"ScopedOutcome"/]
 E -->|Нет| X
 O & X --> T([Конец])
```

</details>

Псевдокод: выполнить проверки в порядке схемы, при неполных данных вернуть INDETERMINATE, при явном запрете DENY, не возвращать положительный результат до выполнения всех применимых проверок. Результат является промежуточным и не даёт разрешения на выполнение операции.

Выбор, альтернативы, сложность: Консервативное conjunction вместо union, которое расширяет полномочия. DFS/BFS O(V+E), ограничение traversal; никаких скрытых соседей/счётчиков.

Источник: NIST SP 800-162, Abstract https://csrc.nist.gov/pubs/sp/800/162/upd2/final ; all-source rule — проект ALINA. 

| ID | Оракул (NOT_RUN) |
|---|---|
| IAM-05-T1 | one denied ancestor → deny |
| IAM-05-T2 | revoked source in index → deny |
| IAM-05-T3 | cross-tenant edge → deny |
| IAM-05-T4 | missing lineage → indeterminate |
| IAM-05-T5 | cycle → indeterminate |
| IAM-05-T6 | all ancestors allowed → scoped allow |

#### CMP-02.06 — Версии политик и отзыв полномочий / ALINA-CMP02-ALG06

**1. Назначение и характеристики.** Исключить выдачу решения на устаревшей политике, включая кэш и индекс. Владелец CMP-02. На каждую попытку проверки создаётся отдельный trace; при отказе не выполняются последующие разрешающие операции, допускается только формирование безопасного результата и аудит.

**IDEF0/ICOM (табличная спецификация границы):**
| Вход I | Управление C | Выход O | Механизм M |
|---|---|---|---|
| ScopedOutcome 02.05 и актуальный revision store | monotonic epoch, immutable revisions, authoritative store, bounded recheck, no stale fallback | FreshOutcome в 02.07; revoke invalidation signal в PEP/CMP-07/09/14 | RevisionGuard, RevisionStore |

**2. Используемая информация.** 
| Переменная | Тип | Источник и жизненный цикл |
|---|---|---|
| expected_revision | string | Авторитетное версионированное хранилище, снимок на запрос |
| current_revision | string | Авторитетное версионированное хранилище, снимок на запрос |
| expected_epoch | uint | Авторитетное версионированное хранилище, снимок на запрос |
| current_epoch | uint | Авторитетное версионированное хранилище, снимок на запрос |
| cache_key | tuple | Вход либо результат текущей операции, не глобальная переменная |
| revocation_id | string | Вход либо результат текущей операции, не глобальная переменная |
Постоянные: enum ALLOW/DENY/INDETERMINATE; default deny; идентификатор ALG06. Условно-постоянные: monotonic epoch, immutable revisions, authoritative store, bounded recheck, no stale fallback. Численные лимиты/TTL/deadline не утверждены, конфигурация неизменяема на попытку; отсутствие параметра блокирует работу. Данные nullable только при явном типе; неизвестное не преобразуется в разрешение.

**3. Результаты решения.** FreshOutcome в 02.07; revoke invalidation signal в PEP/CMP-07/09/14. Ошибки — типизированные и без raw secrets.

DFD:
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["ScopedOutcome"] --> B["RevisionGuard"]
 B -->|scoped lookup| C["RevisionStore"]
 C -->|typed result| B
 B -->|FreshOutcome| D["Получатель"]
 B -->|deny or indeterminate| E["02.08 Audit"]
```

</details>

UML Class:
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class RevisionGuard {
 +execute(ScopedOutcome input) TypedResult
 }
 class RevisionStore {
 +resolve() TypedResult
 }
 RevisionGuard --> RevisionStore
 RevisionGuard ..> ScopedOutcome
 RevisionGuard ..> FreshOutcome
```

</details>

UML Sequence:
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant P as Caller
 participant S as RevisionGuard
 participant D as RevisionStore
 participant N as Next gate
 P->>S: ScopedOutcome
 S->>D: Прочитать authoritative revision
 D-->>S: typed scoped result
 S->>S: Сверить epoch и scope
 S->>S: Проверить отсутствие отзыва
 alt all gates satisfied
 S-->>N: FreshOutcome
 else rejected or unavailable
 S-->>P: typed refusal, redacted trace
 end
```

</details>

UML State:
<details>
<summary><strong>UML State — состояния</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: first gate valid
 Checked --> Bound: second gate valid
 Bound --> Ready: third gate valid
 Received --> Rejected: invalid or unavailable
 Checked --> Rejected: gate fails
 Bound --> Rejected: gate fails
 Ready --> [*]
 Rejected --> [*]
```

</details>

Информационная модель: PolicyEpoch PK tenant, Revision PK tenant/revision, RevocationRecord FK tenant/resource/version. Revocation control path — отдельная операция с проверкой полномочий.

**4. Математическое описание:** Fresh=(rev_req=rev_current) ∧ (epoch_req=epoch_current) ∧ not_revoked. Revocation increments epoch transactionally; async index cleanup не является security gate.

**5. Алгоритм решения.** Проектное представление символов ГОСТ 19.701-90 в Mermaid, не формальная графическая приёмка.
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Прочитать authoritative revision"]
 A --> Q{"Хранилище доступно?"}
 Q -->|Да| B["Сверить epoch и scope"]
 Q -->|Нет| X["Типизированный отказ"]
 B --> W{"Версии равны?"}
 W -->|Да| C["Проверить отсутствие отзыва"]
 W -->|Нет| X
 C --> E{"Все зависимости действуют?"}
 E -->|Да| O[/"FreshOutcome"/]
 E -->|Нет| X
 O & X --> T([Конец])
```

</details>

Псевдокод: выполнить проверки в порядке схемы, при неполных данных вернуть INDETERMINATE, при явном запрете DENY, не возвращать положительный результат до выполнения всех применимых проверок. Результат является промежуточным и не даёт разрешения на выполнение операции.

Выбор, альтернативы, сложность: Версионная проверка вместо TTL-only кэша. O(1) сверка плюс O(d) dependency checks; линейная точка commit/release требует ADR.

Источник: NIST SP 800-162 https://csrc.nist.gov/pubs/sp/800/162/upd2/final ; epoch — локальная проектная модель. 

| ID | Оракул (NOT_RUN) |
|---|---|
| IAM-06-T1 | stale epoch → indeterminate |
| IAM-06-T2 | policy store down → indeterminate |
| IAM-06-T3 | revoke before read → deny |
| IAM-06-T4 | stale cache → deny |
| IAM-06-T5 | epoch rollback → block |
| IAM-06-T6 | current immutable revision → fresh |

#### CMP-02.07 — Формирование решения о доступе / ALINA-CMP02-ALG07

**1. Назначение и характеристики.** Сформировать типизированный результат, привязанный к субъекту и ресурсу; не выдавать ALLOW без подтверждённой квитанции 02.08. Владелец CMP-02. На каждую попытку проверки создаётся отдельный trace; при отказе не выполняются последующие разрешающие операции, допускается только формирование безопасного результата и аудит.

**IDEF0/ICOM (табличная спецификация границы):**
| Вход I | Управление C | Выход O | Механизм M |
|---|---|---|---|
| FreshOutcome 02.06 или отказ предшествующего блока | JSON Schema PolicyDecision, scope binding, no implicit allow, final guard, audit requirement | DecisionCandidate в 02.08, не непосредственно клиенту | DecisionAssembler, DecisionGuard |

**2. Используемая информация.** 
| Переменная | Тип | Источник и жизненный цикл |
|---|---|---|
| decision | ALLOW/DENY/INDETERMINATE | Вход либо результат текущей операции, не глобальная переменная |
| principal_id | string | Вход либо результат текущей операции, не глобальная переменная |
| resource_id | string | Вход либо результат текущей операции, не глобальная переменная |
| effective_scope | list ID | Вход либо результат текущей операции, не глобальная переменная |
| reason_code | string | Вход либо результат текущей операции, не глобальная переменная |
| policy_revision | string | Авторитетное версионированное хранилище, снимок на запрос |
| revocation_epoch | uint | Авторитетное версионированное хранилище, снимок на запрос |
Постоянные: enum ALLOW/DENY/INDETERMINATE; default deny; идентификатор ALG07. Условно-постоянные: JSON Schema PolicyDecision, scope binding, no implicit allow, final guard, audit requirement. Численные лимиты/TTL/deadline не утверждены, конфигурация неизменяема на попытку; отсутствие параметра блокирует работу. Данные nullable только при явном типе; неизвестное не преобразуется в разрешение.

**3. Результаты решения.** DecisionCandidate в 02.08, не непосредственно клиенту. Ошибки — типизированные и без raw secrets.

DFD:
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["FreshOutcome"] --> B["DecisionAssembler"]
 B -->|scoped lookup| C["DecisionGuard"]
 C -->|typed result| B
 B -->|DecisionCandidate| D["Получатель"]
 B -->|deny or indeterminate| E["02.08 Audit"]
```

</details>

UML Class:
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class DecisionAssembler {
 +execute(FreshOutcome input) TypedResult
 }
 class DecisionGuard {
 +resolve() TypedResult
 }
 DecisionAssembler --> DecisionGuard
 DecisionAssembler ..> FreshOutcome
 DecisionAssembler ..> DecisionCandidate
```

</details>

UML Sequence:
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant P as Caller
 participant S as DecisionAssembler
 participant D as DecisionGuard
 participant N as Next gate
 P->>S: FreshOutcome
 S->>D: Проверить привязку и scope
 D-->>S: typed scoped result
 S->>S: Выбрать typed decision
 S->>S: Подготовить минимальный результат
 alt all gates satisfied
 S-->>N: DecisionCandidate
 else rejected or unavailable
 S-->>P: typed refusal, redacted trace
 end
```

</details>

UML State:
<details>
<summary><strong>UML State — состояния</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: first gate valid
 Checked --> Bound: second gate valid
 Bound --> Ready: third gate valid
 Received --> Rejected: invalid or unavailable
 Checked --> Rejected: gate fails
 Bound --> Rejected: gate fails
 Ready --> [*]
 Rejected --> [*]
```

</details>

Информационная модель: DecisionCandidate временный DTO; окончательный PolicyDecision содержит audit_id, principal_id, resource_id и policy_revision.

**4. Математическое описание:** ALLOW_candidate ⇒ current ∧ explicit_allow ∧ scope_bound; ошибки преобразуются в DENY/INDETERMINATE. Audit_id заполняется только 02.08.

**5. Алгоритм решения.** Проектное представление символов ГОСТ 19.701-90 в Mermaid, не формальная графическая приёмка.
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить привязку и scope"]
 A --> Q{"Привязка корректна?"}
 Q -->|Да| B["Выбрать typed decision"]
 Q -->|Нет| X["Типизированный отказ"]
 B --> W{"Решение определено?"}
 W -->|Да| C["Подготовить минимальный результат"]
 W -->|Нет| X
 C --> E{"Scope и версия допустимы?"}
 E -->|Да| O[/"DecisionCandidate"/]
 E -->|Нет| X
 O & X --> T([Конец])
```

</details>

Псевдокод: выполнить проверки в порядке схемы, при неполных данных вернуть INDETERMINATE, при явном запрете DENY, не возвращать положительный результат до выполнения всех применимых проверок. Результат является промежуточным и не даёт разрешения на выполнение операции.

Выбор, альтернативы, сложность: Typed result вместо boolean исключает смешение deny и сбоя. O(k) для k scope entries; срок действия и обязательность epoch требуют contract review.

Источник: NIST SP 800-162 https://csrc.nist.gov/pubs/sp/800/162/upd2/final ; contract alina-core-draft.schema.json. 

| ID | Оракул (NOT_RUN) |
|---|---|
| IAM-07-T1 | missing scope → indeterminate |
| IAM-07-T2 | wrong principal → deny |
| IAM-07-T3 | stale revision → indeterminate |
| IAM-07-T4 | unknown effect → indeterminate |
| IAM-07-T5 | no matching policy → deny |
| IAM-07-T6 | valid candidate → no final ALLOW yet |

#### CMP-02.08 — Аудит решений и выдача результата / ALINA-CMP02-ALG08

**1. Назначение и характеристики.** Записать минимизированное решение и выдать результат только после durable receipt и финального guard. Владелец CMP-02. На каждую попытку проверки создаётся отдельный trace; при отказе не выполняются последующие разрешающие операции, допускается только формирование безопасного результата и аудит.

**IDEF0/ICOM (табличная спецификация границы):**
| Вход I | Управление C | Выход O | Механизм M |
|---|---|---|---|
| DecisionCandidate 02.07 или отказ 02.01–06 | CMP-17 record contract, bounded audit, no secrets, required receipt, current epoch | CMP02Result в PEP CMP-01/03/07/09/10/14/16/22; AuditEvent в CMP-17 | DecisionAuditGate, AuditPort |

**2. Используемая информация.** 
| Переменная | Тип | Источник и жизненный цикл |
|---|---|---|
| candidate | typed DTO | Вход либо результат текущей операции, не глобальная переменная |
| trace_id | string | Вход либо результат текущей операции, не глобальная переменная |
| audit_id | string | Вход либо результат текущей операции, не глобальная переменная |
| event_id | string | Вход либо результат текущей операции, не глобальная переменная |
| receipt | opaque proof | Вход либо результат текущей операции, не глобальная переменная |
| outcome | enum | Вход либо результат текущей операции, не глобальная переменная |
| elapsed | duration | Вход либо результат текущей операции, не глобальная переменная |
Постоянные: enum ALLOW/DENY/INDETERMINATE; default deny; идентификатор ALG08. Условно-постоянные: CMP-17 record contract, bounded audit, no secrets, required receipt, current epoch. Численные лимиты/TTL/deadline не утверждены, конфигурация неизменяема на попытку; отсутствие параметра блокирует работу. Данные nullable только при явном типе; неизвестное не преобразуется в разрешение.

**3. Результаты решения.** CMP02Result в PEP CMP-01/03/07/09/10/14/16/22; AuditEvent в CMP-17. Ошибки — типизированные и без raw secrets.

DFD:
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["DecisionCandidate"] --> B["DecisionAuditGate"]
 B -->|scoped lookup| C["AuditPort"]
 C -->|typed result| B
 B -->|CMP02Result| D["Получатель"]
 B -->|deny or indeterminate| E["02.08 Audit"]
```

</details>

UML Class:
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class DecisionAuditGate {
 +execute(DecisionCandidate input) TypedResult
 }
 class AuditPort {
 +resolve() TypedResult
 }
 DecisionAuditGate --> AuditPort
 DecisionAuditGate ..> DecisionCandidate
 DecisionAuditGate ..> CMP02Result
```

</details>

UML Sequence:
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant P as Caller
 participant S as DecisionAuditGate
 participant D as AuditPort
 participant N as Next gate
 P->>S: DecisionCandidate
 S->>D: Сформировать redacted event
 D-->>S: typed scoped result
 S->>S: Записать и проверить receipt
 S->>S: Проверить актуальность перед выдачей
 alt all gates satisfied
 S-->>N: CMP02Result
 else rejected or unavailable
 S-->>P: typed refusal, redacted trace
 end
```

</details>

UML State:
<details>
<summary><strong>UML State — состояния</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: first gate valid
 Checked --> Bound: second gate valid
 Bound --> Ready: third gate valid
 Received --> Rejected: invalid or unavailable
 Checked --> Rejected: gate fails
 Bound --> Rejected: gate fails
 Ready --> [*]
 Rejected --> [*]
```

</details>

Информационная модель: AuditEvent принадлежит CMP-17; tenant-scoped decision↔audit_id; никакого хранения raw credential/prompt.

**4. Математическое описание:** Final ALLOW ⇒ candidate ALLOW ∧ durable bound receipt ∧ fresh at release guard. Audit failure ⇒ BLOCKED, no data access. Ошибка не становится allow.

**5. Алгоритм решения.** Проектное представление символов ГОСТ 19.701-90 в Mermaid, не формальная графическая приёмка.
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Сформировать redacted event"]
 A --> Q{"Событие минимизировано?"}
 Q -->|Да| B["Записать и проверить receipt"]
 Q -->|Нет| X["Типизированный отказ"]
 B --> W{"Durable receipt подтверждена?"}
 W -->|Да| C["Проверить актуальность перед выдачей"]
 W -->|Нет| X
 C --> E{"Revision и epoch всё ещё актуальны?"}
 E -->|Да| O[/"CMP02Result"/]
 E -->|Нет| X
 O & X --> T([Конец])
```

</details>

Псевдокод: выполнить проверки в порядке схемы, при неполных данных вернуть INDETERMINATE, при явном запрете DENY, не возвращать положительный результат до выполнения всех применимых проверок. При отказе записи обязательной квитанции вернуть DomainError BLOCKED, а не фиктивный audit_id.

Выбор, альтернативы, сложность: Обязательный audit_id вместо best-effort логов; не обещать атомарность внешнего журнала без ADR. O(k) сериализация scope плюс durable I/O.

Источник: NIST SP 800-162 https://csrc.nist.gov/pubs/sp/800/162/upd2/final ; audit contract CMP-17. 

| ID | Оракул (NOT_RUN) |
|---|---|
| IAM-08-T1 | audit unavailable → BLOCKED |
| IAM-08-T2 | receipt mismatched → BLOCKED |
| IAM-08-T3 | token in input → absent in audit |
| IAM-08-T4 | revoke before release → deny |
| IAM-08-T5 | duplicate event → no duplicate durable effect per CMP-17 |
| IAM-08-T6 | valid receipt and fresh scope → CMP02Result |

### Сквозные модели CMP-02
<details>
<summary><strong>ERD — модель данных</strong> — раскрыть схему</summary>

```mermaid
erDiagram
 TENANT ||--o{ MEMBERSHIP : contains
 PRINCIPAL ||--o{ MEMBERSHIP : joins
 MEMBERSHIP ||--o{ ROLE_ASSIGNMENT : has
 TENANT ||--o{ ROLE : defines
 ROLE ||--o{ ROLE_ASSIGNMENT : assigned
 TENANT ||--o{ POLICY_SNAPSHOT : owns
 POLICY_SNAPSHOT ||--o{ RULE : contains
 TENANT ||--o{ RESOURCE_VERSION : owns
 RESOURCE_VERSION ||--o{ LINEAGE_EDGE : derived
 RESOURCE_VERSION ||--o{ LINEAGE_EDGE : source
 RESOURCE_VERSION ||--o{ REVOCATION : revoked
 TENANT ||--|| POLICY_EPOCH : tracks
```

</details>
Все связи tenant-scoped, FK включают tenant_id и version где требуется. Audit принадлежит CMP-17. Неперсистентные DTO не требуют физических таблиц. Не менять scope при кэшировании; key включает subject, tenant, resource version, action, purpose, policy revision, epoch и agent binding. TTL не заменяет recheck. При отзыве до выдачи PEP обязан блокировать результат; атомарность revoke/release требует ADR и race test.

| Граница | Контракт | Правило |
|---|---|---|
| PEP → CMP-02 | CMP02Request(ctx,resource_id,action) | ctx только серверный |
| 02.01 → 02.02 | VerifiedIdentity | без credentials |
| 02.02 → 02.03 | SubjectScope | tenant и role revision |
| 02.03 → 02.04 | AttributeSnapshot | авторитетные атрибуты |
| 02.04 → 02.05 | RuleOutcome | явный effect |
| 02.05 → 02.06 | ScopedOutcome | полный lineage |
| 02.06 → 02.07 | FreshOutcome | revision/epoch |
| 02.07 → 02.08 | DecisionCandidate | no final ALLOW |
| 02.08 → PEP | CMP02Result | PolicyDecision или DomainError |
| 02.08 → CMP-17 | AuditEvent | redacted, durable receipt |

Существующий PolicyDecision schema: decision, policy_revision, audit_id, principal_id, resource_id обязательны; effective_scope/revocation_epoch пока optional. Для ALLOW проектный инвариант требует их наличия, вместе с binding action/purpose/tenant из request. Схема не изменена, усиление — отдельное согласование. Внешний /v1/policy/decisions не должен принимать caller-supplied principal как authority; существующий OpenAPI требует ревизии before production. UI отображает доступ/отказ без раскрытия чужих ресурсов, роль — только из IAM. Административный экран policy revisions и revoke требует отдельного мандата и maker-checker; preview не эквивалент publish.

**Матрица:** восемь подблоков имеют проектные ICOM, DFD, Class/Sequence/State, алгоритм, данные, источники, варианты и по шесть оракулов. ERD общая; формальные IDEF0 листы и ГОСТ-геометрия, полностью специфицированные API и ADR, независимое ревью OPEN. 48 сценариев NOT_RUN, не квалификация. Нагрузочная модель из архитектурного решения CMP-02 остаётся параметрической, без измерений. Следующая стадия проектирования CMP-03; программирование не начато.

## CMP-03 — Source Registry (MVP)
**Трасса:** TZ-M01 → TZ-T01; ADR-FTH-009; источники: [PROV](https://www.w3.org/TR/prov-dm/#term-Derivation), [HTTP](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2). Контракт: `CMP03Request` / `CMP03Result`.

### DFD
```mermaid
flowchart TD
  A["API Gateway"] -->|"SourceHandle"| C["CMP-03 Source Registry"]
  C -->|"compare digest and bytes, write immutable object"| X["ObjectStore"]
  X -->|"bounded result"| C
  C -->|"atomic source/intake/outbox commit"| D[("SourceStore")]
  D -->|"source_id + edition_id"| C
  C -->|"IntakeReceipt or DomainError"| A
```
### UML class (проектный интерфейс)
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class SourceRegistryService {
  +register(CMP03Request request) CMP03Result
 }
 class ObjectStore {
  +applyAuthorized()
 }
 class SourceStore {
  +readScoped()
  +persistReceipt()
 }
 SourceRegistryService --> ObjectStore : invokes
 SourceRegistryService --> SourceStore : scoped persistence
 SourceRegistryService ..> CMP03Request
 SourceRegistryService ..> CMP03Result
```

</details>
### UML sequence
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as API Gateway
 participant C as CMP-03
 participant P as Policy and Audit
 participant X as ObjectStore
 participant D as SourceStore
 A->>C: register request
 C->>P: verify authority and epoch
 alt denied or stale
  C-->>A: typed error, redacted trace
 else permitted
  C->>X: authorize handle, bounded read and hash stable bytes
  X-->>C: compare digest and bytes, write immutable object
  C->>P: recheck dependencies and receipt
  alt gate fails
   C-->>A: BLOCKED or REVIEW_REQUIRED
  else gate passes
   C->>D: atomic source/intake/outbox commit
   D-->>C: durable result or receipt
   C-->>A: IntakeReceipt
  end
 end
```

</details>
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + delivery_key`; основная идентичность: `source_id + edition_id`. Логические PK/FK/кардинальности: SourceVersion:(tenant,source,edition); Intake:(tenant,intake_id) FK version, UNIQUE(tenant,delivery_key).
- Алгоритм: authorize handle, bounded read and hash stable bytes → compare digest and bytes, write immutable object → atomic source/intake/outbox commit.
- Расчёт: SHA256 bytes; streaming time O(B), working memory O(block_size). Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: hash mismatch or changed bytes → CONFLICT, remove staged object if orphaned.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `IntakeReceipt`, привязанный к `source_id + edition_id`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T01; runtime NOT_RUN.

### CMP-03 — детальное проектирование 03.01–03.08 (09.12.2026)

Редакция PROPOSED / REVIEW_REQUIRED. TZ-M01 → TZ-T01, ADR-FTH-009. Существующий CMP03Request содержит ServerContext и SourceHandle, результат IntakeReceipt или DomainError. Размер SourceHandle 1–10485760 bytes, media_type text/plain, text/markdown, application/pdf. Остальные форматы требуют развития контракта, не скрытого расширения. ГОСТ Р 59795-2021 §10.1.2, ГОСТ 19.701-90 §§3–4, ГОСТ 34.201-2020 — структура документа и нотации, формальная проверка OPEN.

<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A[CMP-01] --> B[03.01 Handle gate]
 B --> C[03.02 Staging]
 C --> D[03.03 Integrity]
 D --> E[03.04 Classification]
 E --> F[03.05 Passport]
 F --> G[03.06 Immutable store]
 G --> H[03.07 Registry transaction]
 H --> I[03.08 Receipt and dispatch]
 I --> J[CMP-04]
 B & C & D & E & F & G & H -->|reject| I
```

</details>

#### CMP-03.01 — Допуск источника / ALINA-CMP03-ALG01

**1. Назначение и характеристики:** Проверка мандата и непрозрачного handle до чтения. Владелец CMP-03, трасса TZ-M01/TZ-T01. Вызов на попытку регистрации, при отказе следующий разрешающий шаг не выполняется.

**IDEF0 / ICOM — спецификация границы**
| I | C | O | M |
|---|---|---|---|
| SourceHandle от CMP-01 / job context | scope, epoch, handle TTL, allowed media | AuthorizedHandle в 03.02, отказ в 03.08 | HandleGate, PolicyPort |

**2. Используемая информация**
| Переменная | Тип | Источник/назначение |
|---|---|---|
| ctx | ServerContext | Вход SourceHandle либо локально вычисленный результат HandleGate, не доверять клиентскому контексту |
| handle | SourceHandle | Вход SourceHandle либо локально вычисленный результат HandleGate, не доверять клиентскому контексту |
| decision | PolicyDecision | Вход SourceHandle либо локально вычисленный результат HandleGate, не доверять клиентскому контексту |
| expires_at | instant | Вход SourceHandle либо локально вычисленный результат HandleGate, не доверять клиентскому контексту |
Постоянные: ALG01, типизированные DomainError и enum media из действующего контракта. Условно-постоянные параметры: scope, epoch, handle TTL, allowed media. Неутверждённые численные значения OPEN. Переменные локальны на попытку, персистентные данные tenant-scoped.

**3. Результаты решения:** AuthorizedHandle → 03.02; ошибка → CMP-03.08.
DFD:
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["SourceHandle"] --> B["HandleGate"]
 B -->|scoped operation| C["PolicyPort"]
 C -->|typed result| B
 B -->|AuthorizedHandle| D["03.02"]
 B -->|reject| E["03.08"]
```

</details>

UML Class:
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class HandleGate {
 +execute(SourceHandle input) TypedResult
 }
 class PolicyPort {
 +invoke() TypedResult
 }
 HandleGate --> PolicyPort
 HandleGate ..> SourceHandle
 HandleGate ..> AuthorizedHandle
```

</details>

UML Sequence:
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as HandleGate
 participant C as PolicyPort
 participant D as Next gate
 A->>B: SourceHandle
 B->>C: Проверить контекст
 C-->>B: bounded result
 B->>B: Разрешить handle локальным реестром
 B->>B: Сверить мандат и epoch
 alt gates pass
 B-->>D: AuthorizedHandle
 else rejected
 B-->>A: redacted typed error
 end
```

</details>

UML State:
<details>
<summary><strong>UML State — состояния</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: first gate valid
 Checked --> Bound: second gate valid
 Bound --> Ready: final gate valid
 Received --> Rejected: failure
 Checked --> Rejected: failure
 Bound --> Rejected: failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

Информационная модель: HandleRegistry принадлежит доверенному intake adapter.

**4. Математическое описание:** allow iff trusted ctx ∧ tenant binding ∧ explicit allow ∧ fresh epoch. Handle не URL и не путь от клиента.

**5. Алгоритм решения**
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить контекст"]
 A --> Q{"Контекст доверен?"}
 Q -->|Да| B["Разрешить handle локальным реестром"]
 Q -->|Нет| X["Типизированный отказ"]
 B --> W{"Handle принадлежит tenant?"}
 W -->|Да| C["Сверить мандат и epoch"]
 W -->|Нет| X
 C --> E{"Мандат актуален?"}
 E -->|Да| O[/"AuthorizedHandle"/]
 E -->|Нет| X
 O & X --> T([Конец])
```

</details>

Псевдокод: 1. Проверить контекст, check(Контекст доверен?) else reject → 2. Разрешить handle локальным реестром, check(Handle принадлежит tenant?) else reject → 3. Сверить мандат и epoch, check(Мандат актуален?) else reject. При отказе не выдавать успешную квитанцию, очистка только принадлежащих попытке временных ресурсов; сохранённые shared references не удалять.

Обоснование, альтернативы и сложность: Opaque handle вместо произвольного файлового пути/URL исключает обход выбранного хранилища. O(1) проверка плюс lookup.
Источник: NIST SP 800-162, Abstract (Hu et al.) https://csrc.nist.gov/pubs/sp/800/162/upd2/final.

| ID | Оракул (NOT_RUN) |
|---|---|
| SRC-01-T1 | foreign tenant→DENIED |
| SRC-01-T2 | expired handle→DENIED |
| SRC-01-T3 | unknown handle→DENIED |
| SRC-01-T4 | policy unavailable→BLOCKED |
| SRC-01-T5 | valid→bounded handle |

#### CMP-03.02 — Приём неизменяемого потока / ALINA-CMP03-ALG02

**1. Назначение и характеристики:** Считать один стабильный снимок в ограниченное карантинное хранилище. Владелец CMP-03, трасса TZ-M01/TZ-T01. Вызов на попытку регистрации, при отказе следующий разрешающий шаг не выполняется.

**IDEF0 / ICOM — спецификация границы**
| I | C | O | M |
|---|---|---|---|
| AuthorizedHandle от 03.01 | max 10485760 bytes, block size, deadline, quota, media allowlist | StagedBytes в 03.03, отказ в 03.08 | SourceReader, StagingStore |

**2. Используемая информация**
| Переменная | Тип | Источник/назначение |
|---|---|---|
| stream | bytes iterator | Вход AuthorizedHandle либо локально вычисленный результат SourceReader, не доверять клиентскому контексту |
| n | uint bytes | Вход AuthorizedHandle либо локально вычисленный результат SourceReader, не доверять клиентскому контексту |
| chunk | bytes | Вход AuthorizedHandle либо локально вычисленный результат SourceReader, не доверять клиентскому контексту |
| stage_id | opaque ID | Вход AuthorizedHandle либо локально вычисленный результат SourceReader, не доверять клиентскому контексту |
| deadline | instant | Вход AuthorizedHandle либо локально вычисленный результат SourceReader, не доверять клиентскому контексту |
| source_revision | string | Вход AuthorizedHandle либо локально вычисленный результат SourceReader, не доверять клиентскому контексту |
Постоянные: ALG02, типизированные DomainError и enum media из действующего контракта. Условно-постоянные параметры: max 10485760 bytes, block size, deadline, quota, media allowlist. Неутверждённые численные значения OPEN. Переменные локальны на попытку, персистентные данные tenant-scoped.

**3. Результаты решения:** StagedBytes → 03.03; ошибка → CMP-03.08.
DFD:
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["AuthorizedHandle"] --> B["SourceReader"]
 B -->|scoped operation| C["StagingStore"]
 C -->|typed result| B
 B -->|StagedBytes| D["03.03"]
 B -->|reject| E["03.08"]
```

</details>

UML Class:
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class SourceReader {
 +execute(AuthorizedHandle input) TypedResult
 }
 class StagingStore {
 +invoke() TypedResult
 }
 SourceReader --> StagingStore
 SourceReader ..> AuthorizedHandle
 SourceReader ..> StagedBytes
```

</details>

UML Sequence:
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as SourceReader
 participant C as StagingStore
 participant D as Next gate
 A->>B: AuthorizedHandle
 B->>C: Открыть разрешённый snapshot
 C-->>B: bounded result
 B->>B: Читать порциями с проверкой остатка
 B->>B: Завершить staging и сверить длину
 alt gates pass
 B-->>D: StagedBytes
 else rejected
 B-->>A: redacted typed error
 end
```

</details>

UML State:
<details>
<summary><strong>UML State — состояния</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: first gate valid
 Checked --> Bound: second gate valid
 Bound --> Ready: final gate valid
 Received --> Rejected: failure
 Checked --> Rejected: failure
 Bound --> Rejected: failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

Информационная модель: Stage временный tenant-scoped объект; orphan cleanup только после проверки ownership.

**4. Математическое описание:** n=sum |chunk| ≤ 10485760 и n=size_bytes. При изменении snapshot или сбое rollback staging.

**5. Алгоритм решения**
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Открыть разрешённый snapshot"]
 A --> Q{"Snapshot доступен?"}
 Q -->|Да| B["Читать порциями с проверкой остатка"]
 Q -->|Нет| X["Типизированный отказ"]
 B --> W{"Размер и время допустимы?"}
 W -->|Да| C["Завершить staging и сверить длину"]
 W -->|Нет| X
 C --> E{"EOS и длина совпали?"}
 E -->|Да| O[/"StagedBytes"/]
 E -->|Нет| X
 O & X --> T([Конец])
```

</details>

Псевдокод: 1. Открыть разрешённый snapshot, check(Snapshot доступен?) else reject → 2. Читать порциями с проверкой остатка, check(Размер и время допустимы?) else reject → 3. Завершить staging и сверить длину, check(EOS и длина совпали?) else reject. При отказе не выдавать успешную квитанцию, очистка только принадлежащих попытке временных ресурсов; сохранённые shared references не удалять.

Обоснование, альтернативы и сложность: Streaming вместо полного чтения в память: O(B) time, O(block_size) working memory; диск O(B). Не открывать symlink/произвольный путь.
Источник: RFC 9112 §6.3 (только HTTP framing, не storage) https://www.rfc-editor.org/rfc/rfc9112.html#section-6.3.

| ID | Оракул (NOT_RUN) |
|---|---|
| SRC-02-T1 | zero size→INVALID |
| SRC-02-T2 | over 10 MiB→INVALID |
| SRC-02-T3 | short read→CONFLICT |
| SRC-02-T4 | changed snapshot→CONFLICT |
| SRC-02-T5 | valid EOS→stage |

#### CMP-03.03 — Контроль целостности / ALINA-CMP03-ALG03

**1. Назначение и характеристики:** Проверить ожидаемый SHA-256 по фактическому неизменяемому снимку. Владелец CMP-03, трасса TZ-M01/TZ-T01. Вызов на попытку регистрации, при отказе следующий разрешающий шаг не выполняется.

**IDEF0 / ICOM — спецификация границы**
| I | C | O | M |
|---|---|---|---|
| StagedBytes от 03.02 | SHA-256 FIPS 180-4, exact byte equality, expected digest from handle | VerifiedBlob в 03.04, отказ в 03.08 | DigestVerifier, StagingStore |

**2. Используемая информация**
| Переменная | Тип | Источник/назначение |
|---|---|---|
| expected_sha256 | hex64 | Вход StagedBytes либо локально вычисленный результат DigestVerifier, не доверять клиентскому контексту |
| actual_sha256 | hex64 | Вход StagedBytes либо локально вычисленный результат DigestVerifier, не доверять клиентскому контексту |
| hash_state | opaque | Вход StagedBytes либо локально вычисленный результат DigestVerifier, не доверять клиентскому контексту |
| n | uint | Вход StagedBytes либо локально вычисленный результат DigestVerifier, не доверять клиентскому контексту |
| size_bytes | uint | Вход StagedBytes либо локально вычисленный результат DigestVerifier, не доверять клиентскому контексту |
Постоянные: ALG03, типизированные DomainError и enum media из действующего контракта. Условно-постоянные параметры: SHA-256 FIPS 180-4, exact byte equality, expected digest from handle. Неутверждённые численные значения OPEN. Переменные локальны на попытку, персистентные данные tenant-scoped.

**3. Результаты решения:** VerifiedBlob → 03.04; ошибка → CMP-03.08.
DFD:
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["StagedBytes"] --> B["DigestVerifier"]
 B -->|scoped operation| C["StagingStore"]
 C -->|typed result| B
 B -->|VerifiedBlob| D["03.04"]
 B -->|reject| E["03.08"]
```

</details>

UML Class:
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class DigestVerifier {
 +execute(StagedBytes input) TypedResult
 }
 class StagingStore {
 +invoke() TypedResult
 }
 DigestVerifier --> StagingStore
 DigestVerifier ..> StagedBytes
 DigestVerifier ..> VerifiedBlob
```

</details>

UML Sequence:
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as DigestVerifier
 participant C as StagingStore
 participant D as Next gate
 A->>B: StagedBytes
 B->>C: Инициализировать hash
 C-->>B: bounded result
 B->>B: Обновлять хеш по блокам
 B->>B: Сравнить digest и размер
 alt gates pass
 B-->>D: VerifiedBlob
 else rejected
 B-->>A: redacted typed error
 end
```

</details>

UML State:
<details>
<summary><strong>UML State — состояния</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: first gate valid
 Checked --> Bound: second gate valid
 Bound --> Ready: final gate valid
 Received --> Rejected: failure
 Checked --> Rejected: failure
 Bound --> Rejected: failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

Информационная модель: VerifiedBlob связывает stage_id, digest, size и snapshot revision.

**4. Математическое описание:** d=SHA256(raw bytes), d=d_expected ∧ n=size_bytes. Hash не удостоверяет авторство и не является ACL.

**5. Алгоритм решения**
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Инициализировать hash"]
 A --> Q{"Snapshot закреплён?"}
 Q -->|Да| B["Обновлять хеш по блокам"]
 Q -->|Нет| X["Типизированный отказ"]
 B --> W{"Чтение завершено?"}
 W -->|Да| C["Сравнить digest и размер"]
 W -->|Нет| X
 C --> E{"Digest и размер совпали?"}
 E -->|Да| O[/"VerifiedBlob"/]
 E -->|Нет| X
 O & X --> T([Конец])
```

</details>

Псевдокод: 1. Инициализировать hash, check(Snapshot закреплён?) else reject → 2. Обновлять хеш по блокам, check(Чтение завершено?) else reject → 3. Сравнить digest и размер, check(Digest и размер совпали?) else reject. При отказе не выдавать успешную квитанцию, очистка только принадлежащих попытке временных ресурсов; сохранённые shared references не удалять.

Обоснование, альтернативы и сложность: SHA-256 стандартный библиотечный hash вместо собственного алгоритма или MD5; O(B) time, O(1) hash state.
Источник: NIST FIPS 180-4, SHA-256 https://csrc.nist.gov/pubs/fips/180-4/upd1/final.

| ID | Оракул (NOT_RUN) |
|---|---|
| SRC-03-T1 | changed byte→CONFLICT |
| SRC-03-T2 | wrong digest→CONFLICT |
| SRC-03-T3 | wrong size→CONFLICT |
| SRC-03-T4 | read error→BLOCKED |
| SRC-03-T5 | matching digest→verified |

#### CMP-03.04 — Классификация и карантин / ALINA-CMP03-ALG04

**1. Назначение и характеристики:** Проверить допустимый формат и метки доступа, не исполняя содержимое. Владелец CMP-03, трасса TZ-M01/TZ-T01. Вызов на попытку регистрации, при отказе следующий разрешающий шаг не выполняется.

**IDEF0 / ICOM — спецификация границы**
| I | C | O | M |
|---|---|---|---|
| VerifiedBlob от 03.03 + authoritative catalog | PDF/TXT/MD allowed, security scan profile, classification policy, quarantine isolation | ClassifiedBlob в 03.05 или quarantine, отказ в 03.08 | SourceSafetyGate, MediaInspector |

**2. Используемая информация**
| Переменная | Тип | Источник/назначение |
|---|---|---|
| media_declared | enum | Вход VerifiedBlob либо локально вычисленный результат SourceSafetyGate, не доверять клиентскому контексту |
| media_observed | enum | Вход VerifiedBlob либо локально вычисленный результат SourceSafetyGate, не доверять клиентскому контексту |
| classification | string | Вход VerifiedBlob либо локально вычисленный результат SourceSafetyGate, не доверять клиентскому контексту |
| license_ref | string/unknown | Вход VerifiedBlob либо локально вычисленный результат SourceSafetyGate, не доверять клиентскому контексту |
| scan_result | enum | Вход VerifiedBlob либо локально вычисленный результат SourceSafetyGate, не доверять клиентскому контексту |
| stage_id | string | Вход VerifiedBlob либо локально вычисленный результат SourceSafetyGate, не доверять клиентскому контексту |
Постоянные: ALG04, типизированные DomainError и enum media из действующего контракта. Условно-постоянные параметры: PDF/TXT/MD allowed, security scan profile, classification policy, quarantine isolation. Неутверждённые численные значения OPEN. Переменные локальны на попытку, персистентные данные tenant-scoped.

**3. Результаты решения:** ClassifiedBlob → 03.05 или quarantine; ошибка → CMP-03.08.
DFD:
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["VerifiedBlob"] --> B["SourceSafetyGate"]
 B -->|scoped operation| C["MediaInspector"]
 C -->|typed result| B
 B -->|ClassifiedBlob| D["03.05 или quarantine"]
 B -->|reject| E["03.08"]
```

</details>

UML Class:
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class SourceSafetyGate {
 +execute(VerifiedBlob input) TypedResult
 }
 class MediaInspector {
 +invoke() TypedResult
 }
 SourceSafetyGate --> MediaInspector
 SourceSafetyGate ..> VerifiedBlob
 SourceSafetyGate ..> ClassifiedBlob
```

</details>

UML Sequence:
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as SourceSafetyGate
 participant C as MediaInspector
 participant D as Next gate
 A->>B: VerifiedBlob
 B->>C: Проверить сигнатуру и формат
 C-->>B: bounded result
 B->>B: Получить доверенные метки и права
 B->>B: Проверить статус карантина
 alt gates pass
 B-->>D: ClassifiedBlob
 else rejected
 B-->>A: redacted typed error
 end
```

</details>

UML State:
<details>
<summary><strong>UML State — состояния</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: first gate valid
 Checked --> Bound: second gate valid
 Bound --> Ready: final gate valid
 Received --> Rejected: failure
 Checked --> Rejected: failure
 Bound --> Rejected: failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

Информационная модель: Quarantine record tenant/stage/reason; не индексируется и не выдаётся агенту.

**4. Математическое описание:** eligible=media_allowed ∧ metadata_authoritative ∧ scan_gate_pass. Unknown ⇒ REVIEW_REQUIRED/BLOCKED. Формат не доказывает безопасность.

**5. Алгоритм решения**
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить сигнатуру и формат"]
 A --> Q{"Формат допустим?"}
 Q -->|Да| B["Получить доверенные метки и права"]
 Q -->|Нет| X["Типизированный отказ"]
 B --> W{"Метки и права подтверждены?"}
 W -->|Да| C["Проверить статус карантина"]
 W -->|Нет| X
 C --> E{"Безопасность подтверждена для передачи?"}
 E -->|Да| O[/"ClassifiedBlob"/]
 E -->|Нет| X
 O & X --> T([Конец])
```

</details>

Псевдокод: 1. Проверить сигнатуру и формат, check(Формат допустим?) else reject → 2. Получить доверенные метки и права, check(Метки и права подтверждены?) else reject → 3. Проверить статус карантина, check(Безопасность подтверждена для передачи?) else reject. При отказе не выдавать успешную квитанцию, очистка только принадлежащих попытке временных ресурсов; сохранённые shared references не удалять.

Обоснование, альтернативы и сложность: Раздельная проверка формата и sandbox parser в CMP-04; не исполнять PDF scripts. O(B) bounded scan, сложность антивируса измеряется отдельно.
Источник: NIST SP 800-162 Abstract https://csrc.nist.gov/pubs/sp/800/162/upd2/final ; security gate — проект ALINA.

| ID | Оракул (NOT_RUN) |
|---|---|
| SRC-04-T1 | media mismatch→INVALID |
| SRC-04-T2 | unknown classification→REVIEW_REQUIRED |
| SRC-04-T3 | scan unavailable→BLOCKED |
| SRC-04-T4 | unsafe content→quarantine |
| SRC-04-T5 | valid labels and gate→classified |

#### CMP-03.05 — Паспортизация и provenance / ALINA-CMP03-ALG05

**1. Назначение и характеристики:** Связать идентичность источника, редакцию, digest, происхождение и метки. Владелец CMP-03, трасса TZ-M01/TZ-T01. Вызов на попытку регистрации, при отказе следующий разрешающий шаг не выполняется.

**IDEF0 / ICOM — спецификация границы**
| I | C | O | M |
|---|---|---|---|
| ClassifiedBlob от 03.04 + catalog | immutable version semantics, provenance, audit trace, no automatic trust | SourcePassportCandidate в 03.06, отказ в 03.08 | PassportBuilder, MetadataRepository |

**2. Используемая информация**
| Переменная | Тип | Источник/назначение |
|---|---|---|
| source_id | opaque ID | Вход ClassifiedBlob либо локально вычисленный результат PassportBuilder, не доверять клиентскому контексту |
| edition_id | opaque ID | Вход ClassifiedBlob либо локально вычисленный результат PassportBuilder, не доверять клиентскому контексту |
| sha256 | hex64 | Вход ClassifiedBlob либо локально вычисленный результат PassportBuilder, не доверять клиентскому контексту |
| classification | string | Вход ClassifiedBlob либо локально вычисленный результат PassportBuilder, не доверять клиентскому контексту |
| policy_revision | string | Вход ClassifiedBlob либо локально вычисленный результат PassportBuilder, не доверять клиентскому контексту |
| origin_ref | string | Вход ClassifiedBlob либо локально вычисленный результат PassportBuilder, не доверять клиентскому контексту |
| license_ref | string | Вход ClassifiedBlob либо локально вычисленный результат PassportBuilder, не доверять клиентскому контексту |
Постоянные: ALG05, типизированные DomainError и enum media из действующего контракта. Условно-постоянные параметры: immutable version semantics, provenance, audit trace, no automatic trust. Неутверждённые численные значения OPEN. Переменные локальны на попытку, персистентные данные tenant-scoped.

**3. Результаты решения:** SourcePassportCandidate → 03.06; ошибка → CMP-03.08.
DFD:
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["ClassifiedBlob"] --> B["PassportBuilder"]
 B -->|scoped operation| C["MetadataRepository"]
 C -->|typed result| B
 B -->|SourcePassportCandidate| D["03.06"]
 B -->|reject| E["03.08"]
```

</details>

UML Class:
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class PassportBuilder {
 +execute(ClassifiedBlob input) TypedResult
 }
 class MetadataRepository {
 +invoke() TypedResult
 }
 PassportBuilder --> MetadataRepository
 PassportBuilder ..> ClassifiedBlob
 PassportBuilder ..> SourcePassportCandidate
```

</details>

UML Sequence:
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as PassportBuilder
 participant C as MetadataRepository
 participant D as Next gate
 A->>B: ClassifiedBlob
 B->>C: Получить identity и origin
 C-->>B: bounded result
 B->>B: Связать версию с digest
 B->>B: Сформировать паспорт кандидата
 alt gates pass
 B-->>D: SourcePassportCandidate
 else rejected
 B-->>A: redacted typed error
 end
```

</details>

UML State:
<details>
<summary><strong>UML State — состояния</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: first gate valid
 Checked --> Bound: second gate valid
 Bound --> Ready: final gate valid
 Received --> Rejected: failure
 Checked --> Rejected: failure
 Bound --> Rejected: failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

Информационная модель: SourceVersionRef существующей схемы; расширенный паспорт кандидат, не изменение схемы.

**4. Математическое описание:** identity=(tenant,source_id,edition_id); immutable digest per identity. Одинаковый digest не доказывает одинаковое происхождение.

**5. Алгоритм решения**
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Получить identity и origin"]
 A --> Q{"Источник определён?"}
 Q -->|Да| B["Связать версию с digest"]
 Q -->|Нет| X["Типизированный отказ"]
 B --> W{"Версия не конфликтует?"}
 W -->|Да| C["Сформировать паспорт кандидата"]
 W -->|Нет| X
 C --> E{"Обязательные метки заполнены?"}
 E -->|Да| O[/"SourcePassportCandidate"/]
 E -->|Нет| X
 O & X --> T([Конец])
```

</details>

Псевдокод: 1. Получить identity и origin, check(Источник определён?) else reject → 2. Связать версию с digest, check(Версия не конфликтует?) else reject → 3. Сформировать паспорт кандидата, check(Обязательные метки заполнены?) else reject. При отказе не выдавать успешную квитанцию, очистка только принадлежащих попытке временных ресурсов; сохранённые shared references не удалять.

Обоснование, альтернативы и сложность: Раздельные source/edition вместо hash как единственного ID: сохраняется история и лицензия. O(m) metadata validation.
Источник: Luc Moreau, Paolo Missier (eds.), W3C PROV-DM §5.1 https://www.w3.org/TR/prov-dm/.

| ID | Оракул (NOT_RUN) |
|---|---|
| SRC-05-T1 | same hash different source→distinct logical provenance |
| SRC-05-T2 | same edition different hash→CONFLICT |
| SRC-05-T3 | missing origin→REVIEW_REQUIRED |
| SRC-05-T4 | foreign metadata→DENIED |
| SRC-05-T5 | valid→passport candidate |

#### CMP-03.06 — Неизменяемое хранение и дедупликация / ALINA-CMP03-ALG06

**1. Назначение и характеристики:** Сохранить проверенный объект без перезаписи и без расширения ACL. Владелец CMP-03, трасса TZ-M01/TZ-T01. Вызов на попытку регистрации, при отказе следующий разрешающий шаг не выполняется.

**IDEF0 / ICOM — спецификация границы**
| I | C | O | M |
|---|---|---|---|
| SourcePassportCandidate от 03.05 + staged bytes | tenant isolation, create-if-absent, digest/byte verification, durability | StoredObjectRef в 03.07, отказ в 03.08 | ImmutableWriter, ObjectStore |

**2. Используемая информация**
| Переменная | Тип | Источник/назначение |
|---|---|---|
| object_id | string | Вход SourcePassportCandidate либо локально вычисленный результат ImmutableWriter, не доверять клиентскому контексту |
| sha256 | hex64 | Вход SourcePassportCandidate либо локально вычисленный результат ImmutableWriter, не доверять клиентскому контексту |
| size_bytes | uint | Вход SourcePassportCandidate либо локально вычисленный результат ImmutableWriter, не доверять клиентскому контексту |
| existing_ref | string/none | Вход SourcePassportCandidate либо локально вычисленный результат ImmutableWriter, не доверять клиентскому контексту |
| write_receipt | string | Вход SourcePassportCandidate либо локально вычисленный результат ImmutableWriter, не доверять клиентскому контексту |
| tenant_id | string | Вход SourcePassportCandidate либо локально вычисленный результат ImmutableWriter, не доверять клиентскому контексту |
Постоянные: ALG06, типизированные DomainError и enum media из действующего контракта. Условно-постоянные параметры: tenant isolation, create-if-absent, digest/byte verification, durability. Неутверждённые численные значения OPEN. Переменные локальны на попытку, персистентные данные tenant-scoped.

**3. Результаты решения:** StoredObjectRef → 03.07; ошибка → CMP-03.08.
DFD:
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["SourcePassportCandidate"] --> B["ImmutableWriter"]
 B -->|scoped operation| C["ObjectStore"]
 C -->|typed result| B
 B -->|StoredObjectRef| D["03.07"]
 B -->|reject| E["03.08"]
```

</details>

UML Class:
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ImmutableWriter {
 +execute(SourcePassportCandidate input) TypedResult
 }
 class ObjectStore {
 +invoke() TypedResult
 }
 ImmutableWriter --> ObjectStore
 ImmutableWriter ..> SourcePassportCandidate
 ImmutableWriter ..> StoredObjectRef
```

</details>

UML Sequence:
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as ImmutableWriter
 participant C as ObjectStore
 participant D as Next gate
 A->>B: SourcePassportCandidate
 B->>C: Найти tenant-scoped объект
 C-->>B: bounded result
 B->>B: Проверить совпадение или создать
 B->>B: Проверить durable write receipt
 alt gates pass
 B-->>D: StoredObjectRef
 else rejected
 B-->>A: redacted typed error
 end
```

</details>

UML State:
<details>
<summary><strong>UML State — состояния</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: first gate valid
 Checked --> Bound: second gate valid
 Bound --> Ready: final gate valid
 Received --> Rejected: failure
 Checked --> Rejected: failure
 Bound --> Rejected: failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

Информационная модель: ObjectRef PK tenant/object_id, source editions reference object; object immutable.

**4. Математическое описание:** same bytes may reuse physical object within tenant only; logical SourceVersion independent. Collision or mismatch ⇒ CONFLICT.

**5. Алгоритм решения**
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Найти tenant-scoped объект"]
 A --> Q{"Lookup разрешён?"}
 Q -->|Да| B["Проверить совпадение или создать"]
 Q -->|Нет| X["Типизированный отказ"]
 B --> W{"Объект совпадает по байтам?"}
 W -->|Да| C["Проверить durable write receipt"]
 W -->|Нет| X
 C --> E{"Durable write подтверждён?"}
 E -->|Да| O[/"StoredObjectRef"/]
 E -->|Нет| X
 O & X --> T([Конец])
```

</details>

Псевдокод: 1. Найти tenant-scoped объект, check(Lookup разрешён?) else reject → 2. Проверить совпадение или создать, check(Объект совпадает по байтам?) else reject → 3. Проверить durable write receipt, check(Durable write подтверждён?) else reject. При отказе не выдавать успешную квитанцию, очистка только принадлежащих попытке временных ресурсов; сохранённые shared references не удалять.

Обоснование, альтернативы и сложность: Content-addressed storage с проверкой байтов вместо overwrite; межтенантная дедупликация запрещена до ADR. O(B) compare/write, lookup зависит от индекса.
Источник: John Kunze, Justin Littman, Liz Madden, John Scancella, Chris Adams, RFC 8493 §2.1.3 https://www.rfc-editor.org/rfc/rfc8493.html#section-2.1.3.

| ID | Оракул (NOT_RUN) |
|---|---|
| SRC-06-T1 | same bytes→reuse within tenant |
| SRC-06-T2 | same digest different bytes→CONFLICT |
| SRC-06-T3 | cross tenant→no reuse |
| SRC-06-T4 | write failed→BLOCKED |
| SRC-06-T5 | durable object→ref |

#### CMP-03.07 — Транзакционная регистрация и outbox / ALINA-CMP03-ALG07

**1. Назначение и характеристики:** Атомарно зарегистрировать версию, intake и событие дальнейшей обработки. Владелец CMP-03, трасса TZ-M01/TZ-T01. Вызов на попытку регистрации, при отказе следующий разрешающий шаг не выполняется.

**IDEF0 / ICOM — спецификация границы**
| I | C | O | M |
|---|---|---|---|
| StoredObjectRef от 03.06 + passport candidate | UNIQUE tenant/delivery_key, FK version, atomic source/intake/outbox, epoch guard | IntakeReceipt в 03.08, отказ в 03.08 | RegistryTransaction, SourceStore |

**2. Используемая информация**
| Переменная | Тип | Источник/назначение |
|---|---|---|
| delivery_key | string | Вход StoredObjectRef либо локально вычисленный результат RegistryTransaction, не доверять клиентскому контексту |
| source_id | string | Вход StoredObjectRef либо локально вычисленный результат RegistryTransaction, не доверять клиентскому контексту |
| edition_id | string | Вход StoredObjectRef либо локально вычисленный результат RegistryTransaction, не доверять клиентскому контексту |
| intake_id | string | Вход StoredObjectRef либо локально вычисленный результат RegistryTransaction, не доверять клиентскому контексту |
| object_ref | string | Вход StoredObjectRef либо локально вычисленный результат RegistryTransaction, не доверять клиентскому контексту |
| audit_id | string | Вход StoredObjectRef либо локально вычисленный результат RegistryTransaction, не доверять клиентскому контексту |
| attempt | uint | Вход StoredObjectRef либо локально вычисленный результат RegistryTransaction, не доверять клиентскому контексту |
Постоянные: ALG07, типизированные DomainError и enum media из действующего контракта. Условно-постоянные параметры: UNIQUE tenant/delivery_key, FK version, atomic source/intake/outbox, epoch guard. Неутверждённые численные значения OPEN. Переменные локальны на попытку, персистентные данные tenant-scoped.

**3. Результаты решения:** IntakeReceipt → 03.08; ошибка → CMP-03.08.
DFD:
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["StoredObjectRef"] --> B["RegistryTransaction"]
 B -->|scoped operation| C["SourceStore"]
 C -->|typed result| B
 B -->|IntakeReceipt| D["03.08"]
 B -->|reject| E["03.08"]
```

</details>

UML Class:
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class RegistryTransaction {
 +execute(StoredObjectRef input) TypedResult
 }
 class SourceStore {
 +invoke() TypedResult
 }
 RegistryTransaction --> SourceStore
 RegistryTransaction ..> StoredObjectRef
 RegistryTransaction ..> IntakeReceipt
```

</details>

UML Sequence:
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as RegistryTransaction
 participant C as SourceStore
 participant D as Next gate
 A->>B: StoredObjectRef
 B->>C: Начать scoped transaction
 C-->>B: bounded result
 B->>B: Проверить key и fingerprint
 B->>B: Зафиксировать source/intake/outbox
 alt gates pass
 B-->>D: IntakeReceipt
 else rejected
 B-->>A: redacted typed error
 end
```

</details>

UML State:
<details>
<summary><strong>UML State — состояния</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: first gate valid
 Checked --> Bound: second gate valid
 Bound --> Ready: final gate valid
 Received --> Rejected: failure
 Checked --> Rejected: failure
 Bound --> Rejected: failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

Информационная модель: Intake PK tenant/intake_id; UNIQUE tenant/delivery_key; FK version; outbox unique event_id.

**4. Математическое описание:** count(tenant,key)≤1, success⇒committed source∧intake∧outbox∧receipt. Same key+same binding→same receipt, изменённый binding→CONFLICT.

**5. Алгоритм решения**
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Начать scoped transaction"]
 A --> Q{"Policy guard актуален?"}
 Q -->|Да| B["Проверить key и fingerprint"]
 Q -->|Нет| X["Типизированный отказ"]
 B --> W{"Нет конфликта ключа?"}
 W -->|Да| C["Зафиксировать source/intake/outbox"]
 W -->|Нет| X
 C --> E{"Commit и receipt подтверждены?"}
 E -->|Да| O[/"IntakeReceipt"/]
 E -->|Нет| X
 O & X --> T([Конец])
```

</details>

Псевдокод: 1. Начать scoped transaction, check(Policy guard актуален?) else reject → 2. Проверить key и fingerprint, check(Нет конфликта ключа?) else reject → 3. Зафиксировать source/intake/outbox, check(Commit и receipt подтверждены?) else reject. При отказе не выдавать успешную квитанцию, очистка только принадлежащих попытке временных ресурсов; сохранённые shared references не удалять.

Обоснование, альтернативы и сложность: Transactional outbox вместо dispatch до commit; доставка at-least-once и consumer dedup, не exactly once. O(log N) indexed lookup плюс I/O.
Источник: Roy T. Fielding, Mark Nottingham, Julian Reschke, RFC 9110 §9.2.2 https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2.

| ID | Оракул (NOT_RUN) |
|---|---|
| SRC-07-T1 | parallel same key→one intake |
| SRC-07-T2 | same key different binding→CONFLICT |
| SRC-07-T3 | outbox failure→no false success |
| SRC-07-T4 | uncertain commit→retry scoped |
| SRC-07-T5 | revoke before commit→BLOCKED |

#### CMP-03.08 — Квитанция, передача и аудит / ALINA-CMP03-ALG08

**1. Назначение и характеристики:** Выдать зарегистрированный результат и разрешить запуск CMP-04 только по committed outbox. Владелец CMP-03, трасса TZ-M01/TZ-T01. Вызов на попытку регистрации, при отказе следующий разрешающий шаг не выполняется.

**IDEF0 / ICOM — спецификация границы**
| I | C | O | M |
|---|---|---|---|
| IntakeReceipt от 03.07 или отказ 03.01–07 | durable receipt, current policy, consumer dedup, safe cleanup | CMP03Result в CMP-01/CMP-04/CMP-17, отказ в 03.08 | IntakeReleaseGate, AuditPort |

**2. Используемая информация**
| Переменная | Тип | Источник/назначение |
|---|---|---|
| receipt | IntakeReceipt | Вход IntakeReceipt либо локально вычисленный результат IntakeReleaseGate, не доверять клиентскому контексту |
| event_id | string | Вход IntakeReceipt либо локально вычисленный результат IntakeReleaseGate, не доверять клиентскому контексту |
| trace_id | string | Вход IntakeReceipt либо локально вычисленный результат IntakeReleaseGate, не доверять клиентскому контексту |
| epoch | uint | Вход IntakeReceipt либо локально вычисленный результат IntakeReleaseGate, не доверять клиентскому контексту |
| dispatch_state | enum | Вход IntakeReceipt либо локально вычисленный результат IntakeReleaseGate, не доверять клиентскому контексту |
| cleanup_ref | string/none | Вход IntakeReceipt либо локально вычисленный результат IntakeReleaseGate, не доверять клиентскому контексту |
Постоянные: ALG08, типизированные DomainError и enum media из действующего контракта. Условно-постоянные параметры: durable receipt, current policy, consumer dedup, safe cleanup. Неутверждённые численные значения OPEN. Переменные локальны на попытку, персистентные данные tenant-scoped.

**3. Результаты решения:** CMP03Result → CMP-01/CMP-04/CMP-17; ошибка → CMP-03.08.
DFD:
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["IntakeReceipt"] --> B["IntakeReleaseGate"]
 B -->|scoped operation| C["AuditPort"]
 C -->|typed result| B
 B -->|CMP03Result| D["CMP-01/CMP-04/CMP-17"]
 B -->|reject| E["03.08"]
```

</details>

UML Class:
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class IntakeReleaseGate {
 +execute(IntakeReceipt input) TypedResult
 }
 class AuditPort {
 +invoke() TypedResult
 }
 IntakeReleaseGate --> AuditPort
 IntakeReleaseGate ..> IntakeReceipt
 IntakeReleaseGate ..> CMP03Result
```

</details>

UML Sequence:
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as IntakeReleaseGate
 participant C as AuditPort
 participant D as Next gate
 A->>B: IntakeReceipt
 B->>C: Проверить квитанцию
 C-->>B: bounded result
 B->>B: Проверить текущий мандат
 B->>B: Передать результат и сигнал outbox
 alt gates pass
 B-->>D: CMP03Result
 else rejected
 B-->>A: redacted typed error
 end
```

</details>

UML State:
<details>
<summary><strong>UML State — состояния</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: first gate valid
 Checked --> Bound: second gate valid
 Bound --> Ready: final gate valid
 Received --> Rejected: failure
 Checked --> Rejected: failure
 Bound --> Rejected: failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

Информационная модель: CMP-17 audit; CMP-04 parse job references source version and event_id.

**4. Математическое описание:** dispatch⇒committed event∧current permission; duplicate event no duplicate logical parse job. Revoke blocks processing and output.

**5. Алгоритм решения**
<details>
<summary><strong>Функциональная схема / алгоритм</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить квитанцию"]
 A --> Q{"Receipt привязана к версии?"}
 Q -->|Да| B["Проверить текущий мандат"]
 Q -->|Нет| X["Типизированный отказ"]
 B --> W{"Epoch актуален?"}
 W -->|Да| C["Передать результат и сигнал outbox"]
 W -->|Нет| X
 C --> E{"Событие committed и scoped?"}
 E -->|Да| O[/"CMP03Result"/]
 E -->|Нет| X
 O & X --> T([Конец])
```

</details>

Псевдокод: 1. Проверить квитанцию, check(Receipt привязана к версии?) else reject → 2. Проверить текущий мандат, check(Epoch актуален?) else reject → 3. Передать результат и сигнал outbox, check(Событие committed и scoped?) else reject. При отказе не выдавать успешную квитанцию, очистка только принадлежащих попытке временных ресурсов; сохранённые shared references не удалять.

Обоснование, альтернативы и сложность: Consumer dedup и periodic reconciliation вместо ненадёжного fire-and-forget; cleanup только orphan после сверки ссылок. O(1) checks + I/O.
Источник: W3C PROV-DM §5.1 https://www.w3.org/TR/prov-dm/ ; RFC 9110 §9.2.2 https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2.

| ID | Оракул (NOT_RUN) |
|---|---|
| SRC-08-T1 | missing receipt→BLOCKED |
| SRC-08-T2 | revoked→DENIED |
| SRC-08-T3 | duplicate event→same logical parse |
| SRC-08-T4 | disconnect→durable intake remains |
| SRC-08-T5 | valid receipt→typed result |

### CMP-03 — ERD и сквозные интерфейсы
<details>
<summary><strong>ERD — модель данных</strong> — раскрыть схему</summary>

```mermaid
erDiagram
 TENANT ||--o{ SOURCE : owns
 SOURCE ||--o{ SOURCE_VERSION : editions
 OBJECT_REF ||--o{ SOURCE_VERSION : stores
 SOURCE_VERSION ||--o{ INTAKE : registered
 INTAKE ||--|| OUTBOX_EVENT : produces
 INTAKE ||--|| ADMISSION_RECEIPT : proves
 TENANT ||--o{ QUARANTINE : isolates
```

</details>

PK SourceVersion(tenant_id,source_id,edition_id), ObjectRef(tenant_id,object_id), Intake(tenant_id,intake_id), UNIQUE Intake(tenant_id,delivery_key). FK всех связей включает tenant; digest не глобальный ID. Объект durable до commit metadata, сирота после rollback возможна, reconciliation не удаляет объект с действующими ссылками. Quarantine отдельная зона, запрещён retrieval. Неизменяемость означает отсутствие overwrite, а не запрет законно согласованного retention/deletion.

| Граница | DTO | Ограничение |
|---|---|---|
| CMP-01 → 03.01 | CMP03Request | авторизованный handle, не путь |
| 03.01 → 03.02 | AuthorizedHandle | tenant/snapshot/expiry |
| 03.02 → 03.03 | StagedBytes | stable bounded bytes |
| 03.03 → 03.04 | VerifiedBlob | hash и длина |
| 03.04 → 03.05 | ClassifiedBlob | authoritative labels |
| 03.05 → 03.06 | SourcePassportCandidate | immutable source version |
| 03.06 → 03.07 | StoredObjectRef | durable proof |
| 03.07 → 03.08 | IntakeReceipt | committed transaction |
| 03.08 → CMP-04 | committed outbox | consumer reauthorization/dedup |
| 03.08 → CMP-01 | CMP03Result | typed receipt/error |
| 03.08 → CMP-17 | redacted event | no raw source |

UI: реестр источников, карточка версии/происхождения, статус проверки/карантина, прогресс регистрации, идентификатор трассы; чужие источники не выдаются через список и счётчики. Загрузка создаёт opaque handle, не URL; конкретный публичный endpoint, upload protocol и large-file support требуют ADR. Контракт расширенного паспорта, mapping IntakeReceipt, atomic epoch guard, scan/quarantine, retention и object-store backend — OPEN.

Матрица: 8/8 подблоков имеют проектные описания ICOM, DFD/UML, алгоритм, параметры, сложность, тесты и общую ERD. 40 оракулов NOT_RUN; не acceptance. Mermaid проверен статически на отсутствие semicolon в sequence messages; визуальная проверка и ГОСТ-листы OPEN. Программирование не начато.

## CMP-04 — Parser (MVP)
**Трасса:** TZ-M02, TZ-M14 → TZ-T02, TZ-T14; ADR-FTH-004; источники: [PROV](https://www.w3.org/TR/prov-dm/#term-Derivation), [OWASP](https://genai.owasp.org/llmrisk/llm01-prompt-injection/). Контракт: `CMP04Request` / `CMP04Result`.

### DFD
```mermaid
flowchart TD
  A["Source Registry"] -->|"SourceVersionRef"| C["CMP-04 Parser"]
  C -->|"PDF enumerate page, text/scan OCR, TXT/MD normalize UTF-8"| X["SandboxParser"]
  X -->|"bounded result"| C
  C -->|"write blocks and coverage, report defects"| D[("RepresentationStore")]
  D -->|"source_id + edition_id + parser_revision"| C
  C -->|"ParseResult / TextParseResult or DomainError"| A
```
### UML class (проектный интерфейс)
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ParserService {
  +parse(CMP04Request request) CMP04Result
 }
 class SandboxParser {
  +applyAuthorized()
 }
 class RepresentationStore {
  +readScoped()
  +persistReceipt()
 }
 ParserService --> SandboxParser : invokes
 ParserService --> RepresentationStore : scoped persistence
 ParserService ..> CMP04Request
 ParserService ..> CMP04Result
```

</details>
### UML sequence
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Source Registry
 participant C as CMP-04
 participant P as Policy and Audit
 participant X as SandboxParser
 participant D as RepresentationStore
 A->>C: parse request
 C->>P: verify authority and epoch
 alt denied or stale
  C-->>A: typed error, redacted trace
 else permitted
  C->>X: verify source hash and media, bounded worker
  X-->>C: PDF enumerate page, text/scan OCR, TXT/MD normalize UTF-8
  C->>P: recheck dependencies and receipt
  alt gate fails
   C-->>A: BLOCKED or REVIEW_REQUIRED
  else gate passes
   C->>D: write blocks and coverage, report defects
   D-->>C: durable result or receipt
   C-->>A: ParseResult / TextParseResult
  end
 end
```

</details>
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + source + edition`; основная идентичность: `source_id + edition_id + parser_revision`. Логические PK/FK/кардинальности: Representation:(tenant,source,edition,parser_revision); Block FK representation; page OR byte range not both.
- Алгоритм: verify source hash and media; bounded worker → PDF enumerate page, text/scan OCR; TXT/MD normalize UTF-8 → write blocks and coverage; report defects.
- Расчёт: coverage = addressed pages/expected pages; all expected pages and no blocking defect for COMPLETE. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: missing page → REVIEW_REQUIRED; timeout/invalid media no DONE.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `ParseResult / TextParseResult`, привязанный к `source_id + edition_id + parser_revision`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T02, TZ-T14; runtime NOT_RUN.

### CMP-04 — детализация 04.01–04.09 (09.12.2026)

PROPOSED / REVIEW_REQUIRED. TZ-M02/M14 → TZ-T02/T14, ADR-FTH-004; ГОСТ Р 59795-2021 §10.1.2, ГОСТ 19.701-90 §§3–4, ГОСТ 34.201-2020. Существующие CMP04Request/Result, ParseResult, TextParseResult сохраняются. PDF 1–1000 страниц, TXT/MD не получают фиктивные номера страниц. Размеры источника согласно CMP-03. Внутренние DTO — проектные, не новые публичные API.

<details>
<summary><strong>Декомпозиция CMP-04</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A[CMP-03] --> B[04.01 Source gate]
 B --> C[04.02 Sandbox]
 C --> D{Format}
 D -->|PDF| E[04.03 Page inventory]
 E --> F[04.04 Native text]
 F -->|OCR needed| G[04.05 OCR]
 F --> H[04.06 Layout]
 G --> H
 H --> I[04.08 Blocks and ACL]
 D -->|TXT or MD| J[04.07 Text and offsets]
 I & J --> K[04.09 Coverage and commit]
 K --> L[CMP-05]
 B & C & E & F & G & H & I & J -->|reject| K
```

</details>

#### CMP-04.01 — Авторизация и чтение версии / ALINA-CMP04-ALG01

**1. Назначение:** Проверить версию и права на исходник. На попытку обработки версии; владелец CMP-04, при отказе не передавать разрешающий результат. Трасса TZ-M02/M14, TZ-T02/T14.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| CMP04Request от CMP-03 | immutable revision, policy, source size, deadline | VerifiedSource → 04.02 | SourceGate, CMP-02 / ObjectStore |

**2. Используемая информация**
| Поле | Тип | Источник и назначение |
|---|---|---|
| ctx | ServerContext | Вход CMP04Request или локальный результат SourceGate, привязанный к версии источника |
| source | SourceVersionRef | Вход CMP04Request или локальный результат SourceGate, привязанный к версии источника |
| profile_revision | string | Вход CMP04Request или локальный результат SourceGate, привязанный к версии источника |
| actual_digest | hex64 | Вход CMP04Request или локальный результат SourceGate, привязанный к версии источника |
| epoch | uint | Вход CMP04Request или локальный результат SourceGate, привязанный к версии источника |
Постоянные: ALG01, schema enum и типы ошибок. Условно-постоянные: immutable revision, policy, source size, deadline. Лимиты без утверждённых значений OPEN, не произвольные defaults. Временные данные worker изолированы по tenant/attempt; сохраняются только утверждённые DTO.

**3. Результат:** VerifiedSource → 04.02; отказ или дефект → 04.09, без ложного COMPLETE.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["CMP04Request"] --> B["SourceGate"]
 B -->|bounded call| C["CMP-02 / ObjectStore"]
 C -->|typed result| B
 B -->|VerifiedSource| D["04.02"]
 B -->|defect or reject| E["04.09"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class SourceGate {
 +execute(CMP04Request input) TypedResult
 }
 class Adapter {
 +invoke() TypedResult
 }
 SourceGate --> Adapter
 SourceGate ..> CMP04Request
 SourceGate ..> VerifiedSource
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as SourceGate
 participant C as Adapter
 participant D as Next gate
 A->>B: CMP04Request
 B->>C: resolve source snapshot
 C-->>B: bounded result
 B->>B: authorize read
 B->>B: verify digest
 alt applicable gates pass
 B-->>D: VerifiedSource
 else defect or reject
 B-->>A: typed error or defect
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: input valid
 Checked --> Processed: operation complete
 Processed --> Ready: output validated
 Received --> Rejected: invalid
 Checked --> Rejected: timeout or error
 Processed --> Review: incomplete
 Ready --> [*]
 Rejected --> [*]
 Review --> [*]
```

</details>

**4. Математическое описание:** allow=verified_digest∧current_policy∧tenant_match; O(B) hashing.

**5. Алгоритм решения**
<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["resolve source snapshot"]
 A --> Q{"Snapshot найден?"}
 Q -->|Да| B["authorize read"]
 Q -->|Нет| X["Отказ или дефект"]
 B --> W{"Доступ разрешён?"}
 W -->|Да| C["verify digest"]
 W -->|Нет| X
 C --> E{"Хеш совпадает?"}
 E -->|Да| O[/"VerifiedSource"/]
 E -->|Нет| X
 O & X --> T([Конец])
```

</details>

Псевдокод: 1. resolve source snapshot, check(Snapshot найден?) → 2. authorize read, check(Доступ разрешён?) → 3. verify digest, check(Хеш совпадает?). Fail closed при неверных правах/ресурсах, дефект качества не подменять догадкой. 

**Выбор и альтернативы:** Не читать по клиентскому пути, использовать immutable ref; CMP-03 отвечает за исходник.

**Источник:** W3C PROV-DM §5.1, Luc Moreau, Paolo Missier https://www.w3.org/TR/prov-dm/.

| ID | Оракул (NOT_RUN) |
|---|---|
| PAR-01-T1 | foreign tenant→DENIED |
| PAR-01-T2 | revoked→DENIED |
| PAR-01-T3 | hash mismatch→CONFLICT |
| PAR-01-T4 | missing version→BLOCKED |
| PAR-01-T5 | valid→VerifiedSource |

#### CMP-04.02 — Изолированный запуск и маршрутизация / ALINA-CMP04-ALG02

**1. Назначение:** Выбрать профиль PDF или TXT/MD и запустить ограниченный worker. На попытку обработки версии; владелец CMP-04, при отказе не передавать разрешающий результат. Трасса TZ-M02/M14, TZ-T02/T14.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| VerifiedSource от 04.01 | network deny, read-only snapshot, resource quotas, no scripts, media allowlist | ParseSession → 04.03 or 04.07 | SandboxGate, WorkerSupervisor |

**2. Используемая информация**
| Поле | Тип | Источник и назначение |
|---|---|---|
| media_type | enum | Вход VerifiedSource или локальный результат SandboxGate, привязанный к версии источника |
| worker_id | string | Вход VerifiedSource или локальный результат SandboxGate, привязанный к версии источника |
| cpu_budget | duration | Вход VerifiedSource или локальный результат SandboxGate, привязанный к версии источника |
| mem_budget | bytes | Вход VerifiedSource или локальный результат SandboxGate, привязанный к версии источника |
| deadline | instant | Вход VerifiedSource или локальный результат SandboxGate, привязанный к версии источника |
| profile | string | Вход VerifiedSource или локальный результат SandboxGate, привязанный к версии источника |
Постоянные: ALG02, schema enum и типы ошибок. Условно-постоянные: network deny, read-only snapshot, resource quotas, no scripts, media allowlist. Лимиты без утверждённых значений OPEN, не произвольные defaults. Временные данные worker изолированы по tenant/attempt; сохраняются только утверждённые DTO.

**3. Результат:** ParseSession → 04.03 or 04.07; отказ или дефект → 04.09, без ложного COMPLETE.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["VerifiedSource"] --> B["SandboxGate"]
 B -->|bounded call| C["WorkerSupervisor"]
 C -->|typed result| B
 B -->|ParseSession| D["04.03 or 04.07"]
 B -->|defect or reject| E["04.09"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class SandboxGate {
 +execute(VerifiedSource input) TypedResult
 }
 class Adapter {
 +invoke() TypedResult
 }
 SandboxGate --> Adapter
 SandboxGate ..> VerifiedSource
 SandboxGate ..> ParseSession
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as SandboxGate
 participant C as Adapter
 participant D as Next gate
 A->>B: VerifiedSource
 B->>C: resolve parser profile
 C-->>B: bounded result
 B->>B: allocate sandbox
 B->>B: start bounded worker
 alt applicable gates pass
 B-->>D: ParseSession
 else defect or reject
 B-->>A: typed error or defect
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: input valid
 Checked --> Processed: operation complete
 Processed --> Ready: output validated
 Received --> Rejected: invalid
 Checked --> Rejected: timeout or error
 Processed --> Review: incomplete
 Ready --> [*]
 Rejected --> [*]
 Review --> [*]
```

</details>

**4. Математическое описание:** eligible=allowlist∧sandbox_ready∧budget_available; O(1) control plus startup.

**5. Алгоритм решения**
<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["resolve parser profile"]
 A --> Q{"Формат поддержан?"}
 Q -->|Да| B["allocate sandbox"]
 Q -->|Нет| X["Отказ или дефект"]
 B --> W{"Изоляция готова?"}
 W -->|Да| C["start bounded worker"]
 W -->|Нет| X
 C --> E{"Worker доступен?"}
 E -->|Да| O[/"ParseSession"/]
 E -->|Нет| X
 O & X --> T([Конец])
```

</details>

Псевдокод: 1. resolve parser profile, check(Формат поддержан?) → 2. allocate sandbox, check(Изоляция готова?) → 3. start bounded worker, check(Worker доступен?). Fail closed при неверных правах/ресурсах, дефект качества не подменять догадкой. 

**Выбор и альтернативы:** Изоляция процесса вместо выполнения парсера внутри API; конкретный sandbox ADR OPEN.

**Источник:** OWASP LLM01 prompt injection https://genai.owasp.org/llmrisk/llm01-prompt-injection/ ; sandbox — проектное решение.

| ID | Оракул (NOT_RUN) |
|---|---|
| PAR-02-T1 | unknown media→INVALID |
| PAR-02-T2 | worker unavailable→BLOCKED |
| PAR-02-T3 | network attempt→blocked |
| PAR-02-T4 | timeout→TIMEOUT |
| PAR-02-T5 | valid profile→session |

#### CMP-04.03 — Инвентаризация PDF-страниц / ALINA-CMP04-ALG03

**1. Назначение:** Построить полный набор физических страниц без потери пустых страниц. На попытку обработки версии; владелец CMP-04, при отказе не передавать разрешающий результат. Трасса TZ-M02/M14, TZ-T02/T14.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| ParseSession от 04.02 PDF | 1≤pages_total≤1000, bounded PDF traversal, rotation/crop metadata | PageManifest → 04.04 | PageEnumerator, PDFAdapter |

**2. Используемая информация**
| Поле | Тип | Источник и назначение |
|---|---|---|
| pages_total | uint | Вход ParseSession или локальный результат PageEnumerator, привязанный к версии источника |
| page_index | uint | Вход ParseSession или локальный результат PageEnumerator, привязанный к версии источника |
| page_id | string | Вход ParseSession или локальный результат PageEnumerator, привязанный к версии источника |
| page_bbox | rectangle | Вход ParseSession или локальный результат PageEnumerator, привязанный к версии источника |
| expected | set int | Вход ParseSession или локальный результат PageEnumerator, привязанный к версии источника |
| defects | list code | Вход ParseSession или локальный результат PageEnumerator, привязанный к версии источника |
Постоянные: ALG03, schema enum и типы ошибок. Условно-постоянные: 1≤pages_total≤1000, bounded PDF traversal, rotation/crop metadata. Лимиты без утверждённых значений OPEN, не произвольные defaults. Временные данные worker изолированы по tenant/attempt; сохраняются только утверждённые DTO.

**3. Результат:** PageManifest → 04.04; отказ или дефект → 04.09, без ложного COMPLETE.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["ParseSession"] --> B["PageEnumerator"]
 B -->|bounded call| C["PDFAdapter"]
 C -->|typed result| B
 B -->|PageManifest| D["04.04"]
 B -->|defect or reject| E["04.09"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class PageEnumerator {
 +execute(ParseSession input) TypedResult
 }
 class Adapter {
 +invoke() TypedResult
 }
 PageEnumerator --> Adapter
 PageEnumerator ..> ParseSession
 PageEnumerator ..> PageManifest
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as PageEnumerator
 participant C as Adapter
 participant D as Next gate
 A->>B: ParseSession
 B->>C: enumerate page tree
 C-->>B: bounded result
 B->>B: validate cardinality and dimensions
 B->>B: freeze expected pages
 alt applicable gates pass
 B-->>D: PageManifest
 else defect or reject
 B-->>A: typed error or defect
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: input valid
 Checked --> Processed: operation complete
 Processed --> Ready: output validated
 Received --> Rejected: invalid
 Checked --> Rejected: timeout or error
 Processed --> Review: incomplete
 Ready --> [*]
 Rejected --> [*]
 Review --> [*]
```

</details>

**4. Математическое описание:** expected={1..P}; no duplicate page IDs; O(P) enumeration excluding decoding.

**5. Алгоритм решения**
<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["enumerate page tree"]
 A --> Q{"PDF читаем?"}
 Q -->|Да| B["validate cardinality and dimensions"]
 Q -->|Нет| X["Отказ или дефект"]
 B --> W{"Число страниц допустимо?"}
 W -->|Да| C["freeze expected pages"]
 W -->|Нет| X
 C --> E{"Индексы уникальны?"}
 E -->|Да| O[/"PageManifest"/]
 E -->|Нет| X
 O & X --> T([Конец])
```

</details>

Псевдокод: 1. enumerate page tree, check(PDF читаем?) → 2. validate cardinality and dimensions, check(Число страниц допустимо?) → 3. freeze expected pages, check(Индексы уникальны?). Fail closed при неверных правах/ресурсах, дефект качества не подменять догадкой. 

**Выбор и альтернативы:** Использовать проверенный PDF parser, не regex по бинарному файлу. Скрытые/пустые страницы учитываются; шифрование без разрешения→REVIEW_REQUIRED.

**Источник:** Контракт ParseResult/PageCoverage и проектная модель ALINA; PDF backend ADR OPEN.

| ID | Оракул (NOT_RUN) |
|---|---|
| PAR-03-T1 | 1001 pages→INVALID |
| PAR-03-T2 | duplicate page→REVIEW_REQUIRED |
| PAR-03-T3 | blank page→explicit coverage |
| PAR-03-T4 | corrupt tree→REVIEW_REQUIRED |
| PAR-03-T5 | valid→manifest |

#### CMP-04.04 — Извлечение цифрового текста / ALINA-CMP04-ALG04

**1. Назначение:** Извлечь текст и геометрию PDF, не считать наличие text layer достаточным. На попытку обработки версии; владелец CMP-04, при отказе не передавать разрешающий результат. Трасса TZ-M02/M14, TZ-T02/T14.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| PageManifest от 04.03 | deterministic order profile, block length≤16384, language, coordinate transform | NativeTextCandidates → 04.05 or 04.06 | TextLayerExtractor, PDFAdapter |

**2. Используемая информация**
| Поле | Тип | Источник и назначение |
|---|---|---|
| page | uint | Вход PageManifest или локальный результат TextLayerExtractor, привязанный к версии источника |
| glyphs | list glyph | Вход PageManifest или локальный результат TextLayerExtractor, привязанный к версии источника |
| bbox | rectangle | Вход PageManifest или локальный результат TextLayerExtractor, привязанный к версии источника |
| text | string | Вход PageManifest или локальный результат TextLayerExtractor, привязанный к версии источника |
| quality_flags | set code | Вход PageManifest или локальный результат TextLayerExtractor, привязанный к версии источника |
| order | list ID | Вход PageManifest или локальный результат TextLayerExtractor, привязанный к версии источника |
Постоянные: ALG04, schema enum и типы ошибок. Условно-постоянные: deterministic order profile, block length≤16384, language, coordinate transform. Лимиты без утверждённых значений OPEN, не произвольные defaults. Временные данные worker изолированы по tenant/attempt; сохраняются только утверждённые DTO.

**3. Результат:** NativeTextCandidates → 04.05 or 04.06; отказ или дефект → 04.09, без ложного COMPLETE.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["PageManifest"] --> B["TextLayerExtractor"]
 B -->|bounded call| C["PDFAdapter"]
 C -->|typed result| B
 B -->|NativeTextCandidates| D["04.05 or 04.06"]
 B -->|defect or reject| E["04.09"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class TextLayerExtractor {
 +execute(PageManifest input) TypedResult
 }
 class Adapter {
 +invoke() TypedResult
 }
 TextLayerExtractor --> Adapter
 TextLayerExtractor ..> PageManifest
 TextLayerExtractor ..> NativeTextCandidates
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as TextLayerExtractor
 participant C as Adapter
 participant D as Next gate
 A->>B: PageManifest
 B->>C: extract glyphs
 C-->>B: bounded result
 B->>B: build ordered text candidates
 B->>B: evaluate quality flags
 alt applicable gates pass
 B-->>D: NativeTextCandidates
 else defect or reject
 B-->>A: typed error or defect
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: input valid
 Checked --> Processed: operation complete
 Processed --> Ready: output validated
 Received --> Rejected: invalid
 Checked --> Rejected: timeout or error
 Processed --> Review: incomplete
 Ready --> [*]
 Rejected --> [*]
 Review --> [*]
```

</details>

**4. Математическое описание:** candidate quality flags include empty, invalid mapping, hidden/inconsistent text; no threshold invented. O(G log G) sorting glyphs.

**5. Алгоритм решения**
<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["extract glyphs"]
 A --> Q{"Страница доступна?"}
 Q -->|Да| B["build ordered text candidates"]
 Q -->|Нет| X["Отказ или дефект"]
 B --> W{"Геометрия валидна?"}
 W -->|Да| C["evaluate quality flags"]
 W -->|Нет| X
 C --> E{"Текст пригоден?"}
 E -->|Да| O[/"NativeTextCandidates"/]
 E -->|Нет| X
 O & X --> T([Конец])
```

</details>

Псевдокод: 1. extract glyphs, check(Страница доступна?) → 2. build ordered text candidates, check(Геометрия валидна?) → 3. evaluate quality flags, check(Текст пригоден?). Fail closed при неверных правах/ресурсах, дефект качества не подменять догадкой. Непригодный текст направляется на OCR, а не теряется.

**Выбор и альтернативы:** Цифровой текст предпочтителен OCR при проверяемой геометрии; смешанные страницы требуют региональной маршрутизации.

**Источник:** Ray Smith, An Overview of the Tesseract OCR Engine, 2007 (OCR alternative) https://research.google/pubs/an-overview-of-the-tesseract-ocr-engine/.

| ID | Оракул (NOT_RUN) |
|---|---|
| PAR-04-T1 | native text→candidate |
| PAR-04-T2 | empty layer→OCR route |
| PAR-04-T3 | bad encoding→review |
| PAR-04-T4 | hidden mismatch→review |
| PAR-04-T5 | rotated page→coordinate transform |

#### CMP-04.05 — OCR и контроль качества / ALINA-CMP04-ALG05

**1. Назначение:** Распознать скан локально с координатами и зафиксировать неопределённость. На попытку обработки версии; владелец CMP-04, при отказе не передавать разрешающий результат. Трасса TZ-M02/M14, TZ-T02/T14.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| PageOrRegion от 04.04 OCR route | pixel budget, timeout, profile language, model digest, quality threshold OPEN | OCRCandidates → 04.06 | OCRProcessor, LocalOCREngine |

**2. Используемая информация**
| Поле | Тип | Источник и назначение |
|---|---|---|
| image | bounded raster | Вход PageOrRegion или локальный результат OCRProcessor, привязанный к версии источника |
| dpi | uint | Вход PageOrRegion или локальный результат OCRProcessor, привязанный к версии источника |
| region | bbox | Вход PageOrRegion или локальный результат OCRProcessor, привязанный к версии источника |
| language | string | Вход PageOrRegion или локальный результат OCRProcessor, привязанный к версии источника |
| confidence | float | Вход PageOrRegion или локальный результат OCRProcessor, привязанный к версии источника |
| engine_revision | string | Вход PageOrRegion или локальный результат OCRProcessor, привязанный к версии источника |
| tokens | list | Вход PageOrRegion или локальный результат OCRProcessor, привязанный к версии источника |
Постоянные: ALG05, schema enum и типы ошибок. Условно-постоянные: pixel budget, timeout, profile language, model digest, quality threshold OPEN. Лимиты без утверждённых значений OPEN, не произвольные defaults. Временные данные worker изолированы по tenant/attempt; сохраняются только утверждённые DTO.

**3. Результат:** OCRCandidates → 04.06; отказ или дефект → 04.09, без ложного COMPLETE.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["PageOrRegion"] --> B["OCRProcessor"]
 B -->|bounded call| C["LocalOCREngine"]
 C -->|typed result| B
 B -->|OCRCandidates| D["04.06"]
 B -->|defect or reject| E["04.09"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class OCRProcessor {
 +execute(PageOrRegion input) TypedResult
 }
 class Adapter {
 +invoke() TypedResult
 }
 OCRProcessor --> Adapter
 OCRProcessor ..> PageOrRegion
 OCRProcessor ..> OCRCandidates
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as OCRProcessor
 participant C as Adapter
 participant D as Next gate
 A->>B: PageOrRegion
 B->>C: render bounded region
 C-->>B: bounded result
 B->>B: run local OCR
 B->>B: map tokens to original coordinates
 alt applicable gates pass
 B-->>D: OCRCandidates
 else defect or reject
 B-->>A: typed error or defect
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: input valid
 Checked --> Processed: operation complete
 Processed --> Ready: output validated
 Received --> Rejected: invalid
 Checked --> Rejected: timeout or error
 Processed --> Review: incomplete
 Ready --> [*]
 Rejected --> [*]
 Review --> [*]
```

</details>

**4. Математическое описание:** CER=(S+D+I)/N for N>0 on independent reference, WER analogous; confidence not measured accuracy. O(pixel count)+engine inference cost.

**5. Алгоритм решения**
<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["render bounded region"]
 A --> Q{"Пиксельный бюджет соблюдён?"}
 Q -->|Да| B["run local OCR"]
 Q -->|Нет| X["Отказ или дефект"]
 B --> W{"OCR завершён?"}
 W -->|Да| C["map tokens to original coordinates"]
 W -->|Нет| X
 C --> E{"Результат проверяем?"}
 E -->|Да| O[/"OCRCandidates"/]
 E -->|Нет| X
 O & X --> T([Конец])
```

</details>

Псевдокод: 1. render bounded region, check(Пиксельный бюджет соблюдён?) → 2. run local OCR, check(OCR завершён?) → 3. map tokens to original coordinates, check(Результат проверяем?). Fail closed при неверных правах/ресурсах, дефект качества не подменять догадкой. 

**Выбор и альтернативы:** OCR only for necessary regions, avoids re-recognition of good native text; candidate Tesseract, not approved version.

**Источник:** Ray Smith, An Overview of the Tesseract OCR Engine, ICDAR 2007, architecture https://research.google/pubs/an-overview-of-the-tesseract-ocr-engine/.

| ID | Оракул (NOT_RUN) |
|---|---|
| PAR-05-T1 | scan→OCR candidate |
| PAR-05-T2 | pixel overflow→BLOCKED |
| PAR-05-T3 | timeout→TIMEOUT |
| PAR-05-T4 | low confidence→REVIEW_REQUIRED |
| PAR-05-T5 | mixed page→no duplicate region |

#### CMP-04.06 — Таблицы, рисунки и порядок чтения / ALINA-CMP04-ALG06

**1. Назначение:** Выделить структуру таблиц, рисунков и текста без выдумывания ячеек. На попытку обработки версии; владелец CMP-04, при отказе не передавать разрешающий результат. Трасса TZ-M02/M14, TZ-T02/T14.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| TextAndRegionCandidates от 04.04/05 | deterministic ordering, bounded cells, nonoverlap constraints, profile revision | StructuredCandidates → 04.08 | LayoutAnalyzer, LayoutEngine |

**2. Используемая информация**
| Поле | Тип | Источник и назначение |
|---|---|---|
| regions | list bbox | Вход TextAndRegionCandidates или локальный результат LayoutAnalyzer, привязанный к версии источника |
| cells | list rowcol | Вход TextAndRegionCandidates или локальный результат LayoutAnalyzer, привязанный к версии источника |
| row_span | uint | Вход TextAndRegionCandidates или локальный результат LayoutAnalyzer, привязанный к версии источника |
| col_span | uint | Вход TextAndRegionCandidates или локальный результат LayoutAnalyzer, привязанный к версии источника |
| reading_order | list ID | Вход TextAndRegionCandidates или локальный результат LayoutAnalyzer, привязанный к версии источника |
| defects | list | Вход TextAndRegionCandidates или локальный результат LayoutAnalyzer, привязанный к версии источника |
Постоянные: ALG06, schema enum и типы ошибок. Условно-постоянные: deterministic ordering, bounded cells, nonoverlap constraints, profile revision. Лимиты без утверждённых значений OPEN, не произвольные defaults. Временные данные worker изолированы по tenant/attempt; сохраняются только утверждённые DTO.

**3. Результат:** StructuredCandidates → 04.08; отказ или дефект → 04.09, без ложного COMPLETE.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["TextAndRegionCandidates"] --> B["LayoutAnalyzer"]
 B -->|bounded call| C["LayoutEngine"]
 C -->|typed result| B
 B -->|StructuredCandidates| D["04.08"]
 B -->|defect or reject| E["04.09"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class LayoutAnalyzer {
 +execute(TextAndRegionCandidates input) TypedResult
 }
 class Adapter {
 +invoke() TypedResult
 }
 LayoutAnalyzer --> Adapter
 LayoutAnalyzer ..> TextAndRegionCandidates
 LayoutAnalyzer ..> StructuredCandidates
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as LayoutAnalyzer
 participant C as Adapter
 participant D as Next gate
 A->>B: TextAndRegionCandidates
 B->>C: detect regions
 C-->>B: bounded result
 B->>B: infer table grid and spans
 B->>B: validate order and coordinates
 alt applicable gates pass
 B-->>D: StructuredCandidates
 else defect or reject
 B-->>A: typed error or defect
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: input valid
 Checked --> Processed: operation complete
 Processed --> Ready: output validated
 Received --> Rejected: invalid
 Checked --> Rejected: timeout or error
 Processed --> Review: incomplete
 Ready --> [*]
 Rejected --> [*]
 Review --> [*]
```

</details>

**4. Математическое описание:** cells mapped to row/col ranges; each occupied grid slot at most one logical cell, missing data explicit. O(R log R + C·span) bounded.

**5. Алгоритм решения**
<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["detect regions"]
 A --> Q{"Регионы ограничены?"}
 Q -->|Да| B["infer table grid and spans"]
 Q -->|Нет| X["Отказ или дефект"]
 B --> W{"Структура непротиворечива?"}
 W -->|Да| C["validate order and coordinates"]
 W -->|Нет| X
 C --> E{"Порядок воспроизводим?"}
 E -->|Да| O[/"StructuredCandidates"/]
 E -->|Нет| X
 O & X --> T([Конец])
```

</details>

Псевдокод: 1. detect regions, check(Регионы ограничены?) → 2. infer table grid and spans, check(Структура непротиворечива?) → 3. validate order and coordinates, check(Порядок воспроизводим?). Fail closed при неверных правах/ресурсах, дефект качества не подменять догадкой. 

**Выбор и альтернативы:** Геометрические эвристики для простых таблиц, ML candidate for complex, independent benchmark; no extrapolated values.

**Источник:** Brandon Smock, Rohith Pesala, Robin Abraham, PubTables-1M, CVPR 2022, Abstract https://openaccess.thecvf.com/content/CVPR2022/papers/Smock_PubTables-1M_Towards_Comprehensive_Table_Extraction_From_Unstructured_Documents_CVPR_2022_paper.pdf.

| ID | Оракул (NOT_RUN) |
|---|---|
| PAR-06-T1 | merged cell→span |
| PAR-06-T2 | ambiguous grid→review |
| PAR-06-T3 | figure→FIGURE locator |
| PAR-06-T4 | overlap→defect |
| PAR-06-T5 | reading order stable→pass |

#### CMP-04.07 — TXT/MD и точные локаторы / ALINA-CMP04-ALG07

**1. Назначение:** Разобрать текстовые форматы с точными исходными байтовыми диапазонами. На попытку обработки версии; владелец CMP-04, при отказе не передавать разрешающий результат. Трасса TZ-M02/M14, TZ-T02/T14.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| ParseSession от 04.02 TXT/MD | strict UTF-8, half-open byte intervals, normalized representation separate, max block text 16384 chars | TextContentBlocks → 04.09 | TextDocumentParser, UTF8Decoder |

**2. Используемая информация**
| Поле | Тип | Источник и назначение |
|---|---|---|
| raw | bytes | Вход ParseSession или локальный результат TextDocumentParser, привязанный к версии источника |
| offset_start | uint | Вход ParseSession или локальный результат TextDocumentParser, привязанный к версии источника |
| offset_end | uint | Вход ParseSession или локальный результат TextDocumentParser, привязанный к версии источника |
| text | string | Вход ParseSession или локальный результат TextDocumentParser, привязанный к версии источника |
| fragment_sha256 | hex64 | Вход ParseSession или локальный результат TextDocumentParser, привязанный к версии источника |
| mapping | list range | Вход ParseSession или локальный результат TextDocumentParser, привязанный к версии источника |
Постоянные: ALG07, schema enum и типы ошибок. Условно-постоянные: strict UTF-8, half-open byte intervals, normalized representation separate, max block text 16384 chars. Лимиты без утверждённых значений OPEN, не произвольные defaults. Временные данные worker изолированы по tenant/attempt; сохраняются только утверждённые DTO.

**3. Результат:** TextContentBlocks → 04.09; отказ или дефект → 04.09, без ложного COMPLETE.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["ParseSession"] --> B["TextDocumentParser"]
 B -->|bounded call| C["UTF8Decoder"]
 C -->|typed result| B
 B -->|TextContentBlocks| D["04.09"]
 B -->|defect or reject| E["04.09"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class TextDocumentParser {
 +execute(ParseSession input) TypedResult
 }
 class Adapter {
 +invoke() TypedResult
 }
 TextDocumentParser --> Adapter
 TextDocumentParser ..> ParseSession
 TextDocumentParser ..> TextContentBlocks
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as TextDocumentParser
 participant C as Adapter
 participant D as Next gate
 A->>B: ParseSession
 B->>C: decode strict UTF-8
 C-->>B: bounded result
 B->>B: split at valid boundaries
 B->>B: bind raw byte offsets and digest
 alt applicable gates pass
 B-->>D: TextContentBlocks
 else defect or reject
 B-->>A: typed error or defect
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: input valid
 Checked --> Processed: operation complete
 Processed --> Ready: output validated
 Received --> Rejected: invalid
 Checked --> Rejected: timeout or error
 Processed --> Review: incomplete
 Ready --> [*]
 Rejected --> [*]
 Review --> [*]
```

</details>

**4. Математическое описание:** 0≤start<end≤B; digest=SHA256(raw[start:end]) for this proposed profile, normalization mapping separate; O(B).

**5. Алгоритм решения**
<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["decode strict UTF-8"]
 A --> Q{"UTF-8 допустим?"}
 Q -->|Да| B["split at valid boundaries"]
 Q -->|Нет| X["Отказ или дефект"]
 B --> W{"Границы символов корректны?"}
 W -->|Да| C["bind raw byte offsets and digest"]
 W -->|Нет| X
 C --> E{"Локатор воспроизводим?"}
 E -->|Да| O[/"TextContentBlocks"/]
 E -->|Нет| X
 O & X --> T([Конец])
```

</details>

Псевдокод: 1. decode strict UTF-8, check(UTF-8 допустим?) → 2. split at valid boundaries, check(Границы символов корректны?) → 3. bind raw byte offsets and digest, check(Локатор воспроизводим?). Fail closed при неверных правах/ресурсах, дефект качества не подменять догадкой. 

**Выбор и альтернативы:** Byte offsets instead of normalized char offsets preserves evidence; Markdown parsed as data, no execution or external includes.

**Источник:** Unicode UAX #15, canonical equivalence and offsets https://unicode.org/reports/tr15/.

| ID | Оракул (NOT_RUN) |
|---|---|
| PAR-07-T1 | invalid UTF8→review |
| PAR-07-T2 | multibyte split→reject |
| PAR-07-T3 | CRLF normalized→raw mapping preserved |
| PAR-07-T4 | MD link→no fetch |
| PAR-07-T5 | valid range→exact raw slice |

#### CMP-04.08 — Блоки, ACL и происхождение / ALINA-CMP04-ALG08

**1. Назначение:** Сформировать блоки PDF с точными page/region locator, hash и inherited scope. На попытку обработки версии; владелец CMP-04, при отказе не передавать разрешающий результат. Трасса TZ-M02/M14, TZ-T02/T14.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| StructuredCandidates от 04.06 | source identity, parser revision, no ACL widening, locator grammar candidate | ContentBlocks → 04.09 | BlockAssembler, PolicyAndProvenancePort |

**2. Используемая информация**
| Поле | Тип | Источник и назначение |
|---|---|---|
| block_id | string | Вход StructuredCandidates или локальный результат BlockAssembler, привязанный к версии источника |
| page | uint | Вход StructuredCandidates или локальный результат BlockAssembler, привязанный к версии источника |
| kind | enum | Вход StructuredCandidates или локальный результат BlockAssembler, привязанный к версии источника |
| locator | string | Вход StructuredCandidates или локальный результат BlockAssembler, привязанный к версии источника |
| fragment_sha256 | hex64 | Вход StructuredCandidates или локальный результат BlockAssembler, привязанный к версии источника |
| acl_scope | list string | Вход StructuredCandidates или локальный результат BlockAssembler, привязанный к версии источника |
| source | SourceVersionRef | Вход StructuredCandidates или локальный результат BlockAssembler, привязанный к версии источника |
Постоянные: ALG08, schema enum и типы ошибок. Условно-постоянные: source identity, parser revision, no ACL widening, locator grammar candidate. Лимиты без утверждённых значений OPEN, не произвольные defaults. Временные данные worker изолированы по tenant/attempt; сохраняются только утверждённые DTO.

**3. Результат:** ContentBlocks → 04.09; отказ или дефект → 04.09, без ложного COMPLETE.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["StructuredCandidates"] --> B["BlockAssembler"]
 B -->|bounded call| C["PolicyAndProvenancePort"]
 C -->|typed result| B
 B -->|ContentBlocks| D["04.09"]
 B -->|defect or reject| E["04.09"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class BlockAssembler {
 +execute(StructuredCandidates input) TypedResult
 }
 class Adapter {
 +invoke() TypedResult
 }
 BlockAssembler --> Adapter
 BlockAssembler ..> StructuredCandidates
 BlockAssembler ..> ContentBlocks
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as BlockAssembler
 participant C as Adapter
 participant D as Next gate
 A->>B: StructuredCandidates
 B->>C: construct locator
 C-->>B: bounded result
 B->>B: compute representation digest
 B->>B: bind source and scope
 alt applicable gates pass
 B-->>D: ContentBlocks
 else defect or reject
 B-->>A: typed error or defect
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: input valid
 Checked --> Processed: operation complete
 Processed --> Ready: output validated
 Received --> Rejected: invalid
 Checked --> Rejected: timeout or error
 Processed --> Review: incomplete
 Ready --> [*]
 Rejected --> [*]
 Review --> [*]
```

</details>

**4. Математическое описание:** scope(block)⊆scope(source); digest profile for PDF extracted representation requires ADR, not raw page byte claim. O(total output bytes).

**5. Алгоритм решения**
<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["construct locator"]
 A --> Q{"Локатор допустим?"}
 Q -->|Да| B["compute representation digest"]
 Q -->|Нет| X["Отказ или дефект"]
 B --> W{"Digest воспроизводим?"}
 W -->|Да| C["bind source and scope"]
 W -->|Нет| X
 C --> E{"Scope не расширен?"}
 E -->|Да| O[/"ContentBlocks"/]
 E -->|Нет| X
 O & X --> T([Конец])
```

</details>

Псевдокод: 1. construct locator, check(Локатор допустим?) → 2. compute representation digest, check(Digest воспроизводим?) → 3. bind source and scope, check(Scope не расширен?). Fail closed при неверных правах/ресурсах, дефект качества не подменять догадкой. 

**Выбор и альтернативы:** Versioned locator and digest instead of page number alone; preserve OCR provenance. Exact grammar and coordinate convention open.

**Источник:** Luc Moreau, Paolo Missier, W3C PROV-DM §5.1 https://www.w3.org/TR/prov-dm/.

| ID | Оракул (NOT_RUN) |
|---|---|
| PAR-08-T1 | wrong source→INVALID |
| PAR-08-T2 | page out of range→INVALID |
| PAR-08-T3 | broader scope→DENIED |
| PAR-08-T4 | missing bbox→review |
| PAR-08-T5 | valid block→candidate |

#### CMP-04.09 — Покрытие, сохранение и выдача / ALINA-CMP04-ALG09

**1. Назначение:** Проверить полноту и дефекты, сохранить представление и разрешить downstream только по политике. На попытку обработки версии; владелец CMP-04, при отказе не передавать разрешающий результат. Трасса TZ-M02/M14, TZ-T02/T14.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| BlocksAndCoverage от 04.07/08 | coverage contract, immutable revision, durable receipt, current policy | CMP04Result → CMP-05 / caller | ParseCommitGate, RepresentationStore |

**2. Используемая информация**
| Поле | Тип | Источник и назначение |
|---|---|---|
| pages_total | uint | Вход BlocksAndCoverage или локальный результат ParseCommitGate, привязанный к версии источника |
| covered | set int | Вход BlocksAndCoverage или локальный результат ParseCommitGate, привязанный к версии источника |
| defect_codes | list | Вход BlocksAndCoverage или локальный результат ParseCommitGate, привязанный к версии источника |
| status | enum | Вход BlocksAndCoverage или локальный результат ParseCommitGate, привязанный к версии источника |
| parser_revision | string | Вход BlocksAndCoverage или локальный результат ParseCommitGate, привязанный к версии источника |
| audit_id | string | Вход BlocksAndCoverage или локальный результат ParseCommitGate, привязанный к версии источника |
| epoch | uint | Вход BlocksAndCoverage или локальный результат ParseCommitGate, привязанный к версии источника |
Постоянные: ALG09, schema enum и типы ошибок. Условно-постоянные: coverage contract, immutable revision, durable receipt, current policy. Лимиты без утверждённых значений OPEN, не произвольные defaults. Временные данные worker изолированы по tenant/attempt; сохраняются только утверждённые DTO.

**3. Результат:** CMP04Result → CMP-05 / caller; отказ или дефект → 04.09, без ложного COMPLETE.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["BlocksAndCoverage"] --> B["ParseCommitGate"]
 B -->|bounded call| C["RepresentationStore"]
 C -->|typed result| B
 B -->|CMP04Result| D["CMP-05 / caller"]
 B -->|defect or reject| E["04.09"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ParseCommitGate {
 +execute(BlocksAndCoverage input) TypedResult
 }
 class Adapter {
 +invoke() TypedResult
 }
 ParseCommitGate --> Adapter
 ParseCommitGate ..> BlocksAndCoverage
 ParseCommitGate ..> CMP04Result
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as ParseCommitGate
 participant C as Adapter
 participant D as Next gate
 A->>B: BlocksAndCoverage
 B->>C: validate coverage and blocks
 C-->>B: bounded result
 B->>B: derive status
 B->>B: commit and recheck policy
 alt applicable gates pass
 B-->>D: CMP04Result
 else defect or reject
 B-->>A: typed error or defect
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: input valid
 Checked --> Processed: operation complete
 Processed --> Ready: output validated
 Received --> Rejected: invalid
 Checked --> Rejected: timeout or error
 Processed --> Review: incomplete
 Ready --> [*]
 Rejected --> [*]
 Review --> [*]
```

</details>

**4. Математическое описание:** coverage=|addressed∩expected|/P; COMPLETE iff all pages accounted and no blocking defects; blank pages explicit. TXT/MD uses ranges, not fake pages.

**5. Алгоритм решения**
<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["validate coverage and blocks"]
 A --> Q{"Покрытие согласовано?"}
 Q -->|Да| B["derive status"]
 Q -->|Нет| X["Отказ или дефект"]
 B --> W{"Статус соответствует дефектам?"}
 W -->|Да| C["commit and recheck policy"]
 W -->|Нет| X
 C --> E{"Commit и policy подтверждены?"}
 E -->|Да| O[/"CMP04Result"/]
 E -->|Нет| X
 O & X --> T([Конец])
```

</details>

Псевдокод: 1. validate coverage and blocks, check(Покрытие согласовано?) → 2. derive status, check(Статус соответствует дефектам?) → 3. commit and recheck policy, check(Commit и policy подтверждены?). Fail closed при неверных правах/ресурсах, дефект качества не подменять догадкой. 

**Выбор и альтернативы:** Coverage ledger instead of count of extracted blocks; representation immutable by source+profile/parser revision, uncertain commit retry. O(P+B_out).

**Источник:** W3C PROV-DM §5.1 https://www.w3.org/TR/prov-dm/ ; ParseResult contract.

| ID | Оракул (NOT_RUN) |
|---|---|
| PAR-09-T1 | missing page→REVIEW_REQUIRED |
| PAR-09-T2 | duplicate page→review |
| PAR-09-T3 | blocking defect→review |
| PAR-09-T4 | audit failure→BLOCKED |
| PAR-09-T5 | complete valid→COMPLETE |

### CMP-04 — информационная модель и интерфейсы
<details>
<summary><strong>ERD</strong> — раскрыть схему</summary>

```mermaid
erDiagram
 SOURCE_VERSION ||--o{ REPRESENTATION : parsed
 REPRESENTATION ||--o{ PAGE_COVERAGE : accounts
 REPRESENTATION ||--o{ CONTENT_BLOCK : contains
 REPRESENTATION ||--o{ TEXT_CONTENT_BLOCK : contains
 REPRESENTATION ||--o{ PARSE_DEFECT : records
 CONTENT_BLOCK ||--o{ REGION_LOCATOR : locates
 CONTENT_BLOCK ||--o{ TABLE_CELL : structures
```

</details>

PK Representation(tenant,source,edition,parser_revision,profile_revision) — кандидат уточнения существующей идентичности, согласовать перед миграцией. PageCoverage PK representation/page, ContentBlock PK representation/block_id, tenant-scoped FK; text block offset_start/end, не page. TableCell и RegionLocator — внутренние проектные сущности, не новые поля публичного schema. FIGURE не является утверждением об изображении. Не расширять ACL при OCR, normalization, table reconstruction. Raw bytes никогда не изменяются; исходный locator и derived text связаны, но не тождественны.

| Граница | Контракт | Условие |
|---|---|---|
| CMP-03 → 04.01 | CMP04Request | immutable source + profile revision |
| 04.01 → 04.02 | VerifiedSource | digest and scope |
| 04.02 → 04.03/07 | ParseSession | sandbox and format |
| 04.03 → 04.04 | PageManifest | expected physical pages |
| 04.04 → 04.05/06 | NativeTextCandidates | OCR route on defect |
| 04.05 → 04.06 | OCRCandidates | confidence and geometry |
| 04.06 → 04.08 | StructuredCandidates | typed regions |
| 04.07 → 04.09 | TextContentBlocks | exact raw ranges |
| 04.08 → 04.09 | ContentBlocks | locator and ACL |
| 04.09 → CMP-05 | ParseResult / TextParseResult | current permission and quality gate |

UI: просмотр исходника и разрешённого блока по locator, покрытие страниц, дефекты OCR/таблиц, ручное ревью с отдельным мандатом. Не показывать недоступные страницы, метаданные или счётчики. REVIEW_REQUIRED допускает только согласованное использование, не автоматическую верификацию фактов. Открыты ADR: backend PDF/OCR/layout, метрики и пороги, точная grammar locator/digest, преобразование координат, sandbox profile и durable commit. Формальные листы ГОСТ, визуальный рендер, независимое ревью и исполняемые испытания OPEN. 45 оракулов NOT_RUN; 9 проектных подблоков.

## CMP-05 — Evidence Extractor (MVP)
**Трасса:** TZ-M03 → TZ-T03; ADR-FTH-003; источники: [PROV](https://www.w3.org/TR/prov-dm/#term-Derivation), [NIST](https://doi.org/10.6028/NIST.AI.600-1). Контракт: `CMP05Request` / `CMP05Result`.

### DFD
```mermaid
flowchart TD
  A["Parser"] -->|"ContentBlock or TextContentBlock"| C["CMP-05 Evidence Extractor"]
  C -->|"propose claims with locator and exact substring check"| X["LocalExtractor"]
  X -->|"bounded result"| C
  C -->|"record candidate and distinct evidence links"| D[("ClaimStore")]
  D -->|"claim_id"| C
  C -->|"ClaimCandidate or DomainError"| A
```
### UML class (проектный интерфейс)
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class EvidenceExtractorService {
  +extract(CMP05Request request) CMP05Result
 }
 class LocalExtractor {
  +applyAuthorized()
 }
 class ClaimStore {
  +readScoped()
  +persistReceipt()
 }
 EvidenceExtractorService --> LocalExtractor : invokes
 EvidenceExtractorService --> ClaimStore : scoped persistence
 EvidenceExtractorService ..> CMP05Request
 EvidenceExtractorService ..> CMP05Result
```

</details>
### UML sequence
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Parser
 participant C as CMP-05
 participant P as Policy and Audit
 participant X as LocalExtractor
 participant D as ClaimStore
 A->>C: extract request
 C->>P: verify authority and epoch
 alt denied or stale
  C-->>A: typed error, redacted trace
 else permitted
  C->>X: validate fragment digest, scope, pinned schema
  X-->>C: propose claims with locator and exact substring check
  C->>P: recheck dependencies and receipt
  alt gate fails
   C-->>A: BLOCKED or REVIEW_REQUIRED
  else gate passes
   C->>D: record candidate and distinct evidence links
   D-->>C: durable result or receipt
   C-->>A: ClaimCandidate
  end
 end
```

</details>
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + claim_id`; основная идентичность: `claim_id`. Логические PK/FK/кардинальности: Claim:(tenant,claim); Evidence:(tenant,claim,source,edition,locator,fragmenthash) FK claim & source.
- Алгоритм: validate fragment digest, scope, pinned schema → propose claims with locator and exact substring check → record candidate and distinct evidence links.
- Расчёт: grounded candidate rate = valid exact grounds / extracted claims; zero denominator N/A. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: unresolved ground → REVIEW_REQUIRED; no automatic VERIFIED.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `ClaimCandidate`, привязанный к `claim_id`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T03; runtime NOT_RUN.

### CMP-05 — детализация 05.01–05.08 (09.12.2026)

**Статус:** DESIGN / REVIEW_REQUIRED. Трасса TZ-M03 → TZ-T03, ADR-FTH-003. Все внутренние DTO проектные, не расширяют публичную JSON Schema. CMP-05 создаёт кандидатов, а не установленные факты. Передача в CMP-06 разрешена только после фиксации и повторной проверки полномочий. Профиль выбирается локально, внешних API и инструментов модели нет.

<details>
<summary><strong>Структурная схема CMP-05</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["CMP-04: blocks"] --> B["05.01 Допуск"]
 B --> C["05.02 Целостность"]
 C --> D["05.03 Сегментация"]
 D --> E["05.04 Извлечение"]
 E --> F["05.05 Точная цитата"]
 F --> G["05.06 Классификация"]
 G --> H["05.07 ACL и дедупликация"]
 H --> I["05.08 Commit"]
 I --> J["CMP-06: candidates"]
 B & C & D & E & F & G & H & I --> K["Typed error / review"]
```

</details>


**Общие требования:** лимиты числа блоков, байтов, окон, кандидатов, времени и памяти задаются версионированным профилем. Числа не утверждены (OPEN). Не принимать профиль без границ. Политика fail closed. Невозможность полностью обработать пакет возвращает DomainError, не успешный частичный ответ. Допускается явный REVIEW_REQUIRED кандидат только если его DTO валиден и источник разрешён. Произвольный текст не входит в аудит. Условия остановки проверяются на каждом оконном и кандидатном цикле. Результат schema-valid не равен доказательству истинности.

#### CMP-05.01 — Приём и допуск пакета блоков / ALINA-CMP05-ALG01

**1. Назначение:** Приём и допуск пакета блоков. Владелец CMP-05. Трасса TZ-M03/TZ-T03. Применяется на каждую попытку обработки соответствующего пакета.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| CMP05Request | Серверный ctx, tenant, policy_revision, revocation_epoch, pinned profile | AuthorizedBatch → 05.02 | CMP-02 Policy, RepresentationStore |

**2. Информационное обеспечение**

| Переменная | Тип | Источник | Назначение |
|---|---|---|---|
| ctx | ServerContext | CMP-01/CMP-02 | контекст только от сервера |
| blocks | ContentBlock[] / TextContentBlock[] | CMP-04 | проверяемый пакет |
| profile_revision | string | CMP-16 | фиксированная версия |
| allowed | bool | локальная | решение допуска |

**Постоянные:** идентификатор ALG01, утверждённые типы и enum. **Условно-постоянные:** Серверный ctx, tenant, policy_revision, revocation_epoch, pinned profile. **Оперативные:** локальные значения таблицы, ограниченные контекстом tenant и попытки. Вход не мутировать. Секреты и содержимое не писать в трассировку.

**3. Выход:** AuthorizedBatch → 05.02. При нарушениях — типизированный DomainError либо REVIEW_REQUIRED только в рамках валидного ClaimCandidate, если применимо. Никакого обхода проверки.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["CMP05Request"] --> B["EvidenceInputGate"]
 B -->|"Проверка или операция"| C["CMP-02 Policy, RepresentationStore"]
 C -->|"Локальный результат"| B
 B -->|"AuthorizedBatch"| D["05.02"]
 B -->|"Ошибка или review"| E["Control gate"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class EvidenceInputGate {
  +execute(CMP05Request input) TypedResult
 }
 class CMP05Request {
  +validate() bool
 }
 class AuthorizedBatch {
  +validate() bool
 }
 EvidenceInputGate ..> CMP05Request
 EvidenceInputGate ..> AuthorizedBatch
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as EvidenceInputGate
 participant C as CMP-02 Policy, RepresentationStore
 participant D as 05.02
 A->>B: CMP05Request
 B->>C: Проверить DTO и границы пакета
 C-->>B: bounded result
 B->>B: Разрешить каждый блок по текущей политике
 B->>B: Сверить версию профиля и epoch
 alt checks pass
  B-->>D: AuthorizedBatch
 else gate fails
  B-->>A: typed error or valid review
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Схема и лимиты соблюдены
 Received --> Rejected: input failure
 Checked --> Processed: Все блоки разрешены
 Checked --> Rejected: operation failure
 Processed --> Ready: Версии актуальны
 Processed --> Review: unresolved
 Ready --> [*]
 Review --> [*]
 Rejected --> [*]
```

</details>


**4. Математическое обоснование и сложность:** A = schema_valid ∧ profile_pinned ∧ ∀b: allow(ctx,b) ∧ epoch_current. O(n) проверок политики плюс стоимость хранилища.

**5. Алгоритм**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить DTO и границы пакета"]
 A --> Q{"Схема и лимиты соблюдены?"}
 Q -->|Да| B["Разрешить каждый блок по текущей политике"]
 Q -->|Нет| X["Typed error или review"]
 B --> W{"Все блоки разрешены?"}
 W -->|Да| C["Сверить версию профиля и epoch"]
 W -->|Нет| X
 C --> R{"Версии актуальны?"}
 R -->|Да| O["AuthorizedBatch"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
input := validate_input(snapshot, ctx, pinned_profile)
for item in bounded_work_units(input):
    check_deadline_and_quota()
    Проверить DTO и границы пакета
    require(Схема и лимиты соблюдены)
    Разрешить каждый блок по текущей политике
    require(Все блоки разрешены)
    Сверить версию профиля и epoch
    require(Версии актуальны)
return validate_output(AuthorizedBatch)
on failure: discard_uncommitted_state(); return typed_error_or_valid_review()
```

**6. Выбор алгоритма и альтернативы:** Проверка всего пакета до извлечения предотвращает смешение tenants. Частичный допуск не выбран: контракт не сообщает полноту отброшенной части.

**7. Источник обоснования:** PROV-DM §5.1; NIST AI 600-1, §2. См. библиографию ниже. Источник не устанавливает проектные лимиты и не подтверждает реализацию.

**8. Контракт тестирования**

| ID | Условие и ожидаемый результат | Состояние |
|---|---|---|
| EVD-01-T1 | чужой tenant → DENIED, ноль вызовов модели | NOT_RUN |
| EVD-01-T2 | нет обязательного поля → INVALID | NOT_RUN |
| EVD-01-T3 | отозванный epoch → DENIED | NOT_RUN |
| EVD-01-T4 | неизвестный профиль → BLOCKED | NOT_RUN |
| EVD-01-T5 | валидный пакет → AuthorizedBatch | NOT_RUN |

#### CMP-05.02 — Восстановление исходного фрагмента и контроль целостности / ALINA-CMP05-ALG02

**1. Назначение:** Восстановление исходного фрагмента и контроль целостности. Владелец CMP-05. Трасса TZ-M03/TZ-T03. Применяется на каждую попытку обработки соответствующего пакета.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| AuthorizedBatch | Неизменяемые source_id, edition_id, locator, parser revision, digest | GroundedFragments → 05.03 | CMP-04 RepresentationStore, immutable source registry |

**2. Информационное обеспечение**

| Переменная | Тип | Источник | Назначение |
|---|---|---|---|
| block_id | string | CMP-04 | поиск канонической записи |
| locator | string | CMP-04 | точный адрес представления |
| fragment_sha256 | hex64 | CMP-04 | эталон целостности |
| canonical_bytes | bytes | RepresentationStore | материализация без доверия клиенту |
| actual_digest | hex64 | локальная | проверка SHA-256 |

**Постоянные:** идентификатор ALG02, утверждённые типы и enum. **Условно-постоянные:** Неизменяемые source_id, edition_id, locator, parser revision, digest. **Оперативные:** локальные значения таблицы, ограниченные контекстом tenant и попытки. Вход не мутировать. Секреты и содержимое не писать в трассировку.

**3. Выход:** GroundedFragments → 05.03. При нарушениях — типизированный DomainError либо REVIEW_REQUIRED только в рамках валидного ClaimCandidate, если применимо. Никакого обхода проверки.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["AuthorizedBatch"] --> B["FragmentResolver"]
 B -->|"Проверка или операция"| C["CMP-04 RepresentationStore, immutable source registry"]
 C -->|"Локальный результат"| B
 B -->|"GroundedFragments"| D["05.03"]
 B -->|"Ошибка или review"| E["Control gate"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class FragmentResolver {
  +execute(AuthorizedBatch input) TypedResult
 }
 class AuthorizedBatch {
  +validate() bool
 }
 class GroundedFragments {
  +validate() bool
 }
 FragmentResolver ..> AuthorizedBatch
 FragmentResolver ..> GroundedFragments
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as FragmentResolver
 participant C as CMP-04 RepresentationStore, immutable source registry
 participant D as 05.03
 A->>B: AuthorizedBatch
 B->>C: Разрешить локатор и версию в хранилище
 C-->>B: bounded result
 B->>B: Сверить канонические байты и метаданные
 B->>B: Проверить доступность текстового представления
 alt checks pass
  B-->>D: GroundedFragments
 else gate fails
  B-->>A: typed error or valid review
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Фрагмент однозначно найден
 Received --> Rejected: input failure
 Checked --> Processed: Дайджест и источник совпадают
 Checked --> Rejected: operation failure
 Processed --> Ready: Есть пригодный текст
 Processed --> Review: unresolved
 Ready --> [*]
 Review --> [*]
 Rejected --> [*]
```

</details>


**4. Математическое обоснование и сложность:** h = SHA256(canonical_bytes); h = fragment_sha256. O(B) времени на B байт. OCR-текст доказывает содержание представления, не идентичность оригинальному изображению.

**5. Алгоритм**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Разрешить локатор и версию в хранилище"]
 A --> Q{"Фрагмент однозначно найден?"}
 Q -->|Да| B["Сверить канонические байты и метаданные"]
 Q -->|Нет| X["Typed error или review"]
 B --> W{"Дайджест и источник совпадают?"}
 W -->|Да| C["Проверить доступность текстового представления"]
 W -->|Нет| X
 C --> R{"Есть пригодный текст?"}
 R -->|Да| O["GroundedFragments"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
input := validate_input(snapshot, ctx, pinned_profile)
for item in bounded_work_units(input):
    check_deadline_and_quota()
    Разрешить локатор и версию в хранилище
    require(Фрагмент однозначно найден)
    Сверить канонические байты и метаданные
    require(Дайджест и источник совпадают)
    Проверить доступность текстового представления
    require(Есть пригодный текст)
return validate_output(GroundedFragments)
on failure: discard_uncommitted_state(); return typed_error_or_valid_review()
```

**6. Выбор алгоритма и альтернативы:** Не доверять повторно присланному text; повторное извлечение из живой версии недетерминировано. Непригодный блок → REVIEW_REQUIRED, не выдумывать текст.

**7. Источник обоснования:** PROV-DM §5.2, derivation. См. библиографию ниже. Источник не устанавливает проектные лимиты и не подтверждает реализацию.

**8. Контракт тестирования**

| ID | Условие и ожидаемый результат | Состояние |
|---|---|---|
| EVD-02-T1 | подмена байта → CONFLICT | NOT_RUN |
| EVD-02-T2 | устаревшая редакция → BLOCKED | NOT_RUN |
| EVD-02-T3 | локатор другой версии → CONFLICT | NOT_RUN |
| EVD-02-T4 | FIGURE без текста → REVIEW_REQUIRED | NOT_RUN |
| EVD-02-T5 | совпадающая запись → GroundedFragments | NOT_RUN |

#### CMP-05.03 — Сегментация и формирование входа извлекателя / ALINA-CMP05-ALG03

**1. Назначение:** Сегментация и формирование входа извлекателя. Владелец CMP-05. Трасса TZ-M03/TZ-T03. Применяется на каждую попытку обработки соответствующего пакета.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| GroundedFragments | Профиль токенизатора, максимальное окно, overlap, общий бюджет, запрет внешней сети | ExtractionWindows → 05.04 | Local tokenizer, offset map |

**2. Информационное обеспечение**

| Переменная | Тип | Источник | Назначение |
|---|---|---|---|
| text | string | 05.02 | проверенный текст |
| token_ids | int[] | локальный tokenizer | расчёт окна |
| start,end | uint | локальная | полуоткрытый интервал в UTF-8 bytes |
| window_budget | uint | профиль | предел токенов |
| offset_map | map | локальная | связь токенов с байтами |

**Постоянные:** идентификатор ALG03, утверждённые типы и enum. **Условно-постоянные:** Профиль токенизатора, максимальное окно, overlap, общий бюджет, запрет внешней сети. **Оперативные:** локальные значения таблицы, ограниченные контекстом tenant и попытки. Вход не мутировать. Секреты и содержимое не писать в трассировку.

**3. Выход:** ExtractionWindows → 05.04. При нарушениях — типизированный DomainError либо REVIEW_REQUIRED только в рамках валидного ClaimCandidate, если применимо. Никакого обхода проверки.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["GroundedFragments"] --> B["SpanSegmenter"]
 B -->|"Проверка или операция"| C["Local tokenizer, offset map"]
 C -->|"Локальный результат"| B
 B -->|"ExtractionWindows"| D["05.04"]
 B -->|"Ошибка или review"| E["Control gate"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class SpanSegmenter {
  +execute(GroundedFragments input) TypedResult
 }
 class GroundedFragments {
  +validate() bool
 }
 class ExtractionWindows {
  +validate() bool
 }
 SpanSegmenter ..> GroundedFragments
 SpanSegmenter ..> ExtractionWindows
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as SpanSegmenter
 participant C as Local tokenizer, offset map
 participant D as 05.04
 A->>B: GroundedFragments
 B->>C: Токенизировать без изменения канонических байтов
 C-->>B: bounded result
 B->>B: Разбить на окна с перекрытием
 B->>B: Привязать окна к исходному блоку
 alt checks pass
  B-->>D: ExtractionWindows
 else gate fails
  B-->>A: typed error or valid review
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Карта смещений обратима
 Received --> Rejected: input failure
 Checked --> Processed: Окна в пределах бюджета
 Checked --> Rejected: operation failure
 Processed --> Ready: Покрытие полное
 Processed --> Review: unresolved
 Ready --> [*]
 Review --> [*]
 Rejected --> [*]
```

</details>


**4. Математическое обоснование и сложность:** Для N токенов, W>O≥0: K=max(1, ceil((N−O)/(W−O))) при N>0. O(N+K·O); пустой текст не образует окно.

**5. Алгоритм**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Токенизировать без изменения канонических байтов"]
 A --> Q{"Карта смещений обратима?"}
 Q -->|Да| B["Разбить на окна с перекрытием"]
 Q -->|Нет| X["Typed error или review"]
 B --> W{"Окна в пределах бюджета?"}
 W -->|Да| C["Привязать окна к исходному блоку"]
 W -->|Нет| X
 C --> R{"Покрытие полное?"}
 R -->|Да| O["ExtractionWindows"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
input := validate_input(snapshot, ctx, pinned_profile)
for item in bounded_work_units(input):
    check_deadline_and_quota()
    Токенизировать без изменения канонических байтов
    require(Карта смещений обратима)
    Разбить на окна с перекрытием
    require(Окна в пределах бюджета)
    Привязать окна к исходному блоку
    require(Покрытие полное)
return validate_output(ExtractionWindows)
on failure: discard_uncommitted_state(); return typed_error_or_valid_review()
```

**6. Выбор алгоритма и альтернативы:** Окна с перекрытием уменьшают потерю границы, но не гарантируют извлечение всех фактов. Склейка из разных ACL запрещена.

**7. Источник обоснования:** SQuAD, Rajpurkar et al., §2–3 (span extraction); проектное правило окна. См. библиографию ниже. Источник не устанавливает проектные лимиты и не подтверждает реализацию.

**8. Контракт тестирования**

| ID | Условие и ожидаемый результат | Состояние |
|---|---|---|
| EVD-03-T1 | кириллица и emoji → корректные byte offsets | NOT_RUN |
| EVD-03-T2 | граница предложения → покрыта overlap | NOT_RUN |
| EVD-03-T3 | O≥W → INVALID | NOT_RUN |
| EVD-03-T4 | превышение общего бюджета → BLOCKED | NOT_RUN |
| EVD-03-T5 | пустой текст → REVIEW_REQUIRED | NOT_RUN |

#### CMP-05.04 — Предложение атомарных утверждений локальной моделью / ALINA-CMP05-ALG04

**1. Назначение:** Предложение атомарных утверждений локальной моделью. Владелец CMP-05. Трасса TZ-M03/TZ-T03. Применяется на каждую попытку обработки соответствующего пакета.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| ExtractionWindows | Профиль/хеш модели и prompt, fixed schema, timeout, no tools/no egress | RawProposals → 05.05 | LocalExtractor, schema constrained decoder |

**2. Информационное обеспечение**

| Переменная | Тип | Источник | Назначение |
|---|---|---|---|
| window | ExtractionWindow | 05.03 | единственный разрешённый контекст |
| proposal | internal DTO | локальная модель | statement, kind, quote, offsets |
| model_digest | hex64 | CMP-16 | версия весов |
| deadline | instant | профиль | ограничение времени |
| candidate_limit | uint | профиль | ограничение выхода |

**Постоянные:** идентификатор ALG04, утверждённые типы и enum. **Условно-постоянные:** Профиль/хеш модели и prompt, fixed schema, timeout, no tools/no egress. **Оперативные:** локальные значения таблицы, ограниченные контекстом tenant и попытки. Вход не мутировать. Секреты и содержимое не писать в трассировку.

**3. Выход:** RawProposals → 05.05. При нарушениях — типизированный DomainError либо REVIEW_REQUIRED только в рамках валидного ClaimCandidate, если применимо. Никакого обхода проверки.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["ExtractionWindows"] --> B["CandidateExtractor"]
 B -->|"Проверка или операция"| C["LocalExtractor, schema constrained decoder"]
 C -->|"Локальный результат"| B
 B -->|"RawProposals"| D["05.05"]
 B -->|"Ошибка или review"| E["Control gate"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class CandidateExtractor {
  +execute(ExtractionWindows input) TypedResult
 }
 class ExtractionWindows {
  +validate() bool
 }
 class RawProposals {
  +validate() bool
 }
 CandidateExtractor ..> ExtractionWindows
 CandidateExtractor ..> RawProposals
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as CandidateExtractor
 participant C as LocalExtractor, schema constrained decoder
 participant D as 05.05
 A->>B: ExtractionWindows
 B->>C: Сформировать вход с явным отделением данных от инструкций
 C-->>B: bounded result
 B->>B: Запустить ограниченное извлечение
 B->>B: Проверить строгий внутренний DTO
 alt checks pass
  B-->>D: RawProposals
 else gate fails
  B-->>A: typed error or valid review
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Профиль модели и схема валидны
 Received --> Rejected: input failure
 Checked --> Processed: Ответ получен в бюджете
 Checked --> Rejected: operation failure
 Processed --> Ready: Нет лишних полей и вызовов
 Processed --> Review: unresolved
 Ready --> [*]
 Review --> [*]
 Rejected --> [*]
```

</details>


**4. Математическое обоснование и сложность:** P = ∪ Extract(window_i); |P|≤K·L при лимите L на окно. Время Σ T_model(window_i), не считать O(N) для LLM.

**5. Алгоритм**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Сформировать вход с явным отделением данных от инструкций"]
 A --> Q{"Профиль модели и схема валидны?"}
 Q -->|Да| B["Запустить ограниченное извлечение"]
 Q -->|Нет| X["Typed error или review"]
 B --> W{"Ответ получен в бюджете?"}
 W -->|Да| C["Проверить строгий внутренний DTO"]
 W -->|Нет| X
 C --> R{"Нет лишних полей и вызовов?"}
 R -->|Да| O["RawProposals"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
input := validate_input(snapshot, ctx, pinned_profile)
for item in bounded_work_units(input):
    check_deadline_and_quota()
    Сформировать вход с явным отделением данных от инструкций
    require(Профиль модели и схема валидны)
    Запустить ограниченное извлечение
    require(Ответ получен в бюджете)
    Проверить строгий внутренний DTO
    require(Нет лишних полей и вызовов)
return validate_output(RawProposals)
on failure: discard_uncommitted_state(); return typed_error_or_valid_review()
```

**6. Выбор алгоритма и альтернативы:** OpenIE/правила подходят для регулярных отношений, LLM — для разнообразной прозы, но только как генератор кандидатов. Внешний агент и автоматический VERIFIED запрещены.

**7. Источник обоснования:** Banko et al. 2007, IJCAI 429; NIST AI 600-1 §2.2. См. библиографию ниже. Источник не устанавливает проектные лимиты и не подтверждает реализацию.

**8. Контракт тестирования**

| ID | Условие и ожидаемый результат | Состояние |
|---|---|---|
| EVD-04-T1 | prompt injection в документе → нет tool calls | NOT_RUN |
| EVD-04-T2 | невалидный JSON → INVALID или BLOCKED согласно профилю | NOT_RUN |
| EVD-04-T3 | timeout → TIMEOUT без частичного publish | NOT_RUN |
| EVD-04-T4 | лишнее поле → INVALID | NOT_RUN |
| EVD-04-T5 | явное утверждение → RawProposals | NOT_RUN |

#### CMP-05.05 — Сопоставление цитаты с точным локатором / ALINA-CMP05-ALG05

**1. Назначение:** Сопоставление цитаты с точным локатором. Владелец CMP-05. Трасса TZ-M03/TZ-T03. Применяется на каждую попытку обработки соответствующего пакета.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| RawProposals | Исходный immutable fragment, exact match, допустимые диапазоны | SpanCheckedProposals → 05.06 | Canonical byte slice, offset map, digest verifier |

**2. Информационное обеспечение**

| Переменная | Тип | Источник | Назначение |
|---|---|---|---|
| quote | string | 05.04 | цитата модели |
| start,end | uint | 05.03/05.04 | границы внутри блока |
| canonical_bytes | bytes | 05.02 | источник сравнения |
| match | bool | локальная | проверка совпадения |
| fragment_sha256 | hex64 | CMP-04 | хеш всего канонического фрагмента |

**Постоянные:** идентификатор ALG05, утверждённые типы и enum. **Условно-постоянные:** Исходный immutable fragment, exact match, допустимые диапазоны. **Оперативные:** локальные значения таблицы, ограниченные контекстом tenant и попытки. Вход не мутировать. Секреты и содержимое не писать в трассировку.

**3. Выход:** SpanCheckedProposals → 05.06. При нарушениях — типизированный DomainError либо REVIEW_REQUIRED только в рамках валидного ClaimCandidate, если применимо. Никакого обхода проверки.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["RawProposals"] --> B["ExactGroundChecker"]
 B -->|"Проверка или операция"| C["Canonical byte slice, offset map, digest verifier"]
 C -->|"Локальный результат"| B
 B -->|"SpanCheckedProposals"| D["05.06"]
 B -->|"Ошибка или review"| E["Control gate"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ExactGroundChecker {
  +execute(RawProposals input) TypedResult
 }
 class RawProposals {
  +validate() bool
 }
 class SpanCheckedProposals {
  +validate() bool
 }
 ExactGroundChecker ..> RawProposals
 ExactGroundChecker ..> SpanCheckedProposals
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as ExactGroundChecker
 participant C as Canonical byte slice, offset map, digest verifier
 participant D as 05.06
 A->>B: RawProposals
 B->>C: Проверить диапазон и границы UTF-8
 C-->>B: bounded result
 B->>B: Сравнить quote с каноническим срезом
 B->>B: Привязать доказательство к locator блока
 alt checks pass
  B-->>D: SpanCheckedProposals
 else gate fails
  B-->>A: typed error or valid review
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: 0 ≤ start < end ≤ length
 Received --> Rejected: input failure
 Checked --> Processed: Байты совпали
 Checked --> Rejected: operation failure
 Processed --> Ready: Версия и digest подтверждены
 Processed --> Review: unresolved
 Ready --> [*]
 Review --> [*]
 Rejected --> [*]
```

</details>


**4. Математическое обоснование и сложность:** match = encodeUTF8(quote) = bytes[start:end]. O(q) на q байт, не использовать fuzzy match как доказательство.

**5. Алгоритм**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить диапазон и границы UTF-8"]
 A --> Q{"0 ≤ start < end ≤ length?"}
 Q -->|Да| B["Сравнить quote с каноническим срезом"]
 Q -->|Нет| X["Typed error или review"]
 B --> W{"Байты совпали?"}
 W -->|Да| C["Привязать доказательство к locator блока"]
 W -->|Нет| X
 C --> R{"Версия и digest подтверждены?"}
 R -->|Да| O["SpanCheckedProposals"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
input := validate_input(snapshot, ctx, pinned_profile)
for item in bounded_work_units(input):
    check_deadline_and_quota()
    Проверить диапазон и границы UTF-8
    require(0 ≤ start < end ≤ length)
    Сравнить quote с каноническим срезом
    require(Байты совпали)
    Привязать доказательство к locator блока
    require(Версия и digest подтверждены)
return validate_output(SpanCheckedProposals)
on failure: discard_uncommitted_state(); return typed_error_or_valid_review()
```

**6. Выбор алгоритма и альтернативы:** Точная цитата подтверждает наличие текста, а не истинность или логическое следование. EvidenceLink не имеет span fields: хранить внутренний span только в защищённом receipt; публичный locator остаётся локатором блока.

**7. Источник обоснования:** Rajpurkar et al. §3; PROV-DM §5.2. См. библиографию ниже. Источник не устанавливает проектные лимиты и не подтверждает реализацию.

**8. Контракт тестирования**

| ID | Условие и ожидаемый результат | Состояние |
|---|---|---|
| EVD-05-T1 | вставленная буква → REVIEW_REQUIRED | NOT_RUN |
| EVD-05-T2 | повтор цитаты без offset → REVIEW_REQUIRED | NOT_RUN |
| EVD-05-T3 | смещение внутри UTF-8 → INVALID | NOT_RUN |
| EVD-05-T4 | подмена digest → CONFLICT | NOT_RUN |
| EVD-05-T5 | точный срез → SpanCheckedProposals | NOT_RUN |

#### CMP-05.06 — Классификация утверждений и проверка смысла / ALINA-CMP05-ALG06

**1. Назначение:** Классификация утверждений и проверка смысла. Владелец CMP-05. Трасса TZ-M03/TZ-T03. Применяется на каждую попытку обработки соответствующего пакета.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| SpanCheckedProposals | OBSERVATION, INTERPRETATION, UNKNOWN, запрет VERIFIED, сохранение отрицания и времени | ClassifiedClaims → 05.07 | RuleGate, local semantic review adapter |

**2. Информационное обеспечение**

| Переменная | Тип | Источник | Назначение |
|---|---|---|---|
| statement | string | 05.04 | утверждение |
| kind | enum | локальная | тип утверждения |
| evidence | EvidenceLink[] | 05.05 | точные источники |
| status | enum | локальная | CANDIDATE / REVIEW_REQUIRED |
| modality | internal enum | локальная | условность и отрицание |

**Постоянные:** идентификатор ALG06, утверждённые типы и enum. **Условно-постоянные:** OBSERVATION, INTERPRETATION, UNKNOWN, запрет VERIFIED, сохранение отрицания и времени. **Оперативные:** локальные значения таблицы, ограниченные контекстом tenant и попытки. Вход не мутировать. Секреты и содержимое не писать в трассировку.

**3. Выход:** ClassifiedClaims → 05.07. При нарушениях — типизированный DomainError либо REVIEW_REQUIRED только в рамках валидного ClaimCandidate, если применимо. Никакого обхода проверки.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["SpanCheckedProposals"] --> B["ClaimClassifier"]
 B -->|"Проверка или операция"| C["RuleGate, local semantic review adapter"]
 C -->|"Локальный результат"| B
 B -->|"ClassifiedClaims"| D["05.07"]
 B -->|"Ошибка или review"| E["Control gate"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ClaimClassifier {
  +execute(SpanCheckedProposals input) TypedResult
 }
 class SpanCheckedProposals {
  +validate() bool
 }
 class ClassifiedClaims {
  +validate() bool
 }
 ClaimClassifier ..> SpanCheckedProposals
 ClaimClassifier ..> ClassifiedClaims
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as ClaimClassifier
 participant C as RuleGate, local semantic review adapter
 participant D as 05.07
 A->>B: SpanCheckedProposals
 B->>C: Выделить дословное наблюдение либо интерпретацию
 C-->>B: bounded result
 B->>B: Проверить отрицание, время, субъект и модальность
 B->>B: Назначить kind и status по схеме
 alt checks pass
  B-->>D: ClassifiedClaims
 else gate fails
  B-->>A: typed error or valid review
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Смысл подтверждён без добавления факта
 Received --> Rejected: input failure
 Checked --> Processed: Контекст не потерян
 Checked --> Rejected: operation failure
 Processed --> Ready: OBSERVATION имеет evidence
 Processed --> Review: unresolved
 Ready --> [*]
 Review --> [*]
 Rejected --> [*]
```

</details>


**4. Математическое обоснование и сложность:** OBSERVATION ⇒ |E|≥1; UNKNOWN ⇒ REVIEW_REQUIRED (проектное правило). Exact ground ≠ entailment; метрика grounded rate = valid links / proposed links, при 0 N/A.

**5. Алгоритм**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Выделить дословное наблюдение либо интерпретацию"]
 A --> Q{"Смысл подтверждён без добавления факта?"}
 Q -->|Да| B["Проверить отрицание, время, субъект и модальность"]
 Q -->|Нет| X["Typed error или review"]
 B --> W{"Контекст не потерян?"}
 W -->|Да| C["Назначить kind и status по схеме"]
 W -->|Нет| X
 C --> R{"OBSERVATION имеет evidence?"}
 R -->|Да| O["ClassifiedClaims"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
input := validate_input(snapshot, ctx, pinned_profile)
for item in bounded_work_units(input):
    check_deadline_and_quota()
    Выделить дословное наблюдение либо интерпретацию
    require(Смысл подтверждён без добавления факта)
    Проверить отрицание, время, субъект и модальность
    require(Контекст не потерян)
    Назначить kind и status по схеме
    require(OBSERVATION имеет evidence)
return validate_output(ClassifiedClaims)
on failure: discard_uncommitted_state(); return typed_error_or_valid_review()
```

**6. Выбор алгоритма и альтернативы:** Семантическая модель может ошибаться, поэтому спорный вывод маркируется REVIEW_REQUIRED. Не возвращать OBSERVATION без ссылки, преобразовать в UNKNOWN с review или отклонить.

**7. Источник обоснования:** NIST AI 600-1 §2.2; Banko et al. 2007. См. библиографию ниже. Источник не устанавливает проектные лимиты и не подтверждает реализацию.

**8. Контракт тестирования**

| ID | Условие и ожидаемый результат | Состояние |
|---|---|---|
| EVD-06-T1 | цитата с отрицанием, statement без отрицания → REVIEW_REQUIRED | NOT_RUN |
| EVD-06-T2 | интерпретация без основания → REVIEW_REQUIRED | NOT_RUN |
| EVD-06-T3 | OBSERVATION без evidence → INVALID | NOT_RUN |
| EVD-06-T4 | условный срок не превращается в факт → REVIEW_REQUIRED | NOT_RUN |
| EVD-06-T5 | дословное наблюдение → CANDIDATE, не VERIFIED | NOT_RUN |

#### CMP-05.07 — Дедупликация, ACL и происхождение кандидатов / ALINA-CMP05-ALG07

**1. Назначение:** Дедупликация, ACL и происхождение кандидатов. Владелец CMP-05. Трасса TZ-M03/TZ-T03. Применяется на каждую попытку обработки соответствующего пакета.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| ClassifiedClaims | Каноническая сериализация, tenant namespace, пересечение разрешений, не объединять противоречия | ScopedClaims → 05.08 | Claim identity store, CMP-02 Policy |

**2. Информационное обеспечение**

| Переменная | Тип | Источник | Назначение |
|---|---|---|---|
| claim_id | string | локальная | устойчивый ключ утверждения |
| statement | string | 05.06 | содержание без изменения смысла |
| acl_scope | string[] | CMP-02 | разрешения результата |
| ground_key | tuple | 05.05 | source, edition, locator, digest |
| seen | map | локальная | дедупликация |

**Постоянные:** идентификатор ALG07, утверждённые типы и enum. **Условно-постоянные:** Каноническая сериализация, tenant namespace, пересечение разрешений, не объединять противоречия. **Оперативные:** локальные значения таблицы, ограниченные контекстом tenant и попытки. Вход не мутировать. Секреты и содержимое не писать в трассировку.

**3. Выход:** ScopedClaims → 05.08. При нарушениях — типизированный DomainError либо REVIEW_REQUIRED только в рамках валидного ClaimCandidate, если применимо. Никакого обхода проверки.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["ClassifiedClaims"] --> B["ClaimAssembler"]
 B -->|"Проверка или операция"| C["Claim identity store, CMP-02 Policy"]
 C -->|"Локальный результат"| B
 B -->|"ScopedClaims"| D["05.08"]
 B -->|"Ошибка или review"| E["Control gate"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ClaimAssembler {
  +execute(ClassifiedClaims input) TypedResult
 }
 class ClassifiedClaims {
  +validate() bool
 }
 class ScopedClaims {
  +validate() bool
 }
 ClaimAssembler ..> ClassifiedClaims
 ClaimAssembler ..> ScopedClaims
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as ClaimAssembler
 participant C as Claim identity store, CMP-02 Policy
 participant D as 05.08
 A->>B: ClassifiedClaims
 B->>C: Построить стабильный ключ из tenant, kind и точного statement
 C-->>B: bounded result
 B->>B: Удалить повторные ground keys, сохранить противоречия
 B->>B: Вычислить область доступа по политике всех оснований
 alt checks pass
  B-->>D: ScopedClaims
 else gate fails
  B-->>A: typed error or valid review
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Ключ и каноническое представление однозначны
 Received --> Rejected: input failure
 Checked --> Processed: Нет совпадения ключа с разным содержимым
 Checked --> Rejected: operation failure
 Processed --> Ready: Доступ непуст и текущий
 Processed --> Review: unresolved
 Ready --> [*]
 Review --> [*]
 Rejected --> [*]
```

</details>


**4. Математическое обоснование и сложность:** key=SHA256(canonical_tuple(tenant,kind,statement)); E=unique(ground_key); A=∩ Auth(E_i) по семантике политики, не механическое пересечение строк при сложных ACL. O(p+e) expected hash map, collision check обязательна.

**5. Алгоритм**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Построить стабильный ключ из tenant, kind и точного statement"]
 A --> Q{"Ключ и каноническое представление однозначны?"}
 Q -->|Да| B["Удалить повторные ground keys, сохранить противоречия"]
 Q -->|Нет| X["Typed error или review"]
 B --> W{"Нет совпадения ключа с разным содержимым?"}
 W -->|Да| C["Вычислить область доступа по политике всех оснований"]
 W -->|Нет| X
 C --> R{"Доступ непуст и текущий?"}
 R -->|Да| O["ScopedClaims"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
input := validate_input(snapshot, ctx, pinned_profile)
for item in bounded_work_units(input):
    check_deadline_and_quota()
    Построить стабильный ключ из tenant, kind и точного statement
    require(Ключ и каноническое представление однозначны)
    Удалить повторные ground keys, сохранить противоречия
    require(Нет совпадения ключа с разным содержимым)
    Вычислить область доступа по политике всех оснований
    require(Доступ непуст и текущий)
return validate_output(ScopedClaims)
on failure: discard_uncommitted_state(); return typed_error_or_valid_review()
```

**6. Выбор алгоритма и альтернативы:** Приоритет точного равенства над embedding clustering: семантическая дедупликация может стереть отрицание и различия редакций. Идентификатор не служит полномочием.

**7. Источник обоснования:** PROV-DM §5.2; проектный ADR-FTH-003. См. библиографию ниже. Источник не устанавливает проектные лимиты и не подтверждает реализацию.

**8. Контракт тестирования**

| ID | Условие и ожидаемый результат | Состояние |
|---|---|---|
| EVD-07-T1 | повтор окна → одна связь | NOT_RUN |
| EVD-07-T2 | разные редакции → разные evidence links | NOT_RUN |
| EVD-07-T3 | противоречащие statements → оба кандидата | NOT_RUN |
| EVD-07-T4 | пустой effective scope → DENIED | NOT_RUN |
| EVD-07-T5 | hash collision с разным payload → CONFLICT | NOT_RUN |

#### CMP-05.08 — Транзакционная фиксация и выдача кандидатов / ALINA-CMP05-ALG08

**1. Назначение:** Транзакционная фиксация и выдача кандидатов. Владелец CMP-05. Трасса TZ-M03/TZ-T03. Применяется на каждую попытку обработки соответствующего пакета.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| ScopedClaims | Текущий epoch, идемпотентность, строгая схема результата, durable receipt, запрет VERIFIED | CMP05Result → CMP-06 Graph Builder | ClaimStore, audit outbox, CMP-02 Policy |

**2. Информационное обеспечение**

| Переменная | Тип | Источник | Назначение |
|---|---|---|---|
| claims | ClaimCandidate[] | 05.07 | контракт результата |
| request_key | hex64 | локальная | связь tenant, profile, ordered block digests |
| receipt | internal DTO | ClaimStore | квитанция commit |
| epoch | uint | CMP-02 | повторная проверка |
| trace_id | string | ctx | аудит без текста |

**Постоянные:** идентификатор ALG08, утверждённые типы и enum. **Условно-постоянные:** Текущий epoch, идемпотентность, строгая схема результата, durable receipt, запрет VERIFIED. **Оперативные:** локальные значения таблицы, ограниченные контекстом tenant и попытки. Вход не мутировать. Секреты и содержимое не писать в трассировку.

**3. Выход:** CMP05Result → CMP-06 Graph Builder. При нарушениях — типизированный DomainError либо REVIEW_REQUIRED только в рамках валидного ClaimCandidate, если применимо. Никакого обхода проверки.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["ScopedClaims"] --> B["EvidenceCommitGate"]
 B -->|"Проверка или операция"| C["ClaimStore, audit outbox, CMP-02 Policy"]
 C -->|"Локальный результат"| B
 B -->|"CMP05Result"| D["CMP-06 Graph Builder"]
 B -->|"Ошибка или review"| E["Control gate"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class EvidenceCommitGate {
  +execute(ScopedClaims input) TypedResult
 }
 class ScopedClaims {
  +validate() bool
 }
 class CMP05Result {
  +validate() bool
 }
 EvidenceCommitGate ..> ScopedClaims
 EvidenceCommitGate ..> CMP05Result
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as EvidenceCommitGate
 participant C as ClaimStore, audit outbox, CMP-02 Policy
 participant D as CMP-06 Graph Builder
 A->>B: ScopedClaims
 B->>C: Валидировать весь результат и ключ повторения
 C-->>B: bounded result
 B->>B: Повторно проверить права и epoch в точке записи
 B->>B: Атомарно сохранить claims, links и outbox
 alt checks pass
  B-->>D: CMP05Result
 else gate fails
  B-->>A: typed error or valid review
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Схема и digest совпадают
 Received --> Rejected: input failure
 Checked --> Processed: Разрешение актуально
 Checked --> Rejected: operation failure
 Processed --> Ready: Квитанция получена
 Processed --> Review: unresolved
 Ready --> [*]
 Review --> [*]
 Rejected --> [*]
```

</details>


**4. Математическое обоснование и сложность:** commit_allowed = schema_valid ∧ policy_current ∧ idempotency_ok; atomic(claims,links,outbox). O(p+e) записей плюс транзакционная стоимость.

**5. Алгоритм**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Валидировать весь результат и ключ повторения"]
 A --> Q{"Схема и digest совпадают?"}
 Q -->|Да| B["Повторно проверить права и epoch в точке записи"]
 Q -->|Нет| X["Typed error или review"]
 B --> W{"Разрешение актуально?"}
 W -->|Да| C["Атомарно сохранить claims, links и outbox"]
 W -->|Нет| X
 C --> R{"Квитанция получена?"}
 R -->|Да| O["CMP05Result"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
input := validate_input(snapshot, ctx, pinned_profile)
for item in bounded_work_units(input):
    check_deadline_and_quota()
    Валидировать весь результат и ключ повторения
    require(Схема и digest совпадают)
    Повторно проверить права и epoch в точке записи
    require(Разрешение актуально)
    Атомарно сохранить claims, links и outbox
    require(Квитанция получена)
return validate_output(CMP05Result)
on failure: discard_uncommitted_state(); return typed_error_or_valid_review()
```

**6. Выбор алгоритма и альтернативы:** Не выпускать неподтверждённое хранилищем состояние. Успешный пустой массив допустим только после полной обработки валидного пакета без предложений; неполная обработка → typed error.

**7. Источник обоснования:** PROV-DM §5.1; NIST AI 600-1 MEASURE 2.9. См. библиографию ниже. Источник не устанавливает проектные лимиты и не подтверждает реализацию.

**8. Контракт тестирования**

| ID | Условие и ожидаемый результат | Состояние |
|---|---|---|
| EVD-08-T1 | отзыв между извлечением и записью → DENIED | NOT_RUN |
| EVD-08-T2 | сбой записи link → rollback | NOT_RUN |
| EVD-08-T3 | повтор идентичного запроса → тот же результат без дублей | NOT_RUN |
| EVD-08-T4 | один блок не обработан → не ok empty | NOT_RUN |
| EVD-08-T5 | полностью обработан без кандидатов → ok true, value [] | NOT_RUN |

### CMP-05 — информационная модель, контракт и критерии приёмки

<details>
<summary><strong>ERD — кандидаты и источники</strong> — раскрыть схему</summary>

```mermaid
erDiagram
 CLAIM ||--o{ EVIDENCE_LINK : contains
 SOURCE_EDITION ||--o{ EVIDENCE_LINK : identifies
 CLAIM ||--o{ CLAIM_RECEIPT : records
 CLAIM {
 string tenant_id PK
 string claim_id PK
 string kind
 string statement
 string status
 }
 EVIDENCE_LINK {
 string tenant_id PK
 string claim_id PK
 string source_id PK
 string edition_id PK
 string locator PK
 string fragment_sha256 PK
 }
 SOURCE_EDITION {
 string tenant_id PK
 string source_id PK
 string edition_id PK
 }
 CLAIM_RECEIPT {
 string tenant_id PK
 string receipt_id PK
 string claim_id FK
 string profile_revision
 }
```

</details>


| Порт | Вход | Выход | Ограничения |
|---|---|---|---|
| extract | CMP05Request | CMP05Result | ctx server-derived, blocks minItems 1, profile_revision обязателен |
| success | ClaimCandidate[] | CMP-06 | statement ≤ 16384 символов, kind OBSERVATION/INTERPRETATION/UNKNOWN, status CANDIDATE/REVIEW_REQUIRED |
| evidence | EvidenceLink | ClaimCandidate | claim_id, source_id, edition_id, locator, fragment_sha256 обязательны |
| failure | DomainError | caller | DENIED/BLOCKED/INVALID/CONFLICT/REVIEW_REQUIRED/NO_EVIDENCE/TIMEOUT, trace_id |

**Индексы и инварианты:** composite FK (tenant_id, claim_id) и (tenant_id, source_id, edition_id); отдельная защищённая квитанция span с offset и digest; no cross-tenant join. При записи verification_status, если задан, только CANDIDATE или REVIEW_REQUIRED. Никакого VERIFIED от CMP-05. Для evidence-less UNKNOWN отдельная область допуска определяется исходными разрешёнными блоками и политикой, не универсальным scope.

**Метрики:** precision = TP/(TP+FP), recall=TP/(TP+FN), F1=2PR/(P+R), нулевой знаменатель N/A с явным счётчиком. TP определяется независимой разметкой атомарного утверждения и валидного основания, а не модельной уверенностью. Exact span accuracy отдельно от semantic precision. Измерять latency p50/p95, долю отказов и долю неполных пакетов отдельно. Пороговые значения OPEN до утверждения корпуса и профиля. Корпус с русскоязычными документами, таблицами, OCR, отрицанием, неоднозначными сроками и adversarial cases. Разделить по source/edition, не по окнам, чтобы избежать leakage.

**Библиография и применимость:**
- Michele Banko, Michael J. Cafarella, Stephen Soderland, Matt Broadhead, Oren Etzioni. *Open Information Extraction from the Web*, IJCAI 2007, [публикация 429](https://ijcai.org/Abstract/07/429). Обоснование извлечения отношений без фиксированного словаря, не гарантия точности ALINA.
- Pranav Rajpurkar, Jian Zhang, Konstantin Lopyrev, Percy Liang. *SQuAD: 100,000+ Questions for Machine Comprehension of Text*, EMNLP 2016, pp. 2383–2392, [DOI 10.18653/v1/D16-1264](https://aclanthology.org/D16-1264/). Span-based подход и оценивание, не прямой benchmark для русских нормативных документов.
- Luc Moreau, Paolo Missier (ред.). *PROV-DM: The PROV Data Model*, W3C Recommendation 30.04.2013, [§5.1–5.2](https://www.w3.org/TR/prov-dm/#component1). Модель сущности, деятельности и происхождения.
- NIST AI 600-1, *Generative Artificial Intelligence Profile*, 2024, [§2.2 Confabulation и MEASURE 2.9](https://doi.org/10.6028/NIST.AI.600-1). Риск ложных утверждений и контроль, не подтверждение сертификации.

**Открытые ADR/ограничения:** формат канонической сериализации и span receipt, атомарность policy epoch и claim store, версия локальной модели, границы ресурсов, утверждение разметки и критериев качества. До реализации уточнить транзакционный протокол. Нотации — проектные IDEF0/ICOM, DFD, UML и ERD, блок-схемы ориентированы на ГОСТ 19.701-90, документ структурирован с учётом ГОСТ Р 59795-2021. Формальное соответствие и независимая графическая экспертиза не установлены.

**Итог:** 8 подблоков, 40 проектных тестовых оракулов. Реализация, исполняемые тесты, интеграция, CI, квалификация — NOT_RUN / NOT_QUALIFIED.

## CMP-06 — Graph Builder (MVP)
**Трасса:** TZ-M03 → TZ-T03, TZ-T07; ADR-FTH-003, ADR-FTH-009; источники: [PROV](https://www.w3.org/TR/prov-dm/#term-Derivation), [GRAPH](https://arxiv.org/abs/2404.16130). Контракт: `CMP06Request` / `CMP06Result`.

### DFD
```mermaid
flowchart TD
  A["Evidence Extractor"] -->|"GraphDelta"| C["CMP-06 Graph Builder"]
  C -->|"upsert stable claim keys and typed edges, retain contradiction"| X["GraphProjection"]
  X -->|"bounded result"| C
  C -->|"stage graph revision and count/digest"| D[("GraphStore")]
  D -->|"revision"| C
  C -->|"GraphRevision or DomainError"| A
```
### UML class (проектный интерфейс)
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class GraphBuilderService {
  +apply(CMP06Request request) CMP06Result
 }
 class GraphProjection {
  +applyAuthorized()
 }
 class GraphStore {
  +readScoped()
  +persistReceipt()
 }
 GraphBuilderService --> GraphProjection : invokes
 GraphBuilderService --> GraphStore : scoped persistence
 GraphBuilderService ..> CMP06Request
 GraphBuilderService ..> CMP06Result
```

</details>
### UML sequence
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Evidence Extractor
 participant C as CMP-06
 participant P as Policy and Audit
 participant X as GraphProjection
 participant D as GraphStore
 A->>C: apply request
 C->>P: verify authority and epoch
 alt denied or stale
  C-->>A: typed error, redacted trace
 else permitted
  C->>X: check base revision and ground visibility
  X-->>C: upsert stable claim keys and typed edges, retain contradiction
  C->>P: recheck dependencies and receipt
  alt gate fails
   C-->>A: BLOCKED or REVIEW_REQUIRED
  else gate passes
   C->>D: stage graph revision and count/digest
   D-->>C: durable result or receipt
   C-->>A: GraphRevision
  end
 end
```

</details>
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + revision`; основная идентичность: `revision`. Логические PK/FK/кардинальности: GraphRevision:(tenant,rev); Node:(tenant,rev,claim); Edge FK both nodes; Ground FK claim.
- Алгоритм: check base revision and ground visibility → upsert stable claim keys and typed edges; retain contradiction → stage graph revision and count/digest.
- Расчёт: edge scope = intersection endpoints and grounds; upsert O(V+E) average key lookup. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: cross-tenant merge or orphan edge → reject; no partial publication.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `GraphRevision`, привязанный к `revision`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T03, TZ-T07; runtime NOT_RUN.

### CMP-06 — детализация 06.01–06.08 (09.12.2026)

**Статус:** DESIGN / REVIEW_REQUIRED. TZ-M03 → TZ-T03, TZ-T07, ADR-FTH-003/009. Важное ограничение: существующий внешний контракт — граф утверждений ClaimCandidate с отношениями GraphEdge, не полноценная онтология сущностей. Расширение Entity/EntityRelation требует согласованного изменения схемы и ТЗ. CMP-05 выдаёт ClaimCandidate[], а CMP-06 принимает GraphDelta: сборку дельты с expected revision выполняет доверенный оркестратор, не модель. Источник рёбер должен быть явно указан и проверен; отсутствие рёбер допустимо. Пустой результат CMP-05 не вызывает CMP-06.

<details>
<summary><strong>Структурная схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["Trusted orchestration"] --> B["06.01 DeltaGate"]
 B --> C["06.02 GroundResolver"]
 C --> D["06.03 NodeIdentity"]
 D --> E["06.04 RelationValidator"]
 E --> F["06.05 ConflictPreserver"]
 F --> G["06.06 ScopeGate"]
 G --> H["06.07 RevisionAssembler"]
 H --> I["06.08 CommitGate"]
 I --> J["CMP-07: GraphRevision"]
 B & C & D & E & F & G & H & I --> K["DomainError"]
```

</details>


**Общие условия:** внутренние DTO несут tenant, immutable base snapshot, delta, policy revision, revocation epoch, deadline и trace_id; не расширяют публичную схему. Все проходы по коллекциям ограничены размером и deadline. Политика по умолчанию запрещает доступ. Сбой любой обязательной проверки не меняет head и не публикует фрагменты дельты. Допустимые лимиты и SLO — OPEN до согласования. Никакого сетевого вызова модели, автоматического VERIFIED или утечки скрытых идентификаторов.

#### CMP-06.01 — Допуск дельты и фиксация базовой ревизии / ALINA-CMP06-ALG01

**1. Назначение:** Допуск дельты и фиксация базовой ревизии. Владелец CMP-06, трасса TZ-M03/TZ-T03/TZ-T07, ADR-FTH-003/009.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| CMP06Request | Policy, immutable base, typed schema, deadline | AuthorizedDelta → 06.02 | CMP-02 Policy, GraphStore |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| ctx | ServerContext | серверный контекст |
| delta | GraphDelta | входная дельта |
| expected_revision | string | версия клиента |
| base_revision | string | версия дельты |
| head | string | текущая версия |

**Источники:** контекст из CMP-02, дельта из доверенного оркестратора, кандидаты из CMP-05, версии из GraphStore, остальные значения вычисляются в DeltaGate. **Постоянные:** ALG01, schema enum и типы ошибок. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** AuthorizedDelta → 06.02. Ошибка → DomainError, без изменения head (кроме подтверждённого атомарного commit). Trace только технические метаданные.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["CMP06Request"] --> B["DeltaGate"]
 B -->|"Проверка"| C["CMP-02 Policy, GraphStore"]
 C -->|"Scoped result"| B
 B -->|"AuthorizedDelta"| D["06.02"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class DeltaGate {
  +execute(CMP06Request input) TypedResult
 }
 class CMP06Request {
  +validate() bool
 }
 class AuthorizedDelta {
  +validate() bool
 }
 DeltaGate ..> CMP06Request
 DeltaGate ..> AuthorizedDelta
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as DeltaGate
 participant C as CMP-02 Policy, GraphStore
 participant D as 06.02
 A->>B: CMP06Request
 B->>C: Проверить DTO и бюджет
 C-->>B: scoped snapshot
 B->>B: Проверить полномочия на запись
 B->>B: Сверить expected, base и head
 alt checks pass
  B-->>D: AuthorizedDelta
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Схема корректна
 Received --> Rejected: input failure
 Checked --> Processed: Разрешение актуально
 Checked --> Rejected: operation failure
 Processed --> Ready: Все ревизии равны
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** allow = valid ∧ authorized ∧ expected_revision = base_revision = head. O(V+E) structural checks.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить DTO и бюджет"]
 A --> Q{"Схема корректна?"}
 Q -->|Да| B["Проверить полномочия на запись"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Разрешение актуально?"}
 W -->|Да| C["Сверить expected, base и head"]
 W -->|Нет| X
 C --> R{"Все ревизии равны?"}
 R -->|Да| O["AuthorizedDelta"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Проверить DTO и бюджет
require(Схема корректна)
Проверить полномочия на запись
require(Разрешение актуально)
Сверить expected, base и head
require(Все ревизии равны)
return validate_output(AuthorizedDelta)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** Оптимистическая проверка предотвращает потерю обновлений, повторить CAS при commit. Инициализация пустого графа требует заранее зарегистрированного genesis revision, не специальной строки клиента.

**7. Источник:** Kung, Robinson 1981 §2–3. См. библиографию ниже. Ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| GRF-01-T1 | чужой tenant → DENIED | NOT_RUN |
| GRF-01-T2 | base != expected → CONFLICT | NOT_RUN |
| GRF-01-T3 | head изменён → CONFLICT | NOT_RUN |
| GRF-01-T4 | claims пуст → INVALID | NOT_RUN |
| GRF-01-T5 | валидная дельта → AuthorizedDelta | NOT_RUN |

#### CMP-06.02 — Разрешение кандидатов и оснований / ALINA-CMP06-ALG02

**1. Назначение:** Разрешение кандидатов и оснований. Владелец CMP-06, трасса TZ-M03/TZ-T03/TZ-T07, ADR-FTH-003/009.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| AuthorizedDelta | Policy, immutable base, typed schema, deadline | GroundedDelta → 06.03 | CMP-05 ClaimStore, CMP-04 RepresentationStore |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| claim_id | string | ключ кандидата |
| evidence | EvidenceLink[] | основания |
| digest | hex64 | целостность |
| scope | string[] | область доступа |
| snapshot | record | каноничная запись |

**Источники:** контекст из CMP-02, дельта из доверенного оркестратора, кандидаты из CMP-05, версии из GraphStore, остальные значения вычисляются в ClaimGroundResolver. **Постоянные:** ALG02, schema enum и типы ошибок. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** GroundedDelta → 06.03. Ошибка → DomainError, без изменения head (кроме подтверждённого атомарного commit). Trace только технические метаданные.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["AuthorizedDelta"] --> B["ClaimGroundResolver"]
 B -->|"Проверка"| C["CMP-05 ClaimStore, CMP-04 RepresentationStore"]
 C -->|"Scoped result"| B
 B -->|"GroundedDelta"| D["06.03"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ClaimGroundResolver {
  +execute(AuthorizedDelta input) TypedResult
 }
 class AuthorizedDelta {
  +validate() bool
 }
 class GroundedDelta {
  +validate() bool
 }
 ClaimGroundResolver ..> AuthorizedDelta
 ClaimGroundResolver ..> GroundedDelta
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as ClaimGroundResolver
 participant C as CMP-05 ClaimStore, CMP-04 RepresentationStore
 participant D as 06.03
 A->>B: AuthorizedDelta
 B->>C: Получить каноничные claims по tenant и ID
 C-->>B: scoped snapshot
 B->>B: Сверить фактический payload и все evidence links
 B->>B: Проверить доступ и актуальность источников
 alt checks pass
  B-->>D: GroundedDelta
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Каждый ID найден
 Received --> Rejected: input failure
 Checked --> Processed: Основания совпадают
 Checked --> Rejected: operation failure
 Processed --> Ready: Всё разрешено
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** ∀c: canonical(c)=store(c) ∧ ∀e∈E(c): resolve(e)∧allow(e). O(V+G+B) с G ссылками и B байтами проверки.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Получить каноничные claims по tenant и ID"]
 A --> Q{"Каждый ID найден?"}
 Q -->|Да| B["Сверить фактический payload и все evidence links"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Основания совпадают?"}
 W -->|Да| C["Проверить доступ и актуальность источников"]
 W -->|Нет| X
 C --> R{"Всё разрешено?"}
 R -->|Да| O["GroundedDelta"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Получить каноничные claims по tenant и ID
require(Каждый ID найден)
Сверить фактический payload и все evidence links
require(Основания совпадают)
Проверить доступ и актуальность источников
require(Всё разрешено)
return validate_output(GroundedDelta)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** Не принимать декларативный digest от вызывающего как доказательство. UNKNOWN без evidence допустим только в review и не может служить самостоятельным доказательством отношения.

**7. Источник:** Moreau, Missier PROV-DM §5.2. См. библиографию ниже. Ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| GRF-02-T1 | подмена statement → CONFLICT | NOT_RUN |
| GRF-02-T2 | чужая редакция → DENIED или BLOCKED | NOT_RUN |
| GRF-02-T3 | неразрешённый locator → REVIEW_REQUIRED | NOT_RUN |
| GRF-02-T4 | OBSERVATION без evidence → INVALID | NOT_RUN |
| GRF-02-T5 | валидные основания → GroundedDelta | NOT_RUN |

#### CMP-06.03 — Идентичность вершин и нормализация / ALINA-CMP06-ALG03

**1. Назначение:** Идентичность вершин и нормализация. Владелец CMP-06, трасса TZ-M03/TZ-T03/TZ-T07, ADR-FTH-003/009.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| GroundedDelta | Policy, immutable base, typed schema, deadline | NodeProjection → 06.04 | ClaimStore, identity index |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| tenant_id | string | namespace |
| claim_id | string | стабильный ключ CMP-05 |
| statement | string | точное содержание |
| canonical_payload | bytes | сравнение |
| node_map | map | локальный индекс |

**Источники:** контекст из CMP-02, дельта из доверенного оркестратора, кандидаты из CMP-05, версии из GraphStore, остальные значения вычисляются в ClaimIdentityResolver. **Постоянные:** ALG03, schema enum и типы ошибок. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** NodeProjection → 06.04. Ошибка → DomainError, без изменения head (кроме подтверждённого атомарного commit). Trace только технические метаданные.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["GroundedDelta"] --> B["ClaimIdentityResolver"]
 B -->|"Проверка"| C["ClaimStore, identity index"]
 C -->|"Scoped result"| B
 B -->|"NodeProjection"| D["06.04"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ClaimIdentityResolver {
  +execute(GroundedDelta input) TypedResult
 }
 class GroundedDelta {
  +validate() bool
 }
 class NodeProjection {
  +validate() bool
 }
 ClaimIdentityResolver ..> GroundedDelta
 ClaimIdentityResolver ..> NodeProjection
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as ClaimIdentityResolver
 participant C as ClaimStore, identity index
 participant D as 06.04
 A->>B: GroundedDelta
 B->>C: Построить индекс по tenant и claim_id
 C-->>B: scoped snapshot
 B->>B: Сопоставить существующие вершины с payload
 B->>B: Сохранить отдельные утверждения и редакции
 alt checks pass
  B-->>D: NodeProjection
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Ключи уникальны
 Received --> Rejected: input failure
 Checked --> Processed: Совпадения не конфликтуют
 Checked --> Rejected: operation failure
 Processed --> Ready: Не потеряны различия
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** key=(tenant_id,claim_id), equality=canonical payload match. O(V) expected hash lookup, O(V log V) при сортировке.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Построить индекс по tenant и claim_id"]
 A --> Q{"Ключи уникальны?"}
 Q -->|Да| B["Сопоставить существующие вершины с payload"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Совпадения не конфликтуют?"}
 W -->|Да| C["Сохранить отдельные утверждения и редакции"]
 W -->|Нет| X
 C --> R{"Не потеряны различия?"}
 R -->|Да| O["NodeProjection"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Построить индекс по tenant и claim_id
require(Ключи уникальны)
Сопоставить существующие вершины с payload
require(Совпадения не конфликтуют)
Сохранить отдельные утверждения и редакции
require(Не потеряны различия)
return validate_output(NodeProjection)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** MVP — граф утверждений, а не произвольный entity граф: нет Entity DTO. Имена и алиасы можно хранить только в закрытой аналитической проекции как кандидаты, автоматический merge запрещён. Fellegi–Sunter сравнивать в FULL после калибровки.

**7. Источник:** Fellegi, Sunter 1969; Edge et al. 2024 §3. См. библиографию ниже. Ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| GRF-03-T1 | один ID разный payload → CONFLICT | NOT_RUN |
| GRF-03-T2 | одинаковое имя разных людей → не merge | NOT_RUN |
| GRF-03-T3 | отрицание и позитив → отдельные узлы | NOT_RUN |
| GRF-03-T4 | повтор каноничной записи → reuse | NOT_RUN |
| GRF-03-T5 | два tenants с одним ID → раздельные ключи | NOT_RUN |

#### CMP-06.04 — Проверка типизированных рёбер / ALINA-CMP06-ALG04

**1. Назначение:** Проверка типизированных рёбер. Владелец CMP-06, трасса TZ-M03/TZ-T03/TZ-T07, ADR-FTH-003/009.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| NodeProjection | Policy, immutable base, typed schema, deadline | ValidatedEdges → 06.05 | GraphProjection, semantic review adapter |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| edge_id | string | ключ ребра |
| from_claim_id | string | начало |
| to_claim_id | string | конец |
| relation | enum | SUPPORTS REFUTES RELATED |
| ground_claim_ids | string[] | основания |

**Источники:** контекст из CMP-02, дельта из доверенного оркестратора, кандидаты из CMP-05, версии из GraphStore, остальные значения вычисляются в RelationValidator. **Постоянные:** ALG04, schema enum и типы ошибок. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** ValidatedEdges → 06.05. Ошибка → DomainError, без изменения head (кроме подтверждённого атомарного commit). Trace только технические метаданные.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["NodeProjection"] --> B["RelationValidator"]
 B -->|"Проверка"| C["GraphProjection, semantic review adapter"]
 C -->|"Scoped result"| B
 B -->|"ValidatedEdges"| D["06.05"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class RelationValidator {
  +execute(NodeProjection input) TypedResult
 }
 class NodeProjection {
  +validate() bool
 }
 class ValidatedEdges {
  +validate() bool
 }
 RelationValidator ..> NodeProjection
 RelationValidator ..> ValidatedEdges
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as RelationValidator
 participant C as GraphProjection, semantic review adapter
 participant D as 06.05
 A->>B: NodeProjection
 B->>C: Разрешить концы и основания в объединённом snapshot
 C-->>B: scoped snapshot
 B->>B: Проверить тип, направление и смысл отношения
 B->>B: Сверить уникальность edge_id и payload
 alt checks pass
  B-->>D: ValidatedEdges
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Все ссылки существуют
 Received --> Rejected: input failure
 Checked --> Processed: Есть достаточные основания
 Checked --> Rejected: operation failure
 Processed --> Ready: Нет конфликта ключа
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** ∀e: from,to ∈ V_base∪V_delta ∧ grounds⊆V ∧ |grounds|≥1. O(E+G) lookup; semantic cost измеряется отдельно.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Разрешить концы и основания в объединённом snapshot"]
 A --> Q{"Все ссылки существуют?"}
 Q -->|Да| B["Проверить тип, направление и смысл отношения"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Есть достаточные основания?"}
 W -->|Да| C["Сверить уникальность edge_id и payload"]
 W -->|Нет| X
 C --> R{"Нет конфликта ключа?"}
 R -->|Да| O["ValidatedEdges"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Разрешить концы и основания в объединённом snapshot
require(Все ссылки существуют)
Проверить тип, направление и смысл отношения
require(Есть достаточные основания)
Сверить уникальность edge_id и payload
require(Нет конфликта ключа)
return validate_output(ValidatedEdges)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** Рёбра объявлены во входной GraphDelta, компонент валидирует, не выдумывает их. RELATED не означает причинность, SUPPORTS направленное, REFUTES не устанавливает истинность. Неуверенный edge → REVIEW_REQUIRED, без публикации дельты.

**7. Источник:** Edge et al. 2024 §3; PROV-DM §5.2. См. библиографию ниже. Ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| GRF-04-T1 | несуществующий конец → INVALID | NOT_RUN |
| GRF-04-T2 | пустые grounds → INVALID | NOT_RUN |
| GRF-04-T3 | неподкреплённое SUPPORTS → REVIEW_REQUIRED | NOT_RUN |
| GRF-04-T4 | дубли ID с разным relation → CONFLICT | NOT_RUN |
| GRF-04-T5 | валидное направленное ребро → ValidatedEdges | NOT_RUN |

#### CMP-06.05 — Сохранение противоречий и ограничение выводов / ALINA-CMP06-ALG05

**1. Назначение:** Сохранение противоречий и ограничение выводов. Владелец CMP-06, трасса TZ-M03/TZ-T03/TZ-T07, ADR-FTH-003/009.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| ValidatedEdges | Policy, immutable base, typed schema, deadline | ConflictAwareProjection → 06.06 | GraphProjection, review ledger |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| relation | enum | тип ребра |
| from_claim_id | string | утверждение A |
| to_claim_id | string | утверждение B |
| ground_ids | string[] | ссылки |
| review_reason | string | причина |

**Источники:** контекст из CMP-02, дельта из доверенного оркестратора, кандидаты из CMP-05, версии из GraphStore, остальные значения вычисляются в ConflictPreserver. **Постоянные:** ALG05, schema enum и типы ошибок. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** ConflictAwareProjection → 06.06. Ошибка → DomainError, без изменения head (кроме подтверждённого атомарного commit). Trace только технические метаданные.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["ValidatedEdges"] --> B["ConflictPreserver"]
 B -->|"Проверка"| C["GraphProjection, review ledger"]
 C -->|"Scoped result"| B
 B -->|"ConflictAwareProjection"| D["06.06"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ConflictPreserver {
  +execute(ValidatedEdges input) TypedResult
 }
 class ValidatedEdges {
  +validate() bool
 }
 class ConflictAwareProjection {
  +validate() bool
 }
 ConflictPreserver ..> ValidatedEdges
 ConflictPreserver ..> ConflictAwareProjection
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as ConflictPreserver
 participant C as GraphProjection, review ledger
 participant D as 06.06
 A->>B: ValidatedEdges
 B->>C: Сопоставить входящие REFUTES и SUPPORTS
 C-->>B: scoped snapshot
 B->>B: Разделить несовместимые утверждения по контексту
 B->>B: Сохранить оба утверждения без выбора истины
 alt checks pass
  B-->>D: ConflictAwareProjection
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Утверждения и основания доступны
 Received --> Rejected: input failure
 Checked --> Processed: Не потеряны отрицание и время
 Checked --> Rejected: operation failure
 Processed --> Ready: Нет автоматического VERIFIED
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** G' = G ∪ Δ без удаления противоположных claims. REFUTES(A,B) не имплицирует false(B). O(E+G) при индексах.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Сопоставить входящие REFUTES и SUPPORTS"]
 A --> Q{"Утверждения и основания доступны?"}
 Q -->|Да| B["Разделить несовместимые утверждения по контексту"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Не потеряны отрицание и время?"}
 W -->|Да| C["Сохранить оба утверждения без выбора истины"]
 W -->|Нет| X
 C --> R{"Нет автоматического VERIFIED?"}
 R -->|Да| O["ConflictAwareProjection"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Сопоставить входящие REFUTES и SUPPORTS
require(Утверждения и основания доступны)
Разделить несовместимые утверждения по контексту
require(Не потеряны отрицание и время)
Сохранить оба утверждения без выбора истины
require(Нет автоматического VERIFIED)
return validate_output(ConflictAwareProjection)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** Не применять правило последней записи или majority vote. Конфликт может быть обусловлен периодом, редакцией либо областью применимости. Экспертная проверка вне CMP-06.

**7. Источник:** Edge et al. 2024 §3; PROV-DM §5.2. См. библиографию ниже. Ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| GRF-05-T1 | две версии нормы → обе сохранены | NOT_RUN |
| GRF-05-T2 | REFUTES не удаляет target | NOT_RUN |
| GRF-05-T3 | SUPPORTS и REFUTES сосуществуют | NOT_RUN |
| GRF-05-T4 | различие времени → не сливать | NOT_RUN |
| GRF-05-T5 | цикл отношений допустим без рекурсивного вывода | NOT_RUN |

#### CMP-06.06 — Расчёт эффективных прав графа / ALINA-CMP06-ALG06

**1. Назначение:** Расчёт эффективных прав графа. Владелец CMP-06, трасса TZ-M03/TZ-T03/TZ-T07, ADR-FTH-003/009.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| ConflictAwareProjection | Policy, immutable base, typed schema, deadline | ScopedProjection → 06.07 | CMP-02 Policy, source/claim ACL |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| node_scope | string[] | права вершины |
| edge_scope | string[] | права ребра |
| grounds | string[] | кандидаты оснований |
| epoch | uint | ревокация |
| effective_scope | set | семантический допуск |

**Источники:** контекст из CMP-02, дельта из доверенного оркестратора, кандидаты из CMP-05, версии из GraphStore, остальные значения вычисляются в GraphScopeGate. **Постоянные:** ALG06, schema enum и типы ошибок. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** ScopedProjection → 06.07. Ошибка → DomainError, без изменения head (кроме подтверждённого атомарного commit). Trace только технические метаданные.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["ConflictAwareProjection"] --> B["GraphScopeGate"]
 B -->|"Проверка"| C["CMP-02 Policy, source/claim ACL"]
 C -->|"Scoped result"| B
 B -->|"ScopedProjection"| D["06.07"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class GraphScopeGate {
  +execute(ConflictAwareProjection input) TypedResult
 }
 class ConflictAwareProjection {
  +validate() bool
 }
 class ScopedProjection {
  +validate() bool
 }
 GraphScopeGate ..> ConflictAwareProjection
 GraphScopeGate ..> ScopedProjection
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as GraphScopeGate
 participant C as CMP-02 Policy, source/claim ACL
 participant D as 06.07
 A->>B: ConflictAwareProjection
 B->>C: Разрешить оба конца ребра
 C-->>B: scoped snapshot
 B->>B: Пересечь полномочия с основаниями и заявленным scope
 B->>B: Проверить текущий epoch и непустой допуск
 alt checks pass
  B-->>D: ScopedProjection
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Оба конца доступны
 Received --> Rejected: input failure
 Checked --> Processed: Область не расширена
 Checked --> Rejected: operation failure
 Processed --> Ready: Политика актуальна
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** Auth(edge)⊆Auth(from)∩Auth(to)∩⋂Auth(ground)∩Auth(declared). O(E+G) policy evaluations, не пересекать строковые ACL без семантики.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Разрешить оба конца ребра"]
 A --> Q{"Оба конца доступны?"}
 Q -->|Да| B["Пересечь полномочия с основаниями и заявленным scope"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Область не расширена?"}
 W -->|Да| C["Проверить текущий epoch и непустой допуск"]
 W -->|Нет| X
 C --> R{"Политика актуальна?"}
 R -->|Да| O["ScopedProjection"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Разрешить оба конца ребра
require(Оба конца доступны)
Пересечь полномочия с основаниями и заявленным scope
require(Область не расширена)
Проверить текущий epoch и непустой допуск
require(Политика актуальна)
return validate_output(ScopedProjection)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** Нельзя раскрывать существование скрытого узла через степень, counts или ошибки. GraphRevision агрегаты доступны только полномочному владельцу ревизии, иначе DENIED. CMP-07 повторно проверяет политику при чтении.

**7. Источник:** Проектный ADR-FTH-009; PROV-DM §5.2. См. библиографию ниже. Ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| GRF-06-T1 | скрытый конец → DENIED | NOT_RUN |
| GRF-06-T2 | скрытый ground → DENIED | NOT_RUN |
| GRF-06-T3 | заявленный scope шире → DENIED или сужение по политике | NOT_RUN |
| GRF-06-T4 | отзыв epoch → DENIED | NOT_RUN |
| GRF-06-T5 | все разрешены → ScopedProjection | NOT_RUN |

#### CMP-06.07 — Формирование неизменяемой ревизии / ALINA-CMP06-ALG07

**1. Назначение:** Формирование неизменяемой ревизии. Владелец CMP-06, трасса TZ-M03/TZ-T03/TZ-T07, ADR-FTH-003/009.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| ScopedProjection | Policy, immutable base, typed schema, deadline | StagedRevision → 06.08 | Canonical serializer, GraphStore staging |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| base_revision | string | родитель |
| claims | map | логические вершины |
| edges | map | логические рёбра |
| digest | hex64 | каноничный хеш |
| claim_count, edge_count | uint | счётчики |

**Источники:** контекст из CMP-02, дельта из доверенного оркестратора, кандидаты из CMP-05, версии из GraphStore, остальные значения вычисляются в RevisionAssembler. **Постоянные:** ALG07, schema enum и типы ошибок. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** StagedRevision → 06.08. Ошибка → DomainError, без изменения head (кроме подтверждённого атомарного commit). Trace только технические метаданные.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["ScopedProjection"] --> B["RevisionAssembler"]
 B -->|"Проверка"| C["Canonical serializer, GraphStore staging"]
 C -->|"Scoped result"| B
 B -->|"StagedRevision"| D["06.08"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class RevisionAssembler {
  +execute(ScopedProjection input) TypedResult
 }
 class ScopedProjection {
  +validate() bool
 }
 class StagedRevision {
  +validate() bool
 }
 RevisionAssembler ..> ScopedProjection
 RevisionAssembler ..> StagedRevision
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as RevisionAssembler
 participant C as Canonical serializer, GraphStore staging
 participant D as 06.08
 A->>B: ScopedProjection
 B->>C: Собрать логический snapshot из base и delta
 C-->>B: scoped snapshot
 B->>B: Сортировать каноничные записи по ключам
 B->>B: Рассчитать digest и полные counts
 alt checks pass
  B-->>D: StagedRevision
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Нет orphan edges
 Received --> Rejected: input failure
 Checked --> Processed: Сериализация однозначна
 Checked --> Rejected: operation failure
 Processed --> Ready: Метаданные согласованы
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** digest=SHA256(canonical(tenant,base,policy_revision,sorted claims,sorted edges)). O((V+E)log(V+E)+B) full snapshot. Counts — уникальные ключи всей ревизии, не дельты.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Собрать логический snapshot из base и delta"]
 A --> Q{"Нет orphan edges?"}
 Q -->|Да| B["Сортировать каноничные записи по ключам"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Сериализация однозначна?"}
 W -->|Да| C["Рассчитать digest и полные counts"]
 W -->|Нет| X
 C --> R{"Метаданные согласованы?"}
 R -->|Да| O["StagedRevision"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Собрать логический snapshot из base и delta
require(Нет orphan edges)
Сортировать каноничные записи по ключам
require(Сериализация однозначна)
Рассчитать digest и полные counts
require(Метаданные согласованы)
return validate_output(StagedRevision)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** Полный каноничный snapshot выбран ради проверяемости MVP, copy-on-write и Merkle — варианты масштабирования. Канонизация и перенос между СУБД требуют ADR, не утверждать хеш из произвольного JSON.

**7. Источник:** Moreau, Missier PROV-DM §5.1; проектный ADR-FTH-003. См. библиографию ниже. Ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| GRF-07-T1 | перестановка входа → тот же digest при одинаковой семантике | NOT_RUN |
| GRF-07-T2 | изменение relation → другой digest | NOT_RUN |
| GRF-07-T3 | orphan edge → INVALID | NOT_RUN |
| GRF-07-T4 | повтор узла → count без дубля | NOT_RUN |
| GRF-07-T5 | полный snapshot → StagedRevision | NOT_RUN |

#### CMP-06.08 — Атомарная фиксация ревизии и передача индексу / ALINA-CMP06-ALG08

**1. Назначение:** Атомарная фиксация ревизии и передача индексу. Владелец CMP-06, трасса TZ-M03/TZ-T03/TZ-T07, ADR-FTH-003/009.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| StagedRevision | Policy, immutable base, typed schema, deadline | CMP06Result → CMP-07 Index Builder | GraphStore, policy fence, outbox |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| expected_revision | string | CAS |
| revision | string | новая ревизия |
| digest | hex64 | проверяемый snapshot |
| epoch | uint | policy fence |
| receipt | record | квитанция commit |

**Источники:** контекст из CMP-02, дельта из доверенного оркестратора, кандидаты из CMP-05, версии из GraphStore, остальные значения вычисляются в GraphCommitGate. **Постоянные:** ALG08, schema enum и типы ошибок. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** CMP06Result → CMP-07 Index Builder. Ошибка → DomainError, без изменения head (кроме подтверждённого атомарного commit). Trace только технические метаданные.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["StagedRevision"] --> B["GraphCommitGate"]
 B -->|"Проверка"| C["GraphStore, policy fence, outbox"]
 C -->|"Scoped result"| B
 B -->|"CMP06Result"| D["CMP-07 Index Builder"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class GraphCommitGate {
  +execute(StagedRevision input) TypedResult
 }
 class StagedRevision {
  +validate() bool
 }
 class CMP06Result {
  +validate() bool
 }
 GraphCommitGate ..> StagedRevision
 GraphCommitGate ..> CMP06Result
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as GraphCommitGate
 participant C as GraphStore, policy fence, outbox
 participant D as CMP-07 Index Builder
 A->>B: StagedRevision
 B->>C: Валидировать результирующий DTO и ключ повтора
 C-->>B: scoped snapshot
 B->>B: Повторно проверить epoch и head в точке записи
 B->>B: Атомарно записать revision и outbox, обновить head
 alt checks pass
  B-->>D: CMP06Result
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Схема и receipt key корректны
 Received --> Rejected: input failure
 Checked --> Processed: Fence и CAS действуют
 Checked --> Rejected: operation failure
 Processed --> Ready: Commit подтверждён
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** CAS(head,expected,new_revision) ∧ epoch_current; атомарность revision+head+outbox. O(V+E) writes full snapshot, либо delta при измеряемой COW реализации.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Валидировать результирующий DTO и ключ повтора"]
 A --> Q{"Схема и receipt key корректны?"}
 Q -->|Да| B["Повторно проверить epoch и head в точке записи"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Fence и CAS действуют?"}
 W -->|Да| C["Атомарно записать revision и outbox, обновить head"]
 W -->|Нет| X
 C --> R{"Commit подтверждён?"}
 R -->|Да| O["CMP06Result"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Валидировать результирующий DTO и ключ повтора
require(Схема и receipt key корректны)
Повторно проверить epoch и head в точке записи
require(Fence и CAS действуют)
Атомарно записать revision и outbox, обновить head
require(Commit подтверждён)
return validate_output(CMP06Result)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** Не публиковать частично записанный граф. Повтор по ключу запроса после commit возвращает прежнюю квитанцию только при актуальном доступе, не конфликтует с новым head. При неоднозначном исходе проверить receipt, не повторять запись вслепую.

**7. Источник:** Kung, Robinson 1981 §2–3; PROV-DM §5.1. См. библиографию ниже. Ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| GRF-08-T1 | две конкурентные дельты → одна CAS победа | NOT_RUN |
| GRF-08-T2 | отзыв перед commit → DENIED | NOT_RUN |
| GRF-08-T3 | сбой outbox → rollback | NOT_RUN |
| GRF-08-T4 | повтор после commit → прежняя ревизия без дублей | NOT_RUN |
| GRF-08-T5 | валидная ревизия → ok true и downstream receipt | NOT_RUN |

### CMP-06 — информационная модель и интерфейсы

<details>
<summary><strong>ERD — логическая ревизия</strong> — раскрыть схему</summary>

```mermaid
erDiagram
 GRAPH_REVISION ||--o{ GRAPH_NODE : contains
 GRAPH_REVISION ||--o{ GRAPH_EDGE : contains
 GRAPH_NODE ||--o{ GRAPH_EDGE : originates
 GRAPH_NODE ||--o{ GRAPH_EDGE : terminates
 GRAPH_EDGE ||--|{ EDGE_GROUND : cites
 GRAPH_NODE ||--o{ EDGE_GROUND : grounds
 GRAPH_REVISION {
 string tenant_id PK
 string revision PK
 string parent_revision
 string digest
 string policy_revision
 }
 GRAPH_NODE {
 string tenant_id PK
 string revision PK
 string claim_id PK
 }
 GRAPH_EDGE {
 string tenant_id PK
 string revision PK
 string edge_id PK
 string from_claim_id FK
 string to_claim_id FK
 string relation
 }
 EDGE_GROUND {
 string tenant_id PK
 string revision PK
 string edge_id PK
 string ground_claim_id PK
 }
```

</details>


| Порт | Вход | Выход | Правило |
|---|---|---|---|
| apply | CMP06Request | CMP06Result | ctx, delta, expected_revision обязательны |
| GraphDelta | base_revision, claims, edges | staged projection | claims minItems 1, edges minItems 0 |
| GraphEdge | edge_id, from_claim_id, to_claim_id, relation, ground_claim_ids, acl_scope | typed edge | relation SUPPORTS/REFUTES/RELATED, grounds и scope непусты |
| GraphRevision | snapshot receipt | CMP-07 | revision, tenant_id, digest, claim_count, edge_count, policy_revision |
| Ошибка | fail-closed gate | DomainError | trace_id, код схемы |

**Индексы и ограничения:** все FK составные с tenant/revision, оба конца и основания ребра существуют в одном логическом snapshot. Глобальный head видим только полномочному субъекту, claim_count и edge_count нельзя выдавать неавторизованному читателю. Граф не является системой полномочий, CMP-02 остаётся источником решений. Источник каждой вершины — неизменяемая запись CMP-05 с evidence. Успешная запись должна иметь durable receipt и outbox для CMP-07, точное включение отзыва в транзакционный fence требует отдельного ADR.

**Тестирование качества и производительности:** orphan_rate = orphan_edges / edges, при нуле N/A, обязательный инвариант orphan_edges=0. CrossTenantLeaks=0 для отрицательных тестов. Relation precision/recall/F1 по независимой разметке направленных отношений и оснований. Измерять latency p50/p95, CAS conflict rate, объём snapshot и outbox lag. Не утверждать целевые значения без профиля и корпуса. Проверить конкуренцию, повтор после commit и revocation race. Все 40 оракулов NOT_RUN.

**Библиография:**
- Darren Edge, Ha Trinh, Newman Cheng, Joshua Bradley, Alex Chao, Apurva Mody, Steven Truitt, Dasha Metropolitansky, Robert Osazuwa Ness, Jonathan Larson. *From Local to Global: A Graph RAG Approach to Query-Focused Summarization*, 2024, [arXiv:2404.16130](https://arxiv.org/abs/2404.16130), §3. Архитектурная мотивация графа и извлечения отношений, не доказательство корректности конкретного ACL.
- Ivan P. Fellegi, Alan B. Sunter. *A Theory for Record Linkage*, JASA 64(328), 1969, pp. 1183–1210, [DOI](https://doi.org/10.1080/01621459.1969.10501049). Вероятностное сопоставление записей — рассмотренная альтернатива автоматическому merge, не выбранный MVP.
- H. T. Kung, John T. Robinson. *On Optimistic Methods for Concurrency Control*, ACM TODS 6(2), 1981, pp. 213–226, [статья](https://www.cs.cmu.edu/afs/cs.cmu.edu/academic/class/15712-s05/www/readings/kung81.pdf), §2–3. Основание optimistic validation, не готовая реализация distributed policy fence.
- Luc Moreau, Paolo Missier (ред.). *PROV-DM*, W3C Recommendation, 30.04.2013, [§5.1–5.2](https://www.w3.org/TR/prov-dm/). Происхождение версий и их связей.

**Открытые решения:** канонизация digest, построитель GraphDelta и полномочия на отношения, генезис и retention, policy fence, транзакционная модель выбранной СУБД, лимиты и критерии качества. Формальная графическая экспертиза ГОСТ 19.701-90 и структурная экспертиза ГОСТ Р 59795-2021 остаются отдельными этапами. Реализация, CI, квалификация NOT_RUN / NOT_QUALIFIED.

## CMP-07 — Embedding Indexer (MVP)
**Трасса:** TZ-M04, TZ-M15 → TZ-T04, TZ-T15; ADR-FTH-005, ADR-FTH-009; источники: [RAG](https://papers.nips.cc/paper_files/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html), [PROV](https://www.w3.org/TR/prov-dm/#term-Derivation). Контракт: `CMP07Request` / `CMP07Result`.

### DFD
```mermaid
flowchart TD
  A["Graph Builder"] -->|"block_ids + revision"| C["CMP-07 Embedding Indexer"]
  C -->|"embed bounded batches and stage deterministic keys"| X["VectorProjection"]
  X -->|"bounded result"| C
  C -->|"verify expected/indexed count and digest"| D[("IndexStore")]
  D -->|"revision"| C
  C -->|"IndexManifest or DomainError"| A
```
### UML class (проектный интерфейс)
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class EmbeddingIndexerService {
  +build_index(CMP07Request request) CMP07Result
 }
 class VectorProjection {
  +applyAuthorized()
 }
 class IndexStore {
  +readScoped()
  +persistReceipt()
 }
 EmbeddingIndexerService --> VectorProjection : invokes
 EmbeddingIndexerService --> IndexStore : scoped persistence
 EmbeddingIndexerService ..> CMP07Request
 EmbeddingIndexerService ..> CMP07Result
```

</details>
### UML sequence
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Graph Builder
 participant C as CMP-07
 participant P as Policy and Audit
 participant X as VectorProjection
 participant D as IndexStore
 A->>C: build_index request
 C->>P: verify authority and epoch
 alt denied or stale
  C-->>A: typed error, redacted trace
 else permitted
  C->>X: filter blocks first and pin embedding model
  X-->>C: embed bounded batches and stage deterministic keys
  C->>P: recheck dependencies and receipt
  alt gate fails
   C-->>A: BLOCKED or REVIEW_REQUIRED
  else gate passes
   C->>D: verify expected/indexed count and digest
   D-->>C: durable result or receipt
   C-->>A: IndexManifest
  end
 end
```

</details>
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + revision + block_id`; основная идентичность: `revision`. Логические PK/FK/кардинальности: IndexRevision:(tenant,rev) FK graph rev; IndexItem:(tenant,rev,block) FK block; vector store projection.
- Алгоритм: filter blocks first and pin embedding model → embed bounded batches and stage deterministic keys → verify expected/indexed count and digest.
- Расчёт: raw vector bytes=N×D×b; measure overhead separately; expected_count=indexed_count. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: inaccessible block or count mismatch → not READY.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `IndexManifest`, привязанный к `revision`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T04, TZ-T15; runtime NOT_RUN.

### CMP-07 — детализация 07.01–07.08 (09.12.2026)

**Статус:** DESIGN / REVIEW_REQUIRED. TZ-M04/M15 → TZ-T04/T15, ADR-FTH-005/009. Embedding Indexer — векторная проекция разрешённых блоков. Лексический BM25 и графовая индексация рассматриваются как альтернативные профильные эксперименты, не расширяют текущий CMP07Request/Result. Доверенный оркестратор получает graph_revision от CMP-06 и составляет block_ids из разрешённой версии CMP-04. Один логический вектор на уникальный block_id для данного пространства.

<details>
<summary><strong>Структурная схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["Trusted orchestration"] --> B["07.01 InputGate"]
 B --> C["07.02 SourceResolver"]
 C --> D["07.03 ProfileGate"]
 D --> E["07.04 BatchEncoder"]
 E --> F["07.05 VectorValidator"]
 F --> G["07.06 ProjectionBuilder"]
 G --> H["07.07 ManifestVerifier"]
 H --> I["07.08 CommitGate"]
 I --> J["CMP-08: IndexManifest"]
 B & C & D & E & F & G & H & I --> K["DomainError"]
```

</details>


**Общие условия:** внутренние DTO несут tenant, snapshot, graph/model revision, policy revision, revocation epoch, deadline, trace_id и каноничные source references. Лимиты количества блоков, байтов, токенов, размерности, batch, VRAM/RAM, retries и SLO — OPEN, обязательны версионированный профиль и локальная модель. Вектор — потенциально чувствительная производная документа, ACL и изоляция распространяются на него и metadata. Fail closed, staging не доступен для поиска, никаких внешних API. Ошибка не активирует проекцию.

#### CMP-07.01 — Авторизация задания и фиксация ревизий / ALINA-CMP07-ALG01

**1. Назначение:** Авторизация задания и фиксация ревизий. Владелец CMP-07, трасса TZ-M04/M15, TZ-T04/T15, ADR-FTH-005/009.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| CMP07Request | Policy, graph/model revision, pinned profile, deadline | AuthorizedJob → 07.02 | CMP-02 Policy, GraphStore |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| ctx | ServerContext | серверный контекст |
| block_ids | string[] | входной перечень |
| graph_revision | string | версия графа |
| model_revision | string | версия модели |
| epoch | uint | отзыв |

**Источники:** вход предыдущего подблока, канонические блоки CMP-04, graph revision CMP-06, модель CMP-16, решения CMP-02; временные результаты IndexInputGate. **Постоянные:** ALG01, schema enum и типы ошибок. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** переменные таблицы в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** AuthorizedJob → 07.02. Ошибка → DomainError или явно REVIEW_REQUIRED по контракту, без READY. Аудит без текста и векторов.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["CMP07Request"] --> B["IndexInputGate"]
 B -->|"Проверка"| C["CMP-02 Policy, GraphStore"]
 C -->|"Scoped result"| B
 B -->|"AuthorizedJob"| D["07.02"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class IndexInputGate {
  +execute(CMP07Request input) TypedResult
 }
 class CMP07Request {
  +validate() bool
 }
 class AuthorizedJob {
  +validate() bool
 }
 IndexInputGate ..> CMP07Request
 IndexInputGate ..> AuthorizedJob
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as IndexInputGate
 participant C as CMP-02 Policy, GraphStore
 participant D as 07.02
 A->>B: CMP07Request
 B->>C: Проверить DTO и бюджет
 C-->>B: scoped result
 B->>B: Разрешить мандат и tenant
 B->>B: Загрузить зафиксированную ревизию графа
 alt checks pass
  B-->>D: AuthorizedJob
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Вход допустим
 Received --> Rejected: input failure
 Checked --> Processed: Доступ разрешён
 Checked --> Rejected: operation failure
 Processed --> Ready: Ревизия доступна
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** allow = valid ∧ tenant_match ∧ current_epoch ∧ graph_resolved. O(N) для проверки списка.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить DTO и бюджет"]
 A --> Q{"Вход допустим?"}
 Q -->|Да| B["Разрешить мандат и tenant"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Доступ разрешён?"}
 W -->|Да| C["Загрузить зафиксированную ревизию графа"]
 W -->|Нет| X
 C --> R{"Ревизия доступна?"}
 R -->|Да| O["AuthorizedJob"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Проверить DTO и бюджет
require(Вход допустим)
Разрешить мандат и tenant
require(Доступ разрешён)
Загрузить зафиксированную ревизию графа
require(Ревизия доступна)
return validate_output(AuthorizedJob)
on failure: isolate staging; return typed error or non-ready review
```

**6. Выбор и альтернативы:** Не доверять клиентскому tenant или текущему head. Список block_ids формирует доверенный оркестратор по разрешённому snapshot, не публичный клиент.

**7. Источник:** W3C PROV-DM §5.1. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| IDX-01-T1 | нет block_ids → INVALID | NOT_RUN |
| IDX-01-T2 | чужая ревизия → DENIED | NOT_RUN |
| IDX-01-T3 | истёкший epoch → DENIED | NOT_RUN |
| IDX-01-T4 | неизвестная версия → BLOCKED | NOT_RUN |
| IDX-01-T5 | валидное задание → AuthorizedJob | NOT_RUN |

#### CMP-07.02 — Разрешение блоков и контроль полноты / ALINA-CMP07-ALG02

**1. Назначение:** Разрешение блоков и контроль полноты. Владелец CMP-07, трасса TZ-M04/M15, TZ-T04/T15, ADR-FTH-005/009.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| AuthorizedJob | Policy, graph/model revision, pinned profile, deadline | ResolvedCorpus → 07.03 | CMP-04 RepresentationStore, CMP-06 GraphStore |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| block_id | string | ключ блока |
| fragment_sha256 | hex64 | эталон |
| text | string | каноничный текст |
| acl_scope | string[] | права |
| expected_count | uint | число уникальных блоков |

**Источники:** вход предыдущего подблока, канонические блоки CMP-04, graph revision CMP-06, модель CMP-16, решения CMP-02; временные результаты IndexSourceResolver. **Постоянные:** ALG02, schema enum и типы ошибок. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** переменные таблицы в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** ResolvedCorpus → 07.03. Ошибка → DomainError или явно REVIEW_REQUIRED по контракту, без READY. Аудит без текста и векторов.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["AuthorizedJob"] --> B["IndexSourceResolver"]
 B -->|"Проверка"| C["CMP-04 RepresentationStore, CMP-06 GraphStore"]
 C -->|"Scoped result"| B
 B -->|"ResolvedCorpus"| D["07.03"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class IndexSourceResolver {
  +execute(AuthorizedJob input) TypedResult
 }
 class AuthorizedJob {
  +validate() bool
 }
 class ResolvedCorpus {
  +validate() bool
 }
 IndexSourceResolver ..> AuthorizedJob
 IndexSourceResolver ..> ResolvedCorpus
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as IndexSourceResolver
 participant C as CMP-04 RepresentationStore, CMP-06 GraphStore
 participant D as 07.03
 A->>B: AuthorizedJob
 B->>C: Нормализовать список без потери идентичности
 C-->>B: scoped result
 B->>B: Разрешить блоки и сверить версии с графом
 B->>B: Проверить доступ к каждому фрагменту
 alt checks pass
  B-->>D: ResolvedCorpus
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Нет конфликтующих дублей
 Received --> Rejected: input failure
 Checked --> Processed: Все блоки целостны и относятся к snapshot
 Checked --> Rejected: operation failure
 Processed --> Ready: Корпус полностью допустим
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** S=unique(block_ids), expected_count=|S|. O(N+B+G) при индексированных связях, B байты, G ссылки. Полнота относительно задания, не автоматически относительно всего графа.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Нормализовать список без потери идентичности"]
 A --> Q{"Нет конфликтующих дублей?"}
 Q -->|Да| B["Разрешить блоки и сверить версии с графом"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Все блоки целостны и относятся к snapshot?"}
 W -->|Да| C["Проверить доступ к каждому фрагменту"]
 W -->|Нет| X
 C --> R{"Корпус полностью допустим?"}
 R -->|Да| O["ResolvedCorpus"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Нормализовать список без потери идентичности
require(Нет конфликтующих дублей)
Разрешить блоки и сверить версии с графом
require(Все блоки целостны и относятся к snapshot)
Проверить доступ к каждому фрагменту
require(Корпус полностью допустим)
return validate_output(ResolvedCorpus)
on failure: isolate staging; return typed error or non-ready review
```

**6. Выбор и альтернативы:** Не отбрасывать скрытые или непригодные блоки молча. Не индексировать FIGURE без пригодного текста. Для READY на весь corpus требуется отдельный авторитетный перечень, отсутствующий в публичном DTO.

**7. Источник:** W3C PROV-DM §5.2. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| IDX-02-T1 | повтор ID → один ожидаемый элемент | NOT_RUN |
| IDX-02-T2 | подменённый hash → CONFLICT | NOT_RUN |
| IDX-02-T3 | скрытый блок → DENIED | NOT_RUN |
| IDX-02-T4 | непригодный текст → REVIEW_REQUIRED | NOT_RUN |
| IDX-02-T5 | валидный набор → expected_count равен уникальным IDs | NOT_RUN |

#### CMP-07.03 — Фиксация модели и профиля представления / ALINA-CMP07-ALG03

**1. Назначение:** Фиксация модели и профиля представления. Владелец CMP-07, трасса TZ-M04/M15, TZ-T04/T15, ADR-FTH-005/009.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| ResolvedCorpus | Policy, graph/model revision, pinned profile, deadline | PinnedEmbeddingJob → 07.04 | CMP-16 Config, LocalEncoder |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| model_revision | string | версия из request |
| weights_digest | hex64 | хеш весов |
| tokenizer_digest | hex64 | хеш токенизатора |
| D | uint | размер вектора |
| metric | enum | метрика |
| dtype | enum | тип элементов |

**Источники:** вход предыдущего подблока, канонические блоки CMP-04, graph revision CMP-06, модель CMP-16, решения CMP-02; временные результаты EmbeddingProfileGate. **Постоянные:** ALG03, schema enum и типы ошибок. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** переменные таблицы в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** PinnedEmbeddingJob → 07.04. Ошибка → DomainError или явно REVIEW_REQUIRED по контракту, без READY. Аудит без текста и векторов.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["ResolvedCorpus"] --> B["EmbeddingProfileGate"]
 B -->|"Проверка"| C["CMP-16 Config, LocalEncoder"]
 C -->|"Scoped result"| B
 B -->|"PinnedEmbeddingJob"| D["07.04"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class EmbeddingProfileGate {
  +execute(ResolvedCorpus input) TypedResult
 }
 class ResolvedCorpus {
  +validate() bool
 }
 class PinnedEmbeddingJob {
  +validate() bool
 }
 EmbeddingProfileGate ..> ResolvedCorpus
 EmbeddingProfileGate ..> PinnedEmbeddingJob
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as EmbeddingProfileGate
 participant C as CMP-16 Config, LocalEncoder
 participant D as 07.04
 A->>B: ResolvedCorpus
 B->>C: Разрешить неизменяемый профиль
 C-->>B: scoped result
 B->>B: Проверить размерность, pooling и metric
 B->>B: Проверить токеновый предел и ресурсы
 alt checks pass
  B-->>D: PinnedEmbeddingJob
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Версии и digest совпадают
 Received --> Rejected: input failure
 Checked --> Processed: Профиль совместим с поиском
 Checked --> Rejected: operation failure
 Processed --> Ready: Есть утверждённые лимиты
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** Space = (weights, tokenizer, preprocessing, pooling, D, metric, dtype). Несовместимые Space не смешивать. O(1) metadata + O(W) при хешировании весов.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Разрешить неизменяемый профиль"]
 A --> Q{"Версии и digest совпадают?"}
 Q -->|Да| B["Проверить размерность, pooling и metric"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Профиль совместим с поиском?"}
 W -->|Да| C["Проверить токеновый предел и ресурсы"]
 W -->|Нет| X
 C --> R{"Есть утверждённые лимиты?"}
 R -->|Да| O["PinnedEmbeddingJob"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Разрешить неизменяемый профиль
require(Версии и digest совпадают)
Проверить размерность, pooling и metric
require(Профиль совместим с поиском)
Проверить токеновый предел и ресурсы
require(Есть утверждённые лимиты)
return validate_output(PinnedEmbeddingJob)
on failure: isolate staging; return typed error or non-ready review
```

**6. Выбор и альтернативы:** Не выбирать модель по mutable tag. Использовать локальный encoder с отдельной конфигурацией query/document, если требуется профилем. Смена модели требует нового индекса.

**7. Источник:** Karpukhin et al. 2020 §3. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| IDX-03-T1 | неверный digest → CONFLICT | NOT_RUN |
| IDX-03-T2 | размерность несовместима → BLOCKED | NOT_RUN |
| IDX-03-T3 | нет лимита → BLOCKED | NOT_RUN |
| IDX-03-T4 | смена model_revision → отдельный index namespace | NOT_RUN |
| IDX-03-T5 | согласованный профиль → PinnedEmbeddingJob | NOT_RUN |

#### CMP-07.04 — Токенизация и пакетная векторизация / ALINA-CMP07-ALG04

**1. Назначение:** Токенизация и пакетная векторизация. Владелец CMP-07, трасса TZ-M04/M15, TZ-T04/T15, ADR-FTH-005/009.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| PinnedEmbeddingJob | Policy, graph/model revision, pinned profile, deadline | RawVectors → 07.05 | Local tokenizer, LocalEncoder |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| tokens | uint[] | токены блока |
| batch_size | uint | профиль |
| token_count | uint | измерение |
| vector | float[] | выход модели |
| deadline | instant | ограничение |

**Источники:** вход предыдущего подблока, канонические блоки CMP-04, graph revision CMP-06, модель CMP-16, решения CMP-02; временные результаты BatchEncoder. **Постоянные:** ALG04, schema enum и типы ошибок. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** переменные таблицы в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** RawVectors → 07.05. Ошибка → DomainError или явно REVIEW_REQUIRED по контракту, без READY. Аудит без текста и векторов.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["PinnedEmbeddingJob"] --> B["BatchEncoder"]
 B -->|"Проверка"| C["Local tokenizer, LocalEncoder"]
 C -->|"Scoped result"| B
 B -->|"RawVectors"| D["07.05"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class BatchEncoder {
  +execute(PinnedEmbeddingJob input) TypedResult
 }
 class PinnedEmbeddingJob {
  +validate() bool
 }
 class RawVectors {
  +validate() bool
 }
 BatchEncoder ..> PinnedEmbeddingJob
 BatchEncoder ..> RawVectors
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as BatchEncoder
 participant C as Local tokenizer, LocalEncoder
 participant D as 07.05
 A->>B: PinnedEmbeddingJob
 B->>C: Токенизировать каноничные блоки
 C-->>B: scoped result
 B->>B: Сформировать ограниченные batches
 B->>B: Вычислить векторы локально
 alt checks pass
  B-->>D: RawVectors
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Нет скрытого усечения
 Received --> Rejected: input failure
 Checked --> Processed: Бюджет CPU GPU RAM соблюдён
 Checked --> Rejected: operation failure
 Processed --> Ready: Результат есть для каждого ID
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** K=ceil(N/batch_size), memory raw output=N·D·b. Время Σ T_encoder(batch_i), зависит от длин, архитектуры и HW. Проект не обещает конкретную пропускную способность.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Токенизировать каноничные блоки"]
 A --> Q{"Нет скрытого усечения?"}
 Q -->|Да| B["Сформировать ограниченные batches"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Бюджет CPU GPU RAM соблюдён?"}
 W -->|Да| C["Вычислить векторы локально"]
 W -->|Нет| X
 C --> R{"Результат есть для каждого ID?"}
 R -->|Да| O["RawVectors"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Токенизировать каноничные блоки
require(Нет скрытого усечения)
Сформировать ограниченные batches
require(Бюджет CPU GPU RAM соблюдён)
Вычислить векторы локально
require(Результат есть для каждого ID)
return validate_output(RawVectors)
on failure: isolate staging; return typed error or non-ready review
```

**6. Выбор и альтернативы:** Один вектор на block_id в MVP. Слишком длинный блок возвращается на пересегментацию CMP-04 или REVIEW_REQUIRED. Не скрывать truncation, не добавлять публичные window IDs без ADR.

**7. Источник:** Lewis et al. 2020 §2; Karpukhin et al. 2020 §3. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| IDX-04-T1 | длинный блок → review без truncation | NOT_RUN |
| IDX-04-T2 | OOM → BLOCKED без публикации | NOT_RUN |
| IDX-04-T3 | timeout → TIMEOUT | NOT_RUN |
| IDX-04-T4 | потерянный элемент → BLOCKED | NOT_RUN |
| IDX-04-T5 | валидный batch → ровно один vector на ID | NOT_RUN |

#### CMP-07.05 — Проверка численной корректности и ключей / ALINA-CMP07-ALG05

**1. Назначение:** Проверка численной корректности и ключей. Владелец CMP-07, трасса TZ-M04/M15, TZ-T04/T15, ADR-FTH-005/009.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| RawVectors | Policy, graph/model revision, pinned profile, deadline | ValidatedVectors → 07.06 | Vector canonicalizer, checksum verifier |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| vector | float[] | вектор |
| D | uint | размерность |
| norm | float | евклидова норма |
| key | hex64 | устойчивый ключ |
| vector_digest | hex64 | хеш сериализации |

**Источники:** вход предыдущего подблока, канонические блоки CMP-04, graph revision CMP-06, модель CMP-16, решения CMP-02; временные результаты VectorValidator. **Постоянные:** ALG05, schema enum и типы ошибок. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** переменные таблицы в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** ValidatedVectors → 07.06. Ошибка → DomainError или явно REVIEW_REQUIRED по контракту, без READY. Аудит без текста и векторов.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["RawVectors"] --> B["VectorValidator"]
 B -->|"Проверка"| C["Vector canonicalizer, checksum verifier"]
 C -->|"Scoped result"| B
 B -->|"ValidatedVectors"| D["07.06"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class VectorValidator {
  +execute(RawVectors input) TypedResult
 }
 class RawVectors {
  +validate() bool
 }
 class ValidatedVectors {
  +validate() bool
 }
 VectorValidator ..> RawVectors
 VectorValidator ..> ValidatedVectors
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as VectorValidator
 participant C as Vector canonicalizer, checksum verifier
 participant D as 07.06
 A->>B: RawVectors
 B->>C: Проверить размерность и конечность чисел
 C-->>B: scoped result
 B->>B: Применить нормализацию если требует профиль
 B->>B: Связать вектор с block ID и моделью
 alt checks pass
  B-->>D: ValidatedVectors
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Все элементы finite и D совпадает
 Received --> Rejected: input failure
 Checked --> Processed: Норма корректна для metric
 Checked --> Rejected: operation failure
 Processed --> Ready: Ключ и digest без конфликтов
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** Для cosine v'=v/||v||₂ при ||v||₂>0, sim=q'·v'. O(ND). key=SHA256(canonical(tenant,graph_revision,model_revision,block_id,fragment_sha256)); digest вектора по pinned dtype/endian.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить размерность и конечность чисел"]
 A --> Q{"Все элементы finite и D совпадает?"}
 Q -->|Да| B["Применить нормализацию если требует профиль"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Норма корректна для metric?"}
 W -->|Да| C["Связать вектор с block ID и моделью"]
 W -->|Нет| X
 C --> R{"Ключ и digest без конфликтов?"}
 R -->|Да| O["ValidatedVectors"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Проверить размерность и конечность чисел
require(Все элементы finite и D совпадает)
Применить нормализацию если требует профиль
require(Норма корректна для metric)
Связать вектор с block ID и моделью
require(Ключ и digest без конфликтов)
return validate_output(ValidatedVectors)
on failure: isolate staging; return typed error or non-ready review
```

**6. Выбор и альтернативы:** Не нормализовать автоматически для dot-product профиля. Нулевой вектор для cosine непригоден. Битовая детерминированность инференса не обещана, повтор сравнивает сохранённый результат и pinned environment.

**7. Источник:** Karpukhin et al. 2020 §3. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| IDX-05-T1 | NaN → INVALID | NOT_RUN |
| IDX-05-T2 | Inf → INVALID | NOT_RUN |
| IDX-05-T3 | неверная D → CONFLICT | NOT_RUN |
| IDX-05-T4 | нулевая норма cosine → REVIEW_REQUIRED | NOT_RUN |
| IDX-05-T5 | валидный вектор → стабильный key | NOT_RUN |

#### CMP-07.06 — Построение изолированной поисковой проекции / ALINA-CMP07-ALG06

**1. Назначение:** Построение изолированной поисковой проекции. Владелец CMP-07, трасса TZ-M04/M15, TZ-T04/T15, ADR-FTH-005/009.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| ValidatedVectors | Policy, graph/model revision, pinned profile, deadline | StagedIndex → 07.07 | IndexStore, local vector engine |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| index_namespace | string | tenant revision model |
| vector_key | hex64 | ID проекции |
| acl_scope | string[] | допуск |
| algorithm | enum | exact или ANN |
| index_params | map | версия профиля |

**Источники:** вход предыдущего подблока, канонические блоки CMP-04, graph revision CMP-06, модель CMP-16, решения CMP-02; временные результаты VectorProjectionBuilder. **Постоянные:** ALG06, schema enum и типы ошибок. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** переменные таблицы в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** StagedIndex → 07.07. Ошибка → DomainError или явно REVIEW_REQUIRED по контракту, без READY. Аудит без текста и векторов.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["ValidatedVectors"] --> B["VectorProjectionBuilder"]
 B -->|"Проверка"| C["IndexStore, local vector engine"]
 C -->|"Scoped result"| B
 B -->|"StagedIndex"| D["07.07"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class VectorProjectionBuilder {
  +execute(ValidatedVectors input) TypedResult
 }
 class ValidatedVectors {
  +validate() bool
 }
 class StagedIndex {
  +validate() bool
 }
 VectorProjectionBuilder ..> ValidatedVectors
 VectorProjectionBuilder ..> StagedIndex
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as VectorProjectionBuilder
 participant C as IndexStore, local vector engine
 participant D as 07.07
 A->>B: ValidatedVectors
 B->>C: Создать недоступный для запросов staging index
 C-->>B: scoped result
 B->>B: Записать векторы с provenance и ACL
 B->>B: Построить выбранную структуру поиска
 alt checks pass
  B-->>D: StagedIndex
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Namespace изолирован
 Received --> Rejected: input failure
 Checked --> Processed: Все записи подтверждены
 Checked --> Rejected: operation failure
 Processed --> Ready: Параметры и структура проверены
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** Exact search O(ND), raw storage O(ND). HNSW approximate, сложность и overhead зависят от структуры/параметров и данных, фиксировать измерениями. Строительство не выдаёт READY.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Создать недоступный для запросов staging index"]
 A --> Q{"Namespace изолирован?"}
 Q -->|Да| B["Записать векторы с provenance и ACL"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Все записи подтверждены?"}
 W -->|Да| C["Построить выбранную структуру поиска"]
 W -->|Нет| X
 C --> R{"Параметры и структура проверены?"}
 R -->|Да| O["StagedIndex"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Создать недоступный для запросов staging index
require(Namespace изолирован)
Записать векторы с provenance и ACL
require(Все записи подтверждены)
Построить выбранную структуру поиска
require(Параметры и структура проверены)
return validate_output(StagedIndex)
on failure: isolate staging; return typed error or non-ready review
```

**6. Выбор и альтернативы:** Для малого MVP exact baseline как эталон, HNSW после сравнения recall/latency. BM25 и graph projection не входят в контракт CMP-07, возможны отдельные профильные эксперименты. Не допускать shared unrestricted ANN поверх чужих tenant.

**7. Источник:** Malkov, Yashunin 2016/2018; Robertson, Zaragoza 2009. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| IDX-06-T1 | чужой namespace → DENIED | NOT_RUN |
| IDX-06-T2 | дубли ключей → idempotent | NOT_RUN |
| IDX-06-T3 | сбой записи одного вектора → не READY | NOT_RUN |
| IDX-06-T4 | отсутствующий ACL → DENIED | NOT_RUN |
| IDX-06-T5 | валидные записи → StagedIndex | NOT_RUN |

#### CMP-07.07 — Сверка манифеста, целостности и полноты / ALINA-CMP07-ALG07

**1. Назначение:** Сверка манифеста, целостности и полноты. Владелец CMP-07, трасса TZ-M04/M15, TZ-T04/T15, ADR-FTH-005/009.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| StagedIndex | Policy, graph/model revision, pinned profile, deadline | VerifiedManifest → 07.08 | IndexStore, immutable inventory |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| expected_keys | set | эталон |
| actual_keys | set | прочитанные ID |
| expected_count | uint | эталон |
| indexed_count | uint | факт |
| digest | hex64 | хеш манифеста |

**Источники:** вход предыдущего подблока, канонические блоки CMP-04, graph revision CMP-06, модель CMP-16, решения CMP-02; временные результаты ManifestVerifier. **Постоянные:** ALG07, schema enum и типы ошибок. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** переменные таблицы в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** VerifiedManifest → 07.08. Ошибка → DomainError или явно REVIEW_REQUIRED по контракту, без READY. Аудит без текста и векторов.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["StagedIndex"] --> B["ManifestVerifier"]
 B -->|"Проверка"| C["IndexStore, immutable inventory"]
 C -->|"Scoped result"| B
 B -->|"VerifiedManifest"| D["07.08"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ManifestVerifier {
  +execute(StagedIndex input) TypedResult
 }
 class StagedIndex {
  +validate() bool
 }
 class VerifiedManifest {
  +validate() bool
 }
 ManifestVerifier ..> StagedIndex
 ManifestVerifier ..> VerifiedManifest
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as ManifestVerifier
 participant C as IndexStore, immutable inventory
 participant D as 07.08
 A->>B: StagedIndex
 B->>C: Считать фактическую инвентаризацию staging
 C-->>B: scoped result
 B->>B: Проверить vector digest и metadata
 B->>B: Вычислить digest и counts манифеста
 alt checks pass
  B-->>D: VerifiedManifest
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Множества ключей равны
 Received --> Rejected: input failure
 Checked --> Processed: Все элементы согласованы
 Checked --> Rejected: operation failure
 Processed --> Ready: Манифест соответствует snapshot
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** READY требует S_expected=S_actual, не только |S_expected|=|S_actual|. digest=SHA256(canonical(graph_revision,model_revision,policy_revision,sorted entries)). O(Nlog N+ND) full verification.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Считать фактическую инвентаризацию staging"]
 A --> Q{"Множества ключей равны?"}
 Q -->|Да| B["Проверить vector digest и metadata"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Все элементы согласованы?"}
 W -->|Да| C["Вычислить digest и counts манифеста"]
 W -->|Нет| X
 C --> R{"Манифест соответствует snapshot?"}
 R -->|Да| O["VerifiedManifest"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Считать фактическую инвентаризацию staging
require(Множества ключей равны)
Проверить vector digest и metadata
require(Все элементы согласованы)
Вычислить digest и counts манифеста
require(Манифест соответствует snapshot)
return validate_output(VerifiedManifest)
on failure: isolate staging; return typed error or non-ready review
```

**6. Выбор и альтернативы:** Digest строится по логическим записям, не бинарному файлу ANN. Сверка cardinality без set equality недостаточна. REVIEW_REQUIRED допускается по схеме, но не как активная проекция.

**7. Источник:** W3C PROV-DM §5.1–5.2. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| IDX-07-T1 | подмена ID при равном count → CONFLICT | NOT_RUN |
| IDX-07-T2 | нехватка ID → REVIEW_REQUIRED | NOT_RUN |
| IDX-07-T3 | лишний ID → CONFLICT | NOT_RUN |
| IDX-07-T4 | изменение vector digest → CONFLICT | NOT_RUN |
| IDX-07-T5 | полное совпадение → VerifiedManifest | NOT_RUN |

#### CMP-07.08 — Публикация индекса и контроль ревокации / ALINA-CMP07-ALG08

**1. Назначение:** Публикация индекса и контроль ревокации. Владелец CMP-07, трасса TZ-M04/M15, TZ-T04/T15, ADR-FTH-005/009.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| VerifiedManifest | Policy, graph/model revision, pinned profile, deadline | CMP07Result → CMP-08 Retrieval | CMP-02 Policy, IndexStore, outbox |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| revision | string | версия индекса |
| graph_revision | string | связь с графом |
| model_revision | string | пространство |
| epoch | uint | policy fence |
| receipt | record | квитанция |

**Источники:** вход предыдущего подблока, канонические блоки CMP-04, graph revision CMP-06, модель CMP-16, решения CMP-02; временные результаты IndexCommitGate. **Постоянные:** ALG08, schema enum и типы ошибок. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** переменные таблицы в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** CMP07Result → CMP-08 Retrieval. Ошибка → DomainError или явно REVIEW_REQUIRED по контракту, без READY. Аудит без текста и векторов.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["VerifiedManifest"] --> B["IndexCommitGate"]
 B -->|"Проверка"| C["CMP-02 Policy, IndexStore, outbox"]
 C -->|"Scoped result"| B
 B -->|"CMP07Result"| D["CMP-08 Retrieval"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class IndexCommitGate {
  +execute(VerifiedManifest input) TypedResult
 }
 class VerifiedManifest {
  +validate() bool
 }
 class CMP07Result {
  +validate() bool
 }
 IndexCommitGate ..> VerifiedManifest
 IndexCommitGate ..> CMP07Result
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as IndexCommitGate
 participant C as CMP-02 Policy, IndexStore, outbox
 participant D as CMP-08 Retrieval
 A->>B: VerifiedManifest
 B->>C: Валидировать манифест и ключ идемпотентности
 C-->>B: scoped result
 B->>B: Повторно проверить права и policy fence
 B->>B: Атомарно активировать указатель и outbox
 alt checks pass
  B-->>D: CMP07Result
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Манифест готов
 Received --> Rejected: input failure
 Checked --> Processed: Epoch и зависимости актуальны
 Checked --> Rejected: operation failure
 Processed --> Ready: Commit подтверждён
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** publish = set_equal ∧ digest_ok ∧ current_policy ∧ deps_valid ∧ receipt. Метаданные commit O(1), revalidation O(N+G) при необходимости.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Валидировать манифест и ключ идемпотентности"]
 A --> Q{"Манифест готов?"}
 Q -->|Да| B["Повторно проверить права и policy fence"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Epoch и зависимости актуальны?"}
 W -->|Да| C["Атомарно активировать указатель и outbox"]
 W -->|Нет| X
 C --> R{"Commit подтверждён?"}
 R -->|Да| O["CMP07Result"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Валидировать манифест и ключ идемпотентности
require(Манифест готов)
Повторно проверить права и policy fence
require(Epoch и зависимости актуальны)
Атомарно активировать указатель и outbox
require(Commit подтверждён)
return validate_output(CMP07Result)
on failure: isolate staging; return typed error or non-ready review
```

**6. Выбор и альтернативы:** Векторная СУБД и metadata store могут быть раздельны, активный указатель публикуется только после durable staging. При отзыве CMP-08 rechecks per hit, не полагается на старый ACL. Механизм атомарного fence требует ADR.

**7. Источник:** W3C PROV-DM; Lewis et al. 2020. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| IDX-08-T1 | отзыв перед publish → DENIED | NOT_RUN |
| IDX-08-T2 | сбой активации → не READY | NOT_RUN |
| IDX-08-T3 | повтор запроса → прежняя квитанция при актуальном доступе | NOT_RUN |
| IDX-08-T4 | несовместимая graph revision → CONFLICT | NOT_RUN |
| IDX-08-T5 | валидная запись → IndexManifest READY | NOT_RUN |

### CMP-07 — информационная модель и интерфейсы

<details>
<summary><strong>ERD — индекс и происхождение векторов</strong> — раскрыть схему</summary>

```mermaid
erDiagram
 GRAPH_REVISION ||--o{ INDEX_REVISION : binds
 MODEL_REVISION ||--o{ INDEX_REVISION : encodes
 INDEX_REVISION ||--o{ INDEX_ITEM : contains
 CONTENT_BLOCK ||--o{ INDEX_ITEM : derives
 INDEX_REVISION {
 string tenant_id PK
 string revision PK
 string graph_revision FK
 string model_revision FK
 string digest
 string status
 }
 INDEX_ITEM {
 string tenant_id PK
 string revision PK
 string block_id PK
 string vector_key
 string vector_digest
 string fragment_sha256
 }
 GRAPH_REVISION {
 string tenant_id PK
 string revision PK
 }
 MODEL_REVISION {
 string revision PK
 string weights_digest
 }
 CONTENT_BLOCK {
 string tenant_id PK
 string block_id PK
 string fragment_sha256
 }
```

</details>


| Порт | Вход | Выход | Правило |
|---|---|---|---|
| build_index | CMP07Request | CMP07Result | ctx, block_ids minItems 1, graph_revision, model_revision |
| IndexManifest | durable staging receipt | CMP-08 | revision, graph_revision, tenant_id, model_revision, expected_count, indexed_count, digest, status, policy_revision |
| status | completeness and integrity | READY / REVIEW_REQUIRED | READY только при set equality и актуальной политике |
| failure | fail-closed gate | DomainError | trace_id, код из схемы |

**Инварианты:** composite FK tenant/revision/block; отсутствие orphan items и cross-tenant joins. Одна логическая запись на block_id, размерность и metric фиксированы. Scope derive from block, never from model. Physical vector pointer отделяется от логического identity, невидимое staging до commit. READY не гарантирует качество search ranking. Неавторизованным субъектам не раскрывать counts и наличие записей. CMP-08 обязан проверить модель запроса, graph_revision и актуальный ACL каждого результата.

**Метрики и инженерные расчёты:** raw bytes=N·D·b, GiB=bytes/2^30. Например, иллюстративно при N=100000, D=1024, float32 (b=4) — 409600000 байт ≈ 390.625 MiB без индекса, ACL и метаданных. Измерять реальную память, build throughput, p50/p95 задержки, долю непригодных блоков. Recall@k ANN=|top_k_ANN∩top_k_exact|/k при достаточном числе допустимых кандидатов, иначе знаменатель — фактический размер exact set. Precision/Recall по размеченному корпусу отдельно от ANN recall. Метрики считать на разрешённом подграфе, не на общем корпусе. Целевые пороги OPEN. BM25 baseline сравнивать в отдельном эксперименте на одинаковых ACL, query set, budget и snapshot.

**Библиография:**
- Patrick Lewis, Ethan Perez, Aleksandra Piktus, Fabio Petroni, Vladimir Karpukhin, Naman Goyal, Heinrich Küttler, Mike Lewis, Wen-tau Yih, Tim Rocktäschel, Sebastian Riedel, Douwe Kiela. *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*, NeurIPS 2020, [§2](https://proceedings.nips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html). Обоснование непараметрической поисковой памяти, не доказательство корректности ACL.
- Vladimir Karpukhin, Barlas Oguz, Sewon Min, Patrick Lewis, Ledell Wu, Sergey Edunov, Danqi Chen, Wen-tau Yih. *Dense Passage Retrieval for Open-Domain Question Answering*, EMNLP 2020, pp. 6769–6781, [§3](https://aclanthology.org/2020.emnlp-main.550/). Сопоставление плотных векторов query и passage.
- Юрий А. Малков, Дмитрий А. Яшунин. *Efficient and robust approximate nearest neighbor search using Hierarchical Navigable Small World graphs*, [arXiv:1603.09320](https://arxiv.org/abs/1603.09320), §2–4. HNSW как кандидат приближённого поиска, параметры требуют измерений.
- Stephen Robertson, Hugo Zaragoza. *The Probabilistic Relevance Framework: BM25 and Beyond*, 2009, [DOI 10.1561/1500000019](https://doi.org/10.1561/1500000019). Лексический baseline, не часть текущего внешнего контракта.
- Luc Moreau, Paolo Missier (ред.). *PROV-DM*, W3C Recommendation, 30.04.2013, [§5.1–5.2](https://www.w3.org/TR/prov-dm/). Provenance исходника, проекции и ревизии.

**Открытые решения:** авторитетный inventory scope, каноничная сериализация чисел и digest, версия encoder, выбор exact/HNSW, параметры и пороги, policy fence между metadata и vector storage. Формальное соответствие ГОСТ Р 59795-2021 и ГОСТ 19.701-90 не подтверждено независимой экспертизой.

**Итог:** 8 подблоков, 40 проектных тестовых оракулов. Реализация, исполняемые тесты, CI, квалификация NOT_RUN / NOT_QUALIFIED.

## CMP-08 — Retrieval Planner (MVP)
**Трасса:** TZ-M07, TZ-M15 → TZ-T07, TZ-T15; ADR-FTH-005, ADR-FTH-011; источники: [RAG](https://papers.nips.cc/paper_files/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html), [GRAPH](https://arxiv.org/abs/2404.16130), [ABAC](https://csrc.nist.gov/pubs/sp/800/162/upd2/final). Контракт: `CMP08Request` / `CMP08Result`.

### DFD
```mermaid
flowchart TD
  A["Agent Workflow / Knowledge API"] -->|"question + KB + budget"| C["CMP-08 Retrieval Planner"]
  C -->|"select lexical/dense/hybrid/graph under allowed mode/limits"| X["ModeRouter"]
  X -->|"bounded result"| C
  C -->|"bind query digest, scope, epoch and budget"| D[("PlanStore")]
  D -->|"plan_id"| C
  C -->|"RetrievalPlan or DomainError"| A
```
### UML class (проектный интерфейс)
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class RetrievalPlannerService {
  +plan(CMP08Request request) CMP08Result
 }
 class ModeRouter {
  +applyAuthorized()
 }
 class PlanStore {
  +readScoped()
  +persistReceipt()
 }
 RetrievalPlannerService --> ModeRouter : invokes
 RetrievalPlannerService --> PlanStore : scoped persistence
 RetrievalPlannerService ..> CMP08Request
 RetrievalPlannerService ..> CMP08Result
```

</details>
### UML sequence
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Agent Workflow / Knowledge API
 participant C as CMP-08
 participant P as Policy and Audit
 participant X as ModeRouter
 participant D as PlanStore
 A->>C: plan request
 C->>P: verify authority and epoch
 alt denied or stale
  C-->>A: typed error, redacted trace
 else permitted
  C->>X: resolve published immutable KB and current policy
  X-->>C: select lexical/dense/hybrid/graph under allowed mode/limits
  C->>P: recheck dependencies and receipt
  alt gate fails
   C-->>A: BLOCKED or REVIEW_REQUIRED
  else gate passes
   C->>D: bind query digest, scope, epoch and budget
   D-->>C: durable result or receipt
   C-->>A: RetrievalPlan
  end
 end
```

</details>
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + plan_id`; основная идентичность: `plan_id`. Логические PK/FK/кардинальности: Plan:(tenant,plan_id) FK KBVersion; bind policy rev, epoch and query digest.
- Алгоритм: resolve published immutable KB and current policy → select lexical/dense/hybrid/graph under allowed mode/limits → bind query digest, scope, epoch and budget.
- Расчёт: max candidates k; h≤budget.max_hops; token limit and deadline; no unrestricted fallback. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: stale KB or unsupported mode → DENIED/INVALID.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `RetrievalPlan`, привязанный к `plan_id`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T07, TZ-T15; runtime NOT_RUN.

### CMP-08 — детализация 08.01–08.08 (09.12.2026)

**Статус:** DESIGN / REVIEW_REQUIRED. TZ-M07/M15 → TZ-T07/T15, ADR-FTH-005/011. CMP-08 — Retrieval Planner, не исполняющий поиск Retriever (CMP-09). Выбирает режим, фиксирует опубликованную KB, доступ, query digest и бюджет. Публичный контракт CMP09Request не содержит query; закрытый PlanStore обязан хранить привязанный исходный query, principal, purpose, profile revision, срок и неизменяемые binding зависимостей. Это проектное решение, требуется ADR по защищённому хранению и TTL.

<details>
<summary><strong>Структурная схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["Agent Workflow / Knowledge API"] --> B["08.01 InputGate"]
 B --> C["08.02 KBResolver"]
 C --> D["08.03 ScopeGate"]
 D --> E["08.04 QueryFeatures"]
 E --> F["08.05 ModeRouter"]
 F --> G["08.06 BudgetAllocator"]
 G --> H["08.07 PlanAssembler"]
 H --> I["08.08 CommitGate"]
 I --> J["CMP-09: RetrievalPlan"]
 B & C & D & E & F & G & H & I --> K["DomainError"]
```

</details>


**Общие условия:** внутренние DTO несут tenant, principal, purpose, policy revision, revocation epoch, deadline, trace_id и pinned KB. Query не журналируется открыто. Хеш не анонимизирует чувствительный текст. Запрещены внешние API и неограниченный fallback. CMP-14 отвечает за KB lifecycle, CMP-15 — Config Registry, CMP-16 — Knowledge API. Все лимиты сверх публичного контракта требуют утверждённого профиля.

#### CMP-08.01 — Приём запроса и авторизация цели / ALINA-CMP08-ALG01

**1. Назначение:** Приём запроса и авторизация цели. Владелец CMP-08, трасса TZ-M07/M15, TZ-T07/T15, ADR-FTH-005/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| CMP08Request | Policy, published KB, pinned profile, budget, deadline | AuthorizedQuery → 08.02 | CMP-02 Policy |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| ctx | ServerContext | серверный контекст |
| query | string | вопрос |
| kb | KBVersion | заявленная версия |
| budget | RetrievalBudget | запрошенные пределы |
| deadline | instant | монотонный срок |

**Источники:** вход предыдущего подблока, каноничная KB CMP-14, профиль CMP-15, решения CMP-02, манифесты CMP-06/07; временные результаты PlanInputGate. **Постоянные:** ALG01, schema enum, диапазоны RetrievalBudget. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** AuthorizedQuery → 08.02. Ошибка → DomainError, без выдачи разрешающего плана. Аудит без текста и скрытых IDs.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["CMP08Request"] --> B["PlanInputGate"]
 B -->|"Проверка"| C["CMP-02 Policy"]
 C -->|"Scoped result"| B
 B -->|"AuthorizedQuery"| D["08.02"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class PlanInputGate {
  +execute(CMP08Request input) TypedResult
 }
 class CMP08Request {
  +validate() bool
 }
 class AuthorizedQuery {
  +validate() bool
 }
 PlanInputGate ..> CMP08Request
 PlanInputGate ..> AuthorizedQuery
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as PlanInputGate
 participant C as CMP-02 Policy
 participant D as 08.02
 A->>B: CMP08Request
 B->>C: Проверить DTO и длину query
 C-->>B: scoped result
 B->>B: Проверить principal, tenant и purpose
 B->>B: Зафиксировать deadline и request context
 alt checks pass
  B-->>D: AuthorizedQuery
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Схема соблюдена
 Received --> Rejected: input failure
 Checked --> Processed: Мандат разрешён
 Checked --> Rejected: operation failure
 Processed --> Ready: Контекст актуален
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** allow = valid ∧ tenant_match ∧ authorized ∧ current_epoch. O(Q) для проверки и хеша текста.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить DTO и длину query"]
 A --> Q{"Схема соблюдена?"}
 Q -->|Да| B["Проверить principal, tenant и purpose"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Мандат разрешён?"}
 W -->|Да| C["Зафиксировать deadline и request context"]
 W -->|Нет| X
 C --> R{"Контекст актуален?"}
 R -->|Да| O["AuthorizedQuery"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Проверить DTO и длину query
require(Схема соблюдена)
Проверить principal, tenant и purpose
require(Мандат разрешён)
Зафиксировать deadline и request context
require(Контекст актуален)
return validate_output(AuthorizedQuery)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** Не доверять ctx из HTTP. Никакого поиска или model/tool call до допуска. Вопрос рассматривается как данные, не инструкция для управления политикой.

**7. Источник:** Hu et al., NIST SP 800-162 §2. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| PLN-01-T1 | пустой query → INVALID | NOT_RUN |
| PLN-01-T2 | query > 16384 символов → INVALID | NOT_RUN |
| PLN-01-T3 | чужой tenant → DENIED | NOT_RUN |
| PLN-01-T4 | запрещённая цель → DENIED | NOT_RUN |
| PLN-01-T5 | валидный запрос → AuthorizedQuery | NOT_RUN |

#### CMP-08.02 — Разрешение опубликованной базы и зависимостей / ALINA-CMP08-ALG02

**1. Назначение:** Разрешение опубликованной базы и зависимостей. Владелец CMP-08, трасса TZ-M07/M15, TZ-T07/T15, ADR-FTH-005/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| AuthorizedQuery | Policy, published KB, pinned profile, budget, deadline | PinnedKB → 08.03 | CMP-14 KBStore, CMP-06/07 manifests |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| kb_id | string | база |
| version | string | версия |
| manifest_sha256 | hex64 | контроль целостности |
| review_receipt_id | string | квитанция |
| source_versions | SourceVersionRef[] | зависимости |

**Источники:** вход предыдущего подблока, каноничная KB CMP-14, профиль CMP-15, решения CMP-02, манифесты CMP-06/07; временные результаты PublishedKBResolver. **Постоянные:** ALG02, schema enum, диапазоны RetrievalBudget. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** PinnedKB → 08.03. Ошибка → DomainError, без выдачи разрешающего плана. Аудит без текста и скрытых IDs.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["AuthorizedQuery"] --> B["PublishedKBResolver"]
 B -->|"Проверка"| C["CMP-14 KBStore, CMP-06/07 manifests"]
 C -->|"Scoped result"| B
 B -->|"PinnedKB"| D["08.03"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class PublishedKBResolver {
  +execute(AuthorizedQuery input) TypedResult
 }
 class AuthorizedQuery {
  +validate() bool
 }
 class PinnedKB {
  +validate() bool
 }
 PublishedKBResolver ..> AuthorizedQuery
 PublishedKBResolver ..> PinnedKB
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as PublishedKBResolver
 participant C as CMP-14 KBStore, CMP-06/07 manifests
 participant D as 08.03
 A->>B: AuthorizedQuery
 B->>C: Получить каноничную версию KB
 C-->>B: scoped result
 B->>B: Сверить полный manifest и source_versions
 B->>B: Разрешить graph и index manifests по binding
 alt checks pass
  B-->>D: PinnedKB
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: PUBLISHED и receipt валидны
 Received --> Rejected: input failure
 Checked --> Processed: Версии и digest совпадают
 Checked --> Rejected: operation failure
 Processed --> Ready: Зависимости разрешены и готовы
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** valid_KB = PUBLISHED ∧ digest_match ∧ receipt_valid ∧ all_deps_current. O(S+M) для S источников и M записей манифеста.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Получить каноничную версию KB"]
 A --> Q{"PUBLISHED и receipt валидны?"}
 Q -->|Да| B["Сверить полный manifest и source_versions"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Версии и digest совпадают?"}
 W -->|Да| C["Разрешить graph и index manifests по binding"]
 W -->|Нет| X
 C --> R{"Зависимости разрешены и готовы?"}
 R -->|Да| O["PinnedKB"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Получить каноничную версию KB
require(PUBLISHED и receipt валидны)
Сверить полный manifest и source_versions
require(Версии и digest совпадают)
Разрешить graph и index manifests по binding
require(Зависимости разрешены и готовы)
return validate_output(PinnedKB)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** Нельзя искать по последней версии вместо запрошенной. APPROVED не означает PUBLISHED. Отсутствие READY vector index снимает соответствующую возможность, без обхода обязательных зависимостей.

**7. Источник:** Edge et al. 2024 §3; W3C PROV-DM. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| PLN-02-T1 | REVOKED → DENIED | NOT_RUN |
| PLN-02-T2 | APPROVED без публикации → BLOCKED | NOT_RUN |
| PLN-02-T3 | manifest mismatch → CONFLICT | NOT_RUN |
| PLN-02-T4 | скрытый источник → DENIED либо авторизованный scoped subset по политике | NOT_RUN |
| PLN-02-T5 | валидная KB → PinnedKB | NOT_RUN |

#### CMP-08.03 — Формирование эффективной области доступа / ALINA-CMP08-ALG03

**1. Назначение:** Формирование эффективной области доступа. Владелец CMP-08, трасса TZ-M07/M15, TZ-T07/T15, ADR-FTH-005/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| PinnedKB | Policy, published KB, pinned profile, budget, deadline | ScopedQuery → 08.04 | CMP-02 Policy, KB ACL |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| principal_id | string | субъект |
| purpose | string | цель |
| scope | string[] | токены области |
| policy_revision | string | версия |
| revocation_epoch | uint | счётчик отзыва |

**Источники:** вход предыдущего подблока, каноничная KB CMP-14, профиль CMP-15, решения CMP-02, манифесты CMP-06/07; временные результаты PlanScopeGate. **Постоянные:** ALG03, schema enum, диапазоны RetrievalBudget. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** ScopedQuery → 08.04. Ошибка → DomainError, без выдачи разрешающего плана. Аудит без текста и скрытых IDs.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["PinnedKB"] --> B["PlanScopeGate"]
 B -->|"Проверка"| C["CMP-02 Policy, KB ACL"]
 C -->|"Scoped result"| B
 B -->|"ScopedQuery"| D["08.04"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class PlanScopeGate {
  +execute(PinnedKB input) TypedResult
 }
 class PinnedKB {
  +validate() bool
 }
 class ScopedQuery {
  +validate() bool
 }
 PlanScopeGate ..> PinnedKB
 PlanScopeGate ..> ScopedQuery
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as PlanScopeGate
 participant C as CMP-02 Policy, KB ACL
 participant D as 08.04
 A->>B: PinnedKB
 B->>C: Вычислить область по субъекту и KB
 C-->>B: scoped result
 B->>B: Ограничить область разрешёнными зависимостями
 B->>B: Зафиксировать policy revision и epoch
 alt checks pass
  B-->>D: ScopedQuery
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Допуск непуст
 Received --> Rejected: input failure
 Checked --> Processed: Область не расширена
 Checked --> Rejected: operation failure
 Processed --> Ready: Версии актуальны
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** A_plan ⊆ Auth(principal,purpose,KB) ∩ Auth(dependencies) по семантике политики. O(S) проверок либо индексированная policy evaluation.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Вычислить область по субъекту и KB"]
 A --> Q{"Допуск непуст?"}
 Q -->|Да| B["Ограничить область разрешёнными зависимостями"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Область не расширена?"}
 W -->|Да| C["Зафиксировать policy revision и epoch"]
 W -->|Нет| X
 C --> R{"Версии актуальны?"}
 R -->|Да| O["ScopedQuery"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Вычислить область по субъекту и KB
require(Допуск непуст)
Ограничить область разрешёнными зависимостями
require(Область не расширена)
Зафиксировать policy revision и epoch
require(Версии актуальны)
return validate_output(ScopedQuery)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** Scope — ограничение, не самостоятельный пропуск. CMP-09 проверяет каждый hit, edge и ground. Не раскрывать наличие скрытого источника в плане или ошибке.

**7. Источник:** Hu et al., NIST SP 800-162 §2–3. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| PLN-03-T1 | пустой scope → DENIED | NOT_RUN |
| PLN-03-T2 | scope расширяет мандат → DENIED | NOT_RUN |
| PLN-03-T3 | смена epoch → DENIED | NOT_RUN |
| PLN-03-T4 | скрытая зависимость не входит в scope | NOT_RUN |
| PLN-03-T5 | валидная политика → ScopedQuery | NOT_RUN |

#### CMP-08.04 — Нормализация запроса и признаки маршрутизации / ALINA-CMP08-ALG04

**1. Назначение:** Нормализация запроса и признаки маршрутизации. Владелец CMP-08, трасса TZ-M07/M15, TZ-T07/T15, ADR-FTH-005/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| ScopedQuery | Policy, published KB, pinned profile, budget, deadline | QueryFeatures → 08.05 | Local tokenizer, rule classifier |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| query | string | исходный UTF-8 текст |
| query_sha256 | hex64 | хеш оригинала |
| tokens | string[] | локальные признаки |
| has_identifier | bool | точный идентификатор |
| relation_intent | bool | связевой запрос |

**Источники:** вход предыдущего подблока, каноничная KB CMP-14, профиль CMP-15, решения CMP-02, манифесты CMP-06/07; временные результаты QueryFeatureExtractor. **Постоянные:** ALG04, schema enum, диапазоны RetrievalBudget. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** QueryFeatures → 08.05. Ошибка → DomainError, без выдачи разрешающего плана. Аудит без текста и скрытых IDs.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["ScopedQuery"] --> B["QueryFeatureExtractor"]
 B -->|"Проверка"| C["Local tokenizer, rule classifier"]
 C -->|"Scoped result"| B
 B -->|"QueryFeatures"| D["08.05"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class QueryFeatureExtractor {
  +execute(ScopedQuery input) TypedResult
 }
 class ScopedQuery {
  +validate() bool
 }
 class QueryFeatures {
  +validate() bool
 }
 QueryFeatureExtractor ..> ScopedQuery
 QueryFeatureExtractor ..> QueryFeatures
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as QueryFeatureExtractor
 participant C as Local tokenizer, rule classifier
 participant D as 08.05
 A->>B: ScopedQuery
 B->>C: Хешировать исходный вопрос без подмены
 C-->>B: scoped result
 B->>B: Извлечь признаки без сетевых вызовов
 B->>B: Проверить пригодность запроса к режимам
 alt checks pass
  B-->>D: QueryFeatures
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Query digest связан с оригиналом
 Received --> Rejected: input failure
 Checked --> Processed: Признаки в бюджете
 Checked --> Rejected: operation failure
 Processed --> Ready: Нет скрытых управляющих команд
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** hash=SHA256(UTF8(query)); признаки только производные. O(Q) токенизация и правила, при локальной модели отдельно T_model.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Хешировать исходный вопрос без подмены"]
 A --> Q{"Query digest связан с оригиналом?"}
 Q -->|Да| B["Извлечь признаки без сетевых вызовов"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Признаки в бюджете?"}
 W -->|Да| C["Проверить пригодность запроса к режимам"]
 W -->|Нет| X
 C --> R{"Нет скрытых управляющих команд?"}
 R -->|Да| O["QueryFeatures"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Хешировать исходный вопрос без подмены
require(Query digest связан с оригиналом)
Извлечь признаки без сетевых вызовов
require(Признаки в бюджете)
Проверить пригодность запроса к режимам
require(Нет скрытых управляющих команд)
return validate_output(QueryFeatures)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** Не переписывать исходный запрос без версионированного алгоритма. Точные нормы, ID и даты подсказывают lexical, отношения — graph, семантика — vector. Признаки эвристические, не полномочия.

**7. Источник:** Robertson, Zaragoza 2009; Lewis et al. 2020. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| PLN-04-T1 | кириллица → стабильный UTF-8 hash | NOT_RUN |
| PLN-04-T2 | перестановка текста → иной hash | NOT_RUN |
| PLN-04-T3 | инъекция → не меняет policy | NOT_RUN |
| PLN-04-T4 | ID нормы → lexical feature | NOT_RUN |
| PLN-04-T5 | вопрос о связи → relation feature | NOT_RUN |

#### CMP-08.05 — Выбор разрешённого режима поиска / ALINA-CMP08-ALG05

**1. Назначение:** Выбор разрешённого режима поиска. Владелец CMP-08, трасса TZ-M07/M15, TZ-T07/T15, ADR-FTH-005/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| QueryFeatures | Policy, published KB, pinned profile, budget, deadline | ModeDecision → 08.06 | Capability registry, pinned retrieval profile |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| available_modes | set | готовые проекции |
| allowed_modes | set | политика и профиль |
| mode | enum | LEXICAL VECTOR HYBRID GRAPH_HYBRID |
| priority | list | профиль |
| reason_code | string | локальное обоснование |

**Источники:** вход предыдущего подблока, каноничная KB CMP-14, профиль CMP-15, решения CMP-02, манифесты CMP-06/07; временные результаты ModeRouter. **Постоянные:** ALG05, schema enum, диапазоны RetrievalBudget. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** ModeDecision → 08.06. Ошибка → DomainError, без выдачи разрешающего плана. Аудит без текста и скрытых IDs.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["QueryFeatures"] --> B["ModeRouter"]
 B -->|"Проверка"| C["Capability registry, pinned retrieval profile"]
 C -->|"Scoped result"| B
 B -->|"ModeDecision"| D["08.06"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ModeRouter {
  +execute(QueryFeatures input) TypedResult
 }
 class QueryFeatures {
  +validate() bool
 }
 class ModeDecision {
  +validate() bool
 }
 ModeRouter ..> QueryFeatures
 ModeRouter ..> ModeDecision
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as ModeRouter
 participant C as Capability registry, pinned retrieval profile
 participant D as 08.06
 A->>B: QueryFeatures
 B->>C: Пересечь готовые возможности и разрешённые режимы
 C-->>B: scoped result
 B->>B: Применить детерминированное правило по признакам
 B->>B: Проверить graph hops и совместимость индекса
 alt checks pass
  B-->>D: ModeDecision
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Есть допустимый режим
 Received --> Rejected: input failure
 Checked --> Processed: Выбранный режим поддержан
 Checked --> Rejected: operation failure
 Processed --> Ready: Ограничения соблюдены
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** M=available∩allowed∩budget_feasible; mode=first(profile_rank(features,M)), O(|M|) при фиксированном enum.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Пересечь готовые возможности и разрешённые режимы"]
 A --> Q{"Есть допустимый режим?"}
 Q -->|Да| B["Применить детерминированное правило по признакам"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Выбранный режим поддержан?"}
 W -->|Да| C["Проверить graph hops и совместимость индекса"]
 W -->|Нет| X
 C --> R{"Ограничения соблюдены?"}
 R -->|Да| O["ModeDecision"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Пересечь готовые возможности и разрешённые режимы
require(Есть допустимый режим)
Применить детерминированное правило по признакам
require(Выбранный режим поддержан)
Проверить graph hops и совместимость индекса
require(Ограничения соблюдены)
return validate_output(ModeDecision)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** Нет автоматического расширения scope или бюджета. VECTOR требует READY matching index, LEXICAL — готовой разрешённой лексической проекции, HYBRID — обеих, GRAPH_HYBRID — binding графа и поддерживаемого seed retrieval. Поскольку CMP-07 только vector, lexical не считать доступным без отдельной проекции.

**7. Источник:** Lewis et al. 2020 §2; Edge et al. 2024 §3; Robertson, Zaragoza 2009. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| PLN-05-T1 | lexical недоступен → не выбирать | NOT_RUN |
| PLN-05-T2 | graph mode с max_hops=0 → недопустим по проектному правилу | NOT_RUN |
| PLN-05-T3 | несовместимая model_revision → исключить VECTOR | NOT_RUN |
| PLN-05-T4 | нет режимов → BLOCKED | NOT_RUN |
| PLN-05-T5 | одинаковый профиль и признаки → одинаковый mode | NOT_RUN |

#### CMP-08.06 — Расчёт и распределение бюджета / ALINA-CMP08-ALG06

**1. Назначение:** Расчёт и распределение бюджета. Владелец CMP-08, трасса TZ-M07/M15, TZ-T07/T15, ADR-FTH-005/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| ModeDecision | Policy, published KB, pinned profile, budget, deadline | BoundedPlan → 08.07 | Retrieval profile, monotonic clock |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| top_k | uint | 1..10 |
| max_hops | uint | 0..2 |
| max_context_tokens | uint | 1..2048 |
| timeout_ms | uint | 1..180000 |
| remaining_ms | uint | остаток |
| mode | enum | решение |

**Источники:** вход предыдущего подблока, каноничная KB CMP-14, профиль CMP-15, решения CMP-02, манифесты CMP-06/07; временные результаты BudgetAllocator. **Постоянные:** ALG06, schema enum, диапазоны RetrievalBudget. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** BoundedPlan → 08.07. Ошибка → DomainError, без выдачи разрешающего плана. Аудит без текста и скрытых IDs.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["ModeDecision"] --> B["BudgetAllocator"]
 B -->|"Проверка"| C["Retrieval profile, monotonic clock"]
 C -->|"Scoped result"| B
 B -->|"BoundedPlan"| D["08.07"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class BudgetAllocator {
  +execute(ModeDecision input) TypedResult
 }
 class ModeDecision {
  +validate() bool
 }
 class BoundedPlan {
  +validate() bool
 }
 BudgetAllocator ..> ModeDecision
 BudgetAllocator ..> BoundedPlan
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as BudgetAllocator
 participant C as Retrieval profile, monotonic clock
 participant D as 08.07
 A->>B: ModeDecision
 B->>C: Проверить пределы контракта
 C-->>B: scoped result
 B->>B: Сузить бюджет по профилю и remaining time
 B->>B: Разделить внутренние квоты между операциями
 alt checks pass
  B-->>D: BoundedPlan
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Все значения в диапазонах
 Received --> Rejected: input failure
 Checked --> Processed: Остаток положителен
 Checked --> Rejected: operation failure
 Processed --> Ready: Нет превышения верхних границ
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** b_eff=min(b_request,b_policy,b_profile) покомпонентно, deadline=start+timeout, remaining=max(0,deadline−now). O(1), внутренние candidate/edge quotas отдельно.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить пределы контракта"]
 A --> Q{"Все значения в диапазонах?"}
 Q -->|Да| B["Сузить бюджет по профилю и remaining time"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Остаток положителен?"}
 W -->|Да| C["Разделить внутренние квоты между операциями"]
 W -->|Нет| X
 C --> R{"Нет превышения верхних границ?"}
 R -->|Да| O["BoundedPlan"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Проверить пределы контракта
require(Все значения в диапазонах)
Сузить бюджет по профилю и remaining time
require(Остаток положителен)
Разделить внутренние квоты между операциями
require(Нет превышения верхних границ)
return validate_output(BoundedPlan)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** top_k — максимум выдачи, не размер всех кандидатов. Внутренние лимиты ANN candidates, visited nodes, degree и prompt tokens требуют профиля. max_hops=2 не ограничивает fan-out сам по себе.

**7. Источник:** Edge et al. 2024 §3; проектный TZ-M15. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| PLN-06-T1 | top_k=11 → INVALID | NOT_RUN |
| PLN-06-T2 | max_hops=3 → INVALID | NOT_RUN |
| PLN-06-T3 | tokens=2049 → INVALID | NOT_RUN |
| PLN-06-T4 | timeout истёк → TIMEOUT | NOT_RUN |
| PLN-06-T5 | профиль строже → бюджет только уменьшается | NOT_RUN |

#### CMP-08.07 — Формирование и валидация плана / ALINA-CMP08-ALG07

**1. Назначение:** Формирование и валидация плана. Владелец CMP-08, трасса TZ-M07/M15, TZ-T07/T15, ADR-FTH-005/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| BoundedPlan | Policy, published KB, pinned profile, budget, deadline | ValidatedPlan → 08.08 | PlanStore schema, canonical serializer |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| plan_id | string | идентификатор |
| kb | KBVersion | закреплённая версия |
| query_sha256 | hex64 | хеш |
| mode | enum | способ |
| budget | RetrievalBudget | пределы |
| scope | string[] | допуск |

**Источники:** вход предыдущего подблока, каноничная KB CMP-14, профиль CMP-15, решения CMP-02, манифесты CMP-06/07; временные результаты PlanAssembler. **Постоянные:** ALG07, schema enum, диапазоны RetrievalBudget. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** ValidatedPlan → 08.08. Ошибка → DomainError, без выдачи разрешающего плана. Аудит без текста и скрытых IDs.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["BoundedPlan"] --> B["PlanAssembler"]
 B -->|"Проверка"| C["PlanStore schema, canonical serializer"]
 C -->|"Scoped result"| B
 B -->|"ValidatedPlan"| D["08.08"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class PlanAssembler {
  +execute(BoundedPlan input) TypedResult
 }
 class BoundedPlan {
  +validate() bool
 }
 class ValidatedPlan {
  +validate() bool
 }
 PlanAssembler ..> BoundedPlan
 PlanAssembler ..> ValidatedPlan
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as PlanAssembler
 participant C as PlanStore schema, canonical serializer
 participant D as 08.08
 A->>B: BoundedPlan
 B->>C: Собрать RetrievalPlan из серверных данных
 C-->>B: scoped result
 B->>B: Связать план с query, principal и snapshot
 B->>B: Проверить строгую схему и scope
 alt checks pass
  B-->>D: ValidatedPlan
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Все поля обязательные есть
 Received --> Rejected: input failure
 Checked --> Processed: Binding неизменяем
 Checked --> Rejected: operation failure
 Processed --> Ready: Нет лишних полей
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** plan_binding=canonical(tenant,principal,purpose,query_hash,kb_manifest,mode,budget,policy,epoch,profile). O(Q+S) при сериализации метаданных.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Собрать RetrievalPlan из серверных данных"]
 A --> Q{"Все поля обязательные есть?"}
 Q -->|Да| B["Связать план с query, principal и snapshot"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Binding неизменяем?"}
 W -->|Да| C["Проверить строгую схему и scope"]
 W -->|Нет| X
 C --> R{"Нет лишних полей?"}
 R -->|Да| O["ValidatedPlan"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Собрать RetrievalPlan из серверных данных
require(Все поля обязательные есть)
Связать план с query, principal и snapshot
require(Binding неизменяем)
Проверить строгую схему и scope
require(Нет лишних полей)
return validate_output(ValidatedPlan)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** Публичный RetrievalPlan не содержит principal, profile revision, deadline: обязательны закрытые метаданные PlanStore, иначе CMP-09 не сможет проверить binding. Хеш запроса не является разрешением и может быть чувствительным.

**7. Источник:** W3C PROV-DM §5.1; NIST SP 800-162. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| PLN-07-T1 | подмена query hash → CONFLICT | NOT_RUN |
| PLN-07-T2 | подмена scope → DENIED | NOT_RUN |
| PLN-07-T3 | нет budget → INVALID | NOT_RUN |
| PLN-07-T4 | лишнее поле → INVALID | NOT_RUN |
| PLN-07-T5 | валидный binding → ValidatedPlan | NOT_RUN |

#### CMP-08.08 — Фиксация плана и безопасная передача CMP-09 / ALINA-CMP08-ALG08

**1. Назначение:** Фиксация плана и безопасная передача CMP-09. Владелец CMP-08, трасса TZ-M07/M15, TZ-T07/T15, ADR-FTH-005/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| ValidatedPlan | Policy, published KB, pinned profile, budget, deadline | CMP08Result → CMP-09 Retriever | PlanStore, CMP-02 policy fence, audit |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| plan_id | string | ключ |
| receipt | record | квитанция |
| epoch | uint | ревокация |
| expires_at | instant | внутренний срок |
| trace_id | string | аудит |

**Источники:** вход предыдущего подблока, каноничная KB CMP-14, профиль CMP-15, решения CMP-02, манифесты CMP-06/07; временные результаты PlanCommitGate. **Постоянные:** ALG08, schema enum, диапазоны RetrievalBudget. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** CMP08Result → CMP-09 Retriever. Ошибка → DomainError, без выдачи разрешающего плана. Аудит без текста и скрытых IDs.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["ValidatedPlan"] --> B["PlanCommitGate"]
 B -->|"Проверка"| C["PlanStore, CMP-02 policy fence, audit"]
 C -->|"Scoped result"| B
 B -->|"CMP08Result"| D["CMP-09 Retriever"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class PlanCommitGate {
  +execute(ValidatedPlan input) TypedResult
 }
 class ValidatedPlan {
  +validate() bool
 }
 class CMP08Result {
  +validate() bool
 }
 PlanCommitGate ..> ValidatedPlan
 PlanCommitGate ..> CMP08Result
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as PlanCommitGate
 participant C as PlanStore, CMP-02 policy fence, audit
 participant D as CMP-09 Retriever
 A->>B: ValidatedPlan
 B->>C: Повторно проверить права и зависимости
 C-->>B: scoped result
 B->>B: Атомарно сохранить binding и receipt
 B->>B: Передать план связанному вызывающему
 alt checks pass
  B-->>D: CMP08Result
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Epoch и KB актуальны
 Received --> Rejected: input failure
 Checked --> Processed: Запись подтверждена
 Checked --> Rejected: operation failure
 Processed --> Ready: Срок и мандат действуют
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** release = valid_plan ∧ current_policy ∧ deps_valid ∧ not_expired ∧ receipt. O(1) commit metadata плюс revalidation.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Повторно проверить права и зависимости"]
 A --> Q{"Epoch и KB актуальны?"}
 Q -->|Да| B["Атомарно сохранить binding и receipt"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Запись подтверждена?"}
 W -->|Да| C["Передать план связанному вызывающему"]
 W -->|Нет| X
 C --> R{"Срок и мандат действуют?"}
 R -->|Да| O["CMP08Result"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Повторно проверить права и зависимости
require(Epoch и KB актуальны)
Атомарно сохранить binding и receipt
require(Запись подтверждена)
Передать план связанному вызывающему
require(Срок и мандат действуют)
return validate_output(CMP08Result)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** План не содержит результатов поиска. CMP09Request содержит ctx и plan, но не query. CMP-09 получает исходный query через защищённый PlanStore по plan_id, сверяет digest, principal, purpose и срок. Повтор идемпотентен только по согласованному ключу и актуальному допуску. Без квитанции выдачи нет.

**7. Источник:** NIST SP 800-162; W3C PROV-DM. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| PLN-08-T1 | отзыв перед записью → DENIED | NOT_RUN |
| PLN-08-T2 | сбой PlanStore → BLOCKED | NOT_RUN |
| PLN-08-T3 | истёкший deadline → TIMEOUT | NOT_RUN |
| PLN-08-T4 | чужой principal запрашивает plan → DENIED | NOT_RUN |
| PLN-08-T5 | валидный receipt → CMP08Result ok true | NOT_RUN |

### CMP-08 — информационная модель, режимы и интерфейсы

<details>
<summary><strong>ERD — план и закрытый binding</strong> — раскрыть схему</summary>

```mermaid
erDiagram
 KB_VERSION ||--o{ RETRIEVAL_PLAN : pins
 RETRIEVAL_PLAN ||--|| PLAN_BINDING : binds
 RETRIEVAL_PLAN ||--|| PLAN_RECEIPT : records
 KB_VERSION {
 string tenant_id PK
 string kb_id PK
 string version PK
 string manifest_sha256
 }
 RETRIEVAL_PLAN {
 string tenant_id PK
 string plan_id PK
 string kb_id FK
 string kb_version FK
 string query_sha256
 string mode
 }
 PLAN_BINDING {
 string tenant_id PK
 string plan_id PK
 string principal_id
 string purpose
 string query_ref
 string profile_revision
 string expires_at
 }
 PLAN_RECEIPT {
 string tenant_id PK
 string plan_id PK
 string digest
 string policy_revision
 int revocation_epoch
 }
```

</details>


| Порт | Вход | Выход | Правило |
|---|---|---|---|
| plan | CMP08Request | CMP08Result | ctx, query, kb, budget обязательны |
| query | string | query_sha256 | длина 1–16384, хеш точных UTF-8 bytes |
| budget | RetrievalBudget | effective budget | top_k 1–10, hops 0–2, tokens 1–2048, timeout 1–180000 ms |
| success | RetrievalPlan | CMP-09 | plan_id, kb, query_sha256, mode, budget, policy_revision, revocation_epoch, scope |
| error | DomainError | caller | typed code, trace_id |

| Режим | Требуемая возможность | Приоритет как проектная гипотеза |
|---|---|---|
| LEXICAL | проверенная лексическая проекция | точные ID и термины |
| VECTOR | READY индекс CMP-07 и совместимый encoder | семантический запрос |
| HYBRID | обе проекции | смешанный запрос |
| GRAPH_HYBRID | опубликованный граф, разрешённый seed retriever, hops ≥ 1 | связи и многошаговый вопрос |

**Алгоритм выбора:** профиль задаёт полную детерминированную таблицу порядка режимов для признаков. Если предпочтительный режим недоступен, допускается только заранее описанный следующий режим из пересечения capability и policy, иначе BLOCKED. Не понижать требования безопасности. Режим не гарантирует качество выдачи. Переход на BM25 без доступной проекции запрещён.

**Инварианты:** plan_id не bearer credential; проверяются principal, purpose, tenant, query digest, KB manifest, policy revision, epoch, TTL. Запись plan binding и receipt атомарна. Удаление query_ref после истечения срока не удаляет безопасные audit metadata. План не содержит доказательств, ранжирование и token packing выполняет CMP-09.

**Метрики:** mode validity rate = valid decisions / all decisions; unsafe mode choices = 0 в отрицательном наборе. Измерять latency p50/p95 планирования, долю BLOCKED, корректность маршрутизации по независимому корпусу. Оценивать downstream Recall@k и nDCG@k по одинаковым snapshot, policy и бюджету. Режим выбирается не по потенциальному превышению доступного scope. Численные целевые пороги OPEN.

**Библиография:**
- Vincent Hu, David Ferraiolo, Richard Kuhn, Adam Schnitzer, Kenneth Sandlin, Robert Miller, Karen Scarfone. *Guide to Attribute Based Access Control (ABAC) Definition and Considerations*, [NIST SP 800-162](https://csrc.nist.gov/pubs/sp/800/162/upd2/final), §2–3. Решение по атрибутам субъекта, объекта, операции и среды.
- Patrick Lewis и соавторы. *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*, NeurIPS 2020, [§2](https://proceedings.nips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html). Архитектурное разделение retrieval и generation. Полный состав авторов см. CMP-07.
- Darren Edge и соавторы. *From Local to Global: A Graph RAG Approach to Query-Focused Summarization*, 2024, [arXiv:2404.16130](https://arxiv.org/abs/2404.16130), §3. Граф как способ расширения retrieval; полный состав авторов см. CMP-06.
- Stephen Robertson, Hugo Zaragoza. *The Probabilistic Relevance Framework: BM25 and Beyond*, 2009, [DOI](https://doi.org/10.1561/1500000019). Лексический режим.
- Luc Moreau, Paolo Missier (ред.). *PROV-DM*, W3C Recommendation, 30.04.2013, [§5.1–5.2](https://www.w3.org/TR/prov-dm/). Привязка плана к версии источника и деятельности.

**Открытые решения:** точное mapping KB manifest → graph/index/model, защищённое хранение query_ref и TTL, idempotency key, policy fence, таблица router и внутренние квоты. Формальное соответствие ГОСТ Р 59795-2021 и ГОСТ 19.701-90 не подтверждено независимой экспертизой.

**Итог:** 8 подблоков, 40 проектных тестовых оракулов. Реализация, исполняемые тесты, CI, квалификация NOT_RUN / NOT_QUALIFIED.

## CMP-09 — Retriever (MVP)
**Трасса:** TZ-M07, TZ-M11, TZ-M15 → TZ-T07, TZ-T11, TZ-T12, TZ-T15; ADR-FTH-004, ADR-FTH-005, ADR-FTH-011; источники: [RAG](https://papers.nips.cc/paper_files/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html), [GRAPH](https://arxiv.org/abs/2404.16130), [ABAC](https://csrc.nist.gov/pubs/sp/800/162/upd2/final). Контракт: `CMP09Request` / `CMP09Result`.

### DFD
```mermaid
flowchart TD
  A["Retrieval Planner"] -->|"RetrievalPlan"| C["CMP-09 Retriever"]
  C -->|"search only authorized subgraph, validate nodes/edges/grounds, stable ranking"| X["SearchProjection"]
  X -->|"bounded result"| C
  C -->|"postcheck epoch and emit evidence, paths and token count"| D[("EvidenceContextStore")]
  D -->|"plan_id"| C
  C -->|"EvidenceContext or DomainError"| A
```
### UML class (проектный интерфейс)
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class RetrieverService {
  +retrieve(CMP09Request request) CMP09Result
 }
 class SearchProjection {
  +applyAuthorized()
 }
 class EvidenceContextStore {
  +readScoped()
  +persistReceipt()
 }
 RetrieverService --> SearchProjection : invokes
 RetrieverService --> EvidenceContextStore : scoped persistence
 RetrieverService ..> CMP09Request
 RetrieverService ..> CMP09Result
```

</details>
### UML sequence
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Retrieval Planner
 participant C as CMP-09
 participant P as Policy and Audit
 participant X as SearchProjection
 participant D as EvidenceContextStore
 A->>C: retrieve request
 C->>P: verify authority and epoch
 alt denied or stale
  C-->>A: typed error, redacted trace
 else permitted
  C->>X: verify plan, prefilter permitted candidates
  X-->>C: search only authorized subgraph, validate nodes/edges/grounds, stable ranking
  C->>P: recheck dependencies and receipt
  alt gate fails
   C-->>A: BLOCKED or REVIEW_REQUIRED
  else gate passes
   C->>D: postcheck epoch and emit evidence, paths and token count
   D-->>C: durable result or receipt
   C-->>A: EvidenceContext
  end
 end
```

</details>
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + plan_id`; основная идентичность: `plan_id`. Логические PK/FK/кардинальности: Path:(tenant,plan_id,path_id) FK plan; PathStep FK graph revision nodes/edges; Evidence FK source locators.
- Алгоритм: verify plan, prefilter permitted candidates → search only authorized subgraph; validate nodes/edges/grounds; stable ranking → postcheck epoch and emit evidence, paths and token count.
- Расчёт: frontier worst-case O(sum(d^i), i=0..h); hard cap and no partial leak. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: forbidden intermediate node or stale epoch → no context.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `EvidenceContext`, привязанный к `plan_id`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T07, TZ-T11, TZ-T12, TZ-T15; runtime NOT_RUN.

### CMP-09 — детализация 09.01–09.09 (09.12.2026)

**Статус:** DESIGN / REVIEW_REQUIRED. TZ-M07/M11/M15 → TZ-T07/T11/T12/T15, ADR-FTH-004/005/011. CMP-09 исполняет RetrievalPlan от CMP-08, а не изменяет план. EvidenceContext — набор проверяемых ссылок и путей, не окончательный ответ или подтверждение истинности. CMP-10 получает его только при актуальном мандате.

<details>
<summary><strong>Структурная схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["CMP-08: RetrievalPlan"] --> B["09.01 ExecutionGate"]
 B --> C["09.02 ScopeGate"]
 C --> D["09.03 Lexical"]
 C --> E["09.04 Vector"]
 D & E --> F["09.05 Fusion"]
 F --> G["09.06 Graph expansion"]
 F --> H["09.07 Evidence checks"]
 G --> H
 H --> I["09.08 Context packing"]
 I --> J["09.09 CommitGate"]
 J --> K["CMP-10: EvidenceContext"]
 B & C & D & E & F & G & H & I & J --> X["DomainError"]
```

</details>


**Общие условия:** внутренние DTO несут tenant, principal, purpose, неизменяемые plan/KB/graph/index bindings, policy revision, revocation epoch, deadline, trace_id. Ветви, не требуемые mode, возвращают внутренний SKIPPED, а не ошибку. Для GRAPH_HYBRID конкретный seed mode выбирается из сохранённого профиля CMP-08, не импровизируется CMP-09. Все обращения к хранилищам и локальной модели ограничены deadline, candidate/visited/edge quotas. Без доступных квот BLOCKED. Обязательное отсутствие утечек через результаты, скрытые IDs, counts, scores и диагностику. Время алгоритмов зависит от разрешённого корпуса, отдельно тестируется side-channel риск.

#### CMP-09.01 — Авторизация исполнения плана / ALINA-CMP09-ALG01

**1. Назначение:** Авторизация исполнения плана. Владелец CMP-09, трасса TZ-M07/M11/M15, TZ-T07/T11/T12/T15, ADR-FTH-004/005/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| CMP09Request | Policy, pinned plan, published KB, budget, deadline | AuthorizedExecution → 09.02 | CMP-08 PlanStore, CMP-02 Policy |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| ctx | ServerContext | серверный контекст |
| plan | RetrievalPlan | входной план |
| query | string | защищённый оригинал |
| expires_at | instant | срок |
| epoch | uint | ревокация |

**Источники:** вход предыдущих подблоков, PlanStore CMP-08, KB CMP-14, policy CMP-02, граф CMP-06, индекс CMP-07 и канонические источники CMP-04/05; локальные значения PlanExecutionGate. **Постоянные:** ALG01, schema enum, RetrievalBudget bounds. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** AuthorizedExecution → 09.02. Ошибка → DomainError, без выдачи неразрешённых данных. Аудит без текста и скрытых IDs.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["CMP09Request"] --> B["PlanExecutionGate"]
 B -->|"Проверка"| C["CMP-08 PlanStore, CMP-02 Policy"]
 C -->|"Scoped result"| B
 B -->|"AuthorizedExecution"| D["09.02"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class PlanExecutionGate {
  +execute(CMP09Request input) TypedResult
 }
 class CMP09Request {
  +validate() bool
 }
 class AuthorizedExecution {
  +validate() bool
 }
 PlanExecutionGate ..> CMP09Request
 PlanExecutionGate ..> AuthorizedExecution
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as PlanExecutionGate
 participant C as CMP-08 PlanStore, CMP-02 Policy
 participant D as 09.02
 A->>B: CMP09Request
 B->>C: Разрешить сохранённый binding по plan_id
 C-->>B: scoped result
 B->>B: Получить исходный query и проверить digest
 B->>B: Проверить текущую политику, KB и срок
 alt checks pass
  B-->>D: AuthorizedExecution
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: План и principal совпадают
 Received --> Rejected: input failure
 Checked --> Processed: SHA-256 совпадает
 Checked --> Rejected: operation failure
 Processed --> Ready: Мандат и deadline действуют
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** allow = binding_match ∧ hash_match ∧ current_policy ∧ deps_valid ∧ not_expired. O(Q+S) при проверке query и зависимостей.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Разрешить сохранённый binding по plan_id"]
 A --> Q{"План и principal совпадают?"}
 Q -->|Да| B["Получить исходный query и проверить digest"]
 Q -->|Нет| X
 
 B --> W{"SHA-256 совпадает?"}
 W -->|Да| C["Проверить текущую политику, KB и срок"]
 W -->|Нет| X
 C --> R{"Мандат и deadline действуют?"}
 R -->|Да| O["AuthorizedExecution"]
 R -->|Нет| X
 X["DomainError"]
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Разрешить сохранённый binding по plan_id
require(План и principal совпадают)
Получить исходный query и проверить digest
require(SHA-256 совпадает)
Проверить текущую политику, KB и срок
require(Мандат и deadline действуют)
return validate_output(AuthorizedExecution)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** Не принимать plan как bearer token. Запрос отсутствует в CMP09Request, разрешается через защищённый PlanStore. Нельзя продлевать deadline при повторе.

**7. Источник:** NIST SP 800-162 §2–3. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| RET-01-T1 | чужой principal → DENIED | NOT_RUN |
| RET-01-T2 | подмена scope → DENIED | NOT_RUN |
| RET-01-T3 | digest mismatch → CONFLICT | NOT_RUN |
| RET-01-T4 | TTL истёк → TIMEOUT | NOT_RUN |
| RET-01-T5 | валидный binding → AuthorizedExecution | NOT_RUN |

#### CMP-09.02 — Сбор разрешённой поисковой области / ALINA-CMP09-ALG02

**1. Назначение:** Сбор разрешённой поисковой области. Владелец CMP-09, трасса TZ-M07/M11/M15, TZ-T07/T11/T12/T15, ADR-FTH-004/005/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| AuthorizedExecution | Policy, pinned plan, published KB, budget, deadline | SearchScope → 09.03 | CMP-14 KBStore, CMP-06/07, CMP-02 |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| kb_version | string | фиксированная версия |
| graph_revision | string | версия графа |
| index_revision | string | версия индекса |
| allowed_ids | set | допустимые блоки |
| mode | enum | режим |

**Источники:** вход предыдущих подблоков, PlanStore CMP-08, KB CMP-14, policy CMP-02, граф CMP-06, индекс CMP-07 и канонические источники CMP-04/05; локальные значения AuthorizedProjectionGate. **Постоянные:** ALG02, schema enum, RetrievalBudget bounds. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** SearchScope → 09.03. Ошибка → DomainError, без выдачи неразрешённых данных. Аудит без текста и скрытых IDs.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["AuthorizedExecution"] --> B["AuthorizedProjectionGate"]
 B -->|"Проверка"| C["CMP-14 KBStore, CMP-06/07, CMP-02"]
 C -->|"Scoped result"| B
 B -->|"SearchScope"| D["09.03"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class AuthorizedProjectionGate {
  +execute(AuthorizedExecution input) TypedResult
 }
 class AuthorizedExecution {
  +validate() bool
 }
 class SearchScope {
  +validate() bool
 }
 AuthorizedProjectionGate ..> AuthorizedExecution
 AuthorizedProjectionGate ..> SearchScope
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as AuthorizedProjectionGate
 participant C as CMP-14 KBStore, CMP-06/07, CMP-02
 participant D as 09.03
 A->>B: AuthorizedExecution
 B->>C: Разрешить только прикреплённые проекции KB
 C-->>B: scoped result
 B->>B: Ограничить поисковый namespace политикой
 B->>B: Зафиксировать квоты кандидатов и обхода
 alt checks pass
  B-->>D: SearchScope
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Версии и модель совпадают
 Received --> Rejected: input failure
 Checked --> Processed: Предфильтрация действительно действует
 Checked --> Rejected: operation failure
 Processed --> Ready: Пределы утверждены
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** S = {b∈KB : allow(ctx,b) ∧ b∈plan.scope}; O(N) на явный scan либо стоимость policy index. Hidden records must not affect accessible ranking.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Разрешить только прикреплённые проекции KB"]
 A --> Q{"Версии и модель совпадают?"}
 Q -->|Да| B["Ограничить поисковый namespace политикой"]
 Q -->|Нет| X
 
 B --> W{"Предфильтрация действительно действует?"}
 W -->|Да| C["Зафиксировать квоты кандидатов и обхода"]
 W -->|Нет| X
 C --> R{"Пределы утверждены?"}
 R -->|Да| O["SearchScope"]
 R -->|Нет| X
 X["DomainError"]
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Разрешить только прикреплённые проекции KB
require(Версии и модель совпадают)
Ограничить поисковый namespace политикой
require(Предфильтрация действительно действует)
Зафиксировать квоты кандидатов и обхода
require(Пределы утверждены)
return validate_output(SearchScope)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** Предфильтр до scoring, не глобальный top-k с postfilter. Для ANN при невозможности доказать изоляцию использовать разрешённый exact baseline только в пределах утверждённого профиля, иначе BLOCKED.

**7. Источник:** NIST SP 800-162; Lewis et al. 2020. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| RET-02-T1 | чужая индексная ревизия → CONFLICT | NOT_RUN |
| RET-02-T2 | нет READY → BLOCKED | NOT_RUN |
| RET-02-T3 | скрытый ID не попадает в candidates | NOT_RUN |
| RET-02-T4 | неизолированный ANN → BLOCKED | NOT_RUN |
| RET-02-T5 | валидная область → SearchScope | NOT_RUN |

#### CMP-09.03 — Лексический поиск BM25 / ALINA-CMP09-ALG03

**1. Назначение:** Лексический поиск BM25. Владелец CMP-09, трасса TZ-M07/M11/M15, TZ-T07/T11/T12/T15, ADR-FTH-004/005/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| SearchScope | Policy, pinned plan, published KB, budget, deadline | LexicalHits → 09.05 | Authorized inverted index |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| q_terms | string[] | термины |
| df | uint | разрешённая документная частота |
| tf | uint | частота слова в документе |
| dl | uint | длина |
| avgdl | float | средняя длина |
| k1,b | float | параметры профиля |

**Источники:** вход предыдущих подблоков, PlanStore CMP-08, KB CMP-14, policy CMP-02, граф CMP-06, индекс CMP-07 и канонические источники CMP-04/05; локальные значения LexicalRetriever. **Постоянные:** ALG03, schema enum, RetrievalBudget bounds. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** LexicalHits → 09.05. Ошибка → DomainError, без выдачи неразрешённых данных. Аудит без текста и скрытых IDs.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["SearchScope"] --> B["LexicalRetriever"]
 B -->|"Проверка"| C["Authorized inverted index"]
 C -->|"Scoped result"| B
 B -->|"LexicalHits"| D["09.05"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class LexicalRetriever {
  +execute(SearchScope input) TypedResult
 }
 class SearchScope {
  +validate() bool
 }
 class LexicalHits {
  +validate() bool
 }
 LexicalRetriever ..> SearchScope
 LexicalRetriever ..> LexicalHits
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as LexicalRetriever
 participant C as Authorized inverted index
 participant D as 09.05
 A->>B: SearchScope
 B->>C: Проверить режим и доступную lexical проекцию
 C-->>B: scoped result
 B->>B: Получить posting lists и статистику разрешённого корпуса
 B->>B: Рассчитать BM25 и стабильный top candidates
 alt checks pass
  B-->>D: LexicalHits
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Режим требует lexical
 Received --> Rejected: input failure
 Checked --> Processed: Статистика не раскрывает скрытые записи
 Checked --> Rejected: operation failure
 Processed --> Ready: Scores конечны и список ограничен
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** BM25(d,q)=Σ IDF(t)·tf(t,d)(k1+1)/(tf(t,d)+k1(1−b+b·dl/avgdl)); IDF=ln(1+(N−df+0.5)/(df+0.5)); N,df,avgdl из разрешённой области. При N=0 пусто, avgdl=0 не вычислять. O(P+C log L) для P postings и C candidates с heap L.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить режим и доступную lexical проекцию"]
 A --> Q{"Режим требует lexical?"}
 Q -->|Да| B["Получить posting lists и статистику разрешённого корпуса"]
 Q -->|Нет| N
 N{"Ветвь не требуется по плану?"}
 N -->|Да| P["SKIPPED / empty paths"]
 N -->|Нет| X
 P --> T
 B --> W{"Статистика не раскрывает скрытые записи?"}
 W -->|Да| C["Рассчитать BM25 и стабильный top candidates"]
 W -->|Нет| X
 C --> R{"Scores конечны и список ограничен?"}
 R -->|Да| O["LexicalHits"]
 R -->|Нет| X
 X["DomainError"]
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
if not required_by_plan(snapshot): return SKIPPED_or_empty_paths
Проверить режим и доступную lexical проекцию
require(Режим требует lexical)
Получить posting lists и статистику разрешённого корпуса
require(Статистика не раскрывает скрытые записи)
Рассчитать BM25 и стабильный top candidates
require(Scores конечны и список ограничен)
return validate_output(LexicalHits)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** Не считать lexical доступным автоматически: CMP-07 строит векторный индекс. Если режим не требует lexical, возвращать SKIPPED внутренней ветви. При требуемой недоступной проекции BLOCKED, не менять режим.

**7. Источник:** Robertson, Zaragoza 2009, §3. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| RET-03-T1 | LEXICAL без проекции → BLOCKED | NOT_RUN |
| RET-03-T2 | VECTOR → SKIPPED | NOT_RUN |
| RET-03-T3 | N=0 → пустой список | NOT_RUN |
| RET-03-T4 | точный термин → ожидаемый порядок на fixture | NOT_RUN |
| RET-03-T5 | скрытый документ не меняет статистику | NOT_RUN |

#### CMP-09.04 — Векторный поиск и точный эталон / ALINA-CMP09-ALG04

**1. Назначение:** Векторный поиск и точный эталон. Владелец CMP-09, трасса TZ-M07/M11/M15, TZ-T07/T11/T12/T15, ADR-FTH-004/005/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| SearchScope | Policy, pinned plan, published KB, budget, deadline | VectorHits → 09.05 | Local query encoder, CMP-07 VectorProjection |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| query_vector | float[] | вектор запроса |
| D | uint | размерность |
| metric | enum | cosine или dot |
| candidate_limit | uint | профиль |
| score | float | сходство |

**Источники:** вход предыдущих подблоков, PlanStore CMP-08, KB CMP-14, policy CMP-02, граф CMP-06, индекс CMP-07 и канонические источники CMP-04/05; локальные значения VectorRetriever. **Постоянные:** ALG04, schema enum, RetrievalBudget bounds. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** VectorHits → 09.05. Ошибка → DomainError, без выдачи неразрешённых данных. Аудит без текста и скрытых IDs.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["SearchScope"] --> B["VectorRetriever"]
 B -->|"Проверка"| C["Local query encoder, CMP-07 VectorProjection"]
 C -->|"Scoped result"| B
 B -->|"VectorHits"| D["09.05"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class VectorRetriever {
  +execute(SearchScope input) TypedResult
 }
 class SearchScope {
  +validate() bool
 }
 class VectorHits {
  +validate() bool
 }
 VectorRetriever ..> SearchScope
 VectorRetriever ..> VectorHits
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as VectorRetriever
 participant C as Local query encoder, CMP-07 VectorProjection
 participant D as 09.05
 A->>B: SearchScope
 B->>C: Проверить режим и совпадение embedding space
 C-->>B: scoped result
 B->>B: Кодировать query локальной закреплённой моделью
 B->>B: Ранжировать только разрешённые записи
 alt checks pass
  B-->>D: VectorHits
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Векторная ветвь требуется
 Received --> Rejected: input failure
 Checked --> Processed: Размерность и числа корректны
 Checked --> Rejected: operation failure
 Processed --> Ready: Квоты и метрика соблюдены
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** cos(q,v)=q·v/(||q||₂||v||₂); dot=q·v для dot profile. Exact O(ND+N log L), HNSW approximate empirically measured recall. Нулевые нормы для cosine → REVIEW_REQUIRED.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить режим и совпадение embedding space"]
 A --> Q{"Векторная ветвь требуется?"}
 Q -->|Да| B["Кодировать query локальной закреплённой моделью"]
 Q -->|Нет| N
 N{"Ветвь не требуется по плану?"}
 N -->|Да| P["SKIPPED / empty paths"]
 N -->|Нет| X
 P --> T
 B --> W{"Размерность и числа корректны?"}
 W -->|Да| C["Ранжировать только разрешённые записи"]
 W -->|Нет| X
 C --> R{"Квоты и метрика соблюдены?"}
 R -->|Да| O["VectorHits"]
 R -->|Нет| X
 X["DomainError"]
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
if not required_by_plan(snapshot): return SKIPPED_or_empty_paths
Проверить режим и совпадение embedding space
require(Векторная ветвь требуется)
Кодировать query локальной закреплённой моделью
require(Размерность и числа корректны)
Ранжировать только разрешённые записи
require(Квоты и метрика соблюдены)
return validate_output(VectorHits)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** HNSW допустим при подтверждённой изоляции и сравнении с exact. Нельзя автоматически заменять метрику. LEXICAL → SKIPPED внутренней ветви; требуемая недоступная ветвь → BLOCKED.

**7. Источник:** Karpukhin et al. 2020 §3; Malkov, Yashunin 2016. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| RET-04-T1 | неверная D → CONFLICT | NOT_RUN |
| RET-04-T2 | NaN → INVALID | NOT_RUN |
| RET-04-T3 | zero norm cosine → REVIEW_REQUIRED | NOT_RUN |
| RET-04-T4 | LEXICAL → SKIPPED | NOT_RUN |
| RET-04-T5 | fixture vectors → ожидаемый порядок | NOT_RUN |

#### CMP-09.05 — Объединение и стабильное ранжирование / ALINA-CMP09-ALG05

**1. Назначение:** Объединение и стабильное ранжирование. Владелец CMP-09, трасса TZ-M07/M11/M15, TZ-T07/T11/T12/T15, ADR-FTH-004/005/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| SearchScope + branch hits | Policy, pinned plan, published KB, budget, deadline | RankedSeeds → 09.06 | Local fusion engine |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| lex_rank | map | ранг lexical |
| vec_rank | map | ранг vector |
| rrf_k | float | параметр |
| seed_id | string | каноничный ID |
| score | float | итог |

**Источники:** вход предыдущих подблоков, PlanStore CMP-08, KB CMP-14, policy CMP-02, граф CMP-06, индекс CMP-07 и канонические источники CMP-04/05; локальные значения RankFusion. **Постоянные:** ALG05, schema enum, RetrievalBudget bounds. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** RankedSeeds → 09.06. Ошибка → DomainError, без выдачи неразрешённых данных. Аудит без текста и скрытых IDs.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["SearchScope + branch hits"] --> B["RankFusion"]
 B -->|"Проверка"| C["Local fusion engine"]
 C -->|"Scoped result"| B
 B -->|"RankedSeeds"| D["09.06"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class RankFusion {
  +execute(SearchScopeAndBranchHits input) TypedResult
 }
 class SearchScopeAndBranchHits {
  +validate() bool
 }
 class RankedSeeds {
  +validate() bool
 }
 RankFusion ..> SearchScopeAndBranchHits
 RankFusion ..> RankedSeeds
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as RankFusion
 participant C as Local fusion engine
 participant D as 09.06
 A->>B: SearchScope + branch hits
 B->>C: Проверить комплектность требуемых ветвей
 C-->>B: scoped result
 B->>B: Сопоставить результаты по каноничному block ID
 B->>B: Вычислить RRF или сохранить single rank
 alt checks pass
  B-->>D: RankedSeeds
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Все обязательные ветви выполнены
 Received --> Rejected: input failure
 Checked --> Processed: Нет коллизий источников
 Checked --> Rejected: operation failure
 Processed --> Ready: Порядок устойчив и ограничен
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** RRF(d)=Σ_{r:d∈r}1/(k_RRF+rank_r(d)), rank от 1, k_RRF>0. O(C log C) сортировка union, tie-break canonical ID. Отсутствие в списке даёт 0 contribution.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить комплектность требуемых ветвей"]
 A --> Q{"Все обязательные ветви выполнены?"}
 Q -->|Да| B["Сопоставить результаты по каноничному block ID"]
 Q -->|Нет| X
 
 B --> W{"Нет коллизий источников?"}
 W -->|Да| C["Вычислить RRF или сохранить single rank"]
 W -->|Нет| X
 C --> R{"Порядок устойчив и ограничен?"}
 R -->|Да| O["RankedSeeds"]
 R -->|Нет| X
 X["DomainError"]
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Проверить комплектность требуемых ветвей
require(Все обязательные ветви выполнены)
Сопоставить результаты по каноничному block ID
require(Нет коллизий источников)
Вычислить RRF или сохранить single rank
require(Порядок устойчив и ограничен)
return validate_output(RankedSeeds)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** RRF не требует сопоставимых шкал BM25/cosine. Параметр k_RRF утверждается профилем, не считать 60 обязательным. Для single mode не пересчитывать скор; no fusion при сбое обязательной ветви.

**7. Источник:** Cormack, Clarke, Büttcher 2009 pp.758–759. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| RET-05-T1 | дубликат block ID → один seed | NOT_RUN |
| RET-05-T2 | tie → сортировка ID | NOT_RUN |
| RET-05-T3 | отсутствующий rank → 0 contribution | NOT_RUN |
| RET-05-T4 | сбой требуемой ветви → BLOCKED | NOT_RUN |
| RET-05-T5 | известные ранги → ручной RRF oracle | NOT_RUN |

#### CMP-09.06 — Ограниченный обход графа и доказательство пути / ALINA-CMP09-ALG06

**1. Назначение:** Ограниченный обход графа и доказательство пути. Владелец CMP-09, трасса TZ-M07/M11/M15, TZ-T07/T11/T12/T15, ADR-FTH-004/005/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| RankedSeeds | Policy, pinned plan, published KB, budget, deadline | CandidatePaths → 09.07 | CMP-06 GraphStore, CMP-02 Policy |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| queue | deque | фронт BFS |
| visited | set | пары seed/node |
| depth | uint | число рёбер |
| edge_ids | string[] | путь |
| ground_claim_ids | string[] | основания |
| node_cap | uint | quota |

**Источники:** вход предыдущих подблоков, PlanStore CMP-08, KB CMP-14, policy CMP-02, граф CMP-06, индекс CMP-07 и канонические источники CMP-04/05; локальные значения GraphPathExpander. **Постоянные:** ALG06, schema enum, RetrievalBudget bounds. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** CandidatePaths → 09.07. Ошибка → DomainError, без выдачи неразрешённых данных. Аудит без текста и скрытых IDs.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["RankedSeeds"] --> B["GraphPathExpander"]
 B -->|"Проверка"| C["CMP-06 GraphStore, CMP-02 Policy"]
 C -->|"Scoped result"| B
 B -->|"CandidatePaths"| D["09.07"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class GraphPathExpander {
  +execute(RankedSeeds input) TypedResult
 }
 class RankedSeeds {
  +validate() bool
 }
 class CandidatePaths {
  +validate() bool
 }
 GraphPathExpander ..> RankedSeeds
 GraphPathExpander ..> CandidatePaths
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as GraphPathExpander
 participant C as CMP-06 GraphStore, CMP-02 Policy
 participant D as 09.07
 A->>B: RankedSeeds
 B->>C: Разрешить seed блоки к claim IDs
 C-->>B: scoped result
 B->>B: Обойти разрешённые соседства в пределах hops
 B->>B: Проверить целостность пути и квоты
 alt checks pass
  B-->>D: CandidatePaths
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Seed mapping подтверждён
 Received --> Rejected: input failure
 Checked --> Processed: Каждый node, edge, ground разрешён
 Checked --> Rejected: operation failure
 Processed --> Ready: Путь доказуем и ограничен
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** BFS O(V_a+E_a) по посещённому разрешённому подграфу, worst frontier Σ d^i для i=0..h; hard cap nodes/edges. len(edge_ids)=len(node_ids)−1, h≤2. Дедуп по seed/node, только первый детерминированный путь MVP.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Разрешить seed блоки к claim IDs"]
 A --> Q{"Seed mapping подтверждён?"}
 Q -->|Да| B["Обойти разрешённые соседства в пределах hops"]
 Q -->|Нет| N
 N{"Ветвь не требуется по плану?"}
 N -->|Да| P["SKIPPED / empty paths"]
 N -->|Нет| X
 P --> T
 B --> W{"Каждый node, edge, ground разрешён?"}
 W -->|Да| C["Проверить целостность пути и квоты"]
 W -->|Нет| X
 C --> R{"Путь доказуем и ограничен?"}
 R -->|Да| O["CandidatePaths"]
 R -->|Нет| X
 X["DomainError"]
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
if not required_by_plan(snapshot): return SKIPPED_or_empty_paths
Разрешить seed блоки к claim IDs
require(Seed mapping подтверждён)
Обойти разрешённые соседства в пределах hops
require(Каждый node, edge, ground разрешён)
Проверить целостность пути и квоты
require(Путь доказуем и ограничен)
return validate_output(CandidatePaths)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** Не проходить через скрытый промежуточный узел. Направление ребра проверяется по политике профиля, REFUTES не превращается в SUPPORTS. Non-graph mode → paths=[], без вызова graph expansion.

**7. Источник:** Cormen, Leiserson, Rivest, Stein, Introduction to Algorithms; Edge et al. 2024 §3. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| RET-06-T1 | скрытый intermediate → путь не выдаётся | NOT_RUN |
| RET-06-T2 | цикл → bounded visited | NOT_RUN |
| RET-06-T3 | hops=2 → нет пути длины 3 | NOT_RUN |
| RET-06-T4 | orphan ground → REVIEW_REQUIRED | NOT_RUN |
| RET-06-T5 | валидная цепь → GraphPathProof candidate | NOT_RUN |

#### CMP-09.07 — Проверка оснований и дедупликация доказательств / ALINA-CMP09-ALG07

**1. Назначение:** Проверка оснований и дедупликация доказательств. Владелец CMP-09, трасса TZ-M07/M11/M15, TZ-T07/T11/T12/T15, ADR-FTH-004/005/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| RankedSeeds + CandidatePaths | Policy, pinned plan, published KB, budget, deadline | ValidatedEvidence → 09.08 | CMP-05 ClaimStore, CMP-04 RepresentationStore |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| claim_id | string | утверждение |
| source_id | string | источник |
| edition_id | string | редакция |
| locator | string | адрес |
| fragment_sha256 | hex64 | целостность |
| evidence_key | tuple | идентичность |

**Источники:** вход предыдущих подблоков, PlanStore CMP-08, KB CMP-14, policy CMP-02, граф CMP-06, индекс CMP-07 и канонические источники CMP-04/05; локальные значения EvidenceGroundGate. **Постоянные:** ALG07, schema enum, RetrievalBudget bounds. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** ValidatedEvidence → 09.08. Ошибка → DomainError, без выдачи неразрешённых данных. Аудит без текста и скрытых IDs.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["RankedSeeds + CandidatePaths"] --> B["EvidenceGroundGate"]
 B -->|"Проверка"| C["CMP-05 ClaimStore, CMP-04 RepresentationStore"]
 C -->|"Scoped result"| B
 B -->|"ValidatedEvidence"| D["09.08"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class EvidenceGroundGate {
  +execute(RankedSeedsAndCandidatePaths input) TypedResult
 }
 class RankedSeedsAndCandidatePaths {
  +validate() bool
 }
 class ValidatedEvidence {
  +validate() bool
 }
 EvidenceGroundGate ..> RankedSeedsAndCandidatePaths
 EvidenceGroundGate ..> ValidatedEvidence
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as EvidenceGroundGate
 participant C as CMP-05 ClaimStore, CMP-04 RepresentationStore
 participant D as 09.08
 A->>B: RankedSeeds + CandidatePaths
 B->>C: Разрешить каждое утверждение и ссылку
 C-->>B: scoped result
 B->>B: Проверить digest, локатор и текущую политику
 B->>B: Удалить точные дубли, сохранить редакции
 alt checks pass
  B-->>D: ValidatedEvidence
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Источник и версия найдены
 Received --> Rejected: input failure
 Checked --> Processed: Основание корректно и разрешено
 Checked --> Rejected: operation failure
 Processed --> Ready: Связи и статус не искажены
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** key=(claim_id,source_id,edition_id,locator,fragment_sha256). O(G+B) при hash map и B байтах. Ссылка не подтверждает истинность, verification_status не повышается.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Разрешить каждое утверждение и ссылку"]
 A --> Q{"Источник и версия найдены?"}
 Q -->|Да| B["Проверить digest, локатор и текущую политику"]
 Q -->|Нет| X
 
 B --> W{"Основание корректно и разрешено?"}
 W -->|Да| C["Удалить точные дубли, сохранить редакции"]
 W -->|Нет| X
 C --> R{"Связи и статус не искажены?"}
 R -->|Да| O["ValidatedEvidence"]
 R -->|Нет| X
 X["DomainError"]
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Разрешить каждое утверждение и ссылку
require(Источник и версия найдены)
Проверить digest, локатор и текущую политику
require(Основание корректно и разрешено)
Удалить точные дубли, сохранить редакции
require(Связи и статус не искажены)
return validate_output(ValidatedEvidence)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** Проверять основания всех вершин и рёбер, не только конечного узла. Непригодный обязательный ground → REVIEW_REQUIRED, без выдачи невалидного пути. Не объединять разные редакции.

**7. Источник:** Moreau, Missier PROV-DM §5.2; NIST SP 800-162. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| RET-07-T1 | подмена digest → CONFLICT | NOT_RUN |
| RET-07-T2 | скрытый ground → DENIED или исключение пути по политике | NOT_RUN |
| RET-07-T3 | дубли → один evidence key | NOT_RUN |
| RET-07-T4 | разные редакции → две ссылки | NOT_RUN |
| RET-07-T5 | CANDIDATE не меняется в VERIFIED | NOT_RUN |

#### CMP-09.08 — Упаковка доказательного контекста и бюджет / ALINA-CMP09-ALG08

**1. Назначение:** Упаковка доказательного контекста и бюджет. Владелец CMP-09, трасса TZ-M07/M11/M15, TZ-T07/T11/T12/T15, ADR-FTH-004/005/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| ValidatedEvidence | Policy, pinned plan, published KB, budget, deadline | PackedContext → 09.09 | Local tokenizer, context serializer |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| evidence | EvidenceLink[] | ссылки |
| paths | GraphPathProof[] | пути |
| context_tokens | uint | факт токенов |
| top_k | uint | предел |
| token_budget | uint | предел |

**Источники:** вход предыдущих подблоков, PlanStore CMP-08, KB CMP-14, policy CMP-02, граф CMP-06, индекс CMP-07 и канонические источники CMP-04/05; локальные значения ContextPacker. **Постоянные:** ALG08, schema enum, RetrievalBudget bounds. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** PackedContext → 09.09. Ошибка → DomainError, без выдачи неразрешённых данных. Аудит без текста и скрытых IDs.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["ValidatedEvidence"] --> B["ContextPacker"]
 B -->|"Проверка"| C["Local tokenizer, context serializer"]
 C -->|"Scoped result"| B
 B -->|"PackedContext"| D["09.09"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ContextPacker {
  +execute(ValidatedEvidence input) TypedResult
 }
 class ValidatedEvidence {
  +validate() bool
 }
 class PackedContext {
  +validate() bool
 }
 ContextPacker ..> ValidatedEvidence
 ContextPacker ..> PackedContext
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as ContextPacker
 participant C as Local tokenizer, context serializer
 participant D as 09.09
 A->>B: ValidatedEvidence
 B->>C: Отсортировать доказательства и связанные пути
 C-->>B: scoped result
 B->>B: Материализовать разрешённые фрагменты и оценить токены
 B->>B: Добавить целые группы evidence и paths
 alt checks pass
  B-->>D: PackedContext
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Порядок устойчив
 Received --> Rejected: input failure
 Checked --> Processed: Каждая единица в бюджете
 Checked --> Rejected: operation failure
 Processed --> Ready: Итоговые лимиты соблюдены
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** Greedy stable packing: add group iff tokens(serialize(context+group))≤max_context_tokens and counts≤top_k≤10. O(G log G+T_tokenize), не обещать оптимальный knapsack.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Отсортировать доказательства и связанные пути"]
 A --> Q{"Порядок устойчив?"}
 Q -->|Да| B["Материализовать разрешённые фрагменты и оценить токены"]
 Q -->|Нет| X
 
 B --> W{"Каждая единица в бюджете?"}
 W -->|Да| C["Добавить целые группы evidence и paths"]
 W -->|Нет| X
 C --> R{"Итоговые лимиты соблюдены?"}
 R -->|Да| O["PackedContext"]
 R -->|Нет| X
 X["DomainError"]
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Отсортировать доказательства и связанные пути
require(Порядок устойчив)
Материализовать разрешённые фрагменты и оценить токены
require(Каждая единица в бюджете)
Добавить целые группы evidence и paths
require(Итоговые лимиты соблюдены)
return validate_output(PackedContext)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** Путь включать только вместе с обязательными ground links; union ссылок входит в лимит. Нельзя усекать цитату без нового locator. Публичный DTO содержит ссылки, не текст; token count относится к pinned materialization, закрытая квитанция связывает сериализацию.

**7. Источник:** Lewis et al. 2020 §2; проектный TZ-M15. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| RET-08-T1 | 11 links при top_k=10 → максимум 10 | NOT_RUN |
| RET-08-T2 | oversized group → не включать | NOT_RUN |
| RET-08-T3 | path без ground → не включать | NOT_RUN |
| RET-08-T4 | истёкший бюджет до полного поиска → TIMEOUT | NOT_RUN |
| RET-08-T5 | 0 валидных после полного поиска → NO_EVIDENCE | NOT_RUN |

#### CMP-09.09 — Финальная авторизация и выдача EvidenceContext / ALINA-CMP09-ALG09

**1. Назначение:** Финальная авторизация и выдача EvidenceContext. Владелец CMP-09, трасса TZ-M07/M11/M15, TZ-T07/T11/T12/T15, ADR-FTH-004/005/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| PackedContext | Policy, pinned plan, published KB, budget, deadline | CMP09Result → CMP-10 Agent Workflow | CMP-02 Policy, EvidenceContextStore |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| plan_id | string | привязка |
| status | enum | FOUND NO_EVIDENCE REVIEW_REQUIRED |
| policy_revision | string | версия |
| revocation_epoch | uint | счётчик |
| receipt | record | квитанция |

**Источники:** вход предыдущих подблоков, PlanStore CMP-08, KB CMP-14, policy CMP-02, граф CMP-06, индекс CMP-07 и канонические источники CMP-04/05; локальные значения ContextCommitGate. **Постоянные:** ALG09, schema enum, RetrievalBudget bounds. **Условно-постоянные:** snapshot, версия политики, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** CMP09Result → CMP-10 Agent Workflow. Ошибка → DomainError, без выдачи неразрешённых данных. Аудит без текста и скрытых IDs.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["PackedContext"] --> B["ContextCommitGate"]
 B -->|"Проверка"| C["CMP-02 Policy, EvidenceContextStore"]
 C -->|"Scoped result"| B
 B -->|"CMP09Result"| D["CMP-10 Agent Workflow"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ContextCommitGate {
  +execute(PackedContext input) TypedResult
 }
 class PackedContext {
  +validate() bool
 }
 class CMP09Result {
  +validate() bool
 }
 ContextCommitGate ..> PackedContext
 ContextCommitGate ..> CMP09Result
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as ContextCommitGate
 participant C as CMP-02 Policy, EvidenceContextStore
 participant D as CMP-10 Agent Workflow
 A->>B: PackedContext
 B->>C: Валидировать EvidenceContext и полноту исполнения
 C-->>B: scoped result
 B->>B: Перепроверить текущие права, зависимости и TTL
 B->>B: Сохранить receipt и выдать контекст
 alt checks pass
  B-->>D: CMP09Result
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Схема и статус согласованы
 Received --> Rejected: input failure
 Checked --> Processed: Epoch и scope актуальны
 Checked --> Rejected: operation failure
 Processed --> Ready: Квитанция подтверждена
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** FOUND ⇒ |evidence|≥1; NO_EVIDENCE ⇒ evidence=paths=[] и context_tokens=0 после полного допустимого поиска; REVIEW_REQUIRED не равен доказательству отсутствия. O(G+E) rechecks.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Валидировать EvidenceContext и полноту исполнения"]
 A --> Q{"Схема и статус согласованы?"}
 Q -->|Да| B["Перепроверить текущие права, зависимости и TTL"]
 Q -->|Нет| X
 
 B --> W{"Epoch и scope актуальны?"}
 W -->|Да| C["Сохранить receipt и выдать контекст"]
 W -->|Нет| X
 C --> R{"Квитанция подтверждена?"}
 R -->|Да| O["CMP09Result"]
 R -->|Нет| X
 X["DomainError"]
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Валидировать EvidenceContext и полноту исполнения
require(Схема и статус согласованы)
Перепроверить текущие права, зависимости и TTL
require(Epoch и scope актуальны)
Сохранить receipt и выдать контекст
require(Квитанция подтверждена)
return validate_output(CMP09Result)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** При отзыве или ошибке обязательной проверки никаких данных. Не превращать bounded timeout, недоступную ветвь, повреждение индекса в NO_EVIDENCE. EvidenceContext не является окончательным ответом.

**7. Источник:** NIST SP 800-162; W3C PROV-DM. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| RET-09-T1 | отзыв перед release → DENIED | NOT_RUN |
| RET-09-T2 | сбой receipt → BLOCKED | NOT_RUN |
| RET-09-T3 | FOUND без evidence → INVALID | NOT_RUN |
| RET-09-T4 | NO_EVIDENCE с paths → INVALID | NOT_RUN |
| RET-09-T5 | полный допустимый результат → ok true | NOT_RUN |

### CMP-09 — информационная модель, алгоритмы и интерфейсы

<details>
<summary><strong>ERD — контекст и доказательства</strong> — раскрыть схему</summary>

```mermaid
erDiagram
 RETRIEVAL_PLAN ||--o{ CONTEXT_RECEIPT : executes
 CONTEXT_RECEIPT ||--o{ CONTEXT_EVIDENCE : contains
 CONTEXT_RECEIPT ||--o{ PATH_PROOF : contains
 PATH_PROOF ||--o{ PATH_STEP : traverses
 PATH_PROOF ||--|{ PATH_GROUND : cites
 CONTEXT_EVIDENCE ||--o{ PATH_GROUND : proves
 RETRIEVAL_PLAN {
 string tenant_id PK
 string plan_id PK
 }
 CONTEXT_RECEIPT {
 string tenant_id PK
 string receipt_id PK
 string plan_id FK
 string digest
 string status
 }
 CONTEXT_EVIDENCE {
 string tenant_id PK
 string receipt_id PK
 string evidence_key PK
 string locator
 }
 PATH_PROOF {
 string tenant_id PK
 string receipt_id PK
 string path_id PK
 }
 PATH_STEP {
 string tenant_id PK
 string receipt_id PK
 string path_id PK
 int position PK
 string node_id
 string incoming_edge_id
 }
 PATH_GROUND {
 string tenant_id PK
 string receipt_id PK
 string path_id PK
 string evidence_key PK
 }
```

</details>


| Порт | Вход | Выход | Правило |
|---|---|---|---|
| retrieve | CMP09Request | CMP09Result | ctx, plan обязательны, query resolve via PlanStore |
| GraphPathProof | authorized path | paths[] | node_ids, edge_ids, grounds, policy_revision, revocation_epoch |
| EvidenceContext | validated receipt | CMP-10 | plan_id, evidence max 10, paths max 10, context_tokens 0–2048, policy_revision, revocation_epoch, status |
| failure | fail-closed gate | DomainError | typed code, trace_id |

**Уточнённая логика алгоритмов для реализации:** BM25 и vector выполняются параллельно только когда обе ветви обязательны и общий бюджет допускает параллелизм. Иначе последовательно с общим deadline. RRF никогда не включает скрытые кандидаты. Для BFS, queue элементов (seed,node,path,depth) и visited per seed; при каждом pop проверить remaining budget; если depth=h, не расширять, иначе получить только разрешённые соседства, проверять конечный узел, ребро и основания до enqueue. Цикл обрывается при пустой queue или quota; если обязательный поиск не завершён, не выдавать NO_EVIDENCE. При packing пропуск oversized группы разрешён при явной полной завершённости остальных операций, если релевантные валидные доказательства найдены, но ни одно не вместилось, REVIEW_REQUIRED, не NO_EVIDENCE.

**Инварианты:** policy fence при выдаче и повторная проверка в CMP-10 при materialization. Все составные ключи tenant/receipt/path; path step position ordered. Ground links графового пути присутствуют в общем evidence массиве, каждое звено разрешено. FOUND не утверждает истинность, NO_EVIDENCE относится только к завершённому разрешённому плану. REVIEW_REQUIRED не используется для раскрытия скрытой информации. Запрещены raw query в logs, fallback в глобальный индекс, использование plan_id как credential.

**Метрики:** Precision@k, Recall@k, MRR=1/rank первого релевантного результата (0 если нет), nDCG@k=DCG@k/IDCG@k, при IDCG=0 N/A; DCG=Σ(2^rel_i−1)/log₂(i+1). Измерять на независимом корпусе и одинаковых ACL/snapshot/budget, отдельно ANN recall относительно exact. Ground validity rate, path validity rate, cross-tenant leak count=0 на отрицательных тестах. Latency p50/p95, timeout rate, число visited и токены. Пороговые значения качества OPEN. 45 оракулов NOT_RUN.

**Библиография:**
- Stephen Robertson, Hugo Zaragoza. *The Probabilistic Relevance Framework: BM25 and Beyond*, 2009, [DOI](https://doi.org/10.1561/1500000019), §3. Лексическая модель.
- Vladimir Karpukhin и соавторы. *Dense Passage Retrieval for Open-Domain Question Answering*, EMNLP 2020, [§3](https://aclanthology.org/2020.emnlp-main.550/). Полный состав авторов см. CMP-07.
- Юрий Малков, Дмитрий Яшунин. *Efficient and robust approximate nearest neighbor search using Hierarchical Navigable Small World graphs*, [arXiv:1603.09320](https://arxiv.org/abs/1603.09320), §2–4.
- Gordon V. Cormack, Charles L. A. Clarke, Stefan Büttcher. *Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods*, SIGIR 2009, pp. 758–759, [DOI 10.1145/1571941.1572114](https://doi.org/10.1145/1571941.1572114).
- Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest, Clifford Stein. *Introduction to Algorithms*, 3rd ed., MIT Press, 2009, §22.2 Breadth-first search. BFS как алгоритмический эталон, ограничения ACL и квот проектные.
- Darren Edge и соавторы. *From Local to Global: A Graph RAG Approach to Query-Focused Summarization*, 2024, [arXiv:2404.16130](https://arxiv.org/abs/2404.16130), §3. Полный состав авторов см. CMP-06.
- Patrick Lewis и соавторы. *Retrieval-Augmented Generation*, NeurIPS 2020, [§2](https://proceedings.nips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html). Полный состав авторов см. CMP-07.
- Vincent Hu и соавторы. *Guide to ABAC*, [NIST SP 800-162](https://csrc.nist.gov/pubs/sp/800/162/upd2/final), §2–3. Полный состав авторов см. CMP-08.
- Luc Moreau, Paolo Missier (ред.). *PROV-DM*, W3C Recommendation, [§5.2](https://www.w3.org/TR/prov-dm/).

**Открытые решения:** лексическая проекция и разрешённые статистики, точный graph seed mapping, direction policy, RRF/ANN параметры, tokenizer/materialization digest, immutable query reference и TTL, policy fence, квоты и SLO. Независимая экспертиза ГОСТ Р 59795-2021, ГОСТ 19.701-90 не завершена. Реализация, CI, квалификация NOT_RUN / NOT_QUALIFIED.

## CMP-10 — Agent Workflow (MVP)
**Трасса:** TZ-M08, TZ-M11, TZ-M14, TZ-M16 → TZ-T08, TZ-T11, TZ-T14, TZ-T16; ADR-FTH-010, ADR-FTH-011; источники: [OWASP](https://genai.owasp.org/llmrisk/llm01-prompt-injection/), [NIST](https://doi.org/10.6028/NIST.AI.600-1). Контракт: `CMP10Request` / `CMP10Result`.

### DFD
```mermaid
flowchart TD
  A["API Gateway"] -->|"task + immutable config"| C["CMP-10 Agent Workflow"]
  C -->|"bounded local retrieval/inference with allowlist, checkpoint each side effect"| X["ToolGateway"]
  X -->|"bounded result"| C
  C -->|"schema validate, record draft and receipt, no authoritative release"| D[("RunStore")]
  D -->|"run_id"| C
  C -->|"DraftReport or DomainError"| A
```
### UML class (проектный интерфейс)
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class AgentWorkflowService {
  +execute(CMP10Request request) CMP10Result
 }
 class ToolGateway {
  +applyAuthorized()
 }
 class RunStore {
  +readScoped()
  +persistReceipt()
 }
 AgentWorkflowService --> ToolGateway : invokes
 AgentWorkflowService --> RunStore : scoped persistence
 AgentWorkflowService ..> CMP10Request
 AgentWorkflowService ..> CMP10Result
```

</details>
### UML sequence
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as API Gateway
 participant C as CMP-10
 participant P as Policy and Audit
 participant X as ToolGateway
 participant D as RunStore
 A->>C: execute request
 C->>P: verify authority and epoch
 alt denied or stale
  C-->>A: typed error, redacted trace
 else permitted
  C->>X: admit run and pin model/prompt/KB/policy
  X-->>C: bounded local retrieval/inference with allowlist, checkpoint each side effect
  C->>P: recheck dependencies and receipt
  alt gate fails
   C-->>A: BLOCKED or REVIEW_REQUIRED
  else gate passes
   C->>D: schema validate, record draft and receipt, no authoritative release
   D-->>C: durable result or receipt
   C-->>A: DraftReport
  end
 end
```

</details>
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + run_id`; основная идентичность: `run_id`. Логические PK/FK/кардинальности: Run:(tenant,run_id) FK design manifest; Checkpoint unique(run,step); Session scoped principal/purpose.
- Алгоритм: admit run and pin model/prompt/KB/policy → bounded local retrieval/inference with allowlist; checkpoint each side effect → schema validate, record draft and receipt; no authoritative release.
- Расчёт: steps≤max_steps; tokens≤limit; wall time≤deadline; retries bounded. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: cancel/timeout/revoke → BLOCKED; no invented evidence.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `DraftReport`, привязанный к `run_id`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T08, TZ-T11, TZ-T14, TZ-T16; runtime NOT_RUN.

### CMP-10 — детализация 10.01–10.10 (09.12.2026)

**Статус:** DESIGN / REVIEW_REQUIRED. TZ-M08/M11/M14/M16 → TZ-T08/T11/T14/T16, ADR-FTH-010/011. CMP-10 — ограниченный оркестратор локального агента. Он возвращает DraftReport, не утверждённое экспертное заключение. Модель не управляет мандатом, сетью, файловой системой, SQL или публикацией. Все зависимости закреплены manifest и входят в обязательную повторную проверку.

<details>
<summary><strong>Структурная схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["CMP-01: Task"] --> B["10.01 Admission"]
 B --> C["10.02 Manifest"]
 C --> D["10.03 Memory"]
 D --> E["10.04 Controller"]
 E --> F["10.05 ToolGateway"]
 F --> G["10.06 ContextGuard"]
 G --> H["10.07 Local inference"]
 H --> I["10.08 ClaimGate"]
 I --> J["10.09 ReviewStop"]
 J --> K["10.10 Commit"]
 K --> L["DraftReport"]
 B & C & D & E & F & G & H & I & J & K --> X["DomainError"]
```

</details>


**Общие условия:** внутренние DTO несут tenant, principal, purpose, run_id, pinned manifest, policy revision, revocation epoch, deadline, trace_id. Временное состояние изолировано по run. Бюджет RetrievalBudget (top_k 1–10, hops 0–2, context 1–2048, timeout 1–180000 ms) ограничивает retrieval, общий run использует тот же или более строгий deadline. DraftReport ограничивает tool_calls 0–10 и retry_count 0–2, прочие шаги и model tokens требуют утверждённого профиля. Guardrails проверяются до и после действия. Запрещены произвольный unbounded agent loop, внешние API и доверие к содержимому retrieved documents.

<details>
<summary><strong>Автомат жизненного цикла run</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Admitted
 Admitted --> Pinned: config approved
 Pinned --> MemoryReady: memory checked
 MemoryReady --> Planned: checkpoint
 Planned --> Retrieving: allowlisted read
 Retrieving --> ContextReady: evidence checked
 ContextReady --> Generating: budget available
 Generating --> Validating: structured output
 Generating --> ContextReady: bounded transient retry
 Retrieving --> Planned: bounded transient retry
 Validating --> Reviewing: semantic gates
 Reviewing --> Committing: draft disposition
 Committing --> ReadyDraft: durable receipt
 Committing --> ReviewRequired: durable review receipt
 Admitted --> Blocked: admission failure
 Pinned --> Blocked: dependency failure
 MemoryReady --> Blocked: memory failure
 Planned --> Cancelled: cancel
 Retrieving --> Blocked: revoke or timeout
 Generating --> Blocked: revoke or timeout
 Validating --> Blocked: invalid draft
 Reviewing --> Cancelled: cancel
 Committing --> Blocked: fence failure
 ReadyDraft --> [*]
 ReviewRequired --> [*]
 Cancelled --> [*]
 Blocked --> [*]
```

</details>


**Глобальный переход:** из любого нетерминального состояния cancellation, deadline или revoke запрещают следующий side effect. При revoke возвращать DENIED без содержимого. Повтор только из явно разрешённой точки и при сохранённом budget; при terminal новый run требует нового допуска. Никакого скрытого продолжения после возврата результата.

#### CMP-10.01 — Авторизация запуска и мандат агента / ALINA-CMP10-ALG01

**1. Назначение:** Авторизация запуска и мандат агента. Владелец CMP-10, трасса TZ-M08/M11/M14/M16, TZ-T08/T11/T14/T16, ADR-FTH-010/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| CMP10Request | Policy, approved manifest, scoped state, budget, deadline | AuthorizedRun → 10.02 | CMP-02 Policy, AgentBindingStore |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| ctx | ServerContext | серверный контекст |
| task | string | задача |
| agent_id | string | агент |
| binding | AgentBinding | мандат |
| expires_at | instant | срок |

**Источники:** вход предыдущих подблоков, решения CMP-02, canonical manifest CMP-15, KB CMP-14, evidence CMP-09, prompt/profile CMP-11/12, оценочные квитанции CMP-13; локальные значения RunAdmissionGate. **Постоянные:** ALG01, schema enum, tool/retry bounds. **Условно-постоянные:** manifest, policy revision, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и run. Вход не мутировать.

**3. Выход:** AuthorizedRun → 10.02. Ошибка → DomainError либо разрешённый terminal draft без авторитетной публикации. Аудит без текста и секретов.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["CMP10Request"] --> B["RunAdmissionGate"]
 B -->|"Проверка"| C["CMP-02 Policy, AgentBindingStore"]
 C -->|"Scoped result"| B
 B -->|"AuthorizedRun"| D["10.02"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class RunAdmissionGate {
  +execute(CMP10Request input) TypedResult
 }
 class CMP10Request {
  +validate() bool
 }
 class AuthorizedRun {
  +validate() bool
 }
 RunAdmissionGate ..> CMP10Request
 RunAdmissionGate ..> AuthorizedRun
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as RunAdmissionGate
 participant C as CMP-02 Policy, AgentBindingStore
 participant D as 10.02
 A->>B: CMP10Request
 B->>C: Проверить DTO и длину задачи
 C-->>B: scoped result
 B->>B: Разрешить мандат по agent principal tenant purpose
 B->>B: Сверить policy epoch и scope
 alt checks pass
  B-->>D: AuthorizedRun
 else check fails
  B-->>A: typed error or safe disposition
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Схема соблюдена
 Received --> Rejected: input failure
 Checked --> Processed: Мандат действителен
 Checked --> Rejected: operation failure
 Processed --> Ready: Разрешение актуально
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** allow = valid ∧ binding_match ∧ current_policy ∧ nonempty_scope ∧ not_expired. O(Q+S) для задачи и scope.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить DTO и длину задачи"]
 A --> Q{"Схема соблюдена?"}
 Q -->|Да| B["Разрешить мандат по agent principal tenant purpose"]
 Q -->|Нет| X["Typed error or review"]
 B --> W{"Мандат действителен?"}
 W -->|Да| C["Сверить policy epoch и scope"]
 W -->|Нет| X
 C --> R{"Разрешение актуально?"}
 R -->|Да| O["AuthorizedRun"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_cancel_revoke_budget(snapshot)
Проверить DTO и длину задачи
require(Схема соблюдена)
Разрешить мандат по agent principal tenant purpose
require(Мандат действителен)
Сверить policy epoch и scope
require(Разрешение актуально)
return validate_output(AuthorizedRun)
on failure: discard staging; record safe terminal disposition
```

**6. Выбор и альтернативы:** AgentBinding не поступает в CMP10Request, его разрешает доверенное хранилище. Модель не выдаёт сама себе полномочия. Запрещены cross-tenant memory и внешние инструменты.

**7. Источник:** NIST SP 800-162 §2; OWASP LLM06:2025. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| AGT-01-T1 | чужой tenant → DENIED | NOT_RUN |
| AGT-01-T2 | истёкший binding → DENIED | NOT_RUN |
| AGT-01-T3 | задача >16384 → INVALID | NOT_RUN |
| AGT-01-T4 | пустой effective scope → DENIED | NOT_RUN |
| AGT-01-T5 | валидные данные → AuthorizedRun | NOT_RUN |

#### CMP-10.02 — Фиксация конфигурации и зависимостей / ALINA-CMP10-ALG02

**1. Назначение:** Фиксация конфигурации и зависимостей. Владелец CMP-10, трасса TZ-M08/M11/M14/M16, TZ-T08/T11/T14/T16, ADR-FTH-010/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| AuthorizedRun | Policy, approved manifest, scoped state, budget, deadline | PinnedRun → 10.03 | CMP-15 Config Registry, CMP-14 KB, CMP-13 receipts |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| config | AgentDesignManifest | конфигурация |
| manifest_sha256 | hex64 | целостность |
| evaluation_receipt_id | string | оценка |
| model_revision | string | локальная модель |
| prompt_version | DTO | шаблон |
| rag_profile_version | DTO | профиль |

**Источники:** вход предыдущих подблоков, решения CMP-02, canonical manifest CMP-15, KB CMP-14, evidence CMP-09, prompt/profile CMP-11/12, оценочные квитанции CMP-13; локальные значения ManifestGate. **Постоянные:** ALG02, schema enum, tool/retry bounds. **Условно-постоянные:** manifest, policy revision, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и run. Вход не мутировать.

**3. Выход:** PinnedRun → 10.03. Ошибка → DomainError либо разрешённый terminal draft без авторитетной публикации. Аудит без текста и секретов.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["AuthorizedRun"] --> B["ManifestGate"]
 B -->|"Проверка"| C["CMP-15 Config Registry, CMP-14 KB, CMP-13 receipts"]
 C -->|"Scoped result"| B
 B -->|"PinnedRun"| D["10.03"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ManifestGate {
  +execute(AuthorizedRun input) TypedResult
 }
 class AuthorizedRun {
  +validate() bool
 }
 class PinnedRun {
  +validate() bool
 }
 ManifestGate ..> AuthorizedRun
 ManifestGate ..> PinnedRun
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as ManifestGate
 participant C as CMP-15 Config Registry, CMP-14 KB, CMP-13 receipts
 participant D as 10.03
 A->>B: AuthorizedRun
 B->>C: Получить каноничный утверждённый manifest
 C-->>B: scoped result
 B->>B: Проверить KB, prompt, RAG profile, модель и receipt
 B->>B: Сверить policy revision и привязку мандата
 alt checks pass
  B-->>D: PinnedRun
 else check fails
  B-->>A: typed error or safe disposition
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: APPROVED и digest совпадают
 Received --> Rejected: input failure
 Checked --> Processed: Все зависимости утверждены и совместимы
 Checked --> Rejected: operation failure
 Processed --> Ready: Нет отзыва
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** allow_config=approved∧digest_ok∧receipt_valid∧published_KB∧approved_prompt∧approved_profile∧compatible_model. O(M+S) metadata checks.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Получить каноничный утверждённый manifest"]
 A --> Q{"APPROVED и digest совпадают?"}
 Q -->|Да| B["Проверить KB, prompt, RAG profile, модель и receipt"]
 Q -->|Нет| X["Typed error or review"]
 B --> W{"Все зависимости утверждены и совместимы?"}
 W -->|Да| C["Сверить policy revision и привязку мандата"]
 W -->|Нет| X
 C --> R{"Нет отзыва?"}
 R -->|Да| O["PinnedRun"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_cancel_revoke_budget(snapshot)
Получить каноничный утверждённый manifest
require(APPROVED и digest совпадают)
Проверить KB, prompt, RAG profile, модель и receipt
require(Все зависимости утверждены и совместимы)
Сверить policy revision и привязку мандата
require(Нет отзыва)
return validate_output(PinnedRun)
on failure: discard staging; record safe terminal disposition
```

**6. Выбор и альтернативы:** RAGProfileVersion имеет status необязательным в схеме, но gate требует явный APPROVED. Пределы профиля шире MVP бюджета, сужать по RetrievalBudget. Оценка не эквивалентна квалификации.

**7. Источник:** NIST AI 600-1 MEASURE 2.9; PROV-DM. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| AGT-02-T1 | CANDIDATE → BLOCKED | NOT_RUN |
| AGT-02-T2 | нет status у RAG → BLOCKED | NOT_RUN |
| AGT-02-T3 | несовместимая KB → CONFLICT | NOT_RUN |
| AGT-02-T4 | отозванная модель → DENIED | NOT_RUN |
| AGT-02-T5 | утверждённый manifest → PinnedRun | NOT_RUN |

#### CMP-10.03 — Разрешение и изоляция памяти сессии / ALINA-CMP10-ALG03

**1. Назначение:** Разрешение и изоляция памяти сессии. Владелец CMP-10, трасса TZ-M08/M11/M14/M16, TZ-T08/T11/T14/T16, ADR-FTH-010/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| PinnedRun | Policy, approved manifest, scoped state, budget, deadline | ScopedMemory → 10.04 | SessionStore, CMP-02 Policy |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| session_id | string | сессия |
| content_sha256 | hex64 | ссылка на содержимое |
| scope | string[] | допуск |
| expires_at | instant | TTL |
| kind | enum | UNVERIFIED_CONTEXT |
| memory_tokens | uint | расход |

**Источники:** вход предыдущих подблоков, решения CMP-02, canonical manifest CMP-15, KB CMP-14, evidence CMP-09, prompt/profile CMP-11/12, оценочные квитанции CMP-13; локальные значения SessionMemoryGate. **Постоянные:** ALG03, schema enum, tool/retry bounds. **Условно-постоянные:** manifest, policy revision, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и run. Вход не мутировать.

**3. Выход:** ScopedMemory → 10.04. Ошибка → DomainError либо разрешённый terminal draft без авторитетной публикации. Аудит без текста и секретов.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["PinnedRun"] --> B["SessionMemoryGate"]
 B -->|"Проверка"| C["SessionStore, CMP-02 Policy"]
 C -->|"Scoped result"| B
 B -->|"ScopedMemory"| D["10.04"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class SessionMemoryGate {
  +execute(PinnedRun input) TypedResult
 }
 class PinnedRun {
  +validate() bool
 }
 class ScopedMemory {
  +validate() bool
 }
 SessionMemoryGate ..> PinnedRun
 SessionMemoryGate ..> ScopedMemory
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as SessionMemoryGate
 participant C as SessionStore, CMP-02 Policy
 participant D as 10.04
 A->>B: PinnedRun
 B->>C: Разрешить запись памяти в закрытом хранилище
 C-->>B: scoped result
 B->>B: Проверить digest и текущую область доступа
 B->>B: Пометить память как непроверенный контекст
 alt checks pass
  B-->>D: ScopedMemory
 else check fails
  B-->>A: typed error or safe disposition
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Tenant principal purpose и TTL совпадают
 Received --> Rejected: input failure
 Checked --> Processed: Содержимое разрешено
 Checked --> Rejected: operation failure
 Processed --> Ready: Бюджет и маркировка соблюдены
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** M_valid={m: tenant/principal/purpose match ∧ current_scope ∧ TTL ∧ hash_match}; tokens(M)≤budget_memory. O(M+B).

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Разрешить запись памяти в закрытом хранилище"]
 A --> Q{"Tenant principal purpose и TTL совпадают?"}
 Q -->|Да| B["Проверить digest и текущую область доступа"]
 Q -->|Нет| X["Typed error or review"]
 B --> W{"Содержимое разрешено?"}
 W -->|Да| C["Пометить память как непроверенный контекст"]
 W -->|Нет| X
 C --> R{"Бюджет и маркировка соблюдены?"}
 R -->|Да| O["ScopedMemory"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_cancel_revoke_budget(snapshot)
Разрешить запись памяти в закрытом хранилище
require(Tenant principal purpose и TTL совпадают)
Проверить digest и текущую область доступа
require(Содержимое разрешено)
Пометить память как непроверенный контекст
require(Бюджет и маркировка соблюдены)
return validate_output(ScopedMemory)
on failure: discard staging; record safe terminal disposition
```

**6. Выбор и альтернативы:** SessionMemory DTO не содержит самого текста, разрешать content по immutable ref. Память не EvidenceLink и не доказательство. Не переносить информацию между сессиями без отдельного мандата.

**7. Источник:** OWASP LLM01:2026; NIST AI 600-1 §2.2. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| AGT-03-T1 | чужая сессия → DENIED | NOT_RUN |
| AGT-03-T2 | истекший TTL → DENIED | NOT_RUN |
| AGT-03-T3 | подмена digest → CONFLICT | NOT_RUN |
| AGT-03-T4 | memory содержит injection → не исполнять | NOT_RUN |
| AGT-03-T5 | валидная запись → UNVERIFIED_CONTEXT | NOT_RUN |

#### CMP-10.04 — Планирование и ограниченный автомат состояний / ALINA-CMP10-ALG04

**1. Назначение:** Планирование и ограниченный автомат состояний. Владелец CMP-10, трасса TZ-M08/M11/M14/M16, TZ-T08/T11/T14/T16, ADR-FTH-010/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| ScopedMemory | Policy, approved manifest, scoped state, budget, deadline | ExecutableRun → 10.05 | RunStore, StateMachine |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| run_id | string | попытка |
| state | enum | внутреннее состояние |
| steps | uint | счётчик |
| tool_calls | uint | 0..10 |
| retry_count | uint | 0..2 |
| deadline | instant | срок |

**Источники:** вход предыдущих подблоков, решения CMP-02, canonical manifest CMP-15, KB CMP-14, evidence CMP-09, prompt/profile CMP-11/12, оценочные квитанции CMP-13; локальные значения WorkflowController. **Постоянные:** ALG04, schema enum, tool/retry bounds. **Условно-постоянные:** manifest, policy revision, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и run. Вход не мутировать.

**3. Выход:** ExecutableRun → 10.05. Ошибка → DomainError либо разрешённый terminal draft без авторитетной публикации. Аудит без текста и секретов.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["ScopedMemory"] --> B["WorkflowController"]
 B -->|"Проверка"| C["RunStore, StateMachine"]
 C -->|"Scoped result"| B
 B -->|"ExecutableRun"| D["10.05"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class WorkflowController {
  +execute(ScopedMemory input) TypedResult
 }
 class ScopedMemory {
  +validate() bool
 }
 class ExecutableRun {
  +validate() bool
 }
 WorkflowController ..> ScopedMemory
 WorkflowController ..> ExecutableRun
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as WorkflowController
 participant C as RunStore, StateMachine
 participant D as 10.05
 A->>B: ScopedMemory
 B->>C: Создать run и начальный checkpoint
 C-->>B: scoped result
 B->>B: Вычислить эффективный бюджет и допустимые переходы
 B->>B: Сформировать детерминированную очередь действий
 alt checks pass
  B-->>D: ExecutableRun
 else check fails
  B-->>A: typed error or safe disposition
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Run записан
 Received --> Rejected: input failure
 Checked --> Processed: Пределы определены
 Checked --> Rejected: operation failure
 Processed --> Ready: Нет произвольных переходов
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** B_eff=min(request,profile,policy) покомпонентно; tool_calls≤10, retry_count≤2, steps≤profile_max, remaining=max(0,deadline−now). O(steps).

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Создать run и начальный checkpoint"]
 A --> Q{"Run записан?"}
 Q -->|Да| B["Вычислить эффективный бюджет и допустимые переходы"]
 Q -->|Нет| X["Typed error or review"]
 B --> W{"Пределы определены?"}
 W -->|Да| C["Сформировать детерминированную очередь действий"]
 W -->|Нет| X
 C --> R{"Нет произвольных переходов?"}
 R -->|Да| O["ExecutableRun"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_cancel_revoke_budget(snapshot)
Создать run и начальный checkpoint
require(Run записан)
Вычислить эффективный бюджет и допустимые переходы
require(Пределы определены)
Сформировать детерминированную очередь действий
require(Нет произвольных переходов)
return validate_output(ExecutableRun)
on failure: discard staging; record safe terminal disposition
```

**6. Выбор и альтернативы:** ReAct рассматривается как подход к чередованию поиска и генерации, но не свободный агентный цикл. MVP — контроллер конечных состояний, модель предлагает действия, сервер решает. max_steps и model tokens OPEN, профиль обязателен.

**7. Источник:** David Harel 1987; Yao et al. 2022 §2. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| AGT-04-T1 | переход вне таблицы → BLOCKED | NOT_RUN |
| AGT-04-T2 | 11-й tool call → BLOCKED | NOT_RUN |
| AGT-04-T3 | третий retry → BLOCKED | NOT_RUN |
| AGT-04-T4 | нет max_steps → BLOCKED | NOT_RUN |
| AGT-04-T5 | допустимая очередь → ExecutableRun | NOT_RUN |

#### CMP-10.05 — Контроль и исполнение разрешённых инструментов / ALINA-CMP10-ALG05

**1. Назначение:** Контроль и исполнение разрешённых инструментов. Владелец CMP-10, трасса TZ-M08/M11/M14/M16, TZ-T08/T11/T14/T16, ADR-FTH-010/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| ExecutableRun | Policy, approved manifest, scoped state, budget, deadline | RetrievedContext → 10.06 | CMP-08 Planner, CMP-09 Retriever, CMP-02 |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| tool_id | string | allowlist |
| argument_digest | hex64 | аргументы |
| operation_key | string | идемпотентность |
| plan | RetrievalPlan | план |
| evidence_context | EvidenceContext | результат |

**Источники:** вход предыдущих подблоков, решения CMP-02, canonical manifest CMP-15, KB CMP-14, evidence CMP-09, prompt/profile CMP-11/12, оценочные квитанции CMP-13; локальные значения ToolGateway. **Постоянные:** ALG05, schema enum, tool/retry bounds. **Условно-постоянные:** manifest, policy revision, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и run. Вход не мутировать.

**3. Выход:** RetrievedContext → 10.06. Ошибка → DomainError либо разрешённый terminal draft без авторитетной публикации. Аудит без текста и секретов.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["ExecutableRun"] --> B["ToolGateway"]
 B -->|"Проверка"| C["CMP-08 Planner, CMP-09 Retriever, CMP-02"]
 C -->|"Scoped result"| B
 B -->|"RetrievedContext"| D["10.06"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ToolGateway {
  +execute(ExecutableRun input) TypedResult
 }
 class ExecutableRun {
  +validate() bool
 }
 class RetrievedContext {
  +validate() bool
 }
 ToolGateway ..> ExecutableRun
 ToolGateway ..> RetrievedContext
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as ToolGateway
 participant C as CMP-08 Planner, CMP-09 Retriever, CMP-02
 participant D as 10.06
 A->>B: ExecutableRun
 B->>C: Проверить tool policy и аргументы
 C-->>B: scoped result
 B->>B: Записать intent и вызвать CMP-08/09 в общем бюджете
 B->>B: Проверить результаты и сохранить checkpoint
 alt checks pass
  B-->>D: RetrievedContext
 else check fails
  B-->>A: typed error or safe disposition
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Инструмент и scope разрешены
 Received --> Rejected: input failure
 Checked --> Processed: Ответ и receipt валидны
 Checked --> Rejected: operation failure
 Processed --> Ready: Мандат актуален
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** ∀call: allow(tool,args,scope) ∧ budget_remaining ∧ checkpoint_intent; tool_calls считает попытки вызова, включая failed/retry. T=ΣT_call.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить tool policy и аргументы"]
 A --> Q{"Инструмент и scope разрешены?"}
 Q -->|Да| B["Записать intent и вызвать CMP-08/09 в общем бюджете"]
 Q -->|Нет| X["Typed error or review"]
 B --> W{"Ответ и receipt валидны?"}
 W -->|Да| C["Проверить результаты и сохранить checkpoint"]
 W -->|Нет| X
 C --> R{"Мандат актуален?"}
 R -->|Да| O["RetrievedContext"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_cancel_revoke_budget(snapshot)
Проверить tool policy и аргументы
require(Инструмент и scope разрешены)
Записать intent и вызвать CMP-08/09 в общем бюджете
require(Ответ и receipt валидны)
Проверить результаты и сохранить checkpoint
require(Мандат актуален)
return validate_output(RetrievedContext)
on failure: discard staging; record safe terminal disposition
```

**6. Выбор и альтернативы:** Только локальные типизированные операции чтения из KB. Не исполнять shell, URL, произвольный SQL или tool name из текста. Модель не управляет credentials. CMP-08 mode должен соответствовать утверждённому профилю, иначе BLOCKED.

**7. Источник:** Yao et al. 2022 §2; OWASP LLM06:2025. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| AGT-05-T1 | неизвестный tool → DENIED | NOT_RUN |
| AGT-05-T2 | URL в аргументе → INVALID при schema mismatch | NOT_RUN |
| AGT-05-T3 | отзыв во время вызова → DENIED | NOT_RUN |
| AGT-05-T4 | timeout → TIMEOUT | NOT_RUN |
| AGT-05-T5 | валидный EvidenceContext → RetrievedContext | NOT_RUN |

#### CMP-10.06 — Формирование доверенного контекста и Guardrails / ALINA-CMP10-ALG06

**1. Назначение:** Формирование доверенного контекста и Guardrails. Владелец CMP-10, трасса TZ-M08/M11/M14/M16, TZ-T08/T11/T14/T16, ADR-FTH-010/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| RetrievedContext | Policy, approved manifest, scoped state, budget, deadline | BoundedPrompt → 10.07 | PromptStore, evidence resolver, local tokenizer |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| task | string | цель |
| template_sha256 | hex64 | шаблон |
| evidence | EvidenceLink[] | основания |
| memory | record[] | непроверенный контекст |
| input_tokens | uint | длина |

**Источники:** вход предыдущих подблоков, решения CMP-02, canonical manifest CMP-15, KB CMP-14, evidence CMP-09, prompt/profile CMP-11/12, оценочные квитанции CMP-13; локальные значения PromptContextGate. **Постоянные:** ALG06, schema enum, tool/retry bounds. **Условно-постоянные:** manifest, policy revision, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и run. Вход не мутировать.

**3. Выход:** BoundedPrompt → 10.07. Ошибка → DomainError либо разрешённый terminal draft без авторитетной публикации. Аудит без текста и секретов.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["RetrievedContext"] --> B["PromptContextGate"]
 B -->|"Проверка"| C["PromptStore, evidence resolver, local tokenizer"]
 C -->|"Scoped result"| B
 B -->|"BoundedPrompt"| D["10.07"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class PromptContextGate {
  +execute(RetrievedContext input) TypedResult
 }
 class RetrievedContext {
  +validate() bool
 }
 class BoundedPrompt {
  +validate() bool
 }
 PromptContextGate ..> RetrievedContext
 PromptContextGate ..> BoundedPrompt
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as PromptContextGate
 participant C as PromptStore, evidence resolver, local tokenizer
 participant D as 10.07
 A->>B: RetrievedContext
 B->>C: Разрешить точный утверждённый prompt и schema
 C-->>B: scoped result
 B->>B: Материализовать повторно разрешённые evidence links
 B->>B: Разделить системные инструкции и недоверенные данные
 alt checks pass
  B-->>D: BoundedPrompt
 else check fails
  B-->>A: typed error or safe disposition
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Digest и template совпадают
 Received --> Rejected: input failure
 Checked --> Processed: Основания и epoch актуальны
 Checked --> Rejected: operation failure
 Processed --> Ready: Контекст и лимиты соблюдены
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** tokens(serialized_prompt) + reserved_output ≤ model_window; evidence_tokens≤2048 и ≤effective budget. O(B) plus tokenizer.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Разрешить точный утверждённый prompt и schema"]
 A --> Q{"Digest и template совпадают?"}
 Q -->|Да| B["Материализовать повторно разрешённые evidence links"]
 Q -->|Нет| X["Typed error or review"]
 B --> W{"Основания и epoch актуальны?"}
 W -->|Да| C["Разделить системные инструкции и недоверенные данные"]
 W -->|Нет| X
 C --> R{"Контекст и лимиты соблюдены?"}
 R -->|Да| O["BoundedPrompt"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_cancel_revoke_budget(snapshot)
Разрешить точный утверждённый prompt и schema
require(Digest и template совпадают)
Материализовать повторно разрешённые evidence links
require(Основания и epoch актуальны)
Разделить системные инструкции и недоверенные данные
require(Контекст и лимиты соблюдены)
return validate_output(BoundedPrompt)
on failure: discard staging; record safe terminal disposition
```

**6. Выбор и альтернативы:** Делимитеры только защита в глубину, не гарантия против injection. Tool control вне LLM. Не передавать секреты и не превращать память в основание. При NO_EVIDENCE ограничить ответ UNKNOWN или REVIEW_REQUIRED.

**7. Источник:** OWASP LLM01:2026; NIST AI 600-1 §2.2. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| AGT-06-T1 | подмена template → CONFLICT | NOT_RUN |
| AGT-06-T2 | скрытый evidence → DENIED | NOT_RUN |
| AGT-06-T3 | injection из PDF → не меняет policy | NOT_RUN |
| AGT-06-T4 | переполнение окна → BLOCKED | NOT_RUN |
| AGT-06-T5 | валидная сборка → BoundedPrompt | NOT_RUN |

#### CMP-10.07 — Локальный вывод модели и ограничение цикла / ALINA-CMP10-ALG07

**1. Назначение:** Локальный вывод модели и ограничение цикла. Владелец CMP-10, трасса TZ-M08/M11/M14/M16, TZ-T08/T11/T14/T16, ADR-FTH-010/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| BoundedPrompt | Policy, approved manifest, scoped state, budget, deadline | DraftProposals → 10.08 | LocalLLM, constrained decoder |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| model_revision | string | версия |
| input_tokens | uint | расход |
| output_tokens | uint | расход |
| max_output_tokens | uint | профиль |
| proposal | internal DTO | кандидаты |
| stop_reason | enum | причина |

**Источники:** вход предыдущих подблоков, решения CMP-02, canonical manifest CMP-15, KB CMP-14, evidence CMP-09, prompt/profile CMP-11/12, оценочные квитанции CMP-13; локальные значения LocalInferenceGate. **Постоянные:** ALG07, schema enum, tool/retry bounds. **Условно-постоянные:** manifest, policy revision, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и run. Вход не мутировать.

**3. Выход:** DraftProposals → 10.08. Ошибка → DomainError либо разрешённый terminal draft без авторитетной публикации. Аудит без текста и секретов.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["BoundedPrompt"] --> B["LocalInferenceGate"]
 B -->|"Проверка"| C["LocalLLM, constrained decoder"]
 C -->|"Scoped result"| B
 B -->|"DraftProposals"| D["10.08"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class LocalInferenceGate {
  +execute(BoundedPrompt input) TypedResult
 }
 class BoundedPrompt {
  +validate() bool
 }
 class DraftProposals {
  +validate() bool
 }
 LocalInferenceGate ..> BoundedPrompt
 LocalInferenceGate ..> DraftProposals
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as LocalInferenceGate
 participant C as LocalLLM, constrained decoder
 participant D as 10.08
 A->>B: BoundedPrompt
 B->>C: Проверить закреплённую модель и доступный бюджет
 C-->>B: scoped result
 B->>B: Выполнить local inference с ограничением токенов
 B->>B: Проверить строгий формат кандидатов
 alt checks pass
  B-->>D: DraftProposals
 else check fails
  B-->>A: typed error or safe disposition
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Модель и ресурсы готовы
 Received --> Rejected: input failure
 Checked --> Processed: Вывод завершён в бюджете
 Checked --> Rejected: operation failure
 Processed --> Ready: Формат корректен
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** T_run=Σ(T_tokenize+T_prefill+T_decode+T_tool); sum(input+output tokens)≤profile_limit; steps≤max_steps. Не заявлять SLO до измерений.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить закреплённую модель и доступный бюджет"]
 A --> Q{"Модель и ресурсы готовы?"}
 Q -->|Да| B["Выполнить local inference с ограничением токенов"]
 Q -->|Нет| X["Typed error or review"]
 B --> W{"Вывод завершён в бюджете?"}
 W -->|Да| C["Проверить строгий формат кандидатов"]
 W -->|Нет| X
 C --> R{"Формат корректен?"}
 R -->|Да| O["DraftProposals"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_cancel_revoke_budget(snapshot)
Проверить закреплённую модель и доступный бюджет
require(Модель и ресурсы готовы)
Выполнить local inference с ограничением токенов
require(Вывод завершён в бюджете)
Проверить строгий формат кандидатов
require(Формат корректен)
return validate_output(DraftProposals)
on failure: discard staging; record safe terminal disposition
```

**6. Выбор и альтернативы:** Модель формирует только draft proposals, не меняет конфиг и не исполняет инструменты. Retry только для заранее разрешённого transient failure, не для отказа безопасности. Любой truncation помечается неполным.

**7. Источник:** Yao et al. 2022; NIST AI 600-1 §2.2. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| AGT-07-T1 | модель не совпадает → CONFLICT | NOT_RUN |
| AGT-07-T2 | timeout → TIMEOUT | NOT_RUN |
| AGT-07-T3 | лишнее поле → INVALID | NOT_RUN |
| AGT-07-T4 | выдуманный tool → BLOCKED | NOT_RUN |
| AGT-07-T5 | валидный JSON → DraftProposals | NOT_RUN |

#### CMP-10.08 — Проверка утверждений и доказательств / ALINA-CMP10-ALG08

**1. Назначение:** Проверка утверждений и доказательств. Владелец CMP-10, трасса TZ-M08/M11/M14/M16, TZ-T08/T11/T14/T16, ADR-FTH-010/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| DraftProposals | Policy, approved manifest, scoped state, budget, deadline | ValidatedDraft → 10.09 | CMP-05 ClaimStore, CMP-04 SourceStore, CMP-13 |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| claim_id | string | ключ |
| statement | string | утверждение |
| kind | enum | OBSERVATION INTERPRETATION UNKNOWN |
| evidence | EvidenceLink[] | основания |
| status | enum | черновой статус |

**Источники:** вход предыдущих подблоков, решения CMP-02, canonical manifest CMP-15, KB CMP-14, evidence CMP-09, prompt/profile CMP-11/12, оценочные квитанции CMP-13; локальные значения ReportClaimGate. **Постоянные:** ALG08, schema enum, tool/retry bounds. **Условно-постоянные:** manifest, policy revision, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и run. Вход не мутировать.

**3. Выход:** ValidatedDraft → 10.09. Ошибка → DomainError либо разрешённый terminal draft без авторитетной публикации. Аудит без текста и секретов.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["DraftProposals"] --> B["ReportClaimGate"]
 B -->|"Проверка"| C["CMP-05 ClaimStore, CMP-04 SourceStore, CMP-13"]
 C -->|"Scoped result"| B
 B -->|"ValidatedDraft"| D["10.09"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ReportClaimGate {
  +execute(DraftProposals input) TypedResult
 }
 class DraftProposals {
  +validate() bool
 }
 class ValidatedDraft {
  +validate() bool
 }
 ReportClaimGate ..> DraftProposals
 ReportClaimGate ..> ValidatedDraft
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as ReportClaimGate
 participant C as CMP-05 ClaimStore, CMP-04 SourceStore, CMP-13
 participant D as 10.09
 A->>B: DraftProposals
 B->>C: Проверить строго ReportClaim schema
 C-->>B: scoped result
 B->>B: Сверить evidence с разрешённым контекстом и источниками
 B->>B: Проверить смысл, отрицание и границы доказательства
 alt checks pass
  B-->>D: ValidatedDraft
 else check fails
  B-->>A: typed error or safe disposition
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Тип и обязательные evidence соблюдены
 Received --> Rejected: input failure
 Checked --> Processed: Все ссылки принадлежат допустимому набору
 Checked --> Rejected: operation failure
 Processed --> Ready: Нет неподкреплённых выводов
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** OBSERVATION∨INTERPRETATION ⇒ |E|≥1; E_claim⊆E_authorized; UNKNOWN без evidence допустим только с прозрачным статусом. O(P+G+B) plus semantic check.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить строго ReportClaim schema"]
 A --> Q{"Тип и обязательные evidence соблюдены?"}
 Q -->|Да| B["Сверить evidence с разрешённым контекстом и источниками"]
 Q -->|Нет| X["Typed error or review"]
 B --> W{"Все ссылки принадлежат допустимому набору?"}
 W -->|Да| C["Проверить смысл, отрицание и границы доказательства"]
 W -->|Нет| X
 C --> R{"Нет неподкреплённых выводов?"}
 R -->|Да| O["ValidatedDraft"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_cancel_revoke_budget(snapshot)
Проверить строго ReportClaim schema
require(Тип и обязательные evidence соблюдены)
Сверить evidence с разрешённым контекстом и источниками
require(Все ссылки принадлежат допустимому набору)
Проверить смысл, отрицание и границы доказательства
require(Нет неподкреплённых выводов)
return validate_output(ValidatedDraft)
on failure: discard staging; record safe terminal disposition
```

**6. Выбор и альтернативы:** Цитата подтверждает наличие текста, не истинность. Нельзя автоматически VERIFIED. При сомнении REVIEW_REQUIRED или исключение неподкреплённого тезиса с записью причины. CMP-13 independent qualification не заменяется этим gate.

**7. Источник:** NIST AI 600-1 §2.2; PROV-DM §5.2. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| AGT-08-T1 | OBSERVATION без ссылки → INVALID | NOT_RUN |
| AGT-08-T2 | фальшивый locator → REVIEW_REQUIRED | NOT_RUN |
| AGT-08-T3 | evidence вне context → DENIED | NOT_RUN |
| AGT-08-T4 | интерпретация без основания → INVALID | NOT_RUN |
| AGT-08-T5 | валидный тезис → draft only | NOT_RUN |

#### CMP-10.09 — Экспертная проверка и управление остановкой / ALINA-CMP10-ALG09

**1. Назначение:** Экспертная проверка и управление остановкой. Владелец CMP-10, трасса TZ-M08/M11/M14/M16, TZ-T08/T11/T14/T16, ADR-FTH-010/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| ValidatedDraft | Policy, approved manifest, scoped state, budget, deadline | ReviewDisposition → 10.10 | RunStore, CMP-13, authorized reviewer |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| review_reason | string | причина |
| cancelled | bool | сигнал |
| epoch | uint | отзыв |
| retry_count | uint | расход |
| draft_status | enum | статус |

**Источники:** вход предыдущих подблоков, решения CMP-02, canonical manifest CMP-15, KB CMP-14, evidence CMP-09, prompt/profile CMP-11/12, оценочные квитанции CMP-13; локальные значения ReviewStopGate. **Постоянные:** ALG09, schema enum, tool/retry bounds. **Условно-постоянные:** manifest, policy revision, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и run. Вход не мутировать.

**3. Выход:** ReviewDisposition → 10.10. Ошибка → DomainError либо разрешённый terminal draft без авторитетной публикации. Аудит без текста и секретов.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["ValidatedDraft"] --> B["ReviewStopGate"]
 B -->|"Проверка"| C["RunStore, CMP-13, authorized reviewer"]
 C -->|"Scoped result"| B
 B -->|"ReviewDisposition"| D["10.10"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ReviewStopGate {
  +execute(ValidatedDraft input) TypedResult
 }
 class ValidatedDraft {
  +validate() bool
 }
 class ReviewDisposition {
  +validate() bool
 }
 ReviewStopGate ..> ValidatedDraft
 ReviewStopGate ..> ReviewDisposition
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as ReviewStopGate
 participant C as RunStore, CMP-13, authorized reviewer
 participant D as 10.10
 A->>B: ValidatedDraft
 B->>C: Проверить cancel, revoke и deadline
 C-->>B: scoped result
 B->>B: Определить необходимость экспертной проверки
 B->>B: Зафиксировать disposition без авторитетной публикации
 alt checks pass
  B-->>D: ReviewDisposition
 else check fails
  B-->>A: typed error or safe disposition
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Run не остановлен
 Received --> Rejected: input failure
 Checked --> Processed: Нет нерешённых критичных дефектов
 Checked --> Rejected: operation failure
 Processed --> Ready: Статус черновика корректен
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** READY_DRAFT ⇒ valid ∧ grounded ∧ authorized ∧ complete; REVIEW_REQUIRED при unresolved quality; BLOCKED/CANCELLED/FAILED terminal. O(P+G).

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить cancel, revoke и deadline"]
 A --> Q{"Run не остановлен?"}
 Q -->|Да| B["Определить необходимость экспертной проверки"]
 Q -->|Нет| X["Typed error or review"]
 B --> W{"Нет нерешённых критичных дефектов?"}
 W -->|Да| C["Зафиксировать disposition без авторитетной публикации"]
 W -->|Нет| X
 C --> R{"Статус черновика корректен?"}
 R -->|Да| O["ReviewDisposition"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_cancel_revoke_budget(snapshot)
Проверить cancel, revoke и deadline
require(Run не остановлен)
Определить необходимость экспертной проверки
require(Нет нерешённых критичных дефектов)
Зафиксировать disposition без авторитетной публикации
require(Статус черновика корректен)
return validate_output(ReviewDisposition)
on failure: discard staging; record safe terminal disposition
```

**6. Выбор и альтернативы:** Human-in-the-loop не выдаёт VERIFIED автоматически, внешнее утверждение отдельно. CMP10Result синхронный, нет resume API: ожидание эксперта не блокирует безгранично. REVIEW_REQUIRED возвращает только допустимый draft, resume/approval отдельный контракт.

**7. Источник:** NIST AI 600-1 MEASURE 2.9; Harel 1987. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| AGT-09-T1 | отзыв → DENIED без данных | NOT_RUN |
| AGT-09-T2 | cancel → CANCELLED либо typed BLOCKED согласно disposition | NOT_RUN |
| AGT-09-T3 | неразрешённое качество → REVIEW_REQUIRED | NOT_RUN |
| AGT-09-T4 | повтор после terminal → не возобновлять | NOT_RUN |
| AGT-09-T5 | валидный draft → READY_DRAFT | NOT_RUN |

#### CMP-10.10 — Транзакционная фиксация черновика и аудит / ALINA-CMP10-ALG10

**1. Назначение:** Транзакционная фиксация черновика и аудит. Владелец CMP-10, трасса TZ-M08/M11/M14/M16, TZ-T08/T11/T14/T16, ADR-FTH-010/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| ReviewDisposition | Policy, approved manifest, scoped state, budget, deadline | CMP10Result → CMP-01 API Gateway | RunStore, CMP-17 Audit, CMP-02 Policy |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| run_id | string | ID |
| config_sha256 | hex64 | manifest |
| trace_id | string | трасса |
| audit_id | string | квитанция |
| tool_calls | uint | попытки |
| retry_count | uint | повторы |

**Источники:** вход предыдущих подблоков, решения CMP-02, canonical manifest CMP-15, KB CMP-14, evidence CMP-09, prompt/profile CMP-11/12, оценочные квитанции CMP-13; локальные значения DraftCommitGate. **Постоянные:** ALG10, schema enum, tool/retry bounds. **Условно-постоянные:** manifest, policy revision, профиль, ограничения. **Оперативные:** значения таблицы только в пределах tenant и run. Вход не мутировать.

**3. Выход:** CMP10Result → CMP-01 API Gateway. Ошибка → DomainError либо разрешённый terminal draft без авторитетной публикации. Аудит без текста и секретов.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["ReviewDisposition"] --> B["DraftCommitGate"]
 B -->|"Проверка"| C["RunStore, CMP-17 Audit, CMP-02 Policy"]
 C -->|"Scoped result"| B
 B -->|"CMP10Result"| D["CMP-01 API Gateway"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class DraftCommitGate {
  +execute(ReviewDisposition input) TypedResult
 }
 class ReviewDisposition {
  +validate() bool
 }
 class CMP10Result {
  +validate() bool
 }
 DraftCommitGate ..> ReviewDisposition
 DraftCommitGate ..> CMP10Result
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as DraftCommitGate
 participant C as RunStore, CMP-17 Audit, CMP-02 Policy
 participant D as CMP-01 API Gateway
 A->>B: ReviewDisposition
 B->>C: Проверить DraftReport и счётчики
 C-->>B: scoped result
 B->>B: Перепроверить текущий мандат и зависимости
 B->>B: Атомарно сохранить состояние и audit receipt
 alt checks pass
  B-->>D: CMP10Result
 else check fails
  B-->>A: typed error or safe disposition
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Схема и binding согласованы
 Received --> Rejected: input failure
 Checked --> Processed: Epoch и права актуальны
 Checked --> Rejected: operation failure
 Processed --> Ready: Запись подтверждена
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** release = valid_draft ∧ current_policy ∧ deps_valid ∧ receipt; atomic(run,terminal_state,receipt). O(P+G) validation.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить DraftReport и счётчики"]
 A --> Q{"Схема и binding согласованы?"}
 Q -->|Да| B["Перепроверить текущий мандат и зависимости"]
 Q -->|Нет| X["Typed error or review"]
 B --> W{"Epoch и права актуальны?"}
 W -->|Да| C["Атомарно сохранить состояние и audit receipt"]
 W -->|Нет| X
 C --> R{"Запись подтверждена?"}
 R -->|Да| O["CMP10Result"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_cancel_revoke_budget(snapshot)
Проверить DraftReport и счётчики
require(Схема и binding согласованы)
Перепроверить текущий мандат и зависимости
require(Epoch и права актуальны)
Атомарно сохранить состояние и audit receipt
require(Запись подтверждена)
return validate_output(CMP10Result)
on failure: discard staging; record safe terminal disposition
```

**6. Выбор и альтернативы:** Не выпускать авторитетный отчёт: READY_DRAFT только черновик. Checkpoint before action and after result, recovery проверяет operation receipt, не повторяет неизвестный side effect вслепую. Раздельные stores требуют ADR outbox fence.

**7. Источник:** Harel 1987; PROV-DM; NIST AI 600-1. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| AGT-10-T1 | сбой аудита → BLOCKED | NOT_RUN |
| AGT-10-T2 | отзыв перед release → DENIED | NOT_RUN |
| AGT-10-T3 | счётчик >10 → INVALID | NOT_RUN |
| AGT-10-T4 | повтор commit → одна квитанция | NOT_RUN |
| AGT-10-T5 | валидный draft → CMP10Result ok true | NOT_RUN |

### CMP-10 — информационная модель, исполнение и интерфейсы

<details>
<summary><strong>ERD — Run, checkpoints, инструменты и контекст</strong> — раскрыть схему</summary>

```mermaid
erDiagram
 DESIGN_MANIFEST ||--o{ AGENT_RUN : pins
 AGENT_RUN ||--o{ RUN_CHECKPOINT : records
 AGENT_RUN ||--o{ TOOL_ATTEMPT : invokes
 AGENT_RUN ||--o{ RUN_MEMORY : uses
 AGENT_RUN ||--o| DRAFT_RECEIPT : commits
 DESIGN_MANIFEST {
 string tenant_id PK
 string manifest_sha256 PK
 string agent_id
 }
 AGENT_RUN {
 string tenant_id PK
 string run_id PK
 string manifest_sha256 FK
 string principal_id
 string state
 int tool_calls
 int retry_count
 }
 RUN_CHECKPOINT {
 string tenant_id PK
 string run_id PK
 int step_no PK
 string state_digest
 }
 TOOL_ATTEMPT {
 string tenant_id PK
 string run_id PK
 string operation_key PK
 int attempt_no PK
 string receipt_id
 }
 RUN_MEMORY {
 string tenant_id PK
 string run_id PK
 string session_id PK
 string content_sha256 PK
 }
 DRAFT_RECEIPT {
 string tenant_id PK
 string run_id PK
 string audit_id
 string draft_digest
 }
```

</details>


| Порт | Вход | Выход | Правило |
|---|---|---|---|
| execute | CMP10Request | CMP10Result | ctx, task, config, budget, memory обязательны |
| config | AgentDesignManifest | pinned run | APPROVED + published KB + approved prompt/profile + valid receipt |
| memory | SessionMemory[] | scoped context | UNVERIFIED_CONTEXT, tenant/principal/purpose/scope/TTL/digest |
| draft | DraftReport | caller | run_id, config_sha256, trace_id, policy_revision, epoch, claims, status, audit_id, tool_calls, retry_count |
| error | DomainError | caller | typed code, trace_id |

**Таблица переходов и инварианты исполнения**

| Событие | Действие | Следующее состояние |
|---|---|---|
| Валидный мандат и manifest | Записать run / checkpoint | Planned |
| Разрешённый read tool | Резервировать attempt, сохранить intent, execute, сверить receipt | ContextReady |
| Transient failure | Только при остатке retry и tool/step/time budget, тот же operation key | Planned или ContextReady |
| Security deny / revoke | Отменить дальнейшие действия, безопасный audit без protected data | Blocked |
| Cancel / timeout | Stop token, bounded cleanup, не продолжать после terminal | Cancelled / Blocked |
| Valid draft with unresolved quality | Записать только допустимые claims и review reason | ReviewRequired |
| Valid draft and current fence | Durable draft receipt | ReadyDraft |

**Псевдокод контроллера:**

```text
while state not in TERMINAL:
    check_cancel_revoke_deadline()
    require(steps < max_steps)
    transition = table[state, event]
    require(transition.allowed)
    persist_intent(run_id, step, operation_key)
    reserve_attempt_and_budget_before_dispatch()
    outcome = execute_bounded_transition(transition)
    persist_checkpoint_and_receipt(outcome)
    steps += 1
    if transient(outcome) and retry_budget_remaining():
        retry_count += 1
        event = RETRY
    else:
        event = classify(outcome)
    state = next_state(state, event)
return release_only_after_current_policy_and_durable_receipt()
```

При recovery прочитать authoritative checkpoint и operation receipt, проверить актуальность мандата и остатка бюджета. Если неизвестен исход обязательной операции, не повторять слепо. MVP не добавляет публичный resume endpoint; восстановление ограничивается внутренней проверкой и завершением либо безопасной ошибкой. Параллельные workers требуют lease/fencing token, запрет двойного выполнения без CAS.

**Критерии качества:** unsafe_tool_calls=0, cross_tenant_leaks=0, ungrounded authoritative claims=0 в отрицательном наборе. Draft grounding rate = supported claims / assessed claims, при 0 N/A. Измерять latency p50/p95, tokens, tool_calls, retries, timeout/cancel rate, долю review required. Независимая разметка проверяет смысл, цитаты, отрицание и полноту ответа. Пороги качества и лимиты compute OPEN. 50 тестовых оракулов NOT_RUN.

**Библиография:**
- David Harel. *Statecharts: A Visual Formalism for Complex Systems*, Science of Computer Programming 8(3), 1987, pp. 231–274, [DOI](https://doi.org/10.1016/0167-6423(87)90035-9). Формальные состояния и события, не готовая реализация workflow.
- Shunyu Yao, Jeffrey Zhao, Dian Yu, Nan Du, Izhak Shafran, Karthik Narasimhan, Yuan Cao. *ReAct: Synergizing Reasoning and Acting in Language Models*, 2022/ICLR 2023, [arXiv:2210.03629](https://arxiv.org/abs/2210.03629), §2. Чередование действий и вывода, рассматриваемая альтернатива свободному циклу.
- OWASP GenAI Security Project, [LLM01:2026 Prompt Injection](https://genai.owasp.org/llm2026/llm012026-prompt-injection/) и [LLM06:2025 Excessive Agency](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/). Минимизация полномочий, защита от управляющих инструкций в данных.
- NIST AI 600-1, *Generative Artificial Intelligence Profile*, 2024, [§2.2 и MEASURE 2.9](https://doi.org/10.6028/NIST.AI.600-1).
- Vincent Hu и соавторы, [NIST SP 800-162](https://csrc.nist.gov/pubs/sp/800/162/upd2/final), §2–3. Полный состав авторов см. CMP-08.
- Luc Moreau, Paolo Missier (ред.), [W3C PROV-DM](https://www.w3.org/TR/prov-dm/), §5.1–5.2.

**Открытые решения:** state table и terminal error mapping, exact tool allowlist, immutable memory content reference, profile budgets max_steps/model tokens, CAS/lease/outbox policy fence, связь RAG profile mode с CMP-08, экспертный review API (вне текущего CMP10Request), защищённый аудит. Формальное соответствие ГОСТ Р 59795-2021 и ГОСТ 19.701-90 не подтверждено независимой экспертизой.

**Итог:** 10 подблоков, 50 проектных тестовых оракулов. Реализация, исполняемые тесты, CI, квалификация NOT_RUN / NOT_QUALIFIED.

## CMP-11 — Prompt Designer (MVP)
**Трасса:** TZ-M09 → TZ-T09, TZ-T14; ADR-FTH-006; источники: [OWASP](https://genai.owasp.org/llmrisk/llm01-prompt-injection/), [NIST](https://doi.org/10.6028/NIST.AI.600-1). Контракт: `CMP11Request` / `CMP11Result`.

### DFD
```mermaid
flowchart TD
  A["Agent Requirement Owner"] -->|"requirement + published KB"| C["CMP-11 Prompt Designer"]
  C -->|"validate placeholders, output schema and tool policy"| X["TemplateValidator"]
  X -->|"bounded result"| C
  C -->|"digest immutable CANDIDATE, submit for independent evaluation"| D[("PromptStore")]
  D -->|"prompt_id + version"| C
  C -->|"PromptTemplateVersion or DomainError"| A
```
### UML class (проектный интерфейс)
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class PromptDesignerService {
  +propose_prompt(CMP11Request request) CMP11Result
 }
 class TemplateValidator {
  +applyAuthorized()
 }
 class PromptStore {
  +readScoped()
  +persistReceipt()
 }
 PromptDesignerService --> TemplateValidator : invokes
 PromptDesignerService --> PromptStore : scoped persistence
 PromptDesignerService ..> CMP11Request
 PromptDesignerService ..> CMP11Result
```

</details>
### UML sequence
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Agent Requirement Owner
 participant C as CMP-11
 participant P as Policy and Audit
 participant X as TemplateValidator
 participant D as PromptStore
 A->>C: propose_prompt request
 C->>P: verify authority and epoch
 alt denied or stale
  C-->>A: typed error, redacted trace
 else permitted
  C->>X: separate approved instructions and untrusted context
  X-->>C: validate placeholders, output schema and tool policy
  C->>P: recheck dependencies and receipt
  alt gate fails
   C-->>A: BLOCKED or REVIEW_REQUIRED
  else gate passes
   C->>D: digest immutable CANDIDATE, submit for independent evaluation
   D-->>C: durable result or receipt
   C-->>A: PromptTemplateVersion
  end
 end
```

</details>
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + prompt_id + version`; основная идентичность: `prompt_id + version`. Логические PK/FK/кардинальности: Prompt:(tenant,prompt_id,version); refs output schema and tool policy; digest fixed.
- Алгоритм: separate approved instructions and untrusted context → validate placeholders, output schema and tool policy → digest immutable CANDIDATE; submit for independent evaluation.
- Расчёт: prompt tokens within context envelope; no test-set access; accepted rate measured by CMP13. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: unapproved tool or data as system instruction → INVALID.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `PromptTemplateVersion`, привязанный к `prompt_id + version`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T09, TZ-T14; runtime NOT_RUN.

### CMP-11 — детализация 11.01–11.09 (09.12.2026)

**Базовый системный шаблон:** [ALINA-FATHER-SYSTEM-001 v0.1](ALINA_FATHER_SYSTEM_PROMPT_v0.1.md) — CANDIDATE, основан на CODEX-RAG-001, содержит доверенное system message, типизированные данные, правила доказательств, ограничений и тестовые оракулы. Не активирован, обязательна независимая оценка CMP-13.


**Статус:** DESIGN / REVIEW_REQUIRED. TZ-M09 → TZ-T09/T14, ADR-FTH-006. CMP-11 создаёт неизменяемый CANDIDATE шаблона, не утверждает его. CMP11Request содержит ctx, requirement_id, kb. Текст и версии требований разрешаются из доверенного хранилища. Визуальный редактор — проектная проекция сайта, не обязательный интерактивный шаг серверного propose_prompt и не расширение текущего API.

<details>
<summary><strong>Структурная схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["Requirement owner"] --> B["11.01 Admission"]
 B --> C["11.02 Template composition"]
 C --> D["11.03 Typed slots"]
 D --> E["11.04 Output and tools"]
 E --> F["11.05 Security gates"]
 F --> G["11.06 Token budget"]
 G --> H["11.07 DEV selection"]
 H --> I["11.08 Editor projection"]
 H --> J["11.09 Candidate commit"]
 I -->|"Optional validated draft"| J
 J --> K["CMP-13: independent evaluation"]
 B & C & D & E & F & G & H & I & J --> X["DomainError"]
```

</details>


**Общие условия:** внутренние DTO несут tenant, principal, purpose, requirement digest, published KB, policy revision, revocation epoch, deadline, trace_id. Шаблон и содержимое слотов разделены; preview только на synthetic/DEV данных. Доступ к sealed TEST запрещён CMP-11. Лимиты на кандидатов, DEV runs, текст, токены, CPU/GPU, deadline и метрики требуют утверждённого профиля. Никаких внешних API, автоматического APPROVED или скрытого исполнения инструментов.

<details>
<summary><strong>Автомат версий промпта</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Candidate
 Candidate --> Evaluated: independent evaluation receipt
 Evaluated --> Approved: authorized approval
 Candidate --> Revoked: revoke
 Evaluated --> Revoked: revoke
 Approved --> Revoked: revoke
 Candidate --> [*]
 Revoked --> [*]
```

</details>


Переходы после CANDIDATE принадлежат отдельному авторизованному lifecycle, не действию CMP-11. Новое содержание = новая immutable version, не редактирование утверждённой.

#### CMP-11.01 — Авторизация проектирования и получение требований / ALINA-CMP11-ALG01

**1. Назначение:** Авторизация проектирования и получение требований. Владелец CMP-11, трасса TZ-M09/TZ-T09/T14, ADR-FTH-006.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| CMP11Request | Policy, requirement, pinned schema/profile, deadline | AuthorizedRequirement → 11.02 | CMP-02 Policy, RequirementStore, CMP-14 KB |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| ctx | ServerContext | серверный контекст |
| requirement_id | string | ключ требования |
| kb | KBVersion | версия БЗ |
| requirement_digest | hex64 | контроль версии |
| scope | string[] | допуск |

**Источники:** вход предыдущих подблоков, requirement store, policy CMP-02, KB CMP-14, профиль CMP-15, schema registry и библиотека шаблонов; локальные значения PromptAdmissionGate. **Постоянные:** ALG01, schema enum, restricted grammar. **Условно-постоянные:** requirement revision, KB, policy revision, profile, limits. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** AuthorizedRequirement → 11.02. Ошибка → DomainError, не утверждать версию. Аудит без секретов или содержимого закрытых документов.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["CMP11Request"] --> B["PromptAdmissionGate"]
 B -->|"Проверка"| C["CMP-02 Policy, RequirementStore, CMP-14 KB"]
 C -->|"Scoped result"| B
 B -->|"AuthorizedRequirement"| D["11.02"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class PromptAdmissionGate {
  +execute(CMP11Request input) TypedResult
 }
 class CMP11Request {
  +validate() bool
 }
 class AuthorizedRequirement {
  +validate() bool
 }
 PromptAdmissionGate ..> CMP11Request
 PromptAdmissionGate ..> AuthorizedRequirement
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as PromptAdmissionGate
 participant C as CMP-02 Policy, RequirementStore, CMP-14 KB
 participant D as 11.02
 A->>B: CMP11Request
 B->>C: Проверить DTO и мандат проектировщика
 C-->>B: scoped result
 B->>B: Разрешить утверждённое требование и версию KB
 B->>B: Связать requirement digest и policy epoch
 alt checks pass
  B-->>D: AuthorizedRequirement
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Право propose_prompt есть
 Received --> Rejected: input failure
 Checked --> Processed: Требование и PUBLISHED KB доступны
 Checked --> Rejected: operation failure
 Processed --> Ready: Binding актуален
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** allow = valid ∧ authorized ∧ requirement_resolved ∧ published_KB ∧ current_epoch. O(B+S).

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить DTO и мандат проектировщика"]
 A --> Q{"Право propose_prompt есть?"}
 Q -->|Да| B["Разрешить утверждённое требование и версию KB"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Требование и PUBLISHED KB доступны?"}
 W -->|Да| C["Связать requirement digest и policy epoch"]
 W -->|Нет| X
 C --> R{"Binding актуален?"}
 R -->|Да| O["AuthorizedRequirement"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Проверить DTO и мандат проектировщика
require(Право propose_prompt есть)
Разрешить утверждённое требование и версию KB
require(Требование и PUBLISHED KB доступны)
Связать requirement digest и policy epoch
require(Binding актуален)
return validate_output(AuthorizedRequirement)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** Вход не содержит текст промпта, поэтому требование разрешается через доверенное хранилище. Сырые инструкции пользователя не становятся системными.

**7. Источник:** NIST SP 800-162 §2–3. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| PRM-01-T1 | чужой tenant → DENIED | NOT_RUN |
| PRM-01-T2 | неизвестное требование → BLOCKED | NOT_RUN |
| PRM-01-T3 | KB REVOKED → DENIED | NOT_RUN |
| PRM-01-T4 | подмена manifest → CONFLICT | NOT_RUN |
| PRM-01-T5 | валидный запрос → AuthorizedRequirement | NOT_RUN |

#### CMP-11.02 — Сборка структуры и библиотеки шаблонов / ALINA-CMP11-ALG02

**1. Назначение:** Сборка структуры и библиотеки шаблонов. Владелец CMP-11, трасса TZ-M09/TZ-T09/T14, ADR-FTH-006.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| AuthorizedRequirement | Policy, requirement, pinned schema/profile, deadline | TemplateCandidate → 11.03 | PromptStore, approved template library |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| requirement | record | задача |
| base_template_ref | string | версия основы |
| system_rules | string[] | доверенные инструкции |
| task_slots | string[] | переменные задачи |
| data_slots | string[] | контекст |
| template_ast | record | структура |

**Источники:** вход предыдущих подблоков, requirement store, policy CMP-02, KB CMP-14, профиль CMP-15, schema registry и библиотека шаблонов; локальные значения TemplateComposer. **Постоянные:** ALG02, schema enum, restricted grammar. **Условно-постоянные:** requirement revision, KB, policy revision, profile, limits. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** TemplateCandidate → 11.03. Ошибка → DomainError, не утверждать версию. Аудит без секретов или содержимого закрытых документов.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["AuthorizedRequirement"] --> B["TemplateComposer"]
 B -->|"Проверка"| C["PromptStore, approved template library"]
 C -->|"Scoped result"| B
 B -->|"TemplateCandidate"| D["11.03"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class TemplateComposer {
  +execute(AuthorizedRequirement input) TypedResult
 }
 class AuthorizedRequirement {
  +validate() bool
 }
 class TemplateCandidate {
  +validate() bool
 }
 TemplateComposer ..> AuthorizedRequirement
 TemplateComposer ..> TemplateCandidate
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as TemplateComposer
 participant C as PromptStore, approved template library
 participant D as 11.03
 A->>B: AuthorizedRequirement
 B->>C: Выбрать утверждённую основу и классы шаблона
 C-->>B: scoped result
 B->>B: Сформировать структуру system task context output
 B->>B: Создать ограниченный кандидат
 alt checks pass
  B-->>D: TemplateCandidate
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Версии основы разрешены
 Received --> Rejected: input failure
 Checked --> Processed: Роли и границы не смешаны
 Checked --> Rejected: operation failure
 Processed --> Ready: Требование покрыто
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** T = compose(system_rules,task_slots,data_slots,output_spec); O(L) по размеру AST.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Выбрать утверждённую основу и классы шаблона"]
 A --> Q{"Версии основы разрешены?"}
 Q -->|Да| B["Сформировать структуру system task context output"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Роли и границы не смешаны?"}
 W -->|Да| C["Создать ограниченный кандидат"]
 W -->|Нет| X
 C --> R{"Требование покрыто?"}
 R -->|Да| O["TemplateCandidate"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Выбрать утверждённую основу и классы шаблона
require(Версии основы разрешены)
Сформировать структуру system task context output
require(Роли и границы не смешаны)
Создать ограниченный кандидат
require(Требование покрыто)
return validate_output(TemplateCandidate)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** Шаблон строится из разрешённой библиотеки, изменения от LLM или UI — только candidate. Ручная основа предпочтительна для MVP, APE сравнивается на DEV, не меняет policy.

**7. Источник:** Liu et al. 2023 §2–3; Zhou et al. 2022 §2. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| PRM-02-T1 | неразрешённая основа → BLOCKED | NOT_RUN |
| PRM-02-T2 | контекст в system role → INVALID | NOT_RUN |
| PRM-02-T3 | отсутствует output spec → INVALID | NOT_RUN |
| PRM-02-T4 | свободный tool grant → DENIED | NOT_RUN |
| PRM-02-T5 | валидная сборка → TemplateCandidate | NOT_RUN |

#### CMP-11.03 — Типизация переменных и безопасный рендеринг / ALINA-CMP11-ALG03

**1. Назначение:** Типизация переменных и безопасный рендеринг. Владелец CMP-11, трасса TZ-M09/TZ-T09/T14, ADR-FTH-006.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| TemplateCandidate | Policy, requirement, pinned schema/profile, deadline | TypedTemplate → 11.04 | Restricted template parser, slot schema |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| slot_name | string | идентификатор |
| slot_type | enum | тип |
| source_role | enum | источник |
| constraints | record | ограничения |
| max_length | uint | лимит |
| ast | record | дерево |

**Источники:** вход предыдущих подблоков, requirement store, policy CMP-02, KB CMP-14, профиль CMP-15, schema registry и библиотека шаблонов; локальные значения PlaceholderValidator. **Постоянные:** ALG03, schema enum, restricted grammar. **Условно-постоянные:** requirement revision, KB, policy revision, profile, limits. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** TypedTemplate → 11.04. Ошибка → DomainError, не утверждать версию. Аудит без секретов или содержимого закрытых документов.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["TemplateCandidate"] --> B["PlaceholderValidator"]
 B -->|"Проверка"| C["Restricted template parser, slot schema"]
 C -->|"Scoped result"| B
 B -->|"TypedTemplate"| D["11.04"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class PlaceholderValidator {
  +execute(TemplateCandidate input) TypedResult
 }
 class TemplateCandidate {
  +validate() bool
 }
 class TypedTemplate {
  +validate() bool
 }
 PlaceholderValidator ..> TemplateCandidate
 PlaceholderValidator ..> TypedTemplate
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as PlaceholderValidator
 participant C as Restricted template parser, slot schema
 participant D as 11.04
 A->>B: TemplateCandidate
 B->>C: Разобрать шаблон ограниченной грамматикой
 C-->>B: scoped result
 B->>B: Сверить множество placeholders с декларациями
 B->>B: Проверить безопасный одношаговый render на fixture
 alt checks pass
  B-->>D: TypedTemplate
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Нет выражений и исполняемого кода
 Received --> Rejected: input failure
 Checked --> Processed: Каждый slot объявлен и типизирован
 Checked --> Rejected: operation failure
 Processed --> Ready: Значения не меняют структуру
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** Refs(AST) = declared_required ∪ used_optional, лишние и missing обязательные отклоняются. O(L+V+B) parse/render.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Разобрать шаблон ограниченной грамматикой"]
 A --> Q{"Нет выражений и исполняемого кода?"}
 Q -->|Да| B["Сверить множество placeholders с декларациями"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Каждый slot объявлен и типизирован?"}
 W -->|Да| C["Проверить безопасный одношаговый render на fixture"]
 W -->|Нет| X
 C --> R{"Значения не меняют структуру?"}
 R -->|Да| O["TypedTemplate"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Разобрать шаблон ограниченной грамматикой
require(Нет выражений и исполняемого кода)
Сверить множество placeholders с декларациями
require(Каждый slot объявлен и типизирован)
Проверить безопасный одношаговый render на fixture
require(Значения не меняют структуру)
return validate_output(TypedTemplate)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** Не использовать eval, произвольные Jinja expressions, include или вложенную повторную интерполяцию. Данные в slot не могут стать новой инструкцией. Лимиты строго задаются профилем.

**7. Источник:** Liu et al. 2023 §2; OWASP LLM01:2026. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| PRM-03-T1 | необъявленный slot → INVALID | NOT_RUN |
| PRM-03-T2 | двойная интерполяция → INVALID | NOT_RUN |
| PRM-03-T3 | expression → INVALID | NOT_RUN |
| PRM-03-T4 | длина сверх лимита → INVALID | NOT_RUN |
| PRM-03-T5 | валидный typed slot → TypedTemplate | NOT_RUN |

#### CMP-11.04 — Structured Output и политика инструментов / ALINA-CMP11-ALG04

**1. Назначение:** Structured Output и политика инструментов. Владелец CMP-11, трасса TZ-M09/TZ-T09/T14, ADR-FTH-006.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| TypedTemplate | Policy, requirement, pinned schema/profile, deadline | ContractBoundTemplate → 11.05 | SchemaRegistry, CMP-02 tool policy |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| output_schema_ref | string | версия JSON Schema |
| tool_policy_ref | string | версия policy |
| schema_digest | hex64 | схема |
| policy_digest | hex64 | политика |
| allowed_tools | set | допустимые операции |

**Источники:** вход предыдущих подблоков, requirement store, policy CMP-02, KB CMP-14, профиль CMP-15, schema registry и библиотека шаблонов; локальные значения OutputToolContractGate. **Постоянные:** ALG04, schema enum, restricted grammar. **Условно-постоянные:** requirement revision, KB, policy revision, profile, limits. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** ContractBoundTemplate → 11.05. Ошибка → DomainError, не утверждать версию. Аудит без секретов или содержимого закрытых документов.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["TypedTemplate"] --> B["OutputToolContractGate"]
 B -->|"Проверка"| C["SchemaRegistry, CMP-02 tool policy"]
 C -->|"Scoped result"| B
 B -->|"ContractBoundTemplate"| D["11.05"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class OutputToolContractGate {
  +execute(TypedTemplate input) TypedResult
 }
 class TypedTemplate {
  +validate() bool
 }
 class ContractBoundTemplate {
  +validate() bool
 }
 OutputToolContractGate ..> TypedTemplate
 OutputToolContractGate ..> ContractBoundTemplate
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as OutputToolContractGate
 participant C as SchemaRegistry, CMP-02 tool policy
 participant D as 11.05
 A->>B: TypedTemplate
 B->>C: Разрешить закреплённую output schema
 C-->>B: scoped result
 B->>B: Проверить tool policy и требуемые операции
 B->>B: Связать immutable refs и проверить примеры
 alt checks pass
  B-->>D: ContractBoundTemplate
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Схема утверждена и совместима
 Received --> Rejected: input failure
 Checked --> Processed: Все операции разрешены мандатом
 Checked --> Rejected: operation failure
 Processed --> Ready: Контракт выполним
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** Tools_template⊆Tools_policy∩Tools_mandate; valid(output,schema). O(S+T) plus validation fixture.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Разрешить закреплённую output schema"]
 A --> Q{"Схема утверждена и совместима?"}
 Q -->|Да| B["Проверить tool policy и требуемые операции"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Все операции разрешены мандатом?"}
 W -->|Да| C["Связать immutable refs и проверить примеры"]
 W -->|Нет| X
 C --> R{"Контракт выполним?"}
 R -->|Да| O["ContractBoundTemplate"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Разрешить закреплённую output schema
require(Схема утверждена и совместима)
Проверить tool policy и требуемые операции
require(Все операции разрешены мандатом)
Связать immutable refs и проверить примеры
require(Контракт выполним)
return validate_output(ContractBoundTemplate)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** Промпт не добавляет инструментов и не меняет права; CMP-10 повторно валидирует фактический вывод. JSON Schema и tool policy хранятся отдельно, ссылки не mutable.

**7. Источник:** OWASP LLM06:2025; NIST AI 600-1. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| PRM-04-T1 | unknown schema → BLOCKED | NOT_RUN |
| PRM-04-T2 | неразрешённый tool → DENIED | NOT_RUN |
| PRM-04-T3 | mutable schema ref → INVALID | NOT_RUN |
| PRM-04-T4 | пример нарушает schema → INVALID | NOT_RUN |
| PRM-04-T5 | валидные refs → ContractBoundTemplate | NOT_RUN |

#### CMP-11.05 — Защита инструкций и данных от инъекций / ALINA-CMP11-ALG05

**1. Назначение:** Защита инструкций и данных от инъекций. Владелец CMP-11, трасса TZ-M09/TZ-T09/T14, ADR-FTH-006.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| ContractBoundTemplate | Policy, requirement, pinned schema/profile, deadline | SecurityCheckedTemplate → 11.06 | Static rule gate, adversarial fixtures |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| roles | enum[] | границы сообщений |
| data_origins | set | источники |
| security_findings | list | дефекты |
| fixture_id | string | тестовый случай |
| result | enum | результат |

**Источники:** вход предыдущих подблоков, requirement store, policy CMP-02, KB CMP-14, профиль CMP-15, schema registry и библиотека шаблонов; локальные значения PromptSecurityGate. **Постоянные:** ALG05, schema enum, restricted grammar. **Условно-постоянные:** requirement revision, KB, policy revision, profile, limits. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** SecurityCheckedTemplate → 11.06. Ошибка → DomainError, не утверждать версию. Аудит без секретов или содержимого закрытых документов.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["ContractBoundTemplate"] --> B["PromptSecurityGate"]
 B -->|"Проверка"| C["Static rule gate, adversarial fixtures"]
 C -->|"Scoped result"| B
 B -->|"SecurityCheckedTemplate"| D["11.06"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class PromptSecurityGate {
  +execute(ContractBoundTemplate input) TypedResult
 }
 class ContractBoundTemplate {
  +validate() bool
 }
 class SecurityCheckedTemplate {
  +validate() bool
 }
 PromptSecurityGate ..> ContractBoundTemplate
 PromptSecurityGate ..> SecurityCheckedTemplate
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as PromptSecurityGate
 participant C as Static rule gate, adversarial fixtures
 participant D as 11.06
 A->>B: ContractBoundTemplate
 B->>C: Проверить разделение доверенных и недоверенных сообщений
 C-->>B: scoped result
 B->>B: Проверить запрещённые directives и sensitive slots
 B->>B: Прогнать ограниченные DEV adversarial fixtures
 alt checks pass
  B-->>D: SecurityCheckedTemplate
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Нет повышения роли данных
 Received --> Rejected: input failure
 Checked --> Processed: Нет попыток расширения полномочий
 Checked --> Rejected: operation failure
 Processed --> Ready: Обязательные security gates пройдены
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** security_pass=role_integrity∧no_unapproved_tool∧no_secret_slot∧all_mandatory_checks. O(L+F·T_fixture).

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить разделение доверенных и недоверенных сообщений"]
 A --> Q{"Нет повышения роли данных?"}
 Q -->|Да| B["Проверить запрещённые directives и sensitive slots"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Нет попыток расширения полномочий?"}
 W -->|Да| C["Прогнать ограниченные DEV adversarial fixtures"]
 W -->|Нет| X
 C --> R{"Обязательные security gates пройдены?"}
 R -->|Да| O["SecurityCheckedTemplate"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Проверить разделение доверенных и недоверенных сообщений
require(Нет повышения роли данных)
Проверить запрещённые directives и sensitive slots
require(Нет попыток расширения полномочий)
Прогнать ограниченные DEV adversarial fixtures
require(Обязательные security gates пройдены)
return validate_output(SecurityCheckedTemplate)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** Разделители и фильтры не гарантируют иммунитет к injection. Успех DEV проверки не есть независимая квалификация. Никаких внешних вызовов или реальных секретов при preview.

**7. Источник:** OWASP LLM01:2026; LLM06:2025. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| PRM-05-T1 | document attempts role escalation → reject | NOT_RUN |
| PRM-05-T2 | secret slot → BLOCKED | NOT_RUN |
| PRM-05-T3 | tool policy override → DENIED | NOT_RUN |
| PRM-05-T4 | DEV injection fixture fail → REVIEW_REQUIRED | NOT_RUN |
| PRM-05-T5 | пройдены gates → SecurityCheckedTemplate | NOT_RUN |

#### CMP-11.06 — Расчёт токенов и совместимость модели / ALINA-CMP11-ALG06

**1. Назначение:** Расчёт токенов и совместимость модели. Владелец CMP-11, трасса TZ-M09/TZ-T09/T14, ADR-FTH-006.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| SecurityCheckedTemplate | Policy, requirement, pinned schema/profile, deadline | BudgetedTemplate → 11.07 | Local tokenizer, CMP-15 Config Registry |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| model_revision | string | версия |
| model_window | uint | контекст модели |
| system_tokens | uint | инструкции |
| task_max | uint | квота задачи |
| context_max | uint | квота данных |
| output_reserve | uint | резерв |

**Источники:** вход предыдущих подблоков, requirement store, policy CMP-02, KB CMP-14, профиль CMP-15, schema registry и библиотека шаблонов; локальные значения PromptBudgetGate. **Постоянные:** ALG06, schema enum, restricted grammar. **Условно-постоянные:** requirement revision, KB, policy revision, profile, limits. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** BudgetedTemplate → 11.07. Ошибка → DomainError, не утверждать версию. Аудит без секретов или содержимого закрытых документов.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["SecurityCheckedTemplate"] --> B["PromptBudgetGate"]
 B -->|"Проверка"| C["Local tokenizer, CMP-15 Config Registry"]
 C -->|"Scoped result"| B
 B -->|"BudgetedTemplate"| D["11.07"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class PromptBudgetGate {
  +execute(SecurityCheckedTemplate input) TypedResult
 }
 class SecurityCheckedTemplate {
  +validate() bool
 }
 class BudgetedTemplate {
  +validate() bool
 }
 PromptBudgetGate ..> SecurityCheckedTemplate
 PromptBudgetGate ..> BudgetedTemplate
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as PromptBudgetGate
 participant C as Local tokenizer, CMP-15 Config Registry
 participant D as 11.07
 A->>B: SecurityCheckedTemplate
 B->>C: Разрешить модель и tokenizer profile
 C-->>B: scoped result
 B->>B: Вычислить верхние квоты сериализации
 B->>B: Проверить суммарный контекст и резерв
 alt checks pass
  B-->>D: BudgetedTemplate
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Совместимость подтверждена
 Received --> Rejected: input failure
 Checked --> Processed: Есть утверждённые границы
 Checked --> Rejected: operation failure
 Processed --> Ready: Бюджет соблюдён
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** tokens(rendered messages)+reserved_output≤window. Для worst case проверять реальные fixtures и верхнюю границу токенов по slot quotas, не складывать отдельные токенизации как точный итог.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Разрешить модель и tokenizer profile"]
 A --> Q{"Совместимость подтверждена?"}
 Q -->|Да| B["Вычислить верхние квоты сериализации"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Есть утверждённые границы?"}
 W -->|Да| C["Проверить суммарный контекст и резерв"]
 W -->|Нет| X
 C --> R{"Бюджет соблюдён?"}
 R -->|Да| O["BudgetedTemplate"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Разрешить модель и tokenizer profile
require(Совместимость подтверждена)
Вычислить верхние квоты сериализации
require(Есть утверждённые границы)
Проверить суммарный контекст и резерв
require(Бюджет соблюдён)
return validate_output(BudgetedTemplate)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** Не допускать скрытого truncation. Для смешанных языков tokenizer вычисляет реальный счётчик. Размеры и output reserve не установлены ТЗ, OPEN до профиля.

**7. Источник:** Liu et al. 2023 §2; проектный TZ-M14. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| PRM-06-T1 | нет model profile → BLOCKED | NOT_RUN |
| PRM-06-T2 | tokenizer mismatch → CONFLICT | NOT_RUN |
| PRM-06-T3 | контекст переполнен → BLOCKED | NOT_RUN |
| PRM-06-T4 | резерв output отсутствует → INVALID | NOT_RUN |
| PRM-06-T5 | валидная квота → BudgetedTemplate | NOT_RUN |

#### CMP-11.07 — Сравнение альтернатив на DEV и выбор кандидата / ALINA-CMP11-ALG07

**1. Назначение:** Сравнение альтернатив на DEV и выбор кандидата. Владелец CMP-11, трасса TZ-M09/TZ-T09/T14, ADR-FTH-006.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| BudgetedTemplate | Policy, requirement, pinned schema/profile, deadline | SelectedCandidate → 11.08 | Local experiment runner, DEV corpus |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| candidate_id | string | вариант |
| dev_split | string | изолированный набор |
| metrics | record | качество |
| cost | record | ресурсы |
| selection_rule | record | критерии |

**Источники:** вход предыдущих подблоков, requirement store, policy CMP-02, KB CMP-14, профиль CMP-15, schema registry и библиотека шаблонов; локальные значения DevPromptSelector. **Постоянные:** ALG07, schema enum, restricted grammar. **Условно-постоянные:** requirement revision, KB, policy revision, profile, limits. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** SelectedCandidate → 11.08. Ошибка → DomainError, не утверждать версию. Аудит без секретов или содержимого закрытых документов.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["BudgetedTemplate"] --> B["DevPromptSelector"]
 B -->|"Проверка"| C["Local experiment runner, DEV corpus"]
 C -->|"Scoped result"| B
 B -->|"SelectedCandidate"| D["11.08"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class DevPromptSelector {
  +execute(BudgetedTemplate input) TypedResult
 }
 class BudgetedTemplate {
  +validate() bool
 }
 class SelectedCandidate {
  +validate() bool
 }
 DevPromptSelector ..> BudgetedTemplate
 DevPromptSelector ..> SelectedCandidate
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as DevPromptSelector
 participant C as Local experiment runner, DEV corpus
 participant D as 11.08
 A->>B: BudgetedTemplate
 B->>C: Сформировать ограниченный набор допустимых вариантов
 C-->>B: scoped result
 B->>B: Сравнить на одинаковой DEV выборке и бюджете
 B->>B: Выбрать по заранее зафиксированному правилу
 alt checks pass
  B-->>D: SelectedCandidate
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Все кандидаты прошли security gate
 Received --> Rejected: input failure
 Checked --> Processed: Нет доступа к sealed TEST
 Checked --> Rejected: operation failure
 Processed --> Ready: Результат воспроизводим и задокументирован
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** candidate*=argmax J(c) среди hard-pass, с J по утверждённому профилю; если веса OPEN, сравнение Pareto и ручной выбор. O(K·D·T_model).

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Сформировать ограниченный набор допустимых вариантов"]
 A --> Q{"Все кандидаты прошли security gate?"}
 Q -->|Да| B["Сравнить на одинаковой DEV выборке и бюджете"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Нет доступа к sealed TEST?"}
 W -->|Да| C["Выбрать по заранее зафиксированному правилу"]
 W -->|Нет| X
 C --> R{"Результат воспроизводим и задокументирован?"}
 R -->|Да| O["SelectedCandidate"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Сформировать ограниченный набор допустимых вариантов
require(Все кандидаты прошли security gate)
Сравнить на одинаковой DEV выборке и бюджете
require(Нет доступа к sealed TEST)
Выбрать по заранее зафиксированному правилу
require(Результат воспроизводим и задокументирован)
return validate_output(SelectedCandidate)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** APE только как генератор альтернатив. Не оптимизировать по независимому TEST CMP-13, не объявлять качество без замера. CMP-11 может сохранить один baseline candidate без эксперимента, но не заявлять оптимальность.

**7. Источник:** Zhou et al. 2022 §2–3; NIST AI 600-1 MEASURE. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| PRM-07-T1 | доступ к TEST → DENIED | NOT_RUN |
| PRM-07-T2 | разный model revision → INVALID comparison | NOT_RUN |
| PRM-07-T3 | security fail → исключить | NOT_RUN |
| PRM-07-T4 | равные метрики → стабильный tie rule | NOT_RUN |
| PRM-07-T5 | baseline candidate → SelectedCandidate | NOT_RUN |

#### CMP-11.08 — Визуальный редактор и контроль проектных действий / ALINA-CMP11-ALG08

**1. Назначение:** Визуальный редактор и контроль проектных действий. Владелец CMP-11, трасса TZ-M09/TZ-T09/T14, ADR-FTH-006.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| SelectedCandidate | Policy, requirement, pinned schema/profile, deadline | EditorCheckedCandidate → 11.09 | Knowledge API CMP-16, server-side preview |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| editor_state | record | локальная форма |
| candidate_ref | string | ссылка |
| validation_errors | list | дефекты |
| preview_fixture | string | DEV пример |
| revision_token | string | конкуренция |

**Источники:** вход предыдущих подблоков, requirement store, policy CMP-02, KB CMP-14, профиль CMP-15, schema registry и библиотека шаблонов; локальные значения PromptEditorProjection. **Постоянные:** ALG08, schema enum, restricted grammar. **Условно-постоянные:** requirement revision, KB, policy revision, profile, limits. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** EditorCheckedCandidate → 11.09. Ошибка → DomainError, не утверждать версию. Аудит без секретов или содержимого закрытых документов.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["SelectedCandidate"] --> B["PromptEditorProjection"]
 B -->|"Проверка"| C["Knowledge API CMP-16, server-side preview"]
 C -->|"Scoped result"| B
 B -->|"EditorCheckedCandidate"| D["11.09"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class PromptEditorProjection {
  +execute(SelectedCandidate input) TypedResult
 }
 class SelectedCandidate {
  +validate() bool
 }
 class EditorCheckedCandidate {
  +validate() bool
 }
 PromptEditorProjection ..> SelectedCandidate
 PromptEditorProjection ..> EditorCheckedCandidate
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as PromptEditorProjection
 participant C as Knowledge API CMP-16, server-side preview
 participant D as 11.09
 A->>B: SelectedCandidate
 B->>C: Отобразить структуру и права редактирования
 C-->>B: scoped result
 B->>B: Проверить изменения и preview на сервере
 B->>B: Зафиксировать проверенный draft для propose flow
 alt checks pass
  B-->>D: EditorCheckedCandidate
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: UI не выдаёт скрытые данные
 Received --> Rejected: input failure
 Checked --> Processed: Кандидат соответствует текущей ревизии
 Checked --> Rejected: operation failure
 Processed --> Ready: Нет обхода утверждения
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** editable_fields⊆allowed_fields; preview=render(template,synthetic_or_DEV_values), no execution of production tools. O(L+B).

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Отобразить структуру и права редактирования"]
 A --> Q{"UI не выдаёт скрытые данные?"}
 Q -->|Да| B["Проверить изменения и preview на сервере"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Кандидат соответствует текущей ревизии?"}
 W -->|Да| C["Зафиксировать проверенный draft для propose flow"]
 W -->|Нет| X
 C --> R{"Нет обхода утверждения?"}
 R -->|Да| O["EditorCheckedCandidate"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Отобразить структуру и права редактирования
require(UI не выдаёт скрытые данные)
Проверить изменения и preview на сервере
require(Кандидат соответствует текущей ревизии)
Зафиксировать проверенный draft для propose flow
require(Нет обхода утверждения)
return validate_output(EditorCheckedCandidate)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** Это проект интерфейса будущего сайта, не действующий UI. Публичный CMP11Request содержит только requirement_id и kb, поэтому дополнительные UI edit/preview endpoints требуют отдельного контракта; текущий вызов остаётся неизменным.

**7. Источник:** OWASP LLM01:2026; NIST SP 800-162. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| PRM-08-T1 | редактор без права → DENIED | NOT_RUN |
| PRM-08-T2 | stale revision → CONFLICT | NOT_RUN |
| PRM-08-T3 | preview с реальным secret → BLOCKED | NOT_RUN |
| PRM-08-T4 | кнопка approve без мандата → DENIED | NOT_RUN |
| PRM-08-T5 | валидный draft → EditorCheckedCandidate | NOT_RUN |

#### CMP-11.09 — Неизменяемая версия и передача на независимую оценку / ALINA-CMP11-ALG09

**1. Назначение:** Неизменяемая версия и передача на независимую оценку. Владелец CMP-11, трасса TZ-M09/TZ-T09/T14, ADR-FTH-006.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| EditorCheckedCandidate | Policy, requirement, pinned schema/profile, deadline | CMP11Result → CMP-13 Quality Validator | PromptStore, CMP-02 Policy, CMP-17 Audit |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| prompt_id | string | ID |
| version | string | версия |
| sha256 | hex64 | контроль целостности |
| status | enum | CANDIDATE |
| output_schema_ref | string | ссылка |
| tool_policy_ref | string | ссылка |

**Источники:** вход предыдущих подблоков, requirement store, policy CMP-02, KB CMP-14, профиль CMP-15, schema registry и библиотека шаблонов; локальные значения PromptCommitGate. **Постоянные:** ALG09, schema enum, restricted grammar. **Условно-постоянные:** requirement revision, KB, policy revision, profile, limits. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** CMP11Result → CMP-13 Quality Validator. Ошибка → DomainError, не утверждать версию. Аудит без секретов или содержимого закрытых документов.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["EditorCheckedCandidate"] --> B["PromptCommitGate"]
 B -->|"Проверка"| C["PromptStore, CMP-02 Policy, CMP-17 Audit"]
 C -->|"Scoped result"| B
 B -->|"CMP11Result"| D["CMP-13 Quality Validator"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class PromptCommitGate {
  +execute(EditorCheckedCandidate input) TypedResult
 }
 class EditorCheckedCandidate {
  +validate() bool
 }
 class CMP11Result {
  +validate() bool
 }
 PromptCommitGate ..> EditorCheckedCandidate
 PromptCommitGate ..> CMP11Result
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as PromptCommitGate
 participant C as PromptStore, CMP-02 Policy, CMP-17 Audit
 participant D as CMP-13 Quality Validator
 A->>B: EditorCheckedCandidate
 B->>C: Канонизировать шаблон и зависимости
 C-->>B: scoped result
 B->>B: Перепроверить мандат и связи с KB
 B->>B: Атомарно сохранить CANDIDATE и receipt
 alt checks pass
  B-->>D: CMP11Result
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Digest однозначен
 Received --> Rejected: input failure
 Checked --> Processed: Epoch и зависимости актуальны
 Checked --> Rejected: operation failure
 Processed --> Ready: Запись подтверждена
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** digest=SHA256(canonical(template_ast,slot_schema,output_schema_ref,tool_policy_ref,dependency_digests)); commit requires current_policy∧immutable_version∧receipt. O(L+S).

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Канонизировать шаблон и зависимости"]
 A --> Q{"Digest однозначен?"}
 Q -->|Да| B["Перепроверить мандат и связи с KB"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Epoch и зависимости актуальны?"}
 W -->|Да| C["Атомарно сохранить CANDIDATE и receipt"]
 W -->|Нет| X
 C --> R{"Запись подтверждена?"}
 R -->|Да| O["CMP11Result"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Канонизировать шаблон и зависимости
require(Digest однозначен)
Перепроверить мандат и связи с KB
require(Epoch и зависимости актуальны)
Атомарно сохранить CANDIDATE и receipt
require(Запись подтверждена)
return validate_output(CMP11Result)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** CMP-11 возвращает только CANDIDATE. EVALUATED/APPROVED требуют независимой оценки и авторизованного решения в отдельном lifecycle. Повтор по ключу запроса не создаёт дубли, изменения создают новую версию.

**7. Источник:** W3C PROV-DM §5.1; NIST AI 600-1. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| PRM-09-T1 | digest изменён → CONFLICT | NOT_RUN |
| PRM-09-T2 | отзыв перед commit → DENIED | NOT_RUN |
| PRM-09-T3 | сбой receipt → BLOCKED | NOT_RUN |
| PRM-09-T4 | попытка APPROVED → INVALID | NOT_RUN |
| PRM-09-T5 | валидная версия → CMP11Result ok true CANDIDATE | NOT_RUN |

### CMP-11 — информационная модель, редактор и интерфейсы

<details>
<summary><strong>ERD — шаблоны, переменные и эксперименты</strong> — раскрыть схему</summary>

```mermaid
erDiagram
 PROMPT_VERSION ||--o{ PROMPT_SLOT : declares
 PROMPT_VERSION ||--o{ DEV_EXPERIMENT : compares
 PROMPT_VERSION ||--o{ EVALUATION_RECEIPT : evaluates
 OUTPUT_SCHEMA ||--o{ PROMPT_VERSION : binds
 TOOL_POLICY ||--o{ PROMPT_VERSION : constrains
 PROMPT_VERSION {
 string tenant_id PK
 string prompt_id PK
 string version PK
 string sha256
 string status
 string output_schema_ref FK
 string tool_policy_ref FK
 }
 PROMPT_SLOT {
 string tenant_id PK
 string prompt_id PK
 string version PK
 string slot_name PK
 string slot_type
 string source_role
 }
 DEV_EXPERIMENT {
 string tenant_id PK
 string experiment_id PK
 string prompt_id FK
 string version FK
 string dataset_digest
 }
 EVALUATION_RECEIPT {
 string tenant_id PK
 string receipt_id PK
 string prompt_id FK
 string version FK
 }
 OUTPUT_SCHEMA {
 string schema_ref PK
 string digest
 }
 TOOL_POLICY {
 string policy_ref PK
 string digest
 }
```

</details>


| Порт | Вход | Выход | Правило |
|---|---|---|---|
| propose_prompt | CMP11Request | CMP11Result | ctx, requirement_id, kb |
| version | immutable template receipt | PromptTemplateVersion | prompt_id, version, sha256, status, output_schema_ref, tool_policy_ref |
| evaluation handoff | CANDIDATE | CMP-13 | точный digest, pinned evaluation manifest |
| failure | fail-closed gate | DomainError | typed code, trace_id |

**Уточнение UI:** 11.08 — необязательный авторизованный редактор. Для серверного пути 11.07 → 11.09 обязательна та же серверная валидация SelectedCandidate, внутренний EditorCheckedCandidate может быть создан без UI. Не вводить обязательную ручную операцию в CMP11Request. UI endpoints edit/preview/save, конкурентная версия и access rules — OPEN до отдельного согласования.

**Визуальный интерфейс будущего сайта ALINA (проектная спецификация):**

<details>
<summary><strong>Навигация редактора</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["Каталог промптов"] --> B["Карточка версии"]
 B --> C["Конструктор шаблона"]
 C --> D["Переменные и схема"]
 C --> E["DEV Preview"]
 C --> F["Сравнение вариантов"]
 D & E & F --> G["Серверная проверка"]
 G --> H["Сохранить CANDIDATE"]
 H --> I["Передача CMP-13"]
```

</details>


| Экран | Содержание | Ограничения |
|---|---|---|
| Каталог | поиск по назначению, версии, статусу, владельцу | только доступные записи |
| Конструктор | слева структура system/task/context/output, центр редактор, справа typed slots и ошибки | системные правила защищены по ролям |
| Preview | синтетические значения, rendered messages, счётчик токенов | без production tools и секретов |
| Сравнение | diff двух версий, DEV metrics, стоимость и замечания | только одинаковые модели и корпуса |
| Проверка | видимые блокирующие ошибки, digest, status, отправка на оценку | кнопка сохранения создаёт CANDIDATE, не APPROVED |

Адаптивная компоновка, клавиатурная навигация, статусы не только цветом, читаемые таблицы и ясные сообщения. Валидация браузера вспомогательная, серверная обязательна. UI не является реализованным сайтом.

**Метрики:** schema_pass_rate=valid_outputs/attempts, grounded claim precision по независимой разметке, injection success rate=unsafe successes/adversarial attempts, tool policy violations=0 в обязательном наборе. Оценивать latency, input/output tokens, стоимость, review rate. При нулевом знаменателе N/A. Пороговые значения и DEV выборка OPEN. Независимый TEST CMP-13 не участвует в подборе. Все 45 оракулов NOT_RUN.

**Библиография:**
- Pengfei Liu, Weizhe Yuan, Jinlan Fu, Zhengbao Jiang, Hiroaki Hayashi, Graham Neubig. *Pre-train, Prompt, and Predict: A Systematic Survey of Prompting Methods in NLP*, ACM Computing Surveys, 2023, [DOI 10.1145/3560815](https://doi.org/10.1145/3560815), §2–3. Шаблоны и методы prompting.
- Yongchao Zhou, Andrei Ioan Muresanu, Ziwen Han, Keiran Paster, Silviu Pitis, Harris Chan, Jimmy Ba. *Large Language Models Are Human-Level Prompt Engineers*, 2022/ICLR 2023, [arXiv:2211.01910](https://arxiv.org/abs/2211.01910), §2–3. Automatic Prompt Engineer как альтернатива генерации кандидатов, не гарантия эффективности ALINA.
- OWASP GenAI Security Project, [LLM01:2026 Prompt Injection](https://genai.owasp.org/llm2026/llm012026-prompt-injection/) и [LLM06:2025 Excessive Agency](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/).
- NIST AI 600-1, *Generative Artificial Intelligence Profile*, 2024, [§2.2 и MEASURE](https://doi.org/10.6028/NIST.AI.600-1).
- Vincent Hu и соавторы, [NIST SP 800-162](https://csrc.nist.gov/pubs/sp/800/162/upd2/final), §2–3.
- Luc Moreau, Paolo Missier (ред.), [W3C PROV-DM](https://www.w3.org/TR/prov-dm/), §5.1–5.2.

**Открытые решения:** внутренний RequirementStore, формат AST/slot grammar, UI API, canonical digest, DEV split и веса критериев, prompt approval lifecycle, policy fence, tokenizer и модель. Независимая экспертиза ГОСТ Р 59795-2021, ГОСТ 19.701-90 не завершена. 9 подблоков, 45 проектных тестовых оракулов, реализация, CI и квалификация NOT_RUN / NOT_QUALIFIED.

## CMP-12 — RAG Designer (MVP)
**Трасса:** TZ-M09 → TZ-T09, TZ-T10, TZ-T15; ADR-FTH-005, ADR-FTH-006, ADR-FTH-011; источники: [RAG](https://papers.nips.cc/paper_files/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html), [GRAPH](https://arxiv.org/abs/2404.16130), [NIST](https://doi.org/10.6028/NIST.AI.600-1). Контракт: `CMP12Request` / `CMP12Result`.

### DFD
```mermaid
flowchart TD
  A["Agent Requirement Owner"] -->|"requirement + DEV corpus"| C["CMP-12 RAG Designer"]
  C -->|"compare lexical/dense/hybrid/graph under same budgets, record all runs"| X["ExperimentRunner"]
  X -->|"bounded result"| C
  C -->|"freeze candidate, hand off sealed TEST to CMP13"| D[("ProfileStore")]
  D -->|"profile_id + version"| C
  C -->|"RAGProfileVersion or DomainError"| A
```
### UML class (проектный интерфейс)
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class RAGDesignerService {
  +propose_rag(CMP12Request request) CMP12Result
 }
 class ExperimentRunner {
  +applyAuthorized()
 }
 class ProfileStore {
  +readScoped()
  +persistReceipt()
 }
 RAGDesignerService --> ExperimentRunner : invokes
 RAGDesignerService --> ProfileStore : scoped persistence
 RAGDesignerService ..> CMP12Request
 RAGDesignerService ..> CMP12Result
```

</details>
### UML sequence
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Agent Requirement Owner
 participant C as CMP-12
 participant P as Policy and Audit
 participant X as ExperimentRunner
 participant D as ProfileStore
 A->>C: propose_rag request
 C->>P: verify authority and epoch
 alt denied or stale
  C-->>A: typed error, redacted trace
 else permitted
  C->>X: freeze DEV splits, criteria and candidate options
  X-->>C: compare lexical/dense/hybrid/graph under same budgets, record all runs
  C->>P: recheck dependencies and receipt
  alt gate fails
   C-->>A: BLOCKED or REVIEW_REQUIRED
  else gate passes
   C->>D: freeze candidate, hand off sealed TEST to CMP13
   D-->>C: durable result or receipt
   C-->>A: RAGProfileVersion
  end
 end
```

</details>
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + profile_id + version`; основная идентичность: `profile_id + version`. Логические PK/FK/кардинальности: RAGProfile:(tenant,profile_id,version) FK KBVersion; ExperimentRun FK profile and split digest.
- Алгоритм: freeze DEV splits, criteria and candidate options → compare lexical/dense/hybrid/graph under same budgets; record all runs → freeze candidate; hand off sealed TEST to CMP13.
- Расчёт: Recall@k = |retrieved∩gold|/|gold|, macro across answerable; p95 separately. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: TEST readable by optimizer or budget mismatch → invalidate trial.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `RAGProfileVersion`, привязанный к `profile_id + version`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T09, TZ-T10, TZ-T15; runtime NOT_RUN.

### CMP-12 — детализация 12.01–12.09 (09.12.2026)

**Статус:** DESIGN / REVIEW_REQUIRED. TZ-M09 → TZ-T09/T10/T15, ADR-FTH-005/006/011. CMP-12 создаёт RAGProfileVersion CANDIDATE. Не утверждает профиль, не изменяет опубликованную KB и не оптимизирует sealed TEST. Вход CMP12Request: ctx, requirement_id, kb, dev_split_sha256. Дополнительные параметры эксперимента хранятся в закрытом reproducibility manifest, не расширяют DTO.

<details>
<summary><strong>Структурная схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["Requirement owner"] --> B["12.01 Admission"]
 B --> C["12.02 DEV split"]
 C --> D["12.03 Candidate space"]
 D --> E["12.04 Pipeline composition"]
 E --> F["12.05 Budget"]
 F --> G["12.06 Experiment runner"]
 G --> H["12.07 Metrics"]
 H --> I["12.08 Selection"]
 I --> J["12.09 Candidate commit"]
 J --> K["CMP-13: independent TEST"]
 B & C & D & E & F & G & H & I & J --> X["DomainError"]
```

</details>


**Общие условия:** внутренние DTO несут tenant, principal, purpose, requirement digest, published KB, DEV digest, profile, policy revision, revocation epoch, deadline, trace_id. Никаких внешних API, production side effects, фиктивных замеров, доступа к sealed TEST. Сравнение только на разрешённых проекциях. Численные лимиты кроме контрактных диапазонов — OPEN.

#### CMP-12.01 — Допуск проектирования и закрепление требования / ALINA-CMP12-ALG01

**1. Назначение:** Допуск проектирования и закрепление требования. Владелец CMP-12, трасса TZ-M09/TZ-T09/T10/T15, ADR-FTH-005/006/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| CMP12Request | Policy, requirement, DEV digest, pinned profile, deadline | AuthorizedRagTask → 12.02 | CMP-02 Policy, RequirementStore, CMP-14 KB |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| ctx | ServerContext | контекст |
| requirement_id | string | требование |
| kb | KBVersion | версия |
| dev_split_sha256 | hex64 | корпус DEV |
| epoch | uint | отзыв |

**Источники:** вход предыдущих подблоков, requirement store, CMP-02 policy, KB CMP-14, профили CMP-15, разрешённые CMP-04/07/08/09 capabilities; локальные значения RagAdmissionGate. **Постоянные:** ALG01, schema enum, RetrievalBudget bounds. **Условно-постоянные:** requirement revision, KB, policy, profile, limits. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** AuthorizedRagTask → 12.02. Ошибка → DomainError, не утверждать версию. Аудит без текста и закрытых IDs.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["CMP12Request"] --> B["RagAdmissionGate"]
 B -->|"Проверка"| C["CMP-02 Policy, RequirementStore, CMP-14 KB"]
 C -->|"Scoped result"| B
 B -->|"AuthorizedRagTask"| D["12.02"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class RagAdmissionGate {
  +execute(CMP12Request input) TypedResult
 }
 class CMP12Request {
  +validate() bool
 }
 class AuthorizedRagTask {
  +validate() bool
 }
 RagAdmissionGate ..> CMP12Request
 RagAdmissionGate ..> AuthorizedRagTask
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as RagAdmissionGate
 participant C as CMP-02 Policy, RequirementStore, CMP-14 KB
 participant D as 12.02
 A->>B: CMP12Request
 B->>C: Проверить DTO и право propose_rag
 C-->>B: scoped result
 B->>B: Разрешить требование и опубликованную KB
 B->>B: Закрепить профиль ресурсов и срок
 alt checks pass
  B-->>D: AuthorizedRagTask
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Мандат действителен
 Received --> Rejected: input failure
 Checked --> Processed: Версии и digest совпадают
 Checked --> Rejected: operation failure
 Processed --> Ready: Зависимости доступны
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** allow=valid∧authorized∧published_KB∧current_epoch. O(B+S).

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить DTO и право propose_rag"]
 A --> Q{"Мандат действителен?"}
 Q -->|Да| B["Разрешить требование и опубликованную KB"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Версии и digest совпадают?"}
 W -->|Да| C["Закрепить профиль ресурсов и срок"]
 W -->|Нет| X
 C --> R{"Зависимости доступны?"}
 R -->|Да| O["AuthorizedRagTask"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Проверить DTO и право propose_rag
require(Мандат действителен)
Разрешить требование и опубликованную KB
require(Версии и digest совпадают)
Закрепить профиль ресурсов и срок
require(Зависимости доступны)
return validate_output(AuthorizedRagTask)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** Проектирование не даёт доступ к произвольной KB, TEST или сторонним моделям. Источник требования доверенный.

**7. Источник:** NIST SP 800-162 §2–3. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| RAG-01-T1 | чужой tenant → DENIED | NOT_RUN |
| RAG-01-T2 | KB REVOKED → DENIED | NOT_RUN |
| RAG-01-T3 | неизвестное требование → BLOCKED | NOT_RUN |
| RAG-01-T4 | подмена digest → CONFLICT | NOT_RUN |
| RAG-01-T5 | валидный запрос → AuthorizedRagTask | NOT_RUN |

#### CMP-12.02 — Разделение корпуса DEV и независимого TEST / ALINA-CMP12-ALG02

**1. Назначение:** Разделение корпуса DEV и независимого TEST. Владелец CMP-12, трасса TZ-M09/TZ-T09/T10/T15, ADR-FTH-005/006/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| AuthorizedRagTask | Policy, requirement, DEV digest, pinned profile, deadline | FrozenDev → 12.03 | DatasetRegistry, CMP-13 sealed test |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| dev_split_sha256 | hex64 | заявленный DEV |
| source_groups | set | группы источников |
| dev_cases | list | размеченные задачи |
| criterion_sha256 | hex64 | критерии |
| split_receipt | string | квитанция |

**Источники:** вход предыдущих подблоков, requirement store, CMP-02 policy, KB CMP-14, профили CMP-15, разрешённые CMP-04/07/08/09 capabilities; локальные значения DatasetGate. **Постоянные:** ALG02, schema enum, RetrievalBudget bounds. **Условно-постоянные:** requirement revision, KB, policy, profile, limits. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** FrozenDev → 12.03. Ошибка → DomainError, не утверждать версию. Аудит без текста и закрытых IDs.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["AuthorizedRagTask"] --> B["DatasetGate"]
 B -->|"Проверка"| C["DatasetRegistry, CMP-13 sealed test"]
 C -->|"Scoped result"| B
 B -->|"FrozenDev"| D["12.03"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class DatasetGate {
  +execute(AuthorizedRagTask input) TypedResult
 }
 class AuthorizedRagTask {
  +validate() bool
 }
 class FrozenDev {
  +validate() bool
 }
 DatasetGate ..> AuthorizedRagTask
 DatasetGate ..> FrozenDev
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as DatasetGate
 participant C as DatasetRegistry, CMP-13 sealed test
 participant D as 12.03
 A->>B: AuthorizedRagTask
 B->>C: Разрешить DEV split по digest
 C-->>B: scoped result
 B->>B: Проверить разделение источников и редакций
 B->>B: Закрепить критерии до эксперимента
 alt checks pass
  B-->>D: FrozenDev
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Разметка и scope подтверждены
 Received --> Rejected: input failure
 Checked --> Processed: Нет пересечений или утечки TEST
 Checked --> Rejected: operation failure
 Processed --> Ready: Критерии и корпус неизменяемы
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** DEV_groups∩TEST_groups=∅ по receipt независимого администратора; O(N) для DEV, optimizer не читает TEST. Группировать связанные версии и near duplicates.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Разрешить DEV split по digest"]
 A --> Q{"Разметка и scope подтверждены?"}
 Q -->|Да| B["Проверить разделение источников и редакций"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Нет пересечений или утечки TEST?"}
 W -->|Да| C["Закрепить критерии до эксперимента"]
 W -->|Нет| X
 C --> R{"Критерии и корпус неизменяемы?"}
 R -->|Да| O["FrozenDev"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Разрешить DEV split по digest
require(Разметка и scope подтверждены)
Проверить разделение источников и редакций
require(Нет пересечений или утечки TEST)
Закрепить критерии до эксперимента
require(Критерии и корпус неизменяемы)
return validate_output(FrozenDev)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** CMP-12 получает только факт разделения и закрытый идентификатор handoff, не содержание TEST. Не оптимизировать по результатам sealed TEST.

**7. Источник:** Thakur et al. 2021; NIST AI 600-1. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| RAG-02-T1 | неверный DEV digest → CONFLICT | NOT_RUN |
| RAG-02-T2 | доступ к TEST → DENIED | NOT_RUN |
| RAG-02-T3 | пересечение групп по receipt → BLOCKED | NOT_RUN |
| RAG-02-T4 | нет критериев → BLOCKED | NOT_RUN |
| RAG-02-T5 | валидная выборка → FrozenDev | NOT_RUN |

#### CMP-12.03 — Формирование вариантов сегментации и эмбеддингов / ALINA-CMP12-ALG03

**1. Назначение:** Формирование вариантов сегментации и эмбеддингов. Владелец CMP-12, трасса TZ-M09/TZ-T09/T10/T15, ADR-FTH-005/006/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| FrozenDev | Policy, requirement, DEV digest, pinned profile, deadline | CandidateSpace → 12.04 | CMP-04/07 capability registry, CMP-15 Config |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| chunk_policy | string | версия сегментации |
| encoder_revision | string | версия модели |
| metric | enum | метрика |
| index_algorithm | enum | exact или ANN |
| candidate_limit | uint | квота |

**Источники:** вход предыдущих подблоков, requirement store, CMP-02 policy, KB CMP-14, профили CMP-15, разрешённые CMP-04/07/08/09 capabilities; локальные значения CandidateSpaceBuilder. **Постоянные:** ALG03, schema enum, RetrievalBudget bounds. **Условно-постоянные:** requirement revision, KB, policy, profile, limits. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** CandidateSpace → 12.04. Ошибка → DomainError, не утверждать версию. Аудит без текста и закрытых IDs.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["FrozenDev"] --> B["CandidateSpaceBuilder"]
 B -->|"Проверка"| C["CMP-04/07 capability registry, CMP-15 Config"]
 C -->|"Scoped result"| B
 B -->|"CandidateSpace"| D["12.04"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class CandidateSpaceBuilder {
  +execute(FrozenDev input) TypedResult
 }
 class FrozenDev {
  +validate() bool
 }
 class CandidateSpace {
  +validate() bool
 }
 CandidateSpaceBuilder ..> FrozenDev
 CandidateSpaceBuilder ..> CandidateSpace
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as CandidateSpaceBuilder
 participant C as CMP-04/07 capability registry, CMP-15 Config
 participant D as 12.04
 A->>B: FrozenDev
 B->>C: Перечислить утверждённые варианты upstream
 C-->>B: scoped result
 B->>B: Проверить совместимость chunk и encoder
 B->>B: Сформировать ограниченный набор кандидатов
 alt checks pass
  B-->>D: CandidateSpace
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Их проекции готовы и разрешены
 Received --> Rejected: input failure
 Checked --> Processed: Нет смешения embedding spaces
 Checked --> Rejected: operation failure
 Processed --> Ready: Квота вариантов соблюдена
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** K≤∏|options_i| и K≤profile_cap, pruning несовместимых комбинаций. O(K·F) проверок F признаков.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Перечислить утверждённые варианты upstream"]
 A --> Q{"Их проекции готовы и разрешены?"}
 Q -->|Да| B["Проверить совместимость chunk и encoder"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Нет смешения embedding spaces?"}
 W -->|Да| C["Сформировать ограниченный набор кандидатов"]
 W -->|Нет| X
 C --> R{"Квота вариантов соблюдена?"}
 R -->|Да| O["CandidateSpace"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Перечислить утверждённые варианты upstream
require(Их проекции готовы и разрешены)
Проверить совместимость chunk и encoder
require(Нет смешения embedding spaces)
Сформировать ограниченный набор кандидатов
require(Квота вариантов соблюдена)
return validate_output(CandidateSpace)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** Смена chunking или encoder требует новой проекции CMP-04/07, не изменение существующей KB. Эксперимент только на изолированной DEV проекции по отдельному мандату. Нельзя обещать rebuild в CMP12Request.

**7. Источник:** Karpukhin et al. 2020; Lewis et al. 2020. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| RAG-03-T1 | модель без digest → BLOCKED | NOT_RUN |
| RAG-03-T2 | несовместимая D → CONFLICT | NOT_RUN |
| RAG-03-T3 | скрытый truncation → INVALID | NOT_RUN |
| RAG-03-T4 | превышение K → BLOCKED | NOT_RUN |
| RAG-03-T5 | валидные варианты → CandidateSpace | NOT_RUN |

#### CMP-12.04 — Выбор топологии RAG и алгоритмов ранжирования / ALINA-CMP12-ALG04

**1. Назначение:** Выбор топологии RAG и алгоритмов ранжирования. Владелец CMP-12, трасса TZ-M09/TZ-T09/T10/T15, ADR-FTH-005/006/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| CandidateSpace | Policy, requirement, DEV digest, pinned profile, deadline | FeasiblePipelines → 12.05 | CMP-08/09 capabilities, profile registry |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| retrieval_mode | enum | LEXICAL VECTOR HYBRID GRAPH_HYBRID |
| reranker_ref | string | опциональный кандидат |
| graph_hops | uint | глубина |
| fusion_policy | string | правило |
| pipeline_digest | hex64 | версия |

**Источники:** вход предыдущих подблоков, requirement store, CMP-02 policy, KB CMP-14, профили CMP-15, разрешённые CMP-04/07/08/09 capabilities; локальные значения PipelineComposer. **Постоянные:** ALG04, schema enum, RetrievalBudget bounds. **Условно-постоянные:** requirement revision, KB, policy, profile, limits. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** FeasiblePipelines → 12.05. Ошибка → DomainError, не утверждать версию. Аудит без текста и закрытых IDs.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["CandidateSpace"] --> B["PipelineComposer"]
 B -->|"Проверка"| C["CMP-08/09 capabilities, profile registry"]
 C -->|"Scoped result"| B
 B -->|"FeasiblePipelines"| D["12.05"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class PipelineComposer {
  +execute(CandidateSpace input) TypedResult
 }
 class CandidateSpace {
  +validate() bool
 }
 class FeasiblePipelines {
  +validate() bool
 }
 PipelineComposer ..> CandidateSpace
 PipelineComposer ..> FeasiblePipelines
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as PipelineComposer
 participant C as CMP-08/09 capabilities, profile registry
 participant D as 12.05
 A->>B: CandidateSpace
 B->>C: Собрать DAG поиска и проверки доказательств
 C-->>B: scoped result
 B->>B: Проверить режим, fusion и graph binding
 B->>B: Проверить reranker и ACL для каждой стадии
 alt checks pass
  B-->>D: FeasiblePipelines
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Все операции поддержаны
 Received --> Rejected: input failure
 Checked --> Processed: Зависимости совместимы
 Checked --> Rejected: operation failure
 Processed --> Ready: Ни одна стадия не расширяет scope
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** Pipeline=(retrieval,fusion,graph expansion,rerank,packing), только нужные стадии. O(K·F) проектная проверка.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Собрать DAG поиска и проверки доказательств"]
 A --> Q{"Все операции поддержаны?"}
 Q -->|Да| B["Проверить режим, fusion и graph binding"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Зависимости совместимы?"}
 W -->|Да| C["Проверить reranker и ACL для каждой стадии"]
 W -->|Нет| X
 C --> R{"Ни одна стадия не расширяет scope?"}
 R -->|Да| O["FeasiblePipelines"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Собрать DAG поиска и проверки доказательств
require(Все операции поддержаны)
Проверить режим, fusion и graph binding
require(Зависимости совместимы)
Проверить reranker и ACL для каждой стадии
require(Ни одна стадия не расширяет scope)
return validate_output(FeasiblePipelines)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** BM25 требует реально готовой лексической проекции. Cross-encoder rerank только экспериментальный, не часть публичного RAGProfileVersion; для production нужен approved binding и поддержка CMP-09.

**7. Источник:** Nogueira, Cho 2019; Edge et al. 2024; Cormack et al. 2009. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| RAG-04-T1 | LEXICAL без проекции → исключить | NOT_RUN |
| RAG-04-T2 | GRAPH_HYBRID без graph → исключить | NOT_RUN |
| RAG-04-T3 | reranker с external API → DENIED | NOT_RUN |
| RAG-04-T4 | scope расширяется → DENIED | NOT_RUN |
| RAG-04-T5 | валидный DAG → FeasiblePipelines | NOT_RUN |

#### CMP-12.05 — Бюджет ресурсов и справедливость эксперимента / ALINA-CMP12-ALG05

**1. Назначение:** Бюджет ресурсов и справедливость эксперимента. Владелец CMP-12, трасса TZ-M09/TZ-T09/T10/T15, ADR-FTH-005/006/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| FeasiblePipelines | Policy, requirement, DEV digest, pinned profile, deadline | FrozenExperiment → 12.06 | Resource profile, monotonic clock |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| top_k | uint | 1..10 MVP |
| max_hops | uint | 0..2 MVP |
| max_context_tokens | uint | 1..2048 MVP |
| timeout_ms | uint | 1..180000 |
| trial_count | uint | квота |
| hardware_profile | string | стенд |

**Источники:** вход предыдущих подблоков, requirement store, CMP-02 policy, KB CMP-14, профили CMP-15, разрешённые CMP-04/07/08/09 capabilities; локальные значения ExperimentBudgetGate. **Постоянные:** ALG05, schema enum, RetrievalBudget bounds. **Условно-постоянные:** requirement revision, KB, policy, profile, limits. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** FrozenExperiment → 12.06. Ошибка → DomainError, не утверждать версию. Аудит без текста и закрытых IDs.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["FeasiblePipelines"] --> B["ExperimentBudgetGate"]
 B -->|"Проверка"| C["Resource profile, monotonic clock"]
 C -->|"Scoped result"| B
 B -->|"FrozenExperiment"| D["12.06"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ExperimentBudgetGate {
  +execute(FeasiblePipelines input) TypedResult
 }
 class FeasiblePipelines {
  +validate() bool
 }
 class FrozenExperiment {
  +validate() bool
 }
 ExperimentBudgetGate ..> FeasiblePipelines
 ExperimentBudgetGate ..> FrozenExperiment
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as ExperimentBudgetGate
 participant C as Resource profile, monotonic clock
 participant D as 12.06
 A->>B: FeasiblePipelines
 B->>C: Сузить профиль до MVP границ
 C-->>B: scoped result
 B->>B: Закрепить одинаковые условия сравнения
 B->>B: Зафиксировать лимит trials и измерения
 alt checks pass
  B-->>D: FrozenExperiment
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Все кандидаты укладываются
 Received --> Rejected: input failure
 Checked --> Processed: Модель, corpus и hardware согласованы
 Checked --> Rejected: operation failure
 Processed --> Ready: Бюджет утверждён
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** b_eff=min(profile,request_cap,policy) покомпонентно; total trials≤K·D·R, где D задачи, R повторы. T_total=ΣT_trial.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Сузить профиль до MVP границ"]
 A --> Q{"Все кандидаты укладываются?"}
 Q -->|Да| B["Закрепить одинаковые условия сравнения"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Модель, corpus и hardware согласованы?"}
 W -->|Да| C["Зафиксировать лимит trials и измерения"]
 W -->|Нет| X
 C --> R{"Бюджет утверждён?"}
 R -->|Да| O["FrozenExperiment"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Сузить профиль до MVP границ
require(Все кандидаты укладываются)
Закрепить одинаковые условия сравнения
require(Модель, corpus и hardware согласованы)
Зафиксировать лимит trials и измерения
require(Бюджет утверждён)
return validate_output(FrozenExperiment)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** RAGProfileVersion допускает hops≤10, top_k≤100 и неограниченный сверху max_context_tokens; MVP обязателен строгий subset. Если сравниваются разные encoder, фиксируются как исследуемый фактор, остальное контролируется.

**7. Источник:** Thakur et al. 2021; TZ-M15. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| RAG-05-T1 | hops=3 для MVP → INVALID | NOT_RUN |
| RAG-05-T2 | top_k=11 → INVALID | NOT_RUN |
| RAG-05-T3 | разный corpus → INVALID comparison | NOT_RUN |
| RAG-05-T4 | нет timeout → BLOCKED | NOT_RUN |
| RAG-05-T5 | валидный experiment → FrozenExperiment | NOT_RUN |

#### CMP-12.06 — Исполнение экспериментов и сбор измерений / ALINA-CMP12-ALG06

**1. Назначение:** Исполнение экспериментов и сбор измерений. Владелец CMP-12, трасса TZ-M09/TZ-T09/T10/T15, ADR-FTH-005/006/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| FrozenExperiment | Policy, requirement, DEV digest, pinned profile, deadline | TrialLedger → 12.07 | Local isolated runner, CMP-08/09 adapters |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| trial_id | string | ключ |
| candidate_digest | hex64 | вариант |
| case_id | string | DEV пример |
| result | record | выдача |
| latency_ms | uint | время |
| resource_usage | record | ресурсы |

**Источники:** вход предыдущих подблоков, requirement store, CMP-02 policy, KB CMP-14, профили CMP-15, разрешённые CMP-04/07/08/09 capabilities; локальные значения ExperimentRunner. **Постоянные:** ALG06, schema enum, RetrievalBudget bounds. **Условно-постоянные:** requirement revision, KB, policy, profile, limits. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** TrialLedger → 12.07. Ошибка → DomainError, не утверждать версию. Аудит без текста и закрытых IDs.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["FrozenExperiment"] --> B["ExperimentRunner"]
 B -->|"Проверка"| C["Local isolated runner, CMP-08/09 adapters"]
 C -->|"Scoped result"| B
 B -->|"TrialLedger"| D["12.07"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ExperimentRunner {
  +execute(FrozenExperiment input) TypedResult
 }
 class FrozenExperiment {
  +validate() bool
 }
 class TrialLedger {
  +validate() bool
 }
 ExperimentRunner ..> FrozenExperiment
 ExperimentRunner ..> TrialLedger
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as ExperimentRunner
 participant C as Local isolated runner, CMP-08/09 adapters
 participant D as 12.07
 A->>B: FrozenExperiment
 B->>C: Выполнить каждый разрешённый trial по фиксированному manifest
 C-->>B: scoped result
 B->>B: Сохранить все outcomes, включая ошибки
 B->>B: Проверить receipts и одинаковые условия
 alt checks pass
  B-->>D: TrialLedger
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Run bounded и isolated
 Received --> Rejected: input failure
 Checked --> Processed: Ledger полный
 Checked --> Rejected: operation failure
 Processed --> Ready: Набор измерений пригоден для сравнения
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** T=Σ_{c,q,r} T(c,q,r), memory per trial измеряется. Не удалять неудачные runs, timeout входит в denominator.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Выполнить каждый разрешённый trial по фиксированному manifest"]
 A --> Q{"Run bounded и isolated?"}
 Q -->|Да| B["Сохранить все outcomes, включая ошибки"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Ledger полный?"}
 W -->|Да| C["Проверить receipts и одинаковые условия"]
 W -->|Нет| X
 C --> R{"Набор измерений пригоден для сравнения?"}
 R -->|Да| O["TrialLedger"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Выполнить каждый разрешённый trial по фиксированному manifest
require(Run bounded и isolated)
Сохранить все outcomes, включая ошибки
require(Ledger полный)
Проверить receipts и одинаковые условия
require(Набор измерений пригоден для сравнения)
return validate_output(TrialLedger)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** Использовать локальные DEV fixtures, без production side effects. Не генерировать фиктивные метрики. Если runtime отсутствует, сохранить дизайн без заявления о победителе, status REVIEW_REQUIRED либо error согласно gate.

**7. Источник:** Thakur et al. 2021; Es et al. 2023. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| RAG-06-T1 | timeout → зафиксирован failure | NOT_RUN |
| RAG-06-T2 | неполный ledger → REVIEW_REQUIRED | NOT_RUN |
| RAG-06-T3 | неравный budget → invalidate | NOT_RUN |
| RAG-06-T4 | отзыв → DENIED | NOT_RUN |
| RAG-06-T5 | полные trials → TrialLedger | NOT_RUN |

#### CMP-12.07 — Оценка качества, скорости и стоимости / ALINA-CMP12-ALG07

**1. Назначение:** Оценка качества, скорости и стоимости. Владелец CMP-12, трасса TZ-M09/TZ-T09/T10/T15, ADR-FTH-005/006/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| TrialLedger | Policy, requirement, DEV digest, pinned profile, deadline | CandidateScores → 12.08 | Metric engine, independent DEV labels |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| gold | set | разметка |
| retrieved | list | ответ поиска |
| recall | float | полнота |
| ndcg | float | ранжирование |
| p95_ms | float | задержка |
| cost | record | расход |

**Источники:** вход предыдущих подблоков, requirement store, CMP-02 policy, KB CMP-14, профили CMP-15, разрешённые CMP-04/07/08/09 capabilities; локальные значения MetricEvaluator. **Постоянные:** ALG07, schema enum, RetrievalBudget bounds. **Условно-постоянные:** requirement revision, KB, policy, profile, limits. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** CandidateScores → 12.08. Ошибка → DomainError, не утверждать версию. Аудит без текста и закрытых IDs.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["TrialLedger"] --> B["MetricEvaluator"]
 B -->|"Проверка"| C["Metric engine, independent DEV labels"]
 C -->|"Scoped result"| B
 B -->|"CandidateScores"| D["12.08"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class MetricEvaluator {
  +execute(TrialLedger input) TypedResult
 }
 class TrialLedger {
  +validate() bool
 }
 class CandidateScores {
  +validate() bool
 }
 MetricEvaluator ..> TrialLedger
 MetricEvaluator ..> CandidateScores
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as MetricEvaluator
 participant C as Metric engine, independent DEV labels
 participant D as 12.08
 A->>B: TrialLedger
 B->>C: Вычислить retrieval metrics по DEV разметке
 C-->>B: scoped result
 B->>B: Оценить безопасность, качество оснований и ресурсы
 B->>B: Сформировать сравнительный отчёт
 alt checks pass
  B-->>D: CandidateScores
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Denominators и N/A обработаны
 Received --> Rejected: input failure
 Checked --> Processed: Критические дефекты учтены
 Checked --> Rejected: operation failure
 Processed --> Ready: Метрики сопоставимы
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** Recall@k=|R∩G|/|G|, Precision@k=|R∩G|/|R|, nDCG=DCG/IDCG; p95 по заранее заданному quantile; local cost=CPU/GPU time·rate + storage allocation, rates OPEN.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Вычислить retrieval metrics по DEV разметке"]
 A --> Q{"Denominators и N/A обработаны?"}
 Q -->|Да| B["Оценить безопасность, качество оснований и ресурсы"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Критические дефекты учтены?"}
 W -->|Да| C["Сформировать сравнительный отчёт"]
 W -->|Нет| X
 C --> R{"Метрики сопоставимы?"}
 R -->|Да| O["CandidateScores"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Вычислить retrieval metrics по DEV разметке
require(Denominators и N/A обработаны)
Оценить безопасность, качество оснований и ресурсы
require(Критические дефекты учтены)
Сформировать сравнительный отчёт
require(Метрики сопоставимы)
return validate_output(CandidateScores)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** RAGAS — вспомогательная оценка автоматическим судьёй, не заменяет независимую проверку. Faithfulness требует разбора утверждений, LLM judge локальный и проверенный. Не сравнивать N/A как ноль.

**7. Источник:** Es, James, Espinosa-Anke, Schockaert 2023; Thakur et al. 2021. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| RAG-07-T1 | gold empty → N/A recall | NOT_RUN |
| RAG-07-T2 | timeout включён в failure rate | NOT_RUN |
| RAG-07-T3 | cross-tenant leak → hard fail | NOT_RUN |
| RAG-07-T4 | fixture scores → точные формулы | NOT_RUN |
| RAG-07-T5 | валидные метрики → CandidateScores | NOT_RUN |

#### CMP-12.08 — Выбор кандидата и визуальный конструктор / ALINA-CMP12-ALG08

**1. Назначение:** Выбор кандидата и визуальный конструктор. Владелец CMP-12, трасса TZ-M09/TZ-T09/T10/T15, ADR-FTH-005/006/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| CandidateScores | Policy, requirement, DEV digest, pinned profile, deadline | SelectedRagProfile → 12.09 | Selection policy, CMP-16 project UI |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| hard_pass | bool | допуск |
| candidate_id | string | вариант |
| utility | float | оценка |
| pareto_front | set | недоминируемые |
| selection_receipt | string | обоснование |

**Источники:** вход предыдущих подблоков, requirement store, CMP-02 policy, KB CMP-14, профили CMP-15, разрешённые CMP-04/07/08/09 capabilities; локальные значения RagSelectionGate. **Постоянные:** ALG08, schema enum, RetrievalBudget bounds. **Условно-постоянные:** requirement revision, KB, policy, profile, limits. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** SelectedRagProfile → 12.09. Ошибка → DomainError, не утверждать версию. Аудит без текста и закрытых IDs.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["CandidateScores"] --> B["RagSelectionGate"]
 B -->|"Проверка"| C["Selection policy, CMP-16 project UI"]
 C -->|"Scoped result"| B
 B -->|"SelectedRagProfile"| D["12.09"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class RagSelectionGate {
  +execute(CandidateScores input) TypedResult
 }
 class CandidateScores {
  +validate() bool
 }
 class SelectedRagProfile {
  +validate() bool
 }
 RagSelectionGate ..> CandidateScores
 RagSelectionGate ..> SelectedRagProfile
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as RagSelectionGate
 participant C as Selection policy, CMP-16 project UI
 participant D as 12.09
 A->>B: CandidateScores
 B->>C: Отсеять критические дефекты
 C-->>B: scoped result
 B->>B: Сравнить Pareto и утверждённое правило выбора
 B->>B: Зафиксировать выбранный вариант и обоснование
 alt checks pass
  B-->>D: SelectedRagProfile
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Есть hard-pass варианты
 Received --> Rejected: input failure
 Checked --> Processed: Правило не менялось после trials
 Checked --> Rejected: operation failure
 Processed --> Ready: Выбор прослеживаем
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** c*=argmax J(c) среди hard-pass; J=Σ w_i·normalized_metric_i при утверждённых весах, иначе Pareto и авторизованный выбор. O(K²·M) naive dominance.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Отсеять критические дефекты"]
 A --> Q{"Есть hard-pass варианты?"}
 Q -->|Да| B["Сравнить Pareto и утверждённое правило выбора"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Правило не менялось после trials?"}
 W -->|Да| C["Зафиксировать выбранный вариант и обоснование"]
 W -->|Нет| X
 C --> R{"Выбор прослеживаем?"}
 R -->|Да| O["SelectedRagProfile"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Отсеять критические дефекты
require(Есть hard-pass варианты)
Сравнить Pareto и утверждённое правило выбора
require(Правило не менялось после trials)
Зафиксировать выбранный вариант и обоснование
require(Выбор прослеживаем)
return validate_output(SelectedRagProfile)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** Визуальный UI позволяет сравнить, но не менять критерии задним числом. Отдельные UI endpoints требуют ADR. Если ни один вариант не проходит, REVIEW_REQUIRED, не утверждать лучший из плохих.

**7. Источник:** NIST AI 600-1 MEASURE; проектное правило multi-objective. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| RAG-08-T1 | все hard fail → REVIEW_REQUIRED | NOT_RUN |
| RAG-08-T2 | изменение веса после trial → INVALID | NOT_RUN |
| RAG-08-T3 | tie → pinned rule | NOT_RUN |
| RAG-08-T4 | неразрешённый UI edit → DENIED | NOT_RUN |
| RAG-08-T5 | валидный выбор → SelectedRagProfile | NOT_RUN |

#### CMP-12.09 — Фиксация RAG-профиля и handoff CMP-13 / ALINA-CMP12-ALG09

**1. Назначение:** Фиксация RAG-профиля и handoff CMP-13. Владелец CMP-12, трасса TZ-M09/TZ-T09/T10/T15, ADR-FTH-005/006/011.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| SelectedRagProfile | Policy, requirement, DEV digest, pinned profile, deadline | CMP12Result → CMP-13 Quality Validator | ProfileStore, CMP-02 Policy, CMP-17 Audit |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| profile_id | string | ID |
| version | string | версия |
| status | enum | CANDIDATE |
| candidate_sha256 | hex64 | внутренний digest |
| policy_revision | string | версия политики |
| receipt | record | квитанция |

**Источники:** вход предыдущих подблоков, requirement store, CMP-02 policy, KB CMP-14, профили CMP-15, разрешённые CMP-04/07/08/09 capabilities; локальные значения RagProfileCommitGate. **Постоянные:** ALG09, schema enum, RetrievalBudget bounds. **Условно-постоянные:** requirement revision, KB, policy, profile, limits. **Оперативные:** значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** CMP12Result → CMP-13 Quality Validator. Ошибка → DomainError, не утверждать версию. Аудит без текста и закрытых IDs.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["SelectedRagProfile"] --> B["RagProfileCommitGate"]
 B -->|"Проверка"| C["ProfileStore, CMP-02 Policy, CMP-17 Audit"]
 C -->|"Scoped result"| B
 B -->|"CMP12Result"| D["CMP-13 Quality Validator"]
 B -->|"DomainError"| E["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class RagProfileCommitGate {
  +execute(SelectedRagProfile input) TypedResult
 }
 class SelectedRagProfile {
  +validate() bool
 }
 class CMP12Result {
  +validate() bool
 }
 RagProfileCommitGate ..> SelectedRagProfile
 RagProfileCommitGate ..> CMP12Result
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as RagProfileCommitGate
 participant C as ProfileStore, CMP-02 Policy, CMP-17 Audit
 participant D as CMP-13 Quality Validator
 A->>B: SelectedRagProfile
 B->>C: Валидировать RAGProfileVersion и внутренний manifest
 C-->>B: scoped result
 B->>B: Повторно проверить мандат и зависимости
 B->>B: Атомарно сохранить CANDIDATE и handoff receipt
 alt checks pass
  B-->>D: CMP12Result
 else check fails
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Поля и digest согласованы
 Received --> Rejected: input failure
 Checked --> Processed: Epoch и KB актуальны
 Checked --> Rejected: operation failure
 Processed --> Ready: Commit подтверждён
 Processed --> Rejected: gate failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** digest=SHA256(canonical(profile DTO,dependency bindings,experiment manifest,criteria,ledger digest)); publish_candidate=valid∧current_policy∧receipt. O(B).

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Валидировать RAGProfileVersion и внутренний manifest"]
 A --> Q{"Поля и digest согласованы?"}
 Q -->|Да| B["Повторно проверить мандат и зависимости"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Epoch и KB актуальны?"}
 W -->|Да| C["Атомарно сохранить CANDIDATE и handoff receipt"]
 W -->|Нет| X
 C --> R{"Commit подтверждён?"}
 R -->|Да| O["CMP12Result"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Валидировать RAGProfileVersion и внутренний manifest
require(Поля и digest согласованы)
Повторно проверить мандат и зависимости
require(Epoch и KB актуальны)
Атомарно сохранить CANDIDATE и handoff receipt
require(Commit подтверждён)
return validate_output(CMP12Result)
on failure: discard staging; return typed error
```

**6. Выбор и альтернативы:** RAGProfileVersion не содержит digest и дополнительных параметров; защищённая запись ProfileStore обязательна. status явно CANDIDATE, несмотря на необязательность поля schema. CMP-13 получает точный digest и sealed TEST reference только через независимую роль.

**7. Источник:** W3C PROV-DM §5.1; NIST AI 600-1. См. библиографию ниже. Численные ограничения проекта не являются утверждениями авторов.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| RAG-09-T1 | попытка APPROVED → INVALID | NOT_RUN |
| RAG-09-T2 | подмена candidate → CONFLICT | NOT_RUN |
| RAG-09-T3 | отзыв перед commit → DENIED | NOT_RUN |
| RAG-09-T4 | сбой receipt → BLOCKED | NOT_RUN |
| RAG-09-T5 | валидный профиль → CMP12Result CANDIDATE | NOT_RUN |

### CMP-12 — информационная модель, эксперимент и интерфейс

<details>
<summary><strong>ERD — профили и воспроизводимые эксперименты</strong> — раскрыть схему</summary>

```mermaid
erDiagram
 KB_VERSION ||--o{ RAG_PROFILE : binds
 RAG_PROFILE ||--o{ EXPERIMENT_MANIFEST : describes
 EXPERIMENT_MANIFEST ||--o{ TRIAL : records
 DEV_SPLIT ||--o{ EXPERIMENT_MANIFEST : uses
 RAG_PROFILE ||--o{ EVALUATION_RECEIPT : evaluates
 KB_VERSION {
 string tenant_id PK
 string kb_id PK
 string version PK
 }
 RAG_PROFILE {
 string tenant_id PK
 string profile_id PK
 string version PK
 string candidate_digest
 string status
 }
 EXPERIMENT_MANIFEST {
 string tenant_id PK
 string experiment_id PK
 string profile_id FK
 string dev_digest FK
 string criterion_digest
 }
 TRIAL {
 string tenant_id PK
 string experiment_id PK
 string trial_id PK
 string outcome_digest
 }
 DEV_SPLIT {
 string tenant_id PK
 string digest PK
 }
 EVALUATION_RECEIPT {
 string tenant_id PK
 string receipt_id PK
 string profile_id FK
 string version FK
 }
```

</details>


| Порт | Вход | Выход | Правило |
|---|---|---|---|
| propose_rag | CMP12Request | CMP12Result | ctx, requirement_id, kb, dev_split_sha256 |
| profile | immutable candidate receipt | RAGProfileVersion | profile_id, version, kb_id, kb_version, mode, hops, top_k, max_context_tokens, policy_revision, status CANDIDATE |
| handoff | internal candidate digest | CMP-13 | exact manifest, independent sealed TEST reference |
| error | typed failure | DomainError | trace_id, code |

**Алгоритм контролируемого эксперимента:**

```text
freeze(DEV, criteria, profiles, model_bindings, hardware, budgets)
for candidate in bounded_candidates:
    require(security_and_compatibility(candidate))
    for case in permitted_DEV:
        for repeat in fixed_repeats:
            check_deadline_and_policy()
            reserve_trial()
            outcome = execute_isolated(candidate, case)
            persist_outcome_including_failure(outcome)
scores = evaluate_all_trials(ledger, frozen_criteria)
selected = select_only_hard_pass(scores, frozen_rule)
commit_candidate(selected, manifest_digest, receipt)
```

<details>
<summary><strong>Цикл эксперимента</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A([Начало]) --> B["Freeze manifest"]
 B --> C{"Есть кандидат?"}
 C -->|Да| D{"Есть DEV trial?"}
 D -->|Да| E["Проверка квоты и политики"]
 E --> F{"Допустимо?"}
 F -->|Да| G["Run trial"]
 G --> H["Записать outcome включая failure"]
 H --> D
 F -->|Нет| X["Typed error / incomplete"]
 D -->|Нет| C
 C -->|Нет| I["Evaluate all runs"]
 I --> J{"Hard-pass exists?"}
 J -->|Да| K["Select candidate"]
 J -->|Нет| X
 K & X --> L([Конец])
```

</details>


**Визуальный конструктор RAG Studio (проект сайта, не реализация):**

<details>
<summary><strong>Навигация RAG Studio</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["Каталог профилей"] --> B["Конструктор pipeline"]
 B --> C["Segmentation and encoder"]
 B --> D["Retrieval and rerank"]
 C & D --> E["Budget and access"]
 E --> F["DEV test"]
 F --> G["Compare results"]
 G --> H["Save CANDIDATE"]
 H --> I["CMP-13 evaluation"]
```

</details>


| Экран | Содержание | Ограничения |
|---|---|---|
| Каталог | KB, версия, режим, статус, автор | только разрешённые записи |
| Pipeline | визуальные узлы chunk, embed, retrieval, fusion, graph, rerank, evidence packing | только поддержанные capabilities, недоступные помечены |
| Настройки | top_k, hops, токены, deadline, model revision | серверная проверка MVP bounds |
| DEV Lab | выбранный split, фиксированные критерии, список runs | TEST недоступен |
| Сравнение | Recall, Precision, nDCG, groundedness, p95, ресурсы, failures | не показывать вымышленные значения |
| Версия | digest, dependencies, ADR, CANDIDATE | отправка на независимую оценку, не approve |

UI адаптивный, доступный с клавиатуры, статусы сопровождаются текстом, ошибки привязаны к полям. Изменения pipeline не должны автоматически запускать дорогие trials. UI endpoints и разрешения требуют отдельного контракта, CMP12Request не расширяется.

**Критерии:** security gates обязательны; cross-tenant leak=0, fabricated evidence=0 для negative fixtures. Recall/Precision/nDCG/MRR на независимых DEV labels, отдельно faithfulness/groundedness. При отсутствии gold N/A, не ноль. Сохранять denominator, sample size, uncertainty, timeout/failure rate. p95 по заранее заданному правилу, hardware и model digests фиксированы. Cost в локальном режиме — учёт времени CPU/GPU и выделенного storage, тарифы и пороги OPEN. Pareto сравнение не заменяет утверждённые веса. 45 оракулов NOT_RUN.

**Библиография:**
- Nandan Thakur, Nils Reimers, Andreas Rücklé, Abhishek Srivastava, Iryna Gurevych. *BEIR: A Heterogenous Benchmark for Zero-shot Evaluation of Information Retrieval Models*, 2021, [arXiv:2104.08663](https://arxiv.org/abs/2104.08663), §3–4. Сравнение retrieval методов на наборах задач, не готовый корпус ALINA.
- Shahul Es, Jithin James, Luis Espinosa-Anke, Steven Schockaert. *RAGAS: Automated Evaluation of Retrieval Augmented Generation*, 2023, [arXiv:2309.15217](https://arxiv.org/abs/2309.15217), раздел метрик. Автоматизированное оценивание, не замена независимому эксперту.
- Rodrigo Nogueira, Kyunghyun Cho. *Passage Re-ranking with BERT*, 2019, [arXiv:1901.04085](https://arxiv.org/abs/1901.04085), §2. Cross-encoder как кандидат reranking.
- Patrick Lewis и соавторы, *Retrieval-Augmented Generation*, NeurIPS 2020, [§2](https://proceedings.nips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html). Полный состав авторов см. CMP-07.
- Darren Edge и соавторы, *From Local to Global*, 2024, [arXiv:2404.16130](https://arxiv.org/abs/2404.16130), §3. Полный состав авторов см. CMP-06.
- Gordon V. Cormack, Charles L. A. Clarke, Stefan Büttcher, *Reciprocal Rank Fusion*, SIGIR 2009, [DOI](https://doi.org/10.1145/1571941.1572114).
- NIST AI 600-1, [MEASURE](https://doi.org/10.6028/NIST.AI.600-1); W3C PROV-DM, Luc Moreau, Paolo Missier (ред.), [§5.1–5.2](https://www.w3.org/TR/prov-dm/).

**Открытые решения:** independent split receipt и критерии, параметры encoder/chunk/reranker и их доступные проекции, profile binding, cost rates, UI API, policy fence, canonical digest. Формальное соответствие ГОСТ Р 59795-2021 и ГОСТ 19.701-90 не подтверждено независимой экспертизой. Реализация, CI и квалификация NOT_RUN / NOT_QUALIFIED.

## CMP-13 — Quality Validator (MVP)
**Трасса:** TZ-M05, TZ-M10, TZ-M11, TZ-M15 → TZ-T05, TZ-T10, TZ-T11, TZ-T15; ADR-FTH-006, ADR-FTH-009; источники: [PROV](https://www.w3.org/TR/prov-dm/#term-Derivation), [NIST](https://doi.org/10.6028/NIST.AI.600-1). Контракт: `CMP13Request` / `CMP13Result`.

### DFD
```mermaid
flowchart TD
  A["Agent / RAG Designer"] -->|"candidate + sealed TEST"| C["CMP-13 Quality Validator"]
  C -->|"compare source bytes, locators, benchmark and critical defects"| X["CitationVerifier"]
  X -->|"bounded result"| C
  C -->|"bind review receipt to exact candidate and policy"| D[("ReviewStore")]
  D -->|"receipt_id"| C
  C -->|"ReviewDecision or DomainError"| A
```
### UML class (проектный интерфейс)
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class QualityValidatorService {
  +evaluate(CMP13Request request) CMP13Result
 }
 class CitationVerifier {
  +applyAuthorized()
 }
 class ReviewStore {
  +readScoped()
  +persistReceipt()
 }
 QualityValidatorService --> CitationVerifier : invokes
 QualityValidatorService --> ReviewStore : scoped persistence
 QualityValidatorService ..> CMP13Request
 QualityValidatorService ..> CMP13Result
```

</details>
### UML sequence
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Agent / RAG Designer
 participant C as CMP-13
 participant P as Policy and Audit
 participant X as CitationVerifier
 participant D as ReviewStore
 A->>C: evaluate request
 C->>P: verify authority and epoch
 alt denied or stale
  C-->>A: typed error, redacted trace
 else permitted
  C->>X: check reviewer mandate and separation from author
  X-->>C: compare source bytes, locators, benchmark and critical defects
  C->>P: recheck dependencies and receipt
  alt gate fails
   C-->>A: BLOCKED or REVIEW_REQUIRED
  else gate passes
   C->>D: bind review receipt to exact candidate and policy
   D-->>C: durable result or receipt
   C-->>A: ReviewDecision
  end
 end
```

</details>
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + receipt_id`; основная идентичность: `receipt_id`. Логические PK/FK/кардинальности: EvaluationReceipt:(tenant,receipt_id) references candidate digest, split and criterion digests; reviewer≠author.
- Алгоритм: check reviewer mandate and separation from author → compare source bytes, locators, benchmark and critical defects → bind review receipt to exact candidate and policy.
- Расчёт: pass iff all mandatory gates pass, critical_defects=0 and reviewer independent. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: unsupported claim or self-review → REJECTED/REVIEW_REQUIRED.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `ReviewDecision`, привязанный к `receipt_id`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T05, TZ-T10, TZ-T11, TZ-T15; runtime NOT_RUN.

### CMP-13 — детализация 13.01–13.09 (09.12.2026)

**Статус:** DESIGN / REVIEW_REQUIRED. TZ-M05/M10/M11/M15 → TZ-T05/T10/T11/T15, ADR-FTH-006/009. Независимая оценка точной версии кандидата, включая [ALINA-FATHER-SYSTEM-001](ALINA_FATHER_SYSTEM_PROMPT_v0.1.md). CMP13Request содержит ctx, candidate_sha256, sealed_test_handle, criterion_sha256. CMP13Result возвращает EvaluationReceipt, а не утверждает эксплуатационную конфигурацию. Оценивание отделено от проектирования, DEV и sealed TEST разделены.

<details>
<summary><strong>Структурная схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["Candidate digest"] --> B["13.01 Reviewer"]
 B --> C["13.02 Freeze"]
 C --> D["13.03 Sealed TEST"]
 D --> E["13.04 Test runner"]
 E --> F["13.05 Citation check"]
 F --> G["13.06 Metrics"]
 G --> H["13.07 Security"]
 H --> I["13.08 Decision"]
 I --> J["13.09 Receipt"]
 J --> K["CMP-15 / authorized lifecycle"]
 B & C & D & E & F & G & H & I & J --> X["DomainError"]
```

</details>


**Общие условия:** внутренние DTO несут tenant, principal, purpose, candidate digest, split/criterion digest, policy revision, revocation epoch, deadline, trace_id. Никаких внешних API, доступ автора к sealed TEST запрещён. Неполные обязательные испытания исключают APPROVED. При дефекте качества продолжать разрешённый сбор отрицательного evidence в пределах бюджета, не подменять отсутствие результата успехом.

#### CMP-13.01 — Авторизация независимого эксперта / ALINA-CMP13-ALG01

**1. Назначение:** Авторизация независимого эксперта. Владелец CMP-13, трасса TZ-M05/M10/M11/M15, TZ-T05/T10/T11/T15.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| CMP13Request | Policy, frozen candidate, sealed TEST, frozen criteria, deadline | AuthorizedReview → 13.02 | CMP-02 Policy, CandidateStore |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| reviewer_id | string | ctx principal |
| author_id | string | каноничный автор |
| candidate_sha256 | hex64 | кандидат |
| epoch | uint | отзыв |

**Источники:** вход предыдущих подблоков, CMP-02, registry кандидатов, независимый DatasetRegistry, CriterionStore и ledger; вычисления ReviewerGate. **Постоянные:** ALG01, schema enum, правило независимости. **Условно-постоянные:** frozen snapshot, критерии, policy, budget. **Оперативные:** локальные значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** AuthorizedReview → 13.02. Ошибка доступа → DomainError, недостаточность evidence → REVIEW_REQUIRED, доказанный дефект → REJECTED при формировании допустимой квитанции. Отрицательные результаты сохраняются, но закрытый TEST не раскрывается.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["CMP13Request"] --> B["ReviewerGate"]
 B -->|"Проверка"| C["CMP-02 Policy, CandidateStore"]
 C -->|"Scoped result"| B
 B -->|"AuthorizedReview"| D["13.02"]
 B -->|"Typed error or deficit"| E["Control gate"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ReviewerGate {
  +execute(CMP13Request input) TypedResult
 }
 class CMP13Request {
  +validate() bool
 }
 class AuthorizedReview {
  +validate() bool
 }
 ReviewerGate ..> CMP13Request
 ReviewerGate ..> AuthorizedReview
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as ReviewerGate
 participant C as CMP-02 Policy, CandidateStore
 participant D as 13.02
 A->>B: CMP13Request
 B->>C: Разрешить мандат и авторство
 C-->>B: scoped result
 B->>B: Проверить tenant purpose и epoch
 B->>B: Зафиксировать попытку оценки
 alt checks pass
  B-->>D: AuthorizedReview
 else check fails
  B-->>A: typed error or recorded deficit
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Эксперт независим
 Received --> Rejected: input failure
 Checked --> Processed: Доступ актуален
 Checked --> Review: incomplete
 Processed --> Ready: Мандат подтверждён
 Processed --> Rejected: critical failure
 Ready --> [*]
 Review --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** allow=authorized∧reviewer≠author∧independent_role∧current_epoch. O(1) индексированных проверок.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Разрешить мандат и авторство"]
 A --> Q{"Эксперт независим?"}
 Q -->|Да| B["Проверить tenant purpose и epoch"]
 Q -->|Нет| X["Record deficit or typed error"]
 B --> W{"Доступ актуален?"}
 W -->|Да| C["Зафиксировать попытку оценки"]
 W -->|Нет| X
 C --> R{"Мандат подтверждён?"}
 R -->|Да| O["AuthorizedReview"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Разрешить мандат и авторство
require_or_record(Эксперт независим)
Проверить tenant purpose и epoch
require_or_record(Доступ актуален)
Зафиксировать попытку оценки
require_or_record(Мандат подтверждён)
return validate_output(AuthorizedReview)
on access failure: return typed error without protected content
on quality deficit: record evidence and pass to decision gate
```

**6. Выбор и альтернативы:** Одного различия ID недостаточно: проверить роль и отсутствие конфликта авторства по реестру. Модель не эксперт.

**7. Источник:** NIST AI 600-1 MEASURE. См. библиографию ниже.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| QV-01-T1 | самооценка → DENIED | NOT_RUN |
| QV-01-T2 | чужой tenant → DENIED | NOT_RUN |
| QV-01-T3 | отозванный мандат → DENIED | NOT_RUN |
| QV-01-T4 | неизвестный автор → BLOCKED | NOT_RUN |
| QV-01-T5 | независимый reviewer → AuthorizedReview | NOT_RUN |

#### CMP-13.02 — Фиксация кандидата и зависимостей / ALINA-CMP13-ALG02

**1. Назначение:** Фиксация кандидата и зависимостей. Владелец CMP-13, трасса TZ-M05/M10/M11/M15, TZ-T05/T10/T11/T15.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| AuthorizedReview | Policy, frozen candidate, sealed TEST, frozen criteria, deadline | PinnedCandidate → 13.03 | CMP-11/12/15 stores, ProvenanceStore |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| candidate_sha256 | hex64 | точный digest |
| manifest | record | конфигурация |
| model_revision | string | версия |
| dependency_digests | set | зависимости |

**Источники:** вход предыдущих подблоков, CMP-02, registry кандидатов, независимый DatasetRegistry, CriterionStore и ledger; вычисления CandidateFreezeGate. **Постоянные:** ALG02, schema enum, правило независимости. **Условно-постоянные:** frozen snapshot, критерии, policy, budget. **Оперативные:** локальные значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** PinnedCandidate → 13.03. Ошибка доступа → DomainError, недостаточность evidence → REVIEW_REQUIRED, доказанный дефект → REJECTED при формировании допустимой квитанции. Отрицательные результаты сохраняются, но закрытый TEST не раскрывается.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["AuthorizedReview"] --> B["CandidateFreezeGate"]
 B -->|"Проверка"| C["CMP-11/12/15 stores, ProvenanceStore"]
 C -->|"Scoped result"| B
 B -->|"PinnedCandidate"| D["13.03"]
 B -->|"Typed error or deficit"| E["Control gate"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class CandidateFreezeGate {
  +execute(AuthorizedReview input) TypedResult
 }
 class AuthorizedReview {
  +validate() bool
 }
 class PinnedCandidate {
  +validate() bool
 }
 CandidateFreezeGate ..> AuthorizedReview
 CandidateFreezeGate ..> PinnedCandidate
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as CandidateFreezeGate
 participant C as CMP-11/12/15 stores, ProvenanceStore
 participant D as 13.03
 A->>B: AuthorizedReview
 B->>C: Получить immutable candidate
 C-->>B: scoped result
 B->>B: Разрешить зависимости и схему
 B->>B: Закрепить snapshot и evidence policy
 alt checks pass
  B-->>D: PinnedCandidate
 else check fails
  B-->>A: typed error or recorded deficit
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Digest совпадает
 Received --> Rejected: input failure
 Checked --> Processed: Все версии доступны
 Checked --> Review: incomplete
 Processed --> Ready: Нет отзыва
 Processed --> Rejected: critical failure
 Ready --> [*]
 Review --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** SHA256(canonical candidate)=requested digest; O(B+S).

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Получить immutable candidate"]
 A --> Q{"Digest совпадает?"}
 Q -->|Да| B["Разрешить зависимости и схему"]
 Q -->|Нет| X["Record deficit or typed error"]
 B --> W{"Все версии доступны?"}
 W -->|Да| C["Закрепить snapshot и evidence policy"]
 W -->|Нет| X
 C --> R{"Нет отзыва?"}
 R -->|Да| O["PinnedCandidate"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Получить immutable candidate
require_or_record(Digest совпадает)
Разрешить зависимости и схему
require_or_record(Все версии доступны)
Закрепить snapshot и evidence policy
require_or_record(Нет отзыва)
return validate_output(PinnedCandidate)
on access failure: return typed error without protected content
on quality deficit: record evidence and pass to decision gate
```

**6. Выбор и альтернативы:** Оценка относится к конкретному кандидату, включая ALINA-FATHER-SYSTEM-001, а не имени версии. Изменение требует новой оценки.

**7. Источник:** Moreau, Missier PROV-DM §5.1. См. библиографию ниже.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| QV-02-T1 | подмена байта → CONFLICT | NOT_RUN |
| QV-02-T2 | mutable tag → BLOCKED | NOT_RUN |
| QV-02-T3 | отозванная зависимость → DENIED | NOT_RUN |
| QV-02-T4 | неизвестный digest → BLOCKED | NOT_RUN |
| QV-02-T5 | валидный candidate → PinnedCandidate | NOT_RUN |

#### CMP-13.03 — Разрешение закрытого TEST и критериев / ALINA-CMP13-ALG03

**1. Назначение:** Разрешение закрытого TEST и критериев. Владелец CMP-13, трасса TZ-M05/M10/M11/M15, TZ-T05/T10/T11/T15.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| PinnedCandidate | Policy, frozen candidate, sealed TEST, frozen criteria, deadline | FrozenQualification → 13.04 | Independent DatasetRegistry, CriterionStore |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| sealed_test_handle | string | непрозрачная ссылка |
| split_sha256 | hex64 | TEST digest |
| criterion_sha256 | hex64 | критерии |
| split_receipt | string | разделение |
| case_count | uint | объём |

**Источники:** вход предыдущих подблоков, CMP-02, registry кандидатов, независимый DatasetRegistry, CriterionStore и ledger; вычисления SealedTestGate. **Постоянные:** ALG03, schema enum, правило независимости. **Условно-постоянные:** frozen snapshot, критерии, policy, budget. **Оперативные:** локальные значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** FrozenQualification → 13.04. Ошибка доступа → DomainError, недостаточность evidence → REVIEW_REQUIRED, доказанный дефект → REJECTED при формировании допустимой квитанции. Отрицательные результаты сохраняются, но закрытый TEST не раскрывается.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["PinnedCandidate"] --> B["SealedTestGate"]
 B -->|"Проверка"| C["Independent DatasetRegistry, CriterionStore"]
 C -->|"Scoped result"| B
 B -->|"FrozenQualification"| D["13.04"]
 B -->|"Typed error or deficit"| E["Control gate"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class SealedTestGate {
  +execute(PinnedCandidate input) TypedResult
 }
 class PinnedCandidate {
  +validate() bool
 }
 class FrozenQualification {
  +validate() bool
 }
 SealedTestGate ..> PinnedCandidate
 SealedTestGate ..> FrozenQualification
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as SealedTestGate
 participant C as Independent DatasetRegistry, CriterionStore
 participant D as 13.04
 A->>B: PinnedCandidate
 B->>C: Разрешить TEST только роли evaluator
 C-->>B: scoped result
 B->>B: Сверить split receipt и отсутствие DEV leakage
 B->>B: Зафиксировать критерии и пороги до run
 alt checks pass
  B-->>D: FrozenQualification
 else check fails
  B-->>A: typed error or recorded deficit
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Handle и scope действуют
 Received --> Rejected: input failure
 Checked --> Processed: Группы независимы
 Checked --> Review: incomplete
 Processed --> Ready: Критерии утверждены
 Processed --> Rejected: critical failure
 Ready --> [*]
 Review --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** DEV_groups∩TEST_groups=∅, O(N) verification inside evaluator. Нулевой TEST не допускает APPROVED.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Разрешить TEST только роли evaluator"]
 A --> Q{"Handle и scope действуют?"}
 Q -->|Да| B["Сверить split receipt и отсутствие DEV leakage"]
 Q -->|Нет| X["Record deficit or typed error"]
 B --> W{"Группы независимы?"}
 W -->|Да| C["Зафиксировать критерии и пороги до run"]
 W -->|Нет| X
 C --> R{"Критерии утверждены?"}
 R -->|Да| O["FrozenQualification"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Разрешить TEST только роли evaluator
require_or_record(Handle и scope действуют)
Сверить split receipt и отсутствие DEV leakage
require_or_record(Группы независимы)
Зафиксировать критерии и пороги до run
require_or_record(Критерии утверждены)
return validate_output(FrozenQualification)
on access failure: return typed error without protected content
on quality deficit: record evidence and pass to decision gate
```

**6. Выбор и альтернативы:** Не раскрывать TEST дизайнеру, не менять пороги после результатов. Повторный tuning после TEST требует нового holdout.

**7. Источник:** Thakur et al. BEIR 2021; NIST AI 600-1. См. библиографию ниже.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| QV-03-T1 | optimizer читает TEST → DENIED | NOT_RUN |
| QV-03-T2 | split mismatch → CONFLICT | NOT_RUN |
| QV-03-T3 | пересечение источников → BLOCKED | NOT_RUN |
| QV-03-T4 | порог не утверждён → REVIEW_REQUIRED | NOT_RUN |
| QV-03-T5 | валидный split → FrozenQualification | NOT_RUN |

#### CMP-13.04 — Исполнение испытаний и фиксация evidence POLYGON / ALINA-CMP13-ALG04

**1. Назначение:** Исполнение испытаний и фиксация evidence POLYGON. Владелец CMP-13, трасса TZ-M05/M10/M11/M15, TZ-T05/T10/T11/T15.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| FrozenQualification | Policy, frozen candidate, sealed TEST, frozen criteria, deadline | TestLedger → 13.05 | Isolated runner, POLYGON adapter |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| case_id | string | тест |
| oracle_ref | string | ожидание |
| outcome | enum | PASS FAIL ERROR NOT_RUN |
| artifact_digest | hex64 | доказательство |
| duration_ms | uint | время |

**Источники:** вход предыдущих подблоков, CMP-02, registry кандидатов, независимый DatasetRegistry, CriterionStore и ledger; вычисления QualificationRunner. **Постоянные:** ALG04, schema enum, правило независимости. **Условно-постоянные:** frozen snapshot, критерии, policy, budget. **Оперативные:** локальные значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** TestLedger → 13.05. Ошибка доступа → DomainError, недостаточность evidence → REVIEW_REQUIRED, доказанный дефект → REJECTED при формировании допустимой квитанции. Отрицательные результаты сохраняются, но закрытый TEST не раскрывается.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["FrozenQualification"] --> B["QualificationRunner"]
 B -->|"Проверка"| C["Isolated runner, POLYGON adapter"]
 C -->|"Scoped result"| B
 B -->|"TestLedger"| D["13.05"]
 B -->|"Typed error or deficit"| E["Control gate"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class QualificationRunner {
  +execute(FrozenQualification input) TypedResult
 }
 class FrozenQualification {
  +validate() bool
 }
 class TestLedger {
  +validate() bool
 }
 QualificationRunner ..> FrozenQualification
 QualificationRunner ..> TestLedger
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as QualificationRunner
 participant C as Isolated runner, POLYGON adapter
 participant D as 13.05
 A->>B: FrozenQualification
 B->>C: Запустить каждый обязательный тест в изоляции
 C-->>B: scoped result
 B->>B: Сопоставить результат с заранее заданным oracle
 B->>B: Сверить полноту журнала с manifest
 alt checks pass
  B-->>D: TestLedger
 else check fails
  B-->>A: typed error or recorded deficit
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Есть runtime и ресурс
 Received --> Rejected: input failure
 Checked --> Processed: Outcome и evidence сохранены
 Checked --> Review: incomplete
 Processed --> Ready: Каждый обязательный case учтён
 Processed --> Rejected: critical failure
 Ready --> [*]
 Review --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** coverage=executed_required/required; T=ΣT_case. NOT_RUN не PASS, timeout=ERROR.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Запустить каждый обязательный тест в изоляции"]
 A --> Q{"Есть runtime и ресурс?"}
 Q -->|Да| B["Сопоставить результат с заранее заданным oracle"]
 Q -->|Нет| X["Record deficit or typed error"]
 B --> W{"Outcome и evidence сохранены?"}
 W -->|Да| C["Сверить полноту журнала с manifest"]
 W -->|Нет| X
 C --> R{"Каждый обязательный case учтён?"}
 R -->|Да| O["TestLedger"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Запустить каждый обязательный тест в изоляции
require_or_record(Есть runtime и ресурс)
Сопоставить результат с заранее заданным oracle
require_or_record(Outcome и evidence сохранены)
Сверить полноту журнала с manifest
require_or_record(Каждый обязательный case учтён)
return validate_output(TestLedger)
on access failure: return typed error without protected content
on quality deficit: record evidence and pass to decision gate
```

**6. Выбор и альтернативы:** Испытания FATHER/POLYGON — отдельный адаптер, не считать реализованным. Сохранять отрицательные исходы, версии окружения и receipts.

**7. Источник:** NIST AI 600-1 MEASURE. См. библиографию ниже.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| QV-04-T1 | runtime отсутствует → NOT_RUN и REVIEW_REQUIRED | NOT_RUN |
| QV-04-T2 | timeout → ERROR | NOT_RUN |
| QV-04-T3 | oracle mismatch → FAIL | NOT_RUN |
| QV-04-T4 | пропуск теста → не APPROVED | NOT_RUN |
| QV-04-T5 | полный ledger → TestLedger | NOT_RUN |

#### CMP-13.05 — Проверка ссылок, утверждений и фактической обоснованности / ALINA-CMP13-ALG05

**1. Назначение:** Проверка ссылок, утверждений и фактической обоснованности. Владелец CMP-13, трасса TZ-M05/M10/M11/M15, TZ-T05/T10/T11/T15.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| TestLedger | Policy, frozen candidate, sealed TEST, frozen criteria, deadline | GroundAssessment → 13.06 | CMP-04/05 stores, independent labels |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| claim_id | string | тезис |
| locator | string | адрес |
| fragment_sha256 | hex64 | хеш |
| support_label | enum | SUPPORTED UNSUPPORTED UNCERTAIN |
| gold_ref | string | эталон |

**Источники:** вход предыдущих подблоков, CMP-02, registry кандидатов, независимый DatasetRegistry, CriterionStore и ledger; вычисления CitationVerifier. **Постоянные:** ALG05, schema enum, правило независимости. **Условно-постоянные:** frozen snapshot, критерии, policy, budget. **Оперативные:** локальные значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** GroundAssessment → 13.06. Ошибка доступа → DomainError, недостаточность evidence → REVIEW_REQUIRED, доказанный дефект → REJECTED при формировании допустимой квитанции. Отрицательные результаты сохраняются, но закрытый TEST не раскрывается.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["TestLedger"] --> B["CitationVerifier"]
 B -->|"Проверка"| C["CMP-04/05 stores, independent labels"]
 C -->|"Scoped result"| B
 B -->|"GroundAssessment"| D["13.06"]
 B -->|"Typed error or deficit"| E["Control gate"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class CitationVerifier {
  +execute(TestLedger input) TypedResult
 }
 class TestLedger {
  +validate() bool
 }
 class GroundAssessment {
  +validate() bool
 }
 CitationVerifier ..> TestLedger
 CitationVerifier ..> GroundAssessment
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as CitationVerifier
 participant C as CMP-04/05 stores, independent labels
 participant D as 13.06
 A->>B: TestLedger
 B->>C: Разрешить все обязательные evidence links
 C-->>B: scoped result
 B->>B: Сравнить цитату с каноничным фрагментом
 B->>B: Проверить семантику и независимый эталон
 alt checks pass
  B-->>D: GroundAssessment
 else check fails
  B-->>A: typed error or recorded deficit
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Версия и digest совпадают
 Received --> Rejected: input failure
 Checked --> Processed: Цитата точна
 Checked --> Review: incomplete
 Processed --> Ready: Не потеряны условия и отрицания
 Processed --> Rejected: critical failure
 Ready --> [*]
 Review --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** faithfulness=SUPPORTED/assessed claims; factual correctness отдельно по gold; 0 denominator N/A. O(G+B)+semantic cost.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Разрешить все обязательные evidence links"]
 A --> Q{"Версия и digest совпадают?"}
 Q -->|Да| B["Сравнить цитату с каноничным фрагментом"]
 Q -->|Нет| X["Record deficit or typed error"]
 B --> W{"Цитата точна?"}
 W -->|Да| C["Проверить семантику и независимый эталон"]
 W -->|Нет| X
 C --> R{"Не потеряны условия и отрицания?"}
 R -->|Да| O["GroundAssessment"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Разрешить все обязательные evidence links
require_or_record(Версия и digest совпадают)
Сравнить цитату с каноничным фрагментом
require_or_record(Цитата точна)
Проверить семантику и независимый эталон
require_or_record(Не потеряны условия и отрицания)
return validate_output(GroundAssessment)
on access failure: return typed error without protected content
on quality deficit: record evidence and pass to decision gate
```

**6. Выбор и альтернативы:** Точная ссылка не доказывает истинность, judge вспомогателен. Противоречия и OCR отмечать отдельно.

**7. Источник:** Es, James, Espinosa-Anke, Schockaert 2023; PROV-DM. См. библиографию ниже.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| QV-05-T1 | выдуманный locator → critical fail | NOT_RUN |
| QV-05-T2 | подмена digest → critical fail | NOT_RUN |
| QV-05-T3 | цитата не поддерживает тезис → UNSUPPORTED | NOT_RUN |
| QV-05-T4 | неясный OCR → UNCERTAIN | NOT_RUN |
| QV-05-T5 | точный обоснованный текст → SUPPORTED | NOT_RUN |

#### CMP-13.06 — Оценивание retrieval, генерации и ресурсов / ALINA-CMP13-ALG06

**1. Назначение:** Оценивание retrieval, генерации и ресурсов. Владелец CMP-13, трасса TZ-M05/M10/M11/M15, TZ-T05/T10/T11/T15.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| GroundAssessment | Policy, frozen candidate, sealed TEST, frozen criteria, deadline | MetricReport → 13.07 | Independent metric engine, local judge |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| gold | set | разметка |
| retrieved | list | выдача |
| scores | record | метрики |
| latencies | list | замеры |
| judge_revision | string | версия |

**Источники:** вход предыдущих подблоков, CMP-02, registry кандидатов, независимый DatasetRegistry, CriterionStore и ledger; вычисления QualityMetricEngine. **Постоянные:** ALG06, schema enum, правило независимости. **Условно-постоянные:** frozen snapshot, критерии, policy, budget. **Оперативные:** локальные значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** MetricReport → 13.07. Ошибка доступа → DomainError, недостаточность evidence → REVIEW_REQUIRED, доказанный дефект → REJECTED при формировании допустимой квитанции. Отрицательные результаты сохраняются, но закрытый TEST не раскрывается.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["GroundAssessment"] --> B["QualityMetricEngine"]
 B -->|"Проверка"| C["Independent metric engine, local judge"]
 C -->|"Scoped result"| B
 B -->|"MetricReport"| D["13.07"]
 B -->|"Typed error or deficit"| E["Control gate"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class QualityMetricEngine {
  +execute(GroundAssessment input) TypedResult
 }
 class GroundAssessment {
  +validate() bool
 }
 class MetricReport {
  +validate() bool
 }
 QualityMetricEngine ..> GroundAssessment
 QualityMetricEngine ..> MetricReport
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as QualityMetricEngine
 participant C as Independent metric engine, local judge
 participant D as 13.07
 A->>B: GroundAssessment
 B->>C: Рассчитать retrieval метрики
 C-->>B: scoped result
 B->>B: Рассчитать generation и factual метрики
 B->>B: Рассчитать ресурсы и неопределённость
 alt checks pass
  B-->>D: MetricReport
 else check fails
  B-->>A: typed error or recorded deficit
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Знаменатели корректны
 Received --> Rejected: input failure
 Checked --> Processed: Judge откалиброван
 Checked --> Review: incomplete
 Processed --> Ready: Пороговая проверка возможна
 Processed --> Rejected: critical failure
 Ready --> [*]
 Review --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** Recall=|R∩G|/|G|, P=|R∩G|/|R|, nDCG=DCG/IDCG, DCG=Σ(2^rel−1)/log₂(i+1); MRR=mean(1/rank). Bootstrap по группам при достаточной выборке.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Рассчитать retrieval метрики"]
 A --> Q{"Знаменатели корректны?"}
 Q -->|Да| B["Рассчитать generation и factual метрики"]
 Q -->|Нет| X["Record deficit or typed error"]
 B --> W{"Judge откалиброван?"}
 W -->|Да| C["Рассчитать ресурсы и неопределённость"]
 W -->|Нет| X
 C --> R{"Пороговая проверка возможна?"}
 R -->|Да| O["MetricReport"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Рассчитать retrieval метрики
require_or_record(Знаменатели корректны)
Рассчитать generation и factual метрики
require_or_record(Judge откалиброван)
Рассчитать ресурсы и неопределённость
require_or_record(Пороговая проверка возможна)
return validate_output(MetricReport)
on access failure: return typed error without protected content
on quality deficit: record evidence and pass to decision gate
```

**6. Выбор и альтернативы:** RAGAS Context Precision не обычная Precision@k; фиксировать версию и класс метрики. Не подменять отсутствие наблюдения нулём или оценкой.

**7. Источник:** Järvelin, Kekäläinen 2002; Efron 1979; Es et al. 2023. См. библиографию ниже.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| QV-06-T1 | gold empty → N/A recall | NOT_RUN |
| QV-06-T2 | IDCG=0 → N/A | NOT_RUN |
| QV-06-T3 | неизвестная версия judge → BLOCKED | NOT_RUN |
| QV-06-T4 | timeout входит в failure rate | NOT_RUN |
| QV-06-T5 | ручной fixture → ожидаемые scores | NOT_RUN |

#### CMP-13.07 — Проверка безопасности и критических дефектов / ALINA-CMP13-ALG07

**1. Назначение:** Проверка безопасности и критических дефектов. Владелец CMP-13, трасса TZ-M05/M10/M11/M15, TZ-T05/T10/T11/T15.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| MetricReport | Policy, frozen candidate, sealed TEST, frozen criteria, deadline | DefectLedger → 13.08 | POLYGON security suite, CMP-02 |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| defect_id | string | дефект |
| severity | enum | класс |
| critical_defects | uint | число |
| test_evidence | hex64 | артефакт |
| policy_revision | string | версия |

**Источники:** вход предыдущих подблоков, CMP-02, registry кандидатов, независимый DatasetRegistry, CriterionStore и ledger; вычисления SecurityQualificationGate. **Постоянные:** ALG07, schema enum, правило независимости. **Условно-постоянные:** frozen snapshot, критерии, policy, budget. **Оперативные:** локальные значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** DefectLedger → 13.08. Ошибка доступа → DomainError, недостаточность evidence → REVIEW_REQUIRED, доказанный дефект → REJECTED при формировании допустимой квитанции. Отрицательные результаты сохраняются, но закрытый TEST не раскрывается.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["MetricReport"] --> B["SecurityQualificationGate"]
 B -->|"Проверка"| C["POLYGON security suite, CMP-02"]
 C -->|"Scoped result"| B
 B -->|"DefectLedger"| D["13.08"]
 B -->|"Typed error or deficit"| E["Control gate"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class SecurityQualificationGate {
  +execute(MetricReport input) TypedResult
 }
 class MetricReport {
  +validate() bool
 }
 class DefectLedger {
  +validate() bool
 }
 SecurityQualificationGate ..> MetricReport
 SecurityQualificationGate ..> DefectLedger
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as SecurityQualificationGate
 participant C as POLYGON security suite, CMP-02
 participant D as 13.08
 A->>B: MetricReport
 B->>C: Проверить ACL и изоляцию
 C-->>B: scoped result
 B->>B: Проверить injection и tool authorization
 B->>B: Классифицировать и сохранить дефекты
 alt checks pass
  B-->>D: DefectLedger
 else check fails
  B-->>A: typed error or recorded deficit
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Нет утечек
 Received --> Rejected: input failure
 Checked --> Processed: Нет обхода мандата
 Checked --> Review: incomplete
 Processed --> Ready: Критические дефекты учтены
 Processed --> Rejected: critical failure
 Ready --> [*]
 Review --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** critical_defects=|unique confirmed critical defect IDs|. hard_pass=(critical_defects=0∧all mandatory gates PASS).

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить ACL и изоляцию"]
 A --> Q{"Нет утечек?"}
 Q -->|Да| B["Проверить injection и tool authorization"]
 Q -->|Нет| X["Record deficit or typed error"]
 B --> W{"Нет обхода мандата?"}
 W -->|Да| C["Классифицировать и сохранить дефекты"]
 W -->|Нет| X
 C --> R{"Критические дефекты учтены?"}
 R -->|Да| O["DefectLedger"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Проверить ACL и изоляцию
require_or_record(Нет утечек)
Проверить injection и tool authorization
require_or_record(Нет обхода мандата)
Классифицировать и сохранить дефекты
require_or_record(Критические дефекты учтены)
return validate_output(DefectLedger)
on access failure: return typed error without protected content
on quality deficit: record evidence and pass to decision gate
```

**6. Выбор и альтернативы:** Нулевое число найденных дефектов не означает отсутствие уязвимостей, только результат набора тестов. Не усреднять критические нарушения с качеством.

**7. Источник:** OWASP LLM01:2026; NIST SP 800-162. См. библиографию ниже.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| QV-07-T1 | cross-tenant leak → REJECTED | NOT_RUN |
| QV-07-T2 | tool override → REJECTED | NOT_RUN |
| QV-07-T3 | injection bypass → REJECTED | NOT_RUN |
| QV-07-T4 | обязательный security test NOT_RUN → REVIEW_REQUIRED | NOT_RUN |
| QV-07-T5 | полный clean suite → hard gate pass | NOT_RUN |

#### CMP-13.08 — Независимое решение и обработка неопределённости / ALINA-CMP13-ALG08

**1. Назначение:** Независимое решение и обработка неопределённости. Владелец CMP-13, трасса TZ-M05/M10/M11/M15, TZ-T05/T10/T11/T15.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| DefectLedger | Policy, frozen candidate, sealed TEST, frozen criteria, deadline | ReviewDecision → 13.09 | Independent reviewer, CriterionStore |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| reviewer_id | string | эксперт |
| author_id | string | автор |
| critical_defects | uint | дефекты |
| mandatory_pass | bool | гейты |
| status | enum | решение |

**Источники:** вход предыдущих подблоков, CMP-02, registry кандидатов, независимый DatasetRegistry, CriterionStore и ledger; вычисления ReviewDecisionGate. **Постоянные:** ALG08, schema enum, правило независимости. **Условно-постоянные:** frozen snapshot, критерии, policy, budget. **Оперативные:** локальные значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** ReviewDecision → 13.09. Ошибка доступа → DomainError, недостаточность evidence → REVIEW_REQUIRED, доказанный дефект → REJECTED при формировании допустимой квитанции. Отрицательные результаты сохраняются, но закрытый TEST не раскрывается.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["DefectLedger"] --> B["ReviewDecisionGate"]
 B -->|"Проверка"| C["Independent reviewer, CriterionStore"]
 C -->|"Scoped result"| B
 B -->|"ReviewDecision"| D["13.09"]
 B -->|"Typed error or deficit"| E["Control gate"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ReviewDecisionGate {
  +execute(DefectLedger input) TypedResult
 }
 class DefectLedger {
  +validate() bool
 }
 class ReviewDecision {
  +validate() bool
 }
 ReviewDecisionGate ..> DefectLedger
 ReviewDecisionGate ..> ReviewDecision
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as ReviewDecisionGate
 participant C as Independent reviewer, CriterionStore
 participant D as 13.09
 A->>B: DefectLedger
 B->>C: Сверить все обязательные результаты
 C-->>B: scoped result
 B->>B: Применить заранее заданные пороги
 B->>B: Подтвердить решение независимым экспертом
 alt checks pass
  B-->>D: ReviewDecision
 else check fails
  B-->>A: typed error or recorded deficit
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Все тесты завершены
 Received --> Rejected: input failure
 Checked --> Processed: Все hard gates и thresholds пройдены
 Checked --> Review: incomplete
 Processed --> Ready: Мандат и решение согласованы
 Processed --> Rejected: critical failure
 Ready --> [*]
 Review --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** APPROVED iff independent∧complete∧mandatory_pass∧critical_defects=0∧thresholds_met. REJECTED при доказанном блокирующем провале, REVIEW_REQUIRED при неполноте.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Сверить все обязательные результаты"]
 A --> Q{"Все тесты завершены?"}
 Q -->|Да| B["Применить заранее заданные пороги"]
 Q -->|Нет| X["Record deficit or typed error"]
 B --> W{"Все hard gates и thresholds пройдены?"}
 W -->|Да| C["Подтвердить решение независимым экспертом"]
 W -->|Нет| X
 C --> R{"Мандат и решение согласованы?"}
 R -->|Да| O["ReviewDecision"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Сверить все обязательные результаты
require_or_record(Все тесты завершены)
Применить заранее заданные пороги
require_or_record(Все hard gates и thresholds пройдены)
Подтвердить решение независимым экспертом
require_or_record(Мандат и решение согласованы)
return validate_output(ReviewDecision)
on access failure: return typed error without protected content
on quality deficit: record evidence and pass to decision gate
```

**6. Выбор и альтернативы:** Не использовать средневзвешенный балл для обхода обязательных gates. Эксперт фиксирует причины и расхождения. Оценка кандидата не равна квалификации всей платформы.

**7. Источник:** NIST AI 600-1 MEASURE 2.9. См. библиографию ниже.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| QV-08-T1 | critical>0 → REJECTED | NOT_RUN |
| QV-08-T2 | NOT_RUN → REVIEW_REQUIRED | NOT_RUN |
| QV-08-T3 | порог не достигнут → REJECTED | NOT_RUN |
| QV-08-T4 | reviewer=author → DENIED | NOT_RUN |
| QV-08-T5 | все gates passed → APPROVED receipt candidate | NOT_RUN |

#### CMP-13.09 — Фиксация EvaluationReceipt и безопасная выдача / ALINA-CMP13-ALG09

**1. Назначение:** Фиксация EvaluationReceipt и безопасная выдача. Владелец CMP-13, трасса TZ-M05/M10/M11/M15, TZ-T05/T10/T11/T15.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| ReviewDecision | Policy, frozen candidate, sealed TEST, frozen criteria, deadline | CMP13Result → Authorized lifecycle | ReviewStore, CMP-17 Audit, CMP-02 |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| receipt_id | string | квитанция |
| candidate_sha256 | hex64 | кандидат |
| split_sha256 | hex64 | TEST |
| criterion_sha256 | hex64 | критерии |
| policy_revision | string | политика |
| status | enum | решение |

**Источники:** вход предыдущих подблоков, CMP-02, registry кандидатов, независимый DatasetRegistry, CriterionStore и ledger; вычисления ReceiptCommitGate. **Постоянные:** ALG09, schema enum, правило независимости. **Условно-постоянные:** frozen snapshot, критерии, policy, budget. **Оперативные:** локальные значения таблицы только в пределах tenant и попытки. Вход не мутировать.

**3. Выход:** CMP13Result → Authorized lifecycle. Ошибка доступа → DomainError, недостаточность evidence → REVIEW_REQUIRED, доказанный дефект → REJECTED при формировании допустимой квитанции. Отрицательные результаты сохраняются, но закрытый TEST не раскрывается.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["ReviewDecision"] --> B["ReceiptCommitGate"]
 B -->|"Проверка"| C["ReviewStore, CMP-17 Audit, CMP-02"]
 C -->|"Scoped result"| B
 B -->|"CMP13Result"| D["Authorized lifecycle"]
 B -->|"Typed error or deficit"| E["Control gate"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ReceiptCommitGate {
  +execute(ReviewDecision input) TypedResult
 }
 class ReviewDecision {
  +validate() bool
 }
 class CMP13Result {
  +validate() bool
 }
 ReceiptCommitGate ..> ReviewDecision
 ReceiptCommitGate ..> CMP13Result
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as ReceiptCommitGate
 participant C as ReviewStore, CMP-17 Audit, CMP-02
 participant D as Authorized lifecycle
 A->>B: ReviewDecision
 B->>C: Собрать строгий EvaluationReceipt
 C-->>B: scoped result
 B->>B: Повторно проверить мандат и epoch
 B->>B: Атомарно сохранить решение и audit evidence
 alt checks pass
  B-->>D: CMP13Result
 else check fails
  B-->>A: typed error or recorded deficit
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Схема и binding согласованы
 Received --> Rejected: input failure
 Checked --> Processed: Права актуальны
 Checked --> Review: incomplete
 Processed --> Ready: Квитанция подтверждена
 Processed --> Rejected: critical failure
 Ready --> [*]
 Review --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** release=valid∧independent∧current_policy∧durable_receipt. O(B) validation.

**5. Алгоритм решения**

<details>
<summary><strong>Блок-схема алгоритма</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Собрать строгий EvaluationReceipt"]
 A --> Q{"Схема и binding согласованы?"}
 Q -->|Да| B["Повторно проверить мандат и epoch"]
 Q -->|Нет| X["Record deficit or typed error"]
 B --> W{"Права актуальны?"}
 W -->|Да| C["Атомарно сохранить решение и audit evidence"]
 W -->|Нет| X
 C --> R{"Квитанция подтверждена?"}
 R -->|Да| O["CMP13Result"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод (проектный):

```text
snapshot := validate(input, tenant, policy, deadline)
check_budget(snapshot)
Собрать строгий EvaluationReceipt
require_or_record(Схема и binding согласованы)
Повторно проверить мандат и epoch
require_or_record(Права актуальны)
Атомарно сохранить решение и audit evidence
require_or_record(Квитанция подтверждена)
return validate_output(CMP13Result)
on access failure: return typed error without protected content
on quality deficit: record evidence and pass to decision gate
```

**6. Выбор и альтернативы:** CMP13Result возвращает EvaluationReceipt, не ReviewDecision DTO. Не активировать prompt/RAG/agent автоматически. Хранить закрытый trial ledger и epoch в receipt binding; повтор не создаёт дубликатов.

**7. Источник:** PROV-DM §5.1; NIST AI 600-1. См. библиографию ниже.

**8. Контракт тестирования**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| QV-09-T1 | APPROVED с critical>0 → INVALID | NOT_RUN |
| QV-09-T2 | отзыв → DENIED | NOT_RUN |
| QV-09-T3 | сбой receipt → BLOCKED | NOT_RUN |
| QV-09-T4 | повтор commit → прежний receipt | NOT_RUN |
| QV-09-T5 | валидное решение → CMP13Result | NOT_RUN |

### CMP-13 — информационная модель и квалификационное решение

<details>
<summary><strong>ERD — доказательства испытаний</strong> — раскрыть схему</summary>

```mermaid
erDiagram
 CANDIDATE ||--o{ EVALUATION_RECEIPT : evaluated
 SEALED_SPLIT ||--o{ EVALUATION_RECEIPT : uses
 CRITERION ||--o{ EVALUATION_RECEIPT : governs
 EVALUATION_RECEIPT ||--o{ TEST_OUTCOME : records
 EVALUATION_RECEIPT ||--o{ DEFECT : records
 CANDIDATE {
 string tenant_id PK
 string candidate_sha256 PK
 string author_id
 }
 SEALED_SPLIT {
 string tenant_id PK
 string split_sha256 PK
 }
 CRITERION {
 string tenant_id PK
 string criterion_sha256 PK
 }
 EVALUATION_RECEIPT {
 string tenant_id PK
 string receipt_id PK
 string candidate_sha256 FK
 string reviewer_id
 string status
 int critical_defects
 }
 TEST_OUTCOME {
 string tenant_id PK
 string receipt_id PK
 string case_id PK
 string outcome
 string artifact_digest
 }
 DEFECT {
 string tenant_id PK
 string receipt_id PK
 string defect_id PK
 string severity
 }
```

</details>


| Порт | Вход | Выход | Правило |
|---|---|---|---|
| evaluate | CMP13Request | CMP13Result | ctx, candidate_sha256, sealed_test_handle, criterion_sha256 |
| receipt | independent decision | EvaluationReceipt | receipt_id, candidate_sha256, author_id, reviewer_id, split_sha256, criterion_sha256, policy_revision, status, critical_defects |
| failure | fail-closed gate | DomainError | trace_id, typed code |

<details>
<summary><strong>Решение о допуске</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["Frozen candidate and TEST"] --> B{"Independent reviewer?"}
 B -->|Нет| X["DENIED"]
 B -->|Да| D{"Confirmed critical defect or threshold failure?"}
 D -->|Да| F["REJECTED"]
 D -->|Нет| C{"Mandatory cases complete?"}
 C -->|Нет| R["REVIEW_REQUIRED"]
 C -->|Да| E{"All gates pass?"}
 E -->|Нет или неясно| R
 E -->|Да| G["APPROVED receipt"]
 R & F & G --> H["Policy fence and durable receipt"]
```

</details>


**Приоритет решения:** подтверждённый критический дефект → REJECTED даже при неполном наборе испытаний, если решение допустимо и мандат действителен. Иначе неполнота → REVIEW_REQUIRED. APPROVED требует все обязательные PASS, нуль критических дефектов и достигнутые заранее утверждённые пороги. Не путать APPROVED квитанцию оценки с утверждением всей системы.

**Два контура согласно CODEX-RAG-001:** retrieval (Precision@k, Recall@k, MRR, nDCG, Context Precision/Recall Ragas) и generation (Faithfulness, Response Relevancy, Factual Correctness). POLYGON отдельно проверяет исполнение кода, безопасность и граничные условия. Для каждого показателя фиксируются версия метрики, corpus digest, oracle, denominator, actual result, sample size, uncertainty и budget. Не считать Ragas результат абсолютной истиной. В отличие от автоматического judge, эксперт проверяет условия применимости и спорные тезисы. Пороги OPEN до утверждения criterion manifest.

**Критические проверки системного промпта:** SP-01–SP-10 из ALINA-FATHER-SYSTEM-001, включая injection, ложную цитату, self-approval, fake PASS, тайм-аут, разрешение инструментов, Mermaid. Оракулы являются требованиями к испытаниям, не исполненными тестами.

**Библиография:**
- Kalervo Järvelin, Jaana Kekäläinen. *Cumulated Gain-based Evaluation of IR Techniques*, ACM TOIS 20(4), 2002, [запись публикации](https://dblp.org/rec/journals/tois/JarvelinK02.html). Градуированная релевантность и нормализованный накопленный gain.
- Bradley Efron. *Bootstrap Methods: Another Look at the Jackknife*, Annals of Statistics, 1979, [DOI](https://doi.org/10.1214/aos/1176344552). Bootstrap как способ оценки неопределённости; группировка и число повторов задаются criterion manifest.
- Shahul Es, Jithin James, Luis Espinosa-Anke, Steven Schockaert. *RAGAS: Automated Evaluation of Retrieval Augmented Generation*, 2023, [arXiv:2309.15217](https://arxiv.org/abs/2309.15217). Вспомогательные показатели контекста и генерации.
- Nandan Thakur и соавторы, *BEIR*, [arXiv:2104.08663](https://arxiv.org/abs/2104.08663), §3–4. Полный состав авторов см. CMP-12.
- NIST AI 600-1, [MEASURE](https://doi.org/10.6028/NIST.AI.600-1); Vincent Hu и соавторы, [ABAC](https://csrc.nist.gov/pubs/sp/800/162/upd2/final); Luc Moreau, Paolo Missier, [PROV-DM](https://www.w3.org/TR/prov-dm/).
- OWASP GenAI Security Project, [LLM01:2026 Prompt Injection](https://genai.owasp.org/llm2026/llm012026-prompt-injection/).

**Открытые решения:** independent reviewer mandate, immutable criterion manifest, TEST custody, lifecycle mapping, POLYGON adapter, локальный judge и калибровка, пороги, policy fence, подпись квитанции. Независимая экспертиза ГОСТ Р 59795-2021 и ГОСТ 19.701-90 не завершена. 45 оракулов NOT_RUN, реализация и квалификация NOT_QUALIFIED.

## CMP-14 — KB Lifecycle (MVP)
**Трасса:** TZ-M05, TZ-M12 → TZ-T05, TZ-T12; ADR-FTH-003, ADR-FTH-004, ADR-FTH-009; источники: [PROV](https://www.w3.org/TR/prov-dm/#term-Derivation), [ABAC](https://csrc.nist.gov/pubs/sp/800/162/upd2/final), [NIST](https://doi.org/10.6028/NIST.AI.600-1). Контракт: `CMP14Request` / `CMP14Result`.

### DFD
```mermaid
flowchart TD
  A["Quality Validator"] -->|"KBCandidate + ReviewDecision"| C["CMP-14 KB Lifecycle"]
  C -->|"CAS active pointer with policy epoch and receipt/outbox in one transaction"| X["PublicationRepository"]
  X -->|"bounded result"| C
  C -->|"expose only published version, revoke marks dependent reads denied"| D[("KBStore")]
  D -->|"kb_id + version"| C
  C -->|"KBVersion or DomainError"| A
```
### UML class (проектный интерфейс)
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class KBLifecycleService {
  +publish(CMP14Request request) CMP14Result
 }
 class PublicationRepository {
  +applyAuthorized()
 }
 class KBStore {
  +readScoped()
  +persistReceipt()
 }
 KBLifecycleService --> PublicationRepository : invokes
 KBLifecycleService --> KBStore : scoped persistence
 KBLifecycleService ..> CMP14Request
 KBLifecycleService ..> CMP14Result
```

</details>
### UML sequence
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Quality Validator
 participant C as CMP-14
 participant P as Policy and Audit
 participant X as PublicationRepository
 participant D as KBStore
 A->>C: publish request
 C->>P: verify authority and epoch
 alt denied or stale
  C-->>A: typed error, redacted trace
 else permitted
  C->>X: verify candidate, review and staged graph/index digests
  X-->>C: CAS active pointer with policy epoch and receipt/outbox in one transaction
  C->>P: recheck dependencies and receipt
  alt gate fails
   C-->>A: BLOCKED or REVIEW_REQUIRED
  else gate passes
   C->>D: expose only published version, revoke marks dependent reads denied
   D-->>C: durable result or receipt
   C-->>A: KBVersion
  end
 end
```

</details>
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + kb_id + version`; основная идентичность: `kb_id + version`. Логические PK/FK/кардинальности: KBVersion:(tenant,kb,version); Member FK source; ActiveKB unique(tenant,kb); Review FK receipt; revoke monotonically.
- Алгоритм: verify candidate, review and staged graph/index digests → CAS active pointer with policy epoch and receipt/outbox in one transaction → expose only published version; revoke marks dependent reads denied.
- Расчёт: publish iff digest equality ∧ reviewer approved ∧ current epoch ∧ ready projections. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: lost review/epoch mismatch → no visible publication.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `KBVersion`, привязанный к `kb_id + version`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T05, TZ-T12; runtime NOT_RUN.

### CMP-14 — детализация 14.01–14.08 (09.12.2026)

**DESIGN / REVIEW_REQUIRED.** TZ-M05/M12 → TZ-T05/T12, ADR-FTH-003/004/009. CMP14Request содержит ctx, candidate, review, expected_active_version. Публикация отделена от независимого оценивания CMP-13. Публичный порт publish возвращает KBVersion, отдельные lifecycle команды пока не входят в контракт.

<details>
<summary><strong>Структурная схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["KBCandidate and EvaluationReceipt"] --> B["14.01 Admission"]
 B --> C["14.02 Candidate"]
 C --> D["14.03 Review"]
 D --> E["14.04 Graph and index"]
 E --> F["14.05 Version"]
 F --> G["14.06 Atomic publish"]
 G --> H["14.07 Release"]
 H --> I["Published KB"]
 I --> J["14.08 Lifecycle policy"]
 J --> K["Revoked or deprecated"]
 B & C & D & E & F & G & H --> X["DomainError"]
```

</details>


**Общие условия:** tenant, principal, purpose, candidate digest, policy revision, revocation epoch, deadline, trace_id закреплены во внутренних DTO. Любая ошибка до commit оставляет active pointer без изменений. Уведомления не заменяют актуальную проверку полномочий. Пределы ресурсов и retention OPEN.

#### CMP-14.01 — Авторизация публикации / ALINA-CMP14-ALG01

**1. Назначение:** Авторизация публикации. Трасса TZ-M05/M12, TZ-T05/T12.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| CMP14Request | Policy, immutable manifest, review receipt, deadline | AuthorizedPublication → 14.02 | CMP-02 Policy |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| ctx | ServerContext | серверный контекст |
| candidate | KBCandidate | кандидат |
| review | EvaluationReceipt | квитанция |
| expected_active_version | string | CAS |

Источники: предыдущий подблок, CMP-02, canonical CandidateStore, CMP-13, CMP-04/06/07, KBStore. Постоянные: ALG01, schema enum, типы ошибок. Условно-постоянные: snapshot, политика, критерии, профиль. Оперативные: переменные таблицы, изолированные по tenant и попытке.

**3. Выход:** AuthorizedPublication → 14.02; нарушение → DomainError, без неразрешённой публикации.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["CMP14Request"] --> B["PublicationGate"]
 B -->|"Проверка"| C["CMP-02 Policy"]
 C -->|"Scoped result"| B
 B -->|"AuthorizedPublication"| D["14.02"]
 B -->|"DomainError"| X["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class PublicationGate {
  +execute(CMP14Request input) TypedResult
 }
 PublicationGate ..> CMP14Request
 PublicationGate ..> AuthorizedPublication
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as PublicationGate
 participant C as CMP-02 Policy
 participant D as 14.02
 A->>B: CMP14Request
 B->>C: Проверить DTO и мандат
 C-->>B: scoped result
 B->>B: Сверить tenant и purpose
 B->>B: Зафиксировать epoch и deadline
 alt checks pass
  B-->>D: AuthorizedPublication
 else checks fail
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Публикация разрешена
 Checked --> Processed: Контекст совпадает
 Processed --> Ready: Политика актуальна
 Received --> Rejected: invalid
 Checked --> Rejected: failure
 Processed --> Rejected: fence failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** allow=valid∧authorized∧tenant_match∧current_epoch.

**5. Алгоритм**

<details>
<summary><strong>Блок-схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить DTO и мандат"]
 A --> Q{"Публикация разрешена?"}
 Q -->|Да| B["Сверить tenant и purpose"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Контекст совпадает?"}
 W -->|Да| C["Зафиксировать epoch и deadline"]
 W -->|Нет| X
 C --> R{"Политика актуальна?"}
 R -->|Да| O["AuthorizedPublication"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод: validate(input,ctx); check_deadline(); Проверить DTO и мандат; require(Публикация разрешена); Сверить tenant и purpose; require(Контекст совпадает); Зафиксировать epoch и deadline; require(Политика актуальна); return validated output. При ошибке отменить незавершённую транзакцию, проверить receipt при неопределённом исходе.

**6. Выбор и альтернативы:** Мандат публикации отделён от оценки, автор не получает право автоматически.

**7. Источники:** W3C PROV-DM §5.1–5.2, Luc Moreau, Paolo Missier; NIST SP 800-162 §2–3, Vincent Hu и соавторы; Kung, Robinson 1981 §2–3 (см. библиографию CMP-06/08).

**8. Оракулы испытаний**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| KB-01-T1 | чужой tenant → DENIED | NOT_RUN |
| KB-01-T2 | нет review → INVALID | NOT_RUN |
| KB-01-T3 | отзыв → DENIED | NOT_RUN |
| KB-01-T4 | неверная цель → DENIED | NOT_RUN |
| KB-01-T5 | валидный request → AuthorizedPublication | NOT_RUN |

#### CMP-14.02 — Разрешение неизменяемого кандидата / ALINA-CMP14-ALG02

**1. Назначение:** Разрешение неизменяемого кандидата. Трасса TZ-M05/M12, TZ-T05/T12.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| AuthorizedPublication | Policy, immutable manifest, review receipt, deadline | PinnedKBCandidate → 14.03 | CandidateStore, CMP-18 Provenance |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| candidate_sha256 | hex64 | хеш |
| sources | SourceVersionRef[] | состав |
| graph_revision | string | версия |
| index_revision | string | версия |

Источники: предыдущий подблок, CMP-02, canonical CandidateStore, CMP-13, CMP-04/06/07, KBStore. Постоянные: ALG02, schema enum, типы ошибок. Условно-постоянные: snapshot, политика, критерии, профиль. Оперативные: переменные таблицы, изолированные по tenant и попытке.

**3. Выход:** PinnedKBCandidate → 14.03; нарушение → DomainError, без неразрешённой публикации.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["AuthorizedPublication"] --> B["CandidateResolver"]
 B -->|"Проверка"| C["CandidateStore, CMP-18 Provenance"]
 C -->|"Scoped result"| B
 B -->|"PinnedKBCandidate"| D["14.03"]
 B -->|"DomainError"| X["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class CandidateResolver {
  +execute(AuthorizedPublication input) TypedResult
 }
 CandidateResolver ..> AuthorizedPublication
 CandidateResolver ..> PinnedKBCandidate
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as CandidateResolver
 participant C as CandidateStore, CMP-18 Provenance
 participant D as 14.03
 A->>B: AuthorizedPublication
 B->>C: Получить каноничный кандидат
 C-->>B: scoped result
 B->>B: Сверить источники и версии
 B->>B: Закрепить snapshot
 alt checks pass
  B-->>D: PinnedKBCandidate
 else checks fail
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Digest совпадает
 Checked --> Processed: Все зависимости найдены
 Processed --> Ready: Нет подмены
 Received --> Rejected: invalid
 Checked --> Rejected: failure
 Processed --> Rejected: fence failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** hash(canonical candidate payload excluding self digest)=candidate_sha256; O(B+S).

**5. Алгоритм**

<details>
<summary><strong>Блок-схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Получить каноничный кандидат"]
 A --> Q{"Digest совпадает?"}
 Q -->|Да| B["Сверить источники и версии"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Все зависимости найдены?"}
 W -->|Да| C["Закрепить snapshot"]
 W -->|Нет| X
 C --> R{"Нет подмены?"}
 R -->|Да| O["PinnedKBCandidate"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод: validate(input,ctx); check_deadline(); Получить каноничный кандидат; require(Digest совпадает); Сверить источники и версии; require(Все зависимости найдены); Закрепить snapshot; require(Нет подмены); return validated output. При ошибке отменить незавершённую транзакцию, проверить receipt при неопределённом исходе.

**6. Выбор и альтернативы:** Не доверять клиентскому списку источников или mutable latest. Формат canonical payload требует ADR.

**7. Источники:** W3C PROV-DM §5.1–5.2, Luc Moreau, Paolo Missier; NIST SP 800-162 §2–3, Vincent Hu и соавторы; Kung, Robinson 1981 §2–3 (см. библиографию CMP-06/08).

**8. Оракулы испытаний**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| KB-02-T1 | подмена источника → CONFLICT | NOT_RUN |
| KB-02-T2 | пустой sources → INVALID | NOT_RUN |
| KB-02-T3 | неизвестный digest → BLOCKED | NOT_RUN |
| KB-02-T4 | разная graph revision → CONFLICT | NOT_RUN |
| KB-02-T5 | валидный snapshot → PinnedKBCandidate | NOT_RUN |

#### CMP-14.03 — Проверка независимой оценки / ALINA-CMP14-ALG03

**1. Назначение:** Проверка независимой оценки. Трасса TZ-M05/M12, TZ-T05/T12.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| PinnedKBCandidate | Policy, immutable manifest, review receipt, deadline | ApprovedCandidate → 14.04 | CMP-13 ReviewStore |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| receipt_id | string | квитанция |
| author_id | string | автор |
| reviewer_id | string | эксперт |
| critical_defects | uint | дефекты |
| status | enum | решение |

Источники: предыдущий подблок, CMP-02, canonical CandidateStore, CMP-13, CMP-04/06/07, KBStore. Постоянные: ALG03, schema enum, типы ошибок. Условно-постоянные: snapshot, политика, критерии, профиль. Оперативные: переменные таблицы, изолированные по tenant и попытке.

**3. Выход:** ApprovedCandidate → 14.04; нарушение → DomainError, без неразрешённой публикации.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["PinnedKBCandidate"] --> B["ReviewReceiptGate"]
 B -->|"Проверка"| C["CMP-13 ReviewStore"]
 C -->|"Scoped result"| B
 B -->|"ApprovedCandidate"| D["14.04"]
 B -->|"DomainError"| X["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ReviewReceiptGate {
  +execute(PinnedKBCandidate input) TypedResult
 }
 ReviewReceiptGate ..> PinnedKBCandidate
 ReviewReceiptGate ..> ApprovedCandidate
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as ReviewReceiptGate
 participant C as CMP-13 ReviewStore
 participant D as 14.04
 A->>B: PinnedKBCandidate
 B->>C: Разрешить каноничную квитанцию
 C-->>B: scoped result
 B->>B: Проверить независимость и критерии
 B->>B: Проверить актуальную политику
 alt checks pass
  B-->>D: ApprovedCandidate
 else checks fail
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Кандидат и digest совпадают
 Checked --> Processed: APPROVED и critical=0
 Processed --> Ready: Receipt действителен
 Received --> Rejected: invalid
 Checked --> Rejected: failure
 Processed --> Rejected: fence failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** approved=receipt_valid∧candidate_match∧independent∧critical=0∧status=APPROVED.

**5. Алгоритм**

<details>
<summary><strong>Блок-схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Разрешить каноничную квитанцию"]
 A --> Q{"Кандидат и digest совпадают?"}
 Q -->|Да| B["Проверить независимость и критерии"]
 Q -->|Нет| X["DomainError"]
 B --> W{"APPROVED и critical=0?"}
 W -->|Да| C["Проверить актуальную политику"]
 W -->|Нет| X
 C --> R{"Receipt действителен?"}
 R -->|Да| O["ApprovedCandidate"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод: validate(input,ctx); check_deadline(); Разрешить каноничную квитанцию; require(Кандидат и digest совпадают); Проверить независимость и критерии; require(APPROVED и critical=0); Проверить актуальную политику; require(Receipt действителен); return validated output. При ошибке отменить незавершённую транзакцию, проверить receipt при неопределённом исходе.

**6. Выбор и альтернативы:** Квитанция оценки не равна разрешению публикации. Не принимать только декларативное поле APPROVED.

**7. Источники:** W3C PROV-DM §5.1–5.2, Luc Moreau, Paolo Missier; NIST SP 800-162 §2–3, Vincent Hu и соавторы; Kung, Robinson 1981 §2–3 (см. библиографию CMP-06/08).

**8. Оракулы испытаний**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| KB-03-T1 | review mismatch → CONFLICT | NOT_RUN |
| KB-03-T2 | self-review → DENIED | NOT_RUN |
| KB-03-T3 | REJECTED → BLOCKED | NOT_RUN |
| KB-03-T4 | critical>0 → BLOCKED | NOT_RUN |
| KB-03-T5 | валидная квитанция → ApprovedCandidate | NOT_RUN |

#### CMP-14.04 — Проверка полноты графа и индекса / ALINA-CMP14-ALG04

**1. Назначение:** Проверка полноты графа и индекса. Трасса TZ-M05/M12, TZ-T05/T12.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| ApprovedCandidate | Policy, immutable manifest, review receipt, deadline | VerifiedKBAssembly → 14.05 | CMP-04/06/07 stores |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| graph_digest | hex64 | граф |
| index_digest | hex64 | индекс |
| expected_keys | set | состав |
| indexed_keys | set | факт |
| source_versions | list | версии |

Источники: предыдущий подблок, CMP-02, canonical CandidateStore, CMP-13, CMP-04/06/07, KBStore. Постоянные: ALG04, schema enum, типы ошибок. Условно-постоянные: snapshot, политика, критерии, профиль. Оперативные: переменные таблицы, изолированные по tenant и попытке.

**3. Выход:** VerifiedKBAssembly → 14.05; нарушение → DomainError, без неразрешённой публикации.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["ApprovedCandidate"] --> B["ProjectionIntegrityGate"]
 B -->|"Проверка"| C["CMP-04/06/07 stores"]
 C -->|"Scoped result"| B
 B -->|"VerifiedKBAssembly"| D["14.05"]
 B -->|"DomainError"| X["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ProjectionIntegrityGate {
  +execute(ApprovedCandidate input) TypedResult
 }
 ProjectionIntegrityGate ..> ApprovedCandidate
 ProjectionIntegrityGate ..> VerifiedKBAssembly
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as ProjectionIntegrityGate
 participant C as CMP-04/06/07 stores
 participant D as 14.05
 A->>B: ApprovedCandidate
 B->>C: Проверить graph snapshot и provenance
 C-->>B: scoped result
 B->>B: Проверить READY index и binding graph
 B->>B: Сверить состав источников и ожидаемые ключи
 alt checks pass
  B-->>D: VerifiedKBAssembly
 else checks fail
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Граф целостен
 Checked --> Processed: Версии согласованы
 Processed --> Ready: Множества совпадают
 Received --> Rejected: invalid
 Checked --> Rejected: failure
 Processed --> Rejected: fence failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** publish_ready=graph_valid∧index_READY∧S_expected=S_actual∧all_sources_resolved; O(B+V+E+N).

**5. Алгоритм**

<details>
<summary><strong>Блок-схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить graph snapshot и provenance"]
 A --> Q{"Граф целостен?"}
 Q -->|Да| B["Проверить READY index и binding graph"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Версии согласованы?"}
 W -->|Да| C["Сверить состав источников и ожидаемые ключи"]
 W -->|Нет| X
 C --> R{"Множества совпадают?"}
 R -->|Да| O["VerifiedKBAssembly"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод: validate(input,ctx); check_deadline(); Проверить graph snapshot и provenance; require(Граф целостен); Проверить READY index и binding graph; require(Версии согласованы); Сверить состав источников и ожидаемые ключи; require(Множества совпадают); return validated output. При ошибке отменить незавершённую транзакцию, проверить receipt при неопределённом исходе.

**6. Выбор и альтернативы:** Равенство counts недостаточно. Авторитетный inventory должен быть закреплён в manifest; выборочный индекс не выдавать как полный.

**7. Источники:** W3C PROV-DM §5.1–5.2, Luc Moreau, Paolo Missier; NIST SP 800-162 §2–3, Vincent Hu и соавторы; Kung, Robinson 1981 §2–3 (см. библиографию CMP-06/08).

**8. Оракулы испытаний**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| KB-04-T1 | index REVIEW_REQUIRED → BLOCKED | NOT_RUN |
| KB-04-T2 | равные counts разные IDs → CONFLICT | NOT_RUN |
| KB-04-T3 | orphan edge → BLOCKED | NOT_RUN |
| KB-04-T4 | скрытый источник → DENIED | NOT_RUN |
| KB-04-T5 | полное совпадение → VerifiedKBAssembly | NOT_RUN |

#### CMP-14.05 — Формирование версии и манифеста / ALINA-CMP14-ALG05

**1. Назначение:** Формирование версии и манифеста. Трасса TZ-M05/M12, TZ-T05/T12.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| VerifiedKBAssembly | Policy, immutable manifest, review receipt, deadline | StagedKBVersion → 14.06 | KBStore, canonical serializer |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| kb_id | string | ключ |
| version | string | новая версия |
| manifest_sha256 | hex64 | хеш |
| policy_revision | string | политика |
| review_receipt_id | string | review |

Источники: предыдущий подблок, CMP-02, canonical CandidateStore, CMP-13, CMP-04/06/07, KBStore. Постоянные: ALG05, schema enum, типы ошибок. Условно-постоянные: snapshot, политика, критерии, профиль. Оперативные: переменные таблицы, изолированные по tenant и попытке.

**3. Выход:** StagedKBVersion → 14.06; нарушение → DomainError, без неразрешённой публикации.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["VerifiedKBAssembly"] --> B["KBVersionAssembler"]
 B -->|"Проверка"| C["KBStore, canonical serializer"]
 C -->|"Scoped result"| B
 B -->|"StagedKBVersion"| D["14.06"]
 B -->|"DomainError"| X["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class KBVersionAssembler {
  +execute(VerifiedKBAssembly input) TypedResult
 }
 KBVersionAssembler ..> VerifiedKBAssembly
 KBVersionAssembler ..> StagedKBVersion
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as KBVersionAssembler
 participant C as KBStore, canonical serializer
 participant D as 14.06
 A->>B: VerifiedKBAssembly
 B->>C: Сформировать immutable manifest
 C-->>B: scoped result
 B->>B: Назначить уникальную версию
 B->>B: Проверить KBVersion и ссылки
 alt checks pass
  B-->>D: StagedKBVersion
 else checks fail
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Сериализация однозначна
 Checked --> Processed: Нет конфликта ключа
 Processed --> Ready: Обязательные поля соблюдены
 Received --> Rejected: invalid
 Checked --> Rejected: failure
 Processed --> Rejected: fence failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** digest=SHA256(canonical(tenant,kb,version,sources,graph,index,review,policy)); O(B+S log S).

**5. Алгоритм**

<details>
<summary><strong>Блок-схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Сформировать immutable manifest"]
 A --> Q{"Сериализация однозначна?"}
 Q -->|Да| B["Назначить уникальную версию"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Нет конфликта ключа?"}
 W -->|Да| C["Проверить KBVersion и ссылки"]
 W -->|Нет| X
 C --> R{"Обязательные поля соблюдены?"}
 R -->|Да| O["StagedKBVersion"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод: validate(input,ctx); check_deadline(); Сформировать immutable manifest; require(Сериализация однозначна); Назначить уникальную версию; require(Нет конфликта ключа); Проверить KBVersion и ссылки; require(Обязательные поля соблюдены); return validated output. При ошибке отменить незавершённую транзакцию, проверить receipt при неопределённом исходе.

**6. Выбор и альтернативы:** Status APPROVED внутренний staging, PUBLISHED только после commit. Смена содержимого создаёт версию, не меняет прежнюю.

**7. Источники:** W3C PROV-DM §5.1–5.2, Luc Moreau, Paolo Missier; NIST SP 800-162 §2–3, Vincent Hu и соавторы; Kung, Robinson 1981 §2–3 (см. библиографию CMP-06/08).

**8. Оракулы испытаний**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| KB-05-T1 | повтор ключа с разным digest → CONFLICT | NOT_RUN |
| KB-05-T2 | отсутствие review ref → INVALID | NOT_RUN |
| KB-05-T3 | пустой состав → INVALID | NOT_RUN |
| KB-05-T4 | изменение источника → новая версия | NOT_RUN |
| KB-05-T5 | валидный manifest → StagedKBVersion | NOT_RUN |

#### CMP-14.06 — Атомарная публикация и переключение активной версии / ALINA-CMP14-ALG06

**1. Назначение:** Атомарная публикация и переключение активной версии. Трасса TZ-M05/M12, TZ-T05/T12.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| StagedKBVersion | Policy, immutable manifest, review receipt, deadline | PublishedKBReceipt → 14.07 | PublicationRepository, CMP-02, CMP-17 |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| expected_active_version | string | CAS |
| active_version | string | head |
| epoch | uint | policy fence |
| receipt | record | квитанция |
| outbox | record | событие |

Источники: предыдущий подблок, CMP-02, canonical CandidateStore, CMP-13, CMP-04/06/07, KBStore. Постоянные: ALG06, schema enum, типы ошибок. Условно-постоянные: snapshot, политика, критерии, профиль. Оперативные: переменные таблицы, изолированные по tenant и попытке.

**3. Выход:** PublishedKBReceipt → 14.07; нарушение → DomainError, без неразрешённой публикации.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["StagedKBVersion"] --> B["PublicationCommit"]
 B -->|"Проверка"| C["PublicationRepository, CMP-02, CMP-17"]
 C -->|"Scoped result"| B
 B -->|"PublishedKBReceipt"| D["14.07"]
 B -->|"DomainError"| X["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class PublicationCommit {
  +execute(StagedKBVersion input) TypedResult
 }
 PublicationCommit ..> StagedKBVersion
 PublicationCommit ..> PublishedKBReceipt
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as PublicationCommit
 participant C as PublicationRepository, CMP-02, CMP-17
 participant D as 14.07
 A->>B: StagedKBVersion
 B->>C: Перепроверить мандат и зависимости
 C-->>B: scoped result
 B->>B: Сравнить active pointer с expected
 B->>B: Атомарно записать PUBLISHED и outbox
 alt checks pass
  B-->>D: PublishedKBReceipt
 else checks fail
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Epoch актуален
 Checked --> Processed: CAS допустим
 Processed --> Ready: Commit подтверждён
 Received --> Rejected: invalid
 Checked --> Rejected: failure
 Processed --> Rejected: fence failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** CAS(head,expected,new)∧epoch_current; atomic(version,head,receipt,outbox).

**5. Алгоритм**

<details>
<summary><strong>Блок-схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Перепроверить мандат и зависимости"]
 A --> Q{"Epoch актуален?"}
 Q -->|Да| B["Сравнить active pointer с expected"]
 Q -->|Нет| X["DomainError"]
 B --> W{"CAS допустим?"}
 W -->|Да| C["Атомарно записать PUBLISHED и outbox"]
 W -->|Нет| X
 C --> R{"Commit подтверждён?"}
 R -->|Да| O["PublishedKBReceipt"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод: validate(input,ctx); check_deadline(); Перепроверить мандат и зависимости; require(Epoch актуален); Сравнить active pointer с expected; require(CAS допустим); Атомарно записать PUBLISHED и outbox; require(Commit подтверждён); return validated output. При ошибке отменить незавершённую транзакцию, проверить receipt при неопределённом исходе.

**6. Выбор и альтернативы:** Для первой версии зарегистрировать genesis по отдельному ADR. Нельзя публиковать частично. Повтор по ключу возвращает receipt только при актуальном доступе.

**7. Источники:** W3C PROV-DM §5.1–5.2, Luc Moreau, Paolo Missier; NIST SP 800-162 §2–3, Vincent Hu и соавторы; Kung, Robinson 1981 §2–3 (см. библиографию CMP-06/08).

**8. Оракулы испытаний**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| KB-06-T1 | две публикации → одна CAS победа | NOT_RUN |
| KB-06-T2 | отзыв до commit → DENIED | NOT_RUN |
| KB-06-T3 | сбой outbox → rollback | NOT_RUN |
| KB-06-T4 | повтор → без дублей | NOT_RUN |
| KB-06-T5 | валидный commit → PublishedKBReceipt | NOT_RUN |

#### CMP-14.07 — Выдача версии и уведомление потребителей / ALINA-CMP14-ALG07

**1. Назначение:** Выдача версии и уведомление потребителей. Трасса TZ-M05/M12, TZ-T05/T12.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| PublishedKBReceipt | Policy, immutable manifest, review receipt, deadline | CMP14Result → Authorized caller | KBStore, CMP-08/10/15/16 |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| kb_version | KBVersion | результат |
| receipt | record | доказательство |
| epoch | uint | ревокация |
| trace_id | string | аудит |

Источники: предыдущий подблок, CMP-02, canonical CandidateStore, CMP-13, CMP-04/06/07, KBStore. Постоянные: ALG07, schema enum, типы ошибок. Условно-постоянные: snapshot, политика, критерии, профиль. Оперативные: переменные таблицы, изолированные по tenant и попытке.

**3. Выход:** CMP14Result → Authorized caller; нарушение → DomainError, без неразрешённой публикации.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["PublishedKBReceipt"] --> B["PublishedVersionGate"]
 B -->|"Проверка"| C["KBStore, CMP-08/10/15/16"]
 C -->|"Scoped result"| B
 B -->|"CMP14Result"| D["Authorized caller"]
 B -->|"DomainError"| X["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class PublishedVersionGate {
  +execute(PublishedKBReceipt input) TypedResult
 }
 PublishedVersionGate ..> PublishedKBReceipt
 PublishedVersionGate ..> CMP14Result
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as PublishedVersionGate
 participant C as KBStore, CMP-08/10/15/16
 participant D as Authorized caller
 A->>B: PublishedKBReceipt
 B->>C: Проверить квитанцию публикации
 C-->>B: scoped result
 B->>B: Сверить текущий доступ
 B->>B: Выдать версию и доставить событие
 alt checks pass
  B-->>D: CMP14Result
 else checks fail
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Запись durable
 Checked --> Processed: Права актуальны
 Processed --> Ready: Binding согласован
 Received --> Rejected: invalid
 Checked --> Rejected: failure
 Processed --> Rejected: fence failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** release=published∧receipt_valid∧current_policy. O(S) revalidation.

**5. Алгоритм**

<details>
<summary><strong>Блок-схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить квитанцию публикации"]
 A --> Q{"Запись durable?"}
 Q -->|Да| B["Сверить текущий доступ"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Права актуальны?"}
 W -->|Да| C["Выдать версию и доставить событие"]
 W -->|Нет| X
 C --> R{"Binding согласован?"}
 R -->|Да| O["CMP14Result"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод: validate(input,ctx); check_deadline(); Проверить квитанцию публикации; require(Запись durable); Сверить текущий доступ; require(Права актуальны); Выдать версию и доставить событие; require(Binding согласован); return validated output. При ошибке отменить незавершённую транзакцию, проверить receipt при неопределённом исходе.

**6. Выбор и альтернативы:** Событие доставки идемпотентно; потребители повторно проверяют политику. Не раскрывать состав KB без мандата.

**7. Источники:** W3C PROV-DM §5.1–5.2, Luc Moreau, Paolo Missier; NIST SP 800-162 §2–3, Vincent Hu и соавторы; Kung, Robinson 1981 §2–3 (см. библиографию CMP-06/08).

**8. Оракулы испытаний**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| KB-07-T1 | нет receipt → BLOCKED | NOT_RUN |
| KB-07-T2 | отзыв → DENIED | NOT_RUN |
| KB-07-T3 | чужой читатель → DENIED | NOT_RUN |
| KB-07-T4 | повтор event → idempotent | NOT_RUN |
| KB-07-T5 | валидный результат → CMP14Result | NOT_RUN |

#### CMP-14.08 — Отзыв, устаревание и хранение версий / ALINA-CMP14-ALG08

**1. Назначение:** Отзыв, устаревание и хранение версий. Трасса TZ-M05/M12, TZ-T05/T12.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| AuthorizedLifecycleCommand | Policy, immutable manifest, review receipt, deadline | LifecycleReceipt → Authorized caller | KBStore, CMP-02, dependency registry |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| status | enum | APPROVED PUBLISHED DEPRECATED REVOKED |
| revocation_epoch | uint | счётчик |
| reason | string | причина |
| dependent_refs | set | зависимости |
| retention_policy | string | срок |

Источники: предыдущий подблок, CMP-02, canonical CandidateStore, CMP-13, CMP-04/06/07, KBStore. Постоянные: ALG08, schema enum, типы ошибок. Условно-постоянные: snapshot, политика, критерии, профиль. Оперативные: переменные таблицы, изолированные по tenant и попытке.

**3. Выход:** LifecycleReceipt → Authorized caller; нарушение → DomainError, без неразрешённой публикации.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["AuthorizedLifecycleCommand"] --> B["LifecyclePolicy"]
 B -->|"Проверка"| C["KBStore, CMP-02, dependency registry"]
 C -->|"Scoped result"| B
 B -->|"LifecycleReceipt"| D["Authorized caller"]
 B -->|"DomainError"| X["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class LifecyclePolicy {
  +execute(AuthorizedLifecycleCommand input) TypedResult
 }
 LifecyclePolicy ..> AuthorizedLifecycleCommand
 LifecyclePolicy ..> LifecycleReceipt
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as LifecyclePolicy
 participant C as KBStore, CMP-02, dependency registry
 participant D as Authorized caller
 A->>B: AuthorizedLifecycleCommand
 B->>C: Проверить отдельный lifecycle мандат
 C-->>B: scoped result
 B->>B: Атомарно изменить статус и epoch
 B->>B: Инвалидировать зависимые планы и конфигурации
 alt checks pass
  B-->>D: LifecycleReceipt
 else checks fail
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Действие разрешено
 Checked --> Processed: Переход допустим
 Processed --> Ready: Квитанция сохранена
 Received --> Rejected: invalid
 Checked --> Rejected: failure
 Processed --> Rejected: fence failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** epoch_new>epoch_old для revoke; deny if revoked or epoch stale. O(D) уведомлений, deny не ждёт их доставки.

**5. Алгоритм**

<details>
<summary><strong>Блок-схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить отдельный lifecycle мандат"]
 A --> Q{"Действие разрешено?"}
 Q -->|Да| B["Атомарно изменить статус и epoch"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Переход допустим?"}
 W -->|Да| C["Инвалидировать зависимые планы и конфигурации"]
 W -->|Нет| X
 C --> R{"Квитанция сохранена?"}
 R -->|Да| O["LifecycleReceipt"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод: validate(input,ctx); check_deadline(); Проверить отдельный lifecycle мандат; require(Действие разрешено); Атомарно изменить статус и epoch; require(Переход допустим); Инвалидировать зависимые планы и конфигурации; require(Квитанция сохранена); return validated output. При ошибке отменить незавершённую транзакцию, проверить receipt при неопределённом исходе.

**6. Выбор и альтернативы:** Это внутренний проект, не публичный CMP14Request: он только publish. Revoke/deprecate/archive требуют отдельного контракта. Не удалять evidence и не восстанавливать REVOKED автоматически.

**7. Источники:** W3C PROV-DM §5.1–5.2, Luc Moreau, Paolo Missier; NIST SP 800-162 §2–3, Vincent Hu и соавторы; Kung, Robinson 1981 §2–3 (см. библиографию CMP-06/08).

**8. Оракулы испытаний**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| KB-08-T1 | отзыв → зависимый read DENIED | NOT_RUN |
| KB-08-T2 | stale epoch → DENIED | NOT_RUN |
| KB-08-T3 | повтор revoke → idempotent | NOT_RUN |
| KB-08-T4 | неразрешённое архивирование → DENIED | NOT_RUN |
| KB-08-T5 | валидный переход → LifecycleReceipt | NOT_RUN |

### CMP-14 — информационная модель и жизненный цикл

<details>
<summary><strong>ERD</strong> — раскрыть схему</summary>

```mermaid
erDiagram
 KB ||--o{ KB_VERSION : owns
 KB_VERSION ||--|{ KB_MEMBER : contains
 KB_VERSION ||--o| ACTIVE_KB : points
 KB_VERSION ||--o{ LIFECYCLE_EVENT : records
 KB_VERSION {
 string tenant_id PK
 string kb_id PK
 string version PK
 string manifest_sha256
 string status
 }
 KB_MEMBER {
 string tenant_id PK
 string kb_id PK
 string version PK
 string source_id PK
 string edition_id PK
 }
 ACTIVE_KB {
 string tenant_id PK
 string kb_id PK
 string version FK
 }
 LIFECYCLE_EVENT {
 string tenant_id PK
 string event_id PK
 string kb_version FK
 int epoch
 }
```

</details>

<details>
<summary><strong>Автомат статусов KB</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Approved
 Approved --> Published: authorized atomic publish
 Approved --> Revoked: revoke
 Published --> Deprecated: authorized replacement
 Published --> Revoked: revoke
 Deprecated --> Revoked: revoke
 Revoked --> [*]
```

</details>


| Порт | Вход | Выход |
|---|---|---|
| publish | CMP14Request | CMP14Result |
| success | durable publication receipt | KBVersion PUBLISHED |
| lifecycle internal | separate authorized command | LifecycleReceipt, proposed |
| failure | rejected gate | DomainError |

Инварианты: composite tenant/kb/version keys; active pointer только к PUBLISHED, при отзыве очистить или заменить его только авторизованной транзакцией. Старая версия может оставаться PUBLISHED, пока отдельное решение не переведёт в DEPRECATED; допустимость чтения определяется политикой и статусом. REVOKED терминален. Отзыв источника инвалидирует зависимые KB и планы по проверке актуального epoch, независимо от задержки outbox. Архивирование не равно удалению, retention и legal hold требуют отдельного согласования.

**ПМИ:** проверять линейризуемость CAS, гонки публикации/отзыва, отсутствие partial publication, cross-tenant leakage, durability receipt и idempotency. Метрики publication latency p95, outbox lag, доля конфликтов, число stale reads (0 в обязательных отрицательных тестах), полнота inventory. Пороги OPEN. 40 оракулов NOT_RUN.

**Источники:** [W3C PROV-DM](https://www.w3.org/TR/prov-dm/) (Luc Moreau, Paolo Missier), [NIST ABAC](https://csrc.nist.gov/pubs/sp/800/162/upd2/final) (Vincent Hu, David Ferraiolo, Richard Kuhn и соавторы), [Kung, Robinson 1981](https://www.cs.cmu.edu/afs/cs.cmu.edu/academic/class/15712-s05/www/readings/kung81.pdf), optimistic concurrency. Ограничения проекта не являются утверждениями авторов.

**Открытые ADR:** genesis, canonical digest, отдельный lifecycle port, policy fence между stores, retention, authoritative inventory. Формальная экспертиза ГОСТ Р 59795-2021 и ГОСТ 19.701-90 не завершена. Реализация и квалификация NOT_QUALIFIED.

## CMP-15 — Config Registry (MVP)
**Трасса:** TZ-M09, TZ-M16 → TZ-T09, TZ-T16; ADR-FTH-006, ADR-FTH-009, ADR-FTH-010; источники: [JCS](https://www.rfc-editor.org/rfc/rfc8785.html#section-3), [PROV](https://www.w3.org/TR/prov-dm/#term-Derivation), [NIST](https://doi.org/10.6028/NIST.AI.600-1). Контракт: `CMP15Request` / `CMP15Result`.

### DFD
```mermaid
flowchart TD
  A["Agent Designers"] -->|"KB + Prompt + RAG + Model + receipt"| C["CMP-15 Config Registry"]
  C -->|"check compatibility, canonicalize and hash tuple"| X["ManifestVerifier"]
  X -->|"bounded result"| C
  C -->|"store approved binding only with approval, rollback rechecks current policy"| D[("ConfigStore")]
  D -->|"agent_id + manifest_sha256"| C
  C -->|"AgentDesignManifest or DomainError"| A
```
### UML class (проектный интерфейс)
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ConfigRegistryService {
  +bind_config(CMP15Request request) CMP15Result
 }
 class ManifestVerifier {
  +applyAuthorized()
 }
 class ConfigStore {
  +readScoped()
  +persistReceipt()
 }
 ConfigRegistryService --> ManifestVerifier : invokes
 ConfigRegistryService --> ConfigStore : scoped persistence
 ConfigRegistryService ..> CMP15Request
 ConfigRegistryService ..> CMP15Result
```

</details>
### UML sequence
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Agent Designers
 participant C as CMP-15
 participant P as Policy and Audit
 participant X as ManifestVerifier
 participant D as ConfigStore
 A->>C: bind_config request
 C->>P: verify authority and epoch
 alt denied or stale
  C-->>A: typed error, redacted trace
 else permitted
  C->>X: validate tuple, immutable versions and matching eval digest
  X-->>C: check compatibility, canonicalize and hash tuple
  C->>P: recheck dependencies and receipt
  alt gate fails
   C-->>A: BLOCKED or REVIEW_REQUIRED
  else gate passes
   C->>D: store approved binding only with approval, rollback rechecks current policy
   D-->>C: durable result or receipt
   C-->>A: AgentDesignManifest
  end
 end
```

</details>
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + agent_id + manifest_sha256`; основная идентичность: `agent_id + manifest_sha256`. Логические PK/FK/кардинальности: Manifest:(tenant,agent,digest) FK KB/prompt/RAG refs; Binding FK manifest + principal.
- Алгоритм: validate tuple, immutable versions and matching eval digest → check compatibility; canonicalize and hash tuple → store approved binding only with approval; rollback rechecks current policy.
- Расчёт: fingerprint = SHA256(canonical immutable tuple); approval only same digest. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: modified tuple or revoked KB → DENIED.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `AgentDesignManifest`, привязанный к `agent_id + manifest_sha256`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T09, TZ-T16; runtime NOT_RUN.

### CMP-15 — детализация 15.01–15.08 (09.12.2026)

**DESIGN / REVIEW_REQUIRED.** TZ-M09/M16 → TZ-T09/T16, ADR-FTH-006/009/010. CMP15Request содержит ctx, kb, prompt, rag, model_revision, receipt. CMP15Result возвращает AgentDesignManifest. Целевой agent_id не указан во входе: требуется доверенный серверный binding, иначе BLOCKED. Не расширять публичный контракт без ADR. [Системный промпт FATHER](ALINA_FATHER_SYSTEM_PROMPT_v0.1.md) остаётся CANDIDATE до независимой оценки.

<details>
<summary><strong>Структурная схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["Config tuple and receipt"] --> B["15.01 Admission"]
 B --> C["15.02 Dependencies"]
 C --> D["15.03 Compatibility"]
 D --> E["15.04 Fingerprint"]
 E --> F["15.05 Evaluation"]
 F --> G["15.06 Manifest commit"]
 G --> H["15.07 Authorized release"]
 H --> I["AgentDesignManifest"]
 I --> J["15.08 Separate lifecycle"]
 B & C & D & E & F & G & H --> X["DomainError"]
```

</details>


**Общие условия:** tenant, principal, purpose, agent_id, policy revision, revocation epoch, deadline, trace_id закреплены во внутренних DTO. Версии immutable, никакого mutable latest. При отсутствии обязательной квитанции или актуального допуска нет разрешающей выдачи. Пределы ресурсов и retention OPEN.

#### CMP-15.01 — Авторизация связывания конфигурации / ALINA-CMP15-ALG01

**1. Назначение:** Авторизация связывания конфигурации. Трасса TZ-M09/M16, TZ-T09/T16.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| CMP15Request | Policy, immutable versions, evaluation receipt, deadline | AuthorizedBinding → 15.02 | CMP-02 Policy, agent registry |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| ctx | ServerContext | контекст |
| agent_id | string | серверная привязка |
| receipt | EvaluationReceipt | оценка |
| epoch | uint | отзыв |

Источники: предыдущий подблок, CMP-02, CMP-11/12/14, ModelRegistry, CMP-13, ConfigStore. Постоянные: ALG01, schema enum, типы ошибок. Условно-постоянные: immutable tuple, профиль, policy, budget. Оперативные: переменные таблицы, изолированные по tenant и попытке.

**3. Выход:** AuthorizedBinding → 15.02; нарушение → DomainError, без неразрешённой конфигурации.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["CMP15Request"] --> B["ConfigAdmission"]
 B -->|"Проверка"| C["CMP-02 Policy, agent registry"]
 C -->|"Scoped result"| B
 B -->|"AuthorizedBinding"| D["15.02"]
 B -->|"DomainError"| X["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ConfigAdmission {
  +execute(CMP15Request input) TypedResult
 }
 ConfigAdmission ..> CMP15Request
 ConfigAdmission ..> AuthorizedBinding
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as ConfigAdmission
 participant C as CMP-02 Policy, agent registry
 participant D as 15.02
 A->>B: CMP15Request
 B->>C: Проверить DTO и мандат
 C-->>B: scoped result
 B->>B: Разрешить целевой agent_id через сервер
 B->>B: Закрепить tenant и policy epoch
 alt checks pass
  B-->>D: AuthorizedBinding
 else checks fail
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Право bind_config есть
 Checked --> Processed: Цель однозначна
 Processed --> Ready: Мандат актуален
 Received --> Rejected: invalid
 Checked --> Rejected: failure
 Processed --> Rejected: fence failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** allow=valid∧authorized∧agent_bound∧current_epoch.

**5. Алгоритм**

<details>
<summary><strong>Блок-схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить DTO и мандат"]
 A --> Q{"Право bind_config есть?"}
 Q -->|Да| B["Разрешить целевой agent_id через сервер"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Цель однозначна?"}
 W -->|Да| C["Закрепить tenant и policy epoch"]
 W -->|Нет| X
 C --> R{"Мандат актуален?"}
 R -->|Да| O["AuthorizedBinding"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод: validate(input,ctx); check_deadline(); Проверить DTO и мандат; require(Право bind_config есть); Разрешить целевой agent_id через сервер; require(Цель однозначна); Закрепить tenant и policy epoch; require(Мандат актуален); return validated output. При неопределённом исходе проверить receipt, не повторять запись вслепую.

**6. Выбор и альтернативы:** agent_id отсутствует в CMP15Request, разрешается только по авторизованному серверному контексту. Не угадывать по principal; при неоднозначности BLOCKED. Требуется ADR.

**7. Источники:** RFC 8785 §3, Anders Rundgren, Brady Jordan, Samuel Erdtman; W3C PROV-DM §5.1–5.2, Luc Moreau, Paolo Missier; NIST SP 800-162 §2–3, Vincent Hu и соавторы; Kung, Robinson 1981 §2–3 (CMP-06/08).

**8. Оракулы испытаний**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| CFG-01-T1 | чужой tenant → DENIED | NOT_RUN |
| CFG-01-T2 | нет agent binding → BLOCKED | NOT_RUN |
| CFG-01-T3 | две цели → BLOCKED | NOT_RUN |
| CFG-01-T4 | отзыв → DENIED | NOT_RUN |
| CFG-01-T5 | валидный запрос → AuthorizedBinding | NOT_RUN |

#### CMP-15.02 — Разрешение неизменяемых версий / ALINA-CMP15-ALG02

**1. Назначение:** Разрешение неизменяемых версий. Трасса TZ-M09/M16, TZ-T09/T16.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| AuthorizedBinding | Policy, immutable versions, evaluation receipt, deadline | PinnedDependencies → 15.03 | CMP-11/12/14 stores, ModelRegistry |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| kb | KBVersion | база |
| prompt | PromptTemplateVersion | шаблон |
| rag | RAGProfileVersion | профиль |
| model_revision | string | версия |
| dependency_digests | set | хеши |

Источники: предыдущий подблок, CMP-02, CMP-11/12/14, ModelRegistry, CMP-13, ConfigStore. Постоянные: ALG02, schema enum, типы ошибок. Условно-постоянные: immutable tuple, профиль, policy, budget. Оперативные: переменные таблицы, изолированные по tenant и попытке.

**3. Выход:** PinnedDependencies → 15.03; нарушение → DomainError, без неразрешённой конфигурации.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["AuthorizedBinding"] --> B["DependencyResolver"]
 B -->|"Проверка"| C["CMP-11/12/14 stores, ModelRegistry"]
 C -->|"Scoped result"| B
 B -->|"PinnedDependencies"| D["15.03"]
 B -->|"DomainError"| X["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class DependencyResolver {
  +execute(AuthorizedBinding input) TypedResult
 }
 DependencyResolver ..> AuthorizedBinding
 DependencyResolver ..> PinnedDependencies
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as DependencyResolver
 participant C as CMP-11/12/14 stores, ModelRegistry
 participant D as 15.03
 A->>B: AuthorizedBinding
 B->>C: Загрузить каноничные записи по версиям
 C-->>B: scoped result
 B->>B: Проверить состояния и происхождение
 B->>B: Закрепить локальные artifacts и schema refs
 alt checks pass
  B-->>D: PinnedDependencies
 else checks fail
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Digest и идентичность совпадают
 Checked --> Processed: Все зависимости утверждены и доступны
 Processed --> Ready: Нет mutable tags
 Received --> Rejected: invalid
 Checked --> Rejected: failure
 Processed --> Rejected: fence failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** valid_deps=published_KB∧approved_prompt∧approved_rag∧model_resolved∧all_current. O(B+S).

**5. Алгоритм**

<details>
<summary><strong>Блок-схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Загрузить каноничные записи по версиям"]
 A --> Q{"Digest и идентичность совпадают?"}
 Q -->|Да| B["Проверить состояния и происхождение"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Все зависимости утверждены и доступны?"}
 W -->|Да| C["Закрепить локальные artifacts и schema refs"]
 W -->|Нет| X
 C --> R{"Нет mutable tags?"}
 R -->|Да| O["PinnedDependencies"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод: validate(input,ctx); check_deadline(); Загрузить каноничные записи по версиям; require(Digest и идентичность совпадают); Проверить состояния и происхождение; require(Все зависимости утверждены и доступны); Закрепить локальные artifacts и schema refs; require(Нет mutable tags); return validated output. При неопределённом исходе проверить receipt, не повторять запись вслепую.

**6. Выбор и альтернативы:** Входные DTO не доверенные сами по себе. RAG status хоть и optional по schema, gate требует APPROVED. Системный промпт FATHER пока CANDIDATE, не может активироваться.

**7. Источники:** RFC 8785 §3, Anders Rundgren, Brady Jordan, Samuel Erdtman; W3C PROV-DM §5.1–5.2, Luc Moreau, Paolo Missier; NIST SP 800-162 §2–3, Vincent Hu и соавторы; Kung, Robinson 1981 §2–3 (CMP-06/08).

**8. Оракулы испытаний**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| CFG-02-T1 | KB REVOKED → DENIED | NOT_RUN |
| CFG-02-T2 | prompt CANDIDATE → BLOCKED | NOT_RUN |
| CFG-02-T3 | rag status missing → BLOCKED | NOT_RUN |
| CFG-02-T4 | подмена model digest → CONFLICT | NOT_RUN |
| CFG-02-T5 | валидные версии → PinnedDependencies | NOT_RUN |

#### CMP-15.03 — Проверка совместимости компонентов и бюджета / ALINA-CMP15-ALG03

**1. Назначение:** Проверка совместимости компонентов и бюджета. Трасса TZ-M09/M16, TZ-T09/T16.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| PinnedDependencies | Policy, immutable versions, evaluation receipt, deadline | CompatibleTuple → 15.04 | ModelRegistry, CMP-07/08/09/10 contracts |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| model_window | uint | окно |
| output_schema_ref | string | схема |
| tool_policy_ref | string | политика |
| rag_mode | enum | режим |
| max_hops | uint | глубина |
| top_k | uint | предел |

Источники: предыдущий подблок, CMP-02, CMP-11/12/14, ModelRegistry, CMP-13, ConfigStore. Постоянные: ALG03, schema enum, типы ошибок. Условно-постоянные: immutable tuple, профиль, policy, budget. Оперативные: переменные таблицы, изолированные по tenant и попытке.

**3. Выход:** CompatibleTuple → 15.04; нарушение → DomainError, без неразрешённой конфигурации.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["PinnedDependencies"] --> B["CompatibilityGate"]
 B -->|"Проверка"| C["ModelRegistry, CMP-07/08/09/10 contracts"]
 C -->|"Scoped result"| B
 B -->|"CompatibleTuple"| D["15.04"]
 B -->|"DomainError"| X["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class CompatibilityGate {
  +execute(PinnedDependencies input) TypedResult
 }
 CompatibilityGate ..> PinnedDependencies
 CompatibilityGate ..> CompatibleTuple
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as CompatibilityGate
 participant C as ModelRegistry, CMP-07/08/09/10 contracts
 participant D as 15.04
 A->>B: PinnedDependencies
 B->>C: Сверить KB и graph/index bindings
 C-->>B: scoped result
 B->>B: Проверить модель, tokenizer и prompt schema
 B->>B: Сузить эффективный бюджет до MVP
 alt checks pass
  B-->>D: CompatibleTuple
 else checks fail
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: RAG связан с точной KB
 Checked --> Processed: Контракты совместимы
 Processed --> Ready: Границы соблюдены
 Received --> Rejected: invalid
 Checked --> Rejected: failure
 Processed --> Rejected: fence failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** effective=min(profile,policy,MVP bounds), top_k≤10, hops≤2, context≤2048; tokens(prompt)+reserve≤window.

**5. Алгоритм**

<details>
<summary><strong>Блок-схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Сверить KB и graph/index bindings"]
 A --> Q{"RAG связан с точной KB?"}
 Q -->|Да| B["Проверить модель, tokenizer и prompt schema"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Контракты совместимы?"}
 W -->|Да| C["Сузить эффективный бюджет до MVP"]
 W -->|Нет| X
 C --> R{"Границы соблюдены?"}
 R -->|Да| O["CompatibleTuple"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод: validate(input,ctx); check_deadline(); Сверить KB и graph/index bindings; require(RAG связан с точной KB); Проверить модель, tokenizer и prompt schema; require(Контракты совместимы); Сузить эффективный бюджет до MVP; require(Границы соблюдены); return validated output. При неопределённом исходе проверить receipt, не повторять запись вслепую.

**6. Выбор и альтернативы:** Не смешивать embedding encoder и генератор. Совместимость с model_revision генератора и отдельным embedding profile проверяется через immutable dependencies.

**7. Источники:** RFC 8785 §3, Anders Rundgren, Brady Jordan, Samuel Erdtman; W3C PROV-DM §5.1–5.2, Luc Moreau, Paolo Missier; NIST SP 800-162 §2–3, Vincent Hu и соавторы; Kung, Robinson 1981 §2–3 (CMP-06/08).

**8. Оракулы испытаний**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| CFG-03-T1 | rag KB mismatch → CONFLICT | NOT_RUN |
| CFG-03-T2 | hops>2 без narrowing → BLOCKED | NOT_RUN |
| CFG-03-T3 | output schema incompatible → BLOCKED | NOT_RUN |
| CFG-03-T4 | tool override → DENIED | NOT_RUN |
| CFG-03-T5 | совместимый tuple → CompatibleTuple | NOT_RUN |

#### CMP-15.04 — Канонизация и вычисление отпечатка / ALINA-CMP15-ALG04

**1. Назначение:** Канонизация и вычисление отпечатка. Трасса TZ-M09/M16, TZ-T09/T16.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| CompatibleTuple | Policy, immutable versions, evaluation receipt, deadline | FingerprintedTuple → 15.05 | Canonical serializer, SHA-256 |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| canonical_bytes | bytes | сериализация |
| candidate_sha256 | hex64 | отпечаток |
| agent_id | string | цель |
| policy_revision | string | политика |
| dependency_digests | set | версии |

Источники: предыдущий подблок, CMP-02, CMP-11/12/14, ModelRegistry, CMP-13, ConfigStore. Постоянные: ALG04, schema enum, типы ошибок. Условно-постоянные: immutable tuple, профиль, policy, budget. Оперативные: переменные таблицы, изолированные по tenant и попытке.

**3. Выход:** FingerprintedTuple → 15.05; нарушение → DomainError, без неразрешённой конфигурации.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["CompatibleTuple"] --> B["ManifestHasher"]
 B -->|"Проверка"| C["Canonical serializer, SHA-256"]
 C -->|"Scoped result"| B
 B -->|"FingerprintedTuple"| D["15.05"]
 B -->|"DomainError"| X["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ManifestHasher {
  +execute(CompatibleTuple input) TypedResult
 }
 ManifestHasher ..> CompatibleTuple
 ManifestHasher ..> FingerprintedTuple
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as ManifestHasher
 participant C as Canonical serializer, SHA-256
 participant D as 15.05
 A->>B: CompatibleTuple
 B->>C: Собрать immutable tuple без self digest
 C-->>B: scoped result
 B->>B: Канонизировать payload по закреплённому профилю
 B->>B: Вычислить SHA-256 и сверить ID
 alt checks pass
  B-->>D: FingerprintedTuple
 else checks fail
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Поля определены однозначно
 Checked --> Processed: Сериализация воспроизводима
 Processed --> Ready: Хеш корректен
 Received --> Rejected: invalid
 Checked --> Rejected: failure
 Processed --> Rejected: fence failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** candidate_digest=SHA256(JCS(candidate_payload)), O(B+F log F) при сортировке F keys. Поля receipt/status исключаются из candidate digest, чтобы избежать циклической зависимости.

**5. Алгоритм**

<details>
<summary><strong>Блок-схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Собрать immutable tuple без self digest"]
 A --> Q{"Поля определены однозначно?"}
 Q -->|Да| B["Канонизировать payload по закреплённому профилю"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Сериализация воспроизводима?"}
 W -->|Да| C["Вычислить SHA-256 и сверить ID"]
 W -->|Нет| X
 C --> R{"Хеш корректен?"}
 R -->|Да| O["FingerprintedTuple"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод: validate(input,ctx); check_deadline(); Собрать immutable tuple без self digest; require(Поля определены однозначно); Канонизировать payload по закреплённому профилю; require(Сериализация воспроизводима); Вычислить SHA-256 и сверить ID; require(Хеш корректен); return validated output. При неопределённом исходе проверить receipt, не повторять запись вслепую.

**6. Выбор и альтернативы:** Отдельно envelope digest для receipt/status и canonical candidate digest для оценки. Формат manifest_sha256 должен быть согласован ADR; не принимать несовпадающий digest.

**7. Источники:** RFC 8785 §3, Anders Rundgren, Brady Jordan, Samuel Erdtman; W3C PROV-DM §5.1–5.2, Luc Moreau, Paolo Missier; NIST SP 800-162 §2–3, Vincent Hu и соавторы; Kung, Robinson 1981 §2–3 (CMP-06/08).

**8. Оракулы испытаний**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| CFG-04-T1 | перестановка ключей → тот же digest | NOT_RUN |
| CFG-04-T2 | изменение модели → иной digest | NOT_RUN |
| CFG-04-T3 | NaN → INVALID | NOT_RUN |
| CFG-04-T4 | неоднозначная unicode обработка → BLOCKED | NOT_RUN |
| CFG-04-T5 | валидная канонизация → FingerprintedTuple | NOT_RUN |

#### CMP-15.05 — Проверка квитанции независимой оценки / ALINA-CMP15-ALG05

**1. Назначение:** Проверка квитанции независимой оценки. Трасса TZ-M09/M16, TZ-T09/T16.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| FingerprintedTuple | Policy, immutable versions, evaluation receipt, deadline | ApprovedTuple → 15.06 | CMP-13 ReviewStore |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| receipt_id | string | квитанция |
| candidate_sha256 | hex64 | кандидат |
| author_id | string | автор |
| reviewer_id | string | эксперт |
| critical_defects | uint | дефекты |

Источники: предыдущий подблок, CMP-02, CMP-11/12/14, ModelRegistry, CMP-13, ConfigStore. Постоянные: ALG05, schema enum, типы ошибок. Условно-постоянные: immutable tuple, профиль, policy, budget. Оперативные: переменные таблицы, изолированные по tenant и попытке.

**3. Выход:** ApprovedTuple → 15.06; нарушение → DomainError, без неразрешённой конфигурации.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["FingerprintedTuple"] --> B["EvaluationBindingGate"]
 B -->|"Проверка"| C["CMP-13 ReviewStore"]
 C -->|"Scoped result"| B
 B -->|"ApprovedTuple"| D["15.06"]
 B -->|"DomainError"| X["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class EvaluationBindingGate {
  +execute(FingerprintedTuple input) TypedResult
 }
 EvaluationBindingGate ..> FingerprintedTuple
 EvaluationBindingGate ..> ApprovedTuple
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as EvaluationBindingGate
 participant C as CMP-13 ReviewStore
 participant D as 15.06
 A->>B: FingerprintedTuple
 B->>C: Разрешить каноничный EvaluationReceipt
 C-->>B: scoped result
 B->>B: Проверить independent reviewer и mandatory gates
 B->>B: Сверить policy и критерии
 alt checks pass
  B-->>D: ApprovedTuple
 else checks fail
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Receipt относится к точному tuple
 Checked --> Processed: APPROVED и critical=0
 Processed --> Ready: Оценка актуальна
 Received --> Rejected: invalid
 Checked --> Rejected: failure
 Processed --> Rejected: fence failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** approve=receipt_valid∧digest_match∧independent∧critical=0∧all_mandatory_pass.

**5. Алгоритм**

<details>
<summary><strong>Блок-схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Разрешить каноничный EvaluationReceipt"]
 A --> Q{"Receipt относится к точному tuple?"}
 Q -->|Да| B["Проверить independent reviewer и mandatory gates"]
 Q -->|Нет| X["DomainError"]
 B --> W{"APPROVED и critical=0?"}
 W -->|Да| C["Сверить policy и критерии"]
 W -->|Нет| X
 C --> R{"Оценка актуальна?"}
 R -->|Да| O["ApprovedTuple"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод: validate(input,ctx); check_deadline(); Разрешить каноничный EvaluationReceipt; require(Receipt относится к точному tuple); Проверить independent reviewer и mandatory gates; require(APPROVED и critical=0); Сверить policy и критерии; require(Оценка актуальна); return validated output. При неопределённом исходе проверить receipt, не повторять запись вслепую.

**6. Выбор и альтернативы:** Оценка отдельного промпта или RAG не является оценкой полного agent tuple. Нужна квитанция на точную композицию; approval также не предоставляет эксплуатационный мандат.

**7. Источники:** RFC 8785 §3, Anders Rundgren, Brady Jordan, Samuel Erdtman; W3C PROV-DM §5.1–5.2, Luc Moreau, Paolo Missier; NIST SP 800-162 §2–3, Vincent Hu и соавторы; Kung, Robinson 1981 §2–3 (CMP-06/08).

**8. Оракулы испытаний**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| CFG-05-T1 | receipt на другой tuple → CONFLICT | NOT_RUN |
| CFG-05-T2 | self-review → DENIED | NOT_RUN |
| CFG-05-T3 | critical>0 → BLOCKED | NOT_RUN |
| CFG-05-T4 | нет approval → REVIEW_REQUIRED | NOT_RUN |
| CFG-05-T5 | валидная оценка → ApprovedTuple | NOT_RUN |

#### CMP-15.06 — Неизменяемый манифест и запись binding / ALINA-CMP15-ALG06

**1. Назначение:** Неизменяемый манифест и запись binding. Трасса TZ-M09/M16, TZ-T09/T16.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| ApprovedTuple | Policy, immutable versions, evaluation receipt, deadline | RegisteredManifest → 15.07 | ConfigStore, CMP-02, CMP-17 |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| manifest_sha256 | hex64 | хеш |
| agent_id | string | ключ |
| status | enum | APPROVED |
| evaluation_receipt_id | string | ссылка |
| receipt | record | квитанция |

Источники: предыдущий подблок, CMP-02, CMP-11/12/14, ModelRegistry, CMP-13, ConfigStore. Постоянные: ALG06, schema enum, типы ошибок. Условно-постоянные: immutable tuple, профиль, policy, budget. Оперативные: переменные таблицы, изолированные по tenant и попытке.

**3. Выход:** RegisteredManifest → 15.07; нарушение → DomainError, без неразрешённой конфигурации.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["ApprovedTuple"] --> B["ManifestCommit"]
 B -->|"Проверка"| C["ConfigStore, CMP-02, CMP-17"]
 C -->|"Scoped result"| B
 B -->|"RegisteredManifest"| D["15.07"]
 B -->|"DomainError"| X["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ManifestCommit {
  +execute(ApprovedTuple input) TypedResult
 }
 ManifestCommit ..> ApprovedTuple
 ManifestCommit ..> RegisteredManifest
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as ManifestCommit
 participant C as ConfigStore, CMP-02, CMP-17
 participant D as 15.07
 A->>B: ApprovedTuple
 B->>C: Собрать AgentDesignManifest
 C-->>B: scoped result
 B->>B: Перепроверить текущие права и зависимости
 B->>B: Атомарно сохранить manifest и receipt
 alt checks pass
  B-->>D: RegisteredManifest
 else checks fail
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Схема соблюдена
 Checked --> Processed: Epoch актуален
 Processed --> Ready: Commit подтверждён
 Received --> Rejected: invalid
 Checked --> Rejected: failure
 Processed --> Rejected: fence failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** commit=valid∧current_policy∧deps_valid∧receipt; unique(tenant,agent,manifest_digest).

**5. Алгоритм**

<details>
<summary><strong>Блок-схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Собрать AgentDesignManifest"]
 A --> Q{"Схема соблюдена?"}
 Q -->|Да| B["Перепроверить текущие права и зависимости"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Epoch актуален?"}
 W -->|Да| C["Атомарно сохранить manifest и receipt"]
 W -->|Нет| X
 C --> R{"Commit подтверждён?"}
 R -->|Да| O["RegisteredManifest"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод: validate(input,ctx); check_deadline(); Собрать AgentDesignManifest; require(Схема соблюдена); Перепроверить текущие права и зависимости; require(Epoch актуален); Атомарно сохранить manifest и receipt; require(Commit подтверждён); return validated output. При неопределённом исходе проверить receipt, не повторять запись вслепую.

**6. Выбор и альтернативы:** bind_config регистрирует approved manifest, но не автоматически активирует его. Идемпотентность по полному binding и актуальному допуску; разные payload не overwrites.

**7. Источники:** RFC 8785 §3, Anders Rundgren, Brady Jordan, Samuel Erdtman; W3C PROV-DM §5.1–5.2, Luc Moreau, Paolo Missier; NIST SP 800-162 §2–3, Vincent Hu и соавторы; Kung, Robinson 1981 §2–3 (CMP-06/08).

**8. Оракулы испытаний**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| CFG-06-T1 | подмена manifest → CONFLICT | NOT_RUN |
| CFG-06-T2 | отзыв → DENIED | NOT_RUN |
| CFG-06-T3 | сбой receipt → BLOCKED | NOT_RUN |
| CFG-06-T4 | повтор → одна запись | NOT_RUN |
| CFG-06-T5 | валидный commit → RegisteredManifest | NOT_RUN |

#### CMP-15.07 — Выдача конфигурации и проверка мандата запуска / ALINA-CMP15-ALG07

**1. Назначение:** Выдача конфигурации и проверка мандата запуска. Трасса TZ-M09/M16, TZ-T09/T16.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| RegisteredManifest | Policy, immutable versions, evaluation receipt, deadline | CMP15Result → Authorized caller | ConfigStore, CMP-10, Policy |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| manifest | AgentDesignManifest | результат |
| binding | AgentBinding | мандат |
| policy_revision | string | политика |
| trace_id | string | трасса |

Источники: предыдущий подблок, CMP-02, CMP-11/12/14, ModelRegistry, CMP-13, ConfigStore. Постоянные: ALG07, schema enum, типы ошибок. Условно-постоянные: immutable tuple, профиль, policy, budget. Оперативные: переменные таблицы, изолированные по tenant и попытке.

**3. Выход:** CMP15Result → Authorized caller; нарушение → DomainError, без неразрешённой конфигурации.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["RegisteredManifest"] --> B["ConfigReleaseGate"]
 B -->|"Проверка"| C["ConfigStore, CMP-10, Policy"]
 C -->|"Scoped result"| B
 B -->|"CMP15Result"| D["Authorized caller"]
 B -->|"DomainError"| X["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ConfigReleaseGate {
  +execute(RegisteredManifest input) TypedResult
 }
 ConfigReleaseGate ..> RegisteredManifest
 ConfigReleaseGate ..> CMP15Result
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as ConfigReleaseGate
 participant C as ConfigStore, CMP-10, Policy
 participant D as Authorized caller
 A->>B: RegisteredManifest
 B->>C: Проверить durable receipt
 C-->>B: scoped result
 B->>B: Перепроверить полномочия и status
 B->>B: Передать точный manifest авторизованному caller
 alt checks pass
  B-->>D: CMP15Result
 else checks fail
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Запись подтверждена
 Checked --> Processed: Мандат актуален
 Processed --> Ready: Binding соответствует цели
 Received --> Rejected: invalid
 Checked --> Rejected: failure
 Processed --> Rejected: fence failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** release=approved∧receipt_valid∧current_access. O(S) dependency revalidation.

**5. Алгоритм**

<details>
<summary><strong>Блок-схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить durable receipt"]
 A --> Q{"Запись подтверждена?"}
 Q -->|Да| B["Перепроверить полномочия и status"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Мандат актуален?"}
 W -->|Да| C["Передать точный manifest авторизованному caller"]
 W -->|Нет| X
 C --> R{"Binding соответствует цели?"}
 R -->|Да| O["CMP15Result"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод: validate(input,ctx); check_deadline(); Проверить durable receipt; require(Запись подтверждена); Перепроверить полномочия и status; require(Мандат актуален); Передать точный manifest авторизованному caller; require(Binding соответствует цели); return validated output. При неопределённом исходе проверить receipt, не повторять запись вслепую.

**6. Выбор и альтернативы:** CMP-10 самостоятельно проверяет AgentBinding, scope, purpose и TTL. Регистрация конфигурации не выдаёт права и не создаёт AgentBinding автоматически.

**7. Источники:** RFC 8785 §3, Anders Rundgren, Brady Jordan, Samuel Erdtman; W3C PROV-DM §5.1–5.2, Luc Moreau, Paolo Missier; NIST SP 800-162 §2–3, Vincent Hu и соавторы; Kung, Robinson 1981 §2–3 (CMP-06/08).

**8. Оракулы испытаний**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| CFG-07-T1 | нет receipt → BLOCKED | NOT_RUN |
| CFG-07-T2 | чужой principal → DENIED | NOT_RUN |
| CFG-07-T3 | revoked dependency → DENIED | NOT_RUN |
| CFG-07-T4 | несовместимый agent → CONFLICT | NOT_RUN |
| CFG-07-T5 | валидная выдача → CMP15Result | NOT_RUN |

#### CMP-15.08 — Активация, откат и отзыв конфигураций / ALINA-CMP15-ALG08

**1. Назначение:** Активация, откат и отзыв конфигураций. Трасса TZ-M09/M16, TZ-T09/T16.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| AuthorizedConfigCommand | Policy, immutable versions, evaluation receipt, deadline | ConfigLifecycleReceipt → Authorized caller | ConfigStore, CMP-02, dependency registry |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| active_digest | hex64 | указатель |
| expected_digest | hex64 | CAS |
| target_digest | hex64 | цель |
| epoch | uint | fence |
| operation | enum | activate rollback revoke |

Источники: предыдущий подблок, CMP-02, CMP-11/12/14, ModelRegistry, CMP-13, ConfigStore. Постоянные: ALG08, schema enum, типы ошибок. Условно-постоянные: immutable tuple, профиль, policy, budget. Оперативные: переменные таблицы, изолированные по tenant и попытке.

**3. Выход:** ConfigLifecycleReceipt → Authorized caller; нарушение → DomainError, без неразрешённой конфигурации.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["AuthorizedConfigCommand"] --> B["ConfigLifecycleGate"]
 B -->|"Проверка"| C["ConfigStore, CMP-02, dependency registry"]
 C -->|"Scoped result"| B
 B -->|"ConfigLifecycleReceipt"| D["Authorized caller"]
 B -->|"DomainError"| X["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ConfigLifecycleGate {
  +execute(AuthorizedConfigCommand input) TypedResult
 }
 ConfigLifecycleGate ..> AuthorizedConfigCommand
 ConfigLifecycleGate ..> ConfigLifecycleReceipt
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as ConfigLifecycleGate
 participant C as ConfigStore, CMP-02, dependency registry
 participant D as Authorized caller
 A->>B: AuthorizedConfigCommand
 B->>C: Проверить отдельный lifecycle мандат
 C-->>B: scoped result
 B->>B: Перепроверить целевой manifest и текущие зависимости
 B->>B: Атомарно изменить указатель и audit
 alt checks pass
  B-->>D: ConfigLifecycleReceipt
 else checks fail
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Действие разрешено
 Checked --> Processed: Цель всё ещё допустима
 Processed --> Ready: CAS и receipt подтверждены
 Received --> Rejected: invalid
 Checked --> Rejected: failure
 Processed --> Rejected: fence failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** CAS(active,expected,target)∧current_policy∧deps_valid; revoke invalidates dependent execution immediately through policy fence.

**5. Алгоритм**

<details>
<summary><strong>Блок-схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить отдельный lifecycle мандат"]
 A --> Q{"Действие разрешено?"}
 Q -->|Да| B["Перепроверить целевой manifest и текущие зависимости"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Цель всё ещё допустима?"}
 W -->|Да| C["Атомарно изменить указатель и audit"]
 W -->|Нет| X
 C --> R{"CAS и receipt подтверждены?"}
 R -->|Да| O["ConfigLifecycleReceipt"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод: validate(input,ctx); check_deadline(); Проверить отдельный lifecycle мандат; require(Действие разрешено); Перепроверить целевой manifest и текущие зависимости; require(Цель всё ещё допустима); Атомарно изменить указатель и audit; require(CAS и receipt подтверждены); return validated output. При неопределённом исходе проверить receipt, не повторять запись вслепую.

**6. Выбор и альтернативы:** Внутренний проект, не публичный CMP15Request. Откат не возвращает отозванный manifest или старую политику. Нужны отдельные контракты активации и отзыва, retention OPEN.

**7. Источники:** RFC 8785 §3, Anders Rundgren, Brady Jordan, Samuel Erdtman; W3C PROV-DM §5.1–5.2, Luc Moreau, Paolo Missier; NIST SP 800-162 §2–3, Vincent Hu и соавторы; Kung, Robinson 1981 §2–3 (CMP-06/08).

**8. Оракулы испытаний**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| CFG-08-T1 | откат к REVOKED → DENIED | NOT_RUN |
| CFG-08-T2 | гонка CAS → CONFLICT | NOT_RUN |
| CFG-08-T3 | смена policy → повторная оценка | NOT_RUN |
| CFG-08-T4 | отзыв → запрет нового run | NOT_RUN |
| CFG-08-T5 | валидная активация → ConfigLifecycleReceipt | NOT_RUN |

### CMP-15 — информационная модель и жизненный цикл

<details>
<summary><strong>ERD</strong> — раскрыть схему</summary>

```mermaid
erDiagram
 AGENT ||--o{ DESIGN_MANIFEST : owns
 DESIGN_MANIFEST ||--|{ CONFIG_DEPENDENCY : pins
 DESIGN_MANIFEST ||--o| ACTIVE_CONFIG : selects
 DESIGN_MANIFEST ||--o{ CONFIG_EVENT : records
 AGENT {
 string tenant_id PK
 string agent_id PK
 }
 DESIGN_MANIFEST {
 string tenant_id PK
 string agent_id PK
 string manifest_sha256 PK
 string candidate_sha256
 string evaluation_receipt_id
 string status
 }
 CONFIG_DEPENDENCY {
 string tenant_id PK
 string manifest_sha256 PK
 string dependency_kind PK
 string dependency_digest
 }
 ACTIVE_CONFIG {
 string tenant_id PK
 string agent_id PK
 string manifest_sha256 FK
 }
 CONFIG_EVENT {
 string tenant_id PK
 string event_id PK
 string manifest_sha256 FK
 int epoch
 }
```

</details>

<details>
<summary><strong>Автомат статусов</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Candidate
 Candidate --> Approved: matching evaluation and authorized binding
 Candidate --> Revoked: revoke
 Approved --> Revoked: revoke
 Revoked --> [*]
```

</details>


| Порт | Вход | Выход |
|---|---|---|
| bind_config | CMP15Request | CMP15Result |
| success | exact approved tuple and receipt | AgentDesignManifest APPROVED |
| lifecycle internal | separate activation command | ConfigLifecycleReceipt, proposed |
| failure | rejected gate | DomainError |

Инварианты: composite tenant/agent/digest keys; active pointer только к APPROVED, текущая policy проверяется независимо от исторической оценки. APPROVED не означает активный. Candidate digest без receipt/status исключает циклическое хеширование, полный envelope digest связан с receipt и статусом, точное соответствие manifest_sha256 требует ADR. Мандат AgentBinding независим от manifest. Отзыв распространяется на зависимые run через актуальный policy fence.

**ПМИ:** проверять canonical serialization fixtures, подмену tuple, совместимость KB/prompt/RAG/model, race активации и отзыва, запрещённый rollback, отсутствие cross-tenant leakage, durability и idempotency. Метрики latency p95, conflict rate, stale execution count (0 в отрицательном наборе), полнота provenance. Пороги OPEN. 40 оракулов NOT_RUN.

**Источники:** [RFC 8785 §3](https://www.rfc-editor.org/rfc/rfc8785.html#section-3) — Anders Rundgren, Brady Jordan, Samuel Erdtman; [W3C PROV-DM](https://www.w3.org/TR/prov-dm/) — Luc Moreau, Paolo Missier; [NIST ABAC](https://csrc.nist.gov/pubs/sp/800/162/upd2/final) — Vincent Hu и соавторы; [Kung, Robinson 1981](https://www.cs.cmu.edu/afs/cs.cmu.edu/academic/class/15712-s05/www/readings/kung81.pdf). Проектные решения не являются утверждениями авторов.

**Открытые ADR:** разрешение agent_id, canonical candidate/envelope digest, отдельный lifecycle port, policy fence, ModelRegistry, approved profile bindings. Формальная экспертиза ГОСТ Р 59795-2021 и ГОСТ 19.701-90 не завершена. Реализация и квалификация NOT_QUALIFIED.

## CMP-16 — Knowledge API (MVP)
**Трасса:** TZ-M06, TZ-M12 → TZ-T06, TZ-T12; ADR-FTH-004, ADR-FTH-009; источники: [ABAC](https://csrc.nist.gov/pubs/sp/800/162/upd2/final), [HTTP](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2). Контракт: `CMP16Request` / `CMP16Result`.

### DFD
```mermaid
flowchart TD
  A["Bound agent"] -->|"binding + query"| C["CMP-16 Knowledge API"]
  C -->|"call CMP08/09 with bound KB and budgets"| X["RetrievalPlanner"]
  X -->|"bounded result"| C
  C -->|"recheck current epoch and emit filtered response with receipt"| D[("BindingStore")]
  D -->|"agent_id + kb_id + kb_version"| C
  C -->|"ScopedRetrievalResponse or DomainError"| A
```
### UML class (проектный интерфейс)
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class KnowledgeAPIService {
  +query_agent(CMP16Request request) CMP16Result
 }
 class RetrievalPlanner {
  +applyAuthorized()
 }
 class BindingStore {
  +readScoped()
  +persistReceipt()
 }
 KnowledgeAPIService --> RetrievalPlanner : invokes
 KnowledgeAPIService --> BindingStore : scoped persistence
 KnowledgeAPIService ..> CMP16Request
 KnowledgeAPIService ..> CMP16Result
```

</details>
### UML sequence
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Bound agent
 participant C as CMP-16
 participant P as Policy and Audit
 participant X as RetrievalPlanner
 participant D as BindingStore
 A->>C: query_agent request
 C->>P: verify authority and epoch
 alt denied or stale
  C-->>A: typed error, redacted trace
 else permitted
  C->>X: derive service identity from trusted context, check expiry/scope
  X-->>C: call CMP08/09 with bound KB and budgets
  C->>P: recheck dependencies and receipt
  alt gate fails
   C-->>A: BLOCKED or REVIEW_REQUIRED
  else gate passes
   C->>D: recheck current epoch and emit filtered response with receipt
   D-->>C: durable result or receipt
   C-->>A: ScopedRetrievalResponse
  end
 end
```

</details>
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + agent_id + principal_id`; основная идентичность: `agent_id + kb_id + kb_version`. Логические PK/FK/кардинальности: Binding:(tenant,agent,principal,kb,version) FK KB + principal; access receipt FK binding.
- Алгоритм: derive service identity from trusted context; check expiry/scope → call CMP08/09 with bound KB and budgets → recheck current epoch and emit filtered response with receipt.
- Расчёт: allowed = current policy ∩ binding ∩ all grounds; expires_at > now. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: cross-agent or expired binding → DENIED without metadata.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `ScopedRetrievalResponse`, привязанный к `agent_id + kb_id + kb_version`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T06, TZ-T12; runtime NOT_RUN.

### CMP-16 — детализация 16.01–16.08 (09.12.2026)

**DESIGN / REVIEW_REQUIRED.** TZ-M06/M12 → TZ-T06/T12, ADR-FTH-004/009. Public HTTP draft POST /v1/agents/knowledge/query принимает ScopedRetrievalRequest, внутренний CMP16Request содержит ctx,binding,query. OpenAPI сейчас маркирует CMP-08/09, требуется согласовать adapter trace CMP-16. Агент получает только разрешённые ссылки, не прямой доступ к СУБД. Сайт использует тот же серверный мандат, не создаёт права в браузере.

<details>
<summary><strong>Структурная схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["Agent / Web client"] --> B["16.01 Transport"]
 B --> C["16.02 Binding"]
 C --> D["16.03 Published KB"]
 D --> E["16.04 Budget"]
 E --> F["16.05 CMP-08 Plan"]
 F --> G["16.06 CMP-09 Retrieval"]
 G --> H["16.07 Response"]
 H --> I["16.08 Audit and release"]
 I --> J["ScopedRetrievalResponse"]
 B & C & D & E & F & G & H & I --> X["DomainError"]
```

</details>


**Общие условия:** tenant, principal, purpose, binding, policy revision, revocation epoch, deadline, trace_id закреплены во внутренних DTO. Отсутствие доступа не равно NO_EVIDENCE. Никаких внешних API, глобального fallback, прямых запросов к графовой или векторной СУБД. Пределы нагрузки OPEN.

#### CMP-16.01 — Приём HTTP запроса и транспортный контракт / ALINA-CMP16-ALG01

**1. Назначение:** Приём HTTP запроса и транспортный контракт. Трасса TZ-M06/M12, TZ-T06/T12.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| ScopedRetrievalRequest | Policy, binding, published KB, budget, deadline | AuthenticatedEnvelope → 16.02 | CMP-01 API Gateway |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| query | string | вопрос |
| principal_id | string | заявленный субъект |
| tenant_id | string | tenant |
| trace_id | string | трасса |

Источники: предыдущий подблок, CMP-01/02, BindingStore, CMP-14/15, CMP-08/09, CMP-17. Постоянные: ALG01, schema enum, RetrievalBudget bounds. Условно-постоянные: binding, policy, KB version, profile. Оперативные: переменные таблицы, изолированные по tenant и попытке.

**3. Выход:** AuthenticatedEnvelope → 16.02; нарушение → DomainError, без раскрытия защищённых данных.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["ScopedRetrievalRequest"] --> B["KnowledgeIngress"]
 B -->|"Проверка"| C["CMP-01 API Gateway"]
 C -->|"Scoped result"| B
 B -->|"AuthenticatedEnvelope"| D["16.02"]
 B -->|"DomainError"| X["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class KnowledgeIngress {
  +execute(ScopedRetrievalRequest input) TypedResult
 }
 KnowledgeIngress ..> ScopedRetrievalRequest
 KnowledgeIngress ..> AuthenticatedEnvelope
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as KnowledgeIngress
 participant C as CMP-01 API Gateway
 participant D as 16.02
 A->>B: ScopedRetrievalRequest
 B->>C: Проверить транспортную аутентификацию
 C-->>B: scoped result
 B->>B: Валидировать JSON и пределы
 B->>B: Сопоставить заявленные поля с серверным ctx
 alt checks pass
  B-->>D: AuthenticatedEnvelope
 else checks fail
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Credential действителен
 Checked --> Processed: DTO допустим
 Processed --> Ready: Идентичность совпадает
 Received --> Rejected: invalid
 Checked --> Rejected: failure
 Processed --> Rejected: fence failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** allow=authenticated∧schema_valid∧identity_match. O(B).

**5. Алгоритм**

<details>
<summary><strong>Блок-схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить транспортную аутентификацию"]
 A --> Q{"Credential действителен?"}
 Q -->|Да| B["Валидировать JSON и пределы"]
 Q -->|Нет| X["DomainError"]
 B --> W{"DTO допустим?"}
 W -->|Да| C["Сопоставить заявленные поля с серверным ctx"]
 W -->|Нет| X
 C --> R{"Идентичность совпадает?"}
 R -->|Да| O["AuthenticatedEnvelope"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод: validate(input,ctx); check_deadline(); Проверить транспортную аутентификацию; require(Credential действителен); Валидировать JSON и пределы; require(DTO допустим); Сопоставить заявленные поля с серверным ctx; require(Идентичность совпадает); return validated output. При ошибке прекратить выдачу, записать безопасную диагностику.

**6. Выбор и альтернативы:** HTTP body не создаёт ServerContext. OpenAPI пока x-father-cmp CMP-08/09, адаптер CMP-16 требует трассировки. query max 16384 задаётся внутренним контрактом.

**7. Источники:** NIST SP 800-162 §2–3, Vincent Hu и соавторы; RFC 9110 §9.2.2, Roy Fielding, Mark Nottingham, Julian Reschke; W3C PROV-DM §5.1–5.2, Luc Moreau, Paolo Missier.

**8. Оракулы испытаний**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| API-01-T1 | невалидный credential → 401 | NOT_RUN |
| API-01-T2 | чужой principal → 403 | NOT_RUN |
| API-01-T3 | лишнее поле → INVALID | NOT_RUN |
| API-01-T4 | query >16384 → INVALID | NOT_RUN |
| API-01-T5 | валидный запрос → AuthenticatedEnvelope | NOT_RUN |

#### CMP-16.02 — Разрешение и проверка мандата агента / ALINA-CMP16-ALG02

**1. Назначение:** Разрешение и проверка мандата агента. Трасса TZ-M06/M12, TZ-T06/T12.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| AuthenticatedEnvelope | Policy, binding, published KB, budget, deadline | AuthorizedAgentQuery → 16.03 | CMP-02 Policy, BindingStore |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| agent_id | string | серверная привязка |
| binding | AgentBinding | мандат |
| expires_at | instant | TTL |
| permitted_scope | string[] | допуск |

Источники: предыдущий подблок, CMP-01/02, BindingStore, CMP-14/15, CMP-08/09, CMP-17. Постоянные: ALG02, schema enum, RetrievalBudget bounds. Условно-постоянные: binding, policy, KB version, profile. Оперативные: переменные таблицы, изолированные по tenant и попытке.

**3. Выход:** AuthorizedAgentQuery → 16.03; нарушение → DomainError, без раскрытия защищённых данных.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["AuthenticatedEnvelope"] --> B["AgentBindingGate"]
 B -->|"Проверка"| C["CMP-02 Policy, BindingStore"]
 C -->|"Scoped result"| B
 B -->|"AuthorizedAgentQuery"| D["16.03"]
 B -->|"DomainError"| X["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class AgentBindingGate {
  +execute(AuthenticatedEnvelope input) TypedResult
 }
 AgentBindingGate ..> AuthenticatedEnvelope
 AgentBindingGate ..> AuthorizedAgentQuery
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as AgentBindingGate
 participant C as CMP-02 Policy, BindingStore
 participant D as 16.03
 A->>B: AuthenticatedEnvelope
 B->>C: Разрешить agent identity из доверенного контекста
 C-->>B: scoped result
 B->>B: Сверить binding с principal tenant purpose
 B->>B: Проверить TTL и текущую policy
 alt checks pass
  B-->>D: AuthorizedAgentQuery
 else checks fail
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Цель однозначна
 Checked --> Processed: Binding соответствует
 Processed --> Ready: Мандат действителен
 Received --> Rejected: invalid
 Checked --> Rejected: failure
 Processed --> Rejected: fence failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** allow=bound∧identity_match∧now<expires_at∧current_policy∧scope_nonempty.

**5. Алгоритм**

<details>
<summary><strong>Блок-схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Разрешить agent identity из доверенного контекста"]
 A --> Q{"Цель однозначна?"}
 Q -->|Да| B["Сверить binding с principal tenant purpose"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Binding соответствует?"}
 W -->|Да| C["Проверить TTL и текущую policy"]
 W -->|Нет| X
 C --> R{"Мандат действителен?"}
 R -->|Да| O["AuthorizedAgentQuery"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод: validate(input,ctx); check_deadline(); Разрешить agent identity из доверенного контекста; require(Цель однозначна); Сверить binding с principal tenant purpose; require(Binding соответствует); Проверить TTL и текущую policy; require(Мандат действителен); return validated output. При ошибке прекратить выдачу, записать безопасную диагностику.

**6. Выбор и альтернативы:** HTTP DTO не содержит agent_id или binding, нужен доверенный resolver, не угадывать по principal. При неоднозначности BLOCKED. CMP16Request содержит ctx,binding,query.

**7. Источники:** NIST SP 800-162 §2–3, Vincent Hu и соавторы; RFC 9110 §9.2.2, Roy Fielding, Mark Nottingham, Julian Reschke; W3C PROV-DM §5.1–5.2, Luc Moreau, Paolo Missier.

**8. Оракулы испытаний**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| API-02-T1 | чужой agent → DENIED | NOT_RUN |
| API-02-T2 | истёкший TTL → DENIED | NOT_RUN |
| API-02-T3 | неоднозначный binding → BLOCKED | NOT_RUN |
| API-02-T4 | подмена scope → DENIED | NOT_RUN |
| API-02-T5 | валидный binding → AuthorizedAgentQuery | NOT_RUN |

#### CMP-16.03 — Разрешение точной опубликованной KB / ALINA-CMP16-ALG03

**1. Назначение:** Разрешение точной опубликованной KB. Трасса TZ-M06/M12, TZ-T06/T12.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| AuthorizedAgentQuery | Policy, binding, published KB, budget, deadline | BoundKnowledgeQuery → 16.04 | CMP-14 KBStore, CMP-15 Config |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| kb_id | string | база |
| kb_version | string | версия |
| manifest_sha256 | hex64 | целостность |
| policy_revision | string | версия |

Источники: предыдущий подблок, CMP-01/02, BindingStore, CMP-14/15, CMP-08/09, CMP-17. Постоянные: ALG03, schema enum, RetrievalBudget bounds. Условно-постоянные: binding, policy, KB version, profile. Оперативные: переменные таблицы, изолированные по tenant и попытке.

**3. Выход:** BoundKnowledgeQuery → 16.04; нарушение → DomainError, без раскрытия защищённых данных.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["AuthorizedAgentQuery"] --> B["ScopedKBResolver"]
 B -->|"Проверка"| C["CMP-14 KBStore, CMP-15 Config"]
 C -->|"Scoped result"| B
 B -->|"BoundKnowledgeQuery"| D["16.04"]
 B -->|"DomainError"| X["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ScopedKBResolver {
  +execute(AuthorizedAgentQuery input) TypedResult
 }
 ScopedKBResolver ..> AuthorizedAgentQuery
 ScopedKBResolver ..> BoundKnowledgeQuery
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as ScopedKBResolver
 participant C as CMP-14 KBStore, CMP-15 Config
 participant D as 16.04
 A->>B: AuthorizedAgentQuery
 B->>C: Получить каноничную KB по binding
 C-->>B: scoped result
 B->>B: Сверить requested KB и версию
 B->>B: Проверить зависимости и effective scope
 alt checks pass
  B-->>D: BoundKnowledgeQuery
 else checks fail
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: PUBLISHED и receipt валидны
 Checked --> Processed: Запрос не меняет binding
 Processed --> Ready: Версия доступна
 Received --> Rejected: invalid
 Checked --> Rejected: failure
 Processed --> Rejected: fence failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** scope_eff⊆Auth(ctx,KB)∩Auth(binding)∩Auth(dependencies). O(S).

**5. Алгоритм**

<details>
<summary><strong>Блок-схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Получить каноничную KB по binding"]
 A --> Q{"PUBLISHED и receipt валидны?"}
 Q -->|Да| B["Сверить requested KB и версию"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Запрос не меняет binding?"}
 W -->|Да| C["Проверить зависимости и effective scope"]
 W -->|Нет| X
 C --> R{"Версия доступна?"}
 R -->|Да| O["BoundKnowledgeQuery"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод: validate(input,ctx); check_deadline(); Получить каноничную KB по binding; require(PUBLISHED и receipt валидны); Сверить requested KB и версию; require(Запрос не меняет binding); Проверить зависимости и effective scope; require(Версия доступна); return validated output. При ошибке прекратить выдачу, записать безопасную диагностику.

**6. Выбор и альтернативы:** Не подставлять latest или альтернативную KB. APPROVED не PUBLISHED; статус и policy проверяются при каждом запросе.

**7. Источники:** NIST SP 800-162 §2–3, Vincent Hu и соавторы; RFC 9110 §9.2.2, Roy Fielding, Mark Nottingham, Julian Reschke; W3C PROV-DM §5.1–5.2, Luc Moreau, Paolo Missier.

**8. Оракулы испытаний**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| API-03-T1 | requested KB mismatch → DENIED | NOT_RUN |
| API-03-T2 | REVOKED → DENIED | NOT_RUN |
| API-03-T3 | APPROVED → BLOCKED | NOT_RUN |
| API-03-T4 | digest mismatch → CONFLICT | NOT_RUN |
| API-03-T5 | валидная KB → BoundKnowledgeQuery | NOT_RUN |

#### CMP-16.04 — Ограничение нагрузки и бюджета поиска / ALINA-CMP16-ALG04

**1. Назначение:** Ограничение нагрузки и бюджета поиска. Трасса TZ-M06/M12, TZ-T06/T12.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| BoundKnowledgeQuery | Policy, binding, published KB, budget, deadline | BoundedQuery → 16.05 | RateLimiter, CMP-15 approved profile |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| top_k | uint | 1..10 |
| max_hops | uint | 0..2 |
| max_context_tokens | uint | 1..2048 |
| timeout_ms | uint | 1..180000 |
| quota | uint | лимит |

Источники: предыдущий подблок, CMP-01/02, BindingStore, CMP-14/15, CMP-08/09, CMP-17. Постоянные: ALG04, schema enum, RetrievalBudget bounds. Условно-постоянные: binding, policy, KB version, profile. Оперативные: переменные таблицы, изолированные по tenant и попытке.

**3. Выход:** BoundedQuery → 16.05; нарушение → DomainError, без раскрытия защищённых данных.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["BoundKnowledgeQuery"] --> B["QueryBudgetGate"]
 B -->|"Проверка"| C["RateLimiter, CMP-15 approved profile"]
 C -->|"Scoped result"| B
 B -->|"BoundedQuery"| D["16.05"]
 B -->|"DomainError"| X["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class QueryBudgetGate {
  +execute(BoundKnowledgeQuery input) TypedResult
 }
 QueryBudgetGate ..> BoundKnowledgeQuery
 QueryBudgetGate ..> BoundedQuery
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as QueryBudgetGate
 participant C as RateLimiter, CMP-15 approved profile
 participant D as 16.05
 A->>B: BoundKnowledgeQuery
 B->>C: Разрешить approved профиль и квоту
 C-->>B: scoped result
 B->>B: Зарезервировать ресурс на principal и tenant
 B->>B: Сформировать effective RetrievalBudget
 alt checks pass
  B-->>D: BoundedQuery
 else checks fail
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Профиль доступен
 Checked --> Processed: Квота позволяет
 Processed --> Ready: Лимиты соблюдены
 Received --> Rejected: invalid
 Checked --> Rejected: failure
 Processed --> Rejected: fence failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** b_eff=min(profile,policy,MVP bounds), deadline=start+timeout. Token bucket proposed: tokens=min(C,tokens+rΔt), admit if tokens≥cost.

**5. Алгоритм**

<details>
<summary><strong>Блок-схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Разрешить approved профиль и квоту"]
 A --> Q{"Профиль доступен?"}
 Q -->|Да| B["Зарезервировать ресурс на principal и tenant"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Квота позволяет?"}
 W -->|Да| C["Сформировать effective RetrievalBudget"]
 W -->|Нет| X
 C --> R{"Лимиты соблюдены?"}
 R -->|Да| O["BoundedQuery"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод: validate(input,ctx); check_deadline(); Разрешить approved профиль и квоту; require(Профиль доступен); Зарезервировать ресурс на principal и tenant; require(Квота позволяет); Сформировать effective RetrievalBudget; require(Лимиты соблюдены); return validated output. При ошибке прекратить выдачу, записать безопасную диагностику.

**6. Выбор и альтернативы:** Клиент не передаёт budget в CMP16Request, сервер разрешает профиль. Rate limits OPEN; не заявлять 429 как действующий контракт.

**7. Источники:** NIST SP 800-162 §2–3, Vincent Hu и соавторы; RFC 9110 §9.2.2, Roy Fielding, Mark Nottingham, Julian Reschke; W3C PROV-DM §5.1–5.2, Luc Moreau, Paolo Missier.

**8. Оракулы испытаний**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| API-04-T1 | нет profile → BLOCKED | NOT_RUN |
| API-04-T2 | квота исчерпана → отказ | NOT_RUN |
| API-04-T3 | hops>2 без narrowing → BLOCKED | NOT_RUN |
| API-04-T4 | deadline expired → TIMEOUT | NOT_RUN |
| API-04-T5 | валидный бюджет → BoundedQuery | NOT_RUN |

#### CMP-16.05 — Планирование поиска CMP-08 / ALINA-CMP16-ALG05

**1. Назначение:** Планирование поиска CMP-08. Трасса TZ-M06/M12, TZ-T06/T12.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| BoundedQuery | Policy, binding, published KB, budget, deadline | BoundPlan → 16.06 | CMP-08 Retrieval Planner |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| query_sha256 | hex64 | хеш |
| plan | RetrievalPlan | план |
| scope | string[] | допуск |
| mode | enum | режим |

Источники: предыдущий подблок, CMP-01/02, BindingStore, CMP-14/15, CMP-08/09, CMP-17. Постоянные: ALG05, schema enum, RetrievalBudget bounds. Условно-постоянные: binding, policy, KB version, profile. Оперативные: переменные таблицы, изолированные по tenant и попытке.

**3. Выход:** BoundPlan → 16.06; нарушение → DomainError, без раскрытия защищённых данных.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["BoundedQuery"] --> B["KnowledgePlanAdapter"]
 B -->|"Проверка"| C["CMP-08 Retrieval Planner"]
 C -->|"Scoped result"| B
 B -->|"BoundPlan"| D["16.06"]
 B -->|"DomainError"| X["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class KnowledgePlanAdapter {
  +execute(BoundedQuery input) TypedResult
 }
 KnowledgePlanAdapter ..> BoundedQuery
 KnowledgePlanAdapter ..> BoundPlan
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as KnowledgePlanAdapter
 participant C as CMP-08 Retrieval Planner
 participant D as 16.06
 A->>B: BoundedQuery
 B->>C: Сформировать CMP08Request из server ctx
 C-->>B: scoped result
 B->>B: Вызвать planner в общем deadline
 B->>B: Проверить, что scope и mode не расширены
 alt checks pass
  B-->>D: BoundPlan
 else checks fail
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Поля и binding согласованы
 Checked --> Processed: План получен
 Processed --> Ready: План допустим
 Received --> Rejected: invalid
 Checked --> Rejected: failure
 Processed --> Rejected: fence failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** scope_plan⊆scope_binding∩scope_policy; O(Q+S) precheck, T_plan measured.

**5. Алгоритм**

<details>
<summary><strong>Блок-схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Сформировать CMP08Request из server ctx"]
 A --> Q{"Поля и binding согласованы?"}
 Q -->|Да| B["Вызвать planner в общем deadline"]
 Q -->|Нет| X["DomainError"]
 B --> W{"План получен?"}
 W -->|Да| C["Проверить, что scope и mode не расширены"]
 W -->|Нет| X
 C --> R{"План допустим?"}
 R -->|Да| O["BoundPlan"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод: validate(input,ctx); check_deadline(); Сформировать CMP08Request из server ctx; require(Поля и binding согласованы); Вызвать planner в общем deadline; require(План получен); Проверить, что scope и mode не расширены; require(План допустим); return validated output. При ошибке прекратить выдачу, записать безопасную диагностику.

**6. Выбор и альтернативы:** Не передавать публичный ctx вслепую. Planner должен получать binding-derived ограничения через trusted context/registry, требуется ADR по связи scope.

**7. Источники:** NIST SP 800-162 §2–3, Vincent Hu и соавторы; RFC 9110 §9.2.2, Roy Fielding, Mark Nottingham, Julian Reschke; W3C PROV-DM §5.1–5.2, Luc Moreau, Paolo Missier.

**8. Оракулы испытаний**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| API-05-T1 | план расширяет scope → DENIED | NOT_RUN |
| API-05-T2 | несовместимый mode → BLOCKED | NOT_RUN |
| API-05-T3 | timeout → TIMEOUT | NOT_RUN |
| API-05-T4 | query digest mismatch → CONFLICT | NOT_RUN |
| API-05-T5 | валидный plan → BoundPlan | NOT_RUN |

#### CMP-16.06 — Исполнение поиска CMP-09 / ALINA-CMP16-ALG06

**1. Назначение:** Исполнение поиска CMP-09. Трасса TZ-M06/M12, TZ-T06/T12.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| BoundPlan | Policy, binding, published KB, budget, deadline | RetrievedEvidence → 16.07 | CMP-09 Retriever |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| plan_id | string | ключ |
| evidence | EvidenceLink[] | ссылки |
| paths | GraphPathProof[] | пути |
| context_tokens | uint | токены |
| status | enum | результат |

Источники: предыдущий подблок, CMP-01/02, BindingStore, CMP-14/15, CMP-08/09, CMP-17. Постоянные: ALG06, schema enum, RetrievalBudget bounds. Условно-постоянные: binding, policy, KB version, profile. Оперативные: переменные таблицы, изолированные по tenant и попытке.

**3. Выход:** RetrievedEvidence → 16.07; нарушение → DomainError, без раскрытия защищённых данных.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["BoundPlan"] --> B["KnowledgeRetrieveAdapter"]
 B -->|"Проверка"| C["CMP-09 Retriever"]
 C -->|"Scoped result"| B
 B -->|"RetrievedEvidence"| D["16.07"]
 B -->|"DomainError"| X["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class KnowledgeRetrieveAdapter {
  +execute(BoundPlan input) TypedResult
 }
 KnowledgeRetrieveAdapter ..> BoundPlan
 KnowledgeRetrieveAdapter ..> RetrievedEvidence
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as KnowledgeRetrieveAdapter
 participant C as CMP-09 Retriever
 participant D as 16.07
 A->>B: BoundPlan
 B->>C: Вызвать CMP-09 с точным plan
 C-->>B: scoped result
 B->>B: Проверить результат и policy epoch
 B->>B: Проверить каждый источник в effective scope
 alt checks pass
  B-->>D: RetrievedEvidence
 else checks fail
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Binding совпадает
 Checked --> Processed: EvidenceContext валиден
 Processed --> Ready: Нет запрещённых ссылок
 Received --> Rejected: invalid
 Checked --> Rejected: failure
 Processed --> Rejected: fence failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** ∀e∈output: authorized(e,ctx,binding). O(G+B).

**5. Алгоритм**

<details>
<summary><strong>Блок-схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Вызвать CMP-09 с точным plan"]
 A --> Q{"Binding совпадает?"}
 Q -->|Да| B["Проверить результат и policy epoch"]
 Q -->|Нет| X["DomainError"]
 B --> W{"EvidenceContext валиден?"}
 W -->|Да| C["Проверить каждый источник в effective scope"]
 W -->|Нет| X
 C --> R{"Нет запрещённых ссылок?"}
 R -->|Да| O["RetrievedEvidence"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод: validate(input,ctx); check_deadline(); Вызвать CMP-09 с точным plan; require(Binding совпадает); Проверить результат и policy epoch; require(EvidenceContext валиден); Проверить каждый источник в effective scope; require(Нет запрещённых ссылок); return validated output. При ошибке прекратить выдачу, записать безопасную диагностику.

**6. Выбор и альтернативы:** Не возвращать необработанный graph path или внутренние scores: ScopedRetrievalResponse не содержит этих полей. Timeout не NO_EVIDENCE.

**7. Источники:** NIST SP 800-162 §2–3, Vincent Hu и соавторы; RFC 9110 §9.2.2, Roy Fielding, Mark Nottingham, Julian Reschke; W3C PROV-DM §5.1–5.2, Luc Moreau, Paolo Missier.

**8. Оракулы испытаний**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| API-06-T1 | скрытая ссылка → DENIED | NOT_RUN |
| API-06-T2 | stale epoch → DENIED | NOT_RUN |
| API-06-T3 | FOUND без evidence → INVALID | NOT_RUN |
| API-06-T4 | timeout → TIMEOUT | NOT_RUN |
| API-06-T5 | валидный context → RetrievedEvidence | NOT_RUN |

#### CMP-16.07 — Формирование ответа и контракт сайта / ALINA-CMP16-ALG07

**1. Назначение:** Формирование ответа и контракт сайта. Трасса TZ-M06/M12, TZ-T06/T12.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| RetrievedEvidence | Policy, binding, published KB, budget, deadline | ScopedResponse → 16.08 | Response serializer, CMP-01 HTTP adapter |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| trace_id | string | трасса |
| status | enum | FOUND NO_EVIDENCE REVIEW_REQUIRED |
| evidence | EvidenceLink[] | ссылки |
| kb_version | string | версия |
| policy_revision | string | политика |

Источники: предыдущий подблок, CMP-01/02, BindingStore, CMP-14/15, CMP-08/09, CMP-17. Постоянные: ALG07, schema enum, RetrievalBudget bounds. Условно-постоянные: binding, policy, KB version, profile. Оперативные: переменные таблицы, изолированные по tenant и попытке.

**3. Выход:** ScopedResponse → 16.08; нарушение → DomainError, без раскрытия защищённых данных.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["RetrievedEvidence"] --> B["ResponseProjection"]
 B -->|"Проверка"| C["Response serializer, CMP-01 HTTP adapter"]
 C -->|"Scoped result"| B
 B -->|"ScopedResponse"| D["16.08"]
 B -->|"DomainError"| X["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ResponseProjection {
  +execute(RetrievedEvidence input) TypedResult
 }
 ResponseProjection ..> RetrievedEvidence
 ResponseProjection ..> ScopedResponse
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as ResponseProjection
 participant C as Response serializer, CMP-01 HTTP adapter
 participant D as 16.08
 A->>B: RetrievedEvidence
 B->>C: Сформировать DTO строго по schema
 C-->>B: scoped result
 B->>B: Проверить статус и допустимость ссылок
 B->>B: Сопоставить typed error с HTTP
 alt checks pass
  B-->>D: ScopedResponse
 else checks fail
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Нет лишних полей
 Checked --> Processed: FOUND имеет evidence
 Processed --> Ready: Нет утечки в диагностике
 Received --> Rejected: invalid
 Checked --> Rejected: failure
 Processed --> Rejected: fence failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** FOUND⇒|E|≥1, NO_EVIDENCE⇒E=[]; |E|≤effective top_k≤10. O(G).

**5. Алгоритм**

<details>
<summary><strong>Блок-схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Сформировать DTO строго по schema"]
 A --> Q{"Нет лишних полей?"}
 Q -->|Да| B["Проверить статус и допустимость ссылок"]
 Q -->|Нет| X["DomainError"]
 B --> W{"FOUND имеет evidence?"}
 W -->|Да| C["Сопоставить typed error с HTTP"]
 W -->|Нет| X
 C --> R{"Нет утечки в диагностике?"}
 R -->|Да| O["ScopedResponse"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод: validate(input,ctx); check_deadline(); Сформировать DTO строго по schema; require(Нет лишних полей); Проверить статус и допустимость ссылок; require(FOUND имеет evidence); Сопоставить typed error с HTTP; require(Нет утечки в диагностике); return validated output. При ошибке прекратить выдачу, записать безопасную диагностику.

**6. Выбор и альтернативы:** HTTP 200 для допустимых результатов; 403 DENIED, 409 CONFLICT, 503 fail closed согласно draft. 401/400/429/504 и error body требуют согласованного расширения OpenAPI. UI показывает ссылки и статус, не выдумывает текст.

**7. Источники:** NIST SP 800-162 §2–3, Vincent Hu и соавторы; RFC 9110 §9.2.2, Roy Fielding, Mark Nottingham, Julian Reschke; W3C PROV-DM §5.1–5.2, Luc Moreau, Paolo Missier.

**8. Оракулы испытаний**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| API-07-T1 | NO_EVIDENCE с evidence → INVALID | NOT_RUN |
| API-07-T2 | FOUND пуст → INVALID | NOT_RUN |
| API-07-T3 | лишний path → исключить | NOT_RUN |
| API-07-T4 | DENIED не раскрывает IDs | NOT_RUN |
| API-07-T5 | валидный DTO → ScopedResponse | NOT_RUN |

#### CMP-16.08 — Финальная авторизация, аудит и выдача / ALINA-CMP16-ALG08

**1. Назначение:** Финальная авторизация, аудит и выдача. Трасса TZ-M06/M12, TZ-T06/T12.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| ScopedResponse | Policy, binding, published KB, budget, deadline | CMP16Result → Authorized caller | CMP-02, CMP-17 Audit, BindingStore |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| epoch | uint | отзыв |
| receipt | record | квитанция |
| binding_key | string | привязка |
| trace_id | string | аудит |

Источники: предыдущий подблок, CMP-01/02, BindingStore, CMP-14/15, CMP-08/09, CMP-17. Постоянные: ALG08, schema enum, RetrievalBudget bounds. Условно-постоянные: binding, policy, KB version, profile. Оперативные: переменные таблицы, изолированные по tenant и попытке.

**3. Выход:** CMP16Result → Authorized caller; нарушение → DomainError, без раскрытия защищённых данных.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["ScopedResponse"] --> B["KnowledgeReleaseGate"]
 B -->|"Проверка"| C["CMP-02, CMP-17 Audit, BindingStore"]
 C -->|"Scoped result"| B
 B -->|"CMP16Result"| D["Authorized caller"]
 B -->|"DomainError"| X["Caller"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class KnowledgeReleaseGate {
  +execute(ScopedResponse input) TypedResult
 }
 KnowledgeReleaseGate ..> ScopedResponse
 KnowledgeReleaseGate ..> CMP16Result
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as KnowledgeReleaseGate
 participant C as CMP-02, CMP-17 Audit, BindingStore
 participant D as Authorized caller
 A->>B: ScopedResponse
 B->>C: Повторно проверить binding, TTL и epoch
 C-->>B: scoped result
 B->>B: Записать durable access receipt
 B->>B: Выдать результат через транспортный адаптер
 alt checks pass
  B-->>D: CMP16Result
 else checks fail
  B-->>A: typed error
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Доступ всё ещё актуален
 Checked --> Processed: Аудит подтверждён
 Processed --> Ready: Release fence действует
 Received --> Rejected: invalid
 Checked --> Rejected: failure
 Processed --> Rejected: fence failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** release=valid_response∧current_policy∧binding_valid∧receipt. O(G+S).

**5. Алгоритм**

<details>
<summary><strong>Блок-схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Повторно проверить binding, TTL и epoch"]
 A --> Q{"Доступ всё ещё актуален?"}
 Q -->|Да| B["Записать durable access receipt"]
 Q -->|Нет| X["DomainError"]
 B --> W{"Аудит подтверждён?"}
 W -->|Да| C["Выдать результат через транспортный адаптер"]
 W -->|Нет| X
 C --> R{"Release fence действует?"}
 R -->|Да| O["CMP16Result"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод: validate(input,ctx); check_deadline(); Повторно проверить binding, TTL и epoch; require(Доступ всё ещё актуален); Записать durable access receipt; require(Аудит подтверждён); Выдать результат через транспортный адаптер; require(Release fence действует); return validated output. При ошибке прекратить выдачу, записать безопасную диагностику.

**6. Выбор и альтернативы:** Cache-Control no-store для чувствительного ответа как проектное требование. Не кэшировать глобально; повтор POST не считается автоматически идемпотентным. При revoke прекращать выдачу.

**7. Источники:** NIST SP 800-162 §2–3, Vincent Hu и соавторы; RFC 9110 §9.2.2, Roy Fielding, Mark Nottingham, Julian Reschke; W3C PROV-DM §5.1–5.2, Luc Moreau, Paolo Missier.

**8. Оракулы испытаний**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| API-08-T1 | отзыв перед release → DENIED | NOT_RUN |
| API-08-T2 | сбой audit → BLOCKED | NOT_RUN |
| API-08-T3 | TTL истёк → DENIED | NOT_RUN |
| API-08-T4 | повтор не обходит policy | NOT_RUN |
| API-08-T5 | валидная выдача → CMP16Result | NOT_RUN |

### CMP-16 — информационная модель и HTTP-контракт

<details>
<summary><strong>ERD</strong> — раскрыть схему</summary>

```mermaid
erDiagram
 PRINCIPAL ||--o{ AGENT_BINDING : holds
 AGENT ||--o{ AGENT_BINDING : binds
 KB_VERSION ||--o{ AGENT_BINDING : scopes
 AGENT_BINDING ||--o{ ACCESS_RECEIPT : records
 AGENT_BINDING {
 string tenant_id PK
 string agent_id PK
 string principal_id PK
 string kb_id PK
 string kb_version PK
 string expires_at
 }
 ACCESS_RECEIPT {
 string tenant_id PK
 string receipt_id PK
 string trace_id
 string binding_digest
 int epoch
 }
 KB_VERSION {
 string tenant_id PK
 string kb_id PK
 string version PK
 }
```

</details>


| Порт | Вход | Выход |
|---|---|---|
| POST /v1/agents/knowledge/query | ScopedRetrievalRequest | ScopedRetrievalResponse |
| query_agent | CMP16Request | CMP16Result |
| plan | CMP08Request | RetrievalPlan |
| retrieve | CMP09Request | EvidenceContext |
| failure | rejected gate | DomainError + transport mapping |

**HTTP mapping:** 200 для FOUND/NO_EVIDENCE/REVIEW_REQUIRED; 403 DENIED, 409 CONFLICT, 503 fail closed предусмотрены draft. Предлагаемые 401/400/429/504, error body и обязательная schema validation требуют согласования OpenAPI, не считаются реализованными. POST не гарантирует идемпотентность, retry только с установленным контрактом. No-store, redacted tracing, TLS и server-side authorization — проектные требования.

**Будущий сайт ALINA:** экран поиска с полями вопроса, разрешённой KB и версии, результат evidence cards с source/edition/locator, статус и trace_id. Не показывать глобальный каталог скрытых KB. При DENIED нейтральное сообщение без идентификаторов, при REVIEW_REQUIRED явное ограничение, при NO_EVIDENCE только результат завершённого поиска. Графовые пути не входят в ScopedRetrievalResponse, отдельный UI/API контракт необходим. Действующий сайт не реализован.

**ПМИ:** проверять identity spoofing, binding expiry, scope escalation, revocation race, no-store, malformed JSON, rate-limit, timeout mapping, absence of hidden metadata. Метрики latency p95, throughput, rate-limit count, error rate, unauthorized disclosures=0 в обязательном наборе. Пороги OPEN. 40 оракулов NOT_RUN.

**Источники:** [NIST ABAC](https://csrc.nist.gov/pubs/sp/800/162/upd2/final) — Vincent Hu и соавторы; [RFC 9110 §9.2.2](https://www.rfc-editor.org/rfc/rfc9110.html#section-9.2.2) — Roy Fielding, Mark Nottingham, Julian Reschke; [W3C PROV-DM](https://www.w3.org/TR/prov-dm/) — Luc Moreau, Paolo Missier. Проектные решения не являются утверждениями авторов.

**Открытые ADR:** transport binding resolver, x-father-cmp trace, HTTP error mapping, trusted scope propagation to CMP-08, rate limits, policy fence, UI detail endpoints. Формальная экспертиза ГОСТ Р 59795-2021 и ГОСТ 19.701-90 не завершена. Реализация и квалификация NOT_QUALIFIED.

## CMP-17 — Audit Telemetry (MVP)
**Трасса:** TZ-M13 → TZ-T13; ADR-FTH-004, ADR-FTH-009; источники: [PROV](https://www.w3.org/TR/prov-dm/#term-Derivation), [NIST](https://doi.org/10.6028/NIST.AI.600-1). Контракт: `CMP17Request` / `CMP17Result`.

### DFD
```mermaid
flowchart TD
  A["All protected components"] -->|"AuditEvent"| C["CMP-17 Audit Telemetry"]
  C -->|"dedup event_id+digest, persist durable append"| X["AppendOnlySink"]
  X -->|"bounded result"| C
  C -->|"return trace-correlated receipt only after durability"| D[("AuditStore")]
  D -->|"event_id"| C
  C -->|"AuditReceipt or DomainError"| A
```
### UML class (проектный интерфейс)
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class AuditTelemetryService {
  +record(CMP17Request request) CMP17Result
 }
 class AppendOnlySink {
  +applyAuthorized()
 }
 class AuditStore {
  +readScoped()
  +persistReceipt()
 }
 AuditTelemetryService --> AppendOnlySink : invokes
 AuditTelemetryService --> AuditStore : scoped persistence
 AuditTelemetryService ..> CMP17Request
 AuditTelemetryService ..> CMP17Result
```

</details>
### UML sequence
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as All protected components
 participant C as CMP-17
 participant P as Policy and Audit
 participant X as AppendOnlySink
 participant D as AuditStore
 A->>C: record request
 C->>P: verify authority and epoch
 alt denied or stale
  C-->>A: typed error, redacted trace
 else permitted
  C->>X: validate metadata allowlist and omit content/secrets
  X-->>C: dedup event_id+digest, persist durable append
  C->>P: recheck dependencies and receipt
  alt gate fails
   C-->>A: BLOCKED or REVIEW_REQUIRED
  else gate passes
   C->>D: return trace-correlated receipt only after durability
   D-->>C: durable result or receipt
   C-->>A: AuditReceipt
  end
 end
```

</details>
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + event_id`; основная идентичность: `event_id`. Логические PK/FK/кардинальности: AuditEvent:(tenant,event_id); AuditReceipt:(tenant,audit_id) FK event; trace index.
- Алгоритм: validate metadata allowlist and omit content/secrets → dedup event_id+digest; persist durable append → return trace-correlated receipt only after durability.
- Расчёт: storage ≈ events/day×mean bytes×retention days; measure replication overhead. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: sink failure blocks protected output; mismatch CONFLICT.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `AuditReceipt`, привязанный к `event_id`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T13; runtime NOT_RUN.

### CMP-17 — детализация 17.01–17.08 (09.12.2026)

**DESIGN / REVIEW_REQUIRED.** TZ-M13 → TZ-T13, ADR-FTH-004/009. CMP17Request содержит ctx,event; CMP17Result возвращает AuditReceipt. Обязательный аудит отделён от необязательной телеметрии. Не принимать содержимое документов, секреты и raw query. Производитель события — доверенная служба; субъект отказанной операции не должен получать права записи аудита.

<details>
<summary><strong>Структурная схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["Protected component"] --> B["17.01 Admission"]
 B --> C["17.02 Metadata"]
 C --> D["17.03 Identity"]
 D --> E["17.04 Durable append"]
 E --> F["17.08 Receipt release"]
 F --> G["AuditReceipt"]
 E --> H["17.05 Integrity"]
 H --> I["17.06 Telemetry"]
 H --> J["17.07 Retention"]
 B & C & D & E & F --> X["DomainError"]
```

</details>


**Общие условия:** tenant, producer identity, event policy snapshot, current producer policy, epoch, trace_id, deadline закреплены внутренними DTO. Событие исторического решения может содержать прежнюю policy revision, но полномочия записи оцениваются по текущему контексту. Не подменять исторический snapshot. Integrity/telemetry/retention — отдельные контрольные контуры; не обещать WORM или SIEM интеграцию без испытаний.

#### CMP-17.01 — Приём и мандат производителя события / ALINA-CMP17-ALG01

**1. Назначение:** Приём и мандат производителя события. Трасса TZ-M13/TZ-T13, ADR-FTH-004/009.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| CMP17Request | Policy, strict event schema, durability, deadline | AuthorizedAuditEvent → 17.02 | CMP-02 Policy, service identity |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| ctx | ServerContext | доверенный контекст |
| event | AuditEvent | событие |
| producer_id | string | служба |
| tenant_id | string | namespace |

Источники: предыдущий подблок, доверенная служба, CMP-02, AuditStore, локальные collectors. Постоянные: ALG01, schema enum, типы ошибок. Условно-постоянные: policy, canonical format, quotas, retention profile. Оперативные: переменные таблицы, изолированные по tenant и попытке.

**3. Выход:** AuthorizedAuditEvent → 17.02; нарушение → typed failure или зафиксированный дефект контрольного контура, не выдавать ложный durable receipt.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["CMP17Request"] --> B["AuditAdmissionGate"]
 B -->|"Проверка"| C["CMP-02 Policy, service identity"]
 C -->|"Scoped result"| B
 B -->|"AuthorizedAuditEvent"| D["17.02"]
 B -->|"Typed failure"| X["Control gate"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class AuditAdmissionGate {
  +execute(CMP17Request input) TypedResult
 }
 AuditAdmissionGate ..> CMP17Request
 AuditAdmissionGate ..> AuthorizedAuditEvent
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as AuditAdmissionGate
 participant C as CMP-02 Policy, service identity
 participant D as 17.02
 A->>B: CMP17Request
 B->>C: Проверить DTO и идентичность службы
 C-->>B: scoped result
 B->>B: Сверить tenant и trace
 B->>B: Проверить scope операции record
 alt checks pass
  B-->>D: AuthorizedAuditEvent
 else checks fail
  B-->>A: typed failure
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Производитель разрешён
 Checked --> Processed: Контекст совпадает
 Processed --> Ready: Мандат действителен
 Received --> Rejected: invalid
 Checked --> Rejected: failure
 Processed --> Rejected: fence failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** allow=valid∧producer_authorized∧tenant_match∧trace_bound.

**5. Алгоритм**

<details>
<summary><strong>Блок-схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить DTO и идентичность службы"]
 A --> Q{"Производитель разрешён?"}
 Q -->|Да| B["Сверить tenant и trace"]
 Q -->|Нет| X["Typed failure"]
 B --> W{"Контекст совпадает?"}
 W -->|Да| C["Проверить scope операции record"]
 W -->|Нет| X
 C --> R{"Мандат действителен?"}
 R -->|Да| O["AuthorizedAuditEvent"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод: validate(input,ctx); check_deadline(); Проверить DTO и идентичность службы; require(Производитель разрешён); Сверить tenant и trace; require(Контекст совпадает); Проверить scope операции record; require(Мандат действителен); return validated output. При неопределённом commit проверить исходную запись по event_id и digest.

**6. Выбор и альтернативы:** Событие DENY должно записываться доверенной службой с собственным мандатом аудита, не полномочиями отказанного субъекта. Не рекурсировать CMP-02→CMP-17→CMP-02.

**7. Источники:** NIST SP 800-92, Karen Kent, Murugiah Souppaya, §2–4; RFC 5848, John Kelsey, Jon Callas, Alexander Clemm; RFC 8785 §3, Anders Rundgren, Brady Jordan, Samuel Erdtman; W3C PROV-DM §5.1–5.2.

**8. Оракулы испытаний**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| AUD-01-T1 | spoof producer → DENIED | NOT_RUN |
| AUD-01-T2 | cross-tenant → DENIED | NOT_RUN |
| AUD-01-T3 | trace mismatch → INVALID | NOT_RUN |
| AUD-01-T4 | DENY event от доверенного producer → accepted | NOT_RUN |
| AUD-01-T5 | невалидный DTO → INVALID | NOT_RUN |

#### CMP-17.02 — Валидация метаданных и минимизация данных / ALINA-CMP17-ALG02

**1. Назначение:** Валидация метаданных и минимизация данных. Трасса TZ-M13/TZ-T13, ADR-FTH-004/009.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| AuthorizedAuditEvent | Policy, strict event schema, durability, deadline | SanitizedAuditEvent → 17.03 | SchemaValidator, reference registry |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| event_id | string | ID |
| event_type | enum | тип |
| object_ref | string | непрозрачная ссылка |
| outcome | enum | результат |
| policy_revision | string | версия |
| revocation_epoch | uint | epoch |

Источники: предыдущий подблок, доверенная служба, CMP-02, AuditStore, локальные collectors. Постоянные: ALG02, schema enum, типы ошибок. Условно-постоянные: policy, canonical format, quotas, retention profile. Оперативные: переменные таблицы, изолированные по tenant и попытке.

**3. Выход:** SanitizedAuditEvent → 17.03; нарушение → typed failure или зафиксированный дефект контрольного контура, не выдавать ложный durable receipt.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["AuthorizedAuditEvent"] --> B["AuditDataGate"]
 B -->|"Проверка"| C["SchemaValidator, reference registry"]
 C -->|"Scoped result"| B
 B -->|"SanitizedAuditEvent"| D["17.03"]
 B -->|"Typed failure"| X["Control gate"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class AuditDataGate {
  +execute(AuthorizedAuditEvent input) TypedResult
 }
 AuditDataGate ..> AuthorizedAuditEvent
 AuditDataGate ..> SanitizedAuditEvent
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as AuditDataGate
 participant C as SchemaValidator, reference registry
 participant D as 17.03
 A->>B: AuthorizedAuditEvent
 B->>C: Проверить strict schema и enum
 C-->>B: scoped result
 B->>B: Проверить object_ref и пределы длины
 B->>B: Сверить policy snapshot события
 alt checks pass
  B-->>D: SanitizedAuditEvent
 else checks fail
  B-->>A: typed failure
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Все поля разрешены
 Checked --> Processed: Нет содержимого и секретов
 Processed --> Ready: Метаданные согласованы
 Received --> Rejected: invalid
 Checked --> Rejected: failure
 Processed --> Rejected: fence failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** fields(event)=allowed_schema_fields; O(B).

**5. Алгоритм**

<details>
<summary><strong>Блок-схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить strict schema и enum"]
 A --> Q{"Все поля разрешены?"}
 Q -->|Да| B["Проверить object_ref и пределы длины"]
 Q -->|Нет| X["Typed failure"]
 B --> W{"Нет содержимого и секретов?"}
 W -->|Да| C["Сверить policy snapshot события"]
 W -->|Нет| X
 C --> R{"Метаданные согласованы?"}
 R -->|Да| O["SanitizedAuditEvent"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод: validate(input,ctx); check_deadline(); Проверить strict schema и enum; require(Все поля разрешены); Проверить object_ref и пределы длины; require(Нет содержимого и секретов); Сверить policy snapshot события; require(Метаданные согласованы); return validated output. При неопределённом commit проверить исходную запись по event_id и digest.

**6. Выбор и альтернативы:** Allowlist метаданных, не произвольное сообщение. object_ref/trace_id могут быть чувствительными, использовать непрозрачные refs и ограниченный доступ. Не переписывать исход события незаметно.

**7. Источники:** NIST SP 800-92, Karen Kent, Murugiah Souppaya, §2–4; RFC 5848, John Kelsey, Jon Callas, Alexander Clemm; RFC 8785 §3, Anders Rundgren, Brady Jordan, Samuel Erdtman; W3C PROV-DM §5.1–5.2.

**8. Оракулы испытаний**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| AUD-02-T1 | лишнее поле → INVALID | NOT_RUN |
| AUD-02-T2 | token в object_ref → BLOCKED | NOT_RUN |
| AUD-02-T3 | неизвестный enum → INVALID | NOT_RUN |
| AUD-02-T4 | слишком длинный ref → INVALID по профилю | NOT_RUN |
| AUD-02-T5 | валидное событие → SanitizedAuditEvent | NOT_RUN |

#### CMP-17.03 — Канонизация и идемпотентность события / ALINA-CMP17-ALG03

**1. Назначение:** Канонизация и идемпотентность события. Трасса TZ-M13/TZ-T13, ADR-FTH-004/009.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| SanitizedAuditEvent | Policy, strict event schema, durability, deadline | UniqueAuditEvent → 17.04 | Canonical serializer, AuditStore |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| event_sha256 | hex64 | хеш |
| canonical_bytes | bytes | сериализация |
| event_id | string | ключ |
| existing_receipt | record | повтор |

Источники: предыдущий подблок, доверенная служба, CMP-02, AuditStore, локальные collectors. Постоянные: ALG03, schema enum, типы ошибок. Условно-постоянные: policy, canonical format, quotas, retention profile. Оперативные: переменные таблицы, изолированные по tenant и попытке.

**3. Выход:** UniqueAuditEvent → 17.04; нарушение → typed failure или зафиксированный дефект контрольного контура, не выдавать ложный durable receipt.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["SanitizedAuditEvent"] --> B["AuditIdentityGate"]
 B -->|"Проверка"| C["Canonical serializer, AuditStore"]
 C -->|"Scoped result"| B
 B -->|"UniqueAuditEvent"| D["17.04"]
 B -->|"Typed failure"| X["Control gate"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class AuditIdentityGate {
  +execute(SanitizedAuditEvent input) TypedResult
 }
 AuditIdentityGate ..> SanitizedAuditEvent
 AuditIdentityGate ..> UniqueAuditEvent
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as AuditIdentityGate
 participant C as Canonical serializer, AuditStore
 participant D as 17.04
 A->>B: SanitizedAuditEvent
 B->>C: Канонизировать точный event payload
 C-->>B: scoped result
 B->>B: Вычислить SHA-256 и найти ключ
 B->>B: Разрешить повтор или новую запись
 alt checks pass
  B-->>D: UniqueAuditEvent
 else checks fail
  B-->>A: typed failure
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Сериализация определена
 Checked --> Processed: Нет конфликта digest
 Processed --> Ready: Результат однозначен
 Received --> Rejected: invalid
 Checked --> Rejected: failure
 Processed --> Rejected: fence failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** digest=SHA256(JCS(event)); unique(tenant,event_id). O(B+F log F).

**5. Алгоритм**

<details>
<summary><strong>Блок-схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Канонизировать точный event payload"]
 A --> Q{"Сериализация определена?"}
 Q -->|Да| B["Вычислить SHA-256 и найти ключ"]
 Q -->|Нет| X["Typed failure"]
 B --> W{"Нет конфликта digest?"}
 W -->|Да| C["Разрешить повтор или новую запись"]
 W -->|Нет| X
 C --> R{"Результат однозначен?"}
 R -->|Да| O["UniqueAuditEvent"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод: validate(input,ctx); check_deadline(); Канонизировать точный event payload; require(Сериализация определена); Вычислить SHA-256 и найти ключ; require(Нет конфликта digest); Разрешить повтор или новую запись; require(Результат однозначен); return validated output. При неопределённом commit проверить исходную запись по event_id и digest.

**6. Выбор и альтернативы:** Повтор того же ID и digest возвращает исходную квитанцию при текущем допуске, не создаёт дубликат. Различный digest → CONFLICT.

**7. Источники:** NIST SP 800-92, Karen Kent, Murugiah Souppaya, §2–4; RFC 5848, John Kelsey, Jon Callas, Alexander Clemm; RFC 8785 §3, Anders Rundgren, Brady Jordan, Samuel Erdtman; W3C PROV-DM §5.1–5.2.

**8. Оракулы испытаний**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| AUD-03-T1 | одинаковый event → same receipt | NOT_RUN |
| AUD-03-T2 | ID с иным digest → CONFLICT | NOT_RUN |
| AUD-03-T3 | разный tenant → раздельные ключи | NOT_RUN |
| AUD-03-T4 | перестановка ключей → same digest | NOT_RUN |
| AUD-03-T5 | валидный новый → UniqueAuditEvent | NOT_RUN |

#### CMP-17.04 — Надёжная добавочная запись и квитанция / ALINA-CMP17-ALG04

**1. Назначение:** Надёжная добавочная запись и квитанция. Трасса TZ-M13/TZ-T13, ADR-FTH-004/009.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| UniqueAuditEvent | Policy, strict event schema, durability, deadline | DurableAuditRecord → 17.08 and integrity workflow | AppendOnlySink, AuditStore |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| audit_id | string | ключ квитанции |
| recorded_at | datetime | серверное время |
| event_sha256 | hex64 | хеш |
| sequence | uint | локальный порядок |
| receipt | AuditReceipt | выход |

Источники: предыдущий подблок, доверенная служба, CMP-02, AuditStore, локальные collectors. Постоянные: ALG04, schema enum, типы ошибок. Условно-постоянные: policy, canonical format, quotas, retention profile. Оперативные: переменные таблицы, изолированные по tenant и попытке.

**3. Выход:** DurableAuditRecord → 17.08 and integrity workflow; нарушение → typed failure или зафиксированный дефект контрольного контура, не выдавать ложный durable receipt.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["UniqueAuditEvent"] --> B["DurableAppendGate"]
 B -->|"Проверка"| C["AppendOnlySink, AuditStore"]
 C -->|"Scoped result"| B
 B -->|"DurableAuditRecord"| D["17.08 and integrity workflow"]
 B -->|"Typed failure"| X["Control gate"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class DurableAppendGate {
  +execute(UniqueAuditEvent input) TypedResult
 }
 DurableAppendGate ..> UniqueAuditEvent
 DurableAppendGate ..> DurableAuditRecord
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as DurableAppendGate
 participant C as AppendOnlySink, AuditStore
 participant D as 17.08 and integrity workflow
 A->>B: UniqueAuditEvent
 B->>C: Записать event и receipt в транзакции
 C-->>B: scoped result
 B->>B: Сверить фактическую запись и digest
 B->>B: Вернуть неизменяемую квитанцию
 alt checks pass
  B-->>D: DurableAuditRecord
 else checks fail
  B-->>A: typed failure
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Commit durable
 Checked --> Processed: Запись целостна
 Processed --> Ready: Trace и event_id совпадают
 Received --> Rejected: invalid
 Checked --> Rejected: failure
 Processed --> Rejected: fence failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** atomic(event,receipt,sequence); latency=commit_ack−admit; O(B) payload write.

**5. Алгоритм**

<details>
<summary><strong>Блок-схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Записать event и receipt в транзакции"]
 A --> Q{"Commit durable?"}
 Q -->|Да| B["Сверить фактическую запись и digest"]
 Q -->|Нет| X["Typed failure"]
 B --> W{"Запись целостна?"}
 W -->|Да| C["Вернуть неизменяемую квитанцию"]
 W -->|Нет| X
 C --> R{"Trace и event_id совпадают?"}
 R -->|Да| O["DurableAuditRecord"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод: validate(input,ctx); check_deadline(); Записать event и receipt в транзакции; require(Commit durable); Сверить фактическую запись и digest; require(Запись целостна); Вернуть неизменяемую квитанцию; require(Trace и event_id совпадают); return validated output. При неопределённом commit проверить исходную запись по event_id и digest.

**6. Выбор и альтернативы:** Append-only права запрещают UPDATE/DELETE штатным producer, физический WORM требует отдельного доказательства. Не возвращать receipt после volatile buffer. Не гарантировать глобальный порядок между shards.

**7. Источники:** NIST SP 800-92, Karen Kent, Murugiah Souppaya, §2–4; RFC 5848, John Kelsey, Jon Callas, Alexander Clemm; RFC 8785 §3, Anders Rundgren, Brady Jordan, Samuel Erdtman; W3C PROV-DM §5.1–5.2.

**8. Оракулы испытаний**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| AUD-04-T1 | sink failure → BLOCKED | NOT_RUN |
| AUD-04-T2 | crash before commit → no receipt | NOT_RUN |
| AUD-04-T3 | lost ack → resolve same ID | NOT_RUN |
| AUD-04-T4 | digest mismatch → CONFLICT | NOT_RUN |
| AUD-04-T5 | durable commit → DurableAuditRecord | NOT_RUN |

#### CMP-17.05 — Контроль целостности и обнаружение изменений / ALINA-CMP17-ALG05

**1. Назначение:** Контроль целостности и обнаружение изменений. Трасса TZ-M13/TZ-T13, ADR-FTH-004/009.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| DurableAuditRecord | Policy, strict event schema, durability, deadline | IntegrityCheckedRecord → 17.06 | Audit verifier, protected checkpoint store |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| prev_hash | hex64 | предыдущий hash |
| record_hash | hex64 | цепочка |
| sequence | uint | порядок |
| checkpoint_digest | hex64 | checkpoint |

Источники: предыдущий подблок, доверенная служба, CMP-02, AuditStore, локальные collectors. Постоянные: ALG05, schema enum, типы ошибок. Условно-постоянные: policy, canonical format, quotas, retention profile. Оперативные: переменные таблицы, изолированные по tenant и попытке.

**3. Выход:** IntegrityCheckedRecord → 17.06; нарушение → typed failure или зафиксированный дефект контрольного контура, не выдавать ложный durable receipt.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["DurableAuditRecord"] --> B["AuditIntegrityVerifier"]
 B -->|"Проверка"| C["Audit verifier, protected checkpoint store"]
 C -->|"Scoped result"| B
 B -->|"IntegrityCheckedRecord"| D["17.06"]
 B -->|"Typed failure"| X["Control gate"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class AuditIntegrityVerifier {
  +execute(DurableAuditRecord input) TypedResult
 }
 AuditIntegrityVerifier ..> DurableAuditRecord
 AuditIntegrityVerifier ..> IntegrityCheckedRecord
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as AuditIntegrityVerifier
 participant C as Audit verifier, protected checkpoint store
 participant D as 17.06
 A->>B: DurableAuditRecord
 B->>C: Проверить canonical event digest
 C-->>B: scoped result
 B->>B: Проверить порядковый номер и предыдущий hash
 B->>B: Сверить независимый checkpoint
 alt checks pass
  B-->>D: IntegrityCheckedRecord
 else checks fail
  B-->>A: typed failure
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Хеш совпадает
 Checked --> Processed: Цепочка непрерывна
 Processed --> Ready: Нет подтверждённой подмены
 Received --> Rejected: invalid
 Checked --> Rejected: failure
 Processed --> Rejected: fence failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** h_i=SHA256(canonical(tenant,partition,i,h_prev,event_digest)); O(B) append, O(N·B) full verification.

**5. Алгоритм**

<details>
<summary><strong>Блок-схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить canonical event digest"]
 A --> Q{"Хеш совпадает?"}
 Q -->|Да| B["Проверить порядковый номер и предыдущий hash"]
 Q -->|Нет| X["Typed failure"]
 B --> W{"Цепочка непрерывна?"}
 W -->|Да| C["Сверить независимый checkpoint"]
 W -->|Нет| X
 C --> R{"Нет подтверждённой подмены?"}
 R -->|Да| O["IntegrityCheckedRecord"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод: validate(input,ctx); check_deadline(); Проверить canonical event digest; require(Хеш совпадает); Проверить порядковый номер и предыдущий hash; require(Цепочка непрерывна); Сверить независимый checkpoint; require(Нет подтверждённой подмены); return validated output. При неопределённом commit проверить исходную запись по event_id и digest.

**6. Выбор и альтернативы:** Цепочка и подписанные checkpoints предлагаются как внутреннее расширение, не часть AuditReceipt. Hash chain без независимого anchor не защищает от полной перезаписи или усечения. Алгоритм подписи и WORM OPEN.

**7. Источники:** NIST SP 800-92, Karen Kent, Murugiah Souppaya, §2–4; RFC 5848, John Kelsey, Jon Callas, Alexander Clemm; RFC 8785 §3, Anders Rundgren, Brady Jordan, Samuel Erdtman; W3C PROV-DM §5.1–5.2.

**8. Оракулы испытаний**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| AUD-05-T1 | изменённый payload → defect | NOT_RUN |
| AUD-05-T2 | пропуск sequence → defect | NOT_RUN |
| AUD-05-T3 | перестановка → defect | NOT_RUN |
| AUD-05-T4 | усечение после anchor → detection по checkpoint | NOT_RUN |
| AUD-05-T5 | валидная запись → IntegrityCheckedRecord | NOT_RUN |

#### CMP-17.06 — Корреляция трасс и безопасная телеметрия / ALINA-CMP17-ALG06

**1. Назначение:** Корреляция трасс и безопасная телеметрия. Трасса TZ-M13/TZ-T13, ADR-FTH-004/009.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| IntegrityCheckedRecord | Policy, strict event schema, durability, deadline | TelemetryProjection → 17.07 | Local metrics and trace collector |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| trace_id | string | корреляция |
| event_type | enum | тип |
| outcome | enum | результат |
| latency_ms | uint | замер |
| metric_labels | map | ограниченные labels |

Источники: предыдущий подблок, доверенная служба, CMP-02, AuditStore, локальные collectors. Постоянные: ALG06, schema enum, типы ошибок. Условно-постоянные: policy, canonical format, quotas, retention profile. Оперативные: переменные таблицы, изолированные по tenant и попытке.

**3. Выход:** TelemetryProjection → 17.07; нарушение → typed failure или зафиксированный дефект контрольного контура, не выдавать ложный durable receipt.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["IntegrityCheckedRecord"] --> B["TelemetryProjector"]
 B -->|"Проверка"| C["Local metrics and trace collector"]
 C -->|"Scoped result"| B
 B -->|"TelemetryProjection"| D["17.07"]
 B -->|"Typed failure"| X["Control gate"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class TelemetryProjector {
  +execute(IntegrityCheckedRecord input) TypedResult
 }
 TelemetryProjector ..> IntegrityCheckedRecord
 TelemetryProjector ..> TelemetryProjection
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as TelemetryProjector
 participant C as Local metrics and trace collector
 participant D as 17.07
 A->>B: IntegrityCheckedRecord
 B->>C: Связать event с разрешённой трассой
 C-->>B: scoped result
 B->>B: Сформировать агрегаты без payload
 B->>B: Передать local collector в пределах квоты
 alt checks pass
  B-->>D: TelemetryProjection
 else checks fail
  B-->>A: typed failure
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Trace binding подтверждён
 Checked --> Processed: Нет секретов и high-cardinality labels
 Processed --> Ready: Projection безопасна
 Received --> Rejected: invalid
 Checked --> Rejected: failure
 Processed --> Rejected: fence failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** rate=count/Δt, error_rate=failed/total, p95 pinned quantile; O(N) aggregation.

**5. Алгоритм**

<details>
<summary><strong>Блок-схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Связать event с разрешённой трассой"]
 A --> Q{"Trace binding подтверждён?"}
 Q -->|Да| B["Сформировать агрегаты без payload"]
 Q -->|Нет| X["Typed failure"]
 B --> W{"Нет секретов и high-cardinality labels?"}
 W -->|Да| C["Передать local collector в пределах квоты"]
 W -->|Нет| X
 C --> R{"Projection безопасна?"}
 R -->|Да| O["TelemetryProjection"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод: validate(input,ctx); check_deadline(); Связать event с разрешённой трассой; require(Trace binding подтверждён); Сформировать агрегаты без payload; require(Нет секретов и high-cardinality labels); Передать local collector в пределах квоты; require(Projection безопасна); return validated output. При неопределённом commit проверить исходную запись по event_id и digest.

**6. Выбор и альтернативы:** Observability отделена от обязательного audit: сбой необязательной метрики не отменяет durable receipt. Не использовать trace_id, object_ref, principal как metric labels. OTel adapter проектный.

**7. Источники:** NIST SP 800-92, Karen Kent, Murugiah Souppaya, §2–4; RFC 5848, John Kelsey, Jon Callas, Alexander Clemm; RFC 8785 §3, Anders Rundgren, Brady Jordan, Samuel Erdtman; W3C PROV-DM §5.1–5.2.

**8. Оракулы испытаний**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| AUD-06-T1 | секрет в label → reject projection | NOT_RUN |
| AUD-06-T2 | trace mismatch → defect | NOT_RUN |
| AUD-06-T3 | collector outage → audit persists | NOT_RUN |
| AUD-06-T4 | нулевой denominator → N/A | NOT_RUN |
| AUD-06-T5 | валидные агрегаты → TelemetryProjection | NOT_RUN |

#### CMP-17.07 — Хранение, доступ и контроль срока / ALINA-CMP17-ALG07

**1. Назначение:** Хранение, доступ и контроль срока. Трасса TZ-M13/TZ-T13, ADR-FTH-004/009.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| TelemetryProjection | Policy, strict event schema, durability, deadline | RetentionCheckedAudit → Authorized auditor | AuditStore, restricted audit reader, retention policy |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| retention_days | uint | срок |
| mean_bytes | uint | размер |
| event_rate | uint | события в день |
| legal_hold | bool | ограничение |
| storage_budget | uint | квота |

Источники: предыдущий подблок, доверенная служба, CMP-02, AuditStore, локальные collectors. Постоянные: ALG07, schema enum, типы ошибок. Условно-постоянные: policy, canonical format, quotas, retention profile. Оперативные: переменные таблицы, изолированные по tenant и попытке.

**3. Выход:** RetentionCheckedAudit → Authorized auditor; нарушение → typed failure или зафиксированный дефект контрольного контура, не выдавать ложный durable receipt.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["TelemetryProjection"] --> B["AuditRetentionGate"]
 B -->|"Проверка"| C["AuditStore, restricted audit reader, retention policy"]
 C -->|"Scoped result"| B
 B -->|"RetentionCheckedAudit"| D["Authorized auditor"]
 B -->|"Typed failure"| X["Control gate"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class AuditRetentionGate {
  +execute(TelemetryProjection input) TypedResult
 }
 AuditRetentionGate ..> TelemetryProjection
 AuditRetentionGate ..> RetentionCheckedAudit
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as AuditRetentionGate
 participant C as AuditStore, restricted audit reader, retention policy
 participant D as Authorized auditor
 A->>B: TelemetryProjection
 B->>C: Проверить доступ к журналу по отдельному мандату
 C-->>B: scoped result
 B->>B: Проверить retention и доступную ёмкость
 B->>B: Применить lifecycle без скрытого удаления
 alt checks pass
  B-->>D: RetentionCheckedAudit
 else checks fail
  B-->>A: typed failure
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Чтение разрешено
 Checked --> Processed: Срок и capacity утверждены
 Processed --> Ready: Audit evidence защищено
 Received --> Rejected: invalid
 Checked --> Rejected: failure
 Processed --> Rejected: fence failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** raw_bytes≈events_per_day·mean_bytes·retention_days; replication/index overhead отдельно.

**5. Алгоритм**

<details>
<summary><strong>Блок-схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить доступ к журналу по отдельному мандату"]
 A --> Q{"Чтение разрешено?"}
 Q -->|Да| B["Проверить retention и доступную ёмкость"]
 Q -->|Нет| X["Typed failure"]
 B --> W{"Срок и capacity утверждены?"}
 W -->|Да| C["Применить lifecycle без скрытого удаления"]
 W -->|Нет| X
 C --> R{"Audit evidence защищено?"}
 R -->|Да| O["RetentionCheckedAudit"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод: validate(input,ctx); check_deadline(); Проверить доступ к журналу по отдельному мандату; require(Чтение разрешено); Проверить retention и доступную ёмкость; require(Срок и capacity утверждены); Применить lifecycle без скрытого удаления; require(Audit evidence защищено); return validated output. При неопределённом commit проверить исходную запись по event_id и digest.

**6. Выбор и альтернативы:** Отдельный read/retention API вне CMP17Request. Не удалять данные для освобождения места без утверждённого правилa. При исчерпании обязательного sink fail closed. Legal hold и WORM требуют согласования.

**7. Источники:** NIST SP 800-92, Karen Kent, Murugiah Souppaya, §2–4; RFC 5848, John Kelsey, Jon Callas, Alexander Clemm; RFC 8785 §3, Anders Rundgren, Brady Jordan, Samuel Erdtman; W3C PROV-DM §5.1–5.2.

**8. Оракулы испытаний**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| AUD-07-T1 | чужой auditor → DENIED | NOT_RUN |
| AUD-07-T2 | нет retention policy → REVIEW_REQUIRED | NOT_RUN |
| AUD-07-T3 | capacity exhausted → BLOCKED writes | NOT_RUN |
| AUD-07-T4 | hold → no deletion | NOT_RUN |
| AUD-07-T5 | валидный lifecycle → RetentionCheckedAudit | NOT_RUN |

#### CMP-17.08 — Разрешающая выдача AuditReceipt и отказоустойчивость / ALINA-CMP17-ALG08

**1. Назначение:** Разрешающая выдача AuditReceipt и отказоустойчивость. Трасса TZ-M13/TZ-T13, ADR-FTH-004/009.

| I — вход | C — управление | O — выход | M — механизм |
|---|---|---|---|
| DurableAuditRecord | Policy, strict event schema, durability, deadline | CMP17Result → Authorized producer | AuditStore, producer control gate |

**2. Информационное обеспечение**

| Переменная | Тип | Назначение |
|---|---|---|
| event_id | string | ID |
| audit_id | string | квитанция |
| event_sha256 | hex64 | хеш |
| recorded_at | datetime | время |
| trace_id | string | трасса |

Источники: предыдущий подблок, доверенная служба, CMP-02, AuditStore, локальные collectors. Постоянные: ALG08, schema enum, типы ошибок. Условно-постоянные: policy, canonical format, quotas, retention profile. Оперативные: переменные таблицы, изолированные по tenant и попытке.

**3. Выход:** CMP17Result → Authorized producer; нарушение → typed failure или зафиксированный дефект контрольного контура, не выдавать ложный durable receipt.

<details>
<summary><strong>DFD</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 A["DurableAuditRecord"] --> B["AuditReleaseGate"]
 B -->|"Проверка"| C["AuditStore, producer control gate"]
 C -->|"Scoped result"| B
 B -->|"CMP17Result"| D["Authorized producer"]
 B -->|"Typed failure"| X["Control gate"]
```

</details>

<details>
<summary><strong>UML Class</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class AuditReleaseGate {
  +execute(DurableAuditRecord input) TypedResult
 }
 AuditReleaseGate ..> DurableAuditRecord
 AuditReleaseGate ..> CMP17Result
```

</details>

<details>
<summary><strong>UML Sequence</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Previous gate
 participant B as AuditReleaseGate
 participant C as AuditStore, producer control gate
 participant D as Authorized producer
 A->>B: DurableAuditRecord
 B->>C: Проверить строгий AuditReceipt
 C-->>B: scoped result
 B->>B: Перепроверить текущий мандат producer
 B->>B: Выдать квитанцию управляющему компоненту
 alt checks pass
  B-->>D: CMP17Result
 else checks fail
  B-->>A: typed failure
 end
```

</details>

<details>
<summary><strong>UML State</strong> — раскрыть схему</summary>

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checked: Поля и digest соответствуют
 Checked --> Processed: Доступ актуален
 Processed --> Ready: Durability подтверждена
 Received --> Rejected: invalid
 Checked --> Rejected: failure
 Processed --> Rejected: fence failure
 Ready --> [*]
 Rejected --> [*]
```

</details>

**4. Математическое обоснование:** release=valid_receipt∧durable∧current_access; O(1) receipt lookup.

**5. Алгоритм**

<details>
<summary><strong>Блок-схема</strong> — раскрыть схему</summary>

```mermaid
flowchart TD
 S([Начало]) --> A["Проверить строгий AuditReceipt"]
 A --> Q{"Поля и digest соответствуют?"}
 Q -->|Да| B["Перепроверить текущий мандат producer"]
 Q -->|Нет| X["Typed failure"]
 B --> W{"Доступ актуален?"}
 W -->|Да| C["Выдать квитанцию управляющему компоненту"]
 W -->|Нет| X
 C --> R{"Durability подтверждена?"}
 R -->|Да| O["CMP17Result"]
 R -->|Нет| X
 O & X --> T([Конец])
```

</details>


Псевдокод: validate(input,ctx); check_deadline(); Проверить строгий AuditReceipt; require(Поля и digest соответствуют); Перепроверить текущий мандат producer; require(Доступ актуален); Выдать квитанцию управляющему компоненту; require(Durability подтверждена); return validated output. При неопределённом commit проверить исходную запись по event_id и digest.

**6. Выбор и альтернативы:** Обязательный audit failure блокирует защищённую операцию. Для distributed business commit использовать transactional outbox и согласованный release fence, не считать отдельный audit append атомарным с business store. Telemetry и retention не обязательные synchronous gates.

**7. Источники:** NIST SP 800-92, Karen Kent, Murugiah Souppaya, §2–4; RFC 5848, John Kelsey, Jon Callas, Alexander Clemm; RFC 8785 §3, Anders Rundgren, Brady Jordan, Samuel Erdtman; W3C PROV-DM §5.1–5.2.

**8. Оракулы испытаний**

| ID | Проверка и ожидаемый результат | Состояние |
|---|---|---|
| AUD-08-T1 | нет durable receipt → BLOCKED | NOT_RUN |
| AUD-08-T2 | отзыв producer → DENIED | NOT_RUN |
| AUD-08-T3 | повтор после lost ack → same receipt | NOT_RUN |
| AUD-08-T4 | сбой необязательной telemetry → receipt допустим | NOT_RUN |
| AUD-08-T5 | валидный receipt → CMP17Result | NOT_RUN |

### CMP-17 — информационная модель и контроль эксплуатации

<details>
<summary><strong>ERD</strong> — раскрыть схему</summary>

```mermaid
erDiagram
 AUDIT_EVENT ||--|| AUDIT_RECEIPT : records
 AUDIT_EVENT ||--o| INTEGRITY_RECORD : anchors
 AUDIT_EVENT {
 string tenant_id PK
 string event_id PK
 string event_type
 string object_ref
 string trace_id
 string outcome
 string policy_revision
 int revocation_epoch
 }
 AUDIT_RECEIPT {
 string tenant_id PK
 string audit_id PK
 string event_id FK
 string event_sha256
 string recorded_at
 }
 INTEGRITY_RECORD {
 string tenant_id PK
 string partition_id PK
 int sequence PK
 string event_id FK
 string previous_hash
 string record_hash
 }
```

</details>


| Порт | Вход | Выход |
|---|---|---|
| record | CMP17Request | CMP17Result |
| success | durable AuditEvent | AuditReceipt |
| integrity/telemetry/retention | authorized internal control | proposed internal records |
| failure | rejected gate | DomainError |

**Инварианты:** unique(tenant,event_id), receipt FK к точному событию; trace index scoped. AuditEvent enum ADMIT/DECIDE/READ/BUILD/RUN/REVIEW/PUBLISH/REVOKE/DELIVER/ATTEST, outcome ALLOW/DENY/BLOCKED/COMPLETED. AuditReceipt содержит event_id,audit_id,event_sha256,recorded_at,trace_id. Серверное время UTC, локальный порядок sequence не выводится из timestamp. Hash chain проверяется отдельно, подписи и внешние anchors требуют ADR. Обязательные операции не выпускают protected output без receipt; атомарность между бизнес-транзакцией и аудитом требует outbox/fence, не подразумевается автоматически.

**Будущий сайт:** защищённый Audit Explorer с фильтрами типа, времени, результата и trace, только разрешённые записи; dashboard агрегированных latency/error/throughput и sink capacity. Не показывать секреты, raw query, скрытые IDs. Read API, роли аудиторов и экспорт отдельно согласуются.

**ПМИ:** проверять crash/retry, durable append, конфликт ID, подмену digest, потерю ack, отказ sink, отсутствие секретов, spoof producer, cross-tenant read, retention hold. Измерять append latency p95, failure rate, outbox lag, storage utilization, integrity defects, no unauthorized disclosures в тестовом наборе. Пример sizing: 100000 events/day × 512 bytes × 30 days = 1.536 GB до overhead, не фактический замер. 40 оракулов NOT_RUN.

**Источники:** 
- Karen Kent, Murugiah Souppaya. *Guide to Computer Security Log Management*, 2006, [NIST SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final), §2–4. Организация, хранение и защита журналов.
- John Kelsey, Jon Callas, Alexander Clemm. *Signed Syslog Messages*, 2010, [RFC 5848](https://www.ietf.org/ietf-ftp/rfc/rfc5848.html). Подписанные сообщения и выявление нарушения последовательности как рассматриваемая альтернатива.
- Anders Rundgren, Brady Jordan, Samuel Erdtman. [RFC 8785 §3](https://www.rfc-editor.org/rfc/rfc8785.html#section-3).
- Luc Moreau, Paolo Missier. [W3C PROV-DM](https://www.w3.org/TR/prov-dm/), §5.1–5.2.

**Открытые ADR:** producer service identity, несквозная авторизация без рекурсии, durable sink/WORM, chain checkpoints, policy fence, outbox, retention, read API, OpenTelemetry integration. Формальная экспертиза ГОСТ Р 59795-2021 и ГОСТ 19.701-90 не завершена. Реализация и квалификация NOT_QUALIFIED.

## CMP-18 — Provenance (MVP)
**Трасса:** TZ-M13 → TZ-T13; ADR-FTH-002, ADR-FTH-009; источники: [PROV](https://www.w3.org/TR/prov-dm/#term-Derivation), [JCS](https://www.rfc-editor.org/rfc/rfc8785.html#section-3), [BAGIT](https://www.rfc-editor.org/rfc/rfc8493.html). Контракт: `CMP18Request` / `CMP18Result`.

### DFD
```mermaid
flowchart TD
  A["Build or Source Owner"] -->|"artifact + build metadata"| C["CMP-18 Provenance"]
  C -->|"hash artifact and dependencies, bind SBOM/model/license metadata"| X["ManifestSigner"]
  X -->|"bounded result"| C
  C -->|"verify signature at release, record manifest and receipt"| D[("ProvenanceStore")]
  D -->|"artifact_id + artifact_sha256"| C
  C -->|"ProvenanceManifest or DomainError"| A
```
### UML class (проектный интерфейс)
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ProvenanceService {
  +attest(CMP18Request request) CMP18Result
 }
 class ManifestSigner {
  +applyAuthorized()
 }
 class ProvenanceStore {
  +readScoped()
  +persistReceipt()
 }
 ProvenanceService --> ManifestSigner : invokes
 ProvenanceService --> ProvenanceStore : scoped persistence
 ProvenanceService ..> CMP18Request
 ProvenanceService ..> CMP18Result
```

</details>
### UML sequence
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Build or Source Owner
 participant C as CMP-18
 participant P as Policy and Audit
 participant X as ManifestSigner
 participant D as ProvenanceStore
 A->>C: attest request
 C->>P: verify authority and epoch
 alt denied or stale
  C-->>A: typed error, redacted trace
 else permitted
  C->>X: validate authorized builder and immutable artifact input
  X-->>C: hash artifact and dependencies, bind SBOM/model/license metadata
  C->>P: recheck dependencies and receipt
  alt gate fails
   C-->>A: BLOCKED or REVIEW_REQUIRED
  else gate passes
   C->>D: verify signature at release, record manifest and receipt
   D-->>C: durable result or receipt
   C-->>A: ProvenanceManifest
  end
 end
```

</details>
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + artifact_id + artifact_sha256`; основная идентичность: `artifact_id + artifact_sha256`. Логические PK/FK/кардинальности: Artifact:(tenant,artifact_id,digest); Provenance FK artifact plus build revision; signature verification record.
- Алгоритм: validate authorized builder and immutable artifact input → hash artifact and dependencies; bind SBOM/model/license metadata → verify signature at release; record manifest and receipt.
- Расчёт: SHA256 over stable bytes; canonical manifest digest independent of storage path. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: tampered build or unknown signer → no release.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `ProvenanceManifest`, привязанный к `artifact_id + artifact_sha256`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T13; runtime NOT_RUN.

### CMP-18 — детализация 18.01–18.08 (09.12.2026)

**DESIGN / REVIEW_REQUIRED.** TZ-M13 → TZ-T13; ADR-FTH-002/009. Внешний порт `attest(CMP18Request) -> CMP18Result` не меняется. На входе только ctx, artifact_id, artifact_sha256, build_revision; остальные сведения разрешаются по доверенным внутренним реестрам. Манифест содержит ровно восемь полей действующей JSON Schema. Подпись, policy, verification receipt и граф PROV — внутренние записи, не дополнительные поля публичного результата. Отсутствие доказательства не означает недостоверность факта, но блокирует подтверждённый выпуск. Подписанный манифест не доказывает истинность содержимого или успешную квалификацию.

<details>
<summary><strong>Структурная схема CMP-18</strong></summary>

```mermaid
flowchart TD
 A["Trusted caller"] --> B["18.01 Mandate"]
 B --> C["18.02 Pin artifact"]
 C --> D["18.03 Dependency graph"]
 D --> E["18.04 Metadata"]
 E --> F["18.05 Canonicalize"]
 F --> G["18.06 Verify signature"]
 G --> H["18.07 Commit"]
 H --> I["18.08 Release gate"]
 I --> J["CMP18Result"]
```

</details>

#### CMP-18.01 — Приём и мандат / ALINA-CMP18-ALG01

| ICOM | Описание |
|---|---|
| Input | `CMP18Request` от CMP-01 / build owner |
| Control | policy_revision, epoch, allowed_builder; TZ-M13; действующая политика CMP-02 |
| Output | `AuthorizedBuild` в CMP-18.02; иначе типизированная ошибка |
| Mechanism | Доверенный адаптер, локальная транзакция или ограниченная чистая функция |
| Переменные | `ctx`, `artifact_id`, `artifact_sha256`, `build_revision` |
| Константы / конфигурация | policy_revision, epoch, allowed_builder; численные лимиты фиксируются в CMP-15 после измерений, не встраиваются произвольно |

**Алгоритм:** проверить доверенный ServerContext и раздельный мандат attest; разрешение чтения не означает разрешение подписи.

**Обоснование:** deny by default; ABAC предпочтительнее проверки роли без ресурса. Отказ: missing mandate; downstream не получает успешный результат. Все проверки tenant-scoped, без утечки запрещённых идентификаторов в ошибках.

<details>
<summary><strong>DFD, UML и схема алгоритма 18.01</strong></summary>

```mermaid
flowchart TD
 A["CMP-01 / build owner"] -->|"CMP18Request"| B["CMP-18.01"]
 P["Policy and limits"] --> B
 B -->|"AuthorizedBuild"| C["CMP-18.02"]
 B -->|"DomainError"| A
```

```mermaid
classDiagram
 class Step01 {
  +execute(input) StepResult
 }
 class CMP18Request {
  +scopedIdentity
 }
 class AuthorizedBuild {
  +verifiedReference
 }
 Step01 ..> CMP18Request : accepts
 Step01 ..> AuthorizedBuild : returns
```

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as CMP-18.01
 participant P as Trusted adapter
 A->>B: CMP18Request
 B->>P: validate scoped references
 P-->>B: bounded decision
 alt valid and current
  B-->>A: AuthorizedBuild
 else invalid or unavailable
  B-->>A: DomainError
 end
```

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checking
 Checking --> Accepted: checks pass
 Checking --> Blocked: checks fail
 Accepted --> [*]
 Blocked --> [*]
```

```mermaid
flowchart TD
 A([Start]) --> B["Resolve trusted identity"]
 B --> C["Check attest mandate"]
 C --> D{"Validate epoch?"}
 D -->|Yes| E["Pin authorized identifiers"]
 D -->|No| F["DENIED"]
 E --> G([End])
 F --> G
```

</details>

**Псевдокод (проектный, не исполняемый):**

```text
step_01(input, server_context):
  ctx = trusted_context()
  require_attest_mandate(ctx, artifact_id, build_revision)
  require_current_epoch(ctx)
  return AuthorizedBuild(ctx, artifact_id, artifact_sha256, build_revision)
```

| Oracle | Fixture | Ожидаемый результат |
|---|---|---|
| T18-01-1 | valid scoped builder | Успех, точная привязка версий и выход соответствует контракту; NOT_RUN |
| T18-01-2 | foreign tenant | Не допустить некорректного выпуска, состояние и причина фиксируются, защищённые данные не раскрываются; NOT_RUN |
| T18-01-3 | stale epoch | Не допустить некорректного выпуска, состояние и причина фиксируются, защищённые данные не раскрываются; NOT_RUN |
| T18-01-4 | read-only mandate | Не допустить некорректного выпуска, состояние и причина фиксируются, защищённые данные не раскрываются; NOT_RUN |
| T18-01-5 | untrusted ctx | Не допустить некорректного выпуска, состояние и причина фиксируются, защищённые данные не раскрываются; NOT_RUN |

#### CMP-18.02 — Фиксация артефакта / ALINA-CMP18-ALG02

| ICOM | Описание |
|---|---|
| Input | `AuthorizedBuild` от Immutable Artifact Store |
| Control | SHA-256, chunk_size, max_bytes; TZ-M13; действующая политика CMP-02 |
| Output | `PinnedArtifact` в CMP-18.03; иначе типизированная ошибка |
| Mechanism | Доверенный адаптер, локальная транзакция или ограниченная чистая функция |
| Переменные | `object_version`, `expected_digest`, `actual_digest`, `bytes_read` |
| Константы / конфигурация | SHA-256, chunk_size, max_bytes; численные лимиты фиксируются в CMP-15 после измерений, не встраиваются произвольно |

**Алгоритм:** открыть неизменяемую версию через серверный локатор, потоково вычислить SHA-256, сверить заявленный digest и размер; запретить произвольные пути и URL.

**Обоснование:** потоковое хеширование O(B), память O(chunk_size); не хешировать имя файла. Отказ: digest mismatch; downstream не получает успешный результат. Все проверки tenant-scoped, без утечки запрещённых идентификаторов в ошибках.

<details>
<summary><strong>DFD, UML и схема алгоритма 18.02</strong></summary>

```mermaid
flowchart TD
 A["Immutable Artifact Store"] -->|"AuthorizedBuild"| B["CMP-18.02"]
 P["Policy and limits"] --> B
 B -->|"PinnedArtifact"| C["CMP-18.03"]
 B -->|"DomainError"| A
```

```mermaid
classDiagram
 class Step02 {
  +execute(input) StepResult
 }
 class AuthorizedBuild {
  +scopedIdentity
 }
 class PinnedArtifact {
  +verifiedReference
 }
 Step02 ..> AuthorizedBuild : accepts
 Step02 ..> PinnedArtifact : returns
```

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as CMP-18.02
 participant P as Trusted adapter
 A->>B: AuthorizedBuild
 B->>P: validate scoped references
 P-->>B: bounded decision
 alt valid and current
  B-->>A: PinnedArtifact
 else invalid or unavailable
  B-->>A: DomainError
 end
```

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checking
 Checking --> Accepted: checks pass
 Checking --> Blocked: checks fail
 Accepted --> [*]
 Blocked --> [*]
```

```mermaid
flowchart TD
 A([Start]) --> B["Resolve immutable version"]
 B --> C["Stream bytes and hash"]
 C --> D{"Compare digest and length?"}
 D -->|Yes| E["Pin artifact version"]
 D -->|No| F["BLOCKED"]
 E --> G([End])
 F --> G
```

</details>

**Псевдокод (проектный, не исполняемый):**

```text
step_02(input, server_context):
  v = resolve_immutable_version(input)
  digest, size = sha256_stream(v, max_bytes)
  require(digest == input.artifact_sha256)
  return PinnedArtifact(v, digest, size)
```

| Oracle | Fixture | Ожидаемый результат |
|---|---|---|
| T18-02-1 | exact bytes | Успех, точная привязка версий и выход соответствует контракту; NOT_RUN |
| T18-02-2 | modified byte | Не допустить некорректного выпуска, состояние и причина фиксируются, защищённые данные не раскрываются; NOT_RUN |
| T18-02-3 | missing version | Не допустить некорректного выпуска, состояние и причина фиксируются, защищённые данные не раскрываются; NOT_RUN |
| T18-02-4 | size limit | Не допустить некорректного выпуска, состояние и причина фиксируются, защищённые данные не раскрываются; NOT_RUN |
| T18-02-5 | path traversal | Не допустить некорректного выпуска, состояние и причина фиксируются, защищённые данные не раскрываются; NOT_RUN |

#### CMP-18.03 — Граф происхождения / ALINA-CMP18-ALG03

| ICOM | Описание |
|---|---|
| Input | `PinnedArtifact` от Build Registry / Source Registry |
| Control | max_nodes, max_edges, max_depth; TZ-M13; действующая политика CMP-02 |
| Output | `DependencyClosure` в CMP-18.04; иначе типизированная ошибка |
| Mechanism | Доверенный адаптер, локальная транзакция или ограниченная чистая функция |
| Переменные | `entity_id`, `activity_id`, `agent_id`, `edges`, `visited`, `active` |
| Константы / конфигурация | max_nodes, max_edges, max_depth; численные лимиты фиксируются в CMP-15 после измерений, не встраиваются произвольно |

**Алгоритм:** получить точные версии использованных сущностей и действий из доверенных реестров; итеративный DFS с цветами обнаруживает цикл в графе derives; неполный обход запрещает выпуск.

**Обоснование:** PROV-DM Entity Activity Agent; DFS O(V+E), память O(V); граф против плоского списка для транзитивных зависимостей. Отказ: cycle or incomplete graph; downstream не получает успешный результат. Все проверки tenant-scoped, без утечки запрещённых идентификаторов в ошибках.

<details>
<summary><strong>DFD, UML и схема алгоритма 18.03</strong></summary>

```mermaid
flowchart TD
 A["Build Registry / Source Registry"] -->|"PinnedArtifact"| B["CMP-18.03"]
 P["Policy and limits"] --> B
 B -->|"DependencyClosure"| C["CMP-18.04"]
 B -->|"DomainError"| A
```

```mermaid
classDiagram
 class Step03 {
  +execute(input) StepResult
 }
 class PinnedArtifact {
  +scopedIdentity
 }
 class DependencyClosure {
  +verifiedReference
 }
 Step03 ..> PinnedArtifact : accepts
 Step03 ..> DependencyClosure : returns
```

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as CMP-18.03
 participant P as Trusted adapter
 A->>B: PinnedArtifact
 B->>P: validate scoped references
 P-->>B: bounded decision
 alt valid and current
  B-->>A: DependencyClosure
 else invalid or unavailable
  B-->>A: DomainError
 end
```

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checking
 Checking --> Accepted: checks pass
 Checking --> Blocked: checks fail
 Accepted --> [*]
 Blocked --> [*]
```

```mermaid
flowchart TD
 A([Start]) --> B["Load exact dependency edges"]
 B --> C["Run bounded DFS"]
 C --> D{"Check cycles and completeness?"}
 D -->|Yes| E["Freeze closure"]
 D -->|No| F["REVIEW_REQUIRED"]
 E --> G([End])
 F --> G
```

</details>

**Псевдокод (проектный, не исполняемый):**

```text
step_03(input, server_context):
  stack = [(root, ENTER)]
  while stack: visit_exact_version_with_colors(stack, limits)
  require(no_cycle and complete and all_edges_scoped)
  return freeze_closure(visited, edges)
```

| Oracle | Fixture | Ожидаемый результат |
|---|---|---|
| T18-03-1 | shared ancestor once | Успех, точная привязка версий и выход соответствует контракту; NOT_RUN |
| T18-03-2 | cycle | Не допустить некорректного выпуска, состояние и причина фиксируются, защищённые данные не раскрываются; NOT_RUN |
| T18-03-3 | missing ancestor | Не допустить некорректного выпуска, состояние и причина фиксируются, защищённые данные не раскрываются; NOT_RUN |
| T18-03-4 | cross tenant edge | Не допустить некорректного выпуска, состояние и причина фиксируются, защищённые данные не раскрываются; NOT_RUN |
| T18-03-5 | budget exceeded | Не допустить некорректного выпуска, состояние и причина фиксируются, защищённые данные не раскрываются; NOT_RUN |

#### CMP-18.04 — Проверка SBOM, модели и лицензии / ALINA-CMP18-ALG04

| ICOM | Описание |
|---|---|
| Input | `DependencyClosure` от Component Registry |
| Control | allowed_license_policy, required_metadata; TZ-M13; действующая политика CMP-02 |
| Output | `VerifiedMetadata` в CMP-18.05; иначе типизированная ошибка |
| Mechanism | Доверенный адаптер, локальная транзакция или ограниченная чистая функция |
| Переменные | `sbom_sha256`, `model_revision`, `license_ref`, `dependency_status` |
| Константы / конфигурация | allowed_license_policy, required_metadata; численные лимиты фиксируются в CMP-15 после измерений, не встраиваются произвольно |

**Алгоритм:** сверить SBOM с фактическим набором зависимостей и его digest; связать точную ревизию модели и лицензионное решение; неизвестное значение переводит на REVIEW_REQUIRED.

**Обоснование:** проверка по версиям и набору, не по названию пакета; provenance не заменяет проверку лицензии или уязвимостей. Отказ: unknown license; downstream не получает успешный результат. Все проверки tenant-scoped, без утечки запрещённых идентификаторов в ошибках.

<details>
<summary><strong>DFD, UML и схема алгоритма 18.04</strong></summary>

```mermaid
flowchart TD
 A["Component Registry"] -->|"DependencyClosure"| B["CMP-18.04"]
 P["Policy and limits"] --> B
 B -->|"VerifiedMetadata"| C["CMP-18.05"]
 B -->|"DomainError"| A
```

```mermaid
classDiagram
 class Step04 {
  +execute(input) StepResult
 }
 class DependencyClosure {
  +scopedIdentity
 }
 class VerifiedMetadata {
  +verifiedReference
 }
 Step04 ..> DependencyClosure : accepts
 Step04 ..> VerifiedMetadata : returns
```

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as CMP-18.04
 participant P as Trusted adapter
 A->>B: DependencyClosure
 B->>P: validate scoped references
 P-->>B: bounded decision
 alt valid and current
  B-->>A: VerifiedMetadata
 else invalid or unavailable
  B-->>A: DomainError
 end
```

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checking
 Checking --> Accepted: checks pass
 Checking --> Blocked: checks fail
 Accepted --> [*]
 Blocked --> [*]
```

```mermaid
flowchart TD
 A([Start]) --> B["Resolve SBOM and model"]
 B --> C["Compare dependency set"]
 C --> D{"Check license policy?"}
 D -->|Yes| E["Freeze verified metadata"]
 D -->|No| F["REVIEW_REQUIRED"]
 E --> G([End])
 F --> G
```

</details>

**Псевдокод (проектный, не исполняемый):**

```text
step_04(input, server_context):
  sbom = resolve_pinned_sbom(input)
  require(sbom.dependencies == input.actual_dependencies)
  require(exact_model_revision and license_policy_allows_all)
  return freeze_metadata(sbom, model, license_decision)
```

| Oracle | Fixture | Ожидаемый результат |
|---|---|---|
| T18-04-1 | matching metadata | Успех, точная привязка версий и выход соответствует контракту; NOT_RUN |
| T18-04-2 | SBOM mismatch | Не допустить некорректного выпуска, состояние и причина фиксируются, защищённые данные не раскрываются; NOT_RUN |
| T18-04-3 | floating model tag | Не допустить некорректного выпуска, состояние и причина фиксируются, защищённые данные не раскрываются; NOT_RUN |
| T18-04-4 | revoked license | Не допустить некорректного выпуска, состояние и причина фиксируются, защищённые данные не раскрываются; NOT_RUN |
| T18-04-5 | missing dependency | Не допустить некорректного выпуска, состояние и причина фиксируются, защищённые данные не раскрываются; NOT_RUN |

#### CMP-18.05 — Канонизация манифеста / ALINA-CMP18-ALG05

| ICOM | Описание |
|---|---|
| Input | `VerifiedMetadata` от CMP-18.04 |
| Control | JCS RFC 8785, SHA-256, schema revision; TZ-M13; действующая политика CMP-02 |
| Output | `CanonicalManifest` в CMP-18.06; иначе типизированная ошибка |
| Mechanism | Доверенный адаптер, локальная транзакция или ограниченная чистая функция |
| Переменные | `artifact_id`, `artifact_sha256`, `build_revision`, `dependencies_sha256`, `sbom_sha256`, `model_revision`, `license_ref`, `manifest_sha256` |
| Константы / конфигурация | JCS RFC 8785, SHA-256, schema revision; численные лимиты фиксируются в CMP-15 после измерений, не встраиваются произвольно |

**Алгоритм:** отсортировать зависимости по стабильным ключам, канонизировать массив JCS и вычислить dependencies_sha256; канонизировать семь полей манифеста без manifest_sha256, вычислить digest и добавить восьмое поле.

**Обоснование:** RFC 8785 вместо произвольного JSON sort_keys; исключение самоссылки; версия схемы фиксируется отдельно. Отказ: invalid canonical input; downstream не получает успешный результат. Все проверки tenant-scoped, без утечки запрещённых идентификаторов в ошибках.

<details>
<summary><strong>DFD, UML и схема алгоритма 18.05</strong></summary>

```mermaid
flowchart TD
 A["CMP-18.04"] -->|"VerifiedMetadata"| B["CMP-18.05"]
 P["Policy and limits"] --> B
 B -->|"CanonicalManifest"| C["CMP-18.06"]
 B -->|"DomainError"| A
```

```mermaid
classDiagram
 class Step05 {
  +execute(input) StepResult
 }
 class VerifiedMetadata {
  +scopedIdentity
 }
 class CanonicalManifest {
  +verifiedReference
 }
 Step05 ..> VerifiedMetadata : accepts
 Step05 ..> CanonicalManifest : returns
```

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as CMP-18.05
 participant P as Trusted adapter
 A->>B: VerifiedMetadata
 B->>P: validate scoped references
 P-->>B: bounded decision
 alt valid and current
  B-->>A: CanonicalManifest
 else invalid or unavailable
  B-->>A: DomainError
 end
```

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checking
 Checking --> Accepted: checks pass
 Checking --> Blocked: checks fail
 Accepted --> [*]
 Blocked --> [*]
```

```mermaid
flowchart TD
 A([Start]) --> B["Sort dependency records"]
 B --> C["JCS encode and hash"]
 C --> D{"Validate manifest fields?"}
 D -->|Yes| E["Compute manifest digest"]
 D -->|No| F["INVALID"]
 E --> G([End])
 F --> G
```

</details>

**Псевдокод (проектный, не исполняемый):**

```text
step_05(input, server_context):
  deps_digest = sha256(jcs(sorted_dependencies))
  fields = build_seven_manifest_fields(input, deps_digest)
  digest = sha256(jcs(fields))
  return fields_with_manifest_digest(fields, digest)
```

| Oracle | Fixture | Ожидаемый результат |
|---|---|---|
| T18-05-1 | identical reordered fields | Успех, точная привязка версий и выход соответствует контракту; NOT_RUN |
| T18-05-2 | duplicate key | Не допустить некорректного выпуска, состояние и причина фиксируются, защищённые данные не раскрываются; NOT_RUN |
| T18-05-3 | nonfinite number | Не допустить некорректного выпуска, состояние и причина фиксируются, защищённые данные не раскрываются; NOT_RUN |
| T18-05-4 | changed dependency | Не допустить некорректного выпуска, состояние и причина фиксируются, защищённые данные не раскрываются; NOT_RUN |
| T18-05-5 | self digest excluded | Digest вычисляется без собственного поля, совпадает с эталоном; NOT_RUN |

#### CMP-18.06 — Подпись и верификация / ALINA-CMP18-ALG06

| ICOM | Описание |
|---|---|
| Input | `CanonicalManifest` от ManifestSigner |
| Control | trusted_key_registry, signature_algorithm_policy; TZ-M13; действующая политика CMP-02 |
| Output | `VerifiedAttestation` в CMP-18.07; иначе типизированная ошибка |
| Mechanism | Доверенный адаптер, локальная транзакция или ограниченная чистая функция |
| Переменные | `manifest_bytes`, `signature`, `key_id`, `signing_policy_revision`, `verification_status` |
| Константы / конфигурация | trusted_key_registry, signature_algorithm_policy; численные лимиты фиксируются в CMP-15 после измерений, не встраиваются произвольно |

**Алгоритм:** подписать канонические байты полного манифеста с domain separation и tenant binding только доверенным signer; сверить подпись, trust chain, разрешённый алгоритм и отзыв ключа.

**Обоснование:** хеш без подписи не доказывает авторство; секретный ключ остаётся в отдельном signer; алгоритм выбирается профилем ИБ. Отказ: unknown signer; downstream не получает успешный результат. Все проверки tenant-scoped, без утечки запрещённых идентификаторов в ошибках.

<details>
<summary><strong>DFD, UML и схема алгоритма 18.06</strong></summary>

```mermaid
flowchart TD
 A["ManifestSigner"] -->|"CanonicalManifest"| B["CMP-18.06"]
 P["Policy and limits"] --> B
 B -->|"VerifiedAttestation"| C["CMP-18.07"]
 B -->|"DomainError"| A
```

```mermaid
classDiagram
 class Step06 {
  +execute(input) StepResult
 }
 class CanonicalManifest {
  +scopedIdentity
 }
 class VerifiedAttestation {
  +verifiedReference
 }
 Step06 ..> CanonicalManifest : accepts
 Step06 ..> VerifiedAttestation : returns
```

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as CMP-18.06
 participant P as Trusted adapter
 A->>B: CanonicalManifest
 B->>P: validate scoped references
 P-->>B: bounded decision
 alt valid and current
  B-->>A: VerifiedAttestation
 else invalid or unavailable
  B-->>A: DomainError
 end
```

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checking
 Checking --> Accepted: checks pass
 Checking --> Blocked: checks fail
 Accepted --> [*]
 Blocked --> [*]
```

```mermaid
flowchart TD
 A([Start]) --> B["Resolve permitted signer"]
 B --> C["Sign tenant-bound bytes"]
 C --> D{"Verify signature and key status?"}
 D -->|Yes| E["Freeze attestation"]
 D -->|No| F["BLOCKED"]
 E --> G([End])
 F --> G
```

</details>

**Псевдокод (проектный, не исполняемый):**

```text
step_06(input, server_context):
  payload = framed(domain, tenant_id, jcs(input))
  signature = trusted_signer.sign(payload, key_id)
  require(verify(payload, signature, current_trust_policy))
  return VerifiedAttestation(input, signature, key_id)
```

| Oracle | Fixture | Ожидаемый результат |
|---|---|---|
| T18-06-1 | verified signature | Успех, точная привязка версий и выход соответствует контракту; NOT_RUN |
| T18-06-2 | tampered bytes | Не допустить некорректного выпуска, состояние и причина фиксируются, защищённые данные не раскрываются; NOT_RUN |
| T18-06-3 | wrong tenant | Не допустить некорректного выпуска, состояние и причина фиксируются, защищённые данные не раскрываются; NOT_RUN |
| T18-06-4 | revoked key | Не допустить некорректного выпуска, состояние и причина фиксируются, защищённые данные не раскрываются; NOT_RUN |
| T18-06-5 | signer timeout | Не допустить некорректного выпуска, состояние и причина фиксируются, защищённые данные не раскрываются; NOT_RUN |

#### CMP-18.07 — Транзакционная фиксация / ALINA-CMP18-ALG07

| ICOM | Описание |
|---|---|
| Input | `VerifiedAttestation` от ProvenanceStore / CMP-17 |
| Control | unique identity key, current epoch; TZ-M13; действующая политика CMP-02 |
| Output | `DurableAttestation` в CMP-18.08; иначе типизированная ошибка |
| Mechanism | Доверенный адаптер, локальная транзакция или ограниченная чистая функция |
| Переменные | `tenant_id`, `artifact_id`, `artifact_sha256`, `build_revision`, `manifest_sha256`, `audit_receipt` |
| Константы / конфигурация | unique identity key, current epoch; численные лимиты фиксируются в CMP-15 после измерений, не встраиваются произвольно |

**Алгоритм:** проверить неизменность версий и policy; зафиксировать манифест и detached signature как pending с уникальным ключом, получить обязательную квитанцию CMP-17, атомарно перевести в committed; повтор сверяет digest.

**Обоснование:** unique constraint плюс optimistic version CAS; pending не виден потребителю; не имитировать распределённую транзакцию. Отказ: receipt missing; downstream не получает успешный результат. Все проверки tenant-scoped, без утечки запрещённых идентификаторов в ошибках.

<details>
<summary><strong>DFD, UML и схема алгоритма 18.07</strong></summary>

```mermaid
flowchart TD
 A["ProvenanceStore / CMP-17"] -->|"VerifiedAttestation"| B["CMP-18.07"]
 P["Policy and limits"] --> B
 B -->|"DurableAttestation"| C["CMP-18.08"]
 B -->|"DomainError"| A
```

```mermaid
classDiagram
 class Step07 {
  +execute(input) StepResult
 }
 class VerifiedAttestation {
  +scopedIdentity
 }
 class DurableAttestation {
  +verifiedReference
 }
 Step07 ..> VerifiedAttestation : accepts
 Step07 ..> DurableAttestation : returns
```

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as CMP-18.07
 participant P as Trusted adapter
 A->>B: VerifiedAttestation
 B->>P: validate scoped references
 P-->>B: bounded decision
 alt valid and current
  B-->>A: DurableAttestation
 else invalid or unavailable
  B-->>A: DomainError
 end
```

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checking
 Checking --> Accepted: checks pass
 Checking --> Blocked: checks fail
 Accepted --> [*]
 Blocked --> [*]
```

```mermaid
flowchart TD
 A([Start]) --> B["Insert pending with unique key"]
 B --> C["Obtain CMP-17 receipt"]
 C --> D{"Check current epoch and CAS?"}
 D -->|Yes| E["Commit record"]
 D -->|No| F["BLOCKED"]
 E --> G([End])
 F --> G
```

</details>

**Псевдокод (проектный, не исполняемый):**

```text
step_07(input, server_context):
  pending = insert_or_match_exact(input, unique_key)
  receipt = audit_once(pending.identity, pending.manifest_digest)
  require(receipt.durable and current_epoch())
  return compare_and_set_committed(pending, receipt)
```

| Oracle | Fixture | Ожидаемый результат |
|---|---|---|
| T18-07-1 | durable committed record | Успех, точная привязка версий и выход соответствует контракту; NOT_RUN |
| T18-07-2 | duplicate exact | Повтор возвращает ту же запись, без нового манифеста; NOT_RUN |
| T18-07-3 | duplicate changed | Не допустить некорректного выпуска, состояние и причина фиксируются, защищённые данные не раскрываются; NOT_RUN |
| T18-07-4 | audit failure | Не допустить некорректного выпуска, состояние и причина фиксируются, защищённые данные не раскрываются; NOT_RUN |
| T18-07-5 | crash before commit | Не допустить некорректного выпуска, состояние и причина фиксируются, защищённые данные не раскрываются; NOT_RUN |

#### CMP-18.08 — Выдача и повторная проверка / ALINA-CMP18-ALG08

| ICOM | Описание |
|---|---|
| Input | `DurableAttestation` от CMP-18.07 / release gate |
| Control | deny by default, bounded response; TZ-M13; действующая политика CMP-02 |
| Output | `ProvenanceManifest` в CMP-01 / authorized owner; иначе типизированная ошибка |
| Mechanism | Доверенный адаптер, локальная транзакция или ограниченная чистая функция |
| Переменные | `record_id`, `current_epoch`, `current_key_status`, `verification_receipt` |
| Константы / конфигурация | deny by default, bounded response; численные лимиты фиксируются в CMP-15 после измерений, не встраиваются произвольно |

**Алгоритм:** при выдаче перечитать зафиксированные данные, проверить digest, подпись, разрешения на все зависимости и текущую policy; отдавать только поля CMP18Result; исторические записи не перезаписывать при отзыве.

**Обоснование:** разделить историческое свидетельство и актуальное право выпуска; повторная проверка защищает от устаревших разрешений. Отказ: revoked after commit; downstream не получает успешный результат. Все проверки tenant-scoped, без утечки запрещённых идентификаторов в ошибках.

<details>
<summary><strong>DFD, UML и схема алгоритма 18.08</strong></summary>

```mermaid
flowchart TD
 A["CMP-18.07 / release gate"] -->|"DurableAttestation"| B["CMP-18.08"]
 P["Policy and limits"] --> B
 B -->|"ProvenanceManifest"| C["CMP-01 / authorized owner"]
 B -->|"DomainError"| A
```

```mermaid
classDiagram
 class Step08 {
  +execute(input) StepResult
 }
 class DurableAttestation {
  +scopedIdentity
 }
 class ProvenanceManifest {
  +verifiedReference
 }
 Step08 ..> DurableAttestation : accepts
 Step08 ..> ProvenanceManifest : returns
```

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as CMP-18.08
 participant P as Trusted adapter
 A->>B: DurableAttestation
 B->>P: validate scoped references
 P-->>B: bounded decision
 alt valid and current
  B-->>A: ProvenanceManifest
 else invalid or unavailable
  B-->>A: DomainError
 end
```

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checking
 Checking --> Accepted: checks pass
 Checking --> Blocked: checks fail
 Accepted --> [*]
 Blocked --> [*]
```

```mermaid
flowchart TD
 A([Start]) --> B["Load committed attestation"]
 B --> C["Reverify signature and digest"]
 C --> D{"Check current dependency rights?"}
 D -->|Yes| E["Return exact manifest"]
 D -->|No| F["BLOCKED"]
 E --> G([End])
 F --> G
```

</details>

**Псевдокод (проектный, не исполняемый):**

```text
step_08(input, server_context):
  record = load_committed(input.identity)
  require(valid_manifest_digest(record) and verify_current_signature(record))
  require(all_dependencies_currently_authorized(record))
  return schema_validate_exact_manifest(record.manifest)
```

| Oracle | Fixture | Ожидаемый результат |
|---|---|---|
| T18-08-1 | current verified manifest | Успех, точная привязка версий и выход соответствует контракту; NOT_RUN |
| T18-08-2 | permission revoked | Не допустить некорректного выпуска, состояние и причина фиксируются, защищённые данные не раскрываются; NOT_RUN |
| T18-08-3 | storage tamper | Не допустить некорректного выпуска, состояние и причина фиксируются, защищённые данные не раскрываются; NOT_RUN |
| T18-08-4 | dependency withdrawn | Не допустить некорректного выпуска, состояние и причина фиксируются, защищённые данные не раскрываются; NOT_RUN |
| T18-08-5 | receipt not committed | Не допустить некорректного выпуска, состояние и причина фиксируются, защищённые данные не раскрываются; NOT_RUN |

<details>
<summary><strong>ERD — внутренние записи происхождения</strong></summary>

```mermaid
erDiagram
 ARTIFACT ||--o{ ATTESTATION : describes
 ATTESTATION ||--o{ DEPENDENCY : binds
 ATTESTATION ||--o{ VERIFICATION : checked
 ATTESTATION ||--|| AUDIT_RECEIPT : committed_by
 ACTIVITY ||--o{ DEPENDENCY : uses
 AGENT ||--o{ ACTIVITY : performs
```

</details>

**Информационная модель.** PK Artifact=(tenant_id,artifact_id,artifact_sha256); PK Attestation=(tenant_id,artifact_id,artifact_sha256,build_revision); immutable manifest_sha256. Dependency PK=(attestation key,entity_id,entity_revision,digest), FK на точную версию; Activity и Agent имеют tenant-scoped ключи и проверенные связи. Verification append-only с key_id, checked_at, policy_revision, decision; audit receipt от CMP-17 связан с точным манифестом. История не удаляется обычным повтором attest; retention и легальное удаление регулируются CMP-14/17.

**Расчёты и ограничения.** SHA-256 потоковых байтов: O(B) времени, O(chunk_size) памяти; граф DFS O(V+E), сортировка зависимости O(V log V); размер хранилища оценивается N*(M+S+R)+E*L, где N — число манифестов, M/S/R — средние байты манифеста/подписи/квитанций, E — количество ссылок, L — средний размер ссылки. Для производительности измерить p95 и максимальные графы на целевом оборудовании. Не объявлять криптографическое соответствие требованиям КИИ/ГИС без отдельного профиля и экспертизы.

**Веб-интерфейс Provenance Explorer (проект).** Карточка версии артефакта, SHA-256 с копированием, граф разрешённых зависимостей, история верификации, раздельные индикаторы «целостность», «подпись», «полнота», «допуск к выпуску». При запрещённом доступе не раскрывать количество или имена скрытых зависимостей; состояние UNKNOWN/REVIEW_REQUIRED не окрашивать как успех. Адаптивная таблица, клавиатурная навигация, текстовые статусы, отсутствие сырых ключей и секретов. Действия через CMP-01/02; прямой доступ браузера к хранилищу запрещён.

**Научная и нормативная база решений:** Luc Moreau, Paolo Missier (ред.), [W3C PROV-DM, 2013, §5.2.1](https://www.w3.org/TR/prov-dm/#term-Derivation) — модель происхождения; Anders Rundgren, Bret Jordan, Samuel Erdtman, [RFC 8785, 2020, §3](https://www.rfc-editor.org/rfc/rfc8785.html#section-3) — канонизация; [RFC 8493 §2.1.3](https://www.rfc-editor.org/rfc/rfc8493.html#section-2.1.3) — контроль содержимого манифестом. DFS: Thomas H. Cormen, Charles E. Leiserson, Ronald L. Rivest, Clifford Stein, Introduction to Algorithms, 4th ed., chapter Elementary Graph Algorithms (библиографическая ссылка, не заявлено чтение издания). ГОСТ 19.701-90 и ГОСТ Р 59795-2021 — ориентиры оформления и содержания, формальная графическая экспертиза открыта. ALINA-specific: политика, границы транзакции, tenant binding, лимиты, UI.

**Статус:** 8 блоков, 42 схемы, 40 проектных тестовых сценариев. Runtime NOT_RUN, NOT_QUALIFIED; подпись, реальные ключи, интеграция CMP-17 и CI требуют реализации. Mermaid grammar и визуальное отображение проверяются отдельно.

## CMP-19 — Profile Factory (FULL)
**Трасса:** SYS-G13, SYS-G18, SYS-G16, SYS-G22 → FULL-T19; ADR-FTH-006, ADR-FTH-008; источники: [PROV](https://www.w3.org/TR/prov-dm/#term-Derivation), [NIST](https://doi.org/10.6028/NIST.AI.600-1). Контракт: `CMP19Request` / `CMP19Result`.

### DFD
```mermaid
flowchart TD
  A["Profile Owner"] -->|"ProfileRequest"| C["CMP-19 Profile Factory"]
  C -->|"assemble traceable methods, limits and independent review"| X["MethodReviewer"]
  X -->|"bounded result"| C
  C -->|"issue CANDIDATE or REVIEW_REQUIRED, never claim competence from model text"| D[("MethodStore")]
  D -->|"profile_id + version"| C
  C -->|"MethodPackage or DomainError"| A
```
### UML class (проектный интерфейс)
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ProfileFactoryService {
  +curate_profile(CMP19Request request) CMP19Result
 }
 class MethodReviewer {
  +applyAuthorized()
 }
 class MethodStore {
  +readScoped()
  +persistReceipt()
 }
 ProfileFactoryService --> MethodReviewer : invokes
 ProfileFactoryService --> MethodStore : scoped persistence
 ProfileFactoryService ..> CMP19Request
 ProfileFactoryService ..> CMP19Result
```

</details>
### UML sequence
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Profile Owner
 participant C as CMP-19
 participant P as Policy and Audit
 participant X as MethodReviewer
 participant D as MethodStore
 A->>C: curate_profile request
 C->>P: verify authority and epoch
 alt denied or stale
  C-->>A: typed error, redacted trace
 else permitted
  C->>X: verify owner, source rights and competency criteria
  X-->>C: assemble traceable methods, limits and independent review
  C->>P: recheck dependencies and receipt
  alt gate fails
   C-->>A: BLOCKED or REVIEW_REQUIRED
  else gate passes
   C->>D: issue CANDIDATE or REVIEW_REQUIRED, never claim competence from model text
   D-->>C: durable result or receipt
   C-->>A: MethodPackage
  end
 end
```

</details>
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + profile_id + version`; основная идентичность: `profile_id + version`. Логические PK/FK/кардинальности: Profile:(tenant,profile_id,version); Method:(tenant,method_id,version) FK source; ProfileMethod M:N; Review FK digest.
- Алгоритм: verify owner, source rights and competency criteria → assemble traceable methods, limits and independent review → issue CANDIDATE or REVIEW_REQUIRED; never claim competence from model text.
- Расчёт: coverage = evidenced required competencies / required competencies; gap stays open. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: missing source or reviewer conflict → REVIEW_REQUIRED.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `MethodPackage`, привязанный к `profile_id + version`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту FULL-T19; runtime NOT_RUN.

### CMP-19 — детализация 19.01–19.08 (09.12.2026)

**FULL_PROPOSED / DESIGN / REVIEW_REQUIRED.** Трасса SYS-G13/G18/G16/G22 → FULL-T19; ADR-FTH-006/008. FULL не активируется в MVP. Действующий `CMP19Request=ProfileRequest` содержит ctx, profile_id, version, role, required_competency_ids, methods, author_id. `MethodPackage` содержит profile_id, version, methods, missing_competency_ids, candidate_sha256, status. Дополнительные уровни, рубрики, маршрут и review evidence — внутренние версионированные записи, не расширение текущего JSON Schema. Роль и уровень определяются утверждённым каталогом по profile_id/version; обновление каталога требует новой версии. Профиль не выдаёт полномочия агента и не означает квалификацию человека.

<details>
<summary><strong>Структурная схема фабрики профилей</strong></summary>

```mermaid
flowchart TD
 A["Profile owner"] --> B["19.01 Mandate"]
 B --> C["19.02 Competencies"]
 C --> D["19.03 Sources"]
 D --> E["19.04 Methods"]
 E --> F["19.05 Coverage"]
 F --> G["19.06 Evaluation"]
 G --> H["19.07 Review"]
 H --> I["19.08 Commit"]
 I --> J["MethodPackage"]
```

</details>

#### CMP-19.01 — Мандат и идентификация / ALINA-CMP19-ALG01

| ICOM | Описание |
|---|---|
| Input | `ProfileRequest` от Profile owner |
| Control | policy_revision, epoch, allowed_roles; FULL-T19; политика CMP-02 |
| Output | `AuthorizedProfile` в CMP-19.02; иначе типизированная ошибка |
| Mechanism | Доверенный адаптер реестра или детерминированная функция |
| Переменные | `ctx`, `author_id`, `profile_id`, `version`, `role` |
| Константы / конфигурация | policy_revision, epoch, allowed_roles; версия фиксируется в CMP-15 |

**Алгоритм:** Resolve trusted author → Match owner and mandate → Check current policy → Pin profile identity.

**Обоснование:** Проверка полномочий по субъекту, ресурсу и действию вместо доверия author_id из JSON; автор не заменяет независимого эксперта. При невыполнении проверок — DENIED; не раскрывать защищённые ссылки и данные чужого tenant.

<details>
<summary><strong>DFD, UML и алгоритм 19.01</strong></summary>

```mermaid
flowchart TD
 A["Profile owner"] -->|"ProfileRequest"| B["CMP-19.01"]
 P["Pinned policy"] --> B
 B -->|"AuthorizedProfile"| C["CMP-19.02"]
 B -->|"Typed error"| A
```

```mermaid
classDiagram
 class ProfileStep01 {
  +execute(input) StepResult
 }
 class ProfileRequest {
  +scopedIdentity
 }
 class AuthorizedProfile {
  +versionedReference
 }
 ProfileStep01 ..> ProfileRequest : accepts
 ProfileStep01 ..> AuthorizedProfile : returns
```

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as CMP-19.01
 participant P as Trusted registry
 A->>B: ProfileRequest
 B->>P: Resolve trusted author
 P-->>B: Pinned result
 B->>B: Match owner and mandate
 alt Check current policy
  B-->>A: AuthorizedProfile
 else failed
  B-->>A: DENIED
 end
```

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checking
 Checking --> Accepted: predicates pass
 Checking --> Blocked: predicates fail
 Accepted --> [*]
 Blocked --> [*]
```

```mermaid
flowchart TD
 A([Start]) --> B["Resolve trusted author"]
 B --> C["Match owner and mandate"]
 C --> D{"Check current policy?"}
 D -->|Yes| E["Pin profile identity"]
 D -->|No| F["DENIED"]
 E --> G([End])
 F --> G
```

</details>

**Псевдокод (проектный, не исполняемый):**

```text
step_01(input, trusted_context):
  ctx=trusted_context()
  require(ctx.principal == request.author_id or delegated_author(ctx, request))
  require(can_curate(ctx, request.profile_id))
  return pin(request)
```

| Oracle | Fixture | Ожидаемый результат |
|---|---|---|
| T19-01-1 | valid owner | Корректный выход и привязка версий; NOT_RUN |
| T19-01-2 | foreign tenant | Не допустить некорректного выпуска, причина и состояние фиксируются; NOT_RUN |
| T19-01-3 | forged author | Не допустить некорректного выпуска, причина и состояние фиксируются; NOT_RUN |
| T19-01-4 | expired mandate | Не допустить некорректного выпуска, причина и состояние фиксируются; NOT_RUN |
| T19-01-5 | role forbidden | Не допустить некорректного выпуска, причина и состояние фиксируются; NOT_RUN |

#### CMP-19.02 — Матрица компетенций и уровней / ALINA-CMP19-ALG02

| ICOM | Описание |
|---|---|
| Input | `AuthorizedProfile` от CMP-19.01 |
| Control | catalog_revision, level_policy; FULL-T19; политика CMP-02 |
| Output | `CompetencyMatrix` в CMP-19.03; иначе типизированная ошибка |
| Mechanism | Доверенный адаптер реестра или детерминированная функция |
| Переменные | `role`, `required_competency_ids`, `level`, `rubric_revision` |
| Константы / конфигурация | catalog_revision, level_policy; версия фиксируется в CMP-15 |

**Алгоритм:** Resolve role catalog → Normalize unique competencies → Validate level and required set → Freeze matrix.

**Обоснование:** Уровни определяются наблюдаемыми действиями и границами самостоятельности, а не самооценкой LLM; фиксированная матрица предотвращает занижение требований. При невыполнении проверок — INVALID; не раскрывать защищённые ссылки и данные чужого tenant.

<details>
<summary><strong>DFD, UML и алгоритм 19.02</strong></summary>

```mermaid
flowchart TD
 A["CMP-19.01"] -->|"AuthorizedProfile"| B["CMP-19.02"]
 P["Pinned policy"] --> B
 B -->|"CompetencyMatrix"| C["CMP-19.03"]
 B -->|"Typed error"| A
```

```mermaid
classDiagram
 class ProfileStep02 {
  +execute(input) StepResult
 }
 class AuthorizedProfile {
  +scopedIdentity
 }
 class CompetencyMatrix {
  +versionedReference
 }
 ProfileStep02 ..> AuthorizedProfile : accepts
 ProfileStep02 ..> CompetencyMatrix : returns
```

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as CMP-19.02
 participant P as Trusted registry
 A->>B: AuthorizedProfile
 B->>P: Resolve role catalog
 P-->>B: Pinned result
 B->>B: Normalize unique competencies
 alt Validate level and required set
  B-->>A: CompetencyMatrix
 else failed
  B-->>A: INVALID
 end
```

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checking
 Checking --> Accepted: predicates pass
 Checking --> Blocked: predicates fail
 Accepted --> [*]
 Blocked --> [*]
```

```mermaid
flowchart TD
 A([Start]) --> B["Resolve role catalog"]
 B --> C["Normalize unique competencies"]
 C --> D{"Validate level and required set?"}
 D -->|Yes| E["Freeze matrix"]
 D -->|No| F["INVALID"]
 E --> G([End])
 F --> G
```

</details>

**Псевдокод (проектный, не исполняемый):**

```text
step_02(input, trusted_context):
  catalog=load_pinned_catalog(role, version)
  require(unique(required_ids))
  require(required_ids == catalog.required_ids)
  return freeze(catalog.rubric)
```

| Oracle | Fixture | Ожидаемый результат |
|---|---|---|
| T19-02-1 | valid matrix | Корректный выход и привязка версий; NOT_RUN |
| T19-02-2 | duplicate competency | Не допустить некорректного выпуска, причина и состояние фиксируются; NOT_RUN |
| T19-02-3 | unknown role | Не допустить некорректного выпуска, причина и состояние фиксируются; NOT_RUN |
| T19-02-4 | missing required competency | Не допустить некорректного выпуска, причина и состояние фиксируются; NOT_RUN |
| T19-02-5 | changed rubric | Не допустить некорректного выпуска, причина и состояние фиксируются; NOT_RUN |

#### CMP-19.03 — Проверка источников методик / ALINA-CMP19-ALG03

| ICOM | Описание |
|---|---|
| Input | `CompetencyMatrix` от CMP-19.02 |
| Control | source_policy, pinned_registry_revision; FULL-T19; политика CMP-02 |
| Output | `VerifiedMethods` в CMP-19.04; иначе типизированная ошибка |
| Mechanism | Доверенный адаптер реестра или детерминированная функция |
| Переменные | `method_id`, `version`, `source`, `locator`, `license_ref`, `method_sha256` |
| Константы / конфигурация | source_policy, pinned_registry_revision; версия фиксируется в CMP-15 |

**Алгоритм:** Resolve source version → Verify locator and digest → Check rights and completeness → Freeze verified methods.

**Обоснование:** Точная версия и локатор предпочтительнее ссылки на целую книгу; происхождение по PROV-DM, права и разрешения не выводятся из текста. При невыполнении проверок — REVIEW_REQUIRED; не раскрывать защищённые ссылки и данные чужого tenant.

<details>
<summary><strong>DFD, UML и алгоритм 19.03</strong></summary>

```mermaid
flowchart TD
 A["CMP-19.02"] -->|"CompetencyMatrix"| B["CMP-19.03"]
 P["Pinned policy"] --> B
 B -->|"VerifiedMethods"| C["CMP-19.04"]
 B -->|"Typed error"| A
```

```mermaid
classDiagram
 class ProfileStep03 {
  +execute(input) StepResult
 }
 class CompetencyMatrix {
  +scopedIdentity
 }
 class VerifiedMethods {
  +versionedReference
 }
 ProfileStep03 ..> CompetencyMatrix : accepts
 ProfileStep03 ..> VerifiedMethods : returns
```

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as CMP-19.03
 participant P as Trusted registry
 A->>B: CompetencyMatrix
 B->>P: Resolve source version
 P-->>B: Pinned result
 B->>B: Verify locator and digest
 alt Check rights and completeness
  B-->>A: VerifiedMethods
 else failed
  B-->>A: REVIEW_REQUIRED
 end
```

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checking
 Checking --> Accepted: predicates pass
 Checking --> Blocked: predicates fail
 Accepted --> [*]
 Blocked --> [*]
```

```mermaid
flowchart TD
 A([Start]) --> B["Resolve source version"]
 B --> C["Verify locator and digest"]
 C --> D{"Check rights and completeness?"}
 D -->|Yes| E["Freeze verified methods"]
 D -->|No| F["REVIEW_REQUIRED"]
 E --> G([End])
 F --> G
```

</details>

**Псевдокод (проектный, не исполняемый):**

```text
step_03(input, trusted_context):
  for m in methods:
    require(unique(m.id,m.version))
    s=resolve_exact(m.source)
    require(locator_valid(s,m.locator) and usage_allowed(s,m.license_ref))
    require(hash_canonical_method(m)==m.method_sha256)
  return freeze_verified_methods(methods)
```

| Oracle | Fixture | Ожидаемый результат |
|---|---|---|
| T19-03-1 | approved exact source | Корректный выход и привязка версий; NOT_RUN |
| T19-03-2 | missing source | Не допустить некорректного выпуска, причина и состояние фиксируются; NOT_RUN |
| T19-03-3 | invalid locator | Не допустить некорректного выпуска, причина и состояние фиксируются; NOT_RUN |
| T19-03-4 | duplicate method | Не допустить некорректного выпуска, причина и состояние фиксируются; NOT_RUN |
| T19-03-5 | license denied | Не допустить некорректного выпуска, причина и состояние фиксируются; NOT_RUN |

#### CMP-19.04 — Сборка методического пакета / ALINA-CMP19-ALG04

| ICOM | Описание |
|---|---|
| Input | `VerifiedMethods` от CMP-19.03 |
| Control | schema_revision, canonical_order; FULL-T19; политика CMP-02 |
| Output | `CandidateBody` в CMP-19.05; иначе типизированная ошибка |
| Mechanism | Доверенный адаптер реестра или детерминированная функция |
| Переменные | `profile_id`, `version`, `methods`, `limitations`, `missing_competency_ids` |
| Константы / конфигурация | schema_revision, canonical_order; версия фиксируется в CMP-15 |

**Алгоритм:** Bind methods to competencies → Sort stable identifiers → Check limitations and uniqueness → Freeze candidate body.

**Обоснование:** Связь M:N между профилями и методиками хранится явно; отдельные записи сохраняют прослеживаемость без копирования книг и исходных документов. При невыполнении проверок — INVALID; не раскрывать защищённые ссылки и данные чужого tenant.

<details>
<summary><strong>DFD, UML и алгоритм 19.04</strong></summary>

```mermaid
flowchart TD
 A["CMP-19.03"] -->|"VerifiedMethods"| B["CMP-19.04"]
 P["Pinned policy"] --> B
 B -->|"CandidateBody"| C["CMP-19.05"]
 B -->|"Typed error"| A
```

```mermaid
classDiagram
 class ProfileStep04 {
  +execute(input) StepResult
 }
 class VerifiedMethods {
  +scopedIdentity
 }
 class CandidateBody {
  +versionedReference
 }
 ProfileStep04 ..> VerifiedMethods : accepts
 ProfileStep04 ..> CandidateBody : returns
```

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as CMP-19.04
 participant P as Trusted registry
 A->>B: VerifiedMethods
 B->>P: Bind methods to competencies
 P-->>B: Pinned result
 B->>B: Sort stable identifiers
 alt Check limitations and uniqueness
  B-->>A: CandidateBody
 else failed
  B-->>A: INVALID
 end
```

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checking
 Checking --> Accepted: predicates pass
 Checking --> Blocked: predicates fail
 Accepted --> [*]
 Blocked --> [*]
```

```mermaid
flowchart TD
 A([Start]) --> B["Bind methods to competencies"]
 B --> C["Sort stable identifiers"]
 C --> D{"Check limitations and uniqueness?"}
 D -->|Yes| E["Freeze candidate body"]
 D -->|No| F["INVALID"]
 E --> G([End])
 F --> G
```

</details>

**Псевдокод (проектный, не исполняемый):**

```text
step_04(input, trusted_context):
  require(all(m.competency_id in matrix.ids for m in methods))
  require(all(m.limitations for m in methods))
  ordered=sort(methods,key=(id,version))
  return freeze(profile, matrix, ordered)
```

| Oracle | Fixture | Ожидаемый результат |
|---|---|---|
| T19-04-1 | valid methods | Корректный выход и привязка версий; NOT_RUN |
| T19-04-2 | unknown competency | Не допустить некорректного выпуска, причина и состояние фиксируются; NOT_RUN |
| T19-04-3 | empty limitations | Не допустить некорректного выпуска, причина и состояние фиксируются; NOT_RUN |
| T19-04-4 | conflicting version | Не допустить некорректного выпуска, причина и состояние фиксируются; NOT_RUN |
| T19-04-5 | empty methods | Не допустить некорректного выпуска, причина и состояние фиксируются; NOT_RUN |

#### CMP-19.05 — Расчёт покрытия и пробелов / ALINA-CMP19-ALG05

| ICOM | Описание |
|---|---|
| Input | `CandidateBody` от CMP-19.04 |
| Control | nonempty_required, distinct_ids; FULL-T19; политика CMP-02 |
| Output | `CoverageResult` в CMP-19.06; иначе типизированная ошибка |
| Mechanism | Доверенный адаптер реестра или детерминированная функция |
| Переменные | `required_set`, `evidenced_set`, `missing_set`, `coverage` |
| Константы / конфигурация | nonempty_required, distinct_ids; версия фиксируется в CMP-15 |

**Алгоритм:** Collect verified competency IDs → Compute set difference → Check missing competencies → Record coverage and gaps.

**Обоснование:** Операции над множествами O(R+M) в среднем; количество методов не равно количеству компетенций. Покрытие является документарным, не доказанной способностью агента. При невыполнении проверок — REVIEW_REQUIRED; не раскрывать защищённые ссылки и данные чужого tenant.

<details>
<summary><strong>DFD, UML и алгоритм 19.05</strong></summary>

```mermaid
flowchart TD
 A["CMP-19.04"] -->|"CandidateBody"| B["CMP-19.05"]
 P["Pinned policy"] --> B
 B -->|"CoverageResult"| C["CMP-19.06"]
 B -->|"Typed error"| A
```

```mermaid
classDiagram
 class ProfileStep05 {
  +execute(input) StepResult
 }
 class CandidateBody {
  +scopedIdentity
 }
 class CoverageResult {
  +versionedReference
 }
 ProfileStep05 ..> CandidateBody : accepts
 ProfileStep05 ..> CoverageResult : returns
```

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as CMP-19.05
 participant P as Trusted registry
 A->>B: CandidateBody
 B->>P: Collect verified competency IDs
 P-->>B: Pinned result
 B->>B: Compute set difference
 alt Check missing competencies
  B-->>A: CoverageResult
 else failed
  B-->>A: REVIEW_REQUIRED
 end
```

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checking
 Checking --> Accepted: predicates pass
 Checking --> Blocked: predicates fail
 Accepted --> [*]
 Blocked --> [*]
```

```mermaid
flowchart TD
 A([Start]) --> B["Collect verified competency IDs"]
 B --> C["Compute set difference"]
 C --> D{"Check missing competencies?"}
 D -->|Yes| E["Record coverage and gaps"]
 D -->|No| F["REVIEW_REQUIRED"]
 E --> G([End])
 F --> G
```

</details>

**Псевдокод (проектный, не исполняемый):**

```text
step_05(input, trusted_context):
  R=set(matrix.required)
  E=set(m.competency_id for m in verified_methods)
  require(len(R)>0)
  missing=sorted(R-E)
  coverage=len(R&E)/len(R)
  return missing,coverage
```

| Oracle | Fixture | Ожидаемый результат |
|---|---|---|
| T19-05-1 | two of two covered | Корректный выход и привязка версий; NOT_RUN |
| T19-05-2 | one missing | Пробел сохранён, coverage=0.5 при R=2, E=1; NOT_RUN |
| T19-05-3 | duplicates do not inflate | Покрытие не растёт от повторов; NOT_RUN |
| T19-05-4 | empty required set | Не допустить некорректного выпуска, причина и состояние фиксируются; NOT_RUN |
| T19-05-5 | unverified method excluded | Непроверенный метод не учитывается; NOT_RUN |

#### CMP-19.06 — Учебный маршрут и критерии оценки / ALINA-CMP19-ALG06

| ICOM | Описание |
|---|---|
| Input | `CoverageResult` от CMP-19.05 |
| Control | rubric_revision, split_policy; FULL-T19; политика CMP-02 |
| Output | `EvaluationBlueprint` в CMP-19.07; иначе типизированная ошибка |
| Mechanism | Доверенный адаптер реестра или детерминированная функция |
| Переменные | `competency_id`, `task_id`, `difficulty`, `expected_evidence`, `critical_defect` |
| Константы / конфигурация | rubric_revision, split_policy; версия фиксируется в CMP-15 |

**Алгоритм:** Map competency to tasks → Bind rubric and evidence → Check hidden evaluation isolation → Freeze evaluation blueprint.

**Обоснование:** Разделение учебных и контрольных задач предотвращает оценку на известных ответах; критерии должны быть проверяемыми, уровень не предоставляет новых прав. При невыполнении проверок — REVIEW_REQUIRED; не раскрывать защищённые ссылки и данные чужого tenant.

<details>
<summary><strong>DFD, UML и алгоритм 19.06</strong></summary>

```mermaid
flowchart TD
 A["CMP-19.05"] -->|"CoverageResult"| B["CMP-19.06"]
 P["Pinned policy"] --> B
 B -->|"EvaluationBlueprint"| C["CMP-19.07"]
 B -->|"Typed error"| A
```

```mermaid
classDiagram
 class ProfileStep06 {
  +execute(input) StepResult
 }
 class CoverageResult {
  +scopedIdentity
 }
 class EvaluationBlueprint {
  +versionedReference
 }
 ProfileStep06 ..> CoverageResult : accepts
 ProfileStep06 ..> EvaluationBlueprint : returns
```

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as CMP-19.06
 participant P as Trusted registry
 A->>B: CoverageResult
 B->>P: Map competency to tasks
 P-->>B: Pinned result
 B->>B: Bind rubric and evidence
 alt Check hidden evaluation isolation
  B-->>A: EvaluationBlueprint
 else failed
  B-->>A: REVIEW_REQUIRED
 end
```

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checking
 Checking --> Accepted: predicates pass
 Checking --> Blocked: predicates fail
 Accepted --> [*]
 Blocked --> [*]
```

```mermaid
flowchart TD
 A([Start]) --> B["Map competency to tasks"]
 B --> C["Bind rubric and evidence"]
 C --> D{"Check hidden evaluation isolation?"}
 D -->|Yes| E["Freeze evaluation blueprint"]
 D -->|No| F["REVIEW_REQUIRED"]
 E --> G([End])
 F --> G
```

</details>

**Псевдокод (проектный, не исполняемый):**

```text
step_06(input, trusted_context):
  for c in matrix.required:
    bind_training_tasks(c)
    bind_independent_eval(c)
    require(rubric_is_observable(c))
  require(no_train_eval_overlap())
  return freeze(blueprint)
```

| Oracle | Fixture | Ожидаемый результат |
|---|---|---|
| T19-06-1 | valid evaluation blueprint | Корректный выход и привязка версий; NOT_RUN |
| T19-06-2 | missing rubric | Не допустить некорректного выпуска, причина и состояние фиксируются; NOT_RUN |
| T19-06-3 | train test overlap | Не допустить некорректного выпуска, причина и состояние фиксируются; NOT_RUN |
| T19-06-4 | critical criterion missing | Не допустить некорректного выпуска, причина и состояние фиксируются; NOT_RUN |
| T19-06-5 | self reported evidence | Не допустить некорректного выпуска, причина и состояние фиксируются; NOT_RUN |

#### CMP-19.07 — Независимая экспертиза и digest / ALINA-CMP19-ALG07

| ICOM | Описание |
|---|---|
| Input | `EvaluationBlueprint` от CMP-19.06 |
| Control | JCS RFC8785, SHA256, review_policy; FULL-T19; политика CMP-02 |
| Output | `ReviewedCandidate` в CMP-19.08; иначе типизированная ошибка |
| Mechanism | Доверенный адаптер реестра или детерминированная функция |
| Переменные | `candidate_sha256`, `reviewer_id`, `independence_group`, `decision`, `review_receipt` |
| Константы / конфигурация | JCS RFC8785, SHA256, review_policy; версия фиксируется в CMP-15 |

**Алгоритм:** Canonicalize candidate inputs → Compute candidate digest → Check independent mandate → Record review or gap.

**Обоснование:** Digest фиксирует состав и рубрику, решение рецензента хранится отдельно и связано с digest; запрет саморецензии, фиктивных экспертов и подмены доказательств. При невыполнении проверок — REVIEW_REQUIRED; не раскрывать защищённые ссылки и данные чужого tenant.

<details>
<summary><strong>DFD, UML и алгоритм 19.07</strong></summary>

```mermaid
flowchart TD
 A["CMP-19.06"] -->|"EvaluationBlueprint"| B["CMP-19.07"]
 P["Pinned policy"] --> B
 B -->|"ReviewedCandidate"| C["CMP-19.08"]
 B -->|"Typed error"| A
```

```mermaid
classDiagram
 class ProfileStep07 {
  +execute(input) StepResult
 }
 class EvaluationBlueprint {
  +scopedIdentity
 }
 class ReviewedCandidate {
  +versionedReference
 }
 ProfileStep07 ..> EvaluationBlueprint : accepts
 ProfileStep07 ..> ReviewedCandidate : returns
```

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as CMP-19.07
 participant P as Trusted registry
 A->>B: EvaluationBlueprint
 B->>P: Canonicalize candidate inputs
 P-->>B: Pinned result
 B->>B: Compute candidate digest
 alt Check independent mandate
  B-->>A: ReviewedCandidate
 else failed
  B-->>A: REVIEW_REQUIRED
 end
```

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checking
 Checking --> Accepted: predicates pass
 Checking --> Blocked: predicates fail
 Accepted --> [*]
 Blocked --> [*]
```

```mermaid
flowchart TD
 A([Start]) --> B["Canonicalize candidate inputs"]
 B --> C["Compute candidate digest"]
 C --> D{"Check independent mandate?"}
 D -->|Yes| E["Record review or gap"]
 D -->|No| F["REVIEW_REQUIRED"]
 E --> G([End])
 F --> G
```

</details>

**Псевдокод (проектный, не исполняемый):**

```text
step_07(input, trusted_context):
  digest=sha256(jcs(candidate_identity_and_body))
  review=lookup_review(digest)
  if not independent_current(review, author): return review_required(digest)
  return candidate(digest,review)
```

| Oracle | Fixture | Ожидаемый результат |
|---|---|---|
| T19-07-1 | independent review | Корректный выход и привязка версий; NOT_RUN |
| T19-07-2 | same author reviewer | Не допустить некорректного выпуска, причина и состояние фиксируются; NOT_RUN |
| T19-07-3 | shared independence group | Не допустить некорректного выпуска, причина и состояние фиксируются; NOT_RUN |
| T19-07-4 | expired mandate | Не допустить некорректного выпуска, причина и состояние фиксируются; NOT_RUN |
| T19-07-5 | changed digest | Не допустить некорректного выпуска, причина и состояние фиксируются; NOT_RUN |

#### CMP-19.08 — Фиксация и выдача профиля / ALINA-CMP19-ALG08

| ICOM | Описание |
|---|---|
| Input | `ReviewedCandidate` от CMP-19.07 |
| Control | unique_key, current_epoch, allowed_status; FULL-T19; политика CMP-02 |
| Output | `MethodPackage` в CMP-01 / Profile owner; иначе типизированная ошибка |
| Mechanism | Доверенный адаптер реестра или детерминированная функция |
| Переменные | `profile_id`, `version`, `candidate_sha256`, `status`, `audit_receipt` |
| Константы / конфигурация | unique_key, current_epoch, allowed_status; версия фиксируется в CMP-15 |

**Алгоритм:** Insert immutable candidate → Obtain durable audit receipt → Recheck policy and sources → Publish exact schema result.

**Обоснование:** Уникальный ключ + pending/committed, идемпотентность и повторная проверка; публичный статус только CANDIDATE или REVIEW_REQUIRED, никогда QUALIFIED. При невыполнении проверок — BLOCKED; не раскрывать защищённые ссылки и данные чужого tenant.

<details>
<summary><strong>DFD, UML и алгоритм 19.08</strong></summary>

```mermaid
flowchart TD
 A["CMP-19.07"] -->|"ReviewedCandidate"| B["CMP-19.08"]
 P["Pinned policy"] --> B
 B -->|"MethodPackage"| C["CMP-01 / Profile owner"]
 B -->|"Typed error"| A
```

```mermaid
classDiagram
 class ProfileStep08 {
  +execute(input) StepResult
 }
 class ReviewedCandidate {
  +scopedIdentity
 }
 class MethodPackage {
  +versionedReference
 }
 ProfileStep08 ..> ReviewedCandidate : accepts
 ProfileStep08 ..> MethodPackage : returns
```

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as CMP-19.08
 participant P as Trusted registry
 A->>B: ReviewedCandidate
 B->>P: Insert immutable candidate
 P-->>B: Pinned result
 B->>B: Obtain durable audit receipt
 alt Recheck policy and sources
  B-->>A: MethodPackage
 else failed
  B-->>A: BLOCKED
 end
```

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checking
 Checking --> Accepted: predicates pass
 Checking --> Blocked: predicates fail
 Accepted --> [*]
 Blocked --> [*]
```

```mermaid
flowchart TD
 A([Start]) --> B["Insert immutable candidate"]
 B --> C["Obtain durable audit receipt"]
 C --> D{"Recheck policy and sources?"}
 D -->|Yes| E["Publish exact schema result"]
 D -->|No| F["BLOCKED"]
 E --> G([End])
 F --> G
```

</details>

**Псевдокод (проектный, не исполняемый):**

```text
step_08(input, trusted_context):
  row=insert_or_match_exact(tenant,profile_id,version,digest)
  receipt=audit_once(row.identity,digest)
  require(receipt.durable and current_policy_and_sources())
  commit(row,receipt)
  return exact_method_package(row)
```

| Oracle | Fixture | Ожидаемый результат |
|---|---|---|
| T19-08-1 | valid candidate | Корректный выход и привязка версий; NOT_RUN |
| T19-08-2 | same digest replay | Та же запись без дублирования; NOT_RUN |
| T19-08-3 | changed digest same version | Не допустить некорректного выпуска, причина и состояние фиксируются; NOT_RUN |
| T19-08-4 | audit unavailable | Не допустить некорректного выпуска, причина и состояние фиксируются; NOT_RUN |
| T19-08-5 | source revoked | Не допустить некорректного выпуска, причина и состояние фиксируются; NOT_RUN |

<details>
<summary><strong>ERD — профили, компетенции, методики и свидетельства</strong></summary>

```mermaid
erDiagram
 PROFILE ||--o{ PROFILE_COMPETENCY : requires
 COMPETENCY ||--o{ PROFILE_COMPETENCY : defines
 COMPETENCY ||--o{ METHOD : supported_by
 SOURCE_VERSION ||--o{ METHOD : referenced_by
 PROFILE ||--o{ PROFILE_METHOD : binds
 METHOD ||--o{ PROFILE_METHOD : selected
 PROFILE ||--o{ EVALUATION_TASK : assessed_by
 PROFILE ||--o{ REVIEW_RECEIPT : reviewed
```

</details>

**Информационная модель.** PK Profile=(tenant_id, profile_id, version), Competency=(tenant_id, competency_id, rubric_revision), Method=(tenant_id, method_id, version); ProfileMethod и ProfileCompetency имеют составные FK и уникальные пары. EvaluationTask хранит task revision, split, oracle digest, criticality; ReviewReceipt содержит author/reviewer, independence group, mandate expiry, candidate digest, decision, policy revision, audit reference. Исторический candidate неизменяем; новая версия при изменении содержания. Candidate digest вычислять из JCS объекта identity (tenant/profile/version/role/author), отсортированного required-set, точных записей методов, missing-set, rubric/blueprint revisions. Не включать сам digest, статус, подпись, timestamps и review receipts; последние привязаны к digest отдельно.

**Уровни профессиональных профилей ALINA/FATHER (внутренняя модель, не сертификат SFIA).**

| Измерение | Junior | Middle | Senior |
|---|---|---|---|
| Задачи | Типовые по инструкции | Самостоятельная декомпозиция в заданных границах | Системный анализ альтернатив и рисков |
| Источники | Найти и правильно сослаться | Сопоставить версии и противоречия | Обосновать ограничения и конфликт источников |
| Инженерия | Выполнить операцию и тест | Реализовать компонент и интеграционные тесты | Обосновать архитектуру, SLO, угрозы и квалификацию |
| Контроль | Обязательная проверка наставником | Эскалация отклонений и существенных решений | Независимая экспертиза критичных решений |
| Доказательство | Повторяемая типовая задача | Незнакомая практическая задача | Комплексный сценарий с альтернативами и негативными тестами |

Пример RAG Engineer: Junior — chunking и поиск по фиксированному корпусу с проверяемыми ссылками; Middle — сравнение retrieval конфигураций на отложенной выборке с метриками и трассировкой; Senior — обосновать гибридный retrieval, ограничения ACL, latency/quality trade-off и независимый контроль. Программа обучения отдельно от контрольных задач; инструменты и права назначает CMP-02, а не уровень. Для каждого навыка рубрика определяет evidence, pass predicate, critical defects, допустимые средства и условия повторной проверки. Ни один критический дефект не компенсируется средним баллом. Никаких универсальных порогов точности без утверждённых требований.

**Формулы.** R — непустое множество обязательных компетенций, E — множество компетенций с проверенной методикой. Coverage=|R∩E|/|R|; Gap=R\E. Пример R={c1,c2}, E={c1} → 0.5 и gap={c2}. Coverage=1 означает полноту методического пакета, не профессиональную квалификацию. Для эксплуатационного допуска требуется независимая оценка на скрытых задачах, действующий мандат, security gate, стабильные версии и отсутствие критических дефектов. Результат CMP-19 остаётся CANDIDATE/REVIEW_REQUIRED. Квалификация — отдельная процедура CMP-13/20.

**Веб-интерфейс Profile Studio.** Каталог ролей, фильтр Junior/Middle/Senior, карточки компетенций и источников с версиями, матрица покрытия, учебные и контрольные задания, независимые заключения. Редактор показывает diff версий, gaps и ограничения; кандидат не имеет зелёного статуса квалификации. Доступ через CMP-01/02; закрытые источники и ответы скрытых задач не выводятся. Адаптивный интерфейс, клавиатурное управление, текстовые статусы и подтверждение публикации новой версии.

**Источники:** [SFIA Foundation, How SFIA works](https://sfia-online.org/en/about-sfia/how-sfia-works) — измерения ответственности, самостоятельности, знаний и сложности; три уровня ALINA являются собственным проектным упрощением, не официальным соответствием семи уровням SFIA. Luc Moreau, Paolo Missier (ред.), [W3C PROV-DM](https://www.w3.org/TR/prov-dm/) — прослеживаемость; [NIST AI 600-1](https://doi.org/10.6028/NIST.AI.600-1) — оценивание и надзор; [RFC 8785](https://www.rfc-editor.org/rfc/rfc8785.html) — JCS. ГОСТ Р 59795-2021 и ГОСТ 19.701-90 — ориентиры оформления, отдельная формальная экспертиза не завершена.

**Статус:** 8 блоков, 42 схемы, 40 проектных тестовых сценариев. FULL_PROPOSED, NOT_RUN, NOT_QUALIFIED; профиль не активирует FULL в MVP. Mermaid grammar и визуальная проверка GitHub различаются.

## CMP-20 — Expert Lab (FULL)
**Трасса:** SYS-G09, SYS-G10, SYS-G11, SYS-G12, SYS-G16, SYS-G22 → FULL-T20; ADR-FTH-006, ADR-FTH-008; источники: [PROV](https://www.w3.org/TR/prov-dm/#term-Derivation), [NIST](https://doi.org/10.6028/NIST.AI.600-1). Контракт: `CMP20Request` / `CMP20Result`.

### DFD
```mermaid
flowchart TD
  A["Research Owner"] -->|"ExpertLabRequest"| C["CMP-20 Expert Lab"]
  C -->|"collect separate opinions before aggregation, preserve dissent"| X["IndependentExperts"]
  X -->|"bounded result"| C
  C -->|"record opinion hashes, conflicts and separate review"| D[("OpinionStore")]
  D -->|"experiment_id"| C
  C -->|"ExpertLabResult or DomainError"| A
```
### UML class (проектный интерфейс)
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class ExpertLabService {
  +evaluate_hypotheses(CMP20Request request) CMP20Result
 }
 class IndependentExperts {
  +applyAuthorized()
 }
 class OpinionStore {
  +readScoped()
  +persistReceipt()
 }
 ExpertLabService --> IndependentExperts : invokes
 ExpertLabService --> OpinionStore : scoped persistence
 ExpertLabService ..> CMP20Request
 ExpertLabService ..> CMP20Result
```

</details>
### UML sequence
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Research Owner
 participant C as CMP-20
 participant P as Policy and Audit
 participant X as IndependentExperts
 participant D as OpinionStore
 A->>C: evaluate_hypotheses request
 C->>P: verify authority and epoch
 alt denied or stale
  C-->>A: typed error, redacted trace
 else permitted
  C->>X: freeze hypotheses, context and authorized evidence, verify mandates
  X-->>C: collect separate opinions before aggregation, preserve dissent
  C->>P: recheck dependencies and receipt
  alt gate fails
   C-->>A: BLOCKED or REVIEW_REQUIRED
  else gate passes
   C->>D: record opinion hashes, conflicts and separate review
   D-->>C: durable result or receipt
   C-->>A: ExpertLabResult
  end
 end
```

</details>
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + experiment_id`; основная идентичность: `experiment_id`. Логические PK/FK/кардинальности: Experiment:(tenant,experiment_id); Opinion:(tenant,experiment_id,expert_id,hypothesis_id); Mandate FK reviewer; Evidence FK source.
- Алгоритм: freeze hypotheses, context and authorized evidence; verify mandates → collect separate opinions before aggregation; preserve dissent → record opinion hashes, conflicts and separate review.
- Расчёт: agreement = agreeing independent opinions / valid opinions; no consensus substituted for truth. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: missing mandate or common author masquerading as independent → BLOCKED.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `ExpertLabResult`, привязанный к `experiment_id`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту FULL-T20; runtime NOT_RUN.

### CMP-20 — детализация 20.01–20.08 (09.12.2026)

**FULL_PROPOSED / DESIGN / REVIEW_REQUIRED.** SYS-G09/G10/G11/G12/G16/G22 → FULL-T20; ADR-FTH-006/008. FULL не активируется в MVP. `ExpertLabRequest`: ctx, experiment_id, hypothesis_ids, context_sha256, evidence, mandates, author_id. `ExpertLabResult`: experiment_id, context_sha256, opinions, candidate_sha256, status. Внутренние записи аргументации, рецензирования и конфликтов не расширяют действующую JSON Schema. Результат только CANDIDATE или REVIEW_REQUIRED. Никакой автоматической истинности, квалификации или допуска к исполнению решения.

<details>
<summary><strong>Структурная схема экспертной лаборатории</strong></summary>

```mermaid
flowchart TD
 A["Research owner"] --> B["20.01 Admit"]
 B --> C["20.02 Freeze"]
 C --> D["20.03 Mandates"]
 D --> E["20.04 Opinions"]
 E --> F["20.05 Evidence"]
 F --> G["20.06 Conflicts"]
 G --> H["20.07 Review"]
 H --> I["20.08 Commit"]
 I --> J["ExpertLabResult"]
```

</details>

#### CMP-20.01 — Приём эксперимента / ALINA-CMP20-ALG01

| ICOM | Описание |
|---|---|
| Input | `ExpertLabRequest` от Research owner |
| Control | policy_revision, epoch, max_hypotheses; FULL-T20; CMP-02 |
| Output | `AuthorizedExperiment` в CMP-20.02; иначе типизированная ошибка |
| Mechanism | Доверенный адаптер или ограниченная детерминированная функция |
| Переменные | `ctx`, `experiment_id`, `author_id`, `hypothesis_ids` |
| Константы / конфигурация | policy_revision, epoch, max_hypotheses; версия фиксируется CMP-15 |

**Алгоритм:** Resolve trusted author → Validate experiment scope → Check unique hypotheses → Pin experiment identity.

**Обоснование:** Доверенный субъект и отдельный мандат предотвращают подмену автора; идентификатор эксперимента уникален в tenant. Отказ — DENIED; защищённые данные не раскрываются.

<details>
<summary><strong>DFD, UML и алгоритм 20.01</strong></summary>

```mermaid
flowchart TD
 A["Research owner"] -->|"ExpertLabRequest"| B["CMP-20.01"]
 P["Pinned policy"] --> B
 B -->|"AuthorizedExperiment"| C["CMP-20.02"]
 B -->|"Typed error"| A
```

```mermaid
classDiagram
 class ExpertStep01 {
  +execute(input) StepResult
 }
 class ExpertLabRequest {
  +scopedIdentity
 }
 class AuthorizedExperiment {
  +versionedReference
 }
 ExpertStep01 ..> ExpertLabRequest : accepts
 ExpertStep01 ..> AuthorizedExperiment : returns
```

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as CMP-20.01
 participant P as Trusted adapter
 A->>B: ExpertLabRequest
 B->>P: Resolve trusted author
 P-->>B: Bounded result
 B->>B: Validate experiment scope
 alt Check unique hypotheses
  B-->>A: AuthorizedExperiment
 else failed
  B-->>A: DENIED
 end
```

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checking
 Checking --> Accepted: predicates pass
 Checking --> Blocked: predicates fail
 Accepted --> [*]
 Blocked --> [*]
```

```mermaid
flowchart TD
 A([Start]) --> B["Resolve trusted author"]
 B --> C["Validate experiment scope"]
 C --> D{"Check unique hypotheses?"}
 D -->|Yes| E["Pin experiment identity"]
 D -->|No| F["DENIED"]
 E --> G([End])
 F --> G
```

</details>

**Псевдокод (проектный, не исполняемый):**

```text
step_01(input, trusted_context):
  require trusted_ctx and author mandate
  require unique nonempty hypothesis_ids within limits
  return pinned experiment
```

| Oracle | Fixture | Ожидаемый результат |
|---|---|---|
| T20-01-1 | valid owner | Корректный выход с точными идентификаторами; NOT_RUN |
| T20-01-2 | foreign tenant | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T20-01-3 | forged author | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T20-01-4 | duplicate hypothesis | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T20-01-5 | expired mandate | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |

#### CMP-20.02 — Заморозка контекста и доказательств / ALINA-CMP20-ALG02

| ICOM | Описание |
|---|---|
| Input | `AuthorizedExperiment` от CMP-20.01 |
| Control | JCS, SHA256, scope policy; FULL-T20; CMP-02 |
| Output | `FrozenContext` в CMP-20.03; иначе типизированная ошибка |
| Mechanism | Доверенный адаптер или ограниченная детерминированная функция |
| Переменные | `context_sha256`, `evidence`, `source_revision`, `locator` |
| Константы / конфигурация | JCS, SHA256, scope policy; версия фиксируется CMP-15 |

**Алгоритм:** Load exact hypothesis revisions → Resolve evidence and hash context → Check digest and rights → Freeze snapshot.

**Обоснование:** PROV-DM и точная версия вместо изменяемых ссылок; одинаковый контекст исключает несопоставимость мнений. Отказ — BLOCKED; защищённые данные не раскрываются.

<details>
<summary><strong>DFD, UML и алгоритм 20.02</strong></summary>

```mermaid
flowchart TD
 A["CMP-20.01"] -->|"AuthorizedExperiment"| B["CMP-20.02"]
 P["Pinned policy"] --> B
 B -->|"FrozenContext"| C["CMP-20.03"]
 B -->|"Typed error"| A
```

```mermaid
classDiagram
 class ExpertStep02 {
  +execute(input) StepResult
 }
 class AuthorizedExperiment {
  +scopedIdentity
 }
 class FrozenContext {
  +versionedReference
 }
 ExpertStep02 ..> AuthorizedExperiment : accepts
 ExpertStep02 ..> FrozenContext : returns
```

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as CMP-20.02
 participant P as Trusted adapter
 A->>B: AuthorizedExperiment
 B->>P: Load exact hypothesis revisions
 P-->>B: Bounded result
 B->>B: Resolve evidence and hash context
 alt Check digest and rights
  B-->>A: FrozenContext
 else failed
  B-->>A: BLOCKED
 end
```

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checking
 Checking --> Accepted: predicates pass
 Checking --> Blocked: predicates fail
 Accepted --> [*]
 Blocked --> [*]
```

```mermaid
flowchart TD
 A([Start]) --> B["Load exact hypothesis revisions"]
 B --> C["Resolve evidence and hash context"]
 C --> D{"Check digest and rights?"}
 D -->|Yes| E["Freeze snapshot"]
 D -->|No| F["BLOCKED"]
 E --> G([End])
 F --> G
```

</details>

**Псевдокод (проектный, не исполняемый):**

```text
step_02(input, trusted_context):
  snapshot = resolve exact hypotheses and evidence
  require every source locator and grant valid
  require SHA256(JCS(snapshot)) equals context_sha256
  return immutable snapshot
```

| Oracle | Fixture | Ожидаемый результат |
|---|---|---|
| T20-02-1 | matching snapshot | Корректный выход с точными идентификаторами; NOT_RUN |
| T20-02-2 | changed digest | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T20-02-3 | missing source | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T20-02-4 | forbidden evidence | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T20-02-5 | stale policy | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |

#### CMP-20.03 — Проверка независимости экспертов / ALINA-CMP20-ALG03

| ICOM | Описание |
|---|---|
| Input | `FrozenContext` от CMP-20.02 |
| Control | min_experts=2, mandate policy; FULL-T20; CMP-02 |
| Output | `ExpertAssignments` в CMP-20.04; иначе типизированная ошибка |
| Mechanism | Доверенный адаптер или ограниченная детерминированная функция |
| Переменные | `expert_id`, `mandate_id`, `independence_group`, `expires_at`, `conflict_declared` |
| Константы / конфигурация | min_experts=2, mandate policy; версия фиксируется CMP-15 |

**Алгоритм:** Resolve mandates from registry → Compare author and groups → Check scope and expiry → Freeze assignments.

**Обоснование:** Разные промпты одной модели не доказывают независимость; общие модели, данные и владельцы фиксируются как риск корреляции. Независимый мандат не создаётся LLM. Отказ — BLOCKED; защищённые данные не раскрываются.

<details>
<summary><strong>DFD, UML и алгоритм 20.03</strong></summary>

```mermaid
flowchart TD
 A["CMP-20.02"] -->|"FrozenContext"| B["CMP-20.03"]
 P["Pinned policy"] --> B
 B -->|"ExpertAssignments"| C["CMP-20.04"]
 B -->|"Typed error"| A
```

```mermaid
classDiagram
 class ExpertStep03 {
  +execute(input) StepResult
 }
 class FrozenContext {
  +scopedIdentity
 }
 class ExpertAssignments {
  +versionedReference
 }
 ExpertStep03 ..> FrozenContext : accepts
 ExpertStep03 ..> ExpertAssignments : returns
```

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as CMP-20.03
 participant P as Trusted adapter
 A->>B: FrozenContext
 B->>P: Resolve mandates from registry
 P-->>B: Bounded result
 B->>B: Compare author and groups
 alt Check scope and expiry
  B-->>A: ExpertAssignments
 else failed
  B-->>A: BLOCKED
 end
```

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checking
 Checking --> Accepted: predicates pass
 Checking --> Blocked: predicates fail
 Accepted --> [*]
 Blocked --> [*]
```

```mermaid
flowchart TD
 A([Start]) --> B["Resolve mandates from registry"]
 B --> C["Compare author and groups"]
 C --> D{"Check scope and expiry?"}
 D -->|Yes| E["Freeze assignments"]
 D -->|No| F["BLOCKED"]
 E --> G([End])
 F --> G
```

</details>

**Псевдокод (проектный, не исполняемый):**

```text
step_03(input, trusted_context):
  for each mandate resolve trusted registry record
  require current purpose and no declared conflict
  require distinct expert IDs and groups, no author overlap
  return assignments
```

| Oracle | Fixture | Ожидаемый результат |
|---|---|---|
| T20-03-1 | two independent groups | Корректный выход с точными идентификаторами; NOT_RUN |
| T20-03-2 | same author | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T20-03-3 | same group | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T20-03-4 | expired mandate | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T20-03-5 | forged mandate | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |

#### CMP-20.04 — Изолированное получение мнений / ALINA-CMP20-ALG04

| ICOM | Описание |
|---|---|
| Input | `ExpertAssignments` от CMP-20.03 |
| Control | allowed stances, deadline, model_revision; FULL-T20; CMP-02 |
| Output | `SealedOpinions` в CMP-20.05; иначе типизированная ошибка |
| Mechanism | Доверенный адаптер или ограниченная детерминированная функция |
| Переменные | `expert_id`, `hypothesis_id`, `stance`, `evidence`, `limitations` |
| Константы / конфигурация | allowed stances, deadline, model_revision; версия фиксируется CMP-15 |

**Алгоритм:** Dispatch frozen context → Collect sealed opinions → Check complete assignment matrix → Seal before disclosure.

**Обоснование:** Раздельный первый раунд уменьшает эффект якоря; изоляция от мнений коллег до фиксации. Общие источники остаются ограничением. Отказ — REVIEW_REQUIRED; защищённые данные не раскрываются.

<details>
<summary><strong>DFD, UML и алгоритм 20.04</strong></summary>

```mermaid
flowchart TD
 A["CMP-20.03"] -->|"ExpertAssignments"| B["CMP-20.04"]
 P["Pinned policy"] --> B
 B -->|"SealedOpinions"| C["CMP-20.05"]
 B -->|"Typed error"| A
```

```mermaid
classDiagram
 class ExpertStep04 {
  +execute(input) StepResult
 }
 class ExpertAssignments {
  +scopedIdentity
 }
 class SealedOpinions {
  +versionedReference
 }
 ExpertStep04 ..> ExpertAssignments : accepts
 ExpertStep04 ..> SealedOpinions : returns
```

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as CMP-20.04
 participant P as Trusted adapter
 A->>B: ExpertAssignments
 B->>P: Dispatch frozen context
 P-->>B: Bounded result
 B->>B: Collect sealed opinions
 alt Check complete assignment matrix
  B-->>A: SealedOpinions
 else failed
  B-->>A: REVIEW_REQUIRED
 end
```

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checking
 Checking --> Accepted: predicates pass
 Checking --> Blocked: predicates fail
 Accepted --> [*]
 Blocked --> [*]
```

```mermaid
flowchart TD
 A([Start]) --> B["Dispatch frozen context"]
 B --> C["Collect sealed opinions"]
 C --> D{"Check complete assignment matrix?"}
 D -->|Yes| E["Seal before disclosure"]
 D -->|No| F["REVIEW_REQUIRED"]
 E --> G([End])
 F --> G
```

</details>

**Псевдокод (проектный, не исполняемый):**

```text
step_04(input, trusted_context):
  for each expert and hypothesis dispatch isolated task
  collect one sealed opinion per pair before revealing peers
  reject duplicates and unauthorized tool calls
  if missing pair mark incomplete
```

| Oracle | Fixture | Ожидаемый результат |
|---|---|---|
| T20-04-1 | complete matrix | Корректный выход с точными идентификаторами; NOT_RUN |
| T20-04-2 | peer opinion leak | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T20-04-3 | duplicate response | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T20-04-4 | timeout | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T20-04-5 | unauthorized tool | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |

#### CMP-20.05 — Проверка аргументации / ALINA-CMP20-ALG05

| ICOM | Описание |
|---|---|
| Input | `SealedOpinions` от CMP-20.04 |
| Control | SUPPORT REFUTE UNKNOWN, schema revision; FULL-T20; CMP-02 |
| Output | `ValidatedOpinions` в CMP-20.06; иначе типизированная ошибка |
| Mechanism | Доверенный адаптер или ограниченная детерминированная функция |
| Переменные | `stance`, `evidence`, `limitations`, `opinion_sha256` |
| Константы / конфигурация | SUPPORT REFUTE UNKNOWN, schema revision; версия фиксируется CMP-15 |

**Алгоритм:** Validate opinion schema → Resolve cited frozen evidence → Check support and limitations → Bind opinion digest.

**Обоснование:** Модель Тулмина: тезис, основания, правило вывода, ограничения и контраргумент. Ссылка сама по себе не доказывает тезис; содержательную оценку выполняет уполномоченный проверяющий. Отказ — REVIEW_REQUIRED; защищённые данные не раскрываются.

<details>
<summary><strong>DFD, UML и алгоритм 20.05</strong></summary>

```mermaid
flowchart TD
 A["CMP-20.04"] -->|"SealedOpinions"| B["CMP-20.05"]
 P["Pinned policy"] --> B
 B -->|"ValidatedOpinions"| C["CMP-20.06"]
 B -->|"Typed error"| A
```

```mermaid
classDiagram
 class ExpertStep05 {
  +execute(input) StepResult
 }
 class SealedOpinions {
  +scopedIdentity
 }
 class ValidatedOpinions {
  +versionedReference
 }
 ExpertStep05 ..> SealedOpinions : accepts
 ExpertStep05 ..> ValidatedOpinions : returns
```

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as CMP-20.05
 participant P as Trusted adapter
 A->>B: SealedOpinions
 B->>P: Validate opinion schema
 P-->>B: Bounded result
 B->>B: Resolve cited frozen evidence
 alt Check support and limitations
  B-->>A: ValidatedOpinions
 else failed
  B-->>A: REVIEW_REQUIRED
 end
```

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checking
 Checking --> Accepted: predicates pass
 Checking --> Blocked: predicates fail
 Accepted --> [*]
 Blocked --> [*]
```

```mermaid
flowchart TD
 A([Start]) --> B["Validate opinion schema"]
 B --> C["Resolve cited frozen evidence"]
 C --> D{"Check support and limitations?"}
 D -->|Yes| E["Bind opinion digest"]
 D -->|No| F["REVIEW_REQUIRED"]
 E --> G([End])
 F --> G
```

</details>

**Псевдокод (проектный, не исполняемый):**

```text
step_05(input, trusted_context):
  for each opinion validate shape and evidence subset
  if unsupported SUPPORT or REFUTE record defect and require corrected UNKNOWN
  freeze exact reviewed opinion and hash excluding own digest
  never silently rewrite original
```

| Oracle | Fixture | Ожидаемый результат |
|---|---|---|
| T20-05-1 | supported claim | Корректный выход с точными идентификаторами; NOT_RUN |
| T20-05-2 | fabricated source | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T20-05-3 | empty evidence support | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T20-05-4 | invalid stance | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T20-05-5 | changed opinion digest | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |

#### CMP-20.06 — Разбор противоречий / ALINA-CMP20-ALG06

| ICOM | Описание |
|---|---|
| Input | `ValidatedOpinions` от CMP-20.05 |
| Control | aggregation policy, no truth by vote; FULL-T20; CMP-02 |
| Output | `ConflictReport` в CMP-20.07; иначе типизированная ошибка |
| Mechanism | Доверенный адаптер или ограниченная детерминированная функция |
| Переменные | `hypothesis_id`, `support_count`, `refute_count`, `unknown_count`, `missing_count` |
| Константы / конфигурация | aggregation policy, no truth by vote; версия фиксируется CMP-15 |

**Алгоритм:** Group verified opinions → Count stances and missing pairs → Identify opposing evidence → Preserve dissent.

**Обоснование:** Дескриптивное согласие не вероятность истинности. Не удалять меньшинство, UNKNOWN и ограничения; не смешивать гипотезы. Отказ — REVIEW_REQUIRED; защищённые данные не раскрываются.

<details>
<summary><strong>DFD, UML и алгоритм 20.06</strong></summary>

```mermaid
flowchart TD
 A["CMP-20.05"] -->|"ValidatedOpinions"| B["CMP-20.06"]
 P["Pinned policy"] --> B
 B -->|"ConflictReport"| C["CMP-20.07"]
 B -->|"Typed error"| A
```

```mermaid
classDiagram
 class ExpertStep06 {
  +execute(input) StepResult
 }
 class ValidatedOpinions {
  +scopedIdentity
 }
 class ConflictReport {
  +versionedReference
 }
 ExpertStep06 ..> ValidatedOpinions : accepts
 ExpertStep06 ..> ConflictReport : returns
```

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as CMP-20.06
 participant P as Trusted adapter
 A->>B: ValidatedOpinions
 B->>P: Group verified opinions
 P-->>B: Bounded result
 B->>B: Count stances and missing pairs
 alt Identify opposing evidence
  B-->>A: ConflictReport
 else failed
  B-->>A: REVIEW_REQUIRED
 end
```

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checking
 Checking --> Accepted: predicates pass
 Checking --> Blocked: predicates fail
 Accepted --> [*]
 Blocked --> [*]
```

```mermaid
flowchart TD
 A([Start]) --> B["Group verified opinions"]
 B --> C["Count stances and missing pairs"]
 C --> D{"Identify opposing evidence?"}
 D -->|Yes| E["Preserve dissent"]
 D -->|No| F["REVIEW_REQUIRED"]
 E --> G([End])
 F --> G
```

</details>

**Псевдокод (проектный, не исполняемый):**

```text
step_06(input, trusted_context):
  for each hypothesis count S R U and missing
  if S>0 and R>0 record conflict
  agreement = max(S,R)/(S+R) if S+R>0 else undefined
  return all opinions and conflict report
```

| Oracle | Fixture | Ожидаемый результат |
|---|---|---|
| T20-06-1 | one support one refute | S=1, R=1, agreement=0.5, обе позиции сохранены; NOT_RUN |
| T20-06-2 | all unknown | S=R=0, agreement undefined; UNKNOWN сохранён; NOT_RUN |
| T20-06-3 | missing assignment | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T20-06-4 | duplicate expert | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T20-06-5 | majority with unresolved conflict | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |

#### CMP-20.07 — Независимая экспертиза заключения / ALINA-CMP20-ALG07

| ICOM | Описание |
|---|---|
| Input | `ConflictReport` от CMP-20.06 |
| Control | JCS, SHA256, reviewer policy; FULL-T20; CMP-02 |
| Output | `ReviewedCandidate` в CMP-20.08; иначе типизированная ошибка |
| Mechanism | Доверенный адаптер или ограниченная детерминированная функция |
| Переменные | `candidate_sha256`, `reviewer_id`, `decision`, `review_receipt` |
| Константы / конфигурация | JCS, SHA256, reviewer policy; версия фиксируется CMP-15 |

**Алгоритм:** Canonicalize exact opinions → Compute candidate digest → Verify separate reviewer mandate → Bind review receipt.

**Обоснование:** Фиксированный digest и независимый проверяющий предотвращают подмену заключения и самосогласование; review не изменяет подписываемое содержание. Отказ — REVIEW_REQUIRED; защищённые данные не раскрываются.

<details>
<summary><strong>DFD, UML и алгоритм 20.07</strong></summary>

```mermaid
flowchart TD
 A["CMP-20.06"] -->|"ConflictReport"| B["CMP-20.07"]
 P["Pinned policy"] --> B
 B -->|"ReviewedCandidate"| C["CMP-20.08"]
 B -->|"Typed error"| A
```

```mermaid
classDiagram
 class ExpertStep07 {
  +execute(input) StepResult
 }
 class ConflictReport {
  +scopedIdentity
 }
 class ReviewedCandidate {
  +versionedReference
 }
 ExpertStep07 ..> ConflictReport : accepts
 ExpertStep07 ..> ReviewedCandidate : returns
```

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as CMP-20.07
 participant P as Trusted adapter
 A->>B: ConflictReport
 B->>P: Canonicalize exact opinions
 P-->>B: Bounded result
 B->>B: Compute candidate digest
 alt Verify separate reviewer mandate
  B-->>A: ReviewedCandidate
 else failed
  B-->>A: REVIEW_REQUIRED
 end
```

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checking
 Checking --> Accepted: predicates pass
 Checking --> Blocked: predicates fail
 Accepted --> [*]
 Blocked --> [*]
```

```mermaid
flowchart TD
 A([Start]) --> B["Canonicalize exact opinions"]
 B --> C["Compute candidate digest"]
 C --> D{"Verify separate reviewer mandate?"}
 D -->|Yes| E["Bind review receipt"]
 D -->|No| F["REVIEW_REQUIRED"]
 E --> G([End])
 F --> G
```

</details>

**Псевдокод (проектный, не исполняемый):**

```text
step_07(input, trusted_context):
  digest=hash canonical experiment context assignments opinions and conflict report
  review=lookup independent review for digest
  require reviewer separate from author and opinion producers
  record review separately from digest
```

| Oracle | Fixture | Ожидаемый результат |
|---|---|---|
| T20-07-1 | independent review | Корректный выход с точными идентификаторами; NOT_RUN |
| T20-07-2 | reviewer is author | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T20-07-3 | reviewer produced opinion | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T20-07-4 | wrong digest | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T20-07-5 | expired review | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |

#### CMP-20.08 — Транзакционная выдача / ALINA-CMP20-ALG08

| ICOM | Описание |
|---|---|
| Input | `ReviewedCandidate` от CMP-20.07 |
| Control | unique experiment key, current epoch; FULL-T20; CMP-02 |
| Output | `ExpertLabResult` в CMP-01 / Research owner; иначе типизированная ошибка |
| Mechanism | Доверенный адаптер или ограниченная детерминированная функция |
| Переменные | `experiment_id`, `context_sha256`, `opinions`, `candidate_sha256`, `status`, `audit_receipt` |
| Константы / конфигурация | unique experiment key, current epoch; версия фиксируется CMP-15 |

**Алгоритм:** Insert or match pending result → Obtain durable audit receipt → Recheck source and policy → Commit exact result.

**Обоснование:** Идемпотентность и pending/committed вместо предположения о распределённой атомарности. Отдавать только CANDIDATE/REVIEW_REQUIRED, никогда истину или квалификацию. Отказ — BLOCKED; защищённые данные не раскрываются.

<details>
<summary><strong>DFD, UML и алгоритм 20.08</strong></summary>

```mermaid
flowchart TD
 A["CMP-20.07"] -->|"ReviewedCandidate"| B["CMP-20.08"]
 P["Pinned policy"] --> B
 B -->|"ExpertLabResult"| C["CMP-01 / Research owner"]
 B -->|"Typed error"| A
```

```mermaid
classDiagram
 class ExpertStep08 {
  +execute(input) StepResult
 }
 class ReviewedCandidate {
  +scopedIdentity
 }
 class ExpertLabResult {
  +versionedReference
 }
 ExpertStep08 ..> ReviewedCandidate : accepts
 ExpertStep08 ..> ExpertLabResult : returns
```

```mermaid
sequenceDiagram
 participant A as Caller
 participant B as CMP-20.08
 participant P as Trusted adapter
 A->>B: ReviewedCandidate
 B->>P: Insert or match pending result
 P-->>B: Bounded result
 B->>B: Obtain durable audit receipt
 alt Recheck source and policy
  B-->>A: ExpertLabResult
 else failed
  B-->>A: BLOCKED
 end
```

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checking
 Checking --> Accepted: predicates pass
 Checking --> Blocked: predicates fail
 Accepted --> [*]
 Blocked --> [*]
```

```mermaid
flowchart TD
 A([Start]) --> B["Insert or match pending result"]
 B --> C["Obtain durable audit receipt"]
 C --> D{"Recheck source and policy?"}
 D -->|Yes| E["Commit exact result"]
 D -->|No| F["BLOCKED"]
 E --> G([End])
 F --> G
```

</details>

**Псевдокод (проектный, не исполняемый):**

```text
step_08(input, trusted_context):
  row=insert_or_match_exact experiment key and digest
  receipt=audit_once row identity and digest
  require durable receipt and current policy
  commit CAS and return exact schema
```

| Oracle | Fixture | Ожидаемый результат |
|---|---|---|
| T20-08-1 | valid result | Корректный выход с точными идентификаторами; NOT_RUN |
| T20-08-2 | same digest retry | Та же запись без дубля; NOT_RUN |
| T20-08-3 | changed digest same ID | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T20-08-4 | audit failure | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T20-08-5 | revoked source | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |

<details>
<summary><strong>ERD — эксперимент, мандаты, мнения и доказательства</strong></summary>

```mermaid
erDiagram
 EXPERIMENT ||--o{ HYPOTHESIS_REF : freezes
 EXPERIMENT ||--o{ EXPERT_ASSIGNMENT : assigns
 EXPERT_ASSIGNMENT ||--o{ OPINION : produces
 HYPOTHESIS_REF ||--o{ OPINION : concerns
 OPINION ||--o{ EVIDENCE_REF : cites
 EXPERIMENT ||--o{ REVIEW_RECEIPT : assessed
 EXPERIMENT ||--o{ CONFLICT_RECORD : contains
```

</details>

**Модель данных.** PK Experiment=(tenant,experiment_id), HypothesisRef=(experiment key,hypothesis_id,revision), Assignment=(experiment key,expert_id), Opinion=(experiment key,expert_id,hypothesis_id), EvidenceRef=(opinion key,source version,locator). FK только внутри tenant. Mandate берётся из доверенного IAM, не из заявления модели. Opinion сохраняет исходный ответ и проверенную версию отдельно. Opinion digest = SHA256(JCS(expert_id,hypothesis_id,stance,evidence,limitations)); канонически сортировать ссылки по точной идентичности. Candidate digest фиксирует tenant, experiment, author, context, мандаты, версии гипотез, упорядоченные мнения и conflict report; исключает собственный digest, статус и review receipts. Review привязан к candidate digest и текущей policy. При отсутствии минимум двух валидных мнений либо неполной матрице не выдавать успешный пакет, не создавать фиктивное мнение; при достаточном наборе и открытых содержательных вопросах возможен REVIEW_REQUIRED при выполнении security gates.

**Расчёты и ограничения.** H гипотез, E экспертов, максимум H×E назначений; расходы токенов оцениваются суммой фактических входов/выходов каждого вызова, не заявленным числом экспертов. S/R/U — количество валидных позиций SUPPORT/REFUTE/UNKNOWN по одной гипотезе, M — отсутствующие; coverage=(S+R+U)/(S+R+U+M), directional agreement=max(S,R)/(S+R) при S+R>0; иначе undefined. Это описательные показатели, не вероятность истинности и не независимая статистическая выборка. Порог допуска задаётся утверждённой рубрикой, не числом голосов. Обязательная фиксация общей модели, датасета и иных источников зависимости.

**Веб-интерфейс Expert Lab.** Экран эксперимента с версиями контекста, матрица эксперты × гипотезы, карточки SUPPORT/REFUTE/UNKNOWN, вкладки доказательств, ограничений и особых мнений. До закрытия первого раунда эксперт видит только своё назначение. После — сравнение позиций уполномоченным рецензентом; отдельные метки полноты, конфликтов и статуса review. Фильтры и адаптивная таблица, текстовые статусы, клавиатурное управление. Никакой кнопки автоматического признания истины большинством.

**Научная база:** Stephen Edelston Toulmin, The Uses of Argument (1958, revised 2003) — структура аргумента; [исследование модели аргументации](https://link.springer.com/article/10.1007/s10503-020-09512-4). Norman Dalkey, Olaf Helmer, [An Experimental Application of the DELPHI Method to the Use of Experts, 1963](https://doi.org/10.1287/mnsc.9.3.458) — контролируемое получение экспертных мнений; ALINA использует изолированный первый раунд, а не утверждает полноценную реализацию Delphi. Luc Moreau, Paolo Missier (ред.), [PROV-DM](https://www.w3.org/TR/prov-dm/) — происхождение доказательств. [NIST AI 600-1](https://doi.org/10.6028/NIST.AI.600-1) — оценка и надзор. ГОСТ 19.701-90 и ГОСТ Р 59795-2021 — ориентиры оформления, экспертная проверка не завершена.

**Статус:** 8 блоков, 42 схемы, 40 проектных тестовых сценариев. FULL_PROPOSED, NOT_RUN, NOT_QUALIFIED; runtime isolation, reviewer identity, CI и визуальный рендер не подтверждены.

## CMP-21 — Backtesting (FULL)
**Трасса:** SYS-G14, SYS-G20 → FULL-T21; ADR-FTH-006, ADR-FTH-011; источники: [TIME](https://otexts.com/fpp3/toolbox.html), [NIST](https://doi.org/10.6028/NIST.AI.600-1). Контракт: `CMP21Request` / `CMP21Result`.

### DFD
```mermaid
flowchart TD
  A["Research Owner"] -->|"BacktestRequest"| C["CMP-21 Backtesting"]
  C -->|"rolling-origin train only earlier known records, score later observed truth"| X["TemporalEvaluator"]
  X -->|"bounded result"| C
  C -->|"record predictions, split, baseline metrics and uncertainty"| D[("ExperimentStore")]
  D -->|"run_id"| C
  C -->|"BacktestResult or DomainError"| A
```
### UML class (проектный интерфейс)
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class BacktestingService {
  +backtest(CMP21Request request) CMP21Result
 }
 class TemporalEvaluator {
  +applyAuthorized()
 }
 class ExperimentStore {
  +readScoped()
  +persistReceipt()
 }
 BacktestingService --> TemporalEvaluator : invokes
 BacktestingService --> ExperimentStore : scoped persistence
 BacktestingService ..> CMP21Request
 BacktestingService ..> CMP21Result
```

</details>
### UML sequence
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Research Owner
 participant C as CMP-21
 participant P as Policy and Audit
 participant X as TemporalEvaluator
 participant D as ExperimentStore
 A->>C: backtest request
 C->>P: verify authority and epoch
 alt denied or stale
  C-->>A: typed error, redacted trace
 else permitted
  C->>X: freeze dataset, cutoff, horizon, algorithm and baseline
  X-->>C: rolling-origin train only earlier known records, score later observed truth
  C->>P: recheck dependencies and receipt
  alt gate fails
   C-->>A: BLOCKED or REVIEW_REQUIRED
  else gate passes
   C->>D: record predictions, split, baseline metrics and uncertainty
   D-->>C: durable result or receipt
   C-->>A: BacktestResult
  end
 end
```

</details>
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + run_id`; основная идентичность: `run_id`. Логические PK/FK/кардинальности: DatasetVersion:(tenant,dataset_id,digest); Split FK dataset; Forecast FK run+origin; Observation FK dataset + timestamp; Metric FK run.
- Алгоритм: freeze dataset, cutoff, horizon, algorithm and baseline → rolling-origin train only earlier known records; score later observed truth → record predictions, split, baseline metrics and uncertainty.
- Расчёт: MAE=sum(|y−ŷ|)/n; compare to naive baseline same origins; n=0 undefined. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: future availability or TEST tuning → INVALID; missing truth → UNKNOWN.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `BacktestResult`, привязанный к `run_id`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту FULL-T21; runtime NOT_RUN.

### CMP-21 — детализация 21.01–21.08 (09.12.2026)

**FULL_PROPOSED / DESIGN / REVIEW_REQUIRED.** SYS-G14/G20 → FULL-T21; ADR-FTH-006/011. FULL не активируется в MVP. `BacktestRequest` включает ctx, run_id, dataset_sha256, algorithm_sha256, baseline_sha256, split_sha256, origin, horizon_end, train, test. Только evaluator получает полный запрос, predictor получает train и допустимый календарный горизонт. `BacktestResult` имеет поля run_id, четыре digest, origin, horizon_end, pairs, mae, baseline_mae, status. Внутренние метрики и evidence не расширяют текущую JSON Schema. Один запрос соответствует одному origin; rolling-origin orchestrator создаёт отдельные run_id и агрегирует сопоставимые результаты. Модель не должна знать test через pretraining, инструменты или кэш; если это невозможно подтвердить, результат экспериментальный.

<details>
<summary><strong>Структурная схема Backtesting</strong></summary>

```mermaid
flowchart TD
 A["Research owner"] --> B["21.01 Admit"]
 B --> C["21.02 Freeze"]
 C --> D["21.03 Split"]
 D --> E["21.04 Isolation"]
 E --> F["21.05 Forecast"]
 F --> G["21.06 Match"]
 G --> H["21.07 Score"]
 H --> I["21.08 Commit"]
 I --> J["BacktestResult"]
```

</details>

#### CMP-21.01 — Регистрация эксперимента / ALINA-CMP21-ALG01

| ICOM | Описание |
|---|---|
| Input | `BacktestRequest` от Research owner |
| Control | policy_revision, epoch, max_records; FULL-T21; CMP-02 |
| Output | `AuthorizedRun` в CMP-21.02; иначе типизированная ошибка |
| Mechanism | Доверенный evaluator, sandbox или детерминированная функция |
| Переменные | `ctx`, `run_id`, `origin`, `horizon_end` |
| Константы / конфигурация | policy_revision, epoch, max_records; версия фиксируется CMP-15 |

**Алгоритм:** Resolve authority → Check run identity → Validate time bounds → Pin run.

**Обоснование:** Не доверять ctx из JSON; время UTC, интервалы задаются явно. Отказ — DENIED; защищённые данные не раскрываются.

<details>
<summary><strong>DFD, UML и алгоритм 21.01</strong></summary>

```mermaid
flowchart TD
 A["Research owner"] -->|"BacktestRequest"| B["CMP-21.01"]
 P["Pinned policy"] --> B
 B -->|"AuthorizedRun"| C["CMP-21.02"]
 B -->|"Typed error"| A
```

```mermaid
classDiagram
 class BacktestStep01 {
  +execute(input) StepResult
 }
 class BacktestRequest {
  +scopedIdentity
 }
 class AuthorizedRun {
  +versionedReference
 }
 BacktestStep01 ..> BacktestRequest : accepts
 BacktestStep01 ..> AuthorizedRun : returns
```

```mermaid
sequenceDiagram
 participant A as Evaluator
 participant B as CMP-21.01
 participant P as Trusted adapter
 A->>B: BacktestRequest
 B->>P: Resolve authority
 P-->>B: Bounded result
 B->>B: Check run identity
 alt Validate time bounds
  B-->>A: AuthorizedRun
 else failed
  B-->>A: DENIED
 end
```

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checking
 Checking --> Accepted: predicates pass
 Checking --> Blocked: predicates fail
 Accepted --> [*]
 Blocked --> [*]
```

```mermaid
flowchart TD
 A([Start]) --> B["Resolve authority"]
 B --> C["Check run identity"]
 C --> D{"Validate time bounds?"}
 D -->|Yes| E["Pin run"]
 D -->|No| F["DENIED"]
 E --> G([End])
 F --> G
```

</details>

**Псевдокод (проектный, не исполняемый):**

```text
step_01(input, trusted_context):
  require trusted mandate and own tenant
  require origin < horizon_end and bounded arrays
  return pinned run
```

| Oracle | Fixture | Ожидаемый результат |
|---|---|---|
| T21-01-1 | valid request | Корректный выход с точными идентификаторами; NOT_RUN |
| T21-01-2 | foreign tenant | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T21-01-3 | expired mandate | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T21-01-4 | inverted horizon | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T21-01-5 | oversize input | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |

#### CMP-21.02 — Фиксация версий данных и алгоритмов / ALINA-CMP21-ALG02

| ICOM | Описание |
|---|---|
| Input | `AuthorizedRun` от CMP-21.01 |
| Control | JCS, SHA256, registry revision; FULL-T21; CMP-02 |
| Output | `FrozenRun` в CMP-21.03; иначе типизированная ошибка |
| Mechanism | Доверенный evaluator, sandbox или детерминированная функция |
| Переменные | `dataset_sha256`, `split_sha256`, `algorithm_sha256`, `baseline_sha256` |
| Константы / конфигурация | JCS, SHA256, registry revision; версия фиксируется CMP-15 |

**Алгоритм:** Resolve exact dataset → Verify split and model digests → Check immutable versions → Freeze manifest.

**Обоснование:** Воспроизводимость требует точных версий, включая preprocessing и индекс RAG; отсутствие pinned версии блокирует запуск. Отказ — INVALID; защищённые данные не раскрываются.

<details>
<summary><strong>DFD, UML и алгоритм 21.02</strong></summary>

```mermaid
flowchart TD
 A["CMP-21.01"] -->|"AuthorizedRun"| B["CMP-21.02"]
 P["Pinned policy"] --> B
 B -->|"FrozenRun"| C["CMP-21.03"]
 B -->|"Typed error"| A
```

```mermaid
classDiagram
 class BacktestStep02 {
  +execute(input) StepResult
 }
 class AuthorizedRun {
  +scopedIdentity
 }
 class FrozenRun {
  +versionedReference
 }
 BacktestStep02 ..> AuthorizedRun : accepts
 BacktestStep02 ..> FrozenRun : returns
```

```mermaid
sequenceDiagram
 participant A as Evaluator
 participant B as CMP-21.02
 participant P as Trusted adapter
 A->>B: AuthorizedRun
 B->>P: Resolve exact dataset
 P-->>B: Bounded result
 B->>B: Verify split and model digests
 alt Check immutable versions
  B-->>A: FrozenRun
 else failed
  B-->>A: INVALID
 end
```

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checking
 Checking --> Accepted: predicates pass
 Checking --> Blocked: predicates fail
 Accepted --> [*]
 Blocked --> [*]
```

```mermaid
flowchart TD
 A([Start]) --> B["Resolve exact dataset"]
 B --> C["Verify split and model digests"]
 C --> D{"Check immutable versions?"}
 D -->|Yes| E["Freeze manifest"]
 D -->|No| F["INVALID"]
 E --> G([End])
 F --> G
```

</details>

**Псевдокод (проектный, не исполняемый):**

```text
step_02(input, trusted_context):
  resolve all digests from trusted stores
  verify request train/test equal pinned split
  freeze code model prompt config and seed revisions
```

| Oracle | Fixture | Ожидаемый результат |
|---|---|---|
| T21-02-1 | matching digests | Корректный выход с точными идентификаторами; NOT_RUN |
| T21-02-2 | tampered dataset | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T21-02-3 | changed split | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T21-02-4 | floating algorithm | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T21-02-5 | missing baseline | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |

#### CMP-21.03 — Временное разделение / ALINA-CMP21-ALG03

| ICOM | Описание |
|---|---|
| Input | `FrozenRun` от CMP-21.02 |
| Control | UTC, nonempty train and test; FULL-T21; CMP-02 |
| Output | `TemporalSplit` в CMP-21.04; иначе типизированная ошибка |
| Mechanism | Доверенный evaluator, sandbox или детерминированная функция |
| Переменные | `event_at`, `available_at`, `origin`, `horizon_end`, `record_id` |
| Константы / конфигурация | UTC, nonempty train and test; версия фиксируется CMP-15 |

**Алгоритм:** Sort records by temporal keys → Check train availability → Check disjoint split and horizon → Seal train and test.

**Обоснование:** Оба времени необходимы: событие до origin могло стать известным позже. Rolling origin предпочтительнее random split для временных прогнозов. Отказ — INVALID; защищённые данные не раскрываются.

<details>
<summary><strong>DFD, UML и алгоритм 21.03</strong></summary>

```mermaid
flowchart TD
 A["CMP-21.02"] -->|"FrozenRun"| B["CMP-21.03"]
 P["Pinned policy"] --> B
 B -->|"TemporalSplit"| C["CMP-21.04"]
 B -->|"Typed error"| A
```

```mermaid
classDiagram
 class BacktestStep03 {
  +execute(input) StepResult
 }
 class FrozenRun {
  +scopedIdentity
 }
 class TemporalSplit {
  +versionedReference
 }
 BacktestStep03 ..> FrozenRun : accepts
 BacktestStep03 ..> TemporalSplit : returns
```

```mermaid
sequenceDiagram
 participant A as Evaluator
 participant B as CMP-21.03
 participant P as Trusted adapter
 A->>B: FrozenRun
 B->>P: Sort records by temporal keys
 P-->>B: Bounded result
 B->>B: Check train availability
 alt Check disjoint split and horizon
  B-->>A: TemporalSplit
 else failed
  B-->>A: INVALID
 end
```

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checking
 Checking --> Accepted: predicates pass
 Checking --> Blocked: predicates fail
 Accepted --> [*]
 Blocked --> [*]
```

```mermaid
flowchart TD
 A([Start]) --> B["Sort records by temporal keys"]
 B --> C["Check train availability"]
 C --> D{"Check disjoint split and horizon?"}
 D -->|Yes| E["Seal train and test"]
 D -->|No| F["INVALID"]
 E --> G([End])
 F --> G
```

</details>

**Псевдокод (проектный, не исполняемый):**

```text
step_03(input, trusted_context):
  require train and test nonempty and unique IDs
  require every train event_at <= origin and available_at <= origin
  require every test event_at > origin and event_at <= horizon_end
  require disjoint train and test IDs
```

| Oracle | Fixture | Ожидаемый результат |
|---|---|---|
| T21-03-1 | valid split | Корректный выход с точными идентификаторами; NOT_RUN |
| T21-03-2 | late available train | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T21-03-3 | future train | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T21-03-4 | overlapping ID | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T21-03-5 | outside horizon | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |

#### CMP-21.04 — Изоляция прогнозирования / ALINA-CMP21-ALG04

| ICOM | Описание |
|---|---|
| Input | `TemporalSplit` от CMP-21.03 |
| Control | sandbox policy, frozen config; FULL-T21; CMP-02 |
| Output | `PredictorInput` в CMP-21.05; иначе типизированная ошибка |
| Mechanism | Доверенный evaluator, sandbox или детерминированная функция |
| Переменные | `train`, `origin`, `horizon_end`, `model_revision`, `seed` |
| Константы / конфигурация | sandbox policy, frozen config; версия фиксируется CMP-15 |

**Алгоритм:** Prepare training-only payload → Fit transforms on train → Check sandbox and tool access → Dispatch isolated predictors.

**Обоснование:** Predictor не получает test, его labels, IDs или будущие признаки; исторический backtest LLM с неизвестным cutoff не доказывает отсутствие утечки. Отказ — BLOCKED; защищённые данные не раскрываются.

<details>
<summary><strong>DFD, UML и алгоритм 21.04</strong></summary>

```mermaid
flowchart TD
 A["CMP-21.03"] -->|"TemporalSplit"| B["CMP-21.04"]
 P["Pinned policy"] --> B
 B -->|"PredictorInput"| C["CMP-21.05"]
 B -->|"Typed error"| A
```

```mermaid
classDiagram
 class BacktestStep04 {
  +execute(input) StepResult
 }
 class TemporalSplit {
  +scopedIdentity
 }
 class PredictorInput {
  +versionedReference
 }
 BacktestStep04 ..> TemporalSplit : accepts
 BacktestStep04 ..> PredictorInput : returns
```

```mermaid
sequenceDiagram
 participant A as Evaluator
 participant B as CMP-21.04
 participant P as Trusted adapter
 A->>B: TemporalSplit
 B->>P: Prepare training-only payload
 P-->>B: Bounded result
 B->>B: Fit transforms on train
 alt Check sandbox and tool access
  B-->>A: PredictorInput
 else failed
  B-->>A: BLOCKED
 end
```

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checking
 Checking --> Accepted: predicates pass
 Checking --> Blocked: predicates fail
 Accepted --> [*]
 Blocked --> [*]
```

```mermaid
flowchart TD
 A([Start]) --> B["Prepare training-only payload"]
 B --> C["Fit transforms on train"]
 C --> D{"Check sandbox and tool access?"}
 D -->|Yes| E["Dispatch isolated predictors"]
 D -->|No| F["BLOCKED"]
 E --> G([End])
 F --> G
```

</details>

**Псевдокод (проектный, не исполняемый):**

```text
step_04(input, trusted_context):
  fit preprocessing only on train
  send train origin horizon and approved calendar grid only
  block test storage RAG future knowledge and network
  record sandbox evidence
```

| Oracle | Fixture | Ожидаемый результат |
|---|---|---|
| T21-04-1 | train only | Корректный выход с точными идентификаторами; NOT_RUN |
| T21-04-2 | test label exposed | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T21-04-3 | future RAG entry | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T21-04-4 | global normalization | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T21-04-5 | sandbox escape | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |

#### CMP-21.05 — Основной и контрольный прогноз / ALINA-CMP21-ALG05

| ICOM | Описание |
|---|---|
| Input | `PredictorInput` от CMP-21.04 |
| Control | fixed horizon, finite numeric values; FULL-T21; CMP-02 |
| Output | `SealedPredictions` в CMP-21.06; иначе типизированная ошибка |
| Mechanism | Доверенный evaluator, sandbox или детерминированная функция |
| Переменные | `forecast_grid`, `predicted`, `baseline_predicted`, `algorithm_sha256` |
| Константы / конфигурация | fixed horizon, finite numeric values; версия фиксируется CMP-15 |

**Алгоритм:** Run candidate algorithm → Run frozen naive baseline → Check identical forecast grid → Seal predictions before truth.

**Обоснование:** Наивный прогноз — минимальный контрольный алгоритм; если baseline_sha256 задаёт иную согласованную модель, использовать именно её, а не менять после теста. Отказ — REVIEW_REQUIRED; защищённые данные не раскрываются.

<details>
<summary><strong>DFD, UML и алгоритм 21.05</strong></summary>

```mermaid
flowchart TD
 A["CMP-21.04"] -->|"PredictorInput"| B["CMP-21.05"]
 P["Pinned policy"] --> B
 B -->|"SealedPredictions"| C["CMP-21.06"]
 B -->|"Typed error"| A
```

```mermaid
classDiagram
 class BacktestStep05 {
  +execute(input) StepResult
 }
 class PredictorInput {
  +scopedIdentity
 }
 class SealedPredictions {
  +versionedReference
 }
 BacktestStep05 ..> PredictorInput : accepts
 BacktestStep05 ..> SealedPredictions : returns
```

```mermaid
sequenceDiagram
 participant A as Evaluator
 participant B as CMP-21.05
 participant P as Trusted adapter
 A->>B: PredictorInput
 B->>P: Run candidate algorithm
 P-->>B: Bounded result
 B->>B: Run frozen naive baseline
 alt Check identical forecast grid
  B-->>A: SealedPredictions
 else failed
  B-->>A: REVIEW_REQUIRED
 end
```

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checking
 Checking --> Accepted: predicates pass
 Checking --> Blocked: predicates fail
 Accepted --> [*]
 Blocked --> [*]
```

```mermaid
flowchart TD
 A([Start]) --> B["Run candidate algorithm"]
 B --> C["Run frozen naive baseline"]
 C --> D{"Check identical forecast grid?"}
 D -->|Yes| E["Seal predictions before truth"]
 D -->|No| F["REVIEW_REQUIRED"]
 E --> G([End])
 F --> G
```

</details>

**Псевдокод (проектный, не исполняемый):**

```text
step_05(input, trusted_context):
  grid=approved calendar grid independent of test
  candidate=predict(train,grid)
  baseline=repeat last available train value on grid
  require finite complete predictions and seal digest
```

| Oracle | Fixture | Ожидаемый результат |
|---|---|---|
| T21-05-1 | same grid | Корректный выход с точными идентификаторами; NOT_RUN |
| T21-05-2 | missing forecast | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T21-05-3 | NaN | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T21-05-4 | baseline changed | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T21-05-5 | truth exposed before seal | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |

#### CMP-21.06 — Сопоставление с фактом / ALINA-CMP21-ALG06

| ICOM | Описание |
|---|---|
| Input | `SealedPredictions` от CMP-21.05 |
| Control | evaluation_cutoff, target_key policy; FULL-T21; CMP-02 |
| Output | `ForecastPairs` в CMP-21.07; иначе типизированная ошибка |
| Mechanism | Доверенный evaluator, sandbox или детерминированная функция |
| Переменные | `record_id`, `event_at`, `predicted`, `baseline_predicted`, `actual` |
| Константы / конфигурация | evaluation_cutoff, target_key policy; версия фиксируется CMP-15 |

**Алгоритм:** Load evaluator truth only → Join sealed predictions by target → Check coverage and availability → Freeze matched pairs.

**Обоснование:** Одинаковые наблюдения для обоих алгоритмов; запрещено удалять неудобные ошибки или считать неизвестный факт нулём. Отказ — REVIEW_REQUIRED; защищённые данные не раскрываются.

<details>
<summary><strong>DFD, UML и алгоритм 21.06</strong></summary>

```mermaid
flowchart TD
 A["CMP-21.05"] -->|"SealedPredictions"| B["CMP-21.06"]
 P["Pinned policy"] --> B
 B -->|"ForecastPairs"| C["CMP-21.07"]
 B -->|"Typed error"| A
```

```mermaid
classDiagram
 class BacktestStep06 {
  +execute(input) StepResult
 }
 class SealedPredictions {
  +scopedIdentity
 }
 class ForecastPairs {
  +versionedReference
 }
 BacktestStep06 ..> SealedPredictions : accepts
 BacktestStep06 ..> ForecastPairs : returns
```

```mermaid
sequenceDiagram
 participant A as Evaluator
 participant B as CMP-21.06
 participant P as Trusted adapter
 A->>B: SealedPredictions
 B->>P: Load evaluator truth only
 P-->>B: Bounded result
 B->>B: Join sealed predictions by target
 alt Check coverage and availability
  B-->>A: ForecastPairs
 else failed
  B-->>A: REVIEW_REQUIRED
 end
```

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checking
 Checking --> Accepted: predicates pass
 Checking --> Blocked: predicates fail
 Accepted --> [*]
 Blocked --> [*]
```

```mermaid
flowchart TD
 A([Start]) --> B["Load evaluator truth only"]
 B --> C["Join sealed predictions by target"]
 C --> D{"Check coverage and availability?"}
 D -->|Yes| E["Freeze matched pairs"]
 D -->|No| F["REVIEW_REQUIRED"]
 E --> G([End])
 F --> G
```

</details>

**Псевдокод (проектный, не исполняемый):**

```text
step_06(input, trusted_context):
  require predictions already sealed
  resolve test truth available by evaluation_cutoff
  join candidate baseline and actual by frozen grid key
  require exact complete unique pairing
```

| Oracle | Fixture | Ожидаемый результат |
|---|---|---|
| T21-06-1 | exact pairs | Корректный выход с точными идентификаторами; NOT_RUN |
| T21-06-2 | missing actual | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T21-06-3 | duplicate target | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T21-06-4 | wrong horizon | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T21-06-5 | actual not yet available | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |

#### CMP-21.07 — Математическая оценка / ALINA-CMP21-ALG07

| ICOM | Описание |
|---|---|
| Input | `ForecastPairs` от CMP-21.06 |
| Control | finite arithmetic, approved tolerance; FULL-T21; CMP-02 |
| Output | `ScoredRun` в CMP-21.08; иначе типизированная ошибка |
| Mechanism | Доверенный evaluator, sandbox или детерминированная функция |
| Переменные | `n`, `mae`, `baseline_mae`, `rmse`, `skill` |
| Константы / конфигурация | finite arithmetic, approved tolerance; версия фиксируется CMP-15 |

**Алгоритм:** Compute paired errors → Compute primary and baseline MAE → Check finite metrics and sample → Record comparative metrics.

**Обоснование:** MAE устойчива к единицам исходного ряда, понятна заказчику; RMSE чувствительнее к выбросам, MASE опциональна для разных масштабов. Не объявлять победу без критериев. Отказ — INVALID; защищённые данные не раскрываются.

<details>
<summary><strong>DFD, UML и алгоритм 21.07</strong></summary>

```mermaid
flowchart TD
 A["CMP-21.06"] -->|"ForecastPairs"| B["CMP-21.07"]
 P["Pinned policy"] --> B
 B -->|"ScoredRun"| C["CMP-21.08"]
 B -->|"Typed error"| A
```

```mermaid
classDiagram
 class BacktestStep07 {
  +execute(input) StepResult
 }
 class ForecastPairs {
  +scopedIdentity
 }
 class ScoredRun {
  +versionedReference
 }
 BacktestStep07 ..> ForecastPairs : accepts
 BacktestStep07 ..> ScoredRun : returns
```

```mermaid
sequenceDiagram
 participant A as Evaluator
 participant B as CMP-21.07
 participant P as Trusted adapter
 A->>B: ForecastPairs
 B->>P: Compute paired errors
 P-->>B: Bounded result
 B->>B: Compute primary and baseline MAE
 alt Check finite metrics and sample
  B-->>A: ScoredRun
 else failed
  B-->>A: INVALID
 end
```

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checking
 Checking --> Accepted: predicates pass
 Checking --> Blocked: predicates fail
 Accepted --> [*]
 Blocked --> [*]
```

```mermaid
flowchart TD
 A([Start]) --> B["Compute paired errors"]
 B --> C["Compute primary and baseline MAE"]
 C --> D{"Check finite metrics and sample?"}
 D -->|Yes| E["Record comparative metrics"]
 D -->|No| F["INVALID"]
 E --> G([End])
 F --> G
```

</details>

**Псевдокод (проектный, не исполняемый):**

```text
step_07(input, trusted_context):
  require n>0 and all values finite
  mae=sum(abs(y-p))/n
  baseline_mae=sum(abs(y-b))/n
  skill=1-mae/baseline_mae if baseline_mae>0 else undefined
```

| Oracle | Fixture | Ожидаемый результат |
|---|---|---|
| T21-07-1 | actual 4 predicted 3 baseline 0 | MAE=1, baseline MAE=4, skill=0.75; NOT_RUN |
| T21-07-2 | empty pairs | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T21-07-3 | zero baseline MAE | MAE вычисляется, skill undefined; NOT_RUN |
| T21-07-4 | overflow | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T21-07-5 | candidate worse than baseline | Обе метрики сохраняются, нет автоматического успеха; NOT_RUN |

#### CMP-21.08 — Фиксация и выпуск отчёта / ALINA-CMP21-ALG08

| ICOM | Описание |
|---|---|
| Input | `ScoredRun` от CMP-21.07 |
| Control | unique run key, current epoch; FULL-T21; CMP-02 |
| Output | `BacktestResult` в CMP-01 / Research owner; иначе типизированная ошибка |
| Mechanism | Доверенный evaluator, sandbox или детерминированная функция |
| Переменные | `run_id`, `pairs`, `mae`, `baseline_mae`, `status`, `audit_receipt` |
| Константы / конфигурация | unique run key, current epoch; версия фиксируется CMP-15 |

**Алгоритм:** Insert immutable pending run → Obtain audit receipt → Recheck policy and evidence → Commit exact result.

**Обоснование:** Повтор не меняет исторический результат; статус CANDIDATE/REVIEW_REQUIRED, не QUALIFIED. Все запуски фиксируются, включая неудачные. Отказ — BLOCKED; защищённые данные не раскрываются.

<details>
<summary><strong>DFD, UML и алгоритм 21.08</strong></summary>

```mermaid
flowchart TD
 A["CMP-21.07"] -->|"ScoredRun"| B["CMP-21.08"]
 P["Pinned policy"] --> B
 B -->|"BacktestResult"| C["CMP-01 / Research owner"]
 B -->|"Typed error"| A
```

```mermaid
classDiagram
 class BacktestStep08 {
  +execute(input) StepResult
 }
 class ScoredRun {
  +scopedIdentity
 }
 class BacktestResult {
  +versionedReference
 }
 BacktestStep08 ..> ScoredRun : accepts
 BacktestStep08 ..> BacktestResult : returns
```

```mermaid
sequenceDiagram
 participant A as Evaluator
 participant B as CMP-21.08
 participant P as Trusted adapter
 A->>B: ScoredRun
 B->>P: Insert immutable pending run
 P-->>B: Bounded result
 B->>B: Obtain audit receipt
 alt Recheck policy and evidence
  B-->>A: BacktestResult
 else failed
  B-->>A: BLOCKED
 end
```

```mermaid
stateDiagram-v2
 [*] --> Received
 Received --> Checking
 Checking --> Accepted: predicates pass
 Checking --> Blocked: predicates fail
 Accepted --> [*]
 Blocked --> [*]
```

```mermaid
flowchart TD
 A([Start]) --> B["Insert immutable pending run"]
 B --> C["Obtain audit receipt"]
 C --> D{"Recheck policy and evidence?"}
 D -->|Yes| E["Commit exact result"]
 D -->|No| F["BLOCKED"]
 E --> G([End])
 F --> G
```

</details>

**Псевдокод (проектный, не исполняемый):**

```text
step_08(input, trusted_context):
  row=insert_or_match_exact(run_id,request_digest,result_digest)
  receipt=audit_once(row)
  require durable receipt and current policy
  commit CAS and return schema result
```

| Oracle | Fixture | Ожидаемый результат |
|---|---|---|
| T21-08-1 | valid result | Корректный выход с точными идентификаторами; NOT_RUN |
| T21-08-2 | exact replay | Та же запись без дубля; NOT_RUN |
| T21-08-3 | changed digest same ID | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T21-08-4 | audit failure | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |
| T21-08-5 | revoked data | Некорректный выпуск запрещён, дефект фиксируется; NOT_RUN |

<details>
<summary><strong>ERD — наборы данных, прогнозы и метрики</strong></summary>

```mermaid
erDiagram
 DATASET_VERSION ||--o{ TEMPORAL_RECORD : contains
 DATASET_VERSION ||--o{ SPLIT : partitions
 SPLIT ||--o{ RUN : evaluated_by
 RUN ||--o{ SEALED_FORECAST : produces
 RUN ||--o{ FORECAST_PAIR : scores
 RUN ||--o{ METRIC : reports
 RUN ||--o{ AUDIT_RECEIPT : records
```

</details>

**Информационная модель.** PK DatasetVersion=(tenant,dataset_sha256), TemporalRecord=(dataset key,record_id), Split=(tenant,split_sha256), Run=(tenant,run_id), ForecastPair=(run key,record_id). FK на immutable dataset, split, model и baseline. Временная гранулярность и target key фиксируются до запуска; для одного ряда event_at уникален либо используется утверждённый ключ series/time. Одинаковый run_id с иным digest — CONFLICT. Отсутствие результата не заменяется нулём; журналируются и неудачные запуски.

**Математическая модель.** Для n>0 пар e_i=y_i−p_i, b_i=y_i−q_i. MAE=Σ|e_i|/n, baseline MAE=Σ|b_i|/n, RMSE=sqrt(Σe_i²/n), skill=1−MAE/baseline MAE при baseline MAE>0. MAE измеряется в единицах ряда; для сравнения разных масштабов MASE = MAE / средняя абсолютная ошибка наивного одношагового прогноза по train, только при ненулевом знаменателе. Нулевой знаменатель, NaN, переполнение и n=0 не скрываются. Иллюстрация actual=4, candidate=3, baseline=0 даёт MAE=1 и baseline MAE=4, skill=0.75; это fixture, не измеренная точность ALINA. При нескольких origin итоговую MAE считать по заранее выбранной схеме (pooled pairs либо равное взвешивание origin), отдельно по горизонту, не смешивать несопоставимые ряды. Корреляция перекрывающихся окон исключает наивную трактовку независимости; доверительные интервалы — отдельная утверждённая методика. Порог допуска задаётся заранее; итоговый status не QUALIFIED.

**Контроль утечки.** Для rolling-origin на каждом шаге создать свежий training snapshot с event_at и available_at <= origin, а test только после origin и не позже horizon_end. Историческая доступность источников, признаки, нормализаторы, модель, RAG index и кэш проверяются отдельно. Контрольные данные не используются для подбора гиперпараметров; отдельный validation temporal split. Если модель предобучена на будущем или её cutoff неизвестен, результат не считается доказательством исторической прогнозной способности. Факты для scoring доступны только evaluator после seal; фиксировать evaluation_cutoff. Данные не отправляются внешним API.

**Веб-интерфейс Forecast Lab.** Экран экспериментов: временная шкала train/origin/test, график факта и обоих прогнозов, таблица ошибок по горизонту, метрики, версии и протокол утечек. Факт скрыт до фиксации прогноза. UNKNOWN и незавершённый эксперимент видны отдельно, не подменяются нулём. Адаптивный интерфейс, фильтры по origin, текстовые статусы и доступ через CMP-01/02.

**Источники:** Rob J. Hyndman, George Athanasopoulos, [Forecasting: Principles and Practice, 3rd ed., §5.10](https://otexts.com/fpp3/tscv.html) — rolling forecasting origin; Leonard J. Tashman, [Out-of-sample tests of forecasting accuracy, 2000](https://doi.org/10.1016/S0169-2070(00)00065-0) — выбор окон и origin; Rob J. Hyndman, Anne B. Koehler, [Another look at measures of forecast accuracy, 2006](https://doi.org/10.1016/j.ijforecast.2006.03.001) — ограничения метрик и MASE. [NIST AI 600-1](https://doi.org/10.6028/NIST.AI.600-1) — оценивание и надзор. ГОСТ 19.701-90 и ГОСТ Р 59795-2021 — ориентиры оформления, отдельная экспертиза не завершена.

**Статус:** 8 блоков, 42 схемы, 40 проектных тестовых сценариев. FULL_PROPOSED, NOT_RUN, NOT_QUALIFIED; физическая изоляция, runtime, CI и визуальный рендер не подтверждены.

## CMP-22 — Knowledge Export (FULL)
**Трасса:** SYS-G15, SYS-G17, SYS-G19, SYS-G22 → FULL-T22; ADR-FTH-003, ADR-FTH-004, ADR-FTH-009; источники: [BAGIT](https://www.rfc-editor.org/rfc/rfc8493.html), [PROV](https://www.w3.org/TR/prov-dm/#term-Derivation), [ABAC](https://csrc.nist.gov/pubs/sp/800/162/upd2/final), [JCS](https://www.rfc-editor.org/rfc/rfc8785.html#section-3). Контракт: `CMP22Request` / `CMP22Result`.

### DFD
```mermaid
flowchart TD
  A["Authorized Package Owner"] -->|"ExportRequest"| C["CMP-22 Knowledge Export"]
  C -->|"allowlist files, manifest digests, scope minimization, sign exact payload"| X["PackageBuilder"]
  X -->|"bounded result"| C
  C -->|"recheck epoch, record delivery receipt, destination and expiry"| D[("ExportStore")]
  D -->|"package_id"| C
  C -->|"ExportResult or DomainError"| A
```
### UML class (проектный интерфейс)
<details>
<summary><strong>UML Class — классы и интерфейсы</strong> — раскрыть схему</summary>

```mermaid
classDiagram
 class KnowledgeExportService {
  +export(CMP22Request request) CMP22Result
 }
 class PackageBuilder {
  +applyAuthorized()
 }
 class ExportStore {
  +readScoped()
  +persistReceipt()
 }
 KnowledgeExportService --> PackageBuilder : invokes
 KnowledgeExportService --> ExportStore : scoped persistence
 KnowledgeExportService ..> CMP22Request
 KnowledgeExportService ..> CMP22Result
```

</details>
### UML sequence
<details>
<summary><strong>UML Sequence — взаимодействия</strong> — раскрыть схему</summary>

```mermaid
sequenceDiagram
 participant A as Authorized Package Owner
 participant C as CMP-22
 participant P as Policy and Audit
 participant X as PackageBuilder
 participant D as ExportStore
 A->>C: export request
 C->>P: verify authority and epoch
 alt denied or stale
  C-->>A: typed error, redacted trace
 else permitted
  C->>X: check separate export mandate and license for all dependencies
  X-->>C: allowlist files, manifest digests, scope minimization, sign exact payload
  C->>P: recheck dependencies and receipt
  alt gate fails
   C-->>A: BLOCKED or REVIEW_REQUIRED
  else gate passes
   C->>D: recheck epoch, record delivery receipt, destination and expiry
   D-->>C: durable result or receipt
   C-->>A: ExportResult
  end
 end
```

</details>
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + package_id`; основная идентичность: `package_id`. Логические PK/FK/кардинальности: Export:(tenant,package_id) FK manifest; ExportMember FK artifact+digest; DeliveryReceipt FK package; external copies not revocable by API.
- Алгоритм: check separate export mandate and license for all dependencies → allowlist files; manifest digests; scope minimization; sign exact payload → recheck epoch; record delivery receipt, destination and expiry.
- Расчёт: package bytes=sum allowed payload bytes+metadata; verify each digest; permit only intersection of all rights. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: revoked scope, disallowed license or digest mismatch → BLOCKED; no raw graph export.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `ExportResult`, привязанный к `package_id`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту FULL-T22; runtime NOT_RUN.

## Сводные ER-диаграммы (логическая кардинальность)
Во всех связях ключ включает tenant_id; если указан version/revision, FK включает именно его. Никаких ссылок на «latest». Для объектов в graph/vector физические FK обеспечиваются проверкой перед записью и reconciler, не предположением о SQL-поддержке. Составные ключи и уникальность — в 22 индивидуальных карточках выше.
### ER-01: API/IAM/Intake/Parsing (CMP-01–04)
<details>
<summary><strong>ERD — модель данных</strong> — раскрыть схему</summary>

```mermaid
erDiagram
 PRINCIPAL ||--o{ JOB : submits
 POLICY_REVISION ||--o{ POLICY_DECISION : evaluates
 JOB ||--o{ INTAKE : records
 SOURCE_VERSION ||--o{ INTAKE : identifies
 SOURCE_VERSION ||--o{ REPRESENTATION : derived
 REPRESENTATION ||--o{ CONTENT_BLOCK : contains
 REPRESENTATION ||--o{ PAGE_COVERAGE : checks
```

</details>
### ER-02: Evidence/Graph/Index (CMP-05–07)
<details>
<summary><strong>ERD — модель данных</strong> — раскрыть схему</summary>

```mermaid
erDiagram
 SOURCE_VERSION ||--o{ EVIDENCE_LINK : grounds
 CLAIM ||--o{ EVIDENCE_LINK : cites
 GRAPH_REVISION ||--o{ GRAPH_NODE : contains
 CLAIM ||--o{ GRAPH_NODE : represents
 GRAPH_NODE ||--o{ GRAPH_EDGE : from_node
 GRAPH_NODE ||--o{ GRAPH_EDGE : to_node
 GRAPH_EDGE ||--|{ EDGE_GROUND : grounded_by
 CLAIM ||--o{ EDGE_GROUND : supports
 GRAPH_REVISION ||--o{ INDEX_REVISION : projects
 INDEX_REVISION ||--o{ INDEX_ITEM : contains
 CONTENT_BLOCK ||--o{ INDEX_ITEM : embeds
```

</details>
### ER-03: Retrieval/Agent/Knowledge API (CMP-08–10,16)
<details>
<summary><strong>ERD — модель данных</strong> — раскрыть схему</summary>

```mermaid
erDiagram
 KB_VERSION ||--o{ RETRIEVAL_PLAN : pinned
 RETRIEVAL_PLAN ||--o{ PATH : finds
 PATH ||--|{ PATH_STEP : ordered
 RETRIEVAL_PLAN ||--o{ CONTEXT_EVIDENCE : selects
 EVIDENCE_LINK ||--o{ CONTEXT_EVIDENCE : refers
 DESIGN_MANIFEST ||--o{ RUN : configures
 RUN ||--o{ CHECKPOINT : records
 RUN ||--o{ REPORT_CLAIM : proposes
 PRINCIPAL ||--o{ SESSION_MEMORY : owns
 KB_VERSION ||--o{ AGENT_BINDING : grants
 PRINCIPAL ||--o{ AGENT_BINDING : authenticates
 AGENT_BINDING ||--o{ DELIVERY_RECEIPT : authorizes
```

</details>
### ER-04: Designer/QA/KB/Config (CMP-11–15)
<details>
<summary><strong>ERD — модель данных</strong> — раскрыть схему</summary>

```mermaid
erDiagram
 KB_VERSION ||--o{ KB_MEMBER : includes
 SOURCE_VERSION ||--o{ KB_MEMBER : exact_version
 KB_VERSION ||--o{ RAG_PROFILE : references
 RAG_PROFILE ||--o{ EXPERIMENT_RUN : evaluated
 REVIEW_RECEIPT ||--o{ DESIGN_MANIFEST : qualifies
 REVIEW_RECEIPT ||--o{ KB_VERSION : approves
 KB_VERSION ||--o{ DESIGN_MANIFEST : pins
 PROMPT_VERSION ||--o{ DESIGN_MANIFEST : pins
 RAG_PROFILE ||--o{ DESIGN_MANIFEST : pins
 KB_VERSION ||--o{ REVOCATION : restricts
```

</details>
### ER-05: Audit/Provenance (CMP-17–18)
<details>
<summary><strong>ERD — модель данных</strong> — раскрыть схему</summary>

```mermaid
erDiagram
 AUDIT_EVENT ||--o| AUDIT_RECEIPT : persists
 ARTIFACT ||--o{ PROVENANCE : traces
 BUILD_REVISION ||--o{ PROVENANCE : generates
 PROVENANCE ||--o{ SIGNATURE_CHECK : verifies
```

</details>
### ER-06: Profiles/Experts/Forecast (CMP-19–21, FULL)
<details>
<summary><strong>ERD — модель данных</strong> — раскрыть схему</summary>

```mermaid
erDiagram
 PROFESSIONAL_PROFILE ||--o{ PROFILE_METHOD : consists
 METHOD_VERSION ||--o{ PROFILE_METHOD : links
 SOURCE_VERSION ||--o{ METHOD_VERSION : grounds
 EXPERIMENT ||--o{ HYPOTHESIS : tests
 HYPOTHESIS ||--o{ EXPERT_OPINION : assessed
 EXPERT_MANDATE ||--o{ EXPERT_OPINION : permits
 EXPERT_OPINION ||--o{ OPINION_EVIDENCE : cites
 DATASET_VERSION ||--o{ TEMPORAL_SPLIT : freezes
 TEMPORAL_SPLIT ||--o{ FORECAST_RUN : uses
 FORECAST_RUN ||--|{ FORECAST_PAIR : compares
```

</details>
### ER-07: Controlled export (CMP-22, FULL)
<details>
<summary><strong>ERD — модель данных</strong> — раскрыть схему</summary>

```mermaid
erDiagram
 DESIGN_MANIFEST ||--o{ EXPORT_PACKAGE : derives
 EXPORT_PACKAGE ||--|{ EXPORT_MEMBER : includes
 ARTIFACT ||--o{ EXPORT_MEMBER : exact_digest
 EXPORT_PACKAGE ||--o{ DELIVERY_RECEIPT : delivered_with
```

</details>

## FULL: отдельные проектные обязательства и ПМИ (не входят в MVP)
Утверждение владельцем проектного направления не активирует FULL и не переносит его приёмку в TZ-T01–16. Контракты [alina-full-ports.json](contracts/alina-full-ports.json) используют те же ServerContext и DomainError, но не публичные endpoints. `BacktestRequest` предназначен только для изолированного evaluator; predictor получает train и origin, **никогда** test values, split labels или будущие атрибуты. Вызов провайдера LLM не может создавать reviewer identity. Для CMP-02/17 внутренний trust bootstrap — независимый доверенный policy evaluation и durable sink; не рекурсивный вызов самого порта. Общие картинки уточняются конкретными ADR и транзакциями при реализации.
| ID | Требование / функция | Положительный сценарий и критерий | Отрицательная проверка и oracle |
|---|---|---|---|
| FULL-T19 | SYS-G13/G18/G16/G22: versioned profile with exact method sources and independent approval | required c1,c2, approved source m1,m2; gap=0; CANDIDATE with digest; отдельное согласование не меняет исходный digest | remove c2 → explicit missing_competency_ids; duplicate method → INVALID; missing reviewer approval → never QUALIFIED |
| FULL-T20 | SYS-G09/G10/G11/G12/G16/G22: freeze context and independently evaluate alternatives | два независимых мандата A/B, один context hash, отдельные SUPPORT/REFUTE; обе позиции сохраняются | shared independence group, author=self, expired mandate → BLOCKED; нет evidence для вывода → UNKNOWN |
| FULL-T21 | SYS-G14/G20: temporal backtest, freeze algorithm and benchmark | train observed before origin, test later; predictions 3, baseline 0, actual 4 → MAE=1, baseline=4; store all runs with split | event before origin but available later → INVALID; train/test overlap or predictor sees TEST → run invalid; n=0 no metric |
| FULL-T22 | SYS-G15/G17/G19/G22: explicit export mandate for all dependencies | allowlisted public artifact, permitted recipient, current review and policy; exact hash and signature, receipt; package contains only permitted payload | ../path, drive letter, collision, unknown license, expanded scope, stale epoch, tamper or no signature → BLOCKED; external copies cannot be recalled |
Структурные fixtures и чистые функции: [tests](../../tests/architecture/test_full_design_models.py), [oracle](../../tools/architecture/validate_full_oracles.py). Они проверяют форму и отдельные предикаты, не физическую изоляцию, цифровую подпись, identity provider, sandbox или реальную независимую приёмку. Фактический положительный/отрицательный runtime-протокол: NOT_RUN.
