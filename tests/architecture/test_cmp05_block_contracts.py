"""Structural tests, not actual extraction, semantics or authorization."""
import unittest
import json
from pathlib import Path
from jsonschema import Draft202012Validator
P=Path(__file__).resolve().parents[2]/'docs/architecture/contracts'
B=json.loads((P/'cmp05-blocks.schema.json').read_text())
C=json.loads((P/'alina-core-draft.schema.json').read_text())
R=json.loads((P/'cmp05-block-ports.json').read_text())
defs={**C['$defs'],**json.loads(json.dumps(B['$defs']).replace('./alina-core-draft.schema.json#/$defs/','#/$defs/'))}
def valid(n,x): return Draft202012Validator({'$ref':'#/$defs/'+n,'$defs':defs}).is_valid(x)
ctx=dict(principal_id='p',tenant_id='t',purpose='research',policy_revision='r',revocation_epoch=1,trace_id='trace')
source=dict(source_id='s',edition_id='e',sha256='a'*64,classification='internal',policy_revision='r')
block=dict(block_id='b',source=source,locator='p1',page=1,kind='TEXT',fragment_sha256='a'*64,acl_scope=['s'])
batch=dict(request=dict(ctx=ctx,blocks=[block],profile_revision='r'),authorization_handle='cap',parser_revision='r')
fragment=dict(block_id='b',canonical_handle='h',actual_digest='a'*64,byte_length=3)
grounded=dict(batch=batch,fragments=[fragment])
window=dict(window_id='w',block_id='b',start=0,end=3,token_count=1,offset_map_handle='m')
windows=dict(grounded=grounded,windows=[window],tokenizer_revision='r',window_budget=2,overlap_tokens=0,total_budget=2)
proposal=dict(proposal_id='p',window_id='w',statement='abc',kind='OBSERVATION',quote='abc',start=0,end=3)
raw=dict(windows=windows,proposals=[proposal],model_digest='a'*64,prompt_digest='a'*64)
checked=dict(proposal=proposal,block_id='b',source=source,locator='p1',fragment_sha256='a'*64)
spans=dict(raw=raw,checked=[checked],rejected_proposal_ids=[])
classified=dict(spans=spans,claims=[dict(checked=checked,kind='OBSERVATION',status='CANDIDATE',modality='AFFIRMED')])
evidence=dict(claim_id='c',source_id='s',edition_id='e',locator='p1',fragment_sha256='a'*64,verification_status='CANDIDATE')
claim=dict(claim_id='c',kind='OBSERVATION',statement='abc',status='CANDIDATE',evidence=[evidence],acl_scope=['s'])
scoped=dict(classified=classified,claims=[claim],request_key='a'*64)
class CMP05Contracts(unittest.TestCase):
 def test_registry(self):
  Draft202012Validator.check_schema(B)
  self.assertFalse(set(B['$defs']) & set(C['$defs']))
  self.assertEqual([x['id'] for x in R['blocks']],[f'05.{i:02}' for i in range(1,9)])
  for b in R['blocks']:
   for k in ('input','output','error'): self.assertIn(b[k],defs)
 def test_batch(self):
  self.assertTrue(valid('AuthorizedBatch',batch))
  self.assertFalse(valid('AuthorizedBatch',dict(batch,authorization_handle='')))
 def test_grounded(self):
  self.assertTrue(valid('GroundedFragments',grounded))
  self.assertFalse(valid('GroundedFragment',dict(fragment,actual_digest='bad')))
 def test_windows(self):
  self.assertTrue(valid('ExtractionWindows',windows))
  self.assertFalse(valid('ExtractionWindow',dict(window,start=-1)))
 def test_proposals(self):
  self.assertTrue(valid('RawProposals',raw))
  self.assertFalse(valid('RawProposal',dict(proposal,quote='')))
 def test_span(self):
  self.assertTrue(valid('SpanCheckedProposals',spans))
  self.assertFalse(valid('SpanCheckedProposal',dict(checked,locator='')))
 def test_classified(self):
  self.assertTrue(valid('ClassifiedClaims',classified))
  self.assertFalse(valid('ClassifiedClaim',dict(classified['claims'][0],status='VERIFIED')))
 def test_scope(self):
  self.assertTrue(valid('ScopedClaims',scoped))
  self.assertFalse(valid('ScopedClaimCandidate',dict(claim,acl_scope=[])))
  self.assertFalse(valid('ScopedClaimCandidate',dict(claim,evidence=[dict(evidence,verification_status='VERIFIED')])))
 def test_result(self):
  self.assertTrue(valid('CMP05Result',dict(ok=True,value=[claim])))
  self.assertFalse(valid('CMP05Result',dict(ok=True,value=[dict(claim,status='VERIFIED')])))
