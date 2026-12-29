# DR-09.08 — Windows, owner-reported

Windows OWNER_REPORTED, SHA 0fdb26815b72f356720dda90ef734900d5adf740, clean true, Python 3.12.10, Tesseract 5.4.0.20240606. DR-09.08: 52/52 measured FAIL, candidates [], exit 1. A/B/C/D: каждый 0/13 exact, 0/5 GOLD, 0/8 contrast; macro CER 0.03531425928979771 и macro WER 0.154709100239286 одинаковы. Все 13 пар сравнения имеют одинаковые опубликованные CER/WER и статус во всех вариантах. Суммарное время вызовов OCR A 4.343598 с, B 4.442516 с, C 4.320279 с, D 4.490318 с. Источник — переданный текстовый Markdown-отчёт; сырые результаты, SHA моделей/растра и фактические строки не предоставлялись. Равенство метрик не доказывает тождество строк и не доказывает первопричину. На данном корпусе отключение словарных механизмов не улучшило измеренные показатели.

| Variant | Exact | Macro CER | Macro WER | OCR time sum (s) |
|---|---:|---:|---:|---:|
| A | 0/13 | 0.0353142593 | 0.1547091002 | 4.343598 |
| B | 0/13 | 0.0353142593 | 0.1547091002 | 4.442516 |
| C | 0/13 | 0.0353142593 | 0.1547091002 | 4.320279 |
| D | 0/13 | 0.0353142593 | 0.1547091002 | 4.490318 |

Macro metrics and sums calculated from supplied Markdown table (13 cases per variant); raw outputs not available. No candidate, no production promotion.
