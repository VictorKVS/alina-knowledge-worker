"""Cross-contract checks. Does not substitute an OpenAPI spec validator."""
import json
import unittest
from pathlib import Path
import yaml
from jsonschema import Draft202012Validator

P=Path(__file__).resolve().parents[2]/"docs/architecture/contracts"
def load(name): return json.loads((P/name).read_text())
S=load("alina-core-draft.schema.json")
A=yaml.safe_load((P/"alina-architecture.openapi.yaml").read_text())
def validator(name):
    return Draft202012Validator({"$ref":"#/$defs/"+name,"$defs":S["$defs"]})

class Alignment(unittest.TestCase):
    def test_schema(self): Draft202012Validator.check_schema(S)
    def test_all_ports(self):
        m={x["id"]:x for x in load("alina-component-models.json")["components"]}
        for filename,scope,count in [("alina-domain-ports.json","MVP",18),("alina-full-ports.json","FULL",4)]:
            ports=load(filename)["ports"]
            self.assertEqual(len(ports),count)
            self.assertEqual({x["component"] for x in ports},{k for k,v in m.items() if v["scope"]==scope})
            for x in ports:
                for k in ("method","request","result","requirements","tests"):
                    self.assertEqual(x[k],m[x["component"]][k],(x["component"],k))
                for k in ("request","result"): self.assertIn(x[k],S["$defs"])
    def test_refs(self):
        def walk(v):
            if isinstance(v,dict):
                if "$ref" in v:
                    r=v["$ref"]
                    if r.startswith("#/$defs/"): self.assertIn(r.split("/")[-1],S["$defs"])
                    elif r.startswith("./alina-core-draft.schema.json#/$defs/"): self.assertIn(r.split("/")[-1],S["$defs"])
                    elif r.startswith("#/components/"):
                        kind,name=r.split("/")[2:]
                        self.assertIn(name,A["components"][kind])
                    else: self.fail(r)
                for x in v.values(): walk(x)
            elif isinstance(v,list):
                for x in v: walk(x)
        walk(S); walk(A)
    def test_public_command(self):
        cmd={"action":"INGEST","resource_id":"r1","idempotency_key":"i1"}
        v=validator("JobAdmissionCommand")
        self.assertTrue(v.is_valid(cmd))
        for field in ("ctx","principal_id","tenant_id","request_sha256","policy_revision"):
            self.assertFalse(v.is_valid(dict(cmd,**{field:"forged"})))
        self.assertFalse(v.is_valid(dict(cmd,action="DELETE")))
        self.assertFalse(v.is_valid(dict(cmd,idempotency_key="")))
    def test_route(self):
        op=A["paths"]["/v1/jobs"]["post"]
        self.assertEqual(op["x-father-cmp"],"CMP-01")
        self.assertEqual(op["requestBody"]["content"]["application/json"]["schema"]["$ref"],"#/components/schemas/JobAdmissionCommand")
        self.assertEqual(op["responses"]["202"]["content"]["application/json"]["schema"]["$ref"],"#/components/schemas/JobReceipt")
        self.assertNotIn("security",op)
    def test_operation_ids(self):
        ids=[op["operationId"] for path in A["paths"].values() for verb,op in path.items() if verb in ("get","post","put","patch","delete")]
        self.assertEqual(len(ids),len(set(ids)))

    def test_policy_public_command(self):
        v=validator("PolicyCheckCommand")
        cmd={"action":"QUERY","resource_id":"r1"}
        self.assertTrue(v.is_valid(cmd))
        for field in ("ctx","principal_id","tenant_id","purpose","policy_revision","revocation_epoch","kb_version","trace_id"):
            self.assertFalse(v.is_valid(dict(cmd,**{field:"forged"})))
        self.assertFalse(v.is_valid(dict(cmd,action="")))
        self.assertFalse(v.is_valid(dict(cmd,resource_id="")))
    def test_policy_projection(self):
        v=validator("PolicyCheckReceipt")
        receipt={"decision":"DENY","trace_id":"trace","audit_id":"audit"}
        self.assertTrue(v.is_valid(receipt))
        self.assertTrue(v.is_valid(dict(receipt,decision="ALLOW")))
        self.assertFalse(v.is_valid(dict(receipt,decision="INDETERMINATE")))
        for key in ("effective_scope","principal_id","resource_id","reason_code","policy_revision"):
            self.assertFalse(v.is_valid(dict(receipt,**{key:"secret"})))
        self.assertFalse(v.is_valid({"decision":"ALLOW","trace_id":"trace"}))
    def test_policy_route(self):
        op=A["paths"]["/v1/policy/decisions"]["post"]
        self.assertEqual(op["requestBody"]["content"]["application/json"]["schema"]["$ref"],"#/components/schemas/PolicyCheckCommand")
        self.assertEqual(op["responses"]["200"]["content"]["application/json"]["schema"]["$ref"],"#/components/schemas/PolicyCheckReceipt")
        self.assertIn("503",op["responses"])
        self.assertNotIn("security",op)
    def test_policy_binding_shape(self):
        ctx={"principal_id":"p","tenant_id":"t","purpose":"research","policy_revision":"rev","revocation_epoch":2,"trace_id":"trace"}
        command={"action":"QUERY","resource_id":"r"}
        self.assertTrue(validator("CMP02Request").is_valid(dict(command,ctx=ctx)))

    def test_kb_lifecycle_commands(self):
        digest="a"*64
        commands={
            "KBCreateCommand":{"kb_id":"kb","sources":[{"source_id":"s","edition_id":"e","sha256":digest}],"graph_revision":"g","index_revision":"i"},
            "KBReviewCommand":{"candidate_sha256":digest,"evaluation_receipt_id":"ev","decision":"APPROVED"},
            "KBPublishCommand":{"candidate_sha256":digest,"review_receipt_id":"rev","expected_active_version":"NONE"},
            "KBRevokeCommand":{"expected_manifest_sha256":digest,"reason":"superseded"}
        }
        # Exact SourceVersionRef fixture follows canonical required fields.
        props=S["$defs"]["SourceVersionRef"]["properties"]
        commands["KBCreateCommand"]["sources"]=[{k:(digest if "sha256" in k else "v1") for k in S["$defs"]["SourceVersionRef"]["required"]}]
        for name,cmd in commands.items():
            with self.subTest(name=name):
                v=validator(name)
                self.assertTrue(v.is_valid(cmd),list(v.iter_errors(cmd)))
                for field in ("ctx","tenant_id","actor_id","reviewer_id","policy_revision","revocation_epoch","status","revoked_at"):
                    self.assertFalse(v.is_valid(dict(cmd,**{field:"forged"})))
                for key in cmd:
                    self.assertFalse(v.is_valid({k:v for k,v in cmd.items() if k!=key}))
    def test_kb_lifecycle_routes(self):
        routes=[("/v1/kb/candidates","KBCreateCommand","202","KBCandidateReceipt"),
                ("/v1/kb/{kb_id}/versions/{version}/review","KBReviewCommand","200","ReviewDecision"),
                ("/v1/kb/{kb_id}/versions/{version}/publish","KBPublishCommand","200","KBVersion"),
                ("/v1/kb/{kb_id}/versions/{version}/revoke","KBRevokeCommand","200","KBRevocationReceipt")]
        for path,command,status,receipt in routes:
            op=A["paths"][path]["post"]
            self.assertEqual(op["requestBody"]["content"]["application/json"]["schema"]["$ref"],"#/components/schemas/"+command)
            self.assertEqual(op["responses"][status]["content"]["application/json"]["schema"]["$ref"],"#/components/schemas/"+receipt)
            self.assertTrue({"400","401","403","409","503"}<=set(op["responses"]))
    def test_kb_revocation_receipt(self):
        v=validator("KBRevocationReceipt")
        receipt={"kb_id":"kb","version":"v1","revocation_epoch":1,"status":"REVOKED"}
        self.assertTrue(v.is_valid(receipt))
        self.assertFalse(v.is_valid(dict(receipt,revocation_epoch=0)))
        self.assertFalse(v.is_valid(dict(receipt,status="PUBLISHED")))

    def test_agent_commands(self):
        for name,cmd in [
            ("AgentQueryCommand",{"agent_id":"a","kb_id":"k","kb_version":"v","query":"q"}),
            ("AgentDesignCommand",{"requirement_id":"r","kb_id":"k","kb_version":"v"})]:
            v=validator(name)
            self.assertTrue(v.is_valid(cmd))
            for key in ("ctx","principal_id","tenant_id","purpose","trace_id","policy_revision","permitted_scope","budget","dev_split_sha256","status","evaluation_receipt_id","manifest_sha256"):
                self.assertFalse(v.is_valid(dict(cmd,**{key:"forged"})))
            for key in cmd:
                self.assertFalse(v.is_valid({k:x for k,x in cmd.items() if k!=key}))
        self.assertFalse(validator("AgentQueryCommand").is_valid({"agent_id":"a","kb_id":"k","kb_version":"v","query":"x"*16385}))
    def test_agent_routes(self):
        for path,command,status,receipt in [
            ("/v1/agents/knowledge/query","AgentQueryCommand","200","ScopedRetrievalResponse"),
            ("/v1/agents/designs","AgentDesignCommand","202","AgentDesignCandidateReceipt")]:
            op=A["paths"][path]["post"]
            self.assertEqual(op["requestBody"]["content"]["application/json"]["schema"]["$ref"],"#/components/schemas/"+command)
            self.assertEqual(op["responses"][status]["content"]["application/json"]["schema"]["$ref"],"#/components/schemas/"+receipt)
            self.assertTrue({"400","401","403","409","503"}<=set(op["responses"]))
    def test_design_receipt_candidate_only(self):
        d="a"*64
        prompt={"prompt_id":"p","version":"v","sha256":d,"status":"CANDIDATE","output_schema_ref":"s","tool_policy_ref":"t"}
        rag={"profile_id":"r","version":"v","kb_id":"k","kb_version":"v","retrieval_mode":"HYBRID","max_hops":1,"top_k":5,"max_context_tokens":100,"policy_revision":"rev","status":"CANDIDATE"}
        receipt={"design_id":"d","prompt":prompt,"rag":rag,"status":"CANDIDATE"}
        v=validator("AgentDesignCandidateReceipt")
        self.assertTrue(v.is_valid(receipt))
        self.assertFalse(v.is_valid(dict(receipt,status="APPROVED")))
        self.assertFalse(v.is_valid(dict(receipt,prompt=dict(prompt,status="APPROVED"))))
        self.assertFalse(v.is_valid(dict(receipt,rag=dict(rag,status="APPROVED"))))
        self.assertFalse(v.is_valid(dict(receipt,evaluation_receipt_id="fake")))

    def test_query_empty_found_rejected(self):
        v=validator("ScopedRetrievalResponse")
        self.assertFalse(v.is_valid({"trace_id":"t","status":"FOUND","evidence":[]}))
        self.assertTrue(v.is_valid({"trace_id":"t","status":"NO_EVIDENCE","evidence":[]}))
