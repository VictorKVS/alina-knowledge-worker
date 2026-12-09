# FATHER-CMP-14-ARCH-001 — Knowledge Base Lifecycle and Publication

**Версия 0.1 · 07.12.2026 · DRAFT / PROPOSED / NOT_IMPLEMENTED / TESTS NOT_RUN.** Область: MVP + FULL. Обязательный документ архитектора по [FATHER History & Evidence Standard](FATHER_ARCHITECTURE_HISTORY_AND_EVIDENCE_STANDARD_v0.1.md), [реестр блоков](ALINA_PROGRAM_BLOCKS_AND_BUILD_PLAN_v0.1.md) и [план проекта](FATHER_ALINA_ENGINEERING_MASTER_PLAN_v0.1.md).

## 0. Паспорт и история разработки

| Поле | Значение |
|---|---|
| Component-ID | CMP-14 |
| Причина появления | ALINA должна не только извлекать знания для собственных ответов, но выпускать управляемую KBVersion для конкретного профессионального агента и уметь её отозвать. |
| Источник постановки | Уточнение концепции ALINA по KB+Agent Prompt/RAG, 06–07.12.2026; исходные BR-21-19/SYS-G19 (PR #8) |
| Подлинная история старых версий | Ранее обсуждавшиеся IDEF0/C4/KB паспорта; старые конкретные решения требуют документального восстановления, не выдумывать |
| Decision owner / reviewer | TBD — архитектор / ИБ / product owner / независимый QA |
| Status | PROPOSED; код/развёртывание/квалификация отсутствуют |

**Хронология:** 1) бизнес-заказ профессионального агента; 2) архитектура Evidence/GraphRAG; 3) выявленная необходимость самостоятельной KBVersion и AgentDesignManifest; 4) ревизия security+source provenance; 5) текущий проектный выбор с альтернативами. Точные Git изменения сохраняются отдельным журналом; утверждения о согласовании без reviewer не делать.

## 1. Постановка инженерной задачи

Преобразовать evidence candidates в проверенную, версионированную, разрешённую KBVersion без смешивания рабочего графа с опубликованным корпусом. Сохранить source lineage и право чтения в каждом производном знании.

**Входные требования и связи:** BR-21-19, SYS-G19; новые BR-KB/SYS-KB ещё PROPOSED; IDEF0 A1–A4, CAP-A1–A8, C4 L2. Профиль ГИС/КИИ/ПДн требуется определять юридически, а не считать уже подтверждённым.

## 2. Исследование существующих подходов и альтернатив

| Вариант | Суть | Преимущество | Риски и ограничения |
|---|---|---|---|
| ALT-1 | A: единая изменяемая коллекция Qdrant/GraphDB | дёшево и просто | невоспроизводимый выпуск, дрейф источников и трудно отозвать |
| ALT-2 | B: immutable KB manifest+registry с ссылками на versioned graph/index | сравнение и rollback, audited publication, новые версии не затирают прошлые | нужен контроль целостности всех ссылок и ревизий |
| ALT-3 | C: полный физический snapshot каждой KB в отдельные DB | изоляция и простота некоторых проверок | высокие storage и backup TCO, дублирование, согласованность |

**Аргументированное решение архитектора (пока проектное):** PROPOSED B, c ACL-проверками поверх source/claim/derived graph. Физические snapshots — выбор по отдельному объёму и требованиям изоляции, а не обязательный default.

**Что опровергнет выбор:** провал отрицательных тестов, несоответствие источнику, измеренный рост latency/cost выше принятого бизнес-порога, новая редакция нормы или изменение threat model. При таком событии открыть ADR revision и пересчитать альтернативы.

## 3. Алгоритм, компоненты и данные

**Интерфейсы:** create_candidate(SourceVersionRefs, GraphRevision, IndexRevision, policy)->KBCandidate; review(KBCandidate, TestEvidence, reviewer)->ReviewDecision; publish(candidate, decision)->KBVersion; bind(agent, KBVersion, scope)->AgentBinding; revoke(KBVersion, reason)->RevocationReceipt; resolve(principal, version, scope)->AuthorizedManifest.

