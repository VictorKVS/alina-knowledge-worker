# 00 — План и методология разработки FATHER / ALINA
Версия 1.0 | 08.12.2026 | Принято владельцем как внутренний регламент; независимая экспертиза открыта. Универсальный шаблон будущих проектов. Для нового проекта заполнить название, владельца, scope, ограничения, нормативную применимость и критерии приёмки. ALINA: локальный MVP security.regulation, FULL отдельно, 8 BLK / 22 CMP. Не считать наличие документа квалификацией.

## 1. Производственный процесс
```mermaid
flowchart TD
 A[Обследование и концепция] --> B[BRD BPMN DMN]
 B --> C[SRS и ТЗ]
 C --> D[Источники и альтернативы]
 D --> E[Расчёты и критерии]
 E --> F[ADR]
 F --> G[HLD и согласованные схемы]
 G --> H[LLD и функциональные описания]
 H --> I[API и контракты]
 H --> J[Алгоритмы и источники]
 I --> K[ПМИ и независимые тесты]
 J --> K
 K --> L[Код FATHER CODEX]
 L --> M[Испытания и ревью]
 M --> N[Квалификация и выпуск]
 N --> O[Эксплуатация]
 G -->|Выявлено противоречие| F
```
Итерационный V-model: требования и независимые oracle до реализации. Предварительные схемы и API участвуют в выборе ADR; ADR ведутся непрерывно, не задним числом. ИБ, DevSecOps, RTM и управление изменениями сквозные. Не переписывать существующие материалы без анализа.

## 2. Ведомость логических томов
| Том | Название | Состав |
|---|---|---|
|00|План и ведомость|Регламент, версии, комплектность, статусы|
|01|Обследование и концепция|Задачи, аналоги, границы, ограничения|
|02|Бизнес-анализ|BRD, BPMN, DMN, AS-IS/TO-BE|
|03|Системный анализ|SRS, сценарии, NFR, требования|
|04|Техническое задание|Согласованные требования и приёмка|
|05|Архитектурные решения|Источники, альтернативы, расчёты, ADR|
|06|Архитектурный проект|HLD, C4, IDEF0, DFD, deployment|
|07|Детальный технический проект|LLD, паспорта CMP и внутренних блоков, UML|
|08|Информационное обеспечение|ERD, graph schema, типы и версии|
|09|Интеграционное обеспечение|API, OpenAPI, события, Keycloak|
|10|Информационная безопасность|Модель угроз, IAM, ACL, нормативная применимость|
|11|Алгоритмическое обеспечение|Математика, алгоритмы, паттерны, источники|
|12|Программное обеспечение|Код, описание программ, CI/CD, DevSecOps|
|13|Испытания и квалификация|ПМИ, тесты, протоколы, evidence|
|14|Эксплуатация и развитие|Развёртывание, администрирование, TCO, масштабирование|
Тома логические: ссылки на существующие канонические файлы, без дублирования. Реестр комплектности: CMP/внутренний ID, позиция, путь, версия, статус, дефект, владелец, следующее действие. Полная инвентаризация OPEN.

## 3. Шаблон ADR
1 паспорт ID/версия/статус; 2 задача; 3 история; 4 BR/SYS/NFR; 5 ограничения; 6 исследование аналогов; 7 первоисточники с точными локаторами; 8 альтернативы (baseline и конкурентная); 9 предварительные схемы и контракты; 10 критерии; 11 расчёты с размерностями и допущениями; 12 сравнение и риски; 13 выбор и причины; 14 последствия; 15 критерии приёмки; 16 условия пересмотра; 17 согласование; 18 история. Для простых решений компактная форма, N/A обосновать. Не выдумывать веса, результаты, цитаты. Разделять измерения и допущения.

## 4. Архитектурные представления
IDEF0 A-0/A0/An — функции и ICOM; BPMN — процессы; DMN — решения; C4 L1/L2/L3 — контекст, контейнеры, компоненты; DFD и trust boundaries — потоки и зоны; ERD/Graph Schema — данные; UML Component/Sequence/State/Class — модули, взаимодействия, состояния и интерфейсы; Deployment/Network — размещение и сети; DevSecOps — сборка и выпуск. Каждая стрелка: ID, producer, consumer, тип/состав данных, контракт, права. Баланс декомпозиции и семантическое ревью. Mermaid не заменяет формальную нотацию. Схемы по применимости, не все 18 на каждый модуль.

