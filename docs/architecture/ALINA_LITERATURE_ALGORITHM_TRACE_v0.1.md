# ALINA-LITERATURE-TO-DESIGN-001 — Книги и стандарты в архитектуре

**Дата:** 2026-12-07. **Статус:** SOURCE-MAPPING / FULL READING REQUIRED. Привязка литературы к архитектурным решениям, а не ложный отчёт о чтении всех книг. Реестр [литературы](ALINA_ARCHITECTURE_SOURCES_REGISTER_v0.1.md), [C4-методика](ALINA_C4_LITERATURE_AND_QUALITY_v0.1.md), [правила цитирования](ALINA_CITATION_POLICY_v0.1.md).

## 1. Откуда берём методы и как используем

| Источник | Конкретная архитектурная цель | Ступень AR | Выход и приёмка |
|---|---|---|---|
| Вигерс, ISO/IEC/IEEE 29148 | ТЗ, требования заказчика, прослеживаемость | AR-00/02 | BRD/SRS, RTM, качество формулировки |
| Simon Brown C4, Bass/Clements/Kazman, Richards/Ford, ISO 42010 | viewpoints, C4, quality scenarios, архитектурные стили | AR-01/03/04/13 | C4, ADR, model validation |
| Nygard, ADR | альтернативы, последствия, статус решения | AR-03/13 | ADR+review |
| Kleppmann/Riccomini DDIA; W3C PROV-DM | consistency, версии, provenance, KB lifecycle | AR-05/11 | ER/Graph/lineage and tests |
| Document AI, OCR и книги по анализу изображений | PDF/OCR/layout/table/figure extraction | AR-06 | benchmark fixtures, page/region evidence |
| Chip Huyen AI Engineering, Lewis RAG, Edge GraphRAG | модель, prompt/RAG, graph paths, сравнение вариантов | AR-07/08/10/12 | comparative experiments, source citations |
| RAGAS и исследования evaluation | retrieval, groundedness, citation / human oracle | AR-12 | gold dataset and evidence |
| ГОСТ Р 56939-2024, NIST SSDF и AppSec | secure software lifecycle | AR-09/11 | security controls, CI, SBOM, vulnerability tests |
| ГОСТ 34.602-2020, ГОСТ 19.301-79 | состав ТЗ и ПМИ | AR-00/12/14 | requirement→test→evidence |

**Ограничение:** публичная карточка книги или аннотация статьи ≠ прочитанная глава. Каждая фактическая рекомендация обязана иметь проверенный точный локатор, статус и собственную область применимости.

## 2. Протокол обработки первоисточника

1. SOURCE-ID, автор, название, издание, редакция, файл+SHA-256, права на использование и классификация.
2. Содержание источника в исходном контексте; точный раздел/страница/рисунок/таймкод. Статусы: INVENTORIED / SECTION_READ / VERIFIED_QUOTE / METHOD_REPRODUCED / TESTED.
3. Карточка конкретного тезиса: оригинальная короткая цитата, пересказ, область применения, ограничения, противоречия.
4. Каждое архитектурное решение: SOURCE → Requirement → Algorithm/ADR → C4/IDEF0/Data Contract → Test → Evidence.
5. Если метод альтернативный — сравнение с простым baseline; неизвестные величины помечать TBD, не придумывать.
6. Отделять научную, методическую и юридически обязательную силу источника.

## 3. Паспорта алгоритмов

| Поле | Содержание |
|---|---|
| ALG-ID | Требуемая задача и конкретный I/O |
| Источник и locator | Автор / стандарт / страница, издание/дата |
| Реализация | Псевдокод и разделение вероятностного/детерминированного |
| Альтернативы и NFR | baseline, сложность, ресурсы, задержка |
| Security | DFD/trust boundary, ACL, tool policy, data labels |
| TEST oracle | положительный/отрицательный fixture, ожидаемый выход |
| Evidence | commit SHA, model+KB+prompt, dataset hash, trace, reviewer |

## 4. Примеры локальных ссылок

**AR-07 GraphRAG:** Edge et al., *From Local to Global*, [arXiv:2404.16130](https://arxiv.org/abs/2404.16130), Abstract — научная основа одного вида поиска по графу/коллекции; нельзя переносить выводы о превосходстве на ALINA без собственного эксперимента против lexical/dense/hybrid. Источник: ABSTRACT_READ, тесты NOT_RUN.

**AR-05 provenance:** Moreau/Missier (eds.), [W3C PROV-DM](https://www.w3.org/TR/prov-dm/), 2013, §§2–5. Проектные модели SourceVersion/Claim/EvidenceLink/KBVersion — расширения ALINA; они не являются официальными типами PROV-DM целиком.

**AR-11 secure software:** [ГОСТ Р 56939-2024, Росстандарт](https://protect.gost.ru/gost/details/f3818925-a96f-4f55-96e9-46b44720ee64). Зафиксирована предметная область стандарта; для mapping обязательных процессов SSDLC ещё нужны точные проверенные пункты и применимость по ТЗ.

## 5. Незавершённая работа

Сверить имеющиеся книги/редакции/главы с фактическими файловыми экземплярами, заполнить карточки алгоритмов и цитат, проверить применимость каждого ГОСТ, воспроизвести методы и провести независимые тесты. Пока это **реестр извлечения и трассировки**, не квалификация.
