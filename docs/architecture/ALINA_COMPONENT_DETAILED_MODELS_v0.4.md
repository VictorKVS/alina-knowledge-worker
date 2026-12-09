# ALINA — детальные модели 22 компонентов (тома 06–08)

Редакция 0.4 · 08.12.2026 · **DESIGN BASELINE / REVIEW_REQUIRED**. Связано с [LLD](ALINA_PROGRAM_BLOCKS_AND_BUILD_PLAN_v0.1.md), [ТЗ](../04_TECHNICAL_SPECIFICATION.md), [HLD](FATHER_ALINA_L3_SEQUENCE_DFD_ER_DEPLOYMENT_v0.1.md), [ADR](FATHER_ALINA_ADR_DECISIONS_BUNDLE_v0.1.md), [информационной моделью](ALINA_KNOWLEDGE_BASE_SECURITY_ARCHITECTURE_v0.1.md), [машинным реестром](contracts/alina-component-models.json). Это детальное проектирование, не UML из реализованного кода. 18 MVP портов используют исходную схему; 4 FULL — отдельный кандидатный контракт, не изменение acceptance scope.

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
### UML sequence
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
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + delivery_key`; основная идентичность: `job_id`. Логические PK/FK/кардинальности: Job: (tenant,id); UNIQUE(tenant,delivery_key); receipt FK job.
- Алгоритм: validate request limits and trusted identity → authorize action → create once with digest and receipt.
- Расчёт: L=λW for mean concurrency; cap inflight and payload before admission. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: CONFLICT on reused key with different SHA; DENIED before read.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `JobReceipt`, привязанный к `job_id`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T01, TZ-T08; runtime NOT_RUN.

### Декомпозиция IDEF0/ICOM — A1.1 (CMP-01)
Статус: проектное уточнение 09.12.2026; не runtime. Граница родительского CMP-01: вход — UserRequest, выход — JobReceipt/DomainError; управление — TZ-M01/M08, policy, лимиты и версия контракта; механизм — Gateway, IAM, JobStore, Audit. Никаких прямых обращений клиентского браузера к хранилищам.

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

| ID | Вход | Управление | Механизм | Выход |
|---|---|---|---|---|
| 01.01 | HTTP запрос | лимиты тела, времени, типа | ingress | ограниченный запрос либо отказ |
| 01.02 | credential, запрос | доверенная конфигурация IAM | identity adapter | ServerContext либо отказ |
| 01.03 | контекст, action, resource_id, key | JSON Schema, JCS, лимиты | validator | CMP01Request с серверным digest |
| 01.04 | CMP01Request | scope, policy revision, epoch | CMP-02 | разрешение либо DENIED |
| 01.05 | разрешённый запрос | уникальность tenant/key, повторная проверка epoch | транзакционный JobStore | ранее созданная или новая квитанция либо CONFLICT |
| 01.06 | результат/ошибка | обязательная квитанция, минимизация данных | CMP-17, response adapter | CMP01Result |

### Схема данных и состояния допуска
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
Уникальность (tenant_id,idempotency_key); FK квитанции (tenant_id,job_id). Логическая модель, не миграция БД. Идентификатор ресурса проверяется в tenant scope; ключ не является секретом или полномочием.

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

```mermaid
flowchart TD
 S([Начало]) --> I[/Метаданные и поток HTTP/]
 I --> V{Маршрут, framing, заголовки допустимы?}
 V -->|Нет| R[Выбрать код отказа]
 V -->|Да| P{Permit получен?}
 P -->|Нет| R
 P -->|Да| N[n=0; deadline=start+Tmax]
 N --> D{Deadline истёк?}
 D -->|Да| R
 D -->|Нет| C[Прочитать ограниченный фрагмент]
 C --> K{Ошибка чтения или framing?}
 K -->|Да| R
 K -->|Нет| B{Размер больше Bmax-n?}
 B -->|Да| R
 B -->|Нет| A[Добавить фрагмент; увеличить n]
 A --> E{Сообщение завершено?}
 E -->|Нет| D
 E -->|Да| Q{Deadline и длина допустимы?}
 Q -->|Нет| R
 Q -->|Да| O[/Конверт для 01.02; передать permit/]
 R --> F[Очистить буфер; освободить permit если получен]
 F --> X[/Отказ для 01.06/]
 O --> T([Конец])
 X --> T
```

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
```mermaid
flowchart TD
 C[HTTP client] -->|message| A[Transport adapter]
 A -->|metadata and bounded read| B[Admission]
 B -->|envelope and lease| I[01.02]
 B -->|transport reject| R[01.06]
```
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
```mermaid
flowchart TD
 I["I: вход"] --> A["01.02 Идентификация и доверенный контекст"]
 C["C: правила и ограничения"] --> A
 M["M: механизмы"] --> A
 A --> O["O: выход или отказ"]
```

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
```mermaid
flowchart TD
 U["Предыдущий блок"] -->|TransportEnvelope| A["IdentityGate"]
 A -->|bounded call| D["IAMAdapter"]
 D -->|typed outcome| A
 A -->|ServerContext| N["Следующий блок"]
 A -->|redacted error| E["01.06 или клиент"]
```

UML Class (проектные интерфейсы):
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

UML Sequence:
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

UML State:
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

Информационная модель / ERD: Персистентные сущности принадлежат CMP-02: Principal, Tenant, Membership (составной PK tenant/principal), PolicySnapshot. 01.02 не хранит credential; временный ServerContext не является SQL entity.

**4. Математическое описание.** Valid = verified ∧ active ∧ member(principal,tenant) ∧ purpose_allowed ∧ fresh. При отсутствии хотя бы одного факта результат DENIED/BLOCKED, не anonymous fallback.
Сложность и ресурсы: O(s) для разбора credential длиной s плюс стоимость криптографии и запросов IAM; сетевой deadline обязателен, измерения отсутствуют.

**5. Алгоритм решения.**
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
```mermaid
flowchart TD
 I["I: вход"] --> A["01.03 Валидация и канонизация команды"]
 C["C: правила и ограничения"] --> A
 M["M: механизмы"] --> A
 A --> O["O: выход или отказ"]
