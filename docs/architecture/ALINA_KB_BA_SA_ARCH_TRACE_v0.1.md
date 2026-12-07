# ALINA-KB-BA-SA-ARCH-001 — Сквозная постановка задачи создания базы знаний для агента

**Версия:** 0.1 · **Дата:** 2026-12-07 · **Статус:** DRAFT / TRACEABILITY PROPOSAL.

**Связанные ветки:** [бизнес- и системный анализ PR #8](https://github.com/VictorKVS/alina-knowledge-worker/pull/8), [архитектура PR #10](https://github.com/VictorKVS/alina-knowledge-worker/pull/10).

**Первичный подробный документ постановки задачи, BR, SYS и RTM:** [ALINA-KB-TRACE-001](https://github.com/VictorKVS/alina-knowledge-worker/blob/docs/alina-architecture-album-v0.1/docs/architecture/album/ALINA_KB_REQUIREMENTS_END_TO_END_v0.1.md).

## 1. Системное назначение
ALINA решает три связанные задачи: (1) анализирует разрешённые знания для собственных ответов; (2) производит, оценивает, версионирует и публикует отдельные KBVersion для профессиональных агентов; (3) проектирует и испытывает PromptVersion, RetrievalManifest/GraphRAG и AgentPolicy под конкретный AgentRequirement.

**Выпускаемый продукт:** утверждённая, ограниченная по полномочиям KnowledgeBaseVersion плюс при необходимости AgentDesignManifest с версионированными KB, Prompt, RAG, моделью, инструментами, политикой и EvidencePassport. Черновое извлечение и создание графа не равны публикации. Дообучение весов LLM — отдельно.

## 2. Существующие ID и связи (не перенумеровывать)

| Поток | Бизнес / процесс PR #8 | Системные требования PR #8 | C4 PR #10 | Тест |
|---|---|---|---|---|
| Заказ и мандат | BR-21-18/19, I01–I03 | SYS-G19, proposed SYS-KB-01, D50 | agentdesign + iam | KB-T01 |
| Источники и доказательства | BR-21-01–07, I04/I05 | proposed SYS-KB-02, SourceVersion/EvidenceLink | ingest + evidence + blobs | KB-T02/03 |
| Создать KB Candidate и версию | BR-21-15/19, FR-PE04/06, I06/I10 | proposed SYS-KB-03, KBVersion | kb + graph + metadata | KB-T04 |
| Prompt/RAG | BR-21-19, FR-PE01–03, I03/I08/I09 | SYS-G19, proposed SYS-KB-04/09, D52/D54/D56 | agentdesign + retrieval + quality | KB-T05/06/11 |
| Квалификация и публикация | BR-21-16/17/20, I11–I16 | SYS-G20, proposed SYS-KB-06, D57 EvidencePassport | quality + kb + iam | KB-T07 |
| Привязка агента и разрешённая выдача | BR-21-15/17/22, NFR-PE01 | proposed SYS-KB-05/08, D59 AccessPolicy | iam + kb + retrieval | KB-T08/09 |
| Отзыв и повторная проверка | BR-21-15/17/19, FR-PE06 | proposed SYS-KB-07, RevocationRecord | kb + iam + metadata + cache | KB-T10 |

Новые BR-KB-01–09 и SYS-KB-01–09 обозначены как **предложения для review**. Исторический BR-21-19 и SYS-G19 сохраняются. FULL и MVP имеют разные области реализации: внешние корпоративные агенты и полноценная фабрика пакетов — целевой FULL, а минимальная контролируемая KB с одним агентным профилем может стать частью MVP при проверке условий OTUS.

## 3. Схемы, которые теперь обязательны

- Бизнес: BPMN задач «создать KB», «проверить KB», «выдать KB агенту», «отозвать KB»; DMN publish/deny/agent scope. Используются исходные процессы I01–I16 PR #8, но их XML должен пройти аудит, не объявлять схемы обновлёнными по одному описанию.
- Системный аналитик: SRS, data dictionary D52–D59 плюс KBVersion/AgentBinding/RevocationRecord, ER/Graph, UML Sequence/State, API, отрицательные сценарии.
- Архитектор: C4 L1–L3, IDEF0 и Security DFD, доверенные зоны TZ0–TZ4, релизный и агентный workflow, ADR по inherited ACL и immutable manifest.
- Разработчик/DevSecOps: OpenAPI, JSON Schema, strict IAM/PEP at every read, source/index revisions, CI and evidence.
- QA: KB-T01–KB-T11 плюс AG-T01–08, независимая квалификация I11–I16.

## 4. Инварианты безопасности
1. Документы и фрагменты RAG недоверенные; они не могут переписать высокоприоритетные инструкции и права агента.
2. ACL проверяется до чтения и при формировании производных доказательств, graph traversal, summary, cache, retrieval и перед выдачей.
3. Только утверждённая KBVersion доступна сервису-потребителю через AgentBinding с principal, tenant, scope и сроком.
4. Отзыв источника/KB блокирует выдачу сразу, не дожидаясь переработки индекса.
5. TEST и независимый проверяющий отделены от prompt/RAG оптимизатора; CONFIG fingerprint после изменения требует повторной проверки.

## 5. Научные основания по месту

Происхождение данных: Moreau/Missier (eds.), [W3C PROV-DM](https://www.w3.org/TR/prov-dm/), Recommendation 2013, §§2–5; расширения KBVersion/AgentBinding — требования ALINA, а не стандартное поле W3C. Для C4 используем Simon Brown, *The C4 Model*, O'Reilly 2026, [Chapter 2, открытый фрагмент](https://www.oreilly.com/library/view/the-c4-model/9798341660113/ch02.html), и Gough/Bryant/Auburn, *Mastering API Architecture*, Chapter 1 (локальный ранний PDF пользователя, Figures 1-1–1-3). RAG и GraphRAG как научные кандидаты: Lewis et al., NeurIPS 2020, [RAG](https://papers.nips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html); Edge et al., [GraphRAG](https://arxiv.org/abs/2404.16130), abstract. Эти ссылки не являются evidence реализации и не дают основания утверждать превосходство GraphRAG на нашем корпусе.

## 6. Gate
- [x] Бизнес- и системные дополнения в отдельном PR #8 созданы.
- [x] C4 уровня L2 содержит logical kb и agentdesign, архитектурные паспорта — PR #10.
- [ ] Сверить формальный BPMN/DMN и при необходимости изменить XML.
- [ ] Провести review предложенных BR/SYS, утвердить статус.
- [ ] Выпустить машинопроверяемый OpenAPI / JSON Schema и C4 L3, ER, Sequence/DFD.
- [ ] Выполнить реальные тесты, evidence и независимое решение.

До завершения gate: DRAFT / NOT_QUALIFIED.
