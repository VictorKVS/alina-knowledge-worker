# 00.3 — Восстановление запуска и пакет архитектурной экспертизы
08.12.2026 | PROPOSED / NOT_RUN

## Исходное состояние
Прочитаны README, alina.py (начало), requirements.txt, config.example.json, father-architecture-quality.yml и CMP02 ADR. README требует Python 3.11+, локальный порт 8768. Код содержит SQLite WAL/FTS5, study/process_engine, source_filter, сканирование. requirements: pypdf, pypdfium2, Pillow. pyproject.toml по проверенному пути 404. Наличие кода не доказывает запуск. Текущий CI проверяет архитектурные контракты, не полный runtime. CMP02 PROPOSED/NOT_IMPLEMENTED.

## Решение
Переиспользовать существующее ядро вместо переписывания. Вертикальный срез: синтетический TXT → разрешённый приём → hash/locator → поиск → локальная модель → ответ с источником → отрицательная проверка доступа. Первый этап — воспроизводимый запуск и baseline существующих тестов, затем согласование минимальных контрактов P0 и тест-first реализация. Не подключать реальные закрытые документы к незащищённому стенду. Не выдавать FTS5 за GraphRAG.

```mermaid
flowchart TD
 A[Существующий runtime] --> B[Изолированный тестовый запуск] --> C{Baseline PASS?}
 C -->|Нет| D[Дефект и регрессионный тест] --> B
 C -->|Да| E[Контракты P0 и независимые oracle] --> F[Вертикальный срез] --> G[Сквозные испытания] --> H[Пакет архитекторам]
 classDef qa fill:#fef3c7,stroke:#b45309,color:#451a03
 classDef impl fill:#dcfce7,stroke:#15803d,color:#052e16
 class B,C,D,G qa
 class A,E,F,H impl
```

## Приёмка и пакет ревью
R01 точный commit, Python, зависимости, конфигурация без секретов; R02 baseline тестов с stdout/exit code; R03 изолированный запуск и HTTP smoke; R04 синтетический документ с локатором и проверяемым поиском; R05 локальная LLM и подтверждённая цитата; R06 отказ при отсутствии доступа и недоступности политики; R07 ADR, C4/DFD, OpenAPI, threat model, RTM, ограничения и воспроизводимый сценарий для независимых архитекторов. Все NOT_RUN. R01–04 проверяют baseline, R05–07 целевой срез; критерии детализировать до кода. Не утверждать готовность или compliance.

Источники по месту: [README](../README.md), [runtime](../alina.py), [CI](../.github/workflows/father-architecture-quality.yml), [CMP02 ADR](architecture/FATHER_CMP02_IAM_POLICY_ARCHITECT_DECISION_v0.1.md). Цитата README: «the current runtime is not yet the complete ALINA analytical architecture». Внешние научные локаторы и рендер схемы не проверены.
