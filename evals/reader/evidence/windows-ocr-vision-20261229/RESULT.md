# DR-09.09 — Windows owner-reported

Windows OWNER_REPORTED, SHA 749c60db79fee09820d74d287d44e19cd527161a, clean True, Python 3.12.10, Tesseract 5.4.0.20240606. DR-09.09: stage CANDIDATE 6/15, exit 2 REVIEW_REQUIRED, candidates ['C']. A 0/5 exact, macro CER 0.024744396348954405, WER 0.1128234989648033, sum 1.720139 s. B 1/5 exact, macro CER 0.03182785800586848, WER 0.03154761904761905, sum 59.612473 s. C Qwen3-VL 5/5 normalized exact, CER/WER 0 across PDF_SCAN/PDF_REGION/PNG and two contrast pages, sum 83.837094 s; first 68.084543 s, next 4 mean 3.93813775 s (not separated cold load). Raw exact, full model/raster SHA, raw result, resident VRAM and server egress evidence not provided; no independent qualification. Macro metrics and sums calculated from supplied table. Candidate for further validation only.

| Variant | Exact | Macro CER | Macro WER | Total seconds |
|---|---:|---:|---:|---:|
| A | 0/5 | 0.0247443963 | 0.1128234990 | 1.720139 |
| B | 1/5 | 0.0318278580 | 0.0315476190 | 59.612473 |
| C | 5/5 | 0 | 0 | 83.837094 |

Only synthetic inputs. C candidate, no production promotion, no knowledge handoff. No raw log verification.
