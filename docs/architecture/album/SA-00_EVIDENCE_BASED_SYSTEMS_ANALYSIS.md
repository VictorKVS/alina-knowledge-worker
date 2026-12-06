# SA-00 — Методология системного анализа ALINA
06.12.2026 | DRAFT / не утверждённая базовая линия. BA-GATE открыт. 

## Принцип доказательного проектирования

Методическое основание раздела: [^SA-I][^SA-N][^SA-W]. Конкретные правила ALINA являются проектной адаптацией и проверяются по исходным паспортам и RTM.

Каждое требование получает ID, формулировку, родительский BR и узел процесса, источник с точным локатором, условия, оракул, альтернативы, статус и владельца. Источник не доказывает автоматически результат ALINA. Для книги без доступного полного текста указывать издательскую аннотацию, не выдумывать страницу. Для научной статьи различать результат автора и проектную гипотезу. Фиксировать отрицательные результаты.

| Этап | Результат | Источники | Альтернатива и проверка |
|---|---|---|---|
| SA-01 | SRS и двусторонняя RTM | [1], [2], [3] | свободный текст отклонён: проверка атомарности и покрытия [^SA-I][^SA-W][^SA-N] |
| SA-02 | логическая модель, версии, provenance, права | [4] | плоский текст без происхождения отклонён; тест отзыва зависимостей [^SA-K][^SA-P] |
| SA-03 | состояния, последовательности, ошибки | [1], [2] | только happy path отклонён; проверка достижимости и отказов [^SA-F] |
| SA-04 | контракты API/событий/инструментов | [1], [4] | неявные контракты отклонены; тест совместимости, идемпотентности [^SA-G][^SA-K] |
| SA-05 | угрозы, доступ, аудит, границы доверия | [5] | доверие выводу модели отклонено; adversarial и отрицательные тесты [^SA-A] |
| SA-06 | измеряемые NFR и ресурсные бюджеты | [2], [6] | произвольные пороги отклонены; стенд и интервалы неопределённости [^SA-H][^SA-T] |
| SA-07 | системные сценарии и оракулы | [2], [6] | оценивание только одной LLM отклонено; независимые оценки [^SA-N][^SA-T] |
| SA-08 | согласованность, полнота, SA-GATE | [1], [2] | переход по сроку отклонён; закрытие критических пробелов [^SA-L][^SA-N] |
| ARCH | viewpoints, C4, ADR, размещение | [7] | единая схема не покрывает все интересы; проверка требований и угроз [^SA-Z] |
| DEV/QUAL | сравнительные испытания M/D/R/G, квалификация | [6], [8], [9] | LLM везде не предрешено; сравнение по одинаковым результатам [^SA-H][^SA-T][^SA-R][^SA-E][^SA-D] |

## Кандидат первого системного среза

Методическое основание раздела: [^SA-L][^SA-R][^SA-E][^SA-D][^SA-Y]. Конкретные правила ALINA являются проектной адаптацией и проверяются по исходным паспортам и RTM.

BP-01.01 → BP-01.02 → BP-01.07 → BP-01.11 → BP-01.12. Источники: соответствующие паспорта и BA-21.2. Сначала детерминированный приём и идентичность, затем извлечение, проверка и выпуск. Пример: повторная доставка того же файла не создаёт повтор объекта (FR-IN01/06; VC-01-T03); при отсутствии квитанции DONE запрещён (FR-BA21-01-02; VC-01-T20). Точный формат хранения, базы данных, модель LLM и движок не утверждены. Параллельно рассмотреть local-first, модульный монолит и сервисы; выбор после NFR и экспериментов. RAG и DSPy — кандидаты, а не гарантия доказательности.

