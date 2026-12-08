# ALINA-KB-TRACE-001 — Сквозное ТЗ на создание и выпуск базы знаний для агента

**Редакция:** 0.1, 2026-12-07. **Статус:** DRAFT / EXTENSION TO EXISTING BA AND SA. **Назначение:** единая матрица от бизнес-задачи до системного контракта, архитектуры, реализации и испытаний. Уточняет, но не заменяет BR-21-19, FR-PE01–07, SYS-G19 и процессы I01–I16.

## 1. Постановка задачи заказчиком (WHY)

**Бизнес-задача:** из разрешённых книг, нормативов, документов и экспертных материалов формировать воспроизводимые, версийные и управляемые по доступу знания, которые сама ALINA и целевые профессиональные агенты могут использовать для ответов и принятия решений на основании источников. Одновременно ALINA проектирует Prompt и RAG/GraphRAG профиль агента, независимо сравнивает варианты и подготавливает квалификационный пакет.

**Два различающихся продукта:** (a) внутреннее рабочее доказательное хранилище с CANDIDATE/REJECTED/REVIEW_REQUIRED; (b) **утверждённая версия базы знаний** (KBVersion) со scope для конкретного агента, пригодная для контролируемого использования и отзыва. При этом KB не равна весам LLM; fine-tuning — отдельный процесс.

**Ценность:** скорость и воспроизводимость подготовки профессиональных агентов, точные цитаты, прозрачное происхождение, снижение риска неконтролируемого доступа, повторное использование квалифицированной KB.

## 2. Бизнес-требования (WHAT) — продолжение существующего BRD

| Новый ID (кандидат) | Бизнес-требование | Связь с утверждёнными ранее идентификаторами | Бизнес-проверка |
|---|---|---|---|
| BR-KB-01 | Заказчик определяет задачу, потребителя-агента, предметную область, ограничения и результат KB | BR-21-18/19, I01–I03 | Заказ и мандат не отсутствуют |
| BR-KB-02 | ALINA принимает и учитывает допустимые источники с версией/владельцем/разрешениями | BR-21-01–07, I04/I05 | Квитанция и локаторы источников |
| BR-KB-03 | Извлекает структурированные знания и связи, сохраняя статус неподтверждённых кандидатов | BR-21-07/08/15/21, FR-PE04, I05/I10 | Полнота provenance, conflict flags |
| BR-KB-04 | Формирует KB-кандидат с явным объёмом, версиями corpus/graph/index и доказательствами | BR-21-19, FR-PE04/06, I06/I10 | Версия KB и manifest воспроизводимы |
| BR-KB-05 | Создаёт PromptVersion и RAGProfile под целевого агента, не меняя права исходников | BR-21-18/19, FR-PE01/02/03, I03/I08/I09 | Изолированное сравнение с baseline |
| BR-KB-06 | Публикация/выдача только после проверок, экспертного согласования и независимого TEST | BR-21-16/17/20, I11–I16 | Без тестов нет VERIFIED/PUBLISHED |
| BR-KB-07 | Разрешает агенту только scoped KB по его service principal и политике владельца | BR-21-15/17/22, NFR-PE01, I15/I16 | User B / Agent Y не видит чужую KB |
| BR-KB-08 | Осуществляет отзыв, supersession, контроль производных и повторную квалификацию | BR-21-15/17/19, FR-PE06 | Отозванный фрагмент недоступен до reindex |
| BR-KB-09 | Экономическая и квалификационная оценка выбора Prompt/RAG/KB | BR-21-14/19/20, I07–I14 | Порог, стоимость и отклонения заданы до TEST |

**Важно:** BR-KB-01–09 — новые предложенные уточнения для review владельца; существующие BR/FR/процессы не перенумеровывать. Не утверждать, что этими пунктами изменено исходное задание OTUS.

## 3. Бизнес-процесс (BPMN candidate; привязка к существующим I01–I16)

~~~mermaid
flowchart LR
 ORDER[Заказ и роль I01-I02] --> PROMPT[Prompt baseline I03]
 PROMPT --> SRC[Sources I04]
 SRC --> EXTRACT[Atoms and evidence I05]
 EXTRACT --> RBASE[Retrieval baseline I06]
 RBASE --> DATASET[Separate DEV/TEST I07]
 DATASET --> PEXP[Prompt experiment I08]
 PEXP --> REXP[RAG experiment I09]
 REXP --> KB[KB integrity/review I10]
 KB --> INDEPENDENT[Independent TEST I11-I14]
 INDEPENDENT --> G{Gate I15}
 G -->|Fail| REWORK[Rejected / revise]
 G -->|Approve| RELEASE[Controlled agent handoff I16]
 REWORK --> PROMPT
