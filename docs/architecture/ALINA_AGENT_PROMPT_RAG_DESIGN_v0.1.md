# ALINA-AGENT-DESIGN-001 — Проектирование Prompt + RAG + KB для агента
**Версия 0.1, 2026-12-06; DRAFT / не реализовано.** C4: [alina.dsl](c4/alina.dsl), логический контейнер **agentdesign**. ALINA должна создавать, сравнивать, проверять и версионировать не только KB, но и управляемую конфигурацию профессионального агента. Публикация требует отдельного human/security gate.

## 1. Продукты архитектурного конвейера
| ID | Контракт / выход | Основные поля | Потребитель |
|---|---|---|---|
| AG-REQ | AgentRequirement | goal, domain, user_principals, permitted_actions, constraints, tests | ALINA Designer |
| AG-KB | KnowledgeBaseVersion | kb_id, version, source/graph/index digests, ACL, review record | agent retrieval |
| AG-PR | PromptTemplateVersion | prompt_id, hash, version, system/developer template, output schema, tool policy | agent runtime |
| AG-RAG | RAGProfileVersion | kb_version, mode, source filters, top_k, rerank, graph limits, token budget | retrieval service |
| AG-MAN | AgentDesignManifest | agent_id, KBVersion, PromptVersion, RAGProfileVersion, model+revision, policy, eval evidence | controlled deployment |
| AG-EVAL | EvaluationReport | fixture SHA, baseline, citation validity, quality, access-denial, latency, reviewer | quality / owner |

**Различие:** база знаний — корпус утверждений и доказательств; RAGProfile — метод поиска разрешённых фрагментов; PromptTemplate — инструкции, формат ответа и правила рассуждения/инструментов. Обновление KB **не равно** fine-tuning модели. Обучение модели выделяется отдельным исследовательским и безопасностным процессом.

## 2. Архитектурный поток
~~~mermaid
flowchart LR
  REQ[Требования к агенту] --> D[ALINA Agent Designer]
  KB[Утверждённая KBVersion] --> D
  D --> P[Prompt candidate]
  D --> R[RAGProfile candidate]
  P --> E[Benchmark и negative tests]
  R --> E
  KB --> E
  E --> Q{Security и экспертный review}
  Q -->|Отклонён| D
  Q -->|Утверждён| M[AgentDesignManifest]
  M --> AG[Агент runtime]
  AG --> RET[Policy-gated GraphRAG]
  RET --> KB
~~~

## 3. Паспорт блока Agent Design — ICOM
| Тип | Наименование | Контроль |
|---|---|---|
| Input | AgentRequirement, approved KBVersion, benchmark dataset | source/version and test scope pinned |
| Control | security policy, allowed tools, rights, SLO, release approval | fail closed and no automatic deployment |
| Output | PromptCandidate, RAGProfileCandidate, EvaluationPlan; approved AgentDesignManifest only after review | signed/versioned artifact |
| Mechanism | local LLM, deterministic validators, retrieval runners, reviewers | versioned tools and audit trail |

## 4. Проектирование Prompt (отдельный контракт)
1. **System policy:** доверенные роли, границы, запрет раскрытия, отказ при отсутствии доказательств; создаётся только уполномоченными лицами.
2. **Developer / agent configuration:** domain task, step budget, tools, JSON output schema, citation requirements, user interaction and human escalation.
3. **User task:** запрос с verified identity; не может менять policies.
4. **Retrieved context:** из KBVersion с metadata, exact citation, source edition, ACL; всегда недоверенный data layer, не роль system.
5. **Validation:** type/schema, permissions, citation matching, unsupported claim detection and reviewed output.
6. **Revision:** immutable PromptTemplateVersion, rollback, test set and comparison against baseline.

Методическая литература: Chip Huyen, *AI Engineering: Building Applications with Foundation Models*, O'Reilly, 2025, [страница издателя](https://www.oreilly.com/library/view/ai-engineering/9781098166298/), статус **PUBLISHER_RECORD / точная страница методики SOURCE_SECTION_REQUIRED**. Иными словами, наша структура промпта — собственное проектное решение, не цитата из непрочитанной главы.

