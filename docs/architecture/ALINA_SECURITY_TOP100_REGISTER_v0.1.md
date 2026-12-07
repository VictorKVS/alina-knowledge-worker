# ALINA — реестр 100 кандидатов угроз v0.1
07.12.2026. Не рейтинг по измеренному риску. Нумерация идентификационная. Источники в строках — направления сверки, не подтверждённое соответствие конкретной технике. Все карточки требуют точного локатора, применимости, оценки и теста.

| ID | Группа | Сценарий | Основание для сверки | Статус |
|---|---|---|---|---|
| THR-001 | LLM и контекст | Прямая инъекция инструкций | NIST AI 100-2e2025; OWASP LLM 2026 | CANDIDATE |
| THR-002 | LLM и контекст | Косвенная инъекция из документа | NIST AI 100-2e2025; OWASP LLM 2026 | CANDIDATE |
| THR-003 | LLM и контекст | Инъекция через изображение | NIST AI 100-2e2025; OWASP LLM 2026 | CANDIDATE |
| THR-004 | LLM и контекст | Инъекция через OCR | NIST AI 100-2e2025; OWASP LLM 2026 | CANDIDATE |
| THR-005 | LLM и контекст | Инъекция через перевод | NIST AI 100-2e2025; OWASP LLM 2026 | CANDIDATE |
| THR-006 | LLM и контекст | Обход ограничений модели | NIST AI 100-2e2025; OWASP LLM 2026 | CANDIDATE |
| THR-007 | LLM и контекст | Раскрытие системных инструкций | NIST AI 100-2e2025; OWASP LLM 2026 | CANDIDATE |
| THR-008 | LLM и контекст | Раскрытие чувствительного контекста | NIST AI 100-2e2025; OWASP LLM 2026 | CANDIDATE |
| THR-009 | LLM и контекст | Небезопасная обработка ответа | NIST AI 100-2e2025; OWASP LLM 2026 | CANDIDATE |
| THR-010 | LLM и контекст | Подмена конфигурации модели | NIST AI 100-2e2025; OWASP LLM 2026 | CANDIDATE |
| THR-011 | LLM и контекст | Отравление обучающих данных | NIST AI 100-2e2025; OWASP LLM 2026 | CANDIDATE |
| THR-012 | LLM и контекст | Подмена весов | NIST AI 100-2e2025; OWASP LLM 2026 | CANDIDATE |
| THR-013 | LLM и контекст | Извлечение сведений из модели | NIST AI 100-2e2025; OWASP LLM 2026 | CANDIDATE |
| THR-014 | LLM и контекст | Истощение контекстного окна | NIST AI 100-2e2025; OWASP LLM 2026 | CANDIDATE |
| THR-015 | LLM и контекст | Истощение вычислительных ресурсов | NIST AI 100-2e2025; OWASP LLM 2026 | CANDIDATE |
| THR-016 | RAG и KB | Отравление корпуса | NIST AI 100-2e2025; OWASP LLM 2026 | CANDIDATE |
| THR-017 | RAG и KB | Подмена версии источника | NIST AI 100-2e2025; OWASP LLM 2026 | CANDIDATE |
| THR-018 | RAG и KB | Подмена локатора цитаты | NIST AI 100-2e2025; OWASP LLM 2026 | CANDIDATE |
| THR-019 | RAG и KB | Подмена метаданных | NIST AI 100-2e2025; OWASP LLM 2026 | CANDIDATE |
| THR-020 | RAG и KB | Отравление индекса | NIST AI 100-2e2025; OWASP LLM 2026 | CANDIDATE |
| THR-021 | RAG и KB | Подмена эмбеддингов | NIST AI 100-2e2025; OWASP LLM 2026 | CANDIDATE |
| THR-022 | RAG и KB | Манипуляция ранжированием | NIST AI 100-2e2025; OWASP LLM 2026 | CANDIDATE |
| THR-023 | RAG и KB | Извлечение чужих фрагментов | NIST AI 100-2e2025; OWASP LLM 2026 | CANDIDATE |
| THR-024 | RAG и KB | Утечка через кеш поиска | NIST AI 100-2e2025; OWASP LLM 2026 | CANDIDATE |
| THR-025 | RAG и KB | Устаревший индекс после отзыва | NIST AI 100-2e2025; OWASP LLM 2026 | CANDIDATE |
| THR-026 | RAG и KB | Несогласованность индекса и манифеста | NIST AI 100-2e2025; OWASP LLM 2026 | CANDIDATE |
| THR-027 | RAG и KB | Подмена профиля RAG | NIST AI 100-2e2025; OWASP LLM 2026 | CANDIDATE |
| THR-028 | RAG и KB | Публикация непроверенной KB | NIST AI 100-2e2025; OWASP LLM 2026 | CANDIDATE |
| THR-029 | RAG и KB | Смешение DEV и TEST | NIST AI 100-2e2025; OWASP LLM 2026 | CANDIDATE |
| THR-030 | RAG и KB | Подмена результата оценки | NIST AI 100-2e2025; OWASP LLM 2026 | CANDIDATE |
| THR-031 | Граф знаний | Ложный узел | Проектные сценарии ALINA; NIST AI 100-2e2025 | CANDIDATE |
| THR-032 | Граф знаний | Ложное ребро | Проектные сценарии ALINA; NIST AI 100-2e2025 | CANDIDATE |
| THR-033 | Граф знаний | Подмена происхождения ребра | Проектные сценарии ALINA; NIST AI 100-2e2025 | CANDIDATE |
| THR-034 | Граф знаний | Ошибочное слияние сущностей | Проектные сценарии ALINA; NIST AI 100-2e2025 | CANDIDATE |
| THR-035 | Граф знаний | Обход ACL при обходе графа | Проектные сценарии ALINA; NIST AI 100-2e2025 | CANDIDATE |
| THR-036 | Граф знаний | Утечка через агрегаты | Проектные сценарии ALINA; NIST AI 100-2e2025 | CANDIDATE |
| THR-037 | Граф знаний | Утечка через производный вывод | Проектные сценарии ALINA; NIST AI 100-2e2025 | CANDIDATE |
| THR-038 | Граф знаний | Устаревшее ребро после отзыва | Проектные сценарии ALINA; NIST AI 100-2e2025 | CANDIDATE |
| THR-039 | Граф знаний | Истощение ресурсов обходом | Проектные сценарии ALINA; NIST AI 100-2e2025 | CANDIDATE |
| THR-040 | Граф знаний | Несогласованная версия графа | Проектные сценарии ALINA; NIST AI 100-2e2025 | CANDIDATE |
| THR-041 | Агенты | Перехват цели | OWASP Agentic 2026 Appendix A pp.39–40 | CANDIDATE |
| THR-042 | Агенты | Злоупотребление инструментом | OWASP Agentic 2026 Appendix A pp.39–40 | CANDIDATE |
| THR-043 | Агенты | Избыточные полномочия | OWASP Agentic 2026 Appendix A pp.39–40 | CANDIDATE |
| THR-044 | Агенты | Подмена идентичности агента | OWASP Agentic 2026 Appendix A pp.39–40 | CANDIDATE |
| THR-045 | Агенты | Подмена инструмента | OWASP Agentic 2026 Appendix A pp.39–40 | CANDIDATE |
| THR-046 | Агенты | Непредусмотренное исполнение кода | OWASP Agentic 2026 Appendix A pp.39–40 | CANDIDATE |
| THR-047 | Агенты | Отравление памяти | OWASP Agentic 2026 Appendix A pp.39–40 | CANDIDATE |
| THR-048 | Агенты | Отравление межагентных сообщений | OWASP Agentic 2026 Appendix A pp.39–40 | CANDIDATE |
| THR-049 | Агенты | Подмена результата инструмента | OWASP Agentic 2026 Appendix A pp.39–40 | CANDIDATE |
| THR-050 | Агенты | Каскадная ошибка | OWASP Agentic 2026 Appendix A pp.39–40 | CANDIDATE |
| THR-051 | Агенты | Манипуляция оператором | OWASP Agentic 2026 Appendix A pp.39–40 | CANDIDATE |
| THR-052 | Агенты | Обход подтверждения человеком | OWASP Agentic 2026 Appendix A pp.39–40 | CANDIDATE |
| THR-053 | Агенты | Неконтролируемый агент | OWASP Agentic 2026 Appendix A pp.39–40 | CANDIDATE |
| THR-054 | Агенты | Неконтролируемый цикл действий | OWASP Agentic 2026 Appendix A pp.39–40 | CANDIDATE |
| THR-055 | Агенты | Подмена манифеста агента | OWASP Agentic 2026 Appendix A pp.39–40 | CANDIDATE |
| THR-056 | Доступ и данные | Межтенантное чтение | Проектные сценарии ALINA; NIST SP 800-207 (кандидат) | CANDIDATE |
| THR-057 | Доступ и данные | Подмена субъекта | Проектные сценарии ALINA; NIST SP 800-207 (кандидат) | CANDIDATE |
| THR-058 | Доступ и данные | Подмена назначения обработки | Проектные сценарии ALINA; NIST SP 800-207 (кандидат) | CANDIDATE |
| THR-059 | Доступ и данные | Устаревшее решение PDP | Проектные сценарии ALINA; NIST SP 800-207 (кандидат) | CANDIDATE |
| THR-060 | Доступ и данные | Гонка отзыва и выдачи | Проектные сценарии ALINA; NIST SP 800-207 (кандидат) | CANDIDATE |
| THR-061 | Доступ и данные | Утечка через журналы | Проектные сценарии ALINA; NIST SP 800-207 (кандидат) | CANDIDATE |
| THR-062 | Доступ и данные | Утечка через резервные копии | Проектные сценарии ALINA; NIST SP 800-207 (кандидат) | CANDIDATE |
| THR-063 | Доступ и данные | Утечка через дедупликацию | Проектные сценарии ALINA; NIST SP 800-207 (кандидат) | CANDIDATE |
| THR-064 | Доступ и данные | Обход доступа к экспорту | Проектные сценарии ALINA; NIST SP 800-207 (кандидат) | CANDIDATE |
| THR-065 | Доступ и данные | Избыточный доступ администратора | Проектные сценарии ALINA; NIST SP 800-207 (кандидат) | CANDIDATE |
| THR-066 | API и ПО | SQL-инъекция | OWASP ASVS/CWE (кандидаты) | CANDIDATE |
| THR-067 | API и ПО | SSRF | OWASP ASVS/CWE (кандидаты) | CANDIDATE |
| THR-068 | API и ПО | XXE | OWASP ASVS/CWE (кандидаты) | CANDIDATE |
| THR-069 | API и ПО | Инъекция команд | OWASP ASVS/CWE (кандидаты) | CANDIDATE |
| THR-070 | API и ПО | Обход пути | OWASP ASVS/CWE (кандидаты) | CANDIDATE |
| THR-071 | API и ПО | Небезопасная десериализация | OWASP ASVS/CWE (кандидаты) | CANDIDATE |
| THR-072 | API и ПО | Нарушение объектной авторизации | OWASP ASVS/CWE (кандидаты) | CANDIDATE |
| THR-073 | API и ПО | Гонка регистрации | OWASP ASVS/CWE (кандидаты) | CANDIDATE |
| THR-074 | API и ПО | Повтор запроса с побочным эффектом | OWASP ASVS/CWE (кандидаты) | CANDIDATE |
| THR-075 | API и ПО | Обход лимитов API | OWASP ASVS/CWE (кандидаты) | CANDIDATE |
| THR-076 | Поставка | Подмена зависимости | NIST SSDF (кандидат); OWASP Agentic 2026 | CANDIDATE |
| THR-077 | Поставка | Компрометация сборки | NIST SSDF (кандидат); OWASP Agentic 2026 | CANDIDATE |
| THR-078 | Поставка | Подмена образа | NIST SSDF (кандидат); OWASP Agentic 2026 | CANDIDATE |
| THR-079 | Поставка | Подмена модели при импорте | NIST SSDF (кандидат); OWASP Agentic 2026 | CANDIDATE |
| THR-080 | Поставка | Утечка секрета CI | NIST SSDF (кандидат); OWASP Agentic 2026 | CANDIDATE |
| THR-081 | Поставка | Подмена тестового корпуса | NIST SSDF (кандидат); OWASP Agentic 2026 | CANDIDATE |
| THR-082 | Поставка | Подмена SBOM | NIST SSDF (кандидат); OWASP Agentic 2026 | CANDIDATE |
| THR-083 | Поставка | Подмена provenance | NIST SSDF (кандидат); OWASP Agentic 2026 | CANDIDATE |
| THR-084 | Поставка | Несанкционированный релиз | NIST SSDF (кандидат); OWASP Agentic 2026 | CANDIDATE |
| THR-085 | Поставка | Компрометация ключа подписи | NIST SSDF (кандидат); OWASP Agentic 2026 | CANDIDATE |
| THR-086 | Инфраструктура | Компрометация учётной записи | ATT&CK/CISA KEV (кандидаты) | CANDIDATE |
| THR-087 | Инфраструктура | Избыточные права контейнера | ATT&CK/CISA KEV (кандидаты) | CANDIDATE |
| THR-088 | Инфраструктура | Выход из изоляции контейнера | ATT&CK/CISA KEV (кандидаты) | CANDIDATE |
| THR-089 | Инфраструктура | Несанкционированный сетевой доступ | ATT&CK/CISA KEV (кандидаты) | CANDIDATE |
| THR-090 | Инфраструктура | Утечка через открытый порт | ATT&CK/CISA KEV (кандидаты) | CANDIDATE |
| THR-091 | Инфраструктура | Подмена конфигурации ОС | ATT&CK/CISA KEV (кандидаты) | CANDIDATE |
| THR-092 | Инфраструктура | Отказ хранилища | ATT&CK/CISA KEV (кандидаты) | CANDIDATE |
| THR-093 | Инфраструктура | Уничтожение резервных копий | ATT&CK/CISA KEV (кандидаты) | CANDIDATE |
| THR-094 | Инфраструктура | Истощение GPU | ATT&CK/CISA KEV (кандидаты) | CANDIDATE |
| THR-095 | Инфраструктура | Несанкционированный внешний канал | ATT&CK/CISA KEV (кандидаты) | CANDIDATE |
| THR-096 | Перспективные комбинации | Мультимодальное отравление знаний с каскадным влиянием | Гипотезы ALINA; NIST SP 2400-102 E2026 draft | CANDIDATE |
| THR-097 | Перспективные комбинации | Долговременное загрязнение памяти нескольких агентов | Гипотезы ALINA; NIST SP 2400-102 E2026 draft | CANDIDATE |
| THR-098 | Перспективные комбинации | Комбинация отзыва доступа и производных кешей | Гипотезы ALINA; NIST SP 2400-102 E2026 draft | CANDIDATE |
| THR-099 | Перспективные комбинации | Манипуляция независимой оценкой через общий источник | Гипотезы ALINA; NIST SP 2400-102 E2026 draft | CANDIDATE |
| THR-100 | Перспективные комбинации | Каскадное нарушение целостности версий KB и агентов | Гипотезы ALINA; NIST SP 2400-102 E2026 draft | CANDIDATE |

