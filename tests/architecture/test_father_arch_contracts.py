#!/usr/bin/env python3
"""Architecture contract CI gate (not implementation/security certification).
pip install "jsonschema>=4.18" "PyYAML>=6.0"
python -m unittest tests/architecture/test_father_arch_contracts.py
"""
from pathlib import Path
import json
import re
import unittest
import yaml
from jsonschema import Draft202012Validator

ROOT=Path(__file__).resolve().parents[2]
DOC=ROOT/"docs/architecture"
SCHEMA=DOC/"contracts/alina-core-draft.schema.json"
API=DOC/"contracts/alina-architecture.openapi.yaml"
DSL=DOC/"c4/alina.dsl"
REQUIRED={"PolicyDecision","KBCandidate","KBVersion","EvidenceLink","AgentBinding",
"PromptTemplateVersion","RAGProfileVersion","AgentDesignManifest",
"ScopedRetrievalRequest","ScopedRetrievalResponse","ReviewDecision","RevocationRecord"}
VIEW_IDS={f"ALINA-C4-L3-{x}" for x in ("IAM","KB","RETRIEVAL","AGENT-DESIGN","EVIDENCE","QUALITY")}

class ArchitectureContracts(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.schemas=json.loads(SCHEMA.read_text(encoding="utf-8"))
  cls.openapi=yaml.safe_load(API.read_text(encoding="utf-8"))
  cls.dsl=DSL.read_text(encoding="utf-8")
 def test_schema_meta_validation(self):
  Draft202012Validator.check_schema(self.schemas)
  self.assertFalse(REQUIRED-set(self.schemas["$defs"]))
 def test_schema_local_refs(self):
  for name, obj in self.schemas["$defs"].items():
   def walk(x):
    if isinstance(x,dict):
     for k,v in x.items():
      if k=="$ref" and isinstance(v,str) and v.startswith("#/$defs/"):
       self.assertIn(v.split("/")[-1],self.schemas["$defs"],name)
      walk(v)
    elif isinstance(x,list):
     for v in x: walk(v)
   walk(obj)
 def test_openapi_local_contract_schema_refs(self):
  self.assertEqual(self.openapi["openapi"],"3.1.0")
  for name,obj in self.openapi["components"]["schemas"].items():
   self.assertEqual(obj["$ref"],"./alina-core-draft.schema.json#/$defs/"+name)
   self.assertIn(name,self.schemas["$defs"])
 def test_security_applies_to_entire_openapi(self):
  self.assertEqual(self.openapi["security"],[{"BearerAuth":[]}])
  self.assertTrue(all(not p.startswith("/admin/unsecured") for p in self.openapi["paths"]))
 def test_revocation_path_and_deny_at_read(self):
  self.assertIn("/v1/kb/{kb_id}/versions/{version}/revoke",self.openapi["paths"])
  self.assertIn("/v1/agents/knowledge/query",self.openapi["paths"])
  self.assertIn("revocation_epoch",self.schemas["$defs"]["KBVersion"]["required"])
 def test_l3_view_ids_and_components(self):
  keys=set(re.findall(r'^\s*component alina\.\w+ "([^"]+)"',self.dsl,re.M))
  self.assertFalse(VIEW_IDS-keys,VIEW_IDS-keys)
  self.assertGreaterEqual(len(re.findall(r'=\s*component\s+"',self.dsl)),28)
 def test_critical_internal_policy_and_release_edges(self):
  edges=set(re.findall(r'^\s*([\w.]+)\s*->\s*([\w.]+)\s+"',self.dsl,re.M))
  for edge in [
   ("alina.iam.policy_eval","alina.iam.revocation"),
   ("alina.retrieval.evidence_filter","alina.retrieval.context_pack"),
   ("alina.kb.manifest_store","alina.kb.publication_gate"),
   ("alina.kb.kb_revoke","alina.kb.agent_binding"),
   ("alina.agentdesign.benchmark","alina.agentdesign.design_registry"),
  ]:
   self.assertIn(edge,edges)
 def test_source_and_status(self):
  for p in [DOC/"FATHER_ALINA_L3_SEQUENCE_DFD_ER_DEPLOYMENT_v0.1.md",
            DOC/"FATHER_ALINA_ADR_DECISIONS_BUNDLE_v0.1.md"]:
   src=p.read_text(encoding="utf-8")
   self.assertIn("NOT",src)
   self.assertIn("http",src)

if __name__=="__main__":
 unittest.main(verbosity=2)