## Проверенные внешние источники на 06.12.2026
1. ISO/IEC/IEEE 29148:2018, официальная аннотация и §1 Scope: https://www.iso.org/standard/72089.html — требования и информационные результаты. Полный стандарт не прочитан.
2. NASA Systems Engineering Handbook, SP-2016-6105 Rev 2, §2.4 и Appendix C онлайн: https://science.nasa.gov/wp-content/uploads/2023/04/nasa_systems_engineering_handbook_0.pdf#page=21 ; https://www.nasa.gov/reference/system-engineering-handbook-appendix/ — различие V&V и матрица проверки.
3. Wiegers K., Beatty J. Software Requirements, 3rd ed., 2013, Microsoft Press, ISBN ebook 9780735679641, издательское описание: https://www.microsoftpressstore.com/store/software-requirements-9780735679641 — методология требований; главы и страницы уточнить по легальному экземпляру.
4. W3C PROV-DM, 2013, §2.1.2 Derivation: https://www.w3.org/TR/prov-dm/ — происхождение производных объектов.
5. NIST AI 100-1, AI RMF 1.0, 2023, §5, печ. с.20: https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf — GOVERN/MAP/MEASURE/MANAGE; добровольный framework, не сертификат.
6. Wohlin et al., Experimentation in Software Engineering, 2024, Springer, DOI 10.1007/978-3-662-69306-3, издательское описание: https://link.springer.com/book/10.1007/978-3-662-69306-3 — экспериментальная методология; страницы уточнить.
7. ISO/IEC/IEEE 42010:2022, официальная аннотация: https://www.iso.org/standard/74393.html — архитектурные описания и viewpoints.
8. Lewis et al., Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks, 2020, abstract: https://arxiv.org/abs/2005.11401 — сравнение RAG с параметрическим базисом; перенос на ALINA требует испытаний.
9. Khattab et al., DSPy: Compiling Declarative Language Model Calls into Self-Improving Pipelines, 2023 preprint, abstract: https://arxiv.org/abs/2310.03714 — декларативные модули; квалификация отдельно.
10. ISO/IEC/IEEE 15288:2023, официальная аннотация: https://www.iso.org/standard/81702.html — рамка жизненного цикла. 
ГОСТ 34.602-2020 и отраслевые требования остаются кандидатами из BA; точные пункты и применимость проверить по официальным экземплярам при SA. Не заявлять нормативное соответствие прототипа.

## Инженерный дневник
Решение: подготовить SA-00, но не открывать утверждённый SA-01 до BA-GATE. Экономический эксперимент и независимая приёмка остаются открыты. Инвестиционный PM-трек отделён.

## Библиографические сноски к тексту
Ссылки означают методическое основание, не подтверждение реализации или дословное требование источника. Локаторы проверенных фрагментов указаны отдельно; результаты ALINA не выводятся из опубликованных результатов других систем.