**Информационные объекты:** SourceVersion, FragmentLocator, Claim, EvidenceLink, GraphRevision, VectorIndexManifest, KBCandidate, KBVersion{manifest_hash, corpus_hash, policy_revision, status}, AgentBinding, ApprovalRecord, RevocationRecord, EvidencePassport.

**Детальный алгоритм (кандидат):**

1. Accept only recorded and authorized SourceVersion and provenance-bound claims.
2. Build deterministic candidate manifest with source/graph/vector/index revision list and SHA-256 of canonical representation.
3. Verify evidence locators and source rights; mark contradictions and unknowns; submit to independent review and qualification.
4. Publish immutably only when security, factual evidence, test artifact and named reviewer decisions are present.
5. Permit agent only via time-limited AgentBinding and policy-enforced retrieval by version.
6. On revoke: advance revocation epoch and deny at read immediately; enqueue cache/index invalidation and impact assessment.
7. New sources or changed ACL never mutate old approved manifest silently: create new KBVersion and requalify changed dependencies.

**Связи C4/IDEF0:** CMP-ID соответствуют логическим компонентам, не обязательно отдельным контейнерам. Формальная UML Sequence + Component view + OpenAPI/JSON Schema остаются отдельными проверяемыми артефактами; изложенный список шагов не считается их заменой.

## 4. Отказы, security и независимые границы

**Определённое поведение:** Orphan evidence, unknown source rights, inconsistent index revisions, unsigned/unauthorised approval, changed configuration after TEST, stale policy, revoked source ⇒ BLOCKED/REVIEW_REQUIRED, never partial PUBLISHED.

При любом вызове: verified identity; source classification; purpose/scope; route+tool allowlist; least privilege; policy decision trace; provenance+versions; bounded latency; audit without secrets. Непроверенное содержимое книги/документа/инструмента не может изменить роль system/developer или расширить права. В случае недоступного IAM запретить доступ, не делать незащищённый fallback.

**Системная безопасность:** угрозы OWASP prompt injection и NIST SSDF используются как основания проектирования тестов, но не доказывают выполнение российского режима ГИС/КИИ/ИСПДн. Необходимо: проверка конкретных пунктов ФСТЭК/ГОСТ и applicability, DFD trust boundaries, privacy impact assessment, software supply chain policy.

## 5. Расчётные модели с размерностями и ограничениями

CALC-KB-01: manifest logical growth B_manifest ≈ N_sources×b_ref + N_claims×b_claim_ref + N_edges×b_edge_ref + overhead; all bytes must be measured. If physical copy architecture C chosen, B_copies ≈ Σ_j B_dataset(j) without dedup; manifest B uses shared storage and reference counting. Include metadata/read amplification, backups and retention.

**Карточка CALC:** исходные данные пометить ASSUMED или MEASURED, вывод формулы — PROJECT_DERIVATION или первоисточник, результат — COMPUTED, а испытание — MEASURED только после фактического запуска. Для чисел, которые не заданы заказчиком, `NOT_CALCULABLE`, а не придуманная нагрузка. Сравнение производительности использовать с [общей моделью](ALINA_CAPACITY_ECONOMICS_v0.1.md), сценариями S0–S3 и профилем реального оборудования.

## 6. Размещение, масштабирование и отказоустойчивость

DEP0 one local PostgreSQL metadata + optional graph/vector DB; DEP1 dedicated backup/recovery; DEP2 HA registry & transactional release decision, snapshot consistency under concurrent writes; DEP3 tenant quotas and version retention. No explicit number of replicas before RTO/RPO and test.

**Триггеры изменения DEP-уровня:** p95/queue/backlog/growth/MTTR/ACL denial и экономическая целесообразность; репликация только при наблюдаемом bottleneck и доказанной идемпотентности. Для regulated deployment — отдельный анализ оператора, классов/категории, сертификаций, потоков и зон доверия.

## 7. Экономическая оценка вариантов