```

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
```mermaid
flowchart TD
 U["Предыдущий блок"] -->|EnvelopeAndContext| A["CommandValidator"]
 A -->|bounded call| D["Canonicalizer"]
 D -->|typed outcome| A
 A -->|CMP01Request| N["Следующий блок"]
 A -->|redacted error| E["01.06 или клиент"]
```

UML Class (проектные интерфейсы):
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

UML Sequence:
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

UML State:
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

Информационная модель / ERD: ERD новых таблиц неприменима: преобразование in-memory. Связи DTO: один envelope и один ServerContext → максимум один CMP01Request. Persist только в 01.05.

**4. Математическое описание.** d = SHA256(JCS(S)); S включает версию профиля, action, resource_id и immutable версию целевого содержимого, если предусмотрена контрактом. Точный состав S и привязка resource_id к версии требуют ADR; до этого реализация digest не квалифицируется.
Сложность и ресурсы: O(n) разбор/хеширование плюс сортировка ключей O(k log k) сравнений на объект; память O(n), ограниченная ingress.

**5. Алгоритм решения.**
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
```mermaid
flowchart TD
 I["I: вход"] --> A["01.04 Авторизация действия и ресурса"]
 C["C: правила и ограничения"] --> A
 M["M: механизмы"] --> A
 A --> O["O: выход или отказ"]
```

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
```mermaid
flowchart TD
 U["Предыдущий блок"] -->|CMP01Request| A["AuthorizationGate"]
 A -->|bounded call| D["PolicyPort"]
 D -->|typed outcome| A
 A -->|AuthorizedAdmission| N["Следующий блок"]
 A -->|redacted error| E["01.06 или клиент"]
```

UML Class (проектные интерфейсы):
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

UML Sequence:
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

UML State:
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

Информационная модель / ERD: PolicyDecision и PolicySnapshot принадлежат CMP-02; FK/версионность определяются его ERD. Gateway передаёт временную привязку к scope, не создаёт копию ACL.

**4. Математическое описание.** Allow = explicit_allow ∧ scope_equal ∧ revision_equal ∧ epoch_equal ∧ not_expired. Unknown, error или inconsistent => fail closed.
Сложность и ресурсы: O(1) сверка фиксированного набора атрибутов плюс сложность PDP; число правил и I/O измеряются отдельно.

**5. Алгоритм решения.**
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
```mermaid
flowchart TD
 I["I: вход"] --> A["01.05 Транзакционная запись и идемпотентность"]
 C["C: правила и ограничения"] --> A
 M["M: механизмы"] --> A
 A --> O["O: выход или отказ"]
```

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
```mermaid
flowchart TD
 U["Предыдущий блок"] -->|AuthorizedAdmission| A["AdmissionTransaction"]
 A -->|bounded call| D["JobStore"]
 D -->|typed outcome| A
 A -->|JobReceipt| N["Следующий блок"]
 A -->|redacted error| E["01.06 или клиент"]
```

UML Class (проектные интерфейсы):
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

UML Sequence:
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

UML State:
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

Информационная модель / ERD: ERD — родительская CMP-01: JOB (tenant_id,job_id PK; UNIQUE tenant_id,idempotency_key; digest), ADMISSION_RECEIPT (tenant_id,job_id PK/FK, audit_id). Отдельный outbox не утверждён. Retention ключей согласовать, удаление ключа разрешает повторное создание.

**4. Математическое описание.** ∀tenant,key: count(Job)≤1; success ⇒ committed(job∧receipt)∧authorized_at_linearization. Same key and digest ⇒ same job ID, но только при текущих правах. Разный digest ⇒ CONFLICT без insert.
Сложность и ресурсы: Индекс B-tree lookup ориентировочно O(log N); I/O, contention, retry и sync durability определяют фактическую задержку; ограниченная очередь обязательна.

**5. Алгоритм решения.**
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
```mermaid
flowchart TD
 I["I: вход"] --> A["01.06 Ответ, аудит и освобождение ресурсов"]
 C["C: правила и ограничения"] --> A
 M["M: механизмы"] --> A
 A --> O["O: выход или отказ"]
```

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
```mermaid
flowchart TD
 U["Предыдущий блок"] -->|PipelineOutcome| A["ResponseGate"]
 A -->|bounded call| D["AuditAndTransport"]
 D -->|typed outcome| A
 A -->|HttpResponse| N["Следующий блок"]
 A -->|redacted error| E["01.06 или клиент"]
