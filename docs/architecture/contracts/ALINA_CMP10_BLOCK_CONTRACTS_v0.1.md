# ALINA — CMP-10 Agent Workflow: внутренние контракты v0.1

DESIGN_REVIEW_REQUIRED. Альбом v0.4 ALG01–10; TZ-M08/M11/M14/M16 → TZ-T08/T11/T14/T16; ADR-FTH-010/011. Не новые HTTP endpoints.

## DFD

```mermaid
flowchart TD
 B1["10.01 authorizeRun"]
 B2["10.02 pinManifest"]
 B3["10.03 scopeMemory"]
 B4["10.04 planRun"]
 B5["10.05 executeTools"]
 B6["10.06 buildPrompt"]
 B7["10.07 inferLocally"]
 B8["10.08 validateDraft"]
 B9["10.09 resolveReview"]
 B10["10.10 commitDraft"]
 B1 --> B2
 B2 --> B3
 B3 --> B4
 B4 --> B5
 B5 --> B6
 B6 --> B7
 B7 --> B8
 B8 --> B9
 B9 --> B10
 B10 --> G["CMP-01 Gateway"]
 B10 --> A["CMP-17 Audit"]
```

Отказ на любом шаге прекращает разрешающий маршрут. Повтор допускается только контроллером с сохранением счётчиков и проверкой полномочий; точная таблица переходов и механика retry остаются ADR OPEN.

| Блок | Метод | Вход | Выход | Получатель |
|---|---|---|---|---|
| 10.01 | `authorizeRun` | `CMP10Request` | `AuthorizedRun` | 10.02 |
| 10.02 | `pinManifest` | `AuthorizedRun` | `PinnedRun` | 10.03 |
| 10.03 | `scopeMemory` | `PinnedRun` | `ScopedMemory` | 10.04 |
| 10.04 | `planRun` | `ScopedMemory` | `ExecutableRun` | 10.05 |
| 10.05 | `executeTools` | `ExecutableRun` | `RetrievedContext` | 10.06 |
| 10.06 | `buildPrompt` | `RetrievedContext` | `BoundedPrompt` | 10.07 |
| 10.07 | `inferLocally` | `BoundedPrompt` | `DraftProposals` | 10.08 |
| 10.08 | `validateDraft` | `DraftProposals` | `ValidatedDraft` | 10.09 |
| 10.09 | `resolveReview` | `ValidatedDraft` | `ReviewDisposition` | 10.10 |
| 10.10 | `commitDraft` | `ReviewDisposition` | `CMP10Result` | CMP-01 / CMP-17 |

## Инварианты и оракулы

### 10.01 — authorizeRun

Проверить CMP-02 и актуальный AgentBinding, цель, субъект, tenant, срок и scope; не принимать config как доказательство допуска.

### 10.02 — pinManifest

Авторитетный APPROVED manifest CMP-15, PUBLISHED KB, APPROVED prompt/RAG и оценочная квитанция CMP-13; сверить digest и все зависимости; отсутствие → BLOCKED.

### 10.03 — scopeMemory

Разрешить память через SessionStore по tenant/principal/purpose/scope/TTL/digest; только UNVERIFIED_CONTEXT, не доказательство; не переносить между сессиями.

### 10.04 — planRun

Ограниченный автомат, immutable workflow revision, монотонный deadline, максимум 10 попыток tool и 2 retry; счётчики не сбрасываются.

### 10.05 — executeTools

Allowlist и CMP-02 до каждого вызова; аргументы строго типизированы, operation key; CMP-08/09, recheck receipt; считать и неудачные попытки.

### 10.06 — buildPrompt

Pinned template, отделить инструкции от недоверенного текста и памяти; разрешить evidence из canonical store; полный input/output budget, не давать данным управление инструментами.

### 10.07 — inferLocally

Локальная LLM без egress/tools, constrained decoding; ограничить output tokens, deadline и причины остановки; частичный ответ не считать полным.

### 10.08 — validateDraft

Строгий ReportClaim, exact source/locator/digest и ACL; OBSERVATION/INTERPRETATION требуют оснований; UNKNOWN при отсутствии; семантическая проверка и review, не повышать статус автоматически.

### 10.09 — resolveReview

Человек только с действующим мандатом; отмена/отзыв/истечение прекращают разрешающий путь; READY_DRAFT не публикация, неизвестность → REVIEW_REQUIRED.

### 10.10 — commitDraft

Durable run/audit receipt и authoritative epoch fence; повторная проверка зависимостей; BLOCKED/CANCELLED не раскрывают claims при потере доступа; идемпотентность и reconciliation.

## Информационное обеспечение и обоснование

Словарь: [cmp10-blocks.schema.json](cmp10-blocks.schema.json). Все поля обязательны, посторонние запрещены. Handles локальны, не сетевые токены. Состояние run, счётчики, контекст — оперативные переменные; manifest/profile/deadline фиксируются на попытку. Лимиты tool 10, retry 2 из канонического контракта; предел шагов и токенов модели OPEN. Для контекста модели input_tokens + max_output_tokens ≤ model_context_limit с учётом служебных токенов. Конечный автомат предпочтительнее неограниченного цикла агента: контролируемые переходы и остановка. Архитектурное основание для сравнения — работа Shunyu Yao et al., ReAct: Synergizing Reasoning and Acting in Language Models (ICLR 2023), кандидат для сравнения с детерминированным workflow. OWASP LLM01:2025 Prompt Injection — недоверенный контент не получает полномочий; раздельные инструкции и данные сами по себе не гарантия защиты. Конкретный оркестратор, атомарность счётчиков/commit, токенизатор и review policy OPEN. JSON Schema проверяет форму, не полномочия, связность доказательств, конечность автомата или реальный commit. Runtime/CI и графическая экспертиза ГОСТ 19.701-90 OPEN.
