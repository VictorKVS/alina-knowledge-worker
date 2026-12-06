# ALINA-C4-001 — Литературное обоснование C4, правила схем и тесты их качества

**Версия:** 0.1 · **Дата:** 2026-12-06 · **Статус:** DRAFT · **Связь:** AR-01, AR-03, AR-04, AR-10, AR-13, ADR-001. **Предмет:** полная TO-BE ALINA, отдельно выделенный MVP OTUS.

## 1. Решение об архитектурных представлениях — со ссылками по месту

### 1.1. Используем четыре разных масштаба, а не одну большую схему

**C4 L1 — System Context.** Сначала определяем ALINA как единую систему, показываем людей и внешние системы, каналы взаимодействия и их назначение. Такой подход соответствует главе 2 (*The Basics*) книги Simon Brown [^C4-BROWN-02] и примеру *Conference System Context Diagram*, Figure 1-1 у Gough/Bryant/Auburn [^C4-GOUGH-01]. **Короткая цитата из доступной версии книги Gough et al.:** “set context for both a technical and non technical audience” [^C4-GOUGH-01]. **Наше применение:** руководство/аналитик/эксперт/администратор, ERP/CRM, доверенные источники, возможные профессиональные агенты; внешние системы не рисуем как внутренние контейнеры.

**C4 L2 — Container.** Архитектуру показываем через самостоятельно выполняющиеся приложения и хранилища, а не через каждые четыре логические функции IDEF0 [^C4-BROWN-02]. В *Mastering API Architecture*, Chapter 1 / Figure 1-2, авторы показывают веб-приложение, сервис приложений и SQL DB как технический слой ниже системного контекста [^C4-GOUGH-02]. Короткая точная цитата из пользовательского PDF: “something that needs to be running” [^C4-GOUGH-02]. **Наше решение:** в FULL определяем Web UI, API Gateway, policy, ingestion, evidence, retrieval/GraphRAG, orchestration, LLM Serving, vector/graph/SQL/object stores, telemetry; в MVP лишь фактически разворачиваемые контейнеры. Логические A1–A8 не приравниваем автоматически к восьми Docker-контейнерам.

**C4 L3 — Component.** Внутри критически значимых контейнеров раскрываем API/controller, application services, state machine, policy enforcement, data/retrieval adapters и границы функций. Из пользовательского PDF *Mastering API Architecture*, Chapter 1, Figure 1-3 и следующие абзацы следует возможность показать внутренние обязанности API-приложения и связь схемы с кодовой базой [^C4-GOUGH-03]. **Наше решение:** отдельно Orchestrator, Ingestion/OCR, Evidence/Graph, Retrieval and Policy. Компонент должен иметь ответственную функцию, вход и выход (OpenAPI/JSON Schema), ошибку и тест.

**C4 L4 — Code.** Детализируем *выбранные* модули, классы, интерфейсы и состояния непосредственно в MVP. Полный L4 на каждую будущую подсистему создаёт иллюзию готовой реализации и повышает стоимость поддержки; этот объём L4 — **проектное решение** ALINA, а не прямое требование автора C4. Содержание «Code Diagram» подтверждено как отдельная тема главы 6 книги Brown по оглавлению; точные рекомендации главы ещё `SOURCE_SECTION_REQUIRED` [^C4-BROWN-TOC].

### 1.2. Dynamic/Deployment — самостоятельные необходимые диаграммы

**Dynamic:** для цепочки входной документ → ACL → ingest → evidence → GraphRAG → stateful agent → экспертная проверка показываем порядок взаимодействий, а не ещё один контейнерный вид. Издание Brown содержит главу 7 *Dynamic Diagram*; инструментальная спецификация Structurizr поясняет динамический вид как упорядоченные реализации связей [^C4-STRUCT-DYN].

**Deployment:** отдельные окружения: целевой FULL (сегментация, управление секретами, GPU, storage/HA) и фактический локальный MVP (Compose на имеющемся оборудовании). В Structurizr deployment view связывает экземпляры контейнеров с узлами развёртывания [^C4-STRUCT-DEPLOY]. **Нельзя:** изображать желаемый K8s как реально используемую инфраструктуру MVP.

## 2. Базовое правило: одна модель → несколько видов