[^SA-I]: ISO/IEC/IEEE 29148:2018. Requirements engineering. §1/официальная аннотация, [ISO](https://www.iso.org/standard/72089.html); полный текст не проверен.

[^SA-N]: NASA Systems Engineering Handbook. SP-2016-6105 Rev. 2, 2016, [§2.4](https://science.nasa.gov/wp-content/uploads/2023/04/nasa_systems_engineering_handbook_0.pdf#page=21), [Appendix C, Requirement Verification Matrix](https://www.nasa.gov/reference/system-engineering-handbook-appendix/). Различие V&V; трассировка проверки.

[^SA-W]: Вигерс К., Битти Дж. Разработка требований к программному обеспечению. 3-е рус. изд. М.: Русская редакция; СПб.: БХВ-Петербург, 2014. ISBN 978-5-7502-0433-5. Гл. 5, печ. с. 104, PDF с. 123 (контекстная диаграмма и границы; текст проверен); PDF с. 7 — оглавление глав 5–6. [Экземпляр](https://chatgpt.com/library?file_id=libfile_ac79ece23e7c81918b543f3d4c4bc2aa&account_id=personal).

[^SA-K]: Kleppmann M. Designing Data-Intensive Applications. O’Reilly, 2017. [Гл. 2, Data Models and Query Languages](https://www.oreilly.com/library/view/designing-data-intensive-applications/9781491903063/ch02.html), [гл. 7, Transactions](https://www.oreilly.com/library/view/designing-data-intensive-applications/9781491903063/ch07.html). Проверены доступные фрагменты/оглавления; не полный текст. Конкретные инварианты ALINA — проектные.

[^SA-P]: W3C. PROV-DM: The PROV Data Model, 2013, [§2.1.2 Derivation](https://www.w3.org/TR/prov-dm/#concept-derivation). Происхождение производных сущностей, не истинность утверждений.

[^SA-F]: Fowler M. UML Distilled. 3rd ed., Addison-Wesley, 2003. [Страница автора](https://martinfowler.com/books/uml.html), [раздел о диаграммах последовательности у издателя](https://www.informit.com/articles/article.aspx?p=169507). Проверены описание и доступный раздел; номера страниц не установлены; Mermaid не формальная UML.

[^SA-G]: ГОСТ 34.602-2020. Техническое задание на создание автоматизированной системы. П. 4.4, 4.6.1–4.6.3.2, печ. с. 3–4, PDF с. 5–6 (текст проверен). [Росстандарт](https://protect.gost.ru/gost/details/5876f733-ee91-431a-8cb6-9e02ea2436ac); [экземпляр](https://chatgpt.com/library?file_id=libfile_a3620db1f84c8191b11fc860d78cd311&account_id=personal).

[^SA-A]: NIST AI 100-1. AI RMF 1.0, 2023, §5, печ. с.20, [PDF](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.100-1.pdf). NIST AI 600-1, 2024, PDF с.7/печ.3, сноска 5, [PDF](https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf). Классификация и управление рисками; не сертификат.

[^SA-H]: Huyen C. AI Engineering. O’Reilly. Предоставленный 21-страничный фрагмент, PDF с. 12, предисловие: необходимость экспериментов, оценки и оптимизации. [Экземпляр](https://chatgpt.com/library?file_id=libfile_2ff88c58af408191ba7de83c6bece8bc&account_id=personal). Не полный текст книги.

[^SA-T]: Wohlin C. et al. Experimentation in Software Engineering. Springer, 2024. [DOI 10.1007/978-3-662-69306-3](https://link.springer.com/book/10.1007/978-3-662-69306-3), аннотация издателя; страницы не проверены.

[^SA-L]: ГОСТ Р 59793-2021. Автоматизированные системы. Стадии создания. П. 4.2, приложение А.1–А.11, PDF с. 4–5 (текст проверен). [Росстандарт](https://protect.gost.ru/gost/details/2899faee-25e2-4cd1-9f30-e7e01a4b9b8d). Приложение справочное; возможность параллельных работ не означает утверждение gates.

[^SA-Z]: ISO/IEC/IEEE 42010:2022. Architecture description. [Официальная аннотация ISO](https://www.iso.org/standard/74393.html); полный текст не проверен.

[^SA-R]: Lewis P. et al. Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. NeurIPS, 2020. Abstract, §1, рис.1, PDF с.1–2 (текст проверен). [arXiv:2005.11401](https://arxiv.org/abs/2005.11401). Результаты исходного исследования не переносятся автоматически.

[^SA-E]: Edge D. et al. From Local to Global: A Graph RAG Approach to Query-Focused Summarization. 2024, [arXiv:2404.16130, Abstract](https://arxiv.org/abs/2404.16130). Проверена аннотация; преимущество для класса глобальных запросов, не для всех задач.

[^SA-D]: Khattab O. et al. DSPy: Compiling Declarative Language Model Calls into Self-Improving Pipelines. 2023, [arXiv:2310.03714, Abstract](https://arxiv.org/abs/2310.03714). Декларативные модули, не доказательство качества ALINA.

[^SA-Y]: Yao S. et al. ReAct: Synergizing Reasoning and Acting in Language Models. ICLR 2023, [arXiv:2210.03629, Abstract](https://arxiv.org/abs/2210.03629). Исследование сочетания планирования и действий, не основание предоставлять инструментам лишние права.
