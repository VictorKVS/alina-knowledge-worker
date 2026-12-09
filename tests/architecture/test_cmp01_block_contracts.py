"""Shape tests for process-local gateway DTOs, not runtime authorization."""
import json
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator

P=Path(__file__).resolve().parents[2]/"docs/architecture/contracts"
B=json.loads((P/"cmp01-blocks.schema.json").read_text())
C=json.loads((P/"alina-core-draft.schema.json").read_text())
R=json.loads((P/"cmp01-block-ports.json").read_text())
def rewrite(o):
    if isinstance(o,dict):
        return {k:v.replace("./alina-core-draft.schema.json#/$defs/","#/$defs/") if k=="$ref" else rewrite(v) for k,v in o.items()}
    if isinstance(o,list):return [rewrite(x) for x in o]
    return o
def v(name):
    return Draft202012Validator({"$ref":"#/$defs/"+name,"$defs":{**C["$defs"],**rewrite(B["$defs"])}})
CTX=dict(principal_id="p",tenant_id="t",purpose="research",policy_revision="r",revocation_epoch=1,trace_id="trace")
REQ=dict(ctx=CTX,request_sha256="a"*64,idempotency_key="k",action="QUERY",resource_id="r")
META=dict(method="POST",target="/jobs",header_bytes=1,header_count=1,media_type="application/json",content_encoding="identity",declared_length=None,framing_valid=True)
ENV=dict(trace_id="trace",body_handle="body",permit_handle="permit",metadata=META)
class BlockContractTests(unittest.TestCase):
    def test_schemas(self):
        Draft202012Validator.check_schema(B)
        self.assertFalse(set(B["$defs"]) & set(C["$defs"]))
    def test_registry(self):
        self.assertEqual([x["id"] for x in R["blocks"]],[f"01.{i:02}" for i in range(1,7)])
        for b in R["blocks"]:
            for name in b["input"].split(" or ")+[b["output"]]:
                self.assertIn(name,{**B["$defs"],**C["$defs"]})
    def test_admit(self):
        self.assertTrue(v("EnvelopeRef").is_valid(ENV))
        self.assertFalse(v("EnvelopeRef").is_valid(dict(ENV,body="secret")))
        self.assertFalse(v("TransportMetadata").is_valid(dict(META,framing_valid=False)))
        self.assertFalse(v("TransportMetadata").is_valid(dict(META,header_bytes=-1)))
    def test_identity(self):
        d=dict(envelope=ENV,credential_handle="opaque",tenant_hint="t",purpose_hint="research")
        self.assertTrue(v("IdentityInput").is_valid(d))
        self.assertFalse(v("IdentityInput").is_valid(dict(d,credential="secret")))
    def test_validation(self):
        self.assertTrue(v("ValidationInput").is_valid(dict(envelope=ENV,ctx=CTX)))
        self.assertFalse(v("CMP01Request").is_valid(dict(REQ,request_sha256="bad")))
    def test_authorize(self):
        d=dict(request=REQ,decision_ref="d",policy_revision="r",revocation_epoch=1,authorization_handle="cap")
        self.assertTrue(v("AuthorizedAdmission").is_valid(d))
        self.assertFalse(v("AuthorizedAdmission").is_valid(dict(d,revocation_epoch=-1)))
        self.assertFalse(v("AuthorizedAdmission").is_valid({k:x for k,x in d.items() if k!="authorization_handle"}))
    def test_receipt(self):
        receipt=dict(job_id="j",request_sha256="a"*64,tenant_id="t",status="ADMITTED",audit_id="a",trace_id="trace")
        self.assertTrue(v("ResponseInput").is_valid(dict(result={"ok":True,"value":receipt},trace_id="trace",permit_handle="p")))
        self.assertFalse(v("JobReceipt").is_valid({k:x for k,x in receipt.items() if k!="audit_id"}))
    def test_response(self):
        self.assertTrue(v("ResponseTransportRejectInput").is_valid(dict(reject={"status":413,"trace_id":"trace"},permit_handle=None)))
        self.assertFalse(v("TransportReject").is_valid({"status":202,"trace_id":"trace"}))
        self.assertFalse(v("ResponseOutcome").is_valid(dict(status=202,trace_id="trace",sent=True,permit_released=False)))
