# ALINA LAB-01 — Дневник разработчика и архитектора
## 01.01.2027 — L01-EXP-001 / PP-OCRv5 Cyrillic
**Статус: PREPARED / CONTRACT_TESTS_PASS / LIVE_INFERENCE_NOT_RUN.** Ветка feature/alina-lab-01-reader-classical.
### Задача и решение
Владелец: продолжить LAB-01 без универсальных LLM, инвентаризация, испытать PP-OCRv5 Cyrillic; во всех новых пояснениях, командах, файлах, отчётах и коммитах обозначать номер лаборатории. Не изменять другие ветки.
Прочитаны [ТЗ](LAB_01_TZ.md), [общий контракт](../album/document-reader/ALINA_LAB_SPLIT_001.md), [инвентаризация](LAB_01_INVENTORY_RESEARCH_v0.1.md). Исторические результаты и reuse/repair/reject перенесены в план; R01 остается PARTIAL, локальный preflight и исходный архив в текущем шаге не проверены. Найден последующий план изобретательских исследований (head 71ba29e90f7594c1fc3cefb6c1aff34211ca0585); новый пилот не меняет его.
L01-R03: официальный PaddlePaddle ONNX, не сторонний v6. Альтернатива PaddlePaddle runtime отклонена для первого пилота вследствие дополнительных зависимостей; полная установка не нужна. Источники:
- https://huggingface.co/PaddlePaddle/cyrillic_PP-OCRv5_mobile_rec_onnx/tree/main — 8.06 MB репозиторий, Apache-2.0 по карточке.
- https://huggingface.co/PaddlePaddle/cyrillic_PP-OCRv5_mobile_rec_onnx/blob/main/inference.onnx — опубликованный SHA256 5371ee1ddaa7983cc62d0818d99e982b6804638c85e4f960d59a574094e172e5.
- https://huggingface.co/PaddlePaddle/cyrillic_PP-OCRv5_mobile_rec_onnx/commit/2cef88145434beb8afa9dd82d77d799eb1ad7b29 — закрепленная полноценная revision.
- https://huggingface.co/PaddlePaddle/cyrillic_PP-OCRv5_mobile_rec_onnx/blob/main/inference.yml — CTC, словарь и вход 3×48×320.
- https://github.com/PaddlePaddle/PaddleOCR/blob/main/tools/infer/predict_rec.py — resize, BGR, нормализация. Пилотная реализация требует проверки соответствия preprocessing/decoder реальному артефакту.
### Контракт и RTM (проектный эксперимент, утвержденная RTM не изменена)
| Требование | Реализация, evidence |
|---|---|
| L01-R01 | Git branch, clean checkout, SHA, инвентаризация Python пакетов, model/config SHA, parent archive SHA |
| L01-R03 | 16 известных PNG DR-09.12C, hash каждого, тот же эталон, pinned ONNX CPU, CTC class count, raw exact, CER/WER, critical whole line exact, fixed/regressed vs historical Small |
| L01-R07 | Никакой коррекции; несовпадения REVIEW_REQUIRED, KB BLOCKED, никакого автопринятия |
| L01-R08 | JSON, CSV, MD, HTML, ZIP и SHA256SUMS, локальная проверка CRC и содержимого ZIP |
Вход: строго архив DR-09.12C SHA256 832baa52e7b2ab91dd4c251eebb0134daa8ed6b62fd3fee5baa4e3485d6820aa; модель и YAML на диске (загрузка только -Acquire, не больше 12 MB weights + 100 kB YAML). Выход: отчетные исходные строки, индексы CTC, Unicode diff, SHA PNG/тензоров, исторический Small, измерения wall/session load и inference, не end-to-end.
Модель проверяется по опубликованному SHA; YAML с pinned revision записывается и хешируется, независимый эталон SHA YAML не установлен. Конфигурация должна соответствовать имени и CTC, алфавиту и числу классов; любое расхождение блокирует опыт. Сравнение конфигураций на одинаковых растрах, а не чистая абляция модели (preprocessing v5 != v6). Не независимый holdout.
### Файлы, испытания, ограничения
- [RUN_LAB_01_PP_OCRV5.py](../../../RUN_LAB_01_PP_OCRV5.py) — a3d400d3ea40f8f6a7bed4f7d79659bc1eb08e22
- [TEST_LAB_01_PP_OCRV5.py](../../../TEST_LAB_01_PP_OCRV5.py) — 22caa352230fb73c4bbf3f3ac2259a7baf45c3d8
- [RUN_LAB_01_PP_OCRV5.ps1](../../../RUN_LAB_01_PP_OCRV5.ps1) — 50366c739e79c43115f7444fd0cefae8c5415605
Локальный Linux: compile PASS; 7/7 unittest PASS (CTC, cardinality, duplicate, Unicode, summary, synthetic/mock parent hash, ZIP/HTML). Не проверены реальные модель/архив, Windows PowerShell, CV2/ONNX inference (нет ONNX Runtime/cv2 в текущей среде), точность OCR NOT_RUN. Не считать 7/7 OCR accuracy. Модельный файл не скачивался. R01 partial, R03 prepared. 
### ИБ, экономика и долговременная изоляция
Отдельный исходный worktree LAB-01 и каталог F:\ALINA-LAB-01 для моделей/evidence. Для дешевого первого опыта по умолчанию read-only переиспользуется историческая изолированная venv F:\ALINA-OCR-LAB\.venv; это временное исключение от отдельной venv на лабораторию, пакетные изменения запрещены, отдельная LAB-01 venv/lock/SBOM и независимая security qualification — до расширения. Сетевые вызовы только при явном -Acquire (переиспользован bounded downloader); OS-level network containment, hard timeout native session, SBOM, RAM/VRAM peak и Wh не проверены. CPU 2 threads; 0 новых закупок, реальная стоимость не измерена. Документы — только прежние синтетические crops. 
### Следующее действие владельца
В отдельной чистой рабочей копии LAB-01 выполнить:
```powershell
# ALINA LAB-01 — 7 offline проверок
powershell -NoProfile -ExecutionPolicy Bypass -File .\RUN_LAB_01_PP_OCRV5.ps1 -Test
# ALINA LAB-01 — только при согласии на загрузку official pinned model/config
powershell -NoProfile -ExecutionPolicy Bypass -File .\RUN_LAB_01_PP_OCRV5.ps1 -Acquire
# ALINA LAB-01 — последующие испытания локальных артефактов без загрузки
powershell -NoProfile -ExecutionPolicy Bypass -File .\RUN_LAB_01_PP_OCRV5.ps1
```
По умолчанию используется старый parent F:\ALINA-OCR-LAB\evidence\20261230T132139Z-9c829435\REPORT_BUNDLE.zip; если отсутствует, задать -Parent с точным архивом. Папка открывается в Explorer, передать один REPORT_BUNDLE.zip (включает REPORT.json). Exit 0 = полный опыт, не PASS OCR. При неполном опыте status BLOCKED, exit 2. Не менять production, другие ветки, ТЗ, общий контракт. DR-DEF-009-01 OPEN, KB BLOCKED, qualification NOT_PERFORMED.
