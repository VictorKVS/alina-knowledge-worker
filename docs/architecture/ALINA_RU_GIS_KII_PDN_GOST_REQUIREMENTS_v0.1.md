# ALINA-REG-BASELINE-001 — Нормативное проектирование ГИС, КИИ и ПДн + ГОСТ к ПО

**Дата оценки:** 2026-12-07. **Статус:** VERIFIED_METADATA_AND_SCOPE + CLAUSE_EXTRACTION_REQUIRED + APPLICABILITY_PENDING. Источники найдены и названы; наличие нормативного акта в реестре не делает весь его текст обработанным и не означает юридического соответствия ALINA. Важно различать действующую редакцию, будущую редакцию и проекты изменений.

## 1. Сначала определяем применимость по статусу системы

| Профиль | Входные факты для решения | Правило | Проектное следствие |
|---|---|---|---|
| P-GIS | акт создания/эксплуатации, оператор, собственник, вид ГИС/ИС госоргана, уровень/класс, данные | Применять требования к реально подпадающим системам, а не по одному названию заказчика | GIS applicability card, controls и отдельный deployment/attestation plan |
| P-KII | субъект КИИ, перечень объектов, сфера деятельности, акт категорирования, значимость (или отсутствие статуса) | Не объявлять платформу ЗОКИИ 1-й категории без установленных фактов | KII profile, boundaries/segmentation, incident and security obligations |
| P-PDN | состав данных, цели, категории субъектов, оператор/обработчик, модели угроз, уровень защищённости ИСПДн | Установить фактическую обработку ПДн и применимый режим | privacy data flow, access/legal basis, consent/retention/destruction controls |
| P-MIXED | пересечение GIS + KII + PDN | Объединять требования по источникам/областям действия, отмечать перекрытия и противоречия | Unified controls matrix with each originating normative clause |
| P-OTUS | учебный локальный MVP | учебная модель не имеет аттестата ГИС/ЗОКИИ/ИСПДн | тестировать архитектурные меры, не заявлять нормативную аттестацию |

## 2. Реестр — нормативная первичная проверка и текущие риски

