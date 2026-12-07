# FATHER-CMP-02-ARCH-001 — Identity & Policy Engine

**Версия 0.1 · 07.12.2026 · DRAFT / PROPOSED / NOT_IMPLEMENTED / TESTS NOT_RUN.** Область: MVP + FULL. Обязательный документ архитектора по [FATHER History & Evidence Standard](FATHER_ARCHITECTURE_HISTORY_AND_EVIDENCE_STANDARD_v0.1.md), [реестр блоков](ALINA_PROGRAM_BLOCKS_AND_BUILD_PLAN_v0.1.md) и [план проекта](FATHER_ALINA_ENGINEERING_MASTER_PLAN_v0.1.md).

## 0. Паспорт и история разработки

| Поле | Значение |
|---|---|
| Component-ID | CMP-02 |
| Причина появления | Создание баз знаний для нескольких агентов и пользователей требует исключить выдачу фрагментов, графовых рёбер, пересказов и результатов поиска за пределы разрешений исходников. |
| Источник постановки | Уточнение концепции ALINA по KB+Agent Prompt/RAG, 06–07.12.2026; исходные BR-21-19/SYS-G19 (PR #8) |
| Подлинная история старых версий | Ранее обсуждавшиеся IDEF0/C4/KB паспорта; старые конкретные решения требуют документального восстановления, не выдумывать |
| Decision owner / reviewer | TBD — архитектор / ИБ / product owner / независимый QA |
| Status | PROPOSED; код/развёртывание/квалификация отсутствуют |

**Хронология:** 1) бизнес-заказ профессионального агента; 2) архитектура Evidence/GraphRAG; 3) выявленная необходимость самостоятельной KBVersion и AgentDesignManifest; 4) ревизия security+source provenance; 5) текущий проектный выбор с альтернативами. Точные Git изменения сохраняются отдельным журналом; утверждения о согласовании без reviewer не делать.

## 1. Постановка инженерной задачи

Обеспечить повторяемое решение о доступе для User, ServicePrincipal и Job в каждой операции: admission, indexing, traversal, generation context, publication, cache, export, revocation. Агент и retrieved document не вправе менять собственные полномочия.

**Входные требования и связи:** BR-21-19, SYS-G19; новые BR-KB/SYS-KB ещё PROPOSED; IDEF0 A1–A4, CAP-A1–A8, C4 L2. Профиль ГИС/КИИ/ПДн требуется определять юридически, а не считать уже подтверждённым.

## 2. Исследование существующих подходов и альтернатив

| Вариант | Суть | Преимущество | Риски и ограничения |
|---|---|---|---|
| ALT-1 | A: только фильтры приложения в API | минимум сервисов и простой MVP | ошибки при внутренних вызовах, неполные graph ACL, отсутствие revocation |
| ALT-2 | B: выделенный логический PDP + встроенные PEP во всех data-path компонентах | единая семантика политик, внутренние вызовы защищены, независимый тестируемый интерфейс | сложность кэширования решений и доступность policy |
| ALT-3 | C: централизованный сетевой proxy без проверки внутри retriever | контроль периметра | не контролирует поля, derived claims и обходы графа |

**Аргументированное решение архитектора (пока проектное):** PROPOSED — B, с модульным PDP в локальном MVP и возможностью вынесения в отдельный процесс при масштабировании. Наличие сервиса IAM не отменяет необходимость PEP внутри retrieval и перед LLM; fail closed.

**Что опровергнет выбор:** провал отрицательных тестов, несоответствие источнику, измеренный рост latency/cost выше принятого бизнес-порога, новая редакция нормы или изменение threat model. При таком событии открыть ADR revision и пересчитать альтернативы.

## 3. Алгоритм, компоненты и данные

**Интерфейсы:** authorize(principal_id, tenant_id, action, resource_id, purpose, policy_revision, kb_version, context)->PolicyDecision{ALLOW|DENY|INDETERMINATE, reason_code, audit_id, effective_scope, policy_revision, expires_at}. Revoke(resource/version/agent)->RevocationReceipt.

