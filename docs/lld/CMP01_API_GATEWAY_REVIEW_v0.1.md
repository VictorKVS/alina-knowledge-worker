# CMP-01 — Ревизия API Gateway
08.12.2026 | DESIGN_DRAFT / NOT_RUN. Простыми словами: шлюз — диспетчер входящих запросов, а не владелец прав доступа. CMP02 принимает решение о доступе; прикладные PEP исполняют его также при чтении и выдаче.

## Основания
[API security](../architecture/ALINA_API_KEYCLOAK_SECURITY_v0.1.md), раздел «Декомпозиция»: API01–06; [OpenAPI](../architecture/contracts/alina-architecture.openapi.yaml), info.description: «Not implemented and not qualified.» Это цитата из текущего проекта, не свидетельство реализации. RFC9700 §2.1/2.1.1/2.5 ранее отмечены проверенными в API dossier; первоисточник в данной ревизии не переоткрыт. RFC8725, OWASP API Security, OpenAPI 3.1 — SOURCE_REQUIRED для точных внешних цитат.

## Схема ответственности
```mermaid
flowchart TD
 U[Клиент] --> A[API01 TLS и маршрут]
 A --> B[API02 Проверка токена]
 B --> V[API04 Валидация и извлечение ресурса]
 V --> P{API03 CMP02 политика}
 P -->|ALLOW| E[API05 Прикладной PEP]
 P -->|DENY или UNKNOWN| X[Отказ]
 E --> R[Повторный контроль выдачи]
 R --> O[Ответ]
 P --> J[API06 CMP17 аудит]
 X --> J
 R --> J
 classDef edge fill:#dbeafe,stroke:#2563eb,color:#172554
 classDef sec fill:#ede9fe,stroke:#7c3aed,color:#2e1065
 classDef qa fill:#fef3c7,stroke:#b45309,color:#451a03
 class A,B,V edge
 class P,E,R sec
 class X,J qa
```
API04 разделяется на ранние ограничения размера/синтаксиса и валидацию команды до объектной авторизации. Это предлагаемое уточнение последовательности, не переименование API01–06. Аудит всех отказов по политике, без токенов. Схема концептуальна; рендер не проверен.

## Каталог существующих маршрутов
| POST | Владелец по текущему OpenAPI | Кандидат действия | Пробел |
|---|---|---|---|
| /v1/policy/decisions | CMP02 | policy.evaluate | principal/tenant/revision из тела не доверять; ограничить доступ к PDP |
| /v1/kb/candidates | CMP14 | kb.candidate.create | отделить команду от серверного manifest |
| /v1/kb/{kb_id}/versions/{version}/review | CMP14 | kb.review | доверенный reviewer, согласовать разделение ролей |
| /v1/kb/{kb_id}/versions/{version}/publish | CMP14 | kb.publish | авторитетная квитанция, атомарность |
| /v1/kb/{kb_id}/versions/{version}/revoke | CMP14 | kb.revoke | SLA и линеаризация отзыва |
| /v1/agents/knowledge/query | CMP08/09 | knowledge.query | сверить CMP16 как фасад, ACL производных |
| /v1/agents/designs | CMP11/12 | agent.design.propose | отделить кандидат от утверждённого manifest |

## Дефекты и открытые решения
D01: BearerAuth уже существует глобально, bearerFormat opaque-or-JWT-per-ADR; выбор токена и OIDC profile открыт. D02: только policy route явно содержит 401; остальные шесть требуют согласованного описания общих ошибок. D03: 413/429 не описаны ни в одном маршруте. D04: endpoint-level actions/scopes и правила идентичности не формализованы. D05: запросы используют модели результата; проверить схемы и выделить команды, не доверять клиентскому approval. D06: intake/task/status/cancel и agent binding отсутствуют в данном каталоге; определить применимость через SRS, не добавлять произвольно. D07: A01–A13 NOT_RUN; нужны route-specific oracle и независимая проверка. D08: лимиты, таймауты, идемпотентность и аудит требуют контрактов. Не считать дефекты доказанными уязвимостями работающего сервиса.

## Расчёт
Для устойчивой системы среднее число запросов в обработке L=λW (закон Литтла, точный литературный локатор SOURCE_REQUIRED). Пример допущения: 20 запросов/с × 0,25 с = 5 запросов в среднем, не предел concurrency и не p95. Реальные лимиты после профиля нагрузки и испытаний.

## Приёмка
A01–A13 сохранить; сопоставить каждому маршруту разрешённый и запрещённый субъект, ресурс, действие, expected status, отсутствие побочного эффекта/утечки, evidence. Отдельно проверять 401, 403/согласованный 404, 413, 429, 503 и отзыв. Не менять OpenAPI до согласования ADR и SRS. Код не изменён.
