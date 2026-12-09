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
