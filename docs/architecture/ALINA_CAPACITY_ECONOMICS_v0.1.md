# FATHER-ALINA-CAPACITY-ECONOMICS-001 — Расчёты нагрузки, масштабирования и размещения

**v0.1 · 2026-12-07 · DESIGN ESTIMATES, NOT MEASUREMENTS.** Проектные сценарии, единицы измерения, формулы, ограничения, варианты размещения и экономика всех ступеней роста. Вся численная нагрузка ниже — **пример допущений для расчётного стенда**, не требования заказчика и не достигнутые показатели ALINA. Базовый программный декомпозитор: [ALINA_PROGRAM_BLOCKS_AND_BUILD_PLAN](ALINA_PROGRAM_BLOCKS_AND_BUILD_PLAN_v0.1.md).

## 1. Разделяем независимые классы нагрузки

| Workload ID | Unit | Что означает | Сигнал для масштабирования | Проверка |
|---|---|---|---|---|
| WL-API | requests/s | health, auth, metadata, отправка/получение задач, кэш | p95 CPU, request latency, queue | k6/Locust request traces |
| WL-INGEST | pages/day | PDF/OCR/layout/таблицы/изображения | page backlog, OCR sec/page, CPU/RAM | per-page exact region fixture |
| WL-EMBED | tokens/day | индексирование текстов/изображений | tokens/sec, embedding backlog, index growth | reproducible corpus import |
| WL-RETRIEVAL | queries/s | lexical/vector/graph multi-hop, rerank | qps, p95, graph visited edges | baseline RAG vs GraphRAG |
| WL-LLM | input and output tokens/s | inference: prefill, decode, KV cache, concurrent sessions | TTFT, TPOT, queue, GPU memory | actual model/quant/engine benchmark |
| WL-KB | KB versions/day and revoke latency | snapshot/approval/manifest/derived index | publish queue and deny-at-read | revocation audit |
| WL-AUDIT | bytes/events per day | trace, provenance, audit, evidence | ingest rate, disk utilization, retention | log-redaction and restore |
| WL-STORAGE | GiB/TiB | raw + derived + graph/vector + index + backups | growth/day, IO latency, backup window | volume + restore tests |

**Параметры и допущения**, не один RPS для всей системы: день занятости 8 часов, пик/среднее=5, безопасная занятость полезного throughput=70%, средний output=400 tokens/answer; OCR условно 1.5 s/page на один worker, окно batch обработки 6 часов, занятость=70%. Эти числа нужны только для математического примера и **должны заменяться замерами**.

## 2. Локальный расчёт спроса LLM (пример, не размер оборудования)

Определение: `T_effective_req = answers_per_day × output_tokens_per_answer × peak_factor / (busy_hours×3600×utilization)`, единица: **output tokens/s совокупной необходимой пиковой производительности**. Формула не учитывает prefill/input tokens, prompt caching, разные контексты, распределение длины ответа, scheduler и memory constraints — их учитывать отдельно в профильном benchmark, до принятия sizing.

| Сценарий | Ответов/день (проектное допущение) | Средняя потребность выходных tokens/s | Пиковая потребность при ×5 и запасе 30% | Вывод |
|---|---:|---:|---:|---|
| S0 | 100 | 1.39 | 9.92 | benchmark single GPU / local serving |
| S1 | 1,000 | 13.89 | 99.21 | без замеров нельзя гарантировать RTX 3060 |
| S2 | 10,000 | 138.89 | 992.06 | исследовать несколько реплик/узлов |
| S3 | 100,000 | 1,388.89 | 9,920.63 | требуется отдельный capacity architecture and DR |
| S4 | variable > S3 | scenario-specific | measured | enterprise/regulated footprint, not linear extrapolation |

Например, S1: `1000×400×5 / (8×3600×0.7) = 99.2063 output tokens/s`. Это **спрос**, а не скорость какого-либо LLM. Обязателен эксперимент `TTFT, output_tps, prefill_tps, p95 end-to-end, actual VRAM` для модель/движок/квантизация/длина контекста, при каждом изменении конфигурации.

**Input tokens:** `PrefillDemand = Answers/day × avg_input_tokens × peak_factor / window_s / util`, рассчитывается отдельно. Время ответа приблизительно включает `queue + retrieval + TTFT + output_tokens × TPOT + review`; фактический p95 нельзя получать сложением средних компонентных latency.

