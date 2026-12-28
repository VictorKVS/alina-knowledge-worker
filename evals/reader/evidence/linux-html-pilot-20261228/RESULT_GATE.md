# DR-15.01 — follow-up: усиление проверки отчёта
28.12.2026 · Linux Python 3.12.16 · временное дерево, независимая квалификация NOT_PERFORMED.
Базовый опубликованный адаптер c3f8dfd91b4ad1f053dbe9decf8e4f5361c51c8f. HTML PASS требует exact_text и html_unit_gate; негативный тест изменяет каждое поле отдельно, classifier должен выдавать ERROR.
- python -m unittest discover -s tests/reporting -p test_format_probe.py -q: Ran 10 tests in 5.121s, OK.
- python -m unittest discover -s tests/reader -p test_html.py -q: Ran 14 tests in 2.020s, OK.
SHA-256 четырёх изменённых программных/тестовых файлов:
```
a62b48cbb651fa2fda742a7b6c84a06b2dbd149aa2e592bfd1163729ef01cb34  evals/reader/format_probe.py
17e0aa53f395622e5c12c9e30202055af30073475e9bd0a446ca9abb02c5d69e  evals/reader/run_report.py
a1c9e1f847cb497582863009ebacd035b5a4384e9888fdf0a6982114836a85f2  evals/reader/TEST_MANIFEST.json
e44bc502131b4abde28208c681a938534941728dbb6f68c81f5afe3240d70627  tests/reporting/test_format_probe.py
```
Остальные регрессии не перезапускались после follow-up. Windows NOT_RUN. Новых закупок 0 ₽.