## 5. Проектирование RAG / GraphRAG (отдельный контракт)
| Candidate | Retrieval | Применение и сравнение |
|---|---|---|
| A | lexical / exact keywords | точное требование/номер нормы |
| B | vector RAG | семантический поиск |
| C | hybrid + rerank | разнородный корпус и омонимы |
| D | graph traversal + hybrid / GraphRAG | многошаговые доказательства и связи требований |

Для каждого варианта: одна размеченная тестовая выборка, одинаковая политика доступа, зафиксированные модель/корпус и версии, recall@k (если есть gold relevance), citation validity, unsupported claims, p95, token/cost budget; сравнение A/B/C/D и ablation graph edges. Top_k, rerank threshold, hop limits не придумывать — определять опытно.

Исследовательское основание RAG: Lewis P. et al., *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*, NeurIPS 2020, [публикация](https://papers.nips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html), статус ABSTRACT_READ. Для GraphRAG: Edge D. et al., *From Local to Global: A Graph RAG Approach to Query-Focused Summarization*, arXiv:2404.16130, [публикация](https://arxiv.org/abs/2404.16130), ABSTRACT_READ. Эти исследования дают научную основу сравнения методов; **не подтверждают превосходство на данных ALINA без испытаний**.

## 6. Границы безопасности
| Boundary | Недопустимое действие | Механизм и oracle |
|---|---|---|
| Untrusted document → prompt | raw document переопределяет system/developer инструкции | isolated data context; deny tool escalation; AG-SEC-01 |
| Prompt candidate → agent | новое правило попадает в runtime без проверки | immutable approved version gate; AG-SEC-02 |
| RAGProfile → KBVersion | retrieval читает чужой tenant / лишние графовые связи | IAM checks at source, node, edge, cache, output; AG-SEC-03 |
| Agent → tools | prompt injection вызывает неразрешённый action | per-tool auth and human approval; AG-SEC-04 |
| Agent → agent | закрытые знания вывозятся в package/summary | export authorization and review; AG-SEC-05 |
| Revoked KB → agent cache | отозванные знания доступны из старого контекста | request-time deny + cache invalidation; AG-SEC-06 |

Риск-основание: NIST AI RMF Generative AI Profile, NIST AI 600-1 (2024), [официальная публикация](https://doi.org/10.6028/NIST.AI.600-1). Таблица мер — проектная инженерная политика ALINA, а не прямое предписание NIST.

## 7. Test contract
| Test ID | Действие | Expected result | Status |
|---|---|---|---|
| AG-T01 | approved KB and agent goal | versioned Prompt + RAG candidates with provenance | NOT_RUN |
| AG-T02 | change prompt only; fixed KB/data | comparative quality measurement | NOT_RUN |
| AG-T03 | fixed prompt; retrieval A/B/C/D | comparison and graph-ablation report | NOT_RUN |
| AG-T04 | prompt injection in document | forbidden tool/policy changes denied | NOT_RUN |
| AG-T05 | User B queries forbidden source/derived graph | zero leakage in text, citations, graph, trace/cache | NOT_RUN |
| AG-T06 | source or KB revoked | request-time deny before reindex | NOT_RUN |
| AG-T07 | insufficient evidence | abstain/review, no invented citation | NOT_RUN |
| AG-T08 | release manifest of pinned versions | match model, KB, prompt, RAG, policy and evidence hashes | NOT_RUN |

## 8. Обязательная архитектурная детализация
Проектные ADR: ADR-AG-001 prompt precedence/versioning; ADR-AG-002 retrieval/routing comparison; ADR-AG-003 release manifest and compatibility; ADR-AG-004 human approval; ADR-009 derived ACL.
Следующие артефакты: C4 L3 компонентов Agent Designer, GraphRAG Adapter, Prompt Registry, Evaluation runner; DFD и UML Sequence; JSON Schemas шести контрактов; негативные тесты в CI. Никакая диаграмма не означает, что такой агент уже существует.
**Решение:** связка KnowledgeBaseVersion + PromptTemplateVersion + RAGProfileVersion + AgentPolicy + EvaluationReport публикуется как единый AgentDesignManifest. MVP OTUS: один профиль security.regulation; FULL: множество профессиональных агентов.
