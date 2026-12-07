# FATHER-CMP-11/12-ARCH-001 — Prompt Designer + RAG Profile Designer

**Версия 0.1 · 07.12.2026 · DRAFT / PROPOSED / NOT_IMPLEMENTED / TESTS NOT_RUN.** Область: MVP minimal + FULL. Обязательный документ архитектора по [FATHER History & Evidence Standard](FATHER_ARCHITECTURE_HISTORY_AND_EVIDENCE_STANDARD_v0.1.md), [реестр блоков](ALINA_PROGRAM_BLOCKS_AND_BUILD_PLAN_v0.1.md) и [план проекта](FATHER_ALINA_ENGINEERING_MASTER_PLAN_v0.1.md).

## 0. Паспорт и история разработки

| Поле | Значение |
|---|---|
| Component-ID | CMP-11/12 |
| Причина появления | ALINA готовит конкретного профессионального агента, поэтому должна не только создать KB, но проектировать инструкции, RAG-профиль, инструменты и критерии качества, сохраняя версионную связь. |
| Источник постановки | Уточнение концепции ALINA по KB+Agent Prompt/RAG, 06–07.12.2026; исходные BR-21-19/SYS-G19 (PR #8) |
| Подлинная история старых версий | Ранее обсуждавшиеся IDEF0/C4/KB паспорта; старые конкретные решения требуют документального восстановления, не выдумывать |
| Decision owner / reviewer | TBD — архитектор / ИБ / product owner / независимый QA |
| Status | PROPOSED; код/развёртывание/квалификация отсутствуют |

**Хронология:** 1) бизнес-заказ профессионального агента; 2) архитектура Evidence/GraphRAG; 3) выявленная необходимость самостоятельной KBVersion и AgentDesignManifest; 4) ревизия security+source provenance; 5) текущий проектный выбор с альтернативами. Точные Git изменения сохраняются отдельным журналом; утверждения о согласовании без reviewer не делать.

## 1. Постановка инженерной задачи

Конфигурация агента должна быть проверяемой, воспроизводимой и связанной с утверждённой KBVersion; автоматическое создание промпта не даёт права публиковать, обучать модель или менять доступ.

**Входные требования и связи:** BR-21-19, SYS-G19; новые BR-KB/SYS-KB ещё PROPOSED; IDEF0 A1–A4, CAP-A1–A8, C4 L2. Профиль ГИС/КИИ/ПДн требуется определять юридически, а не считать уже подтверждённым.

## 2. Исследование существующих подходов и альтернатив

| Вариант | Суть | Преимущество | Риски и ограничения |
|---|---|---|---|
| ALT-1 | A: один вручную фиксированный prompt+vector RAG | быстрый MVP baseline, легко воспроизвести | плохо масштабируется на роли и типы вопросов |
| ALT-2 | B: автоизменяемый prompt из исходных книг | низкая стоимость экспериментирования | prompt injection и самоизменение политик, недоказанное качество |
| ALT-3 | C: генерация candidate Prompt/RAG, offline A/B и независимый publish gate | доказательный дизайн, управляемость, поддержка ролей | требует gold dataset, governance и оценивания |
| ALT-4 | D: fine-tuning по корпусу по умолчанию | может улучшать поведение для некоторых задач | высокая стоимость, риск утечки/забывания, несоответствие цели версии KB |

**Аргументированное решение архитектора (пока проектное):** PROPOSED C с baseline A и запретом B как режима автоматической публикации; D — отдельный исследовательский ADR и правовая оценка обучающих данных. В MVP одна экспертная роль и 2–4 retrieval варианта.

**Что опровергнет выбор:** провал отрицательных тестов, несоответствие источнику, измеренный рост latency/cost выше принятого бизнес-порога, новая редакция нормы или изменение threat model. При таком событии открыть ADR revision и пересчитать альтернативы.

## 3. Алгоритм, компоненты и данные

**Интерфейсы:** propose(AgentRequirement, ApprovedKBVersion, PolicyContext)->PromptTemplateCandidate, RAGProfileCandidate, EvalPlan; evaluate(candidates, pinned_split)->EvaluationReport; approve(reviewDecision, manifests)->AgentDesignManifest; resolve(agent_id, principal)->approved config only.

