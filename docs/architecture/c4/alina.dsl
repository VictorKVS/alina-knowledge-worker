workspace "ALINA Enterprise Knowledge Analyst" "FULL TO-BE and OTUS MVP C4 architecture. Design only; not a deployment attestation." {
    !identifiers hierarchical

    model {
        analyst = person "Корпоративный аналитик" "Задаёт вопросы по разрешённым документам; получает доказательные ответы."
        reviewer = person "Эксперт / проверяющий" "Принимает или отклоняет экспертные выводы."
        admin = person "Администратор / ИБ" "Управляет пользователями, политиками, источниками и инцидентами."
        executive = person "Руководитель" "Заказывает отчёт и рассматривает опубликованные результаты."

        directory = softwareSystem "Корпоративный IdP / каталог" "Целевая интеграция SSO/группы/роли. В MVP — локальный идентификационный адаптер." "External"
        enterprise = softwareSystem "Корпоративные ERP/CRM/СЭД" "Целевые источники деловых документов; только разрешённые интеграции." "External"
        documents = softwareSystem "Репозиторий разрешённых документов" "Локальный импорт PDF/сканов в MVP; расширяемое корпоративное хранилище в FULL." "External"
        experts = softwareSystem "Внешние профессиональные агенты" "Будущие потребители проверенных пакетов знаний." "Future"

        alina = softwareSystem "ALINA-Аналитик" "On-premises платформа доказательного мультимодального анализа корпоративных знаний; FULL architecture with MVP slice." {
            web = container "Web UI" "Ввод запросов, просмотр источников и отчётов, human review." "Web application" { tags "MVP,ControlPlane" }
            api = container "API Gateway" "Авторизация, API, rate limits, tenancy context, response shaping." "FastAPI / reverse proxy (proposal)" { tags "MVP,ControlPlane" }
            iam = container "Identity and Policy Service" "PEP/PDP, RBAC/ABAC, deny by default; permissions on evidence-derived data." "Policy service (proposal)" { tags "MVP,ControlPlane,Security" }
            ingest = container "Ingestion and Document Processing" "Source registry, hashing, parsing/OCR, page/region locators." "Python / OCR pipeline (proposal)" { tags "MVP,DataPlane" }
            evidence = container "Evidence and Graph Builder" "Extracts candidates, entities, relations, provenance, revisions and contradictions." "Python worker (proposal)" { tags "MVP,DataPlane" }
            retrieval = container "GraphRAG and Retrieval" "Vector and graph traversal, reranking and authorized evidence context." "Python service (proposal)" { tags "MVP,DataPlane" }
            orchestrator = container "Stateful Agent Orchestrator" "Planner, tools, state and checkpoint, bounded research workflow." "LangGraph or alternative (ADR pending)" { tags "MVP,ControlPlane" }
            quality = container "Review and Evaluation Service" "Citation checks, human approval, release receipts and test scoring." "Python service (proposal)" { tags "MVP,ControlPlane,Security" }
            serving = container "Local LLM Serving" "Offline generation and inference; model selection depends on GPU benchmark." "Ollama/llama.cpp/vLLM candidate" { tags "MVP,DataPlane" }
            metadata = container "Metadata / Workflow Store" "Document editions, ACL references, agent state and audit metadata." "PostgreSQL (proposed)" { tags "MVP,DataPlane,Database" }
            blobs = container "Source Object Store" "Versioned source binaries and extracted artifacts with retention controls." "Local encrypted volume / object store (proposal)" { tags "MVP,DataPlane,Database" }
            vectors = container "Vector Store" "Embeddings and chunk references subject to authorization." "Qdrant (candidate)" { tags "MVP,DataPlane,Database" }
            graph = container "Knowledge Graph Store" "Typed nodes/edges, source provenance, policy references and revisions." "Graph DB (ADR pending)" { tags "MVP,DataPlane,Database" }
            telemetry = container "Observability and Audit" "Traces/metrics/audit events with log redaction and release evidence." "OpenTelemetry / Prometheus / Grafana (proposal)" { tags "MVP,ControlPlane" }
            profiles = container "Method and Profile Registry" "Versioned professional profiles, algorithms and methodology approval." "Python / SQL (future)" { tags "Future,ControlPlane" }
            commissions = container "Expert Commission Service" "Configurable expert panels, independent review and conflict management." "Workflow service (future)" { tags "Future,ControlPlane" }
            experiments = container "Research and Backtesting Lab" "Hypotheses, simulations, predictions, measurements and comparisons." "Research service (future)" { tags "Future,DataPlane" }
            agentdesign = container "Agent Prompt and RAG Design" "Builds versioned task-specific prompt templates, retrieval profiles, evaluation protocols and agent configuration candidates from approved evidence; no direct uncontrolled deployment." "Python evaluation/configuration service (proposal)" { tags "MVP,ControlPlane,Security" }
            kb = container "Knowledge Base Registry and Publication" "Versioned KB manifests, approved corpus snapshots, per-agent permitted retrieval scope, publication/revocation lifecycle; no direct unrestricted graph exposure." "Policy-gated knowledge registry (proposal)" { tags "MVP,ControlPlane,Security" }
            packages = container "Knowledge Package Publisher" "Approved prompt/RAG/knowledge bundles for specialist agents." "Publishing service (future)" { tags "Future,ControlPlane" }
        }

        analyst -> alina "Запрашивает анализ и сверяет доказательства" "HTTPS"
        reviewer -> alina "Рецензирует выводы" "HTTPS"
        executive -> alina "Заказывает отчёты" "HTTPS"
        admin -> alina "Задаёт правила и проводит аудит" "HTTPS"
        alina -> documents "Получает разрешённые источники" "File import / API"
        alina -> directory "Проверяет identity и роли (FULL)" "OIDC / LDAP candidate"
        alina -> enterprise "Получает корпоративный контекст (FULL)" "Approved API"
        alina -> experts "Передаёт квалифицированные knowledge packages (FUTURE)" "Controlled API"

        analyst -> alina.web "Работает в интерфейсе" "HTTPS"
        reviewer -> alina.web "Принимает или отклоняет отчёт" "HTTPS"
        executive -> alina.web "Получает готовый отчёт" "HTTPS"
        admin -> alina.web "Ведёт аудит и настройки" "HTTPS"
        documents -> alina.ingest "Импортирует разрешённый файл" "Local file / upload"
        enterprise -> alina.ingest "Импорт/синхронизация документов (FULL)" "Approved connector"
        directory -> alina.iam "Предоставляет роли (FULL)" "Identity protocol"
        alina.web -> alina.api "Отправляет запросы" "HTTPS / JSON"
        alina.api -> alina.iam "Запрашивает identity/policy decision" "Policy API"
        alina.api -> alina.ingest "Отправляет авторизованный файл" "REST / job"
        alina.api -> alina.orchestrator "Запускает аналитическое задание" "REST / JSON"
        alina.ingest -> alina.blobs "Хранит сырой документ/артефакты" "Object API"
        alina.ingest -> alina.metadata "Регистрирует источник, ревизию и ACL" "SQL"
        alina.ingest -> alina.evidence "Передаёт ContentBlocks и locators" "Job / JSON"
        alina.ingest -> alina.iam "Проверяет политику приёма" "Policy API"
        alina.evidence -> alina.serving "Запрашивает извлечение сущностей" "Local inference"
        alina.evidence -> alina.metadata "Сохраняет claims и lineage" "SQL"
        alina.evidence -> alina.graph "Записывает типизированные связи" "Graph API"
        alina.evidence -> alina.vectors "Индексирует фрагменты" "Vector API"
        alina.orchestrator -> alina.retrieval "Запрашивает доказательства" "Query API"
        alina.retrieval -> alina.iam "Проверяет доступ на каждом переходе" "Policy API"
        alina.retrieval -> alina.graph "Авторизованный graph traversal" "Graph query"
        alina.retrieval -> alina.vectors "Ищет разрешённые embeddings" "Vector API"
        alina.retrieval -> alina.metadata "Проверяет источник/редакцию/ACL" "SQL"
        alina.orchestrator -> alina.serving "Генерирует ответ из разрешённого контекста" "Local inference"
        alina.orchestrator -> alina.metadata "Хранит состояние/checkpoints" "SQL"
        alina.orchestrator -> alina.quality "Передаёт ответ и свидетельства" "Review API"
        alina.quality -> alina.iam "Проверяет право публикации" "Policy API"
        alina.quality -> alina.metadata "Фиксирует исход, ссылки и журнал" "SQL"
        alina.quality -> alina.api "Возвращает разрешённый результат" "JSON"
        alina.evidence -> alina.kb "Предлагает доказательные кандидаты в KB" "Candidate manifest, no automatic approval"
        alina.quality -> alina.kb "Утверждает/отзывает версии KB после review" "Release decision"
        alina.kb -> alina.iam "Проверяет право публикации и выдачи KB" "Policy API"
        alina.kb -> alina.metadata "Сохраняет KBVersion, policy refs, signatures and status" "SQL"
        alina.retrieval -> alina.kb "Получает только разрешённую версию KB и её scope" "Knowledge scope API"
        alina.packages -> alina.kb "Получает утверждённый knowledge manifest (FUTURE)" "Signed package manifest"
        alina.agentdesign -> alina.kb "Запрашивает approved KBVersion и допустимую область" "Scoped KB API"
        alina.agentdesign -> alina.iam "Проверяет полномочия на дизайн и конфигурацию" "Policy API"
        alina.agentdesign -> alina.quality "Передаёт Prompt/RAG кандидаты и результаты eval на утверждение" "Review API"
        alina.quality -> alina.agentdesign "Возвращает approved/rejected decision" "Review decision"
        alina.agentdesign -> alina.metadata "Версионирует PromptTemplate и RAGProfile" "SQL"
        alina.orchestrator -> alina.agentdesign "Получает утверждённую конфигурацию агента" "Read-only approved config"
        alina.retrieval -> alina.agentdesign "Получает одобренный retrieval profile" "Read-only retrieval config"
        alina.packages -> alina.agentdesign "Формирует пакет только из утверждённого prompt/RAG профиля (FULL)" "Versioned artifact"
        alina.orchestrator -> alina.telemetry "Отправляет трассы без секретов" "OTLP"
        alina.api -> alina.telemetry "Отправляет метрики и события" "OTLP"
        alina.profiles -> alina.evidence "Задаёт профиль извлечения (FULL)" "Versioned profile"
        alina.profiles -> alina.orchestrator "Задаёт профиль анализа (FULL)" "Versioned profile"
        alina.commissions -> alina.quality "Результат независимого review (FULL)" "Review decision"
        alina.experiments -> alina.graph "Читает разрешённые данные для backtesting (FULL)" "Query API"
        alina.packages -> experts "Передаёт разрешённые knowledge packages (FUTURE)" "Controlled API"
    }

    views {
        systemContext alina "ALINA-C4-L1-FULL" "ALINA as one software system, all actors and external systems; target architecture." {
            include *
            autoLayout lr
        }
        systemContext alina "ALINA-C4-L1-MVP" "External persons and local document import only; other integrations are future." {
            include analyst reviewer executive admin alina documents
            autoLayout lr
        }
        container alina "ALINA-C4-L2-FULL" "Full container responsibilities, future modules and data/Control Plane." {
            include *
            autoLayout lr
        }
        container alina "ALINA-C4-L2-MVP" "Only containers planned for the OTUS MVP; not a claim they are deployed." {
            include analyst reviewer executive admin documents
            include alina.web alina.api alina.iam alina.ingest alina.evidence alina.retrieval alina.orchestrator alina.quality alina.serving alina.metadata alina.blobs alina.vectors alina.graph alina.telemetry alina.kb alina.agentdesign
            autoLayout lr
        }
        styles {
            element "Person" { shape person background #374151 color #ffffff }
            element "Software System" { background #075985 color #ffffff }
            element "External" { background #64748b color #ffffff }
            element "Future" { background #a1a1aa color #ffffff }
            element "Container" { background #0369a1 color #ffffff }
            element "Database" { shape cylinder }
            element "Security" { background #9f1239 color #ffffff }
        }
    }
}