~~~

Эта карта — семантический эскиз. Формальными BPMN источниками остаются PR #8 BPMN-файлы, валидность и синхронизацию изменений с I01–I16 нужно проверить отдельно.

## 4. Системный анализ (HOW / SRS)

| SYS-KB ID (предложение) | Системная обязанность | Contract / store | Validation |
|---|---|---|---|
| SYS-KB-01 | Принимать AgentRequirement с tenant, principal, purpose, output, constraints | AgentRequirement | schema+auth check |
| SYS-KB-02 | Версионировать SourceEdition, Fragment, Claim и EvidenceLink с SHA и локаторами | SourceVersion, ContentBlock, EvidenceLink | exact cite / revision test |
| SYS-KB-03 | Сохранять отдельные неподтверждённые candidate knowledge и published KBVersion | KB, KBVersion, ClaimVerification, GraphRevision | status transition tests |
| SYS-KB-04 | Связывать PromptVersion и RetrievalManifest с конкретной KBVersion и моделью | AgentDesignManifest / ConfigurationFingerprint (D56) | mismatch blocked |
| SYS-KB-05 | Выполнять PEP/PDP до чтения, при графовом обходе, при формировании summary/cache и на выдаче | AccessPolicy (D59), AgentBinding | User B, mixed ACL, derived objects |
| SYS-KB-06 | Подписывать/контролировать приёмку и запрещать публикацию без независимого TEST | EvidencePassport (D57), ReleaseDecision | incomplete test blocks release |
| SYS-KB-07 | Отзывать KB и права агента мгновенным deny-at-read, обновляя индексы/кэши отдельно | RevocationRecord, KBVersion status | old indexes cannot authorize read |
| SYS-KB-08 | Выдавать агенту scoped retrieval API, без прямого подключения к GraphDB/VectorDB | KB Access Context, query/retrieval receipt | agent Y cannot query agent X |
| SYS-KB-09 | Контролировать split TRAIN/DEV/TEST, оценку вариантов RAG и prompt без leakage | EvaluationDataset D55, evaluation manifest | TEST unseen to optimizer |

В существующем SA-01 уже есть SYS-G19 и SYS-G20: новые SYS-KB-* их детализируют, не дублируют. **Проектные предложения** должны быть добавлены в RTM после review.

## 5. Архитектурная ответственность (связанная, но отдельная ветка PR #10)

| Поток | IDEF0 function | C4 container(s) | Ответственность и TRUST |
|---|---|---|---|
| Source admission | A1 / CAP-A1–2 | ingest, iam, metadata, blobs | Untrusted input → admitted source |
| Evidence extraction | A2 / CAP-A3 | evidence, serving, graph, vectors | Untrusted candidate → provenance-bound knowledge |
| KB publication | A4 / CAP-A6/A8 | kb, quality, iam, metadata | Candidate KB → approved KBVersion |
| Prompt/RAG engineering | A3 / CAP-A5/A7 | agentdesign, kb, quality, iam | AgentRequirement/KB → controlled design candidates |
| Retrieval for agent | A3 / CAP-A4/A5 | retrieval, kb, iam, orchestrator | Scoped agent → authorized evidence only |
| Handoff/revoke | A4 / CAP-A6/A8 | kb, quality, packages(FULL) | Approved release → agent service / revocation |

**Точки доверия:** TZ0 — необработанный документ/клиент; TZ1 — Identity/Policy; TZ2 — закрытая область извлечения; TZ3 — независимая публикация KB; TZ4 — scoped retrieval/runtime. Полноценная DFD (формальная нотация) ещё не подготовлена. C4 описывает границы контейнеров, не является доказательством безопасности.

## 6. Интерфейсы и данные: передача системному архитектору

