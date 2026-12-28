# DR-ENV-02 — воспроизводимая установка изолированного Reader QA
28.12.2026 · BOUNDED / NOT_QUALIFIED
## Наблюдение Windows (владелец стенда)
Источник: предоставленный владельцем терминальный вывод; не независимая проверка и не полный QA bundle. Git 77b22269247c9edc02d4a0b0b2ef4c76717d2727.
- Tesseract установлен через WinGet, хеш установщика проверен WinGet. Версия v5.4.0.20240606; eng, osd, rus видны в локальном tessdata. Хеши моделей показаны, но пути обрезаны; не связываем конкретные значения с языками без именованного манифеста.
- Python 3.12.10 и Git 2.56.1.windows.2 доступны.
- pypdf 7.1.0, Pillow 12.3.0 не совпадают с закрепленными версиями пилота; pypdfium2, ReportLab, Playwright не обнаружены в выбранном интерпретаторе. Browser probe MISSING; наличие Edge вне данной пробы не опровергнуто.
- Docker CLI и Ollama CLI присутствуют, FFmpeg не найден в PATH; это не блокирует Reader.
- TXT/DOCX AVAILABLE, PDF/OCR/QA_FULL BLOCKED. OCR-механизм и языки доступны; распознавание ещё не испытано на Windows.
## Решение по ролям
[BA/OWNER] Одной явной командой развернуть зависимости, сохранить основной Python и существующие окружения.
[SA/ARCH] DR-ADR-ENV-02: выделенная .venv-alina-reader, только Python 3.12, requirements/reader-qa.txt включает reader-ocr.txt и reader-pdf.txt. Закрепить ReportLab 4.4.10 и Playwright 1.62.0 по реально испытанному Linux. Это выбор воспроизводимого пилота, не утверждение о новизне или безопасности версий. Альтернативы: изменение глобального Python (риск других проектов), ручная установка (дрейф). Транзитивные пакеты пока не закреплены по SHA.
[DEV] SETUP_READER_ENV.ps1 создаёт окружение, проверяет его изоляцию и версию, ставит зависимости с явного согласия оператора, pip check, затем preflight. По -Test запускает полный QA только при доступности prerequisite. -InstallBrowser разрешает дополнительную загрузку Chromium; без него применяется ранее установленный Edge/Chromium. Повторный запуск переиспользует окружение, не удаляет файлы. Обычный RUN_DOCUMENT_READER.ps1 предпочитает выделенное окружение, явный -PythonPath имеет приоритет; установка при обычном старте запрещена.
[SEC] Нет изменения глобального Python, PATH Windows, удаления существующих каталогов, скачивания сторонних моделей в setup. pip использует настроенный оператором индекс, версии верхнего уровня закреплены; полной цепочки поставки, CVE и независимой квалификации нет. [ECON] 0 ₽ новых закупок; не загружаем Chromium без явной опции.
[QA] Контрактный тест проверяет совпадение всех версий пакетов в требованиях и реестре. Windows setup не исполнялся в Linux; результат Tesseract приведён из терминала владельца, не квалификация качества OCR.
## Команды владельца
```powershell
Set-Location "F:\ALINA-DOC-READER"
git pull --ff-only origin feature/document-reader-txt-v0.1
powershell -NoProfile -ExecutionPolicy Bypass -File .\SETUP_READER_ENV.ps1 -Test
```
Если после setup только browser MISSING, повторить с -InstallBrowser -Test (явное разрешение загрузки). При успехе QA открывает папку, передать один REPORT_BUNDLE.zip. При остановке preflight открыть data/reader-preflight/LATEST.json. Далее обычный запуск не ставит пакеты, использует выделенную venv.

## Windows setup подтверждён
По [Windows evidence](../../../../evals/reader/evidence/windows-ocr-20261228/REPORT.json): 11 обязательных компонентов доступны, pip check PASS (консоль владельца); 104+41+20+6 PASS, 6/12 formats, FAIL/1 по OCR-факту. Установщик и preflight работают, требуется исправление качества OCR, не переустановка. [Паспорт DR-09.01](DR_09_01_OCR_SYMBOL_EXPERIMENT.md).
