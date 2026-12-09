#!/usr/bin/env python3
"""Fail closed on missing sections in *detailed* FATHER architect decisions.
This is a documentation STRUCTURE gate, not a fact/reference/compliance audit.
Run from repository root: python tests/architecture/test_father_design_dossiers.py
"""
from pathlib import Path
import unittest
import re

ROOT=Path(__file__).resolve().parents[2]
BASE=ROOT/"docs/architecture"
FILES=[
 "FATHER_CMP02_IAM_POLICY_ARCHITECT_DECISION_v0.1.md",
 "FATHER_CMP14_KB_LIFECYCLE_ARCHITECT_DECISION_v0.1.md",
 "FATHER_CMP08_09_GRAPHRAG_ARCHITECT_DECISION_v0.1.md",
 "FATHER_CMP11_12_PROMPT_RAG_DESIGNER_ARCHITECT_DECISION_v0.1.md",
]
SECTIONS={
 "## 0. Паспорт и история разработки",
 "## 1. Постановка инженерной задачи",
 "## 2. Исследование существующих подходов и альтернатив",
 "## 3. Алгоритм, компоненты и данные",
 "## 4. Отказы, security и независимые границы",
 "## 5. Расчётные модели с размерностями и ограничениями",
 "## 6. Размещение, масштабирование и отказоустойчивость",
 "## 7. Экономическая оценка вариантов",
 "## 8. ПМИ: трассируемые положительные и отрицательные испытания",
 "## 9. Первоисточники непосредственно по решениям и границы доказательства",
 "## 10. Решение, открытые работы и история следующей редакции",
}
class FATHERDocumentStructure(unittest.TestCase):
 def test_all_documented_components_present(self):
  for file in FILES:
   with self.subTest(file=file):
    self.assertTrue((BASE/file).is_file(),file)
 def test_sections_present(self):
  for file in FILES:
   with self.subTest(file=file):
    source=(BASE/file).read_text(encoding="utf-8")
    existing=set(re.findall(r"^## \d+\. .+$",source,re.M))
    self.assertFalse(SECTIONS-existing,SECTIONS-existing)
 def test_no_claim_of_implemented_or_qualified(self):
  for file in FILES:
   with self.subTest(file=file):
    source=(BASE/file).read_text(encoding="utf-8")
    self.assertIn("NOT_IMPLEMENTED",source)
    self.assertIn("TESTS NOT_RUN",source)
    self.assertIn("PROPOSED",source)
 def test_options_tests_and_sources(self):
  for file in FILES:
   with self.subTest(file=file):
    src=(BASE/file).read_text(encoding="utf-8")
    self.assertGreaterEqual(len(re.findall(r"^\| ALT-",src,re.M)),2)
    self.assertGreaterEqual(len(re.findall(r"^\| [A-Z]+-T\d+",src,re.M)),4)
    self.assertIn("https://",src)
    self.assertIn("CALC",src)
 def test_master_register_covers_22_modules(self):
  src=(BASE/"FATHER_ALL_22_COMPONENTS_DETAILED_EXECUTION_v0.1.md").read_text(encoding="utf-8")
  for idx in range(1,23):
   self.assertIn(f"CMP-{idx:02d}",src)

if __name__=="__main__":
 unittest.main(verbosity=2)
