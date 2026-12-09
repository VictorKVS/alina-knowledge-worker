# ALINA — CMP-11 Prompt Engineering: внутренние контракты v0.1

DESIGN_REVIEW_REQUIRED. Альбом v0.4 ALG01–09; TZ-M09 → TZ-T09/T14; ADR-FTH-006. Не новые HTTP endpoints. CandidatePromptResult — сужение CMP11Result, не изменение внешнего DTO.

## DFD

```mermaid
flowchart TD
 B1["11.01 authorizeRequirement"]
 B2["11.02 composeTemplate"]
 B3["11.03 typeSlots"]
 B4["11.04 bindContracts"]
 B5["11.05 checkSecurity"]
 B6["11.06 checkBudget"]
 B7["11.07 selectOnDev"]
 B8["11.08 validateEditor"]
 B9["11.09 commitCandidate"]
 B1 --> B2
 B2 --> B3
 B3 --> B4
 B4 --> B5
 B5 --> B6
 B6 --> B7
 B7 --> B8
 B8 --> B9
 B9 --> G["CMP-13 Quality Validator"]
 B9 --> A["CMP-17 Audit"]
```

Отказ прекращает разрешающий маршрут. Изменённый шаблон возвращается на проверки 11.03–07.

| Блок | Метод | Вход | Выход | Получатель |
|---|---|---|---|---|
| 11.01 | `authorizeRequirement` | `CMP11Request` | `AuthorizedRequirement` | 11.02 |
| 11.02 | `composeTemplate` | `AuthorizedRequirement` | `TemplateCandidate` | 11.03 |
| 11.03 | `typeSlots` | `TemplateCandidate` | `TypedTemplate` | 11.04 |
| 11.04 | `bindContracts` | `TypedTemplate` | `ContractBoundTemplate` | 11.05 |
| 11.05 | `checkSecurity` | `ContractBoundTemplate` | `SecurityCheckedTemplate` | 11.06 |
| 11.06 | `checkBudget` | `SecurityCheckedTemplate` | `BudgetedTemplate` | 11.07 |
| 11.07 | `selectOnDev` | `BudgetedTemplate` | `SelectedCandidate` | 11.08 |
| 11.08 | `validateEditor` | `SelectedCandidate` | `EditorCheckedCandidate` | 11.09 |
| 11.09 | `commitCandidate` | `EditorCheckedCandidate` | `CandidatePromptResult` | CMP-13 / CMP-17 |

## Инварианты и оракулы

### 11.01 — authorizeRequirement

Проверить CMP-02, мандат проектирования, версию требования и KB; digest из авторитетного реестра, не из клиентского текста.

### 11.02 — composeTemplate

Версионированная библиотека, доверенные system rules отдельно от task/data; AST без исполняемого кода.

### 11.03 — typeSlots

Ограниченная грамматика, уникальные имена, типы и длины; запрет eval, include, произвольных выражений и повторного разбора подставленных данных.

### 11.04 — bindContracts

Закрепить schema и tool policy по digest, локальные refs; инструменты только пересечение мандата и allowlist, не из prompt.

### 11.05 — checkSecurity

Статические проверки и adversarial DEV fixtures; неизвестный результат не PASS; недоверенные данные не получают роль system/tool.

### 11.06 — checkBudget

Pinned tokenizer/model; worst-case токены полного сериализованного сообщения с overhead и резервом вывода; не усекать silently.

### 11.07 — selectOnDev

Сравнение альтернатив на изолированном DEV, заранее фиксированные критерии качества/ресурсов; независимый TEST не использовать.

### 11.08 — validateEditor

Серверная проверка preview, CAS revision token; изменение template требует повторной проверки 11.03–07; пользовательский редактор не выдаёт APPROVED.

### 11.09 — commitCandidate

Неизменяемая версия CANDIDATE, текущий epoch, durable receipt и аудит; независимая оценка CMP-13, не самоутверждение.

## Информационное обеспечение и обоснование

Словарь: [cmp11-blocks.schema.json](cmp11-blocks.schema.json). Все поля обязательны, посторонние запрещены. Handles локальны. Версии требования, библиотеки, грамматики, модели и политики фиксируются на попытку; численные пределы OPEN. Бюджет: system_tokens + task_max + context_max + overhead_tokens + output_reserve ≤ model_window; верхняя оценка требует проверки фактической сериализации токенизатором. Типизированная AST вместо произвольного шаблонизатора уменьшает поверхность исполнения; разделение ролей не гарантирует устойчивость к prompt injection. Источники для проектирования: Chip Huyen, AI Engineering (O'Reilly, 2025), разделы prompt engineering и evaluation; OWASP LLM01:2025 Prompt Injection; RFC 8785, Rundgren/Jordan/Erdtman. DEV выбирает кандидата, независимый TEST оценивает замороженную версию. Альтернатива оптимизации непосредственно на TEST отклонена из-за утечки оценочного набора. Порог безопасности, грамматика, renderer, выбор метрик и точная транзакционная связка OPEN. JSON Schema не доказывает безопасность рендера, сумму бюджетов, реальную оценку, соответствие digest либо факт commit. Runtime/CI и графическая экспертиза ГОСТ 19.701-90 OPEN.
