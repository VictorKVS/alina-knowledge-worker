# ALINA-OTUS-31-ARCH-TRACE-001 — Покрытие всего курса OTUS архитектурой ALINA

**Дата:** 2026-12-07. **Статус:** INITIAL SOURCE INVENTORY / NOT FULLY INGESTED. Источник названий — обнаруженный пользовательский PDF **FATHER_OTUS_01-31_ARCHITECTURE_PACK.pdf**, 5 страниц, созданный 27.11.2026: §02 страницы 3–4. Он представляет **производную авторскую карту**, НЕ первичные материалы всех лекций. Для занятия 30 отдельно обнаружен PDF из 51 страницы «Ethical AI by Design и архитектура для Governance»; проверены только стр. 1–3, остальные SECTION_REVIEW_REQUIRED. Исходные занятия/задания/видео для 01–29 и 31 пока НЕ ПРОВЕРЕНЫ поштучно.

**Изменение прежней оценки:** ранее AR-workplan ошибочно обобщал U21–U30 как «источники отсутствуют». Теперь есть производная карта **01–31** и фрагмент первичной лекции 30. Это позволяет зарегистрировать темы, но не позволяет заявлять о полном изучении курса, достоверности содержания неполученных лекций или выполненных работах.

## Реестр 01–31 (названия = данные сводной карты, не проверенная оригинальная программа)

| ID | Название по сводной карте | Ступень архитектуры | Проектный выход ALINA | Статус первичного урока |
|---|---|---|---|---|
| U01 | Пресейл, контракты, требования | AR-00 | CONOPS, BUS, stakeholder, scope; BRD/Context; approved objectives | SUMMARY_ONLY / PRIMARY_SOURCE_REQUIRED |
| U02 | Оценка, план, риски и смета | AR-00, AR-02, AR-12 | risk register, preliminary NFR, cost baseline; QAS, cost assumptions, risk scenarios | SUMMARY_ONLY / PRIMARY_SOURCE_REQUIRED |
| U03 | От PoC к Production | AR-02, AR-13, AR-14 | PoC→pilot→prod gates; Release maturity & environment separation | SUMMARY_ONLY / PRIMARY_SOURCE_REQUIRED |
| U04 | HLD и C4 | AR-01, AR-03 | C4 L1/L2; System/Container views and boundary test | SUMMARY_ONLY / PRIMARY_SOURCE_REQUIRED |
| U05 | LLD: компоненты и взаимодействия | AR-04 | C4 L3, sequence, JSON Schema; I/O, exceptions, API contract | SUMMARY_ONLY / PRIMARY_SOURCE_REQUIRED |
| U06 | RAG и продвинутые варианты | AR-05, AR-07 | retrieval baselines, graph candidate; RAG comparison + evidence eval | SUMMARY_ONLY / PRIMARY_SOURCE_REQUIRED |
| U07 | AI Agents и Multi-Agent Systems | AR-08 | agent/tools/memory/state contracts; Tool-deny, approval and checkpoint | SUMMARY_ONLY / PRIMARY_SOURCE_REQUIRED |
| U08 | Architecture Decision Records | AR-03, AR-13 | ADR register; Decision, alternatives, evidence | SUMMARY_ONLY / PRIMARY_SOURCE_REQUIRED |
| U09 | Верификация / CTO Challenge | AR-13 | architecture expert review; Blockers and review verdict | SUMMARY_ONLY / PRIMARY_SOURCE_REQUIRED |
| U10 | Техдолг и надзор | AR-11, AR-13 | architecture debt register; Debt acceptance/impact | SUMMARY_ONLY / PRIMARY_SOURCE_REQUIRED |
| U11 | Интеграции и AI-стандарты | AR-04, AR-09 | integration contracts; Boundaries, external API & authorization | SUMMARY_ONLY / PRIMARY_SOURCE_REQUIRED |
| U12 | Архитектура данных | AR-05 | ER, GraphSchema, lineage; Provenance, versioning, ACL | SUMMARY_ONLY / PRIMARY_SOURCE_REQUIRED |
| U13 | Качество GenAI | AR-02, AR-12 | eval plans/rubrics; Citations, retrieval, task quality | SUMMARY_ONLY / PRIMARY_SOURCE_REQUIRED |
| U14 | Security by Design | AR-09 | security DFD, threats; Access denied and prompt injection | SUMMARY_ONLY / PRIMARY_SOURCE_REQUIRED |
| U15 | Observability | AR-11 | SLI/trace/audit schema; Data minimization, correlation | SUMMARY_ONLY / PRIMARY_SOURCE_REQUIRED |
| U16 | Sizing приложений и данных | AR-10, AR-12 | storage/CPU sizing; Measured workload assumptions | SUMMARY_ONLY / PRIMARY_SOURCE_REQUIRED |
| U17 | Sizing и инференс LLM | AR-10 | VRAM/quant/KV cache model; TTFT/tokens/sec/budget | SUMMARY_ONLY / PRIMARY_SOURCE_REQUIRED |
| U18 | IaC и CI/CD | AR-11 | CI/CD and infra contracts; Pipeline security/evidence | SUMMARY_ONLY / PRIMARY_SOURCE_REQUIRED |
| U19 | MLOps | AR-08, AR-11 | model & prompt/index lifecycle; Reproducibility, rollback | SUMMARY_ONLY / PRIMARY_SOURCE_REQUIRED |
| U20 | Production deployment | AR-10, AR-12 | deployment ADR + scenario load; 10k RPS API vs LLM latency differentiated | SUMMARY_ONLY / PRIMARY_SOURCE_REQUIRED |
| U21 | HA и DR | AR-10, AR-11 | HA/DR/backup; Failure recovery/RPO/RTO proposals | SUMMARY_ONLY / PRIMARY_SOURCE_REQUIRED |
| U22 | Serverless vs Kubernetes | AR-03, AR-10 | placement alternatives; ADR/benchmark/security | SUMMARY_ONLY / PRIMARY_SOURCE_REQUIRED |
| U23 | EDA для AI | AR-04, AR-11 | event schemas; Idempotency, retries, dedupe | SUMMARY_ONLY / PRIMARY_SOURCE_REQUIRED |
| U24 | High-load / Low-latency | AR-02, AR-10, AR-12 | load test model; p95 throughput and SLO | SUMMARY_ONLY / PRIMARY_SOURCE_REQUIRED |
| U25 | Hybrid / Multi-cloud | AR-03, AR-09, AR-10 | placement/egress policy; Offline MVP vs enterprise FULL | SUMMARY_ONLY / PRIMARY_SOURCE_REQUIRED |
| U26 | Multi-tenancy AI SaaS | AR-05, AR-09 | tenant model and ACL; Cross-tenant negative tests | SUMMARY_ONLY / PRIMARY_SOURCE_REQUIRED |
| U27 | Federated Learning / Privacy | AR-09, AR-12 | privacy alternatives; Data legal classification / optional FL | SUMMARY_ONLY / PRIMARY_SOURCE_REQUIRED |
| U28 | FinOps архитектура | AR-12 | cost ledger; Cost per accepted outcome | SUMMARY_ONLY / PRIMARY_SOURCE_REQUIRED |
| U29 | Технологический радар | AR-13, AR-14 | technology radar/ADR; Change impact | SUMMARY_ONLY / PRIMARY_SOURCE_REQUIRED |
| U30 | Ethical AI и Governance | AR-02, AR-09, AR-12 | Model Card and governance; Independent safety/fairness review | SLIDES_PAGES_1_3_READ / REMAINDER_PENDING |
| U31 | API как продукт | AR-04, AR-14 | API product definition; API owner, versioning, contracts | SUMMARY_ONLY / PRIMARY_SOURCE_REQUIRED |

