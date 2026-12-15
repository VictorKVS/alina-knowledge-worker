# ALINA · Руководство по запуску и демонстрации

**Дата:** 15.12.2026 · **Область:** функциональный M1 и расширенный локальный стенд · **Qualification:** NOT_PERFORMED.

[Главная](../README.md) · [Презентация](presentation/ALINA_M1_DEFENSE_RU.pdf) · [Паспорт защиты](research/ALINA_M1_DEFENSE_RU.md)

## 1. Выбор контура

| Контур | Окружение | Доступ |
|---|---|---|
| Публичная демонстрация | Браузер; локальные сервисы не запускаются | https://victorkvs.github.io/alina-knowledge-worker/ |
| Базовый обработчик документов | Windows, Git, Python 3.11+, зависимости requirements.txt | http://127.0.0.1:8768/ |
| Studio V10 | Существующий Windows-стенд ALINA_DEMO, точные версии Studio, архивы R3/R4; Ollama для анализа | http://127.0.0.1:18779/#codex-evidence |
| Auto Lab | Существующий FATHER_CODEX_MATH_MVP, закреплённые модули, учебный пакет, Docker и локальная Ollama | Локальные JSON/HTML-отчёты |

**Важно:** публичный репозиторий содержит базовый обработчик и документацию, но не полный подготовленный стенд V10 и Auto Lab. Раздел 2 предназначен для новой установки; разделы 3–4 — для уже развёрнутого демонстрационного стенда. Для чистого развёртывания расширенного M1 нужны отдельно передаваемые проверенные исходники, конфигурация, учебный пакет и отчёты; они не скачиваются автоматически из данного репозитория. Не подменяйте закреплённые данные произвольными файлами.

## 2. Запуск базового обработчика из репозитория

### 2.1. Установить

Windows PowerShell 5.1 или PowerShell 7. Предварительно установите Git и Python 3.11+; команды установки зависимостей потребуют доступ к реестру пакетов либо подготовленные локальные wheel-файлы.

```powershell
git --version
python --version

git clone https://github.com/VictorKVS/alina-knowledge-worker.git
Set-Location alina-knowledge-worker
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip check
if (-not (Test-Path .\config.json)) {
    Copy-Item .\config.example.json .\config.json
}
```

В `config.json` настройте список `roots` на разрешённый каталог документов. Пример конфигурации использует локальную папку `./sample-library/FATHER_GOLDEN_LIBRARY`. Если её нет, создайте отдельную учебную папку, укажите её относительный путь в `roots` и добавьте собственный небольшой TXT-файл. Не сканируйте весь системный диск и не загружайте чувствительные данные для демонстрации.

### 2.2. Запустить

```powershell
$env:NO_PROXY = "127.0.0.1,localhost,::1"
.\.venv\Scripts\python.exe alina.py --serve
```

Откройте http://127.0.0.1:8768/. Не закрывайте PowerShell, пока работает сервис.

В другом окне:

```powershell
Invoke-RestMethod http://127.0.0.1:8768/api/status
```

Проверьте отображение состояния обработки, источников и очереди. Базовый обработчик использует SQLite/FTS5 и не требует Docker или Ollama.

