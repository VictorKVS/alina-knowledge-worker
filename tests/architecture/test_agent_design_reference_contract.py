#!/usr/bin/env python3
"""Architecture reference check only: no signature, IAM, DB, network or policy grant."""
import importlib.util
from pathlib import Path
from datetime import datetime, timezone
import copy
import unittest

ROOT=Path(__file__).resolve().parents[2]
p=ROOT/"tools/architecture/validate_agent_design_contract.py"
spec=importlib.util.spec_from_file_location("manifest_contract",p)
m=importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
H="a"*64
KB={"kb_id":"kb-1","tenant_id":"tenant-A","version":"1.0",
"manifest_sha256":H,"policy_revision":"p-1","status":"PUBLISHED",
"revocation_epoch":0,"review_receipt_id":"review-1"}
PROMPT={"prompt_id":"p-1","version":"1","status":"APPROVED"}
RAG={"profile_id":"r-1","version":"1","status":"APPROVED",
"kb_id":"kb-1","kb_version":"1.0","policy_revision":"p-1"}
DESIGN={"agent_id":"agent-A","status":"APPROVED","kb_version":KB,
"prompt_version":PROMPT,"rag_profile_version":RAG,"policy_revision":"p-1",
"evaluation_receipt_id":"eval-1"}
BINDING={"agent_id":"agent-A","kb_id":"kb-1","kb_version":"1.0",
"tenant_id":"tenant-A","principal_id":"service-A","purpose":"answer-grounded",
"policy_revision":"p-1","expires_at":"2027-01-01T00:00:00Z",
"permitted_scope":["collection:guidelines"]}
NOW=datetime(2026,12,7,tzinfo=timezone.utc)

class ManifestReferenceTests(unittest.TestCase):
    def deny(self,fn,code):
        with self.assertRaises(m.ContractDenied) as ctx:
            fn()
        self.assertEqual(ctx.exception.code,code)
    def test_valid_design_and_binding(self):
        self.assertTrue(m.validate_agent_design(copy.deepcopy(DESIGN)))
        self.assertTrue(m.validate_agent_binding(DESIGN,BINDING,"service-A","answer-grounded",NOW))
    def test_rag_wrong_version(self):
        bad=copy.deepcopy(DESIGN)
        bad["rag_profile_version"]["kb_version"]="0.9"
        self.deny(lambda:m.validate_agent_design(bad),"RAG_KB_VERSION_MISMATCH")
    def test_rag_wrong_kb(self):
        bad=copy.deepcopy(DESIGN)
        bad["rag_profile_version"]["kb_id"]="other"
        self.deny(lambda:m.validate_agent_design(bad),"RAG_KB_ID_MISMATCH")
    def test_policy_revision_mismatch(self):
        bad=copy.deepcopy(DESIGN)
        bad["policy_revision"]="p-0"
        self.deny(lambda:m.validate_agent_design(bad),"DESIGN_POLICY_MISMATCH")
    def test_revoke_kb(self):
        bad=copy.deepcopy(DESIGN)
        bad["kb_version"]["status"]="REVOKED"
        bad["kb_version"]["revocation_epoch"]=1
        self.deny(lambda:m.validate_agent_design(bad),"KB_NOT_PUBLISHED")
    def test_no_review(self):
        bad=copy.deepcopy(DESIGN)
        bad["kb_version"]["review_receipt_id"]=""
        self.deny(lambda:m.validate_agent_design(bad),"KB_REVIEW_MISSING")
    def test_tenant_mismatch(self):
        self.deny(lambda:m.validate_agent_binding(
            DESIGN,{**BINDING,"tenant_id":"tenant-B"},
            "service-A","answer-grounded",NOW),"TENANT_MISMATCH")
    def test_different_agent_binding(self):
        self.deny(lambda:m.validate_agent_binding(
            DESIGN,{**BINDING,"agent_id":"agent-B"},
            "service-A","answer-grounded",NOW),"AGENT_ID_MISMATCH")
    def test_different_principal(self):
        self.deny(lambda:m.validate_agent_binding(DESIGN,BINDING,"user-B",
                 "answer-grounded",NOW),"PRINCIPAL_MISMATCH")
    def test_wrong_purpose(self):
        self.deny(lambda:m.validate_agent_binding(DESIGN,BINDING,
                 "service-A","export-all",NOW),"PURPOSE_MISMATCH")
    def test_expired(self):
        self.deny(lambda:m.validate_agent_binding(
            DESIGN,{**BINDING,"expires_at":"2026-01-01T00:00:00Z"},
            "service-A","answer-grounded",NOW),"EXPIRED_BINDING")
    def test_empty_scope(self):
        self.deny(lambda:m.validate_agent_binding(
            DESIGN,{**BINDING,"permitted_scope":[]},
            "service-A","answer-grounded",NOW),"EMPTY_SCOPE")
    def test_unknown_field(self):
        bad=copy.deepcopy(DESIGN)
        del bad["kb_version"]
        self.deny(lambda:m.validate_agent_design(bad),"MISSING_OR_INVALID_FIELD")

if __name__=="__main__":
    unittest.main(verbosity=2)
