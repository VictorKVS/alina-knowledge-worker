"""Structural tests, not actual publication or revocation."""
import unittest
import json
from pathlib import Path
from jsonschema import Draft202012Validator
P=Path(__file__).resolve().parents[2]/'docs/architecture/contracts'
B=json.loads((P/'cmp14-blocks.schema.json').read_text())
C=json.loads((P/'alina-core-draft.schema.json').read_text())
R=json.loads((P/'cmp14-block-ports.json').read_text())
defs={**C['$defs'],**json.loads(json.dumps(B['$defs']).replace('./alina-core-draft.schema.json#/$defs/','#/$defs/'))}
def valid(n,x): return Draft202012Validator({'$ref':'#/$defs/'+n,'$defs':defs}).is_valid(x)
ctx=dict(principal_id='p',tenant_id='t',purpose='research',policy_revision='r',revocation_epoch=1,trace_id='trace')
source=dict(source_id='s',edition_id='e',sha256='a'*64,classification='internal',policy_revision='r')
candidate=dict(kb_id='k',tenant_id='t',sources=[source],graph_revision='g',index_revision='i',policy_revision='r',candidate_sha256='a'*64,status='CANDIDATE')
review=dict(receipt_id='r',candidate_sha256='a'*64,author_id='author',reviewer_id='reviewer',split_sha256='a'*64,criterion_sha256='b'*64,policy_revision='r',status='APPROVED',critical_defects=0)
auth=dict(request=dict(ctx=ctx,candidate=candidate,review=review,expected_active_version='v0'),authorization_handle='cap',deadline_handle='d')
pinned=dict(authorized=auth,candidate=candidate,snapshot_handle='h')
approved=dict(pinned=pinned,review=review)
graph=dict(revision='g',tenant_id='t',digest='a'*64,claim_count=1,edge_count=0,policy_revision='r')
index=dict(revision='i',graph_revision='g',tenant_id='t',model_revision='m',expected_count=1,indexed_count=1,digest='a'*64,status='READY',policy_revision='r')
assembly=dict(approved=approved,graph=graph,index=index,inventory_receipt='r')
version=dict(kb_id='k',tenant_id='t',version='v',manifest_sha256='a'*64,policy_revision='r',status='APPROVED',revocation_epoch=1,review_receipt_id='r',source_versions=[source])
staged=dict(assembly=assembly,version=version,stage_handle='h')
published=dict(version,status='PUBLISHED')
receipt=dict(version=published,commit_receipt='r',outbox_event_id='e',ctx=ctx)
command=dict(ctx=ctx,kb_id='k',version='v',expected_manifest_sha256='a'*64,action='REVOKE',reason='reason',authorization_handle='cap')
lifecycle=dict(version=dict(version,status='REVOKED',revocation_epoch=2),action='REVOKE',commit_receipt='r',invalidation_event_id='e',retention_policy_revision='r')
class CMP14Contracts(unittest.TestCase):
 def test_registry(self):
  Draft202012Validator.check_schema(B)
  self.assertFalse(set(B['$defs']) & set(C['$defs']))
  self.assertEqual([x['id'] for x in R['blocks']],[f'14.{i:02}' for i in range(1,9)])
  for b in R['blocks']:
   for k in ('input','output','error'): self.assertIn(b[k],defs)
 def test_admit(self):
  self.assertTrue(valid('AuthorizedPublication',auth))
  self.assertFalse(valid('AuthorizedPublication',dict(auth,authorization_handle='')))
 def test_candidate(self):
  self.assertTrue(valid('PinnedKBCandidate',pinned))
  self.assertFalse(valid('PinnedKBCandidate',dict(pinned,candidate=dict(candidate,status='PUBLISHED'))))
 def test_review(self):
  self.assertTrue(valid('ApprovedCandidate',approved))
  self.assertFalse(valid('ApprovedKBReview',dict(review,status='REJECTED')))
 def test_assembly(self):
  self.assertTrue(valid('VerifiedKBAssembly',assembly))
  self.assertFalse(valid('ReadyKBIndex',dict(index,status='REVIEW_REQUIRED')))
 def test_stage(self):
  self.assertTrue(valid('StagedKBVersion',staged))
  self.assertFalse(valid('StagedKBVersion',dict(staged,version=published)))
 def test_publish(self):
  self.assertTrue(valid('PublishedKBReceipt',receipt))
  self.assertFalse(valid('PublishedKBReceipt',dict(receipt,commit_receipt='')))
 def test_release(self):
  self.assertTrue(valid('PublishedKBResult',dict(ok=True,value=published)))
  self.assertFalse(valid('PublishedKBResult',dict(ok=True,value=version)))
 def test_lifecycle(self):
  self.assertTrue(valid('AuthorizedLifecycleCommand',command))
  self.assertTrue(valid('LifecycleReceipt',lifecycle))
  self.assertFalse(valid('LifecycleReceipt',dict(lifecycle,version=published)))
  self.assertFalse(valid('LifecycleReceipt',dict(lifecycle,version=dict(lifecycle['version'],revocation_epoch=0))))
