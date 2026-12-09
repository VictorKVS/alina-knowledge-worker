"""Structural tests, not actual graph commit or policy enforcement."""
import unittest
import json
from pathlib import Path
from jsonschema import Draft202012Validator
P=Path(__file__).resolve().parents[2]/'docs/architecture/contracts'
B=json.loads((P/'cmp06-blocks.schema.json').read_text())
C=json.loads((P/'alina-core-draft.schema.json').read_text())
R=json.loads((P/'cmp06-block-ports.json').read_text())
defs={**C['$defs'],**json.loads(json.dumps(B['$defs']).replace('./alina-core-draft.schema.json#/$defs/','#/$defs/'))}
def valid(n,x): return Draft202012Validator({'$ref':'#/$defs/'+n,'$defs':defs}).is_valid(x)
ctx=dict(principal_id='p',tenant_id='t',purpose='research',policy_revision='r',revocation_epoch=1,trace_id='trace')
claim=dict(claim_id='c',kind='UNKNOWN',statement='abc',status='REVIEW_REQUIRED',evidence=[],acl_scope=['s'])
edge=dict(edge_id='e',from_claim_id='c',to_claim_id='d',relation='REFUTES',ground_claim_ids=['c'],acl_scope=['s'])
auth=dict(request=dict(ctx=ctx,delta=dict(base_revision='r',claims=[claim],edges=[edge]),expected_revision='r'),base_snapshot_handle='h',authorization_handle='cap',base_digest='a'*64)
ground=dict(claim_id='c',claim_revision='r',canonical_digest='a'*64,evidence=[],effective_scope=['s'])
grounded=dict(authorized=auth,grounds=[ground])
node=dict(claim_id='c',node_id='n',canonical_digest='a'*64)
nodes=dict(grounded=grounded,nodes=[node],projection_handle='p')
edges=dict(nodes=nodes,edges=[edge])
conflict=dict(edge_id='e',from_claim_id='c',to_claim_id='d',ground_claim_ids=['c'],review_reason='conflict')
projection=dict(validated=edges,conflicts=[conflict])
binding=dict(object_id='n',object_kind='NODE',effective_scope=['s'])
scoped=dict(projection=projection,bindings=[binding],policy_revision='r',revocation_epoch=1)
revision=dict(revision='r2',tenant_id='t',digest='a'*64,claim_count=2,edge_count=1,policy_revision='r')
staged=dict(scoped=scoped,revision=revision,stage_handle='stage',base_revision='r')
class CMP06Contracts(unittest.TestCase):
 def test_registry(self):
  Draft202012Validator.check_schema(B)
  self.assertFalse(set(B['$defs']) & set(C['$defs']))
  self.assertEqual([x['id'] for x in R['blocks']],[f'06.{i:02}' for i in range(1,9)])
  for b in R['blocks']:
   for k in ('input','output','error'): self.assertIn(b[k],defs)
 def test_admit(self):
  self.assertTrue(valid('AuthorizedDelta',auth))
  self.assertFalse(valid('AuthorizedDelta',dict(auth,base_snapshot_handle='')))
 def test_ground(self):
  self.assertTrue(valid('GroundedDelta',grounded))
  self.assertFalse(valid('ResolvedGround',dict(ground,canonical_digest='bad')))
 def test_nodes(self):
  self.assertTrue(valid('NodeProjection',nodes))
  self.assertFalse(valid('ClaimNodeBinding',dict(node,claim_id='')))
 def test_edges(self):
  self.assertTrue(valid('ValidatedEdges',edges))
  self.assertFalse(valid('ValidatedEdges',dict(edges,edges=[dict(edge,relation='PROVES')])))
 def test_conflict(self):
  self.assertTrue(valid('ConflictAwareProjection',projection))
  self.assertFalse(valid('GraphConflictRecord',dict(conflict,ground_claim_ids=[])))
 def test_scope(self):
  self.assertTrue(valid('ScopedProjection',scoped))
  self.assertFalse(valid('GraphScopeBinding',dict(binding,effective_scope=[])))
  self.assertFalse(valid('ScopedProjection',dict(scoped,revocation_epoch=-1)))
 def test_stage(self):
  self.assertTrue(valid('StagedRevision',staged))
  self.assertFalse(valid('StagedRevision',dict(staged,stage_handle='')))
 def test_result(self):
  self.assertTrue(valid('CMP06Result',dict(ok=True,value=revision)))
  self.assertFalse(valid('CMP06Result',dict(ok=True,value=dict(revision,claim_count=-1))))
