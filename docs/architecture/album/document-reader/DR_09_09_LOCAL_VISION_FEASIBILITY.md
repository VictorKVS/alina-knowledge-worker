# DR-09.09 — оценка применимости локальной vision-модели

Статус PROPOSED, исходные ресурсы NOT_VERIFIED. DR-FR-09, ADR-DR-09, DR-DEF-009-01.

## Решение

Windows OWNER_REPORTED, SHA 0fdb26815b72f356720dda90ef734900d5adf740, clean true, Python 3.12.10, Tesseract 5.4.0.20240606. DR-09.08: 52/52 measured FAIL, candidates [], exit 1. A/B/C/D: каждый 0/13 exact, 0/5 GOLD, 0/8 contrast; macro CER 0.03531425928979771 и macro WER 0.154709100239286 одинаковы. Все 13 пар сравнения имеют одинаковые опубликованные CER/WER и статус во всех вариантах. Суммарное время вызовов OCR A 4.343598 с, B 4.442516 с, C 4.320279 с, D 4.490318 с. Источник — переданный текстовый Markdown-отчёт; сырые результаты, SHA моделей/растра и фактические строки не предоставлялись. Равенство метрик не доказывает тождество строк и не доказывает первопричину. На данном корпусе отключение словарных механизмов не улучшило измеренные показатели.

После DR-09.01–08 очередное изменение настроек того же OCR без новой гипотезы экономически не обосновано. Предлагается проверка уже установленных моделей другого класса; это не выбор поставщика, не перенос данных и не обещание улучшения. Альтернатива: существующая ручная сверка PDF, без автоматического выпуска. При отсутствии локальной vision-модели — остановка эксперимента без скачивания/закупок. При наличии — отдельный план и измерения перед любыми изменениями кода Reader.

## Входной gate

1. В Windows `ollama list` (инвентаризация); `ollama show <точный установленный тег>` только для имеющейся модели. Фиксировать версию/идентификатор, доступность vision по фактическому выводу. Не делать `pull`, не вызывать cloud, не отправлять документы.
2. Перед inference отдельно проверить локальность модели и локальный endpoint, доступные RAM/VRAM, запрет внешнего обмена, ограничения ресурсов. Наличие модели не доказывает отсутствие внешнего выполнения. Любой blocker — остановка.
3. Если gate пройден: синтетические страницы с буквами/цифрами/формулами, фиксированный prompt буквального чтения без домысливания и с явным отказом, один и тот же растровый input для baseline и challenger. Отдельная независимая контрастная выборка. Проверка exact, CER/WER, чисел/формул, ложных уверенных результатов/абстенций, времени и памяти. Запрет автоматического исправления/публикации. Критерий дальнейшей проверки задаётся до теста.

## ИБ и экономика

Без пользовательских документов, скачивания или покупки. Не использовать внешние API. Полученное распознавание — неподтверждённый кандидат, не знание. Ручная сверка остаётся отдельной процедурой; текущий KB gate BLOCKED. Новых программных изменений нет.

## DR-09.09 — реализация ограниченного vision-эксперимента
OWNER_REPORTED 29.12.2026: ollama list содержит ministral-3:8b ID 1922accd5827 6.0 GB и qwen3-vl:8b-instruct-q4_K_M ID 0533d74300e4 6.1 GB. ollama show ministral-3:8b: mistral3, 8.9B, Q4_K_M, vision/completion/tools. Vision capability Qwen3-VL, фактическое локальное выполнение, полный digest, runtime GPU и доступная память пока не подтверждены. Последний GOLD D JPEG: строка 6 «Формула: $ = 12 *4 = 48.» вместо «Формула: S = 12 * 4 = 48.»; подтверждённая замена S на $ и пропуск пробела только для этой строки.

DR-09.09: ограниченный pilot A Tesseract rus+eng PSM6, B Ministral, C Qwen3-VL; три GOLD raster routes PDF_SCAN/PDF_REGION/PNG + две свежие смешанные контрастные PNG с S/5/$ = 5 входов, 15 измерений (до 10 vision). Одинаковый PNG/pixel SHA, digital prefix отдельно. Fixed literal-transcription prompt без эталона и инструментов, options temp0/seed42/num_ctx8192/num_predict512; timeout 150 s per vision call; остановка варианта при blocker. Установленные точные теги и prefix digest владельца, проверка полного SHA до/после, размер 1–8 GB, gguf, vision, no remote markers, loopback-only allowlist, без proxy/redirect/pull. Idle gate, nvidia-smi total≥10240/free≥8192 MiB перед моделью; после промежуточного вызова проверка resident_vram_bytes>0 (не пик). keep_alive 2m, последняя просьба 0, без принудительной остановки чужих моделей. Гарантия отсутствия egress процесса Ollama требует отдельного сетевого контроля; только synthetic inputs, предпочтительно offline. Exact с эквивалентностью одного завершающего LF и CRLF, raw_exact отдельно, CER/WER, fixed/regressed; кандидат только complete 5/5 exact, improvement/no regressions, baseline model hashes; не выпуск. Linux 29/29 reporting subset (16 прежних +13 новых), 86/86 PDF reader subset, CLI help PASS, mock loopback unavailable: 15/15 BLOCKED, пять растровых входов сгенерированы; inference NOT_RUN. Windows actual new SHA, full regression, qualification NOT_RUN. DR-DEF-009-01 OPEN. План: 290 reader +127 reporting +20 browser +6 load +19 formats = 462.

Источники API: https://docs.ollama.com/capabilities/vision ; https://docs.ollama.com/api/chat ; https://docs.ollama.com/api/tags ; https://docs.ollama.com/api-reference/show-model-details ; https://docs.ollama.com/api/ps .