## Проверенные публикации
- NIST AI 100-2e2025, 24.03.2025, https://doi.org/10.6028/NIST.AI.100-2e2025 — официальная аннотация и Figure 2 (таксономия GenAI); не полный аудит текста.
- NIST SP 2400-102 E2026 IPD, 09.11.2026, https://doi.org/10.6028/NIST.SP.2400-102e2026.ipd — проект, не финальная рекомендация.
- OWASP LLM Top 10 2026, 03.08.2026, https://genai.owasp.org/resource/owasp-genai-llm-top-10-2026/ — проверена страница публикации.
- OWASP Agentic 2026, Appendix A, pp.39–40, https://genai.owasp.org/wp-content/uploads/2026/11/OWASP-Top-10-for-Agentic-Applications-2026-12.6-1-1.pdf — просмотрена матрица ASI01–10.

## Пример детализации (проектные меры, не результаты тестов)
THR-035 (обход ACL графа): авторизация каждого узла/ребра до обхода и агрегации; тест A/B на синтетическом графе, запрет выдачи закрытого узла и производного результата. THR-057 (подмена субъекта): идентичность из доверенного контекста, не из тела запроса; негативный тест несовпадения. THR-095 (несанкционированный внешний канал): deny-by-default egress, тест на изолированном стенде. Уточнение: номера примеров сверять с таблицей; нормативная применимость не установлена.
