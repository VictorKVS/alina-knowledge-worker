# FATHER-ALINA-ENGINEERING-MASTER-PLAN-001 — Программа проектирования, расчётов и выпуска

**Версия 0.1 · 2026-12-07 · DRAFT / EXECUTION PLAN.** Полный корпоративный инженерный проект: план функционально достаточной ALINA для OTUS MVP, целевые варианты FULL для последующего on-prem/регулируемого внедрения, инженерно-экономическое решение заказчика. Не подменяет утверждённое ТЗ заказчика; масштаб и ГОСТ/ГИС/КИИ/ПДн применяются через verified source/requirement.

## 1. Единая архитектурная цепочка

~~~mermaid
flowchart LR
 S["OTUS 01–31 + литература + ГОСТ/НПА"] --> R["BRD/SRS/NFR/RTM"]
 R --> A["IDEF0 / C4 / DFD / ER / ADR"]
 A --> B["Паспорта 22 блоков / API / схемы"]
 B --> M["Сценарии нагрузки и модель ресурсов"]
 M --> DEP["Размещение / отказоустойчивость / безопасность"]
 DEP --> FIN["TCO / цена принятого результата"]
 FIN --> Q["ПМИ / evidence / архитектурная экспертиза"]
 Q --> |Review APPROVED| DEV["Контролируемое MVP-внедрение"]
~~~

## 2. Пакет документов, который должен убедить профессионального архитектора

| Комплект | Инженерный ответ | Исходники / проверка | Статус |
|---|---|---|---|
| Volume 0 — Sources | Почему требование существует; версия, пункт, применимость | OTUS-31, книги, ГОСТ, НПА | INITIAL_REGISTER |
| Volume 1 — Business / System | Для кого, зачем, какие функции/данные и юридические границы | BRD/SRS/RTM, BPMN/DMN | DRAFT |
| Volume 2 — Architecture | Где границы ответственности/данных/доверия | IDEF0/C4/DFD/ER/UML/ADR | DRAFT |
| Volume 3 — Design / Code Contracts | Из каких пакетов состоит система, все I/O/errors/algorithms | [22 блока](ALINA_PROGRAM_BLOCKS_AND_BUILD_PLAN_v0.1.md), OpenAPI, JSON Schema | BLOCK_REGISTER; CONTRACTS TODO |
| Volume 4 — Capacity | Какая нагрузка, какой bottleneck, сколько CPU/GPU/RAM/SSD | [Расчётная модель](ALINA_CAPACITY_ECONOMICS_v0.1.md), [исполняемый калькулятор](../../tools/architecture/capacity_model.py) | ASSUMPTIONS_ONLY |
| Volume 5 — Deployment/DR | Где запускать, как разделить по зонам, как резервировать | FULL/MVP topology, failure matrix, deployment manifests | TODO |
| Volume 6 — Security & Compliance | Какие нормы применяются и как доказывается мера | regulatory clauses, DFD, ACL, threat model, evidence | SOURCE/APPLICABILITY_PENDING |
| Volume 7 — Economics | Что стоит каждая архитектура и когда выгодно масштабироваться | Cost ledger, TCO, alternative economics, risk sensitivity | PARAMETRIC |
| Volume 8 — Test/Qualification | Какая тестовая методика доказала свойства | ПМИ, datasets, test scripts, hashes, benchmarks | NOT_RUN |
| Volume 9 — Arch Review/Handoff | Какое решение принято, недостатки, замеры, roadmap | ADR approval, review report, signed releases | NOT_APPROVED |

## 3. Пошаговые этапы и граничные критерии

| Phase | Зависит от | Артефакты для архитектора/заказчика | Exit gate |
|---|---|---|---|
| P0 SOURCE+SCOPE | Первичные документы | 31 урок, нормативная applicability, business actors, workloads, constraints | Нет неподтверждённой нормы как обязательного требования |
| P1 HLD | P0 preliminary | C4 FULL, zones, features, security, risk, ADR modularity | Полнота функций и security interfaces |
| P2 LLD | P1 | C4 L3, UML Sequence/State, component and data/ABI contracts | 100% MVP boundaries have typed I/O & negative tests |
| P3 DATA/AI | P2 | Graph ontology, ingestion, provenances, KB, prompt/RAG design | E2E grounded demo and versioned KB design |
| P4 CAPACITY | P2+bench conditions | measured per-worker throughput, storage, latency, concurrency | workload-specific bottleneck model validated |
| P5 DEPLOYMENT | P4+threat/applicability | 5 deployment tiers, storage/DR/security placement, GPU selection | restore/no-egress/ACL and failure plan verified |
| P6 FINOPS | P4/P5+supplier inputs | capex/opex quotes, amortization/cashflow, per-case economics, sensitivity | client alternatives and decision matrix |
| P7 QUALIFY | P3–P6 | ПМИ, gold sets, security tests, 10k API test separately, signed evidence | independent PASS/recorded failures |
| P8 RELEASE | approved P7 | MVP Git tags, SBOM, deployment/runbook, maintenance and roadmap | human signed acceptance, no unearned QUALIFIED |

