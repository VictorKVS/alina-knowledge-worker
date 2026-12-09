# CMP-01.02 — протокол разработчика
Трасса TZ-M01/M08 → TZ-T01/T08 → ALINA-CMP01-ALG02; версия 09.12.2026.
Reference implementation / developer verified / NOT_QUALIFIED.

Контракт: IdentityGate.execute(credential, tenant, purpose, trace_id) → immutable ServerContext; поля совпадают с текущей JSON Schema; иначе IdentityRejected с DomainError(code, trace_id). Credential и trace поступают только из доверенного транспорта. Tenant/purpose — подсказки, проверяются по ответу доверенного IAMAdapter. Adapter.verify обязан проверять credential, membership и разрешённость цели. Snapshot выдаёт актуальную ревизию/epoch. CMP-01.04 отдельно проверяет ресурс, действие и актуальность; race между вызовами требует повторного gate перед commit. IAM не реализован этим модулем.

Решения: Protocol вместо жёсткой зависимости от JWT/OIDC, поскольку выбор профиля ещё не утверждён; проверка криптографии не самодельная. RFC 8725 §3 (Yaron Sheffer, Dick Hardt, Michael B. Jones), как указано в альбоме, применяется при выборе JWT; тест недоверенного issuer/audience требует реального адаптера. Абсолютный monotonic deadline для обоих обращений, wall clock только для expiry. Исключения адаптера редактируются, cancellation не подавляется. Frozen DTO и проверка типизации epoch исключают bool как integer. Численные лимиты в тестах не production defaults.

RED: ошибка импорта до реализации. GREEN: 24 теста, включая 14 новых и 10 регрессионных. Команда PYTHONPATH=src python -m unittest discover -s tests/gateway -v, Python 3.12.16.
GW-02-T01 missing; T02 expired; T03 unverified adapter outcome (не реальный issuer/audience); T04 tenant; T05 unavailable/timeout/stale; T06 valid. Дополнительно purpose, inactive, bad epoch, wrong snapshot, oversize, cancellation. Нет сетевого IAM, HTTP интеграции, криптографического профиля, обязательного аудита CMP-17 или независимой квалификации. ГОСТ проверяется отдельно.