```

UML Class (проектные интерфейсы):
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

UML Sequence:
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

UML State:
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

Информационная модель / ERD: AuditEvent принадлежит CMP-17; связь по trace_id и audit_id с ADMISSION_RECEIPT. Никаких отдельных таблиц ответов в CMP-01.06. Логирование не является заменой durable receipt.

**4. Математическое описание.** success_response ⇒ valid_receipt ∧ current_permission; releases(permit)=1 при завершении, включая cancel; audit payload ∩ secrets = ∅. Отказ доставки не отменяет уже совершённый commit.
Сложность и ресурсы: O(r) сериализация bounded response размера r; освобождение permit O(1); storage/transport latency отдельно.

**5. Алгоритм решения.**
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
### UML sequence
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
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + principal_id + resource_id`; основная идентичность: `policy_revision`. Логические PK/FK/кардинальности: PolicyRevision:(tenant,revision); Decision:(tenant,audit_id) FK revision; scope membership FK principal.
- Алгоритм: load current mandate and dependency labels → evaluate deny/default, scope and epoch → persist redacted decision receipt.
- Расчёт: effective scope = intersection of mandate, policy, grounds and binding; empty → deny. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: unknown or stale revision → DENIED; no data read.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `PolicyDecision`, привязанный к `policy_revision`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T01, TZ-T06, TZ-T12, TZ-T14; runtime NOT_RUN.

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
### UML sequence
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
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + delivery_key`; основная идентичность: `source_id + edition_id`. Логические PK/FK/кардинальности: SourceVersion:(tenant,source,edition); Intake:(tenant,intake_id) FK version, UNIQUE(tenant,delivery_key).
- Алгоритм: authorize handle, bounded read and hash stable bytes → compare digest and bytes, write immutable object → atomic source/intake/outbox commit.
- Расчёт: SHA256 bytes; streaming time O(B), working memory O(block_size). Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: hash mismatch or changed bytes → CONFLICT, remove staged object if orphaned.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `IntakeReceipt`, привязанный к `source_id + edition_id`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T01; runtime NOT_RUN.

## CMP-04 — Parser (MVP)
**Трасса:** TZ-M02, TZ-M14 → TZ-T02, TZ-T14; ADR-FTH-004; источники: [PROV](https://www.w3.org/TR/prov-dm/#term-Derivation), [OWASP](https://genai.owasp.org/llmrisk/llm01-prompt-injection/). Контракт: `CMP04Request` / `CMP04Result`.

### DFD
```mermaid
flowchart TD
  A["Source Registry"] -->|"SourceVersionRef"| C["CMP-04 Parser"]
  C -->|"PDF enumerate page, text/scan OCR; TXT/MD normalize UTF-8"| X["SandboxParser"]
  X -->|"bounded result"| C
  C -->|"write blocks and coverage; report defects"| D[("RepresentationStore")]
  D -->|"source_id + edition_id + parser_revision"| C
  C -->|"ParseResult / TextParseResult or DomainError"| A
```
### UML class (проектный интерфейс)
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
### UML sequence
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
  C->>X: verify source hash and media; bounded worker
  X-->>C: PDF enumerate page, text/scan OCR; TXT/MD normalize UTF-8
  C->>P: recheck dependencies and receipt
  alt gate fails
   C-->>A: BLOCKED or REVIEW_REQUIRED
  else gate passes
   C->>D: write blocks and coverage; report defects
   D-->>C: durable result or receipt
   C-->>A: ParseResult / TextParseResult
  end
 end
```
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + source + edition`; основная идентичность: `source_id + edition_id + parser_revision`. Логические PK/FK/кардинальности: Representation:(tenant,source,edition,parser_revision); Block FK representation; page OR byte range not both.
- Алгоритм: verify source hash and media; bounded worker → PDF enumerate page, text/scan OCR; TXT/MD normalize UTF-8 → write blocks and coverage; report defects.
- Расчёт: coverage = addressed pages/expected pages; all expected pages and no blocking defect for COMPLETE. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: missing page → REVIEW_REQUIRED; timeout/invalid media no DONE.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `ParseResult / TextParseResult`, привязанный к `source_id + edition_id + parser_revision`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T02, TZ-T14; runtime NOT_RUN.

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
### UML sequence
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
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + claim_id`; основная идентичность: `claim_id`. Логические PK/FK/кардинальности: Claim:(tenant,claim); Evidence:(tenant,claim,source,edition,locator,fragmenthash) FK claim & source.
- Алгоритм: validate fragment digest, scope, pinned schema → propose claims with locator and exact substring check → record candidate and distinct evidence links.
- Расчёт: grounded candidate rate = valid exact grounds / extracted claims; zero denominator N/A. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: unresolved ground → REVIEW_REQUIRED; no automatic VERIFIED.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `ClaimCandidate`, привязанный к `claim_id`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T03; runtime NOT_RUN.