## 5. Комплект каждого блока (25 позиций)
01 ID/имя; 02 назначение; 03 BR; 04 SYS; 05 IDEF0 context; 06 декомпозиция; 07 DFD; 08 входы; 09 выходы; 10 controls; 11 mechanisms; 12 функциональное описание; 13 математическая модель; 14 литературное обоснование; 15 алгоритмические паспорта; 16 UML Class; 17 Sequence; 18 State; 19 ERD/структуры; 20 машинные контракты; 21 угрозы/меры ИБ; 22 ПМИ; 23 исполняемые тесты; 24 код; 25 протокол/квалификация. Дополнительно обязательны исключения, ограничения ресурсов, история, ADR, происхождение, независимое ревью и эксплуатационные последствия по применимости. До кода закрыть проектные позиции и oracle; код и evidence закрываются после. N/A только с обоснованием.

## 6. API Security by Design
API определять с системного анализа; уточнять с DFD/Sequence и ADR; до реализации фиксировать OpenAPI/JSON Schema, producer/consumer, method/path, I/O, scopes, object ACL, ошибки, retry/idempotency, timeout, quotas, аудит, contract/security tests. Внутри монолита типизированные интерфейсы вместо обязательного HTTP. Keycloak — включён в проектирование как кандидат локального IdP, выбор и конфигурация через ADR; OIDC code+PKCE, сервисные identities, проверка access token, TLS, JWKS rotation, revoke SLA, deny default, собственный PDP/PEP на doc/chunk/node/edge/derived/cache/output. Никакого доверия principal из JSON или LLM. Секреты вне Git. ГИС/КИИ/ПДн требуют отдельной нормативной оценки. [API dossier](architecture/ALINA_API_KEYCLOAK_SECURITY_v0.1.md).

## 7. Производство программ FATHER CODEX
Схема → функциональное описание → математическая спецификация/инварианты → источники/альтернативы/сложность → контракт → независимый ПМИ и исполняемые тесты → код → RED/GREEN/refactoring и регрессия → независимое ревью → квалификация. RED до реализации должен отражать отсутствие требуемого поведения, не случайный сбой. Не подгонять oracle под код. Одна LLM в разных ролях не гарантирует независимость. Evidence: commit, fixture hash, версии среды, команда, expected/actual, статус, reviewer. NOT_RUN не PASS. Signed releases, SBOM, provenance, no secrets, rollback. Пополнять библиотеку проверенных алгоритмов, паттернов, кода и тестов.

## 8. Источники методологии
Кандидаты: Wiegers/Beatty Software Requirements; Bass et al. Software Architecture in Practice; Richards/Ford Fundamentals of Software Architecture; Ford et al. Software Architecture: The Hard Parts; Simon Brown C4; Kleppmann Designing Data-Intensive Applications; Chip Huyen AI Engineering; Sam Newman Building Microservices; Knuth TAOCP; ISO/IEC/IEEE 42010, 29148; ГОСТ 34.201/34.602 и ЕСПД. Редакции, главы, применимость проверять, перечень не означает чтение или compliance. Ссылки по месту решений.

## 9. Рабочий порядок ALINA
Ревизия всех 22 CMP и внутренних блоков → ведомость 25 позиций → ADR → сверка схем → API/ИБ → LLD/алгоритмы → независимые тесты → CODEX. P0 CMP01/02/17/18 (минимальный security foundation), P1 CMP03–07, P2 CMP08/09/14/16, P3 CMP10–13/15, P4 интеграция MVP, P5 CMP19–22 FULL. Итерации по зависимостям, не ждать реализации всех cross-cutting компонентов. Существующие схемы и код переиспользовать после сверки. Gate: требования, архитектура, LLD/контракты, тесты до кода, реализация/испытания, независимая квалификация, выпуск. Непройденные gates явно отмечать.

## 10. Связанные регламенты
- [История и доказательства](architecture/FATHER_ARCHITECTURE_HISTORY_AND_EVIDENCE_STANDARD_v0.1.md)
- [Инженерный стандарт](architecture/FATHER_SOFTWARE_ENGINEERING_STANDARD_v1.0.md)
- [FATHER CODEX](architecture/FATHER_CODEX_PROMPT_RAG_PROFILE_v0.1.md)
- [Реестр архитектурных материалов](architecture/ALINA_ARCHITECTURE_DELIVERABLES_INDEX_v0.1.md)
- [22 компонента](architecture/FATHER_ALL_22_COMPONENTS_DETAILED_EXECUTION_v0.1.md)
История: 08.12.2026 — владелец утвердил единый порядок и размещение в начале проекта. Реализация и квалификация данным документом не подтверждаются.


## 11. Графический альбом методологии