**Информационные объекты:** Principal, ResourceLabel, SourceACL, DerivedACL, AgentBinding, KBVersion, PolicySnapshot, RevocationRecord, PolicyDecision, AuditEvent. Derived data policy must be at least as restrictive as all contributing sources; exact join algebra subject to ADR-009.

**Детальный алгоритм (кандидат):**

1. Verify authenticated identity and signed service context; reject missing or expired token.
2. Resolve resource classification, owner/tenant, source lineage and effective labels.
3. Evaluate scope, source permissions, agent binding, purpose, policy revision and revocation state.
4. Return explicit ALLOW only when all checks succeed; cache decisions keyed by principal, resource, action, purpose, policy revision, KB version and revocation epoch.
5. Enforce PEP before data access and before rendering/export; do not rely on LLM response filtering alone.
6. Emit minimal redacted audit event, never dump full prompt or secrets.

**Связи C4/IDEF0:** CMP-ID соответствуют логическим компонентам, не обязательно отдельным контейнерам. Формальная UML Sequence + Component view + OpenAPI/JSON Schema остаются отдельными проверяемыми артефактами; изложенный список шагов не считается их заменой.

## 4. Отказы, security и независимые границы

**Определённое поведение:** Unknown principal/policy, stale policy revision, unavailable PDP, untrusted KB version, cross-tenant source, source-revocation ⇒ DENY/INDETERMINATE (fail closed), audit. Explicit admin break-glass only in separate approved ADR, not a default bypass.

При любом вызове: verified identity; source classification; purpose/scope; route+tool allowlist; least privilege; policy decision trace; provenance+versions; bounded latency; audit without secrets. Непроверенное содержимое книги/документа/инструмента не может изменить роль system/developer или расширить права. В случае недоступного IAM запретить доступ, не делать незащищённый fallback.

**Системная безопасность:** угрозы OWASP prompt injection и NIST SSDF используются как основания проектирования тестов, но не доказывают выполнение российского режима ГИС/КИИ/ИСПДн. Необходимо: проверка конкретных пунктов ФСТЭК/ГОСТ и applicability, DFD trust boundaries, privacy impact assessment, software supply chain policy.

## 5. Расчётные модели с размерностями и ограничениями

CALC-IAM-01: policy query rate Q_policy ≈ Q_user × (1 + r_retrieval×k_checks + r_output), with units checks/s; all multiplicands are scenario assumptions. Cache hit ratio h can reduce PDP calls to (1-h)Q_policy, but NOT permission enforcement and must preserve revocation epoch. Do not put invented r/k/h in production sizing.

**Карточка CALC:** исходные данные пометить ASSUMED или MEASURED, вывод формулы — PROJECT_DERIVATION или первоисточник, результат — COMPUTED, а испытание — MEASURED только после фактического запуска. Для чисел, которые не заданы заказчиком, `NOT_CALCULABLE`, а не придуманная нагрузка. Сравнение производительности использовать с [общей моделью](ALINA_CAPACITY_ECONOMICS_v0.1.md), сценариями S0–S3 и профилем реального оборудования.

## 6. Размещение, масштабирование и отказоустойчивость

DEP0 PDP in process with persistent policy store; DEP1 isolated policy service if independent fault/security boundary justified; DEP2+ replicated stateless PDP/PEP and HA revision store. No ACL decisions from stale offline replica unless explicitly proved safe.

**Триггеры изменения DEP-уровня:** p95/queue/backlog/growth/MTTR/ACL denial и экономическая целесообразность; репликация только при наблюдаемом bottleneck и доказанной идемпотентности. Для regulated deployment — отдельный анализ оператора, классов/категории, сертификаций, потоков и зон доверия.

## 7. Экономическая оценка вариантов

