#!/usr/bin/env python3
"""Semantic *contract-level* negative tests for proposed ALINA KB lifecycle.

These tests validate JSON schema constraints only. They do not make policy
enforcement or revocation at runtime, and are not a security certification.
"""
from pathlib import Path
import copy
import json
import unittest
from jsonschema import Draft202012Validator

ROOT=Path(__file__).resolve().parents[2]
SCHEMA=json.loads((ROOT/"docs/architecture/contracts/alina-core-draft.schema.json").read_text(encoding="utf-8"))
H="a"*64
SOURCE={"source_id":"src-1","edition_id":"ed-1","sha256":H,
        "classification":"internal","policy_revision":"rev-1"}
CANDIDATE={"kb_id":"kb-1","tenant_id":"tenant-A","sources":[SOURCE],
           "graph_revision":"g-1","index_revision":"i-1",
           "policy_revision":"rev-1","candidate_sha256":H,"status":"CANDIDATE"}
KB={"kb_id":"kb-1","tenant_id":"tenant-A","version":"1.0",
    "manifest_sha256":H,"policy_revision":"rev-1","status":"PUBLISHED",
    "revocation_epoch":0,"review_receipt_id":"review-1","source_versions":[SOURCE]}
PROMPT={"prompt_id":"p-1","version":"1","sha256":H,"status":"APPROVED",
        "output_schema_ref":"report-1","tool_policy_ref":"allowlist-1"}
RAG={"profile_id":"rag-1","version":"1","kb_id":"kb-1","kb_version":"1.0",
     "retrieval_mode":"HYBRID","max_hops":1,"top_k":5,"max_context_tokens":2048,
     "policy_revision":"rev-1","status":"APPROVED"}
DESIGN={"agent_id":"a-1","kb_version":KB,"prompt_version":PROMPT,
        "rag_profile_version":RAG,"model_revision":"model-1",
        "policy_revision":"rev-1","evaluation_receipt_id":"eval-1",
        "manifest_sha256":H,"status":"APPROVED"}

def validate(definition, payload):
    Draft202012Validator(SCHEMA).validate({"kind":definition,"payload":payload})

class ContractNegative(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Derive a root schema using the existing canonical definitions and ensure
        # every fixture resolves exactly the same refs as production candidates.
        cls.root=copy.deepcopy(SCHEMA)
        cls.root["type"]="object"
        cls.root["properties"]={"kind":{"type":"string"},"payload":{"type":"object"}}
        cls.root["required"]=["kind","payload"]
    def check(self, kind, obj, ok):
        wrapper={"$schema":SCHEMA["$schema"],"$defs":SCHEMA["$defs"],"$ref":f"#/$defs/{kind}"}
        errors=list(Draft202012Validator(wrapper).iter_errors(obj))
        self.assertEqual(not errors,ok,[(e.message,e.json_path) for e in errors])
    def test_candidate_must_have_candidate_status(self):
        self.check("KBCandidate",CANDIDATE,True)
        bad={k:v for k,v in CANDIDATE.items() if k!="status"}
        self.check("KBCandidate",bad,False)
        self.check("KBCandidate",{**CANDIDATE,"status":"PUBLISHED"},False)
    def test_published_kb_requires_review_and_sources(self):
        self.check("KBVersion",KB,True)
        for key in ("review_receipt_id","source_versions"):
            self.check("KBVersion",{k:v for k,v in KB.items() if k!=key},False)
    def test_revoked_requires_epoch(self):
        self.check("KBVersion",{**KB,"status":"REVOKED","revocation_epoch":0},False)
        self.check("KBVersion",{**KB,"status":"REVOKED","revocation_epoch":1},True)
    def test_approved_agent_requires_approved_components(self):
        self.check("AgentDesignManifest",DESIGN,True)
        self.check("AgentDesignManifest",{**DESIGN,"kb_version":{**KB,"status":"REVOKED","revocation_epoch":1}},False)
        self.check("AgentDesignManifest",{**DESIGN,"prompt_version":{**PROMPT,"status":"CANDIDATE"}},False)
        self.check("AgentDesignManifest",{**DESIGN,"rag_profile_version":{**RAG,"status":"CANDIDATE"}},False)
    def test_design_status_mandatory(self):
        self.check("AgentDesignManifest",{k:v for k,v in DESIGN.items() if k!="status"},False)
    def test_policy_allow_deny_type(self):
        payload={"decision":"DENY","policy_revision":"rev-1","audit_id":"audit-1",
                 "principal_id":"user-B","resource_id":"src-1"}
        self.check("PolicyDecision",payload,True)
        self.check("PolicyDecision",{**payload,"decision":"UNKNOWN"},False)

if __name__=="__main__":
    unittest.main(verbosity=2)
