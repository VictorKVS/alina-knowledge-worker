# DR-QA-LOAD-001 — первый объёмный baseline читателя TXT

27.12.2026 · SYNTHETIC_SEQUENTIAL_SERVICE / NOT_QUALIFIED
[O/PM] После GOLD-001 требуется измерить реальные объёмы. [SA/ARCH] Сначала baseline существующего ограниченного reader, до изменения DR-19/21, чтобы сравнить будущую потоковую реализацию тем же набором. Не повышаем лимиты.
[DEV] `RUN_DOCUMENT_READER.ps1 -Load` (или -Test -Load) запускает unit/reporting/browser и шесть последовательных load cases в отдельных процессах с временным хранилищем. Только синтетика, stdlib, без LLM, Docker и сетевых вызовов. Каждый допустимый текст имеет заданное число Unicode символов, детерминированную строку, уникальные START/MID/END маркеры. SHA-256 исходника/текста, точное совпадение, coverage, chars, roundtrip. Для отказов: LIMIT_EXCEEDED, нет original/receipt/export/staging. 50 MiB+1 — проверка объявленного размера, тело не выделяется; не имитация реальной передачи 50 MiB.
 
## Состав и результат
| ID | Символов | Вход байт | read s | verified s | Результат |
|---|---:|---:|---:|---:|---|
| GOLD-002 | 10000 | 14790 | 0.175049 | 0.175414 | PASS |
| GOLD-003 | 100000 | 148173 | 0.148635 | 0.152275 | PASS |
| GOLD-004 | 1000000 | 1481896 | 0.610293 | 0.675975 | PASS |
| GOLD-005 | 5000000 | 7409618 | 1.079288 | 1.185613 | PASS |
| GOLD-006-CHAR | 5000001 | 7409619 | 0.414803 | 0.415325 | PASS expected denial |
| GOLD-006-BYTE | n/a | body 0 / declared 52428801 | 0.000716 | 0.000977 | PASS expected denial |
 
[Машиночитаемые результаты](../../../../evals/reader/evidence/linux-load-20261227/REPORT.json). Linux Python 3.12.16; отдельный чистый временный git snapshot a2481d36d4bc3e2a1d124849390e7174de3fabb5 (не GitHub SHA). 59 reader + 22 reporting + 6 load PASS; browser BLOCKED chromium_not_installed. Gate REVIEW_REQUIRED/2. Для 5 млн символов probe peak RSS 68 583 424 bytes, max waited child peak RSS 60 215 296 bytes (не суммарный RSS и не пиковый RSS дерева), финальные файлы 15 262 431 bytes, export 7 850 028 bytes. Время read = service.read, verified = service.read + проверка экспортированного результата; генерация вне таймера. Retained store — сумма логических размеров финальных файлов перед удалением, не пик использования диска.
 
## Измерительный контракт
- Сценарий 1 repetition, не p95, не конкурентная нагрузка; cold/warm и повторные измерения позже. Нет SLA и доказательства линейности.
- Память: Linux/Darwin resource ru_maxrss (self + max child отдельно), Windows GetProcessMemoryInfo peak working set self, child null. Это телеметрия, не OS enforcement и не сравнимый напрямую общий peak across OS. CPU/GPU, пиковый диск, параллелизм, восстановление после crash и браузерный upload больших файлов не измерены.
- Timeout 340s case, 2100s suite, существующий worker 300 s; timeout не гарантирует завершение всего дерева процессов. При сбое диска артефакт может отсутствовать.
- QA manifest содержит 5 новых тестов генератора, границы, неполного отчёта, фильтрации, неверной метрики. Общий ZIP — прежний allowlist: метрики и закрытые поля; исходный текст не экспортируется. FAIL/REVIEW_REQUIRED сохраняются; -Test без -Load не прогоняет большие файлы.
- Источники: [GOLD protocol](GOLDEN_DOCUMENT_PROTOCOL.md), [DR-QA-001](QA_AUTOMATION.md), [load code](../../../../evals/reader/load_probe.py), [core](../../../../src/alina_reader/core.py), [service](../../../../src/alina_reader/service.py). Выбор стандартных средств вместо psutil / k6 / locust: ноль обязательных новых зависимостей, достаточный узкий sequential baseline, далее A/B на том же corpus. 
- Новые закупки 0 ₽. Windows -Load, реальные документы и независимая квалификация NOT_RUN. Не считать тест доказательством чтения произвольной библиотеки.
 
Следующее: владелец выполняет -Load на Windows, передаёт один ZIP; проектирование DR-19/21 по измеренным ограничениям, сравнение baseline и потокового challenger.

## Windows baseline — 27.12.2026
[Отчёт владельца](../../../../evals/reader/evidence/windows-load-20261227/REPORT.json), 98/98 PASS_SYNTHETIC/0, 6/6 нагрузка, SHA 2926a64. 5 млн символов 0.611216 s; пик рабочей памяти probe 74809344 bytes, child null. CRC/2 SHA и manifest/fixture сверены; не независимая квалификация, не p95.
