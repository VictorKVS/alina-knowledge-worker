# SA — системные требования, DFD, контракты и состояние

24.12.2026 · DRAFT_HANDOFF · декомпозиция [SA-01](../SA-01_SRS.md), [SA-02–04](../SA-02_04_DATA_BEHAVIOR_CONTRACTS.md), [SA-05–07](../SA-05_07_SECURITY_NFR_ACCEPTANCE.md). Сохраняем их исходные 389 условий и идентификаторы; новые DR-FR не заменяют их и не объявляются проверенными. [BA](01_BUSINESS_PROCESS.md) → [паспорта](README.md#реестр-блоков) → [RTM](RTM.csv).

## 1. Контракт работы
Одна задача чтения одного неизменяемого SourceVersion; batch — несколько независимых RUN, проценты не скрывают отказ одного файла. Система определяет Principal на сервере; вход не содержит доверенной роли. P0 обработка без LLM, embedding и внешней сети. P1/P2 только отдельный мандат и версия маршрута. Результат включает все ожидаемые единицы, даже если failed.

- **DR-FR-01 (DR-01, P0):** система должна реализовать регистрация задания и полномочий с входом ReadRequest, Principal, PolicySnapshot и выходом IntakeEvent, JobToken; оракулы DR-T01A, DR-T01B. См. [паспорт](passports/DR-01.md) для точного поведения и ошибок.
- **DR-FR-02 (DR-02, P0):** система должна реализовать безопасный приём и неизменяемые байты с входом JobToken, ByteStream и выходом ContentObject, IntakeReceipt; оракулы DR-T02A, DR-T02B. См. [паспорт](passports/DR-02.md) для точного поведения и ошибок.
- **DR-FR-03 (DR-03, P0):** система должна реализовать идентификация формата и защитный шлюз с входом ContentObject, IntakeReceipt и выходом FormatDescriptor, SafetyDecision; оракулы DR-T03A, DR-T03B. См. [паспорт](passports/DR-03.md) для точного поведения и ошибок.
- **DR-FR-04 (DR-04, P0):** система должна реализовать паспорт источника и предварительная идентификация с входом ContentObject, SafetyDecision, FormatDescriptor и выходом SourcePassport; оракулы DR-T04A, DR-T04B. См. [паспорт](passports/DR-04.md) для точного поведения и ошибок.
- **DR-FR-05 (DR-05, P0):** система должна реализовать планировщик и выбор адаптера с входом SourcePassport, FormatDescriptor, SafetyDecision, PolicySnapshot и выходом ProcessingPlan; оракулы DR-T05A, DR-T05B. См. [паспорт](passports/DR-05.md) для точного поведения и ошибок.
- **DR-FR-06 (DR-06, P0):** система должна реализовать чтение txt и простого текста с входом ProcessingPlan, ContentObject и выходом UnitInventory, ExtractionResult; оракулы DR-T06A, DR-T06B. См. [паспорт](passports/DR-06.md) для точного поведения и ошибок.
- **DR-FR-07 (DR-07, P0):** система должна реализовать pdf с текстовым слоем с входом ProcessingPlan, ContentObject и выходом UnitInventory, ExtractionResult, OCRRequest; оракулы DR-T07A, DR-T07B. См. [паспорт](passports/DR-07.md) для точного поведения и ошибок.
- **DR-FR-08 (DR-08, P0):** система должна реализовать чтение docx с входом ProcessingPlan, ContentObject и выходом UnitInventory, ExtractionResult, VisualReference; оракулы DR-T08A, DR-T08B. См. [паспорт](passports/DR-08.md) для точного поведения и ошибок.
- **DR-FR-09 (DR-09, P0):** система должна реализовать локальный ocr страниц и областей с входом OCRRequest, ContentObject, ProcessingPlan и выходом ExtractionResult, VisualReference; оракулы DR-T09A, DR-T09B. См. [паспорт](passports/DR-09.md) для точного поведения и ошибок.
- **DR-FR-10 (DR-10, P0):** система должна реализовать восстановление структуры и карта визуальных объектов с входом UnitInventory, ExtractionResult, VisualReference и выходом ContentBlock[], VisualReference[], CoverageMap; оракулы DR-T10A, DR-T10B. См. [паспорт](passports/DR-10.md) для точного поведения и ошибок.
- **DR-FR-11 (DR-11, P0):** система должна реализовать каноническая модель и происхождение с входом ContentBlock[], CoverageMap, SourcePassport, ProcessingPlan и выходом RepresentationDraft; оракулы DR-T11A, DR-T11B. См. [паспорт](passports/DR-11.md) для точного поведения и ошибок.
- **DR-FR-12 (DR-12, P0):** система должна реализовать контроль качества и обработка неполноты с входом RepresentationDraft, CoverageMap, DefectList, PolicySnapshot и выходом QualityReport, GateDecision; оракулы DR-T12A, DR-T12B. См. [паспорт](passports/DR-12.md) для точного поведения и ошибок.
- **DR-FR-13 (DR-13, P0):** система должна реализовать фиксация представления и безопасный предпросмотр с входом RepresentationDraft, QualityReport, GateDecision, Principal и выходом RepresentationReceipt, PreviewManifest, ExportReceipt; оракулы DR-T13A, DR-T13B. См. [паспорт](passports/DR-13.md) для точного поведения и ошибок.
- **DR-FR-14 (DR-14, P1):** система должна реализовать перевод с выравниванием оригинала с входом RepresentationReceipt READY, TranslationRequest, GlossaryVersion и выходом TranslationAlignment, TranslationQualityReport; оракулы DR-T14A, DR-T14B. См. [паспорт](passports/DR-14.md) для точного поведения и ошибок.
- **DR-FR-15 (DR-15, P1):** система должна реализовать дополнительные офисные и электронные форматы с входом ProcessingPlan, ContentObject и выходом UnitInventory, ExtractionResult, VisualReference; оракулы DR-T15A, DR-T15B. См. [паспорт](passports/DR-15.md) для точного поведения и ошибок.
- **DR-FR-16 (DR-16, P1):** система должна реализовать изображения, схемы и формулы с входом VisualReference, ImageObject, PolicySnapshot и выходом VisualEvidence, VisualCandidate[]; оракулы DR-T16A, DR-T16B. См. [паспорт](passports/DR-16.md) для точного поведения и ошибок.
- **DR-FR-17 (DR-17, P2):** система должна реализовать чтение веб-страниц с входом AuthorizedURLRequest, EgressPolicy и выходом ByteStream, WebSnapshot; оракулы DR-T17A, DR-T17B. См. [паспорт](passports/DR-17.md) для точного поведения и ошибок.
- **DR-FR-18 (DR-18, P2):** система должна реализовать транскрипция аудио и видео с входом ContentObject, ProcessingPlan и выходом TimedTranscript, VisualReference, CoverageMap; оракулы DR-T18A, DR-T18B. См. [паспорт](passports/DR-18.md) для точного поведения и ошибок.

### DFD: движение данных
```mermaid
flowchart LR
  U["Авторизованный пользователь"] -->|ReadRequest и байты| I["Intake / PEP"]
  I -->|проверка мандата| A[("ACL / Policy")]
  I -->|ContentObject| O[("Immutable store")]
  I -->|JobToken| W["Orchestrator"]
  W -->|Read-only snapshot и plan| P["Isolated parser / OCR"]
  O -->|read-only capability| P
  P -->|ExtractionResult / UnitInventory| N["Canonicalizer"]
  N -->|draft| Q["Quality gate"]
  Q -->|QualityReport / receipt| DB[("Metadata / representations")]
  A -->|recheck| Q
  DB -->|authorized preview / export| U
  DB -->|READY receipt, recheck policy| K["BP-01.05/06/07"]
  W -->|metadata only| T[("Trace + evidence")]
  Q -->|metadata only| T
```

## 2. Таблица логических типов (v1 draft)
Все идентификаторы непрозрачные строки; обязательный ISO-8601 UTC timestamp там, где создаётся запись. Nullable только явно обозначенные поля; unknown — отдельный status/reason, не пустой текст. ID не служит авторизацией. Все внешние/сохранённые форматы JSON UTF-8. Типы ниже нормативны для проектирования, не сгенерированный JSON Schema или OpenAPI.

| Тип | Обязательные поля и инварианты |
|---|---|
| ReadRequest | request_id, purpose enum(read/prepare_analysis), source_kind enum(upload/authorized_local_import), declared_name, requested_profile, idempotency_key, optional encoding_hint. Файл передаётся потоком; произвольный путь от клиента запрещён. |
| Principal | principal_id, session_id, scope_id, server_verified=true; берётся из серверного контекста. |
| PolicySnapshot | policy_id, version, classification, permission_set, expiry, capability_limits; серверный, отзыв проверяется по текущей политике, а не только snapshot. |
| JobToken | run_id, principal_id, scope_id, policy_version, expiry; внутреннее непрозрачное ограниченное полномочие, не Bearer клиента. |
| ByteStream | stream_id, declared_size nullable, bytes; фактический размер независимо проверяется. |
| IntakeEvent / IntakeReceipt | event_id, run_id, scope_id, content_object_id, source_version_id, acquired_at, digest, persisted_at; новый event даже для тех же байтов. Receipt только при подтверждённой фиксации. |
| ContentObject | content_object_id, source_version_id, scope_id, sha256 (64 lowercase hex), byte_size≥0, immutable_ref (внутренний), registered_at. Объект только read-only после фиксации. |
| FormatDescriptor / SafetyDecision | detected_format, observed_signatures, declared_format, format_match, candidate_encoding nullable, conflict_reason nullable, policy_version, decision enum(ALLOW/BLOCK/REVIEW), reasons[], limits. ALLOW не значит «не содержит вредоносного кода». |
| SourcePassport | source_version_id, revision, sha256, format, fields[{name,value nullable,state observed/claimed/unknown,locator nullable,method}], language_status, bibliography_status. Неизвестный автор/издание не выдумывается. |
| ProcessingPlan | plan_id, version, run_id, source_version_id, policy_version, profile_id, registry_version, mode pilot/qualified, steps[{step_id,tool_id,tool_version,required,resource_budget,fallback_id nullable}], stop_rules, manifest_digest. Bootstrap probe DR-04 по заранее допущенному узкому профилю; новая ревизия паспорта после DR-10. |
| UnitInventory | source_version_id, scope_definition, units[{unit_id,kind,locator,required,ordinal}], inventory_method, complete boolean. PDF page (1-based), DOCX part element, TXT line range, EPUB spine, etc. Unknown inventory запрещает READY. |
| ExtractionResult | run_id, step_id, attempt_id, source_version_id, unit_id, blocks[], outcome, method_version, tool_id, warnings[], elapsed_ms, input_digest, artifact_digest. Даже при timeout запись failed unit. |
| OCRRequest | unit_id, page/region locator, render_config, lang_profile, source_version_id, limits, plan_id. |
| ContentBlock | block_id, unit_id, kind enum(paragraph/heading/list/table/cell/formula/image/footnote/other), ordinal, raw_text nullable (только наблюдаемое), normalized_text nullable, locator, method, version, source_version_id, input_digest, confidence nullable, normalization_rule nullable, parent_id nullable. Raw не изменяется. |
| BlockLocator | kind, source_version_id, unit_id, part_path nullable, page_index nullable (1-based), line_start/end nullable, byte_start/end_exclusive nullable, bbox nullable {x,y,w,h,units,origin,rotation}, element_path nullable; заполнен хотя бы один воспроизводимый адрес (не только ordinal), валидация границ по типу. |
| VisualReference / VisualEvidence | visual_id, source_version_id, unit_id, locator, kind, object_digest nullable, interpretation_status, observed_data, candidate_interpretation nullable, reviewer_status. Для P0 достаточно локатора и UNINTERPRETED; если обязательна интерпретация, профиль не P0. |
| CoverageMap | all_expected_unit_ids, unit_results[{unit_id,state,reason nullable,required,block_ids}], inventory_complete, missing_unit_ids, duplicated_unit_ids; уникальность и равенство множеств, запрещены неожиданные unit IDs. |
| RepresentationDraft | representation_id, schema_version, source_version_id, plan_id, run_id, source_passport_revision, blocks[], visual_refs[], coverage, defects[], representation_digest, config_fingerprint. Digest вычисляется по версионной canonical serialization без самого digest; identity scoped. |
| DefectList / QualityReport | defect_id, code, unit_id nullable, severity critical/major/minor, reason, review_state; report_id, representation_id, checks[], metrics{}, defects[], reviewer_ref nullable, coverage, gate_version. Отсутствие runtime ground truth ≠ CER 0. |
| GateDecision | decision enum(READY/REVIEW_REQUIRED/BLOCKED), reason_codes[], report_id, policy_version, evaluated_at; READY только при инвариантах и согласованном профиле, не итог BP-01.11. |
| RepresentationReceipt | receipt_id, representation_id, source_version_id, scope_id, gate, digest, persisted_at, receipt_signature nullable; только после commit. |
| PreviewManifest / ExportReceipt | receipt_id, representation_id, current_policy_version, selected_blocks, permitted_original_refs, coverage_summary, warning, format (json/txt), byte_count, digest. Recheck ACL при выдаче; никаких сырых секретов в trace. |
| TranslationRequest / GlossaryVersion | authorized target_language, representation_id, segment_scope, glossary_id/version/digest, terminology constraints. |
| TranslationAlignment / TranslationQualityReport | source_block_id, source_span, target_segment_ids, target_text, tool_version, glossary_version, defect report, reviewer_ref, gate; исходный локатор сохраняется. |
| AuthorizedURLRequest / EgressPolicy / WebSnapshot | URL, scope, permitted destinations, expiry, resolved_ip policy, redirect chain, status, retrieved_at, MIME, bytes_digest. DR-17 только через отдельный acquisition. |
| ImageObject / VisualCandidate / TimedTranscript | source_version_id, locator/region or t_start_ms/t_end_ms, measured observation, candidate_text nullable, method_version, uncertainty, gap_reason nullable; медиа отдельный representation, не заменяет оригинал. |

### Состояния
Work RUN следует [process-contract.v1](../../../knowledge/process-contract.v1.json): READY→IN_PROGRESS→DONE/BLOCKED/REVIEW_REQUIRED. Шаг: PENDING→READY→IN_PROGRESS→DONE/BLOCKED/NOT_APPLICABLE/REVIEW_REQUIRED. Все terminal immutable; на новом RUN retry связывается previous_run_id; локальный bounded attempt до закрытия того же шага. Обязательный шаг с блокировкой не даёт разрешения продолжать зависимую обработку; закрываем оставшиеся N/A с причиной. N/A обязательного результата не может дать DONE. Существующий process_engine требует проверки и дополнения guard до активации. Representation status отделён: READY означает пригодность чтения только для текущего профиля; REVIEW_REQUIRED может иметь partial; BLOCKED — не выдавать документ. RUN DONE только при READY и наличии receipt. REVOKED — текущая политика доступа, не переписывает исторические RUN.

```mermaid
stateDiagram-v2
  [*] --> READY
  READY --> IN_PROGRESS
  IN_PROGRESS --> DONE: READY representation + receipt
  IN_PROGRESS --> REVIEW_REQUIRED: gap or uncertain quality
  IN_PROGRESS --> BLOCKED: deny or unavailable requirement
  DONE --> [*]
  REVIEW_REQUIRED --> [*]
  BLOCKED --> [*]
```

### 3. API (проект новых маршрутов, не существующие endpoints)
| Операция | Вход | Выход и условия |
|---|---|---|
| POST /api/v1/reader/jobs | ReadRequest + bounded multipart stream | 202 job_id/run_id или 400/403/413/415; idempotency scoped. |
| GET /api/v1/reader/jobs/{id} | серверная сессия | 200 status, coverage counts, errors[], trace_id; 404 для неизвестного/чужого. |
| GET /api/v1/reader/jobs/{id}/representation | session, version | 200 authorised READY/partial marked draft; 409 если нет представления; 404 при deny. |
| GET /api/v1/reader/jobs/{id}/units/{unit} | session | 200 safe preview, locator; no raw active content; denial hides existence. |
| POST /api/v1/reader/jobs/{id}/cancel | token/session, current state | 202 отмена, bounded stop, после terminal 409; журнал. |
| POST /api/v1/reader/jobs/{id}/export | format, scope, version | 200/202 receipt; source and current ACL rechecked; no export after revoke. |

Error envelope: code, message (safe), trace_id, retryable, optional unit_id for authorized owner only. HTTP success транспорта не означает READY. Все POST проверяют Host/Origin/token и ограничения; GET тоже проверяет права, не только «localhost». Запрос не может передать произвольный filesystem path. Серверный ACL, rate limits, auth model обязательны до многопользовательской выдачи; single-user пилот не квалифицируется как multi-tenant.

## 4. Decision table (DMN-кандидат, ordered first-match)
| Приоритет | Предикат | Результат |
|---|---|---|
| 1 | право неизвестно/отозвано / запрет формата/ресурса | BLOCKED |
| 2 | превышение жёсткого бюджета или commit failure | BLOCKED, staging cleaned |
| 3 | вход неидентифицируемый или contested encoding | REVIEW_REQUIRED, no next reader until approved |
| 4 | inventory incomplete / missing mandatory unit / critical defect / unverified quality | REVIEW_REQUIRED, partial draft if authorized |
| 5 | required coverage complete + all gates + durable receipt | DONE / representation READY |
| 6 | иначе | REVIEW_REQUIRED; никогда не fallback в READY |

Строгое правило: экспорт/передача зависит от текущей policy, даже если исторический gate был READY. Полная спецификация JSON Schema, OpenAPI и проверка BPMN/DMN входят в DEV-G0, а не заявляются сделанными.