Цвета: синий — требования; фиолетовый — проектирование; янтарный — проверки; зелёный — реализация и результаты. Цвет не означает фактическую готовность.

### 11.1. Полный жизненный цикл

```mermaid
flowchart TD
 A[Концепция] --> B[Бизнес-анализ] --> C[Системный анализ и ТЗ] --> D[Исследование и альтернативы] --> E[Расчёты] --> F{ADR}
 F -->|Пересмотр| D
 F -->|Принято| G[HLD] --> H[LLD] --> I[Контракты и алгоритмы] --> J[Независимые тесты] --> K[CODEX] --> L[Испытания] --> M[Квалификация] --> N[Эксплуатация]
 class A,B,C req
 class D,E,F,G,H,I arch
 class J,L,M qa
 class K,N impl
 classDef req fill:#dbeafe,stroke:#2563eb,color:#172554
 classDef arch fill:#ede9fe,stroke:#7c3aed,color:#2e1065
 classDef qa fill:#fef3c7,stroke:#b45309,color:#451a03
 classDef impl fill:#dcfce7,stroke:#15803d,color:#052e16
```

Архитектурные решения уточняются итерационно. ИБ и RTM сопровождают весь цикл.


### 11.2. Обоснование ADR

```mermaid
flowchart TD
 A[Требования и ограничения] --> B[Первичные источники] --> C[Альтернативы]
 C --> D[Предварительные схемы и контракты]
 D --> E[Расчёты и сравнение] --> F{Критерии выполнены?}
 F -->|Нет| C
 F -->|Да| G[Решение и последствия] --> H[Согласование] --> I[Условия пересмотра]
 class A,B req
 class C,D,E,G arch
 class F,H,I qa
 classDef req fill:#dbeafe,stroke:#2563eb,color:#172554
 classDef arch fill:#ede9fe,stroke:#7c3aed,color:#2e1065
 classDef qa fill:#fef3c7,stroke:#b45309,color:#451a03
 classDef impl fill:#dcfce7,stroke:#15803d,color:#052e16
```

Сравнение предшествует выбору; допущения отделены от измерений.


### 11.3. Альтернативы IAM

```mermaid
flowchart TD
 U[Пользователь] --> A[Вариант A: собственная аутентификация]
 U --> B[Вариант B: Keycloak OIDC]
 A --> C[API и собственный PDP]
 B --> D[API и собственный PDP]
 C --> E[Сравнение безопасности, стоимости и нагрузки]
 D --> E
 E --> F{ADR выбора IdP}
 class U req
 class A,B,C,D arch
 class E,F qa
 classDef req fill:#dbeafe,stroke:#2563eb,color:#172554
 classDef arch fill:#ede9fe,stroke:#7c3aed,color:#2e1065
 classDef qa fill:#fef3c7,stroke:#b45309,color:#451a03
 classDef impl fill:#dcfce7,stroke:#15803d,color:#052e16
```

Keycloak — кандидат; объектная авторизация нужна в обоих вариантах.


### 11.4. Защищённый API

```mermaid
flowchart TD
 U[Пользователь] -->|OIDC code PKCE| K[Keycloak]
 S[Сервисный клиент] -->|Client credentials| K
 U -->|HTTPS через клиент или BFF| G[API Gateway CMP01]
 S -->|Access token| G
 K -->|Доверенный JWKS| G
 G --> V[Проверка access token] --> P{PDP CMP02}
 P -->|Отказ| X[Безопасная ошибка]
 P -->|Разрешено| A[FastAPI и PEP] --> R[GraphRAG PEP]
 R <-->|Политика| P
 R --> D[(База знаний)]
 R --> L[Локальная LLM] --> Q[Контроль выдачи PEP]
 Q <-->|Актуальные права| P
 Q --> O[Ответ через API]
 P --> J[Аудит CMP17]
 class U,S req
 class K,G,V,P,A,R,Q arch
 class X,J qa
 class D,L,O impl
 classDef req fill:#dbeafe,stroke:#2563eb,color:#172554
 classDef arch fill:#ede9fe,stroke:#7c3aed,color:#2e1065
 classDef qa fill:#fef3c7,stroke:#b45309,color:#451a03
 classDef impl fill:#dcfce7,stroke:#15803d,color:#052e16
```

Логическая проектная схема; токены не журналируются, прямой доступ к данным закрыт.


### 11.5. Проектирование API

