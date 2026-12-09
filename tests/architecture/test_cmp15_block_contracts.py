"""Structural tests, not actual configuration lifecycle."""
import unittest
import json
from pathlib import Path
from jsonschema import Draft202012Validator
P=Path(__file__).resolve().parents[2]/'docs/architecture/contracts'
B=json.loads((P/'cmp15-blocks.schema.json').read_text())
C=json.loads((P/'alina-core-draft.schema.json').read_text())
R=json.loads((P/'cmp15-block-ports.json').read_text())
defs={**C['$defs'],**json.loads(json.dumps(B['$defs']).replace('./alina-core-draft.schema.json#/$defs/','#/$defs/'))}
def valid(n,x): return Draft202012Validator({'$ref':'#/$defs/'+n,'$defs':defs}).is_valid(x)
ctx=dict(principal_id='p',tenant_id='t',purpose='research',policy_revision='r',revocation_epoch=1,trace_id='trace')
source=dict(source_id='s',edition_id='e',sha256='a'*64,classification='internal',policy_revision='r')
kb=dict(kb_id='k',tenant_id='t',version='v',manifest_sha256='a'*64,policy_revision='r',status='PUBLISHED',revocation_epoch=1,review_receipt_id='a',source_versions=[source])
prompt=dict(prompt_id='p',version='v',sha256='a'*64,status='APPROVED',output_schema_ref='s',tool_policy_ref='t')
rag=dict(profile_id='r',version='v',kb_id='k',kb_version='v',retrieval_mode='VECTOR',max_hops=0,top_k=5,max_context_tokens=100,policy_revision='r',status='APPROVED')
review=dict(receipt_id='r',candidate_sha256='a'*64,author_id='author',reviewer_id='reviewer',split_sha256='a'*64,criterion_sha256='b'*64,policy_revision='r',status='APPROVED',critical_defects=0)
auth=dict(request=dict(ctx=ctx,kb=kb,prompt=prompt,rag=rag,model_revision='m',receipt=review),agent_id='a',authorization_handle='cap',deadline_handle='d')
pinned=dict(authorized=auth,kb=kb,prompt=prompt,rag=rag,model_revision='m',dependency_digests=['a'*64])
budget=dict(top_k=5,max_hops=0,max_context_tokens=100,timeout_ms=1000)
compatible=dict(pinned=pinned,model_window=2048,budget=budget,output_schema_ref='s',tool_policy_ref='t',compatibility_receipt='r')
finger=dict(compatible=compatible,candidate_sha256='a'*64,canonical_handle='h',digest_profile='r')
approved=dict(fingerprinted=finger,review=review)
manifest=dict(agent_id='a',kb_version=kb,prompt_version=prompt,rag_profile_version=rag,model_revision='m',policy_revision='r',evaluation_receipt_id='r',manifest_sha256='b'*64,status='APPROVED')
binding=dict(agent_id='a',principal_id='p',tenant_id='t',kb_id='k',kb_version='v',permitted_scope=['s'],purpose='research',expires_at='2026-12-09T15:00:00Z',policy_revision='r')
registered=dict(approved=approved,manifest=manifest,binding=binding,commit_receipt='r')
command=dict(ctx=ctx,agent_id='a',operation='ACTIVATE',expected_digest=None,target_digest='b'*64,authorization_handle='cap')
receipt=dict(agent_id='a',operation='ACTIVATE',target_digest='b'*64,active_digest='b'*64,revocation_epoch=1,commit_receipt='r',invalidation_event_id='e')
class CMP15Contracts(unittest.TestCase):
 def test_registry(self):
  Draft202012Validator.check_schema(B)
  self.assertFalse(set(B['$defs']) & set(C['$defs']))
  self.assertEqual([x['id'] for x in R['blocks']],[f'15.{i:02}' for i in range(1,9)])
  for b in R['blocks']:
   for k in ('input','output','error'): self.assertIn(b[k],defs)
 def test_admit(self):
  self.assertTrue(valid('AuthorizedBinding',auth))
  self.assertFalse(valid('AuthorizedBinding',dict(auth,agent_id='')))
 def test_dependencies(self):
  self.assertTrue(valid('PinnedDependencies',pinned))
  self.assertFalse(valid('PinnedDependencies',dict(pinned,dependency_digests=[])))
 def test_compatibility(self):
  self.assertTrue(valid('CompatibleTuple',compatible))
  self.assertFalse(valid('CompatibleTuple',dict(compatible,budget=dict(budget,top_k=11))))
 def test_digest(self):
  self.assertTrue(valid('FingerprintedTuple',finger))
  self.assertFalse(valid('FingerprintedTuple',dict(finger,candidate_sha256='bad')))
 def test_review(self):
  self.assertTrue(valid('ApprovedTuple',approved))
  self.assertFalse(valid('ApprovedConfigReview',dict(review,status='REJECTED')))
 def test_registration(self):
  self.assertTrue(valid('RegisteredManifest',registered))
  self.assertFalse(valid('ApprovedConfigManifest',dict(manifest,rag_profile_version={k:v for k,v in rag.items() if k!='status'})))
 def test_release(self):
  self.assertTrue(valid('ApprovedConfigResult',dict(ok=True,value=manifest)))
  self.assertFalse(valid('ApprovedConfigResult',dict(ok=True,value=dict(manifest,status='REVOKED'))))
 def test_lifecycle(self):
  self.assertTrue(valid('AuthorizedConfigCommand',command))
  self.assertTrue(valid('ConfigLifecycleReceipt',receipt))
  self.assertFalse(valid('AuthorizedConfigCommand',dict(command,operation='DELETE')))
  self.assertFalse(valid('ConfigLifecycleReceipt',dict(receipt,revocation_epoch=-1)))