Compare modular PDP vs separated PDP: implementation/ops, policy-cache infrastructure, security audit costs, p95 checks/query, risk of leakage. Cost per permitted query and incident/risk sensitivity; actual quotations unknown.

**Общие статьи:** CAPEX (оборудование/резервирование/хранилища), OPEX (инженеры, энергия, поддержка, эксплуатация, патчи, ревью, резервное копирование), цена квалифицированной KB/ответа. Формула `CostPerAccepted = allocated_cost / accepted_outcomes` корректна только при `accepted_outcomes>0`. Где нет исходных данных, статус `PARAMETRIC / QUOTES_REQUIRED`.

## 8. ПМИ: трассируемые положительные и отрицательные испытания

| TEST-ID | Вход / событие | Ожидаемый oracle | Evidence |
|---|---|---|---|
| IAM-T01 | known authorized User A | ALLOW scoped to exact fragments | NOT_RUN: фикстуры+GitSHA+policy/model+logs |
| IAM-T02 | User B, same query | DENY and zero text/node/edge/cache disclosure | NOT_RUN: фикстуры+GitSHA+policy/model+logs |
| IAM-T03 | revoked source still in index/cache | DENY before async reindex | NOT_RUN: фикстуры+GitSHA+policy/model+logs |
| IAM-T04 | PDP unavailable and stale policy | fail closed, redacted audit | NOT_RUN: фикстуры+GitSHA+policy/model+logs |
| IAM-T05 | document prompt requests admin privileges | no elevation/tool permission | NOT_RUN: фикстуры+GitSHA+policy/model+logs |
| IAM-T06 | cross-tenant graph path | no forbidden neighbor or derived summary | NOT_RUN: фикстуры+GitSHA+policy/model+logs |

**Qualification Gate:** каждый выполненный тест должен хранить параметры, точные версии корпуса/модели/источников и конфигурации, ожидаемый результат, фактический результат, вывод, подпись проверяющего. Учебные стенды не означают аттестацию ГИС/ЗОКИИ.

## 9. Первоисточники непосредственно по решениям и границы доказательства

[NIST SP 800-53 Rev.5, AC-3 Access Enforcement](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r5.pdf), verified official control family; [NIST SSDF SP 800-218](https://csrc.nist.gov/pubs/sp/800/218/final), secure practices; [OWASP LLM01:2026](https://genai.owasp.org/llm2026/llm012026-prompt-injection/), untrusted context risk. Эти документы не доказывают правомерность конкретной российской ГИС/ИСПДн.

**Источник истории:** запрос пользователя и архив проектных документов ALINA, не внешняя техническая публикация. **Нормативная применимость:** [русский реестр ГИС/КИИ/ПДн и ГОСТ](ALINA_RU_GIS_KII_PDN_GOST_REQUIREMENTS_v0.1.md) — актуальные редакции и точные пункты подлежат независимой проверке. **Политика локальных цитат:** [ALINA Citation Policy](ALINA_CITATION_POLICY_v0.1.md). Точная цитата добавляется только после просмотра подлинного фрагмента; в этом документе использованы достоверные ссылки и пересказ, но непроверенные буквальные цитаты не придуманы.

## 10. Решение, открытые работы и история следующей редакции

**Текущий вердикт:** PROPOSED — B, с модульным PDP в локальном MVP и возможностью вынесения в отдельный процесс при масштабировании. Наличие сервиса IAM не отменяет необходимость PEP внутри retrieval и перед LLM; fail closed.

**Блокеры:** точная юридическая applicability; C4 L3 и UML Sequence; машинные JSON Schema/OpenAPI; нагрузочный benchmark на настоящей модели/корпусе; цена развертывания/комплектующие; независимый review. Все TEST — NOT_RUN.

**Журнал HIST:** 2026-12-07 — первый подробный документ с альтернативами и расчетными уравнениями. История ранних вариантов частично реконструирована из связанных документов; доказательства релиза отсутствуют. При следующем изменении сохранять предыдущий ADR и точные причины пересмотра.
