# DR-09.09 — Linux targeted evidence

Base 4a57dbe765fab2b4ff008e6a28c0f9278be103c1.

OWNER_REPORTED 29.12.2026: ollama list содержит ministral-3:8b ID 1922accd5827 6.0 GB и qwen3-vl:8b-instruct-q4_K_M ID 0533d74300e4 6.1 GB. ollama show ministral-3:8b: mistral3, 8.9B, Q4_K_M, vision/completion/tools. Vision capability Qwen3-VL, фактическое локальное выполнение, полный digest, runtime GPU и доступная память пока не подтверждены. Последний GOLD D JPEG: строка 6 «Формула: $ = 12 *4 = 48.» вместо «Формула: S = 12 * 4 = 48.»; подтверждённая замена S на $ и пропуск пробела только для этой строки.

- 29/29 reporting subset PASS (13 new), 86/86 PDF reader subset PASS.
- CLI help PASS. Five synthetic raster inputs generated; blocked simulation 15/15 (mock unavailable Ollama and absent rus language); no actual model inference, no measured bilingual metrics.
- Tests cover pinned identity, cloud marker, busy model, local endpoint/redirect, GPU gate and resident VRAM, fixed prompt/image, unfinished output, exact metrics and candidate rules, no inference when unavailable.
- Windows new revision, actual API/version/model/GPU verification, live OCR, memory peak and full regression NOT_RUN. Qualification NOT_PERFORMED, KB BLOCKED.