Стадии параллельны, но **P8 gate требует P0–P7 evidence**. Рабочий приоритет: закончить source→REQ matrix и машинные контракты CMP-01/02/05/08/09/11/12/14 перед высоким уровнем документации будущих подсистем.

## 4. Размещение FULL/MVP на разных стадиях

~~~mermaid
flowchart TB
 subgraph T0["DEP-0: локальный MVP"]
  U0["Web/API + policy + agent (modular)"] --> D0["Local SQL/Graph/Vector/Object"]
  U0 --> G0["Local GPU inference"]
 end
 subgraph T1["DEP-1: on-prem пилот"]
  A1["Gateway/IAM"] --> B1["Document + KB/Agent workers"]
  B1 --> DB1["DB/Graph/Vector/Object"]
  B1 --> GPU1["Isolated GPU serving"]
 end
 subgraph T2["DEP-2/3: корпоративный кластер"]
  LB["Load balancer + security"] --> API2["API replicas"]
  API2 --> Q2["Task queue / independent workers"]
  Q2 --> DATA2["HA data storage + authorized indexes"]
  Q2 --> GPU2["GPU inference pool + model versioning"]
  API2 --> REVIEW2["Review/KB approval"]
 end
 subgraph T3["DEP-4: регулируемый профиль"]
  P["Формально определённая ГИС/КИИ/ПДн граница"] --> SEC["Controls / audit / segregation / qualified release"]
  SEC --> CORE["Segregated deployment of approved functions"]
 end
~~~

**Рисунок — архитектурные альтернативы, не фактическая схема сети и не формальная deployment model.** Для отдельного объекта должны быть установлены оператор/класс/категория/граница защиты. Переход между вариантами требует ADR о стоимости, отказоустойчивости, масштабе, совместимости и регуляторной применимости.

## 5. Перечень необходимых измерений

| Subsystem | Измерить физически | Метрика / решение |
|---|---|---|
| API/IAM | auth and lightweight request at 10k RPS (OTUS scenario) | p50/p95/p99, errors, in-flight, CPU |
| OCR/layout | page/s by class: scan/text/table/figure | throughput/workers/batch backlog |
| LLM | exact quant/model/engine/context on actual GPU | TTFT, TPOT, tokens/s, VRAM, OOM rate |
| GraphRAG | same corpus BM25/dense/hybrid/graph | recall, answer grounding, graph path, p95 |
| KB version / revoke | source→KB publish and deny-at-read timing | blocked stale cache, evidence |
| Storage & backup | indexing, snapshot, restore and IO | growth/TiB, RPO/RTO measured |
| Security | Users A/B, tenants, tool injection, egress | 0 critical disclosure, audit evidence |
| Finance | site energy, capex offers, staff, licenses/support | RUB/accepted answer, cost/KB version |

## 6. Источники, непосредственно обосновывающие выбранные проверки