## Процесс обработки каждого урока

1. Установить **LessonSource**: название и учебный модуль, версия, преподаватель, оригинальный файл/видео/ДЗ, контрольная сумма. Не использовать одну общую сводку в качестве доказательства прочтения урока.
2. Извлечь **сформулированные в уроке положения** и отдельно пометить наши выводы; каждое положение: точный слайд/таймкод/страница, ограничение применимости, сомнения, наличие заданий.
3. Построить **OTUS requirement/capability**: входы/выходы, алгоритм, варианты, роль, условия отказа, эксплуатационные NFR и безопасностные требования.
4. Создать локальную сноску рядом с конкретным архитектурным утверждением, не только в списке книг. Литература и НПА проходят отдельную проверку.
5. Привязать `OTUS-Uxx → Requirement ID → AR-00..14 → C4/IDEF0/ADR → API/Data → TEST/Oracle → Evidence`. Учебная тема, не применимая к on-prem MVP, должна иметь обоснованное FULL/FUTURE/NOT_APPLICABLE.
6. Зафиксировать ограничения и REVIEW_REQUIRED вместо выдуманных размеров моделей, RPS, результатов испытаний или норм.

## Семь модулей из найденного PDF

| Gate | Уроки | Отражение в ALINA | Проверка |
|---|---|---|---|
| G1 | 01–03 | Постановка, требования, риски | BRD/SRS/RTM |
| G2 | 04–07 | HLD/LLD, RAG, AI Agents | C4/IDEF0/Sequence |
| G3 | 08–10 | ADR, CTO review, техдолг | ADR review evidence |
| G4 | 11–15 | Integration, Data, Quality, Security, Observability | DFD/ER/Threat/Tests |
| G5 | 16–20 | Sizing, CI/CD, MLOps, Deployment | measured capacity + pipeline |
| G6 | 21–27 | HA/DR, placement, EDA, high-load, multitenancy, privacy | reliability and ACL qualification |
| G7 | 28–31 | FinOps, Technology Radar, Governance, API product | cost/Model Card/API |

## Влияние на architecture gates

- AR-00 и AR-13 не закрываются без проверенного реестра исходных материалов OTUS и расхождений учебной карты с оригинальной программой.
- AR-03/04 дополнить C4 и контрактами только после трассировки уроков 04–07/11.
- AR-09 включает material from 14/26/27/30 и нормативную применимость ГИС/КИИ/ПДн, но эти источники не взаимозаменяемы.
- AR-10 и AR-12 не объявляют нагрузку 10,000 RPS при latency <200ms для полного LLM inference; зафиксирован отдельный workload для лёгкого API/cache из FATHER_OTUS_01-31_ARCHITECTURE_PACK.pdf p.2.
- ПМИ должны ссылаться на версию источника и точный oracle, если урок содержит самостоятельное требование.

## Подтверждённый набор первичных источников

- FATHER_OTUS_01-31_ARCHITECTURE_PACK.pdf — пятистраничная проектная сводка, просмотрены все пять страниц 07.12.2026. Служит картой, не заменяет первичные лекции.
- 30._Ethical_AI_by_Design_и_архитектура_для_Governance____ДЗ__1-692345-ff276f.pdf — 51 страница, просмотрены страницы 1–3. Содержание остальных страниц ещё в очереди.
- Архитектурные выводы по темам курса и их фактический преподавательский текст **не приравниваются** к друг другу, пока не осуществлена сверка.

**Следующий шаг по источникам:** для каждого урока сформировать SOURCE карточку из оригинала; сначала U01–U07, U11–U15 и U30 как основные блокеры требований/ИБ, затем оставшиеся. Параллельно допускается нормативная проверка.
