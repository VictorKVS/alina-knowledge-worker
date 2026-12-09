# ALINA — защита API и Keycloak
2026-12-08 | DESIGN_DRAFT | NOT_RUN. Keycloak — кандидат IdP, не утверждённый продуктовый выбор. CMP01/02/16/17/18; не добавлять новый CMP.
## Границы
Browser → Keycloak OIDC authorization code + PKCE S256 → клиент → HTTPS API CMP01 → проверка access token → CMP02 PEP/PDP → прикладной компонент → ACL документа/chunk/node/edge/derived artifact. Сервисные агенты используют отдельные confidential clients и client credentials; не наследуют автоматически полномочия пользователя. Делегирование отдельно согласовать. CMP17 получает обезличенные события, не токены. Keycloak не заменяет объектную авторизацию.
## Декомпозиция и требования (кандидаты)
| ID | Функция | Вход → выход | Контроль |
|---|---|---|---|
| API01 | TLS и маршрутизация | HTTPS request → route | доверенный proxy, лимиты, закрытые внутренние порты |
| API02 | Проверка токена | bearer → trusted principal | подпись, allowlist alg, iss, aud, exp, nbf если присутствует, тип access token, доверенный JWKS; неизвестный ключ fail closed |
| API03 | Авторизация | principal/action/resource/purpose → decision | deny default, актуальная политика, объектные и функциональные права |
| API04 | Валидация | request → typed command | OpenAPI, размер, rate limits, безопасные ошибки |
| API05 | Выполнение | authorized command → response | повторная проверка на границе данных и выдачи, ACL производных |
| API06 | Аудит | decision/result → receipt | correlation ID, без секретов, контролируемая запись |
| IAM01 | Аутентификация | login → session | MFA для привилегированных, PKCE, exact redirect URI, CSRF |
| IAM02 | Сервисная идентичность | client authentication → token | отдельные клиенты, минимальные scopes, ротация секретов |
| IAM03 | Жизненный цикл | role/revoke/key change → policy state | локальная проверка JWT не обеспечивает немедленный отзыв; определить допустимую задержку и механизм актуализации |
## Тесты до кода
A01 валидный access token и ACL → разрешённая операция; A02 нет токена/истёкший/поддельный/чужой issuer или audience/ID token → 401; A03 валидный токен без права → 403 либо согласованный 404 без утечки; A04 подмена resource ID и scope → нет чужих данных; A05 agent без tool scope → нет вызова; A06 отзыв после выдачи JWT → отказ в пределах согласованного SLA, тест гонки; A07 ротация ключа и неизвестный kid → только доверенные ключи, без обхода; A08 IAM/PDP недоступен и актуальность не подтверждается → отказ; A09 превышение лимита → 429/413 по контракту; A10 прямой обход gateway → нет неавторизованного доступа; A11 логи → нет bearer/secret; A12 redirect/PKCE/CSRF негативные тесты; A13 доступ к графу/кэшу/производным → ACL сохранён. Все NOT_RUN; oracle уточнить по маршрутам.
## Источники
RFC 9700 (январь 2025) https://www.rfc-editor.org/rfc/rfc9700.html §2.1, §2.1.1, §2.5 проверены: точные redirect URI, PKCE, асимметричная аутентификация клиента. Кандидаты для дальнейшей проверки: https://www.keycloak.org/documentation , https://www.rfc-editor.org/rfc/rfc8725 , https://owasp.org/API-Security/ . Версия Keycloak, схема realm, JWKS cache, revocation SLA, TLS/СКЗИ применимость, HA/backup, OpenAPI securitySchemes и endpoint-level policy — OPEN. Не утверждать соответствие требованиям ГИС/КИИ по факту применения Keycloak.
## Порядок
P0 до ingestion: инвентаризация существующего CMP01/02/OpenAPI, ADR выбора IdP, ICOM/DFD/UML, каталог API и матрица субъект-ресурс-действие, threat model, независимые тесты, затем реализация CODEX и интеграция с CMP03. Без внешних API, синтетические данные в CI.
