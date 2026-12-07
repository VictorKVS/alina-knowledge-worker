# FATHER-ALINA-ADR-BUNDLE-001 — Решения и альтернативы архитектурного проекта

**2026-12-07 · v0.1 · ADR DECISIONS PROPOSED, NOT APPROVED.** По [истории FATHER](FATHER_ARCHITECTURE_HISTORY_AND_EVIDENCE_STANDARD_v0.1.md). Документы-основания: [досье компонентов](FATHER_ALL_22_COMPONENTS_DETAILED_EXECUTION_v0.1.md), [диаграммы](FATHER_ALINA_L3_SEQUENCE_DFD_ER_DEPLOYMENT_v0.1.md), [модель нагрузок](ALINA_CAPACITY_ECONOMICS_v0.1.md).

## ADR-FTH-001 — Modular Monolith для локального MVP против 20 микросервисов

**Контекст:** 20 C4 контейнеров отражают логические границы, не требования выделить 20 контейнеров Docker. В MVP 16 логических контейнеров включают БД/Serving. **История:** от FULL C4 к ограниченному локальному стенду и требованию Security-by-Design.

**Альтернативы:** A — независимо развёртывать каждый логический компонент; B — modular FastAPI/Python с выделенными SQL/Graph/Vector/LLM и worker processes; C — один неразделённый Python script. **Предпочтение B (PROPOSED):** единые typed ports, чёткие module boundaries и независимый policy, без операционных затрат полного микросервисного ландшафта. **Риски:** слишком сильная связанность/общая точка отказа; решать contract tests, outbox и возможностью выделять hot path. **Триггер пересмотра:** измеренные p95, queue length, fault isolation, security/regulatory boundary.

**Источники:** Simon Brown, *The C4 Model*, O'Reilly 2026, Chapter 2 открытый фрагмент, https://www.oreilly.com/library/view/the-c4-model/9798341660113/ch02.html (SECTION_FRAGMENT_READ); [Structurizr Component View](https://docs.structurizr.com/dsl/cookbook/component-view/) показывает логический zoom-in, не разбиение Docker. **Измерения:** NOT_RUN. **Экономика:** B vs A должны быть посчитаны по cost per accepted result, operator-hours and DR.

## ADR-FTH-002 — Один источник контрактов Schema / OpenAPI

**Контекст:** альтернативы — копировать типы отдельно в SRS/OpenAPI/код/JSON Schema либо иметь канонический набор. **Предпочтение:** JSON Schema 2020-12 `contracts/alina-core-draft.schema.json` и OpenAPI 3.1 с $ref на типы из того же файла; Pydantic code generation/validation только после схемной квалификации. **Зависимости:** unit tests, schema validation, semantic constraints. **Риски:** внешний $ref renderer/CI tooling и несовместимость нескольких версий валидатора. **Решение:** pin tool version; contract CI parse both schema and OpenAPI, example fixtures. **Статус:** PROPOSED, validator NOT_RUN.

## ADR-FTH-003 — Манифест версии базы знаний

