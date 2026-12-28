# DR-09.06 — контролируемое согласование языковых представлений Windows OCR
28.12.2026 | DR-FR-09 / DR-T09A / DR-T09B | DR-ADR-DEV-09F | DR-DEF-009-01 OPEN

## Причина
DR-09.05 Windows 24/24 измерены, независимые OCR движки 0/12 и 6/12 exact, 5/45 critical lines ошибочны у обоих. На mixed-language строках обнаружены межалфавитные замены. Новый опыт оценивает два коррелированных представления одного WinRT движка (НЕ независимые OCR), не объединяет текст по смыслу. Источник: Microsoft Learn OcrEngine https://learn.microsoft.com/en-us/uwp/api/windows.media.ocr.ocrengine и OcrWord.BoundingRect https://learn.microsoft.com/en-us/uwp/api/windows.media.ocr.ocrword (координаты при TextAngle=0). Альтернативы: новый внешний OCR/VLM, подстановка по словарю (риск изменения оригинала), ручная сверка. Выбран измерительный fail-closed эксперимент.

## Метод
4 новых смешанных synthetic full pages LANG-INVOICE/LOG/METER/NOTICE, 5 строк каждая, 3 профиля CLEAN/JPEG45/SMALL_BLUR, 12 PNG; 2 шрифта, размеры/хеши фиксированы как в DR-09.05. 24 языковых вызова на одинаковых байтах; оба ru-RU/en-US per page, actual primary language проверяется. Separate WinRT bridge, union word BoundingRect -> line box; отсутствие угла или abs(angle)>0.001 → BLOCKED; нет поворота/графической коррекции. Проверяются размеры, конечные координаты, max 200 lines/4000 text chars, timeout 25 s. Если counts/vertical order/non-overlap/unique ordinal IoU≥0.5 не соблюдаются, все строки страницы review. При совпадении геометрии, но разном точном тексте — review конкретной строки; при равенстве сохраняется оригинальная строка + оба boxes. Никаких подстановок, удаления пробелов, fuzzy text, словаря или oracle в reconcile. Equality не гарантирует истинность.

## Измерение
Reference-only evaluator после согласования: known rendered y slots; оба boxes должны относиться к одной строке; неверный текст, дубликат или unmatched accepted output → wrong_accept. 60 reference lines, correct_accept / 60 = coverage, correct_accept / accepted = precision; uncovered_reference = 60-correct_accept (в том числе ошибочно принятые или недоступные, не синоним успешно измеренного review). При недоступной странице coverage=null, не успех. Raw modes: CER/WER, exact pages, elapsed time includes PowerShell process. Candidate only complete, zero wrong_accept, coverage≥0.8 (фиксированная гипотеза до Windows, не production gate); даже candidate не независимая квалификация, не обещание zero errors вне выборки. Не подгонять по новому holdout. Ограничения: single-column, простые синтетические страницы, не проверены actual documents, rotation, tables, handwriting и многостраничные PDF/контейнеры. 0 ₽ новых закупок; не изменять рабочий OCR.

## Результаты
Linux: 15/15 новых контрактных тестов PASS (0.866 s); 12 страниц / 24 языковых вызова BLOCKED (WINDOWS_OCR_UNAVAILABLE), coverage/precision/CER/WER null, кандидата нет; WinRT bridge не исполнялся. Полная регрессия нового SHA и Windows NOT_RUN; qualification NOT_PERFORMED.
[Evidence](../../../../evals/reader/evidence/linux-ocr-lang-20261228/RESULT.json).
## Запуск Windows
```powershell
Set-Location "F:\ALINA-DOC-READER"
git pull --ff-only origin feature/document-reader-txt-v0.1
powershell -NoProfile -ExecutionPolicy Bypass -File .\RUN_DOCUMENT_READER.ps1 -OcrLang
```
Локальный REPORT.json: same input/pixel SHA, reference/font SHA, geometry and original synthetic text per view, scores, thresholds, agreement, Git/OS/versions, probe/bridge SHA. FAIL/ERROR exit 1; BLOCKED/CANDIDATE exit 2. Сводка в консоли. Без загрузки документов пользователя.