## CMP-06 — Graph Builder (MVP)
**Трасса:** TZ-M03 → TZ-T03, TZ-T07; ADR-FTH-003, ADR-FTH-009; источники: [PROV](https://www.w3.org/TR/prov-dm/#term-Derivation), [GRAPH](https://arxiv.org/abs/2404.16130). Контракт: `CMP06Request` / `CMP06Result`.

### DFD
```mermaid
flowchart TD
  A["Evidence Extractor"] -->|"GraphDelta"| C["CMP-06 Graph Builder"]
  C -->|"upsert stable claim keys and typed edges; retain contradiction"| X["GraphProjection"]
  X -->|"bounded result"| C
  C -->|"stage graph revision and count/digest"| D[("GraphStore")]
  D -->|"revision"| C
  C -->|"GraphRevision or DomainError"| A
```
### UML class (проектный интерфейс)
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
### UML sequence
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
  X-->>C: upsert stable claim keys and typed edges; retain contradiction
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
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + revision`; основная идентичность: `revision`. Логические PK/FK/кардинальности: GraphRevision:(tenant,rev); Node:(tenant,rev,claim); Edge FK both nodes; Ground FK claim.
- Алгоритм: check base revision and ground visibility → upsert stable claim keys and typed edges; retain contradiction → stage graph revision and count/digest.
- Расчёт: edge scope = intersection endpoints and grounds; upsert O(V+E) average key lookup. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: cross-tenant merge or orphan edge → reject; no partial publication.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `GraphRevision`, привязанный к `revision`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T03, TZ-T07; runtime NOT_RUN.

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
### UML sequence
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
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + revision + block_id`; основная идентичность: `revision`. Логические PK/FK/кардинальности: IndexRevision:(tenant,rev) FK graph rev; IndexItem:(tenant,rev,block) FK block; vector store projection.
- Алгоритм: filter blocks first and pin embedding model → embed bounded batches and stage deterministic keys → verify expected/indexed count and digest.
- Расчёт: raw vector bytes=N×D×b; measure overhead separately; expected_count=indexed_count. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: inaccessible block or count mismatch → not READY.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `IndexManifest`, привязанный к `revision`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T04, TZ-T15; runtime NOT_RUN.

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
### UML sequence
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
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + plan_id`; основная идентичность: `plan_id`. Логические PK/FK/кардинальности: Plan:(tenant,plan_id) FK KBVersion; bind policy rev, epoch and query digest.
- Алгоритм: resolve published immutable KB and current policy → select lexical/dense/hybrid/graph under allowed mode/limits → bind query digest, scope, epoch and budget.
- Расчёт: max candidates k; h≤budget.max_hops; token limit and deadline; no unrestricted fallback. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: stale KB or unsupported mode → DENIED/INVALID.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `RetrievalPlan`, привязанный к `plan_id`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T07, TZ-T15; runtime NOT_RUN.

## CMP-09 — Retriever (MVP)
**Трасса:** TZ-M07, TZ-M11, TZ-M15 → TZ-T07, TZ-T11, TZ-T12, TZ-T15; ADR-FTH-004, ADR-FTH-005, ADR-FTH-011; источники: [RAG](https://papers.nips.cc/paper_files/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html), [GRAPH](https://arxiv.org/abs/2404.16130), [ABAC](https://csrc.nist.gov/pubs/sp/800/162/upd2/final). Контракт: `CMP09Request` / `CMP09Result`.

### DFD
```mermaid
flowchart TD
  A["Retrieval Planner"] -->|"RetrievalPlan"| C["CMP-09 Retriever"]
  C -->|"search only authorized subgraph; validate nodes/edges/grounds; stable ranking"| X["SearchProjection"]
  X -->|"bounded result"| C
  C -->|"postcheck epoch and emit evidence, paths and token count"| D[("EvidenceContextStore")]
  D -->|"plan_id"| C
  C -->|"EvidenceContext or DomainError"| A
```
### UML class (проектный интерфейс)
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
### UML sequence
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
  X-->>C: search only authorized subgraph; validate nodes/edges/grounds; stable ranking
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
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + plan_id`; основная идентичность: `plan_id`. Логические PK/FK/кардинальности: Path:(tenant,plan_id,path_id) FK plan; PathStep FK graph revision nodes/edges; Evidence FK source locators.
- Алгоритм: verify plan, prefilter permitted candidates → search only authorized subgraph; validate nodes/edges/grounds; stable ranking → postcheck epoch and emit evidence, paths and token count.
- Расчёт: frontier worst-case O(sum(d^i), i=0..h); hard cap and no partial leak. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: forbidden intermediate node or stale epoch → no context.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `EvidenceContext`, привязанный к `plan_id`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T07, TZ-T11, TZ-T12, TZ-T15; runtime NOT_RUN.

## CMP-10 — Agent Workflow (MVP)
**Трасса:** TZ-M08, TZ-M11, TZ-M14, TZ-M16 → TZ-T08, TZ-T11, TZ-T14, TZ-T16; ADR-FTH-010, ADR-FTH-011; источники: [OWASP](https://genai.owasp.org/llmrisk/llm01-prompt-injection/), [NIST](https://doi.org/10.6028/NIST.AI.600-1). Контракт: `CMP10Request` / `CMP10Result`.

### DFD
```mermaid
flowchart TD
  A["API Gateway"] -->|"task + immutable config"| C["CMP-10 Agent Workflow"]
  C -->|"bounded local retrieval/inference with allowlist; checkpoint each side effect"| X["ToolGateway"]
  X -->|"bounded result"| C
  C -->|"schema validate, record draft and receipt; no authoritative release"| D[("RunStore")]
  D -->|"run_id"| C
  C -->|"DraftReport or DomainError"| A
```
### UML class (проектный интерфейс)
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
### UML sequence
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
  X-->>C: bounded local retrieval/inference with allowlist; checkpoint each side effect
  C->>P: recheck dependencies and receipt
  alt gate fails
   C-->>A: BLOCKED or REVIEW_REQUIRED
  else gate passes
   C->>D: schema validate, record draft and receipt; no authoritative release
   D-->>C: durable result or receipt
   C-->>A: DraftReport
  end
 end
```
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + run_id`; основная идентичность: `run_id`. Логические PK/FK/кардинальности: Run:(tenant,run_id) FK design manifest; Checkpoint unique(run,step); Session scoped principal/purpose.
- Алгоритм: admit run and pin model/prompt/KB/policy → bounded local retrieval/inference with allowlist; checkpoint each side effect → schema validate, record draft and receipt; no authoritative release.
- Расчёт: steps≤max_steps; tokens≤limit; wall time≤deadline; retries bounded. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: cancel/timeout/revoke → BLOCKED; no invented evidence.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `DraftReport`, привязанный к `run_id`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T08, TZ-T11, TZ-T14, TZ-T16; runtime NOT_RUN.

## CMP-11 — Prompt Designer (MVP)
**Трасса:** TZ-M09 → TZ-T09, TZ-T14; ADR-FTH-006; источники: [OWASP](https://genai.owasp.org/llmrisk/llm01-prompt-injection/), [NIST](https://doi.org/10.6028/NIST.AI.600-1). Контракт: `CMP11Request` / `CMP11Result`.

### DFD
```mermaid
flowchart TD
  A["Agent Requirement Owner"] -->|"requirement + published KB"| C["CMP-11 Prompt Designer"]
  C -->|"validate placeholders, output schema and tool policy"| X["TemplateValidator"]
  X -->|"bounded result"| C
  C -->|"digest immutable CANDIDATE; submit for independent evaluation"| D[("PromptStore")]
  D -->|"prompt_id + version"| C
  C -->|"PromptTemplateVersion or DomainError"| A
```
### UML class (проектный интерфейс)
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
### UML sequence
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
   C->>D: digest immutable CANDIDATE; submit for independent evaluation
   D-->>C: durable result or receipt
   C-->>A: PromptTemplateVersion
  end
 end
```
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + prompt_id + version`; основная идентичность: `prompt_id + version`. Логические PK/FK/кардинальности: Prompt:(tenant,prompt_id,version); refs output schema and tool policy; digest fixed.
- Алгоритм: separate approved instructions and untrusted context → validate placeholders, output schema and tool policy → digest immutable CANDIDATE; submit for independent evaluation.
- Расчёт: prompt tokens within context envelope; no test-set access; accepted rate measured by CMP13. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: unapproved tool or data as system instruction → INVALID.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `PromptTemplateVersion`, привязанный к `prompt_id + version`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T09, TZ-T14; runtime NOT_RUN.

## CMP-12 — RAG Designer (MVP)
**Трасса:** TZ-M09 → TZ-T09, TZ-T10, TZ-T15; ADR-FTH-005, ADR-FTH-006, ADR-FTH-011; источники: [RAG](https://papers.nips.cc/paper_files/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html), [GRAPH](https://arxiv.org/abs/2404.16130), [NIST](https://doi.org/10.6028/NIST.AI.600-1). Контракт: `CMP12Request` / `CMP12Result`.

### DFD
```mermaid
flowchart TD
  A["Agent Requirement Owner"] -->|"requirement + DEV corpus"| C["CMP-12 RAG Designer"]
  C -->|"compare lexical/dense/hybrid/graph under same budgets; record all runs"| X["ExperimentRunner"]
  X -->|"bounded result"| C
  C -->|"freeze candidate; hand off sealed TEST to CMP13"| D[("ProfileStore")]
  D -->|"profile_id + version"| C
  C -->|"RAGProfileVersion or DomainError"| A
```
### UML class (проектный интерфейс)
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
### UML sequence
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
  X-->>C: compare lexical/dense/hybrid/graph under same budgets; record all runs
  C->>P: recheck dependencies and receipt
  alt gate fails
   C-->>A: BLOCKED or REVIEW_REQUIRED
  else gate passes
   C->>D: freeze candidate; hand off sealed TEST to CMP13
   D-->>C: durable result or receipt
   C-->>A: RAGProfileVersion
  end
 end
```
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + profile_id + version`; основная идентичность: `profile_id + version`. Логические PK/FK/кардинальности: RAGProfile:(tenant,profile_id,version) FK KBVersion; ExperimentRun FK profile and split digest.
- Алгоритм: freeze DEV splits, criteria and candidate options → compare lexical/dense/hybrid/graph under same budgets; record all runs → freeze candidate; hand off sealed TEST to CMP13.
- Расчёт: Recall@k = |retrieved∩gold|/|gold|, macro across answerable; p95 separately. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: TEST readable by optimizer or budget mismatch → invalidate trial.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `RAGProfileVersion`, привязанный к `profile_id + version`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T09, TZ-T10, TZ-T15; runtime NOT_RUN.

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
### UML sequence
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
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + receipt_id`; основная идентичность: `receipt_id`. Логические PK/FK/кардинальности: EvaluationReceipt:(tenant,receipt_id) references candidate digest, split and criterion digests; reviewer≠author.
- Алгоритм: check reviewer mandate and separation from author → compare source bytes, locators, benchmark and critical defects → bind review receipt to exact candidate and policy.
- Расчёт: pass iff all mandatory gates pass, critical_defects=0 and reviewer independent. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: unsupported claim or self-review → REJECTED/REVIEW_REQUIRED.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `ReviewDecision`, привязанный к `receipt_id`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T05, TZ-T10, TZ-T11, TZ-T15; runtime NOT_RUN.

## CMP-14 — KB Lifecycle (MVP)
**Трасса:** TZ-M05, TZ-M12 → TZ-T05, TZ-T12; ADR-FTH-003, ADR-FTH-004, ADR-FTH-009; источники: [PROV](https://www.w3.org/TR/prov-dm/#term-Derivation), [ABAC](https://csrc.nist.gov/pubs/sp/800/162/upd2/final), [NIST](https://doi.org/10.6028/NIST.AI.600-1). Контракт: `CMP14Request` / `CMP14Result`.

### DFD
```mermaid
flowchart TD
  A["Quality Validator"] -->|"KBCandidate + ReviewDecision"| C["CMP-14 KB Lifecycle"]
  C -->|"CAS active pointer with policy epoch and receipt/outbox in one transaction"| X["PublicationRepository"]
  X -->|"bounded result"| C
  C -->|"expose only published version; revoke marks dependent reads denied"| D[("KBStore")]
  D -->|"kb_id + version"| C
  C -->|"KBVersion or DomainError"| A
```
### UML class (проектный интерфейс)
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
### UML sequence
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
   C->>D: expose only published version; revoke marks dependent reads denied
   D-->>C: durable result or receipt
   C-->>A: KBVersion
  end
 end
```
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + kb_id + version`; основная идентичность: `kb_id + version`. Логические PK/FK/кардинальности: KBVersion:(tenant,kb,version); Member FK source; ActiveKB unique(tenant,kb); Review FK receipt; revoke monotonically.
- Алгоритм: verify candidate, review and staged graph/index digests → CAS active pointer with policy epoch and receipt/outbox in one transaction → expose only published version; revoke marks dependent reads denied.
- Расчёт: publish iff digest equality ∧ reviewer approved ∧ current epoch ∧ ready projections. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: lost review/epoch mismatch → no visible publication.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `KBVersion`, привязанный к `kb_id + version`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T05, TZ-T12; runtime NOT_RUN.

## CMP-15 — Config Registry (MVP)
**Трасса:** TZ-M09, TZ-M16 → TZ-T09, TZ-T16; ADR-FTH-006, ADR-FTH-009, ADR-FTH-010; источники: [JCS](https://www.rfc-editor.org/rfc/rfc8785.html#section-3), [PROV](https://www.w3.org/TR/prov-dm/#term-Derivation), [NIST](https://doi.org/10.6028/NIST.AI.600-1). Контракт: `CMP15Request` / `CMP15Result`.

### DFD
```mermaid
flowchart TD
  A["Agent Designers"] -->|"KB + Prompt + RAG + Model + receipt"| C["CMP-15 Config Registry"]
  C -->|"check compatibility; canonicalize and hash tuple"| X["ManifestVerifier"]
  X -->|"bounded result"| C
  C -->|"store approved binding only with approval; rollback rechecks current policy"| D[("ConfigStore")]
  D -->|"agent_id + manifest_sha256"| C
  C -->|"AgentDesignManifest or DomainError"| A
```
### UML class (проектный интерфейс)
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
### UML sequence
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
  X-->>C: check compatibility; canonicalize and hash tuple
  C->>P: recheck dependencies and receipt
  alt gate fails
   C-->>A: BLOCKED or REVIEW_REQUIRED
  else gate passes
   C->>D: store approved binding only with approval; rollback rechecks current policy
   D-->>C: durable result or receipt
   C-->>A: AgentDesignManifest
  end
 end
```
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + agent_id + manifest_sha256`; основная идентичность: `agent_id + manifest_sha256`. Логические PK/FK/кардинальности: Manifest:(tenant,agent,digest) FK KB/prompt/RAG refs; Binding FK manifest + principal.
- Алгоритм: validate tuple, immutable versions and matching eval digest → check compatibility; canonicalize and hash tuple → store approved binding only with approval; rollback rechecks current policy.
- Расчёт: fingerprint = SHA256(canonical immutable tuple); approval only same digest. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: modified tuple or revoked KB → DENIED.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `AgentDesignManifest`, привязанный к `agent_id + manifest_sha256`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T09, TZ-T16; runtime NOT_RUN.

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
### UML sequence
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
  C->>X: derive service identity from trusted context; check expiry/scope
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
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + agent_id + principal_id`; основная идентичность: `agent_id + kb_id + kb_version`. Логические PK/FK/кардинальности: Binding:(tenant,agent,principal,kb,version) FK KB + principal; access receipt FK binding.
- Алгоритм: derive service identity from trusted context; check expiry/scope → call CMP08/09 with bound KB and budgets → recheck current epoch and emit filtered response with receipt.
- Расчёт: allowed = current policy ∩ binding ∩ all grounds; expires_at > now. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: cross-agent or expired binding → DENIED without metadata.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `ScopedRetrievalResponse`, привязанный к `agent_id + kb_id + kb_version`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T06, TZ-T12; runtime NOT_RUN.

## CMP-17 — Audit Telemetry (MVP)
**Трасса:** TZ-M13 → TZ-T13; ADR-FTH-004, ADR-FTH-009; источники: [PROV](https://www.w3.org/TR/prov-dm/#term-Derivation), [NIST](https://doi.org/10.6028/NIST.AI.600-1). Контракт: `CMP17Request` / `CMP17Result`.

### DFD
```mermaid
flowchart TD
  A["All protected components"] -->|"AuditEvent"| C["CMP-17 Audit Telemetry"]
  C -->|"dedup event_id+digest; persist durable append"| X["AppendOnlySink"]
  X -->|"bounded result"| C
  C -->|"return trace-correlated receipt only after durability"| D[("AuditStore")]
  D -->|"event_id"| C
  C -->|"AuditReceipt or DomainError"| A
```
### UML class (проектный интерфейс)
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
### UML sequence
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
  X-->>C: dedup event_id+digest; persist durable append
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
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + event_id`; основная идентичность: `event_id`. Логические PK/FK/кардинальности: AuditEvent:(tenant,event_id); AuditReceipt:(tenant,audit_id) FK event; trace index.
- Алгоритм: validate metadata allowlist and omit content/secrets → dedup event_id+digest; persist durable append → return trace-correlated receipt only after durability.
- Расчёт: storage ≈ events/day×mean bytes×retention days; measure replication overhead. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: sink failure blocks protected output; mismatch CONFLICT.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `AuditReceipt`, привязанный к `event_id`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T13; runtime NOT_RUN.

## CMP-18 — Provenance (MVP)
**Трасса:** TZ-M13 → TZ-T13; ADR-FTH-002, ADR-FTH-009; источники: [PROV](https://www.w3.org/TR/prov-dm/#term-Derivation), [JCS](https://www.rfc-editor.org/rfc/rfc8785.html#section-3), [BAGIT](https://www.rfc-editor.org/rfc/rfc8493.html). Контракт: `CMP18Request` / `CMP18Result`.

### DFD
```mermaid
flowchart TD
  A["Build or Source Owner"] -->|"artifact + build metadata"| C["CMP-18 Provenance"]
  C -->|"hash artifact and dependencies; bind SBOM/model/license metadata"| X["ManifestSigner"]
  X -->|"bounded result"| C
  C -->|"verify signature at release; record manifest and receipt"| D[("ProvenanceStore")]
  D -->|"artifact_id + artifact_sha256"| C
  C -->|"ProvenanceManifest or DomainError"| A
```
### UML class (проектный интерфейс)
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
### UML sequence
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
  X-->>C: hash artifact and dependencies; bind SBOM/model/license metadata
  C->>P: recheck dependencies and receipt
  alt gate fails
   C-->>A: BLOCKED or REVIEW_REQUIRED
  else gate passes
   C->>D: verify signature at release; record manifest and receipt
   D-->>C: durable result or receipt
   C-->>A: ProvenanceManifest
  end
 end
```
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + artifact_id + artifact_sha256`; основная идентичность: `artifact_id + artifact_sha256`. Логические PK/FK/кардинальности: Artifact:(tenant,artifact_id,digest); Provenance FK artifact plus build revision; signature verification record.
- Алгоритм: validate authorized builder and immutable artifact input → hash artifact and dependencies; bind SBOM/model/license metadata → verify signature at release; record manifest and receipt.
- Расчёт: SHA256 over stable bytes; canonical manifest digest independent of storage path. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: tampered build or unknown signer → no release.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `ProvenanceManifest`, привязанный к `artifact_id + artifact_sha256`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту TZ-T13; runtime NOT_RUN.

## CMP-19 — Profile Factory (FULL)
**Трасса:** SYS-G13, SYS-G18, SYS-G16, SYS-G22 → FULL-T19; ADR-FTH-006, ADR-FTH-008; источники: [PROV](https://www.w3.org/TR/prov-dm/#term-Derivation), [NIST](https://doi.org/10.6028/NIST.AI.600-1). Контракт: `CMP19Request` / `CMP19Result`.

### DFD
```mermaid
flowchart TD
  A["Profile Owner"] -->|"ProfileRequest"| C["CMP-19 Profile Factory"]
  C -->|"assemble traceable methods, limits and independent review"| X["MethodReviewer"]
  X -->|"bounded result"| C
  C -->|"issue CANDIDATE or REVIEW_REQUIRED; never claim competence from model text"| D[("MethodStore")]
  D -->|"profile_id + version"| C
  C -->|"MethodPackage or DomainError"| A
```
### UML class (проектный интерфейс)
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
### UML sequence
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
   C->>D: issue CANDIDATE or REVIEW_REQUIRED; never claim competence from model text
   D-->>C: durable result or receipt
   C-->>A: MethodPackage
  end
 end
```
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + profile_id + version`; основная идентичность: `profile_id + version`. Логические PK/FK/кардинальности: Profile:(tenant,profile_id,version); Method:(tenant,method_id,version) FK source; ProfileMethod M:N; Review FK digest.
- Алгоритм: verify owner, source rights and competency criteria → assemble traceable methods, limits and independent review → issue CANDIDATE or REVIEW_REQUIRED; never claim competence from model text.
- Расчёт: coverage = evidenced required competencies / required competencies; gap stays open. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: missing source or reviewer conflict → REVIEW_REQUIRED.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `MethodPackage`, привязанный к `profile_id + version`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту FULL-T19; runtime NOT_RUN.

## CMP-20 — Expert Lab (FULL)
**Трасса:** SYS-G09, SYS-G10, SYS-G11, SYS-G12, SYS-G16, SYS-G22 → FULL-T20; ADR-FTH-006, ADR-FTH-008; источники: [PROV](https://www.w3.org/TR/prov-dm/#term-Derivation), [NIST](https://doi.org/10.6028/NIST.AI.600-1). Контракт: `CMP20Request` / `CMP20Result`.

### DFD
```mermaid
flowchart TD
  A["Research Owner"] -->|"ExpertLabRequest"| C["CMP-20 Expert Lab"]
  C -->|"collect separate opinions before aggregation; preserve dissent"| X["IndependentExperts"]
  X -->|"bounded result"| C
  C -->|"record opinion hashes, conflicts and separate review"| D[("OpinionStore")]
  D -->|"experiment_id"| C
  C -->|"ExpertLabResult or DomainError"| A
```
### UML class (проектный интерфейс)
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
### UML sequence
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
  C->>X: freeze hypotheses, context and authorized evidence; verify mandates
  X-->>C: collect separate opinions before aggregation; preserve dissent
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
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + experiment_id`; основная идентичность: `experiment_id`. Логические PK/FK/кардинальности: Experiment:(tenant,experiment_id); Opinion:(tenant,experiment_id,expert_id,hypothesis_id); Mandate FK reviewer; Evidence FK source.
- Алгоритм: freeze hypotheses, context and authorized evidence; verify mandates → collect separate opinions before aggregation; preserve dissent → record opinion hashes, conflicts and separate review.
- Расчёт: agreement = agreeing independent opinions / valid opinions; no consensus substituted for truth. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: missing mandate or common author masquerading as independent → BLOCKED.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `ExpertLabResult`, привязанный к `experiment_id`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту FULL-T20; runtime NOT_RUN.

## CMP-21 — Backtesting (FULL)
**Трасса:** SYS-G14, SYS-G20 → FULL-T21; ADR-FTH-006, ADR-FTH-011; источники: [TIME](https://otexts.com/fpp3/toolbox.html), [NIST](https://doi.org/10.6028/NIST.AI.600-1). Контракт: `CMP21Request` / `CMP21Result`.

### DFD
```mermaid
flowchart TD
  A["Research Owner"] -->|"BacktestRequest"| C["CMP-21 Backtesting"]
  C -->|"rolling-origin train only earlier known records; score later observed truth"| X["TemporalEvaluator"]
  X -->|"bounded result"| C
  C -->|"record predictions, split, baseline metrics and uncertainty"| D[("ExperimentStore")]
  D -->|"run_id"| C
  C -->|"BacktestResult or DomainError"| A
```
### UML class (проектный интерфейс)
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
### UML sequence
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
  X-->>C: rolling-origin train only earlier known records; score later observed truth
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
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + run_id`; основная идентичность: `run_id`. Логические PK/FK/кардинальности: DatasetVersion:(tenant,dataset_id,digest); Split FK dataset; Forecast FK run+origin; Observation FK dataset + timestamp; Metric FK run.
- Алгоритм: freeze dataset, cutoff, horizon, algorithm and baseline → rolling-origin train only earlier known records; score later observed truth → record predictions, split, baseline metrics and uncertainty.
- Расчёт: MAE=sum(|y−ŷ|)/n; compare to naive baseline same origins; n=0 undefined. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: future availability or TEST tuning → INVALID; missing truth → UNKNOWN.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `BacktestResult`, привязанный к `run_id`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту FULL-T21; runtime NOT_RUN.

## CMP-22 — Knowledge Export (FULL)
**Трасса:** SYS-G15, SYS-G17, SYS-G19, SYS-G22 → FULL-T22; ADR-FTH-003, ADR-FTH-004, ADR-FTH-009; источники: [BAGIT](https://www.rfc-editor.org/rfc/rfc8493.html), [PROV](https://www.w3.org/TR/prov-dm/#term-Derivation), [ABAC](https://csrc.nist.gov/pubs/sp/800/162/upd2/final), [JCS](https://www.rfc-editor.org/rfc/rfc8785.html#section-3). Контракт: `CMP22Request` / `CMP22Result`.

### DFD
```mermaid
flowchart TD
  A["Authorized Package Owner"] -->|"ExportRequest"| C["CMP-22 Knowledge Export"]
  C -->|"allowlist files; manifest digests; scope minimization; sign exact payload"| X["PackageBuilder"]
  X -->|"bounded result"| C
  C -->|"recheck epoch; record delivery receipt, destination and expiry"| D[("ExportStore")]
  D -->|"package_id"| C
  C -->|"ExportResult or DomainError"| A
```
### UML class (проектный интерфейс)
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
### UML sequence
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
  X-->>C: allowlist files; manifest digests; scope minimization; sign exact payload
  C->>P: recheck dependencies and receipt
  alt gate fails
   C-->>A: BLOCKED or REVIEW_REQUIRED
  else gate passes
   C->>D: recheck epoch; record delivery receipt, destination and expiry
   D-->>C: durable result or receipt
   C-->>A: ExportResult
  end
 end
```
### Информационная модель, алгоритм и оракул
- Раздел и локатор: `tenant_id + package_id`; основная идентичность: `package_id`. Логические PK/FK/кардинальности: Export:(tenant,package_id) FK manifest; ExportMember FK artifact+digest; DeliveryReceipt FK package; external copies not revocable by API.
- Алгоритм: check separate export mandate and license for all dependencies → allowlist files; manifest digests; scope minimization; sign exact payload → recheck epoch; record delivery receipt, destination and expiry.
- Расчёт: package bytes=sum allowed payload bytes+metadata; verify each digest; permit only intersection of all rights. Численные пороги — из ТЗ либо требуют отдельного измерения; это не замер.
- Отрицательный oracle: revoked scope, disallowed license or digest mismatch → BLOCKED; no raw graph export.
- Положительный oracle: при валидном входе, текущем мандате и успешной обязательной квитанции возвращается `ExportResult`, привязанный к `package_id`; при повторе не допускаются дубли с изменённым digest. Проверить фактические результаты и отсутствие побочных эффектов по тесту FULL-T22; runtime NOT_RUN.


## Сводные ER-диаграммы (логическая кардинальность)
Во всех связях ключ включает tenant_id; если указан version/revision, FK включает именно его. Никаких ссылок на «latest». Для объектов в graph/vector физические FK обеспечиваются проверкой перед записью и reconciler, не предположением о SQL-поддержке. Составные ключи и уникальность — в 22 индивидуальных карточках выше.
### ER-01: API/IAM/Intake/Parsing (CMP-01–04)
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
### ER-02: Evidence/Graph/Index (CMP-05–07)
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
### ER-03: Retrieval/Agent/Knowledge API (CMP-08–10,16)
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
### ER-04: Designer/QA/KB/Config (CMP-11–15)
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
### ER-05: Audit/Provenance (CMP-17–18)
```mermaid
erDiagram
 AUDIT_EVENT ||--o| AUDIT_RECEIPT : persists
 ARTIFACT ||--o{ PROVENANCE : traces
 BUILD_REVISION ||--o{ PROVENANCE : generates
 PROVENANCE ||--o{ SIGNATURE_CHECK : verifies
```
### ER-06: Profiles/Experts/Forecast (CMP-19–21, FULL)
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
### ER-07: Controlled export (CMP-22, FULL)
```mermaid
erDiagram
 DESIGN_MANIFEST ||--o{ EXPORT_PACKAGE : derives
 EXPORT_PACKAGE ||--|{ EXPORT_MEMBER : includes
 ARTIFACT ||--o{ EXPORT_MEMBER : exact_digest
 EXPORT_PACKAGE ||--o{ DELIVERY_RECEIPT : delivered_with
```

## FULL: отдельные проектные обязательства и ПМИ (не входят в MVP)
Утверждение владельцем проектного направления не активирует FULL и не переносит его приёмку в TZ-T01–16. Контракты [alina-full-ports.json](contracts/alina-full-ports.json) используют те же ServerContext и DomainError, но не публичные endpoints. `BacktestRequest` предназначен только для изолированного evaluator; predictor получает train и origin, **никогда** test values, split labels или будущие атрибуты. Вызов провайдера LLM не может создавать reviewer identity. Для CMP-02/17 внутренний trust bootstrap — независимый доверенный policy evaluation и durable sink; не рекурсивный вызов самого порта. Общие картинки уточняются конкретными ADR и транзакциями при реализации.
| ID | Требование / функция | Положительный сценарий и критерий | Отрицательная проверка и oracle |
|---|---|---|---|
| FULL-T19 | SYS-G13/G18/G16/G22: versioned profile with exact method sources and independent approval | required c1,c2, approved source m1,m2; gap=0; CANDIDATE with digest; отдельное согласование не меняет исходный digest | remove c2 → explicit missing_competency_ids; duplicate method → INVALID; missing reviewer approval → never QUALIFIED |
| FULL-T20 | SYS-G09/G10/G11/G12/G16/G22: freeze context and independently evaluate alternatives | два независимых мандата A/B, один context hash, отдельные SUPPORT/REFUTE; обе позиции сохраняются | shared independence group, author=self, expired mandate → BLOCKED; нет evidence для вывода → UNKNOWN |
| FULL-T21 | SYS-G14/G20: temporal backtest, freeze algorithm and benchmark | train observed before origin, test later; predictions 3, baseline 0, actual 4 → MAE=1, baseline=4; store all runs with split | event before origin but available later → INVALID; train/test overlap or predictor sees TEST → run invalid; n=0 no metric |
| FULL-T22 | SYS-G15/G17/G19/G22: explicit export mandate for all dependencies | allowlisted public artifact, permitted recipient, current review and policy; exact hash and signature, receipt; package contains only permitted payload | ../path, drive letter, collision, unknown license, expanded scope, stale epoch, tamper or no signature → BLOCKED; external copies cannot be recalled |
Структурные fixtures и чистые функции: [tests](../../tests/architecture/test_full_design_models.py), [oracle](../../tools/architecture/validate_full_oracles.py). Они проверяют форму и отдельные предикаты, не физическую изоляцию, цифровую подпись, identity provider, sandbox или реальную независимую приёмку. Фактический положительный/отрицательный runtime-протокол: NOT_RUN.