### 2.3. Проверить и остановить

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s . -p "test_*.py" -v
```

Остановите сервер клавишами Ctrl+C в том окне, где он запущен. Для фонового запуска существует `install.ps1`, который создаёт ярлыки рабочего стола и автозапуска Windows; для защиты это не требуется.

## 3. Запуск ALINA Knowledge Studio V10 на подготовленном стенде

### 3.1. Проверка готовности

Используется уже существующая папка `F:\ALINA_DEMO`, её Python 3.12 venv и закреплённый V04:

`F:\ALINA_DEMO\releases\ALINA_STUDIO_V04_20261213-214327-395211\ALINA_KNOWLEDGE_STUDIO_V04.py`

В Downloads либо в рабочем каталоге должны быть проверенные копии:

| Файл | SHA-256 |
|---|---|
| ALINA_KNOWLEDGE_STUDIO_V04.py (замороженный релиз) | `bea9f2becb102e4873d191ebdff35e7a9578abbe8d18a5841c7b0e31c5a49ec5` |
| ALINA_KNOWLEDGE_STUDIO_V08_EXPERIMENTS.py | `c90fb55fa7db8c4603276dec52ab4bd97460e47ff8c57c4106944cbb9354a823` |
| ALINA_MINI_AGENT_LAB.py | `bdc89d9541af584ceeb57a1618b661968e91becc1e62e13a727a3793f8f231d6` |
| ALINA_KNOWLEDGE_STUDIO_V09_FEEDBACK.py | `6c4c681cbe00b0dc4404fc83153d75ca9d92a2ac2297b58e0f9ffb14d58b488f` (исходная версия; допустима отдельно закреплённая R2) |
| ALINA_KNOWLEDGE_STUDIO_V10_CODEX.py | `22e11970fa8056189711c1041ffdcced0c93743aa25c413ca59b332622198db5` |

V10 находит прежние отчёты в `F:\FATHER_CODEX_MATH_MVP\experiments\python-search-m1\extended-r3` и `feedback-r4` (или в Downloads):

- `extended_r3_report.json` — SHA-256 `7c994c5402d7b990d978a95ac40a3b0145cc9328c8ff329a8d1dc6bb97cffa14`.
- `feedback_r4_report.json` — SHA-256 `3633e5219db922f699702ebbb313abdaa006e6d34fc70b2aaad02e83e6d6974b`.

```powershell
Set-Location F:\ALINA_DEMO
$py = "$PWD\.venv\Scripts\python.exe"
$env:NO_PROXY = "127.0.0.1,localhost,::1"

& $py --version
& $py -m pip check
ollama list
Test-NetConnection 127.0.0.1 -Port 11434
```

Для анализа должна быть доступна локальная генеративная модель, например `qwen3:8b`. Если уже установленная Ollama не работает, запустите её приложение или `ollama serve` в отдельном терминале. Не запускайте второй сервер, если первый уже отвечает. Для отображения закреплённых R3/R4 не требуется вызов LLM.

### 3.2. Запуск и браузерная приёмка

```powershell
$studio = "$env:USERPROFILE\Downloads\ALINA_KNOWLEDGE_STUDIO_V10_CODEX.py"
if (-not (Test-Path $studio)) {
    throw "Сначала поместите проверенный файл V10 в Downloads"
}
Get-FileHash $studio -Algorithm SHA256