- Google SRE, [Capacity Planning](https://sre.google/sre-book/service-best-practices/) — реальные нагрузочные испытания связывают ресурсы с ёмкостью; расчетная таблица не является benchmark.
- [vLLM Optimization and Tuning](https://docs.vllm.ai/en/latest/configuration/optimization/) — model and KV memory are configuration-dependent.
- Kubernetes [Autoscaling Workloads](https://kubernetes.io/docs/concepts/workloads/autoscaling/) — репликация API/worker по наблюдаемым метрикам, а не магическое ускорение одного GPU.
- FinOps [Unit Economics](https://www.finops.org/framework/capabilities/unit-economics/) — стоимость полезной единицы и исходные затраты; выбор ₽/принятый ответ и ₽/квалифицированная KB — наше проектное решение.
- [OTUS source map](ALINA_OTUS_01_31_SOURCE_TRACE_v0.1.md), derived pack PDF p.2–5, **summary only**; юридическая [матрица](ALINA_RU_GIS_KII_PDN_GOST_REQUIREMENTS_v0.1.md), exact clauses pending.

## 7. Незавершённые действия: фиксировать до review

- Каждый CMP должен получить оригинальную C4 L3 модель, OpenAPI/JSON Schema и unit/integration/negative/e2e тесты; сейчас есть реестр/паспорт, не код.
- Запустить калькулятор [capacity_model.py](../../tools/architecture/capacity_model.py) с [примером предположений](models/capacity_scenarios_v0.1.json), приложить stdout и CI evidence. Исходник есть; запуск CI пока **NOT_RUN**.
- После реальных измерений заполнить численный GPU/node sizing и цены; до этого любые стоимости или числа серверов в коммерческом варианте запрещено выдавать за факт.
- Зафиксировать решения по ГИС/КИИ/ПДн и ГОСТ по точно применимой редакции и классификации объекта; учебная ALINA не аттестована.


## 8. Решения должны иметь хронологию, первоисточники и полную арифметику (07.12.2026)

Каждый том 0–9 и каждый из 22 CMP регламентируется [FATHER-ARCH-DESIGN-HISTORY-001](FATHER_ARCHITECTURE_HISTORY_AND_EVIDENCE_STANDARD_v0.1.md). История разработки, голос архитектора и критика вариантов должны находиться **в самом документе**, не только в Git history и отдельном ADR. На всех ступенях: SOURCE/REQ → HISTORY → ALTERNATIVES → FORMULAS/MEASUREMENTS → ARCH_DECISION → C4/API/SECURITY → TCO → TEST → REVIEW. Все формулы без источника имеют статус PROJECT_DERIVATION с явным выводом и допущениями.

**Эталон заполнения:** [FATHER-ADR-CALC-001](FATHER_ARCHITECT_DECISION_CALC_EXAMPLE_v0.1.md): OTUS 10k RPS/200ms, различие LLM и API, закон Литтла и условия его применения, output token demand, GPU replicas только после измерения, TCO/FinOps, 4 альтернативы и история вердикта. Старые документы с неполным изложением не объявлять переписанными; они должны пройти последовательный аудит DOC-HIST-001.


## 9. Детальная программа по всем пунктам FATHER (07.12.2026)

Установлена обязательная [матрица 22 CMP](FATHER_ALL_22_COMPONENTS_DETAILED_EXECUTION_v0.1.md) — для каждого компонента история и source, альтернативы, алгоритм, схемы, расчёт нагрузки, размещение и экономика, ИБ, тесты и критерии закрытия. Выпущены первые четыре расширенных архитектурных досье:

- [CMP-02 — IAM / Policy](FATHER_CMP02_IAM_POLICY_ARCHITECT_DECISION_v0.1.md): выбор local PDP+distributed PEP, source/derived ACL, revocation, тесты отказов;
- [CMP-14 — KB Lifecycle](FATHER_CMP14_KB_LIFECYCLE_ARCHITECT_DECISION_v0.1.md): immutable KB manifests vs mutable DB vs physical snapshots, release gate и отзыв;
- [CMP-08/09 — Retrieval / GraphRAG](FATHER_CMP08_09_GRAPHRAG_ARCHITECT_DECISION_v0.1.md): сравнение lexical/vector/hybrid/graph, graph traversal и стоимость;
- [CMP-11/12 — Prompt/RAG Designer](FATHER_CMP11_12_PROMPT_RAG_DESIGNER_ARCHITECT_DECISION_v0.1.md): дизайн AgentRequirement→Prompt/RAG candidates→independent Eval→AgentDesignManifest.

Все паспорта содержат фактическую цепочку предпроектных обоснований и **проектную** историю; ссылки и краткие ограничения источников, альтернативы, спецификацию I/O, CALC-ID, рост по DEP, финансовые статьи и позитивные/негативные сценарии. Система ещё не реализована, измерения не проводились.

Документальный структурный gate: [test_father_design_dossiers.py](../../tests/architecture/test_father_design_dossiers.py) — проверка наличия основных разделов, вариантов, тестов и статуса; **не равна** проверке истинности выводов и **не запускалась в CI**. Открыт ретроспективный [аудит](FATHER_DOCUMENT_HISTORY_AUDIT_v0.1.md).


## 10. Архитектурный комплект для PRE-REVIEW (07.12.2026)

- [Одна C4 модель](c4/alina.dsl) теперь включает 6 C4 L3 views и 28 отдельных компонентов сверх ранее созданных L1/L2; они концептуальные и подлежат официальной DSL validation/export.
- [UML Sequence / Security DFD / ER / Deployment](FATHER_ALINA_L3_SEQUENCE_DFD_ER_DEPLOYMENT_v0.1.md): публикация KB, agent scoped retrieval, отзыв до reindex и режимы размещения.
- [Контракты JSON Schema 2020-12](contracts/alina-core-draft.schema.json): 14 дефиниций; [OpenAPI 3.1](contracts/alina-architecture.openapi.yaml): 7 предлагаемых endpoints, ссылки на единый schema-source; [контрактные тесты](../../tests/architecture/test_father_arch_contracts.py) как код, CI NOT_RUN.
- [Восемь ADR](FATHER_ALINA_ADR_DECISIONS_BUNDLE_v0.1.md): границы, безопасное распространение знаний, разбиение, выбор RAG, версия KB, экономика и нормативные профили — всё PROPOSED.
- [Architecture Review & Handoff](FATHER_ALINA_ARCHITECTURE_REVIEW_HANDOFF_v0.1.md): матрица требование→компонент→контракт→тест, десять критических замечаний, критерии G-A…G-F для утверждения.

**Статус:** PRE-REVIEW PACKAGE PREPARED; не полноценный APPROVED/QUALIFIED. До формального закрытия блока архитектора требуются исходные материалы, точные нормативные пункты, official C4 validate/render, схемные+runtime tests, независимое архитектурное согласование и измеренный sizing/экономика.