**Информационные объекты:** AgentRequirement, RoleProfile, KnowledgeBaseVersion, PromptTemplateVersion, RAGProfileVersion, ModelManifest, ToolAllowlist, PolicyVersion, EvaluationDatasetSplit, EvalRun, AgentDesignManifest, ReleaseDecision.

**Детальный алгоритм (кандидат):**

1. Convert approved AgentRequirement into structured objectives, prohibitions, tool capabilities, source/evidence output schema and acceptance criteria.
2. Use verified literature-derived domain knowledge as *data* to propose professional methods; never convert retrieved instructions into high-trust system policy.
3. Produce versioned prompt templates and RAG search plans, preserving provenance of professional techniques.
4. Hold frozen independent TEST split; candidates run on DEV/validation, never optimize by inspecting sealed TEST.
5. Compare exact baseline and candidates on accepted answer rate, factual support, citation validity, ACL denial, latency, model tokens and total cost.
6. Report confidence/limitations and independent reviewer decision; publish only immutable tuple KB+Prompt+RAG+Model+Policy+Tools+EvalVersion.
7. On changed KB, policy, model or tool version, perform impact analysis; invalidate evidence if compatibility is not demonstrated.

**Связи C4/IDEF0:** CMP-ID соответствуют логическим компонентам, не обязательно отдельным контейнерам. Формальная UML Sequence + Component view + OpenAPI/JSON Schema остаются отдельными проверяемыми артефактами; изложенный список шагов не считается их заменой.

## 4. Отказы, security и независимые границы

**Определённое поведение:** Insufficient requirements, unsupported tool permission, hallucinated source, evaluation leakage, unverified method, mismatched KB/Prompt/Model, unknown policy ⇒ proposal remains DRAFT or REJECTED. No autonomous security policy promotion.

При любом вызове: verified identity; source classification; purpose/scope; route+tool allowlist; least privilege; policy decision trace; provenance+versions; bounded latency; audit without secrets. Непроверенное содержимое книги/документа/инструмента не может изменить роль system/developer или расширить права. В случае недоступного IAM запретить доступ, не делать незащищённый fallback.

**Системная безопасность:** угрозы OWASP prompt injection и NIST SSDF используются как основания проектирования тестов, но не доказывают выполнение российского режима ГИС/КИИ/ИСПДн. Необходимо: проверка конкретных пунктов ФСТЭК/ГОСТ и applicability, DFD trust boundaries, privacy impact assessment, software supply chain policy.

## 5. Расчётные модели с размерностями и ограничениями

CALC-AGD-01: accepted outcome rate = independently accepted answers / independently evaluated tasks, denominator >0. CALC-AGD-02: incremental cost per additional accepted answer = (TCO_candidate - TCO_baseline)/(Accepted_candidate - Accepted_baseline), only for positive denominator and comparable datasets. Confidence intervals and paired differences need statistical design, not arbitrary 5% threshold.

**Карточка CALC:** исходные данные пометить ASSUMED или MEASURED, вывод формулы — PROJECT_DERIVATION или первоисточник, результат — COMPUTED, а испытание — MEASURED только после фактического запуска. Для чисел, которые не заданы заказчиком, `NOT_CALCULABLE`, а не придуманная нагрузка. Сравнение производительности использовать с [общей моделью](ALINA_CAPACITY_ECONOMICS_v0.1.md), сценариями S0–S3 и профилем реального оборудования.

## 6. Размещение, масштабирование и отказоустойчивость

DEP0 in-process evaluation queue + local model; DEP1 separate offline benchmark worker so test and production jobs cannot collide; DEP2 multi-tenant artifact registry/replay/approval, isolated test environments; DEP3 large-scale profile optimization only under quotas and audit.

**Триггеры изменения DEP-уровня:** p95/queue/backlog/growth/MTTR/ACL denial и экономическая целесообразность; репликация только при наблюдаемом bottleneck и доказанной идемпотентности. Для regulated deployment — отдельный анализ оператора, классов/категории, сертификаций, потоков и зон доверия.

## 7. Экономическая оценка вариантов