**Контекст:** корпус и граф постоянно обновляются. **Альтернативы:** mutable latest, immutable manifest with shared stores, physical snapshots for each version. **Предпочтение:** immutable KBVersion manifest, source/graph/index revisions and policy snapshot refs, publish/revoke gate, agent scoped binding; строгая консистентность релизного решения. **Стоимость:** `C_KB = C_storage + C_reindex + C_review + C_release + C_backup`, per KBVersion. **Критический риск:** опубликована версия, чья индексация не совпадает с digest. **Тест:** KB-T02/04/05/07, rollback and transactional publication. **Источник:** [W3C PROV-DM](https://www.w3.org/TR/prov-dm/), 2013 §§2–5, поддерживает provenance concepts, но не предписывает наше техническое решение.

## ADR-FTH-004 — Политики доступа на каждом data path

**Контекст:** source, claim, edge, embedding, summary, citations inherit restricted rights. **Альтернативы:** API-only filtering, central proxy, PEP at each retrieval/derived release with authoritative PDP. **Предпочтение:** distributed PEP + scoped PolicyDecision at IAM PDP; bounded authorization, fail closed and epoch-based revocation. **Риски:** cache coherence and high policy query load. **Формула:** `Q_policy = Q_queries×ChecksPerQuery` (для конкретной стратегии надо определить реальную независимость и cache hits). **Тест:** IAM-T02–06, RET-T04–05, KB-T05–06. **Источники:** [NIST SP 800-53, AC-3](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r5.pdf) and [OWASP LLM01](https://genai.owasp.org/llm2026/llm012026-prompt-injection/). ГОСТ/ГИС/КИИ/ПДн — отдельная матрица реальной применимости.

## ADR-FTH-005 — Выбор retrieval не по моде, а по тестам

**Контекст:** запросы точных пунктов НПА и multi-hop dependencies. **Альтернативы:** lexical, vector, hybrid, graph traversal/hybrid. **Предпочтение:** закрепить lexical/dense baseline; adaptive hybrid/graph только при доказанном выигрыше и сохранённом ACL. **Метрики:** citation accuracy, evidence recall@k, p95 and rub/accepted answer, storage growth, graph query frontier. **Тест:** RET-T01–07. **Источники:** [Lewis et al., RAG (2020)](https://papers.nips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html) и [Edge et al., GraphRAG (2024)](https://arxiv.org/abs/2404.16130), подтверждены abstracts, exact algorithms/full claims require SOURCE_SECTION_REQUIRED.

## ADR-FTH-006 — Версионированный Prompt/RAG Designer с независимой квалификацией

**Контекст:** знания не превращаются автоматически в качественного агента. **Альтернативы:** один ручной prompt, непрерывное необоснованное auto-prompt, candidate generation+fixed eval, fine-tuning by default. **Предпочтение:** версии Prompt/RAG и проверенный AgentDesignManifest, изоляция DEV от закрытого TEST, независимое утверждение и риск prompt injection. **Оценка:** `CostPerAcceptedAgentDesign = C_design+C_eval+C_approval+C_requalification` / number independently accepted designs. **Тест:** AGD-T01–08. **Источник:** [OWASP LLM01](https://genai.owasp.org/llm2026/llm012026-prompt-injection/) and [NIST SSDF](https://csrc.nist.gov/pubs/sp/800/218/final), security principles; точная модель ALINA — собственный проект.

## ADR-FTH-007 — Размещение и экономика по фактической нагрузке

**Контекст:** локальная RTX3060 12GB и возможное корпоративное расширение, но реального customer workload/SLO пока нет. **Альтернативы:** один host, отдельные workers/GPU, HA cluster, K8s/high-load, regulated overlay only when legally applicable. **Предпочтение:** измеряемый путь DEP-0→DEP-1→DEP-2/3, отдельный DEP-4 после классификации. **Формулы:** `N_replica >= ceil(peak_workload/measured_sustainable_per_replica)`, с HA reserve и профилем очередей; GPU prefill/cache independently measured. **Экономика:** CAPEX/maintenance+power/cooling+staff+backup+security and RTO/RPO; compute rub/accepted answer and rub/approved KB only with input quotes. **Источники:** [Google SRE capacity planning](https://sre.google/sre-book/service-best-practices/), [FinOps Unit Economics](https://www.finops.org/framework/capabilities/unit-economics/), [vLLM optimization](https://docs.vllm.ai/en/latest/configuration/optimization/). **Benchmarks NOT_RUN**.

## ADR-FTH-008 — Нормативные профили как параметры архитектуры

**Контекст:** ALINA может использоваться с ПДн, как ГИС или в контуре ЗОКИИ; это разные основания и объекты требований. **Альтернативы:** автоматически заявить полное соответствие или вести applicability-to-control matrix. **Предпочтение:** проверяемые профили P-PDN/P-GIS/P-KII, вариант комбинирования требований с отдельной нормативной редакцией и датой действия. **Источник:** [регуляторная карта](ALINA_RU_GIS_KII_PDN_GOST_REQUIREMENTS_v0.1.md). **Невыполнено:** точная clause-by-clause нормативная экспертиза, категорирование, класс/статус системы, аттестация. **Gate:** ни проектная схема, ни ведомость ПМИ не заменяет фактическую аттестацию.

## Журнал решений и итог

| ID | Design choice | Evidence status | Signoff |
|---|---|---|---|
| 001–008 | все решения описаны выше | analytical/proposal; quant/runtime qualification pending | ARCHITECT_REVIEW_REQUIRED |

**Переход к исполнению:** только после согласования baseline requirement sources, machine schema validation и независимого архитектора/ИБ. ADR можно пересмотреть при подтверждённом изменении бизнес-нагрузки, нормативного статуса или test evidence.

## Решение первой итерации — 07.12.2026
В рамках поручения владельца завершить восемь пунктов заключительного плана принимаем ADR-001–008 как рабочие проектные решения первой итерации (ITERATION_1_DESIGN_ACCEPTED), не как независимое утверждение или квалификацию. 005,007 утверждают метод выбора, не победителя эксперимента; 008 не подтверждает регуляторное соответствие. 004 требует доказательства ACL/revocation, 003 — атомарности публикации. Независимое согласование остаётся открытым. Для ADR-002 последующий CI 47847801523 подтвердил bundled OpenAPI и 14 схем, 44 теста; runtime не проверен. Формула ADR-006 уточняется: (C_design+C_eval+C_approval+C_requalification)/N_accepted, N=0 — N/A. Все остальные открытые ограничения сохраняются. Источники и редакции подлежат отдельной проверке. Изменение решений — новой записью ADR с причиной и evidence.
