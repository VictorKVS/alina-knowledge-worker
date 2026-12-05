# Дневник инженерной разработки ALINA — 05.12.2026
Версия 0.1 · DRAFT · этап бизнес-анализа. Владелец и экспертное согласование не назначены. Код не изменён.
## Правило дневника
Каждая запись: дата, задача, AS-IS/TO-BE, входы, выходы, роли, альтернативы, источник с изданием/страницей/пунктом, объяснение выбора, ограничения, критерий, проверка, evidence (ссылка на реальный артефакт), статус, следующий шаг. Источник методики не равен доказательству эффективности нашей реализации. Тестовые материалы синтетические; оригиналы и выдержки не публикуются. Журнал дополняется новыми записями, не стирая историю.
## Запись DIARY-001 — 05.12.2026
Проблема: хранение книг и пересказ не дают проверенных компетенций. Решение: EKE, атом знания с источником, аргументом и границами, независимая проверка. Альтернатива: полнотекстовый поиск и пересказ. Основания: ALB-03 E-S01–07 (с точными локаторами); BDR E-BDR-01–09. Артефакт: [ALB-03](ALB-03_EVIDENCE_KNOWLEDGE_EXTRACTION.md), commit 9775883. Статус PROPOSED; испытания NOT_RUN.
## Запись DIARY-002 — 05.12.2026
Проблема: авторы предлагают разные решения; нельзя выбрать по авторитету. Решение: исследовательский вопрос, систематический обзор, оценка переносимости, контролируемые сравнения. Альтернативы: экспертное голосование, рейтинг популярности, сразу экспериментировать без обзора. Основания: [ALB-03A](ALB-03A_COMPARATIVE_EVIDENCE.md), C-S01–04, CMP-BDR-01–05; commit 241bcb27. Ограничение: поиск по разрешённым источникам; отсутствие исследований не означает превосходство. Статус PROPOSED.
## Запись DIARY-003 — 05.12.2026
Задача: формализация схем и алгоритма CMP. Выбраны разные нотации для разных вопросов, а не одна универсальная схема. 
| Артефакт | Нотация | Основание |
|---|---|---|
| Контекст и границы | IDEF0, существующий A-0/A0 в альбоме | ALB-02, ГОСТ Р ИСО 19439-2022 §5.2–5.3 (не предписывает IDEF0) |
| Бизнес-процесс | BPMN 2.0.2 | [OMG](https://www.omg.org/spec/BPMN/2.0.2), Silver 2-е изд. гл.5 с.67, гл.6 с.69 |
| Решения | DMN 1.5 для будущей формальной модели | [OMG](https://www.omg.org/spec/DMN/1.5), Вигерс/Битти 3-е изд. с.281 |
| Алгоритм обработки | Псевдокод сейчас; блок-схема ЕСПД при системном проектировании | [ГОСТ 19.701-90](https://protect.gost.ru/gost/details/0c85e066-f89e-433d-a6d3-b7f746bd0c7c) |
| Приёмка | Матрица трассировки и сценарии | ГОСТ 34.602-2020 §4.9, Вигерс/Битти с.410 |
Альтернатива: один Mermaid для всех представлений. Отклонена: не выражает формальную семантику ролей/решений и не является BPMN/DMN. Источники подтверждают назначение нотаций, не соответствие модели. Файл [CMP-01.bpmn](CMP-01.bpmn) — семантический черновик BPMN XML, не исполняемый, без BPMN DI (графической разметки); формальная XSD-проверка и walkthrough ещё не выполнены. Роли: владелец/контролёр, Алина, лаборатория; разделение полномочий требуется уточнить. Нерелевантные вопросы отсеиваются до запуска CMP.
## ALG-CMP-01 — алгоритм (псевдокод)
Вход: исследовательский вопрос, допущенные KEC, baseline, контекст, ограничения, разрешения. Выход: досье и решение либо мотивированный статус. 
```text
if question_outside_scope: return NOT_APPLICABLE(reason)
freeze(question, baseline, context, metrics, selection_rules)
alternatives = extract_relevant_ideas()
studies = search_and_screen(alternatives, selection_rules)
evidence = extract_and_verify(studies)
if not sufficient_and_transferable(evidence):
    protocol = design_comparison(alternatives, baseline, metrics)
    if not authorized_or_resourced(protocol): return BLOCKED(reason)
    evidence += independently_review(run_controlled_experiment(protocol))
    if not sufficient_and_transferable(evidence): return REVIEW_REQUIRED(reason)
eligible = exclude_mandatory_constraint_violations(alternatives)
result = compare(eligible, evidence, metrics)
if not defensible(result): return REVIEW_REQUIRED(reason)
return DONE(versioned_conditional_recommendation(result))
```
Все функции — бизнес-операции, не реализованные функции Python. Недостаточность данных/запрет различаются. Каждый шаг сохраняет run_id, step_id, evidence и причину нетипового исхода; повтор после терминального исхода — новый связанный запуск.
## DMN-CMP-01 — проект таблицы решений (FIRST, приоритет сверху вниз)
| Вне области | Разрешение/ресурсы | Достаточность и переносимость | Обоснованный допустимый выбор | Действие |
|---|---|---|---|---|
| да | — | — | — | NOT_APPLICABLE |
| нет | нет | — | — | BLOCKED, если отсутствует обязательный допуск для текущего действия |
| нет | да | нет | — | EXPERIMENT, если ещё не проведён; иначе REVIEW_REQUIRED |
| нет | да | да | нет | REVIEW_REQUIRED |
| нет | да | да | да | DONE |
Неизвестное значение обязательного условия → REVIEW_REQUIRED, не автоматически «да». EXPERIMENT — переход, не terminal-state. Это концептуальная таблица, не DMN XML. 
## Проверки и доказательства
| ID | Проверка | Ожидаемый результат | Статус |
|---|---|---|---|
| AT-CMP-01 | Два автора, общая задача | обе альтернативы зарегистрированы | NOT_RUN |
| AT-CMP-02 | Две публикации одного опыта | одно независимое исследование | NOT_RUN |
| AT-CMP-03 | Нет переносимых данных | паспорт эксперимента | NOT_RUN |
| AT-CMP-04 | Нет разрешения | BLOCKED с причиной | NOT_RUN |
| AT-CMP-05 | Лучший по скорости нарушает ИБ | исключён | NOT_RUN |
| AT-CMP-06 | Неопределённый эффект | REVIEW_REQUIRED, нет ложного победителя | NOT_RUN |
| AT-CMP-07 | Нерелевантный вопрос | NOT_APPLICABLE | NOT_RUN |
| AT-CMP-08 | Повтор после terminal-state | новый run_id, старый evidence сохранён | NOT_RUN |
Эксперимент EXP-EKE-001 из ALB-03A не проводился. Сравнения A→B и B→C отдельными парными экспериментами; меняется один фактор, прочие условия фиксированы, по AGENTS.md. Пилот синтетический, отдельный held-out по семействам источников. Следующее: BPMN DI, XSD/семантическая проверка, DMN XML, согласование критериев и RTM перед архитектурой.

## DIARY-004 — 05.12.2026
ALINA additionally owns Prompt/RAG/KB intelligence package engineering. Existing I01–I16 contract preserved. [ALB-04](ALB-04_INTELLIGENCE_PACKAGE.md), commit a1100760; six BDR, draft RTM, method sources and roadmap. [IP-01.bpmn](IP-01.bpmn): semantic draft, success and gate refusal only; other exceptions, lanes, DI and formal validation pending. Runtime untouched; tests NOT_RUN; status PROPOSED.
