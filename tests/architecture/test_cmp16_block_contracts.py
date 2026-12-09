"""Structural checks only; runtime authorization is not tested."""
import json
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator
P=Path(__file__).resolve().parents[2]/'docs/architecture/contracts'
B=json.loads((P/'cmp16-blocks.schema.json').read_text())
C=json.loads((P/'alina-core-draft.schema.json').read_text())
R=json.loads((P/'cmp16-block-ports.json').read_text())
defs={**C['$defs'],**json.loads(json.dumps(B['$defs']).replace('./alina-core-draft.schema.json#/$defs/','#/$defs/'))}
def valid(n,x): return Draft202012Validator({'$ref':'#/$defs/'+n,'$defs':defs}).is_valid(x)
ctx=dict(principal_id='p',tenant_id='t',purpose='research',policy_revision='r',revocation_epoch=1,trace_id='trace')
body=dict(principal_id='p',tenant_id='t',kb_id='k',kb_version='v',query='question',purpose='research',trace_id='trace')
env=dict(ctx=ctx,body=body,service_identity_handle='h')
binding=dict(agent_id='a',principal_id='p',tenant_id='t',kb_id='k',kb_version='v',permitted_scope=['s'],purpose='research',expires_at='2026-12-10T00:00:00Z',policy_revision='r')
auth=dict(request=dict(ctx=ctx,binding=binding,query='question'),authorization_handle='h',binding_digest='a'*64)
source=dict(source_id='s',edition_id='e',sha256='a'*64,classification='internal',policy_revision='r')
kb=dict(kb_id='k',tenant_id='t',version='v',manifest_sha256='a'*64,policy_revision='r',status='PUBLISHED',revocation_epoch=1,review_receipt_id='a',source_versions=[source])
bound=dict(authorized=auth,kb=kb,effective_scope=['s'])
budget=dict(top_k=5,max_hops=0,max_context_tokens=100,timeout_ms=1000)
bounded=dict(bound=bound,budget=budget,deadline_handle='d',scope_handle='h')
plan=dict(plan_id='p',kb=kb,query_sha256='a'*64,mode='VECTOR',budget=budget,policy_revision='r',revocation_epoch=1,scope=['s'])
planned=dict(bounded=bounded,plan=plan)
context=dict(plan_id='p',evidence=[],paths=[],context_tokens=0,policy_revision='r',revocation_epoch=1,status='NO_EVIDENCE')
retrieved=dict(planned=planned,context=context)
response=dict(trace_id='trace',status='NO_EVIDENCE',evidence=[],policy_revision='r',kb_version='v')
scoped=dict(retrieved=retrieved,response=response,response_digest='b'*64)
audit=dict(event_id='e',audit_id='a',event_sha256='b'*64,recorded_at='2026-12-09T12:00:00Z',trace_id='trace')
receipt=dict(binding_digest='a'*64,response_digest='b'*64,epoch=1,audit=audit,receipt_id='r')
class CMP16Contracts(unittest.TestCase):
 def test_registry(self):
  Draft202012Validator.check_schema(B)
  self.assertFalse(set(B['$defs']) & set(C['$defs']))
  self.assertEqual([x['id'] for x in R['blocks']],[f'16.{i:02}' for i in range(1,9)])
  for b in R['blocks']:
   for k in ('input','output','error'): self.assertIn(b[k],defs)
 def test_transport(self):
  self.assertTrue(valid('KnowledgeTransportAdmission',dict(body=body,transport_handle='h')))
  self.assertTrue(valid('AuthenticatedEnvelope',env))
  self.assertFalse(valid('AuthenticatedEnvelope',dict(env,body=dict(body,query='x'*16385))))
 def test_binding(self):
  self.assertTrue(valid('AuthorizedAgentQuery',auth))
  self.assertFalse(valid('AuthorizedAgentQuery',dict(auth,binding_digest='bad')))
 def test_exact_kb(self):
  self.assertTrue(valid('BoundKnowledgeQuery',bound))
  self.assertFalse(valid('BoundKnowledgeQuery',dict(bound,kb=dict(kb,status='APPROVED'))))
  self.assertFalse(valid('BoundKnowledgeQuery',dict(bound,effective_scope=[])))
 def test_budget(self):
  self.assertTrue(valid('BoundedQuery',bounded))
  self.assertFalse(valid('BoundedQuery',dict(bounded,budget=dict(budget,top_k=11))))
 def test_plan(self):
  self.assertTrue(valid('BoundPlan',planned))
  self.assertFalse(valid('BoundPlan',dict(planned,plan=dict(plan,scope=[]))))
 def test_retrieval(self):
  self.assertTrue(valid('RetrievedEvidence',retrieved))
  self.assertFalse(valid('RetrievedEvidence',dict(retrieved,context=dict(context,status='FOUND'))))
 def test_response(self):
  self.assertTrue(valid('ScopedResponse',scoped))
  self.assertFalse(valid('ScopedResponse',dict(scoped,response=dict(response,paths=[]))))
  self.assertFalse(valid('ScopedResponse',dict(scoped,response=dict(response,status='FOUND'))))
 def test_release(self):
  self.assertTrue(valid('KnowledgeRelease',dict(result=dict(ok=True,value=response),receipt=receipt)))
  self.assertFalse(valid('KnowledgeRelease',dict(result=dict(ok=True,value=response),receipt=dict(receipt,epoch=-1))))
  self.assertFalse(valid('KnowledgeRelease',dict(result=dict(ok=False,error=dict(code='DENIED',trace_id='trace')),receipt=receipt)))