& $py $studio --browser-test
```

Для `--browser-test` должны быть установлены Playwright в существующем venv и доступный поддерживаемый браузер. Не ослабляйте CSP и не заменяйте тесты фиктивными ответами. Если нужен только запуск сайта без браузерной приёмки, запустите `& $py $studio`; этот режим не подтверждает браузерные проверки.

Откройте http://127.0.0.1:18779/#codex-evidence.

Ожидаемый результат: отчёт `studio_v10_codex_report.json` в `F:\ALINA_DEMO\data\studio-v10-codex\<timestamp>\`, хэши снимков, строка REPORT и работающий локальный сервер. V10 читает неизменяемые отчёты R3/R4, не новый отчёт Auto Lab. На момент подготовки руководства реальная браузерная приёмка V10 ещё не подтверждена.

### 3.3. Показать комиссии

1. В «Модели» обновить список и выбрать локальную генеративную LLM.
2. В «Анализ текста» открыть учебный пример или вставить собственный синтетический текст:

```text
Алгоритм подготовки знания: 1. Прочитать документ.
2. Проверить источник. 3. Сохранить выдержку.
Если источник не подтверждён, передать выдержку
на экспертную проверку. Цель — прослеживаемость знания.
Документ содержит выдержку.
```

3. Запустить извлечение. Показать алгоритмы, смыслы, связи, точные цитаты, позиции в исходнике, хэш и граф связей. Отсутствие найденного элемента нельзя заменять выдуманным.
4. В «Создать агента» сформировать проект профиля: задача, знания, промпт, RAG, критерии проверки и границы полномочий.
5. В «Трассировка» открыть события; в «Лаборатория» и разделе ALINA × CODEX показать сравнение A/B/C и R4.
6. Объяснить, что кандидат знания и проект корректировки не утверждаются автоматически. Studio не развёртывает агента в продуктивной среде.

## 4. Реальные автоматические испытания ALINA × CODEX

### 4.1. Предварительные условия

Нужен подготовленный стенд `F:\FATHER_CODEX_MATH_MVP\experiments\python-search-m1`. В Downloads или каталоге зависимостей должны находиться исходники следующих точных ревизий: `ALINA_CODEX_PYTHON_SEARCH_M1.py`, `ALINA_CODEX_E2E_BRIDGE.py`, `ALINA_CODEX_AST_REPLAY_R2.py`, `ALINA_CODEX_EXTENDED_R3.py`, `ALINA_CODEX_FEEDBACK_R4.py`, `ALINA_CODEX_BENCHMARK_R2.py`. Автоматический сценарий сам сверяет SHA-256 всех шести модулей и отобранного учебного пакета (`manifest.json`). Не редактируйте хэши в скрипте для обхода проверок.

Закреплённый образ Python: `sha256:5e2bdb1b0d542d5039cffb8181c65930093949194a65c365dfb1b0fe13a4fa5b`. Используется существующий образ; произвольный свежий тег `python:3.12-slim` не гарантирует совпадение. Если образ отсутствует, остановитесь и восстановите проверенную копию из подготовленного стенда.

```powershell
docker version
docker info --format '{{.OSType}}'
docker image inspect sha256:5e2bdb1b0d542d5039cffb8181c65930093949194a65c365dfb1b0fe13a4fa5b --format '{{.Id}}'
ollama list
```

Docker Desktop должен работать в режиме Linux containers. Пять моделей, предусмотренных экспериментом:

- `qwen2.5-coder:1.5b`
- `qwen2.5-coder:7b-instruct-q4_K_M`
- `llama3.2:1b`
- `qwen2.5:3b`
- `qwen3:8b`

Модели исполняются последовательно. Сгенерированный кандидат Python проходит статический шлюз и испытания в ограниченном Docker-контейнере (сеть отключена, файловая система read-only, ограничены ресурсы); не запускайте его непосредственно на Windows.

### 4.2. Самопроверка и реальный эксперимент

Файл оркестратора `ALINA_CODEX_AUTO_LAB.py`: SHA-256 `5f5c8980f39df9f0a90845b1c445938277b005155c600dcee278fa2d76b4642b`.

```powershell
Set-Location F:\ALINA_DEMO
$py = "$PWD\.venv\Scripts\python.exe"
$lab = "$env:USERPROFILE\Downloads\ALINA_CODEX_AUTO_LAB.py"
$env:NO_PROXY = "127.0.0.1,localhost,::1"

if (-not (Test-Path $lab)) { throw "Нужен проверенный Auto Lab" }
Get-FileHash $lab -Algorithm SHA256
& $py $lab --self-test
if ($LASTEXITCODE -ne 0) { throw "Self-test failed" }

