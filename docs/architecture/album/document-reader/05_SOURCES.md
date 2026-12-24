# Реестр источников — ALN-UR-DOC-001

24.12.2026. Каждый источник связывается с конкретными паспортами и ADR. WEB_READ — проверено содержание официальной документации, а не установленный пакет; REPO_READ — прочитан прежний артефакт ALINA, его внешние ссылки не обязательно перепроверены. Формулы и пороги проекта отдельно от фактов источника.

## S01
[OWASP File Upload Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html) · WEB_READ

**Локатор:** File Signature Validation; Filename Safety; Upload and Download Limits; User Permissions. **Применимость и ограничение:** Проверки в глубину, ограничения, авторизация. Не доказательство безопасности реализации.

## S02
[NIST FIPS 180-4, SHA-256 (исторический алгоритмический источник)](https://csrc.nist.gov/pubs/fips/180-4/final) · WEB_READ

**Локатор:** Abstract; переход к редакции 2015 по ссылке Superseded by. **Применимость и ограничение:** Digest идентифицирует байты, не подлинность/актуальность. Найденная страница относится к отозванной редакции 2012; действующая нормативная применимость не утверждается.

## S03
[ALINA: исходные требования и ИБ (снимок c33f8c20)](../SA-01_SRS.md) · REPO_READ

**Локатор:** SYS-G01–06, G17, G21–22; SA-05 SS-01–10; BDR_REGISTER. **Применимость и ограничение:** Сохранение исходных требований и gates; конкретные лимиты — проектные предположения.

## S04
[Docling: Supported formats](https://docling-project.github.io/docling/usage/supported_formats/) · WEB_READ

**Локатор:** Supported input formats; BOM handling. **Применимость и ограничение:** Разные форматы и unified representation; кандидат, не подтверждение качества и не принятие всех форматов.

## S05
[W3C PROV-DM, Recommendation 30.04.2013](https://www.w3.org/TR/prov-dm/#term-Derivation) · WEB_READ

**Локатор:** §5.2.1 Derivation; Entity, Activity, Agent. **Применимость и ограничение:** Связывание оригинала, производного и деятельности; схема ALINA — адаптация.

## S06
[pypdf — Extract Text from a PDF](https://pypdf.readthedocs.io/en/latest/user/extract-text.html) · WEB_READ

**Локатор:** Extract Text; memory note; scanned page note. **Применимость и ограничение:** Ограничения PDF извлечения и необходимость OCR; текущая веб-версия документации отличается от закрепляемой версии адаптера.

## S07
[Docling FAQ](https://docling-project.github.io/docling/faq/) · WEB_READ

**Локатор:** How do I run completely offline?; Which model weights are needed?. **Применимость и ограничение:** Локальный challenger требует заранее доступных артефактов. Лицензии/версии/ресурсы квалифицируются до установки.

## S08
[Python 3.11 codecs](https://docs.python.org/3.11/library/codecs.html) · WEB_READ

**Локатор:** Standard Encodings; encodings and Unicode; strict error behavior. **Применимость и ограничение:** BOM и строгие декодеры; неизвестную кодировку нельзя достоверно угадывать всегда.

## S09
[python-docx Document Objects](https://python-docx.readthedocs.io/en/latest/api/document.html) · WEB_READ

**Локатор:** iter_inner_content; limitations of paragraphs/tables with revisions/nested elements. **Применимость и ограничение:** Порядок абзацев и таблиц, явный контроль исключений. Версию закрепить пилотом.

## S10
[Tesseract tessdoc](https://github.com/tesseract-ocr/tessdoc/blob/main/Data-Files.md) · WEB_READ

**Локатор:** Traineddata Files for Version 4.00+; language data. **Применимость и ограничение:** Локальные языковые пакеты и варианты скорости/качества; русский набор не установлен и не проверен здесь.

## S11
[BP-01.05 — источники перевода ITS 2.0, MQM, Freitag et al.](../BP-01.05.md) · REPO_READ

**Локатор:** ALG-TR-01, BDR-503/504, метрики; внешние материалы указаны в паспорте. **Применимость и ограничение:** Используем существующее проектное основание, внешние первоисточники в этом изменении повторно не проверялись.

## S12
[BP-01.06 — W3C WAI Complex Images, MathML, PROV](../BP-01.06.md) · REPO_READ

**Локатор:** Источники; операции и критерии visual evidence. **Применимость и ограничение:** Разделение наблюдений и кандидатов; новая проверка внешних источников ещё предстоит.

## S13
[OWASP SSRF Prevention Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html) · WEB_READ

**Локатор:** Context; application and network layer controls. **Применимость и ограничение:** Обособление сетевого получения от локальной обработки; не является реализацией egress контроля.
 
Методика проекта: [ALB-02 BA-S01–05](../ALB-02_BUSINESS_ARCHITECTURE.md), [BDR](../BDR_REGISTER.md), [SA-08](../SA-08_ARCHITECT_HANDOFF.md). Сохраняем их проверенные библиографические записи с изданиями и страницами; не утверждаем соответствие ГОСТ или актуальность НПА без предметной проверки. Локальные книги не копируются.