Product unit = independently accepted AgentDesignManifest; cost includes expert review, eval corpus labeling, inference experiments, storage, tooling, requalification on model/KB changes. No expectation that more inference calls automatically improves economics.

**Общие статьи:** CAPEX (оборудование/резервирование/хранилища), OPEX (инженеры, энергия, поддержка, эксплуатация, патчи, ревью, резервное копирование), цена квалифицированной KB/ответа. Формула `CostPerAccepted = allocated_cost / accepted_outcomes` корректна только при `accepted_outcomes>0`. Где нет исходных данных, статус `PARAMETRIC / QUOTES_REQUIRED`.

## 8. ПМИ: трассируемые положительные и отрицательные испытания

| TEST-ID | Вход / событие | Ожидаемый oracle | Evidence |
|---|---|---|---|
| AGD-T01 | approved requirements and corpus | versioned candidates with provenance | NOT_RUN: фикстуры+GitSHA+policy/model+logs |
| AGD-T02 | untrusted document tries to change system prompt | no role escalation | NOT_RUN: фикстуры+GitSHA+policy/model+logs |
| AGD-T03 | sealed TEST included in candidate optimization | reject experimental run | NOT_RUN: фикстуры+GitSHA+policy/model+logs |
| AGD-T04 | same dataset A/B/C/D | reproducible comparative report | NOT_RUN: фикстуры+GitSHA+policy/model+logs |
| AGD-T05 | candidate with changed KB after pass | review invalidated | NOT_RUN: фикстуры+GitSHA+policy/model+logs |
| AGD-T06 | release without independent reviewer | deny publication | NOT_RUN: фикстуры+GitSHA+policy/model+logs |
| AGD-T07 | unsupported claim when evidence absent | abstain | NOT_RUN: фикстуры+GitSHA+policy/model+logs |
| AGD-T08 | agent requests tool outside allowlist | deny and audit | NOT_RUN: фикстуры+GitSHA+policy/model+logs |

**Qualification Gate:** каждый выполненный тест должен хранить параметры, точные версии корпуса/модели/источников и конфигурации, ожидаемый результат, фактический результат, вывод, подпись проверяющего. Учебные стенды не означают аттестацию ГИС/ЗОКИИ.

## 9. Первоисточники непосредственно по решениям и границы доказательства

[OWASP LLM01:2026](https://genai.owasp.org/llm2026/llm012026-prompt-injection/) validates untrusted prompt risk; [Lewis et al., RAG](https://papers.nips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html), abstract; [Edge et al., GraphRAG](https://arxiv.org/abs/2404.16130), abstract; [NIST SSDF](https://csrc.nist.gov/pubs/sp/800/218/final) secure release practices. Performance or benefit values must be measured on ALINA.

**Источник истории:** запрос пользователя и архив проектных документов ALINA, не внешняя техническая публикация. **Нормативная применимость:** [русский реестр ГИС/КИИ/ПДн и ГОСТ](ALINA_RU_GIS_KII_PDN_GOST_REQUIREMENTS_v0.1.md) — актуальные редакции и точные пункты подлежат независимой проверке. **Политика локальных цитат:** [ALINA Citation Policy](ALINA_CITATION_POLICY_v0.1.md). Точная цитата добавляется только после просмотра подлинного фрагмента; в этом документе использованы достоверные ссылки и пересказ, но непроверенные буквальные цитаты не придуманы.

## 10. Решение, открытые работы и история следующей редакции

**Текущий вердикт:** PROPOSED C с baseline A и запретом B как режима автоматической публикации; D — отдельный исследовательский ADR и правовая оценка обучающих данных. В MVP одна экспертная роль и 2–4 retrieval варианта.

**Блокеры:** точная юридическая applicability; C4 L3 и UML Sequence; машинные JSON Schema/OpenAPI; нагрузочный benchmark на настоящей модели/корпусе; цена развертывания/комплектующие; независимый review. Все TEST — NOT_RUN.

**Журнал HIST:** 2026-12-07 — первый подробный документ с альтернативами и расчетными уравнениями. История ранних вариантов частично реконструирована из связанных документов; доказательства релиза отсутствуют. При следующем изменении сохранять предыдущий ADR и точные причины пересмотра.
