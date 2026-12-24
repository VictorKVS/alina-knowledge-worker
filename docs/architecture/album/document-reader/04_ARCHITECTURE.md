# ARCH — проект архитектуры Document Reader

24.12.2026 · PROPOSED · не смена утверждённого стека. Вход: [SA](03_SYSTEM_ANALYSIS.md), [SA-08](../SA-08_ARCHITECT_HANDOFF.md), [BP](01_BUSINESS_PROCESS.md). Все узлы соотносятся с паспортами DR-01…18.

## C4-подобное компонентное представление (target)
```mermaid
flowchart TB
  U["Локальный пользователь"] --> UI["Reader UI/API · DR-13"]
  subgraph CONTROL["Host control plane"]
    P["PEP + job registry · DR-01"]
    I["Immutable intake · DR-02"]
    V["Format security gate · DR-03"]
    S["SourcePassport · DR-04"]
    R["Capability planner · DR-05"]
    Q["Canonicalize and verify · DR-10–12"]
    X["Receipt and preview · DR-13"]
  end
  UI --> P --> I --> V --> S --> R
  subgraph WORKER["Ограниченный worker plane (no egress — целевое ограничение)"]
    T["TXT · DR-06"]
    PDF["PDF · DR-07"]
    DOC["DOCX · DR-08"]
    OCR["OCR · DR-09"]
    EXT["Доп. форматы · DR-15 (P1)"]
    MEDIA["Аудио/видео · DR-18 (P2)"]
    PDF --> OCR
  end
  R --> T & PDF & DOC & EXT & MEDIA
  T & PDF & DOC & OCR & EXT & MEDIA --> Q --> X --> UI
  I --> O[("Immutable objects")]
  Q --> D[("Registry + representations")]
  X --> D
  P --> POL[("ACL / policy")]
  X --> POL
  X --> G["Authorized downstream gate"]
  G --> TR["DR-14 перевод (P1)"]
  G --> VI["DR-16 vision (P1)"]
  G --> KB["BP-01.07 semantic analysis / GraphRAG (отдельно)"]
  WEB["DR-17 web acquisition (P2)"] --> I
```

**Компоненты логические, не 18 микросервисов.** На первом этапе локальный Python control plane + изолированный subprocess/worker с контролем дерева процессов; P0 не зависит от Ollama или Postgres/Neo4j/Qdrant. В существующем продукте SQLite/FTS; предлагается повторно использовать SQLite для single-user job registry и отдельный object spool, не мигрировать автоматически данные и не смешивать scopes. Для корпоративной конфигурации — отдельное проектирование ACL, storage, backup, egress и сервисной изоляции. Worker isolation (ограничение OS/контейнера, запрет сети, ограниченная файловая видимость, непривилегированный пользователь) проектируется и тестируется; обычный subprocess сам по себе границей безопасности не является. Windows и Linux проверяются отдельно.

## Sequence (основной успешный и отказные маршруты)
```mermaid
sequenceDiagram
    participant U as Пользователь
    participant I as Intake/PEP
    participant O as Immutable store
    participant R as Planner
    participant W as Worker
    participant Q as Quality gate
    participant D as Registry
    U->>I: ReadRequest + bounded stream
    I->>I: verify principal, scope, quota
    alt denied
        I-->>U: BLOCKED, safe error
    else authorized
        I->>O: stream + SHA + commit
        O-->>I: IntakeReceipt
        I->>R: descriptor + passport + policy
        R->>W: read-only snapshot + approved plan
        loop each expected unit
            W->>W: parse; OCR permitted regions if needed
            W-->>Q: unit result and locator or defect
        end
        Q->>Q: coverage, provenance, fail-closed gate
        Q->>D: transaction, report, receipt
        D-->>Q: committed version
        U->>I: preview / export
        I->>I: recheck current ACL
        alt revoked or forbidden
            I-->>U: safe denial
        else approved current scope
            I-->>U: READY or clearly marked REVIEW draft
        end
    end
```

## Лимиты первого пилота (не SLA; подлежат измерению)
| Ограничение | Предлагаемое стартовое значение |
|---|---|
| Вход | 50 MiB; 1 документ/активный worker; не загружать всё в RAM |
| Контейнер | 200 MiB суммарно распакованных bytes, 10 000 entries, коэффициент распаковки ≤100 (проверять фактическое потребление, не только ZIP headers), запрет архивной рекурсии; объяснить легитимные исключения |
| PDF | 500 страниц/пилот; превышение explicit REVIEW/BLOCKED по profile; никакого silent truncation |
| OCR | ≤16 MP/region, ≤60 s на OCR единицу; временный output с квотой |
| Worker | ≤2 GiB RSS target, 300 s/job; kill-tree, cleanup; enforceability на каждой платформе проверить |
| Text/output | ≤5 млн символов/representation; сверх — явный partial и no READY |
| Preview | порции ≤100 blocks / ≤1 MiB JSON; recheck ACL каждой выдачи |
| Attempts | 1 основной + максимум 1 разрешённый fallback в общем бюджете; новый RUN после terminal |
 
Алгоритм выбора: сначала ACL и ограничения, потом registry/qualification, затем качество и стоимость. Никакой оптимизации риска через один общий score. Не вводить LLM для TXT/PDF, если парсер достаточен; Docling/Tesseract challenger, а не установка по умолчанию. [Решения по блокам](06_DECISIONS.md).

## Threat register (дополнение существующей SA-05)
| Риск | Компонент / механизм | Тест |
|---|---|---|
| Подмена scope, подтверждённая чужая роль | DR-01/13 server principal, авторизация всех производных | DR-T01B, DR-T13B |
| Подмена байтов / TOCTOU | DR-02 immutable snapshot/hash | DR-T02A/B |
| Документ с активным содержимым, ZIP/XML bomb, traversal | DR-03/08/15 passive parser, quotas, sandbox | DR-T03B, DR-T08B, DR-T15B |
| Сбой/DoS, зависание OCR, гонки jobs | DR-05/07/09 hard budgets, worker identity, no shared temp | DR-T05B, DR-T07B, DR-T09B |
| Невидимый пропуск и ложный READY | DR-10/11/12 coverage and quality | DR-T10A, DR-T11B, DR-T12A |
| In-document instructions, XSS, prompt injection | DR-13/14/16 untrusted text, escaped UI, no tool authority | DR-T13B, DR-T14B, DR-T16B |
| SSRF/утечка наружу | DR-17 separate fetcher + policy, P0 worker no egress | DR-T17B (P2), P0 negative network case |
| Ошибка хранилища и/или отзыв доступа | DR-13 receipt/recheck; audit safe metadata | DR-T13A/B |
 
Цели ИБ не доказаны: нужны sandbox verification, negative tests, демонстрация на конкретных целевых конфигурациях. Секреты и реальные документы в публичном repo запрещены.
