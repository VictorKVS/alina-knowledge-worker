# QA / E / S — протокол испытаний DR-EVAL-001

24.12.2026 · PRE-REGISTERED CANDIDATE · корпус и эталоны ещё не изготовлены, результаты NOT_RUN. Приёмка отдельна от unit. [TEST_REGISTER](TEST_REGISTER.csv), [RTM](RTM.csv). Целевой стенд пользователя Windows, локальный; параметры зафиксировать на фактическом запуске.

## Датасет и контроль
P0 предложено 80 синтетических документов: TXT 20 (RU/EN, BOM, CP1251 explicit, CRLF, длинные, пустые/ошибочные); PDF digital 20 (многостраничные, двухколоночные, шифрованные, layout); DOCX 20 (абзацы/таблицы/merged/embedded/revisions/ограничения); scanned/mixed PDF 20 (RU/EN, поворот, пустые, low contrast, смешанный). Минимум 5 негативных на группу, остальные — валидные заранее размеченные. Каждую группу разделить до подбора параметров: 10 DEV/5 VALIDATION/5 TEST (всего 40/20/20). Gold: bytes digest, unit inventory, exact expected outcome, исходные locators, транскрипция, reading order, cell values, protected numbers/negations; разметчик отдельно от оптимизатора. Синтетический корпус не репрезентативен всей библиотеке. Реальный документ пользователя только отдельная добровольная локальная демонстрация без публикации текста, не подмена тестового набора. TEST закрыт для оптимизации.

## Метрики и критерии (пилот)
| Метрика | Формула / правило | Кандидат |
|---|---|---|
| Принимаемость валидных | READY / валидные заранее заданные файлы (не отрицательные) | ≥95% overall; по каждому формату отдельно, ориентир 99% только при расширенной выборке |
| Учёт единиц | count(expected ∩ accounted)/count(expected) | =100% для READY; отсутствие инвентаря не даёт READY |
| Полнота обязательных | (EXTRACTED + BLANK_CONFIRMED среди required)/required | 100% на READY; N/A только необязательное |
| Текстовый CER | (substitution + deletion + insertion)/N reference characters, Levenshtein, согласованная нормализация | TXT CER=0, чистый synthetic digital текст CER=0; OCR clean CER≤0.03 на заранее объявленной выборке |
| WER | те же операции на словах/N reference words | измерять отдельно, порог по baseline |
| Порядок | доля correct ordered pairs among labelled comparable pairs | 100% простой DOCX; сложный layout отдельно |
| Таблицы | корректные значения в правильных координатах / эталонные ячейки; лишние ячейки отдельно | ≥95%, критические ячейки 100% для accepted |
| Provenance | валидные source_version + locator + method/version / блоки | 100%; отдельно проверяется правильность соответствия эталону |
| Critical defect | количество пропусков критических токенов, неверных чисел/единиц/отрицаний на принятых | 0 в тестовой выборке |
| False READY / security | число READY для заранее ожидаемых BLOCKED/REVIEW; число запрещённых выдач/сетевых вызовов/исполнений | 0 для каждого |
| Удобство и скорость | wall elapsed p50/p95, first preview, docs/min, pages/min; RAM peak, CPU/GPU, энергию если доступна | baseline, target после измерения |
| Стоимость принятого результата | суммарная стоимость всех попыток и reviewer / READY | измерять, см. PM |
 
Нулевой знаменатель N/A с причиной, не 100%. Указанные проценты — цели-кандидаты, **не результаты**; выбор порога должен быть утверждён владельцем до TEST. Малый TEST (20 файлов) не доказывает 99% надёжности; показать n, Wilson interval для бинарной доли, распределения ошибок по форматам/стратам. Не считать 0 critical defects статистической гарантией.

## Контролируемые сравнения
- DR-EXP-01: A текущий extract.py, B новый локальный reader на одних байтах; отдельно отметить изменившийся комплекс, не приписывать эффект одному фактору.
- DR-EXP-02: A существующий Windows OCR, B Tesseract; один движок меняется, одинаковый render, source, language, machine, timeout, warm/cold режим; допускается 3 повтора на документ в заранее заданном чередующемся порядке. Неподдержка языка — результат, не исключение задним числом.
- DR-EXP-03: A pypdf baseline, B layout-aware Docling, одинаковый input и функциональный scope; полный pipeline/weights сравнивается как пакет. Адаптеры не получают TEST до freeze.
- DR-EXP-04 P1: перевод A/B, один prompt/model/translator factor; MQM-подобная типология и независимый двуязычный reviewer; alignment и protected tokens.
- DR-EXP-05 P1: visual extraction A/B с ручным gold; F1 по объектам и отношениям, отсутствие галлюцинаций.
Для end-to-end POLYGON: тестовый получатель проверяет receipt и downstream eligibility, без передачи неподтверждённых знаний. Если неудача: классифицировать intake/format/OCR/layout/provenance/policy/storage/UX; менять виновный компонент, повтор DEV/VALIDATION и regression. Не трогать промпт/RAG для дефекта чтения; held-out после нового freeze, TEST не становится тренировочным.

## Evidence contract
На каждый run: git SHA, schema/adapter versions и digests, dependency lock/SBOM, OCR engine & languages/weights, config fingerprint, OS/CPU/RAM/GPU, policy version, dataset hash and split, seed (если применим), run_id, attempt, oracle, status, metric denominators, raw metrics без содержания, defects и logs, SHA256 фиксации. Все attempts и timeouts в отчёте. Синтетический golden можно хранить в repo, чувствительные локальные файлы и отчёты с текстом — нет. Unit tests детерминированных функций в tests/, эксперименты и quality evidence в evals/reader/. Независимый Q/S/E подписывает результат отдельным receipt, не разработчик сам.