& $py $lab --run --record --open
```

Сначала `--self-test` выполняет контролируемую имитацию, не реальный модельный эксперимент. `--run` заново генерирует и проверяет решения для пяти моделей в режимах A/B/C; для проблемных кандидатов выполняет контрольный и диагностический повторы. Папка результата:

`F:\FATHER_CODEX_MATH_MVP\experiments\python-search-m1\auto-lab\<timestamp>\`

- `auto_lab_report.json` — результаты, область испытаний, причины отказов и статистика.
- `index.html` — дашборд нового прогона.
- `SHA256SUMS.json` — контрольные суммы.
- отдельные папки моделей, режима и решений.

`COMPLETE` означает завершение заданной процедуры, а не прохождение каждого теста. Проверяйте число успешных и отклонённых кандидатов, воспроизводимость хэшей, сопоставимость пар и область испытания. На дату руководства реальный новый прогон не предъявлен, поэтому не включён в таблицу успешно пройденных испытаний.

### 4.3. Проверить контрольные суммы отчёта

Подставьте фактическую папку, которую напечатал оркестратор:

```powershell
$root = Read-Host "Полный путь к папке auto-lab с отчётом"
$r = Get-Content (Join-Path $root "auto_lab_report.json") -Raw |
     ConvertFrom-Json
$r | Select-Object stage,status,scope,qualification,comparable_pairs
Get-FileHash (Join-Path $root "auto_lab_report.json") -Algorithm SHA256

$manifest = Get-Content (Join-Path $root "SHA256SUMS.json") -Raw |
            ConvertFrom-Json
foreach ($item in $manifest.PSObject.Properties) {
    $file = Join-Path $root $item.Name
    if (-not (Test-Path -LiteralPath $file -PathType Leaf)) {
        throw "Missing evidence: $($item.Name)"
    }
    $actual = (Get-FileHash -LiteralPath $file -Algorithm SHA256).Hash
    if ($actual -ne $item.Value) { throw "Hash mismatch: $($item.Name)" }
}
Write-Host "EVIDENCE SHA256: PASS"
```

Используйте только локальную папку, созданную собственным запуском, а не непроверенный чужой манифест.

## 5. Диагностика

| Проблема | Проверка и действие |
|---|---|
| ERR_CONNECTION_REFUSED | Окно запуска должно работать; проверьте правильный порт и ошибки в PowerShell. |
| Порт уже занят | `Get-NetTCPConnection -LocalPort 18779 -State Listen`; определите процесс, не завершайте чужие сервисы. |
| ModuleNotFoundError | Проверьте путь к существующему venv и `pip check`; восстановите его зависимости из проекта, не меняйте зафиксированный baseline без записи. |
| EXACT_FILE_NOT_FOUND / EXACT_DEPENDENCY_NOT_FOUND / EXACT_REVIEWED_PACK_NOT_FOUND | Восстановите точную ревизию файла/пакета; сверка хэшей — обязательный контроль. |
| EVIDENCE_HASH_MISMATCH / IMAGE_CHANGED | Не продолжайте испытание; восстановите проверенные данные или подготовьте новый явно версионированный эксперимент. |
| Ollama недоступна | Проверьте `ollama list` и порт 11434; установленные модели должны быть доступны. |
| Docker недоступен | Запустите Docker Desktop, дождитесь ответа `docker info`; не очищайте контейнеры, образы или volume без необходимости. |
| UI-тест не проходит | Сохраните отчёт и ошибку. Не отключайте CSP и не засчитывайте PASS по заголовку страницы. |

## 6. Перед защитой

- [ ] Проверить доступность публичного GitHub Pages и PDF-презентации.
- [ ] Подготовить локальный сайт, протестировать учебный пример.
- [ ] Провести новый Auto Lab и сверить артефакты.
- [ ] Провести V10 `--browser-test` и записать фактический результат.
- [ ] Сверить отчёт с презентацией; при необходимости выпустить новую редакцию, не переписывая R3/R4.
- [ ] Подготовить резервные скриншоты и [паспорт доклада](research/ALINA_M1_DEFENSE_RU.md).

Серверы демонстрации должны оставаться на loopback. Не публикуйте токены, пароли, закрытые документы или сырые локальные отчёты. Корреляция браузерного сценария с Grafana, промышленная безопасность и квалификация не доказаны. Отдельный полноценный контейнерный контур GraphRAG разворачивался на подготовленном инженерном стенде; его конфигурация не входит в эту чистую установку из GitHub.