Decision driver: storage duplication under option C, registry and policy calls under B, review personnel and cost per qualified KBVersion, retention and requalification triggers. Measure qualified KB/day, human review hours, KB failures and immutable storage consumption.

**Общие статьи:** CAPEX (оборудование/резервирование/хранилища), OPEX (инженеры, энергия, поддержка, эксплуатация, патчи, ревью, резервное копирование), цена квалифицированной KB/ответа. Формула `CostPerAccepted = allocated_cost / accepted_outcomes` корректна только при `accepted_outcomes>0`. Где нет исходных данных, статус `PARAMETRIC / QUOTES_REQUIRED`.

## 8. ПМИ: трассируемые положительные и отрицательные испытания

| TEST-ID | Вход / событие | Ожидаемый oracle | Evidence |
|---|---|---|---|
| KB-T01 | complete candidate with source proofs | CANDIDATE manifest and sha | NOT_RUN: фикстуры+GitSHA+policy/model+logs |
| KB-T02 | candidate without verified evidence | publish blocked | NOT_RUN: фикстуры+GitSHA+policy/model+logs |
| KB-T03 | reviewer approval with mismatched policy revision | publish blocked | NOT_RUN: фикстуры+GitSHA+policy/model+logs |
| KB-T04 | publish after independent evidence | immutable version+receipt | NOT_RUN: фикстуры+GitSHA+policy/model+logs |
| KB-T05 | source revoked after publish | no stale read before reindex | NOT_RUN: фикстуры+GitSHA+policy/model+logs |
| KB-T06 | agent not bound to KBVersion | DENY | NOT_RUN: фикстуры+GitSHA+policy/model+logs |
| KB-T07 | manifest tampered | integrity mismatch and BLOCKED | NOT_RUN: фикстуры+GitSHA+policy/model+logs |
| KB-T08 | same source revisions replayed | stable normalized manifest and trace | NOT_RUN: фикстуры+GitSHA+policy/model+logs |

**Qualification Gate:** каждый выполненный тест должен хранить параметры, точные версии корпуса/модели/источников и конфигурации, ожидаемый результат, фактический результат, вывод, подпись проверяющего. Учебные стенды не означают аттестацию ГИС/ЗОКИИ.

## 9. Первоисточники непосредственно по решениям и границы доказательства

[W3C PROV-DM](https://www.w3.org/TR/prov-dm/) §2, model entity/activity/agent and derivation; [NIST SP 800-218](https://csrc.nist.gov/pubs/sp/800/218/final) release practices; [OWASP LLM01:2026](https://genai.owasp.org/llm2026/llm012026-prompt-injection/) threat. KBVersion/ACL/revocation — собственные контракты FATHER, не дословные требования W3C.

**Источник истории:** запрос пользователя и архив проектных документов ALINA, не внешняя техническая публикация. **Нормативная применимость:** [русский реестр ГИС/КИИ/ПДн и ГОСТ](ALINA_RU_GIS_KII_PDN_GOST_REQUIREMENTS_v0.1.md) — актуальные редакции и точные пункты подлежат независимой проверке. **Политика локальных цитат:** [ALINA Citation Policy](ALINA_CITATION_POLICY_v0.1.md). Точная цитата добавляется только после просмотра подлинного фрагмента; в этом документе использованы достоверные ссылки и пересказ, но непроверенные буквальные цитаты не придуманы.

## 10. Решение, открытые работы и история следующей редакции

**Текущий вердикт:** PROPOSED B, c ACL-проверками поверх source/claim/derived graph. Физические snapshots — выбор по отдельному объёму и требованиям изоляции, а не обязательный default.

**Блокеры:** точная юридическая applicability; C4 L3 и UML Sequence; машинные JSON Schema/OpenAPI; нагрузочный benchmark на настоящей модели/корпусе; цена развертывания/комплектующие; независимый review. Все TEST — NOT_RUN.

**Журнал HIST:** 2026-12-07 — первый подробный документ с альтернативами и расчетными уравнениями. История ранних вариантов частично реконструирована из связанных документов; доказательства релиза отсутствуют. При следующем изменении сохранять предыдущий ADR и точные причины пересмотра.