| ID | Документ, редакция и источник | Область применения / архитектурный результат | Проверка и оговорка |
|---|---|---|---|
| LAW-149 | 149-ФЗ, ст. 14/16, [правовой портал/официальная база — проверить актуальный текст](https://www.consultant.ru/document/cons_doc_LAW_61798/) | ГИС и защита информации, цели/обмен и доступ | REGISTERED; pinpoint text pending |
| GIS-117 | ФСТЭК № 117 от 11.04.2025, вступил в силу **01.03.2026**, редакция с изменениями № 137 от 08.05.2026, [документ](https://base.garant.ru/483426442/), [изменения](https://base.garant.ru/414739103/) | Требования защиты информации в ГИС и иных предусмотренных системах, безопасная интеграция, защита жизненного цикла | VERIFIED ACT/CHANGE; №137 частично **01.09.2026**, отдельный пункт **01.03.2027** — не смешивать; точная действующая редакция на дату review обязана сверяться по пунктам |
| GIS-17 | ФСТЭК № 17 от 11.02.2013 | Историческая база; с 01.03.2026 заменена приказом №117 для рассматриваемой области | SUPERSEDED_FOR_NEW_BASELINE; сохранён для history/legacy audit, не считать параллельным общим обязательным документом |
| PDN-152 | 152-ФЗ, особенно ст. 6, 18.1, 19, 21; [Минтруд](https://mintrud.gov.ru/docs/laws/130), [ст.19 редакция 2026](https://www.consultant.ru/document/cons_doc_LAW_61801/ca9e5658710519f09ab2fdb8196fcb3eb024a051/) | Основание обработки, организационные меры, защита, прекращение обработки, обезличивание/удаление | LAW VERIFIED; exact latest clauses pending |
| PDN-1119 | ПП РФ № 1119 от 01.11.2012, [текст](https://base.garant.ru/70252506/) | Требования безопасности ПДн в ИСПДн и выбор уровня защищённости | VERIFIED DOCUMENT; applicability by factual processing |
| PDN-21 | ФСТЭК № 21 от 18.02.2013, [текст](https://base.garant.ru/70380924/) | Некриптографические организационные и технические меры ИСПДн | VERIFIED; проект замены в 2026 отдельно как DRAFT_NOT_EFFECTIVE until official entry |
| PDN-378 | Приказ ФСБ № 378 от 10.07.2014 | Требования при использовании СКЗИ для защиты ПДн (если применяется) | REGISTERED / OFFICIAL_TEXT_AND_APPLICABILITY_REQUIRED |
| KII-187 | 187-ФЗ от 26.07.2017, [официальный CERT.GOV](https://www.cert.gov.ru/materialy/pravovye-osnovaniya/federalnyy-zakon-ot-26-07-2017-g-187-fz-o-bezopasnosti-kriticheskoy-informatsionnoy-infrastruktury-r/), [редакция](https://www.consultant.ru/document/cons_doc_LAW_220885/) | Обязанности субъекта, оценка объекта, устойчивость и взаимодействие | REGISTERED, partial official description verified; actual category still requires act |
| KII-127 | ПП РФ № 127 от 08.02.2018 | Правила и критерии категорирования объектов КИИ | REGISTERED / CLAUSE_REQUIRED |
| KII-235 | ФСТЭК № 235 от 21.12.2017, [редакции](https://base.garant.ru/71886248/) | Создание и функционирование системы безопасности значимых объектов | VERIFIED DOCUMENT; изменения с будущей датой **01.03.2027** учитывать отдельно; конкретные пункты pending |
| KII-239 | ФСТЭК № 239 от 25.12.2017 | Требования безопасности значимых объектов КИИ | REGISTERED / CLAUSES_AND_CHANGES_REQUIRED; проекты изменений не принимать за действующую норму |
| KII-236 | ФСТЭК № 236 от 22.12.2017 | Сведения о категорировании | REGISTERED / CLAUSE_REQUIRED |
| KII-FSB | НПА ФСБ по ГосСОПКА, выявлению, реагированию и уведомлениям | Протоколы SOC/IR, внешние интерфейсы и журналирование | REGISTERED AS FAMILY / EXACT ORDERS AND REVISIONS REQUIRED |
| STD-TZ | [ГОСТ 34.602-2020](https://protect.gost.ru/gost/details/5876f733-ee91-431a-8cb6-9e02ea2436ac), Росстандарт | Структура и правила оформления ТЗ автоматизированной системы | OFFICIAL METADATA VERIFIED; область применения определяется основанием включения стандарта в проект |
| STD-STAGES | ГОСТ 34.601 (версию/действие уточнить) | Стадии создания АС, архитектурные gate | VERSION_AND_TEXT_REQUIRED |
| STD-DOCS | ГОСТ 34.201 (версию/действие уточнить) | Комплект проектных/эксплуатационных документов | VERSION_AND_TEXT_REQUIRED |
| STD-PMI | ГОСТ 19.301-79, [требования к содержанию ПМИ](https://base.garant.ru/70411264/948c9c0734b6e944a4727660f2d5a027/) | Объект испытаний, требования, методы/условия, документы | TEXT_SECTION VERIFIED; precise applicability to program vs AS-level test TBD |
| STD-SSDLC | [ГОСТ Р 56939-2024](https://protect.gost.ru/gost/details/f3818925-a96f-4f55-96e9-46b44720ee64), Росстандарт | Безопасная разработка ПО и устранение уязвимостей | OFFICIAL METADATA VERIFIED, clause 5.6.3.1 secondary text checked, full text/license pending |
| STD-ARCH | ISO/IEC/IEEE 42010:2022, ISO/IEC/IEEE 29148:2018, ISO/IEC 25010:2023 | Architectures/viewpoints, requirements, product quality | STANDARDS RECORD VERIFIED, full clause text pending |

## 3. Реальные архитектурные последствия (обязательный «design response»)

| REQ candidate | Обоснование и область | Архитектурный отклик ALINA | Схемы и испытание |
|---|---|---|---|
| SEC-DATA-01 | 152-ФЗ/ПП1119/ФСТЭК21 когда P-PDN применим | классификация данных, policies, RBAC/ABAC, шифрование при основании, уничтожение/retention, ограничение LLM context | DFD/ER, ACL tests, privacy review |
| SEC-GIS-01 | ФСТЭК117 когда P-GIS применим | secure deployment, segmented trust zones, supplier/connector boundary, logging, integration controls | C4/Deployment/DFD, security testing |
| SEC-KII-01 | 187-ФЗ/ПП127/235/239 когда P-KII применим | resilience, incident integration, boundary controls and operator obligations, no unverified category assumption | threat model, backup/IR tests, compliance evidence |
| DEV-SSDLC-01 | ГОСТ Р 56939-2024 (применимость по ТЗ/закупке/оценке) | secure-by-design, code review, SAST/SCA/DAST when relevant, SBOM/provenance, vulnerability handling | CI/qualification/evidence, threat model |
| DOC-TZ-01 | ГОСТ 34.602-2020 при выбранной нормативной базе ТЗ | ТЗ с назначением, функциями, качеством, информационными связями, безопасностью и приёмкой | BRD→SRS→Architecture→TEST |
| QA-PMI-01 | ГОСТ 19.301-79 при применимости к программной части | ПМИ и методики проверки требований из ТЗ | test plan, fixtures, oracle, signed report |
| KB-ACL-01 | продуктовый инвариант ALINA: права source и derived knowledge | Policy checks at source, chunks, graph nodes/edges, summaries, embeddings, caches, release | deny User B, source revocation, tenant isolation |
| KB-PROV-01 | продуктовый инвариант ALINA: traceable source/evidence | SourceVersion → Claim → KBVersion → AgentBinding → answer | ER/Graph/Sequence/citation tests |

**Важное ограничение:** строки SEC-DATA/GIS/KII являются **кандидатами проектных мер**, а не утверждениями, что каждый конкретный пункт названных НПА предписывает все перечисленные меры. Для правового соответствия нужен отдельный verified `NormClause → ApplicabilityDecision → ImplementationControl → TEST` по каждому актуальному пункту.

## 4. Формат карточки обязательного пункта

Никакая норма не должна попадать в SRS без `norm_id`, `exact edition/effective_from`, `source URL/document SHA`, `clause`, `verified text/paraphrase`, `subject/object applicability`, `mandatory_or_recommended`, `controlled process/data`, `REQ ID`, `C4/DFD/ADR`, `TEST ID`, `reviewer`, `verification status`. Если не установлен факт ГИС/ЗОКИИ/ИСПДн, ставить `APPLICABILITY_PENDING`, но проектировать возможный будущий профиль как FULL target.

## 5. Правила актуализации

- Разделять дату публикации, регистрации, вступления в силу, дату изменения и будущие требования.
- Для №117 и №137 фиксировать статус пункта на **07.12.2026**, не переносить нормы с 01.03.2027 в CURRENT baseline.
- Не превращать публичный проект нового приказа по ИСПДн (2026) в действующий приказ №21.
- Для изменения 235/239 проверять опубликованный приказ и дату вступления; сообщения о проекте — не источник обязательной нормы.
- Фактическую систему классифицировать как ГИС/КИИ/ПДн по документам заказчика, а не потому, что проект ориентирован на госкорпорацию.

## 6. Не закрытые нормативные задачи

1. Получить/проверить полные тексты и изменения (особенно 117/137, 235/239 и замену 21), выписать пункты и дату действия.
2. Определить границы объекта, категорию/класс и актуальные угрозы по утверждённым документам конкретного заказчика.
3. Отдельно составить обязательную матрицу применимости ГИС/КИИ/ПДн и определить совмещение мер без двойного зачёта.
4. Извлечь требования к безопасной разработке и программе/методике испытаний из ГОСТ с конкретным пунктом.
5. Согласовать с правовым/ИБ экспертом; не объявлять ни аттестацию, ни сертификацию, ни соответствие до evidence.