Схемы L1/L2/L3/Dynamic/Deployment должны использовать идентичные ID систем, контейнеров, компонентов и отношений; нельзя вручную поддерживать шесть независимых рисунков с противоречивыми именами. Предлагается **Structurizr DSL workspace** как machine-readable canonical model; SVG/PNG — производные представления [^C4-STRUCT-DSL]. Выбор Structurizr DSL — предложение ADR-001, требует сравнения с PlantUML C4, ручными SVG и инструментальных тестов, а не автоматически утверждённый стандарт.

| Модель | Source of truth | Критерии |
|---|---|---|
| C4 Context L1 | `c4/alina.dsl` systemContext | все внешние Actor/System и направленные связи |
| C4 Container L2 | тот же workspace, container views | собственный technology/runtime для каждого контейнера; статус MVP/FULL |
| C4 Component L3 | тот же workspace, component views | один владелец, вход/выход, фактические зависимости |
| C4 Code L4 | ссылка на реальный пакет/модуль и UML/структурный вид | явная связь с Git revision, тестами, точными контрактами |
| C4 Dynamic | тот же workspace dynamic views / либо UML Sequence | последовательность, auth, отказ, source citation |
| Deployment | тот же workspace deployment views | окружения FULL vs MVP, сеть/секреты, GPU, DNS/ports |

## 3. План встраивания сносок непосредственно в архитектуру

**AR-01 (System Context).** Возле диаграммы и её паспорта — [^C4-BROWN-02], [^C4-GOUGH-01]; возле описания модели требований — ISO/IEC/IEEE 42010 после чтения применимого раздела (до этого только метаданные).

**AR-03 (Container + Control/Data Plane).** Возле правил выбора контейнеров — [^C4-GOUGH-02], [^C4-BROWN-02]; при объяснении microservices vs modular monolith не ссылаться на непроверенное содержание книги, а оформить сравнительный ADR и test plan.

**AR-04 (Component + Code).** Возле границ Orchestrator/Policy/GraphRAG — [^C4-GOUGH-03] и [^C4-BROWN-TOC]; алгоритмы LangGraph/GraphRAG обосновывать отдельными публикациями, C4 не является доказательством алгоритмической правильности.

**AR-10 (Deployment).** Возле каждого физического узла/экземпляра/границы доверия — [^C4-STRUCT-DEPLOY] и отдельная ссылка на фактический паспорт инфраструктуры; никакая книга C4 не доказывает VRAM.

**AR-13 (Architecture Review).** Проверять структуру по нормативу C4/авторскому источнику, но функциональные свойства системы — отдельными тестами. Формат блокового протокола — `MODEL-ID, SOURCE-ID, PURPOSE, VIEWPOINT, SCOPE, ELEMENTS, RELATIONS, OWNERS, MVP_STATUS, INPUTS, OUTPUTS, GAPS, TEST-IDS, REVIEW-RESULT`.

## 4. Архитектурные тесты схем (пока NOT_RUN)

| TEST-ID | Проверка | Oracle / PASS condition |
|---|---|---|
| C4-T01 | Context completeness | все роли и внешние системы зарегистрированы, нет внутренних псевдосистем |
| C4-T02 | Контейнеры принадлежат системе | каждый контейнер имеет родителя, назначение, technology, runtime status и consumer |
| C4-T03 | Traceability C4 ↔ IDEF0 | каждая CAP-A1–A8 отображена хотя бы на один C4 компонент/контейнер и REQ |
| C4-T04 | FULL vs MVP honesty | обозначены target-only и фактически существующие контейнеры, нет ложной «реализовано» |
| C4-T05 | Interface consistency | все стрелки между контейнерами имеют направление, механизм и соответствующий контракт |
| C4-T06 | Security boundary | User B denial и ACL показаны между client, retrieval, graph и output |
| C4-T07 | Deployment consistency | у каждого deployed container instance есть host/zone; внешние пути показаны |
| C4-T08 | Dynamic E2E consistency | все участники последовательности существуют в L2/L3; отказ и retry не пропущены |
| C4-T09 | Cross-view source consistency | диаграммы экспортированы из одного workspace и проверены against git revision |
| C4-T10 | Quality of evidence | у каждой архитектурно значимой рекомендации есть *локальная* сноска, статус проверки, ADR и test |

