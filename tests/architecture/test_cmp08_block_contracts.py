"""Structural tests, not actual retrieval planning or authorization."""
import unittest
import json
from pathlib import Path
from jsonschema import Draft202012Validator
P=Path(__file__).resolve().parents[2]/'docs/architecture/contracts'
B=json.loads((P/'cmp08-blocks.schema.json').read_text())
C=json.loads((P/'alina-core-draft.schema.json').read_text())
R=json.loads((P/'cmp08-block-ports.json').read_text())
defs={**C['$defs'],**json.loads(json.dumps(B['$defs']).replace('./alina-core-draft.schema.json#/$defs/','#/$defs/'))}
def valid(n,x): return Draft202012Validator({'$ref':'#/$defs/'+n,'$defs':defs}).is_valid(x)
ctx=dict(principal_id='p',tenant_id='t',purpose='research',policy_revision='r',revocation_epoch=1,trace_id='trace')
source=dict(source_id='s',edition_id='e',sha256='a'*64,classification='internal',policy_revision='r')
kb=dict(kb_id='k',tenant_id='t',version='v',manifest_sha256='a'*64,policy_revision='r',status='PUBLISHED',revocation_epoch=1,review_receipt_id='a',source_versions=[source])
budget=dict(top_k=5,max_hops=0,max_context_tokens=100,timeout_ms=1000)
auth=dict(request=dict(ctx=ctx,query='query',kb=kb,budget=budget),authorization_handle='cap',profile_revision='r',deadline_handle='d')
pinned=dict(authorized=auth,kb=kb,dependency_snapshot_handle='h',graph_revision='g',index_revision='i',model_revision='m')
scoped=dict(pinned=pinned,scope=['s'],policy_revision='r',revocation_epoch=1)
features=dict(scoped=scoped,query_sha256='a'*64,tokens=['query'],has_identifier=False,relation_intent=False)
decision=dict(features=features,available_modes=['VECTOR'],allowed_modes=['VECTOR'],mode='VECTOR',reason_code='MATCH')
bounded=dict(decision=decision,budget=budget,remaining_ms=1000)
plan=dict(plan_id='p',kb=kb,query_sha256='a'*64,mode='VECTOR',budget=budget,policy_revision='r',revocation_epoch=1,scope=['s'])
validated=dict(bounded=bounded,plan=plan,plan_digest='a'*64)
class CMP08Contracts(unittest.TestCase):
 def test_registry(self):
  Draft202012Validator.check_schema(B)
  self.assertFalse(set(B['$defs']) & set(C['$defs']))
  self.assertEqual([x['id'] for x in R['blocks']],[f'08.{i:02}' for i in range(1,9)])
  for b in R['blocks']:
   for k in ('input','output','error'): self.assertIn(b[k],defs)
 def test_admit(self):
  self.assertTrue(valid('AuthorizedQuery',auth))
  self.assertFalse(valid('AuthorizedQuery',dict(auth,deadline_handle='')))
 def test_kb(self):
  self.assertTrue(valid('PinnedKB',pinned))
  self.assertFalse(valid('PublishedKBRef',dict(kb,status='REVOKED')))
  self.assertFalse(valid('PublishedKBRef',{k:v for k,v in kb.items() if k!='review_receipt_id'}))
 def test_scope(self):
  self.assertTrue(valid('ScopedQuery',scoped))
  self.assertFalse(valid('ScopedQuery',dict(scoped,scope=[])))
 def test_features(self):
  self.assertTrue(valid('QueryFeatures',features))
  self.assertFalse(valid('QueryFeatures',dict(features,query_sha256='bad')))
 def test_mode(self):
  self.assertTrue(valid('ModeDecision',decision))
  self.assertFalse(valid('ModeDecision',dict(decision,mode='UNKNOWN')))
  self.assertFalse(valid('ModeDecision',dict(decision,allowed_modes=[])))
 def test_budget(self):
  self.assertTrue(valid('BoundedPlan',bounded))
  for k,v in [('top_k',11),('max_hops',3),('max_context_tokens',2049),('timeout_ms',180001)]:
   self.assertFalse(valid('BoundedPlan',dict(bounded,budget=dict(budget,**{k:v}))))
  self.assertFalse(valid('BoundedPlan',dict(bounded,remaining_ms=0)))
 def test_plan(self):
  self.assertTrue(valid('ValidatedPlan',validated))
  self.assertFalse(valid('ValidatedPlan',dict(validated,plan_digest='bad')))
 def test_result(self):
  self.assertTrue(valid('CMP08Result',dict(ok=True,value=plan)))
  self.assertFalse(valid('CMP08Result',dict(ok=True,value=dict(plan,revocation_epoch=-1))))