**GPU RAM:** `VRAM_total ≈ weights + KV cache + activations/runtime + fragmentation/headroom`, а для (L) слоёв KV: `KV_bytes ≈ 2×L×n_kv_heads×head_dim×bytes_per_element×tokens_in_flight` на модели с фиксированной KV геометрией. Для grouped-query attention используем число KV-heads, а не attention heads; paged KV/scheduler и совместное размещение влияют на фактическую цифру. Требуется проверить профайлером runtime. Официальная документация vLLM описывает управление KV memory и preemption: [vLLM Optimization](https://docs.vllm.ai/en/latest/configuration/optimization/).

## 3. Расчёт OCR capacity (только пример)

`WorkerPagesPerDay = 6×3600×0.7 / 1.5 = 10080 pages/day`. Требуемое число OCR workers = `ceil(daily_pages / WorkerPagesPerDay)` (только если нагрузка равномерна по окну и CPU/IO не ограничивают).

| Сценарий | страниц/день | worker minimum (теоретический) | Предпосылки |
|---|---:|---:|---|
| S0 | 100 | 1 | batch/local |
| S1 | 1,000 | 1 | measure layout-heavy pages |
| S2 | 10,000 | 1 | 99.2% of theoretical worker capacity; operational headroom inadequate |
| S3 | 100,000 | 10 | independent OCR/queue/storage scaling |
 
**Поправка к S2:** формула показывает один worker, но при близости к пределу (10,000/10,080 = 99.2% от рассчитанной ёмкости worker) резерв и вариативность типов страниц отсутствуют. При production gate нужно добавить N+1 резерв/ошибки/пиковую подачу. На сканах, таблицах и графиках 1.5s/page часто не является применимой оценкой; реальные персентили обязательно измерить.

## 4. От этапа MVP до корпоративного размещения

| Фаза размещения | Физическая архитектура / scale | Применение и риск | Архитектурный gate |
|---|---|---|---|
| DEP-0 Локальная лаборатория | 1 Windows/WSL2/Linux host, Compose, local LLM; isolated volumes; backup to distinct disk | SPOF, не production, не аттестованная ГИС/КИИ | functional + security contract, benchmark on actual GPU |
| DEP-1 Отдельный on-prem пилот | разделить API/UI, workers, GPU inference, data stores, IAM; queue | single-site RPO/RTO targets need review | restore/drill, model/KB version, change/secret management |
| DEP-2 Отраслевой/корпоративный кластер | 2+ app instances, independent OCR/index workers, redundant ingress, HA storage/DB, GPU worker pool, load balancer | failover and tenant/policy isolation | SLO, throughput, zone failure, DR |
| DEP-3 Высокая нагрузка | distributed query routing, precomputed permitted summaries, sharding where justified, backpressure, per-tenant quotas; HA GPU | data consistency, graph/vector index drift, hot spots | load/soak/chaos, degradation tests, cost per outcome |
| DEP-4 ГИС/значимый КИИ/ПДн профиль | controlled secured zones, offline update pipeline, certified/approved components if mandated, controlled access, tailored monitoring and documentation | only after real applicability/classification, scope and threat analysis | independent security/evidence/acceptance, not educational claims |

**Границы:** TZ0 untrusted external document/client; TZ1 API/auth/IAM; TZ2 parsing/knowledge data; TZ3 approval KB; TZ4 scoped agent query; TZ5 management/ops/backup; TZ6 backup/recovery. Они пересекают физические зоны, а exact network/ports only after threat model. Локальный DEV Compose не означает, что все логические C4 контейнеры — отдельные Docker services.

## 5. Репликация и отказоустойчивость (условия, не обещания)

Входной API/worker scale горизонтально только когда функции идемпотентны и state/checkpoints вынесены из процесса; `replicas = ceil(peak_demand / measured_sustainable_capacity_per_replica)` + N+1 по принятому классу отказа. Ускорение LLM невозможно гарантировать только увеличением числа pods: дополнительно нужны GPU, load-aware scheduler, KV cache, networking и model copies. Для Kubernetes HPA учитываем CPU/custom metrics и требования к внешним адаптерам: [официальная документация](https://kubernetes.io/docs/concepts/workloads/autoscaling/). Локальная MVP может обходиться без K8s, а FULL target должен поддерживать переносимые контракты и deployment security.

RTO/RPO — **проектные SLO**, не выдуманные численные обязательства; выбрать по бизнес-функции, критичности объекта, реальным backup/restore measurements и применимому НПА. Для ГИС/КИИ/PДн применимость вынесена отдельно: [регуляторная матрица](ALINA_RU_GIS_KII_PDN_GOST_REQUIREMENTS_v0.1.md).

## 6. Полный TCO и экономика

`TCO_horizon = CAPEX_amortized + (OPEX_energy + cooling + staff + support + licensing + facilities + backups + network + security + depreciation/risk allowance)×horizon_months + migration/DR capex`, не складывать CAPEX purchase и amortized CAPEX дважды: определить бухгалтерскую и денежную модель отдельно.

`CostPerQualifiedAnswer = FullAllocatedCost / independently_accepted_answers`; `CostPerPublishedKB = FullAllocatedCostForKBLifecycle / accepted_published_KB_versions`. Экономику нельзя свести к ₽/token: полезный ответ с доказательствами и приёмкой — продуктовая единица. FinOps Foundation Unit Economics прямо рекомендует привязывать расходы к бизнес-единицам и outcome metrics: [FinOps Unit Economics](https://www.finops.org/framework/capabilities/unit-economics/).

**Ежемесячный пример (все суммы — незаполненные параметры, никаких рыночных цен):**
`MonthlyCashCost = Electricity_kWh×Tariff_RUB_per_kWh + StaffHours×StaffRate + Maintenance + Licenses + Hosting + Security + Backup + Support`. 
`MonthlyAllocatedCost = MonthlyCashCost + CAPEX_RUB / DepreciationMonths`. 
`CostPerAcceptedAnswer = MonthlyAllocatedCost / max(1, AcceptedAnswers)` **только если AcceptedAnswers>0**, иначе метрика **UNDEFINED**, а не «0 ₽». 
`ROI = (verified_human_hours_saved×approved_hour_rate - incremental_cost) / investment`, **только с измеренной экономией труда и известной базой**, иначе «NOT_ESTIMATED».

**Сравнение архитектурных вариантов для заказчика:** DEP-0 Compose vs DEP-1 isolated pilot vs DEP-2 on-prem cluster vs DEP-3 high-load placement; итог по CAPEX, OPEX, доступности, соблюдению прав, сложности поддержки, цене принятого результата и рискам. «Облако дешевле» или «собственная GPU дешевле» не утверждать без фактических котировок и расчёта загрузки.

## 7. Перфоманс-сценарий OTUS 10 000 RPS / <200ms

Эта нагрузка из учебного примера должна быть формализована как **отдельный тест лёгкого API/cache (WL-API)**. При 10k RPS и 200ms на уровне среднего steady-state Little's Law даёт `L = 10,000×0.2=2000` средних in-flight запросов — не capacity-план LLM и не гарантия p95. Для LLM различать queueing, TTFT, generation time и tokens/s. Нужен отдельный workload mix и точная доля cache-hit. Отчёт должен содержать load generator, seed, trace, percentile, error budget и raw results.

Для источника принципа **тестировать реальную ёмкость**: Google SRE, [Service Best Practices — Capacity Planning](https://sre.google/sre-book/service-best-practices/), рекомендует resource-to-capacity ratio основывать на load testing, а не прошлых догадках. <https://sre.google/sre-book/service-best-practices/>.

## 8. Жизненный цикл размещения и экономика каждого этапа

| Gate | Структура | Измеряемые выходы | Документы |
|---|---|---|---|
| G0 | Source/REQ | original OTUS, ГОСТ/НПА, business workload personas | BRD/SRS/RTM/SourceRegister |
| G1 | Architecture HLD | full C4, data categories, NFR target, deployment alternatives | C4/IDEF0/DFD/ADR |
| G2 | LLD | service ownership, I/O, data model, interfaces, quotas | C4 L3/UML/ER/OpenAPI |
| G3 | Pilot qualification | actual CPU/GPU/RAM/storage, throughput/TTFT, quality and ACL negatives | benchmark/ПМИ/IR/backup |
| G4 | Scale qualification | replica sizing by measured capacity, storage growth, headroom, DR | sizing/TCO/Load profile |
| G5 | Regulated production | legal applicability, certified controls as required, independent acceptance | compliance matrix/evidence/attestation when required |
| G6 | Expansion/retirement | model upgrade, corpus migration, cost/benefit, retention, secure destruction | ADR/FinOps/requalification |

**Незакрытые данные:** origin ingestion mix, proportion scanned pages/tables, exact model/engine/quant, distribution of input/output tokens, real peak factor, business SLO, source retention, data classification, GPU and storage prices, operational staffing, network topology, real threat model. Until captured these are sizing assumptions, not an approved bill of materials.

## 9. Источники по месту

- vLLM, [Optimization & Tuning](https://docs.vllm.ai/en/latest/configuration/optimization/) — KV/cache memory and runtime scheduling.
- Kubernetes, [Autoscaling Workloads](https://kubernetes.io/docs/concepts/workloads/autoscaling/) — HPA and metrics; GPU serving scale separate.
- Google, [SRE Service Best Practices: Capacity Planning](https://sre.google/sre-book/service-best-practices/) — independent load testing evidence.
- FinOps Foundation, [Unit Economics](https://www.finops.org/framework/capabilities/unit-economics/) — outcome-based cost measures.
- OTUS derived architecture pack (27.11.2026), PDF p.2–4, [registered source](ALINA_OTUS_01_31_SOURCE_TRACE_v0.1.md). Этот документ — пользовательская сводка, **не первичная лекция**.