**Отдельно:** TEST architectural-model validation ≠ TEST runtime quality. C4-T01–10 не могут доказать фактическую ACL-безопасность, p95 или корректность LLM; они являются gate модели перед передачей в код.

## 5. Сноски и проверенные короткие цитаты

[^C4-BROWN-02]: Brown S. *The C4 Model: Visualizing Software Architecture*. O'Reilly, июнь 2026, ISBN 9798341660113. [Chapter 2 *The Basics*, открытый издательский фрагмент](https://www.oreilly.com/library/view/the-c4-model/9798341660113/ch02.html), абзац, начинающийся *This chapter looks at the basics*, и раздел *Common Abstractions over a Common Notation*. Верификация: **SECTION_READ (открытый фрагмент)**, не весь текст книги. Проверенная цитата: “the set of hierarchical abstractions”. Применимость: уровни L1–L4 и единый язык модели.

[^C4-BROWN-TOC]: Brown S. *The C4 Model*, O'Reilly, июнь 2026, [оглавление издателя](https://www.oreilly.com/library/view/the-c4-model/9798341660113/), главы 3–8 (Context, Container, Component, Code, Dynamic, Deployment), приложение *Diagram Review Checklist*. Верификация: **PUBLISHER_TOC_ONLY**. Детальные утверждения о полном содержании этих глав запрещены до прочтения.

[^C4-GOUGH-01]: Gough J., Bryant D., Auburn M. *Mastering API Architecture*. O'Reilly, доступный ранний PDF пользователя, Chapter 1, *API Architecture Case Study*, PDF стр. 15–16, Figure 1-1. Верификация: **SECTION_READ / USER_FILE**. Цитата: “set context for both a technical and non technical audience”. Пагинацию привязываем к имеющемуся PDF: при переносе к окончательному книжному изданию страницы требуют проверки. [Издание O'Reilly 2022](https://www.oreilly.com/library/view/mastering-api-architecture/9781492090625/).

[^C4-GOUGH-02]: Там же, Chapter 1, PDF стр. 16–17, Figure 1-2, абзац *While Figure 1-1 provides...*. Короткая цитата: “something that needs to be running”. Верификация: **SECTION_READ / USER_FILE**. Контейнер — выполняемый элемент или хранилище; не обязательно Docker-контейнер.

[^C4-GOUGH-03]: Там же, Chapter 1, PDF стр. 18–20, Figure 1-3 и абзац *The component diagram in Figure 1-3...*. Верификация: **SECTION_READ / USER_FILE**; описывает роли и обязанности внутри контейнера и связи с кодовой базой.

[^C4-STRUCT-DSL]: Structurizr, *DSL*, https://docs.structurizr.com/dsl, вводный раздел *DSL* и *Cookbook*. Официальная документация, дата просмотра 2026-12-06. **DOC_READ**. Описывает текстовый workspace с моделью C4 и её представлениями; не предписывает Structurizr как единственный инструмент.

[^C4-STRUCT-DYN]: Structurizr, *Dynamic view*, https://docs.structurizr.com/dsl/cookbook/dynamic-view/, описание упорядоченных взаимодействий (official documentation, 2026-12-06). Применение — последовательность вызовов и workflow ALINA.

[^C4-STRUCT-DEPLOY]: Structurizr, *Deployment view*, https://docs.structurizr.com/dsl/cookbook/deployment-view/, официальный раздел, 2026-12-06: software system/container instances на deployment nodes. Применение — target FULL и real MVP deployments; это метод описания, а не факт развёртывания.

## 6. Список для дополнительного чтения (не использовать как подтверждённую цитату)
- Brown S. *Software Architecture for Developers* — проверить наличие и конкретное издание в библиотеке; релевантные главы о визуализации архитектуры можно добавить после чтения.
- Bass L., Clements P., Kazman R. *Software Architecture in Practice*, 4th ed. — для quality attributes / review, точная глава `SOURCE_SECTION_REQUIRED`.
- ISO/IEC/IEEE 42010:2022 — архитектурные описания и viewpoints; пункт/формулировка `FULL_TEXT_REQUIRED`.
- Доступный пользователю *Mastering API Architecture* — последовательно разобрать раздел о C4/ADR и связанных требованиях к API-тестам, не переносить локаторы раннего PDF в финальную редакцию без сверки.
