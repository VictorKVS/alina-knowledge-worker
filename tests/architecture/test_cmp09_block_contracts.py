"""Structural tests, not actual retrieval, ranking or authorization."""
import unittest
import json
from pathlib import Path
from jsonschema import Draft202012Validator
P=Path(__file__).resolve().parents[2]/'docs/architecture/contracts'
B=json.loads((P/'cmp09-blocks.schema.json').read_text())
C=json.loads((P/'alina-core-draft.schema.json').read_text())
R=json.loads((P/'cmp09-block-ports.json').read_text())
defs={**C['$defs'],**json.loads(json.dumps(B['$defs']).replace('./alina-core-draft.schema.json#/$defs/','#/$defs/'))}
def valid(n,x): return Draft202012Validator({'$ref':'#/$defs/'+n,'$defs':defs}).is_valid(x)
ctx=dict(principal_id='p',tenant_id='t',purpose='research',policy_revision='r',revocation_epoch=1,trace_id='trace')
source=dict(source_id='s',edition_id='e',sha256='a'*64,classification='internal',policy_revision='r')
kb=dict(kb_id='k',tenant_id='t',version='v',manifest_sha256='a'*64,policy_revision='r',status='PUBLISHED',revocation_epoch=1,review_receipt_id='a',source_versions=[source])
budget=dict(top_k=5,max_hops=2,max_context_tokens=100,timeout_ms=1000)
plan=dict(plan_id='p',kb=kb,query_sha256='a'*64,mode='GRAPH_HYBRID',budget=budget,policy_revision='r',revocation_epoch=1,scope=['s'])
auth=dict(request=dict(ctx=ctx,plan=plan),query_handle='q',plan_receipt='r',deadline_handle='d',authorization_handle='cap')
scope=dict(execution=auth,graph_revision='g',index_revision='i',model_revision='m',allowed_ids_handle='h')
hit=dict(block_id='b',rank=1,score=1)
branch=dict(scope=scope,hits=[hit])
fusion=dict(scope=scope,lexical=branch,vector=branch)
seeds=dict(input=fusion,seeds=[hit])
evidence=dict(claim_id='c',source_id='s',edition_id='e',locator='p1',fragment_sha256='a'*64,verification_status='CANDIDATE')
path=dict(node_ids=['c'],edge_ids=[],grounds=[evidence],policy_revision='r',revocation_epoch=1)
paths=dict(ranked=seeds,paths=[path],truncated=False)
validated=dict(candidates=paths,evidence=[evidence],paths=[path])
context=dict(plan_id='p',evidence=[evidence],paths=[path],context_tokens=10,policy_revision='r',revocation_epoch=1,status='FOUND')
packed=dict(validated=validated,context=context,context_digest='a'*64)
class CMP09Contracts(unittest.TestCase):
 def test_registry(self):
  Draft202012Validator.check_schema(B)
  self.assertFalse(set(B['$defs']) & set(C['$defs']))
  self.assertEqual([x['id'] for x in R['blocks']],[f'09.{i:02}' for i in range(1,10)])
  for b in R['blocks']:
   for k in ('input','output','error'): self.assertIn(b[k],defs)
 def test_admit(self):
  self.assertTrue(valid('AuthorizedExecution',auth))
  self.assertFalse(valid('AuthorizedExecution',dict(auth,plan_receipt='')))
 def test_scope(self):
  self.assertTrue(valid('SearchScope',scope))
  self.assertFalse(valid('SearchScope',dict(scope,allowed_ids_handle='')))
 def test_lexical(self):
  self.assertTrue(valid('LexicalHits',branch))
  self.assertFalse(valid('RetrievalHit',dict(hit,rank=0)))
 def test_vector(self):
  self.assertTrue(valid('VectorHits',branch))
  self.assertFalse(valid('RetrievalHit',dict(hit,score='NaN')))
 def test_fusion(self):
  self.assertTrue(valid('RankedSeeds',seeds))
  self.assertFalse(valid('FusionInput',dict(fusion,lexical=None,vector=None)))
 def test_paths(self):
  self.assertTrue(valid('CandidatePaths',paths))
  self.assertFalse(valid('CandidatePaths',dict(paths,paths=[dict(path,grounds=[])])))
 def test_evidence(self):
  self.assertTrue(valid('ValidatedEvidence',validated))
  self.assertFalse(valid('ValidatedEvidence',dict(validated,evidence=[dict(evidence,fragment_sha256='bad')])))
 def test_context(self):
  self.assertTrue(valid('PackedContext',packed))
  self.assertFalse(valid('PackedContext',dict(packed,context=dict(context,context_tokens=2049))))
 def test_result(self):
  self.assertTrue(valid('CMP09Result',dict(ok=True,value=context)))
  self.assertFalse(valid('CMP09Result',dict(ok=True,value=dict(context,status='NO_EVIDENCE'))))
