# DEV-LIB-001 — план реализации и программные библиотеки ALINA
25.12.2026 · PROPOSED / INVENTORY_PENDING · проект к согласованию. Основание: пользовательский вопрос о библиотеках и устранении лимита большого TXT. База: [6ec36d2](https://github.com/VictorKVS/alina-knowledge-worker/commit/6ec36d2ae8ecafcbd8c9445546ef97cd9dd58536).

## 1. Что известно
Проверено содержимое файлов requirements.txt и requirements-dev.txt на указанной базе: pypdf>=5,<7, pypdfium2>=4,<6, Pillow>=10,<13, reportlab>=4,<5 (dev). Это объявленные диапазоны, не установленные версии или lock. TXT-пилот не требует сторонних пакетов; 48/48 unit/HTTP Linux, Windows и реальный браузер не подтверждены. Не считаем установку на ПК пользователя доказанной. 
[Машиночитаемый реестр 18 записей](LIBRARY_REGISTER.csv). На текущем шаге ничего не устанавливаем. Источники записей — ссылки на документацию, не доказательство квалификации. Перепроверены документация pypdf (Extract Text from a PDF, scan/memory notes) и Tesseract (Data Files, rus/eng); документация остальных кандидатов — ссылки для последующего обзора; версии/лицензии/CVE требуют проверки перед допуском.

## 2. Очередность
| Gate | Что реализуем | Зависимости | Приёмка |
|---|---|---|---|
| G1a live | TXT на Windows, браузер, 48 regression | Python 3.11+ | текст/локаторы/receipt, отсутствие ложных READY |
| G1b-0 | Инвентаризация ПК; реестр возможностей, бюджет и тестовый корпус | Python, PowerShell | версионный manifest без приватных путей/данных |
| G1b-1 | DR-19 поток TXT: incremental decoder, ограниченные блоки, независимый streaming hash; DR-21 бюджет диска/памяти/времени | codecs/io/hashlib/os; psutil только при доказанной необходимости | тест больше старого лимита; пик RSS измерен, отказ при квоте; старый пилот сохранён |
| G1b-2 | DR-20 durable queue; DR-22 checkpoint/recovery | sqlite3, файлы и транзакционные receipts | kill/restart → восстановление, lease/attempt, idempotency, invalid resume denied |
| G1b-3 | DR-23 объединение manifests; DR-24 пакет библиотеки | sqlite3, pathlib, hashlib | нет пропущенных/повторных блоков; per-file status; не публиковать частичные данные |
| G2 | PDF digital, scan и mixed | pypdf, pypdfium2, Pillow; reportlab dev; Windows OCR vs Tesseract | golden pages, RU/EN CER/WER, ресурсные негативные тесты, 0 ложных READY |
| G3 | DOCX и сложная структура | python-docx; Docling только challenger | покрытие частей/таблиц, order/locator и стоимость |
| G4 | Согласованный P0 + held-out + POLYGON | закреплённые версии только выбранных библиотек | независимый Q/S/E review; квалификация отдельно |
| G5/G6 | XLSX/PPTX/EPUB/FB2, перевод/vision, web/media | по реестру, после отдельного исследования | свои golden fixtures, политика доступа и ресурсные пределы |

DR-19–24 здесь новые кандидаты требований, а не утверждённые паспорта или выполненный код. Перед G1b согласовать дельту BA/SA/ARCH/RTM, state machine, контракт checkpoint и тесты. Исторический 50 МиБ/5 млн символов остаётся до реализации новой безопасной ветки; нельзя просто поднять константы.

## 3. Как читать большие документы
Поток original bytes → immutable spool с digest → ordered bounded units → устойчивый checkpoint → manifests → gate полноты и digest → paginated preview/export. Не хранить весь текст/JSON в RAM. Resume допускается только при совпадении source digest, policy, reader version, encoding, plan/version; декодер переносит границу многобайтного символа и CRLF, checkpoint на восстановимой безопасной границе. Нельзя выдавать READY до сверки всех ожидаемых range/unit IDs. Лимиты на unit, попытку, файл/квоту диска, общее время, размер очереди, декомпрессию и пиксели сохраняются; большой файл допускается только при наличии ресурсов. При исчерпании ресурсов BLOCKED/PAUSED с причиной и проверенным checkpoint, не обещаем безграничный размер.

### Дельта блоков (требуется формальный паспорт)
| ID | Вход → выход | Оракул |
|---|---|---|
| DR-19 | стабильный spool, codec/plan → ordered byte/line blocks | точный roundtrip >50 МиБ на синтетике при согласованной квоте; memory bounded |
| DR-20 | job spec/manifest → persistent job/lease/attempt | два worker не завершают один lease; expired lease возвращается в очередь |
| DR-21 | policy, quotas, telemetry → admission, pause/deny | диск заполнен/лимит исчерпан — никакого ложного READY; hard OS controls отдельно от telemetry |
| DR-22 | committed block + source/version → checkpoint/receipt | kill mid-write → только подтверждённые части; изменённый источник/codec/policy deny resume |
| DR-23 | ordered verified manifest → representation receipt | пропущенный/дублированный/переставленный диапазон — не READY |
| DR-24 | разрешённый каталог/manifest → per-file results | ограниченный read-only scope; quarantine исключён; 0 потерь исходников; противоречивый scope deny |

## 4. Правило допуска библиотек FATHER
До установки: точная версия, официальный источник, код/модельные артефакты и лицензии отдельно, dependency tree (SBOM), SHA-256, проверка advisories, compatibility Windows/Python 3.11+/локальный режим, альтернативы. После установки только в отдельную venv: baseline vs candidate на одних синтетических документах. Фиксировать версию, git SHA, config, dataset split/digest, CER/WER, покрытие, p50/p95, RSS, CPU/GPU, disk, ошибки. Никакого скачивания весов в рабочем runtime; предварительно подготовленный локальный набор с manifest. Не считать psutil ограничителем ресурсов (телеметрия ≠ enforcement). PDF page может потребовать много RAM даже при небольшом файле — лимиты worker и decompression обязательны. Tesseract binary и rus/eng traineddata версионируются отдельно. 
Лицензии и безопасность конкретных версий не проверены в этом коммите. Не расширяем requirements до измерения. 0 ₽ новых закупок, труд/энергия не измерены.

## 5. Библиотека знаний — отдельная сущность
F:\FATHER_KNOWLEDGE — пользовательский корпус, не программные зависимости. Не копируем оригиналы, не запускаем recursive ingest до согласования разрешённого подкаталога и policy. Сначала метаданные/форматы/размеры/хеши на локальном диске, дедупликация по scope, синтетические эталоны; потом добровольный пилот разрешённых данных и только после gate чтения — BP-01.07. 
Следующее действие: read-only проверка установленных программ на Windows, затем G1b-1. Независимая квалификация NOT_PERFORMED.

## 6. Инвентаризация Windows — 26.12.2026
[DEV-LIB-001 Windows evidence](WINDOWS_INVENTORY_20261226.md): Python 3.12.10, pypdf 7.1.0 вне объявленного диапазона; Pillow 12.3.0 в диапазоне; psutil 7.2.2 обнаружен; три пакета не найдены в данном Python; Tesseract/FFmpeg не обнаружены Get-Command. Реестр сохраняет статусы допуска. G1a/G1b — без новых обязательных пакетов; Windows smoke ещё NOT_RUN.

## DR-07 — узкий допуск для испытаний 27.12.2026
pypdf 6.21.4 закреплён в отдельном requirements/reader-pdf.txt по реально испытанному Linux окружению, не в глобальном Python. Pillow/reportlab остаются QA генератором, не OCR. Пилотная версия не квалифицирована по CVE/лицензиям; G1b и G2 полного scope открыты. [Паспорт](IMPLEMENTATION_PDF_TEXT_V01.md) и [отчёт](../../../../evals/reader/evidence/linux-pdf-20261227/REPORT.json).

DR-08: выбран stdlib ZIP/XML для ограниченного DOCX, python-docx остаётся кандидатом для сравнения расширенной структуры, no new dependencies. [ADR и паспорт](IMPLEMENTATION_DOCX_V01.md). Реальный корпус, сложная структура, OS sandbox и независимая квалификация открыты.

DR-09: Pillow 13.0.0, pypdfium2 5.13.0, pypdf 6.21.4 закреплены для узкого OCR-пилота. Native Tesseract 5.5.0 реально испытан на eng; обязательный rus+eng отсутствует в Linux. Windows setup — через https://tesseract-ocr.github.io/tessdoc/Installation, выбрать rus/eng. Хеши бинаря/языковых файлов, CVE и лицензии конкретных поставок требуют проверки перед квалификацией. [паспорт DR-09](IMPLEMENTATION_OCR_V01.md).

## DR-ENV-01 — инвентаризация при старте
[Паспорт DR-ENV-01](DR_ENV_01_RUNTIME_PREFLIGHT.md); машинный реестр requirements/reader-runtime.json (14 компонентов). Состояние Windows не предполагается из прежних прогонов. Фактический результат сохраняется в data/reader-preflight/LATEST.json и в QA bundle. Docker/Ollama/FFmpeg — presence only, не зависимости текущего Reader. Не ставим новые пакеты автоматически. [Linux evidence](../../../../evals/reader/evidence/linux-preflight-20261228/REPORT.json).

DR-ENV-02: владелец подтверждает Tesseract 5.4.0, rus/eng; версии Python библиотек не совпадают в выбранном окружении. Для устранения дрейфа reader-qa.txt (ReportLab 4.4.10, Playwright 1.62.0, pypdf 6.21.4, Pillow 13.0.0, pypdfium2 5.13.0) и отдельная .venv-alina-reader. [Паспорт DR-ENV-02](DR_ENV_02_SETUP.md). Установка исключительно явно; обычный запуск проверяет, не устанавливает. Windows setup не испытан.

DR-09.02: Tesseract BEST rus+eng (tessdata_best 4.1.0) добавлен как необязательный экспериментальный компонент, presence-only при preflight; модель/TSV SHA фиксируется в отчёте. Источник https://tesseract-ocr.github.io/tessdoc/Data-Files.html. Установка только явным SETUP_OCR_BEST.ps1, FAST без изменений. [Паспорт DR-09.02](DR_09_02_OCR_MODEL_EXPERIMENT.md).