```mermaid
flowchart TD
 A[Системные требования] --> B[Границы компонентов]
 B --> C[DFD]
 B --> D[UML Sequence]
 C --> E[Контракты данных]
 D --> F[Контракты API]
 E --> F --> G[OpenAPI] --> H[Contract и security tests] --> I[CODEX]
 class A req
 class B,C,D,E,F,G arch
 class H qa
 class I impl
 classDef req fill:#dbeafe,stroke:#2563eb,color:#172554
 classDef arch fill:#ede9fe,stroke:#7c3aed,color:#2e1065
 classDef qa fill:#fef3c7,stroke:#b45309,color:#451a03
 classDef impl fill:#dcfce7,stroke:#15803d,color:#052e16
```

Внутренние интерфейсы не обязаны использовать HTTP.


### 11.6. Декомпозиция ALINA

```mermaid
flowchart TD
 A[ALINA] --> B[8 функциональных блоков] --> C[22 компонента] --> D[Внутренние блоки] --> E[Функции и методы]
 E --> F[Алгоритмы]
 E --> G[Контракты]
 E --> H[Независимые тесты]
 F --> I[CODEX]
 G --> I
 I --> J[Испытания]
 H --> J --> K[Квалификация]
 class A,B,C,D,E,F,G arch
 class H,J,K qa
 class I impl
 classDef req fill:#dbeafe,stroke:#2563eb,color:#172554
 classDef arch fill:#ede9fe,stroke:#7c3aed,color:#2e1065
 classDef qa fill:#fef3c7,stroke:#b45309,color:#451a03
 classDef impl fill:#dcfce7,stroke:#15803d,color:#052e16
```

Количество внутренних блоков уточняется инвентаризацией.


### 11.7. Производственная линия CODEX

```mermaid
flowchart TD
 A[Схема блока] --> B[Функциональное описание] --> C[Математическая спецификация] --> D[Поиск алгоритмов в БЗ] --> E[Выбор и контракты] --> F[Независимые тесты и oracle] --> R[RED до реализации] --> G[Код CODEX] --> H[GREEN и регрессия] --> I{Требования выполнены?}
 I -->|Нет| J[Анализ дефекта] --> G
 I -->|Да| K[Независимое ревью] --> L[Квалификация] --> M[Интеграция]
 class A,B,C,D,E arch
 class F,R,H,I,J,K,L qa
 class G,M impl
 classDef req fill:#dbeafe,stroke:#2563eb,color:#172554
 classDef arch fill:#ede9fe,stroke:#7c3aed,color:#2e1065
 classDef qa fill:#fef3c7,stroke:#b45309,color:#451a03
 classDef impl fill:#dcfce7,stroke:#15803d,color:#052e16
```

RED должен отражать отсутствие требуемого поведения. Oracle не подгоняется под код.


### 11.8. Накопление инженерных знаний

```mermaid
flowchart TD
 A[Инженерная задача] --> B[ALINA: поиск знаний] --> C[CODEX: проектирование] --> D[Независимые тесты] --> E[Реализация] --> F[Испытания] --> G{Квалификация}
 G -->|Нет| H[Анализ ошибок] --> C
 G -->|Да| I[Эталонное решение] --> J[(Профессиональная БЗ)] --> B
 class A req
 class B,C,J arch
 class D,F,G,H qa
 class E,I impl
 classDef req fill:#dbeafe,stroke:#2563eb,color:#172554
 classDef arch fill:#ede9fe,stroke:#7c3aed,color:#2e1065
 classDef qa fill:#fef3c7,stroke:#b45309,color:#451a03
 classDef impl fill:#dcfce7,stroke:#15803d,color:#052e16
```

В БЗ публикуются только проверенные решения с источниками и правами.


### 11.9. Контрольные рубежи

```mermaid
flowchart TD
 A[GATE-01 Требования] --> B[GATE-02 Архитектура] --> C[GATE-03 Детальное проектирование] --> D[GATE-04 Независимые тесты] --> E[GATE-05 Код и испытания] --> F[GATE-06 Квалификация] --> G[GATE-07 Выпуск]
 class A req
 class B,C arch
 class D,E,F qa
 class G impl
 classDef req fill:#dbeafe,stroke:#2563eb,color:#172554
 classDef arch fill:#ede9fe,stroke:#7c3aed,color:#2e1065
 classDef qa fill:#fef3c7,stroke:#b45309,color:#451a03
 classDef impl fill:#dcfce7,stroke:#15803d,color:#052e16
```

Каждый рубеж требует доказательств; схема не подтверждает прохождение.

Все схемы — методологические представления, не доказательства реализации. Mermaid rendering и визуальная проверка в GitHub ещё не выполнены.