| ID | API contract (предлагаемый) | Передаваемые данные | Ошибки и ограничения |
|---|---|---|---|
| KB-API-01 | create candidate | SourceVersion list + graph/index snapshots + policy refs | NO_SOURCE / POLICY_DENY / INVALID_REVISION |
| KB-API-02 | review candidate | reviewer, evidence manifest, approved policy | REVIEW_REQUIRED / REJECTED |
| KB-API-03 | publish version | immutable KB manifest, release decision, signature provenance | MISSING_TEST / ACL_UNKNOWN |
| KB-API-04 | bind agent | service principal, tenant, kb_version, purpose, expiry | MANDATE_INVALID |
| KB-API-05 | authorized retrieve | query, KBVersion, principal, graph scope, citation requirement | DENIED / REVOKED / EMPTY |
| KB-API-06 | revoke or supersede | source edition, KB version, reason, actor | cache deny before async rebuild |
| AG-API-01 | propose prompt+RAG | AgentRequirement, KBVersion, model/profile | status CANDIDATE |
| AG-API-02 | evaluate/promote | candidate manifest, evaluation evidence, independent reviewer | NO_TEST / CONFIG_MISMATCH |

Записанные API — **дизайн**, не функционирующие endpoints. OpenAPI и JSON Schema отсутствуют; нельзя объявлять DONE до их создания и тестирования.

## 7. Выпускные результаты каждого уровня

| Роль/стадия | Выходной документ | Gate |
|---|---|---|
| Заказчик и продукт | Problem Statement, цели, бизнес-ценность, границы FULL/MVP | scope approved |
| Бизнес-аналитик | BRD, процессы, BPMN/DMN, RACI, критерии бизнес-приёмки | BR-KB review |
| Системный аналитик | SRS, data dictionary, ER/Graph, API contracts, state/sequence, RTM | SYS-KB review |
| Архитектор | IDEF0/C4/DFD/deployment, ADR, security, sizing | architecture review |
| Разработчик/DevSecOps | repeatable implementation, policy, CI and documentation | build/contract checks |
| QA/независимый эксперт | ПМИ, negative/security/quality/load, evidence passport | VERIFIED/RELEASE decision |

## 8. RTM: связанный минимальный набор

| Business | System | Artifact | Test | Status |
|---|---|---|---|---|
| BR-KB-01/02 | SYS-KB-01/02 | AgentRequirement/SourcePassport | KB-T01 accept, KB-T02 blocked source | NOT_RUN |
| BR-KB-03/04 | SYS-KB-03 | GraphDelta/KBVersion | KB-T03 provenance, KB-T04 candidate not published | NOT_RUN |
| BR-KB-05 | SYS-KB-04/09 | Prompt/RAG/AgentDesignManifest | KB-T05 fixed corpus A/B, KB-T06 test isolation | NOT_RUN |
| BR-KB-06 | SYS-KB-06 | EvidencePassport/ReviewDecision | KB-T07 no TEST means not publish | NOT_RUN |
| BR-KB-07 | SYS-KB-05/08 | AgentBinding/access receipt | KB-T08 User B, KB-T09 agent X/Y | NOT_RUN |
| BR-KB-08 | SYS-KB-07 | RevocationRecord | KB-T10 revoked before reindex | NOT_RUN |
| BR-KB-09 | SYS-KB-09 | EvaluationReport | KB-T11 baseline vs graph p95/quality | NOT_RUN |

## 9. Источники и качество оснований по месту

Для определения происхождения факта, операции и акторов используется [W3C PROV-DM](https://www.w3.org/TR/prov-dm/), Moreau/Missier (eds.), Recommendation 2013, §§2–5; **поле KBVersion — проект ALINA, а не стандартное поле W3C**. Архитектурные представления принимаются с методическим основанием Simon Brown, *The C4 Model*, O'Reilly 2026, открытая глава 2: https://www.oreilly.com/library/view/the-c4-model/9798341660113/ch02.html (не полный платный текст). Основание сравнительного эксперимента: Lewis et al., *RAG*, NeurIPS 2020, https://papers.nips.cc/paper/2020/hash/6b493230205f780e1bc26945df7481e5-Abstract.html; Edge et al., *GraphRAG*, https://arxiv.org/abs/2404.16130 — проверены аннотации, без утверждения о выигрыше на нашем корпусе. Для контроля рисков: NIST AI 600-1, https://doi.org/10.6028/NIST.AI.600-1; применимость к обязательным правовым требованиям РФ рассматривается отдельно. **Нельзя использовать эти публикации как доказательство реализации или квалификации.**

## 10. Незавершённые работы

Проверить синхронизацию существующих I01–I16 BPMN/DMN с новыми KB gate и ошибками; принять BR-KB/SYS-KB как предложения; разработать JSON Schema / OpenAPI; C4 L3, ER, Sequence/DFD; актуализировать все BRD/SA и RTM crossrefs, причём PR #8 и PR #10 остаются отдельными ветками до review. Все тесты — NOT_RUN.
