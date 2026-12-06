#!/usr/bin/env python3
"""Structural preflight for ALINA Structurizr DSL. Not a Structurizr grammar validator.
Usage: python tests/architecture/test_c4_static.py
"""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[2]
DSL = ROOT / "docs/architecture/c4/alina.dsl"
VIEW_KEYS = {"ALINA-C4-L1-FULL", "ALINA-C4-L1-MVP", "ALINA-C4-L2-FULL", "ALINA-C4-L2-MVP"}
MVP_IDS = {"web", "api", "iam", "ingest", "evidence", "retrieval", "orchestrator",
           "quality", "serving", "metadata", "blobs", "vectors", "graph", "telemetry", "kb", "agentdesign"}
FUTURE_IDS = {"profiles", "commissions", "experiments", "packages"}
REQUIRED_EDGES = {
    ("alina.api", "alina.iam"),
    ("alina.api", "alina.ingest"),
    ("alina.api", "alina.orchestrator"),
    ("alina.ingest", "alina.evidence"),
    ("alina.evidence", "alina.graph"),
    ("alina.evidence", "alina.vectors"),
    ("alina.orchestrator", "alina.retrieval"),
    ("alina.orchestrator", "alina.serving"),
    ("alina.retrieval", "alina.iam"),
    ("alina.retrieval", "alina.graph"),
    ("alina.retrieval", "alina.vectors"),
    ("alina.quality", "alina.iam"),
    ("alina.quality", "alina.kb"),
    ("alina.evidence", "alina.kb"),
    ("alina.kb", "alina.iam"),
    ("alina.retrieval", "alina.kb"),
    ("alina.agentdesign", "alina.kb"),
    ("alina.agentdesign", "alina.iam"),
    ("alina.agentdesign", "alina.quality"),
    ("alina.orchestrator", "alina.agentdesign"),
    ("alina.retrieval", "alina.agentdesign"),
}
class TestC4Static(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text = DSL.read_text(encoding="utf-8")
        cls.container_ids = set(re.findall(r'^\s*(\w+)\s*=\s*container\s+"', cls.text, re.MULTILINE))
        cls.view_ids = set(re.findall(r'^\s*(?:systemContext|container)\s+alina\s+"([^"]+)"',cls.text,re.MULTILINE))
        cls.edges = set(re.findall(r'^\s*(\w+(?:\.\w+)?)\s*->\s*(\w+(?:\.\w+)?)\s+"',cls.text,re.MULTILINE))
    def test_required_views(self):
        self.assertTrue(VIEW_KEYS.issubset(self.view_ids), VIEW_KEYS-self.view_ids)
    def test_containers_and_future_separate(self):
        self.assertFalse(MVP_IDS & FUTURE_IDS)
        self.assertTrue((MVP_IDS|FUTURE_IDS).issubset(self.container_ids))
        for key in MVP_IDS:
            self.assertRegex(self.text, rf'(?s)\b{key}\s*=\s*container[^\n]*\{{\s*tags\s+"[^"]*MVP')
    def test_core_security_relationships(self):
        self.assertTrue(REQUIRED_EDGES.issubset(self.edges), REQUIRED_EDGES - self.edges)
    def test_no_external_cloud_llm_in_desired_architecture(self):
        self.assertNotRegex(self.text, r'(?i)(api\.openai\.com|api\.anthropic\.com)')
        self.assertIn('Local LLM Serving', self.text)
    def test_balanced_braces(self):
        # A lightweight count only: quoted strings are known not to contain braces in this version.
        self.assertEqual(self.text.count("{"), self.text.count("}"))
    def test_mvp_view_explicitly_lists_core_containers(self):
        start=self.text.index('container alina "ALINA-C4-L2-MVP"')
        end=self.text.index('\n        }', start)
        body=self.text[start:end]
        for item in MVP_IDS:
            self.assertIn("alina."+item,body)
        for item in FUTURE_IDS:
            self.assertNotIn("alina."+item,body)
if __name__ == "__main__":
    unittest.main(verbosity=2)
