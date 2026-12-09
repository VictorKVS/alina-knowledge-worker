"""Structural tests, not actual agent execution or policy enforcement."""
import unittest
import json
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
P=Path(__file__).resolve().parents[2]/'docs/architecture/contracts'
B=json.loads((P/'cmp10-blocks.schema.json').read_text())
C=json.loads((P/'alina-core-draft.schema.json').read_text())
R=json.loads((P/'cmp10-block-ports.json').read_text())
defs={**C['$defs'],**json.loads(json.dumps(B['$defs']).replace('./alina-core-draft.schema.json#/$defs/','#/$defs/'))}
def valid(n,x): return Draft202012Validator({'$ref':'#/$defs/'+n,'$defs':defs},format_checker=FormatChecker()).is_valid(x)
ctx=dict(principal_id='p',tenant_id='t',purpose='research',policy_revision='r',revocation_epoch=1,trace_id='trace')
source=dict(source_id='s',edition_id='e',sha256='a'*64,classification='internal',policy_revision='r')
kb=dict(kb_id='k',tenant_id='t',version='v',manifest_sha256='a'*64,policy_revision='r',status='PUBLISHED',revocation_epoch=1,review_receipt_id='a',source_versions=[source])
prompt=dict(prompt_id='p',version='v',sha256='a'*64,status='APPROVED',output_schema_ref='s',tool_policy_ref='t')
rag=dict(profile_id='r',version='v',kb_id='k',kb_version='v',retrieval_mode='VECTOR',max_hops=0,top_k=5,max_context_tokens=100,policy_revision='r',status='APPROVED')
manifest=dict(agent_id='a',kb_version=kb,prompt_version=prompt,rag_profile_version=rag,model_revision='m',policy_revision='r',evaluation_receipt_id='e',manifest_sha256='a'*64,status='APPROVED')
budget=dict(top_k=5,max_hops=0,max_context_tokens=100,timeout_ms=1000)
binding=dict(agent_id='a',principal_id='p',tenant_id='t',kb_id='k',kb_version='v',permitted_scope=['s'],purpose='research',expires_at='2026-12-09T15:00:00Z',policy_revision='r')
auth=dict(request=dict(ctx=ctx,task='query',config=manifest,budget=budget,memory=[]),binding=binding,authorization_handle='cap',deadline_handle='d')
pinned=dict(authorized=auth,manifest=manifest,dependency_snapshot_handle='h',tool_allowlist=['retrieval'])
memory=dict(pinned=pinned,memory=[],memory_handle='h',memory_tokens=0)
counters=dict(steps=1,tool_calls=0,retry_count=0)
run=dict(memory=memory,run_id='run',state='EXECUTABLE',counters=counters,workflow_revision='r')
context=dict(plan_id='p',evidence=[],paths=[],context_tokens=0,policy_revision='r',revocation_epoch=1,status='NO_EVIDENCE')
retrieved=dict(run=run,evidence_context=context,operation_key='k',argument_digest='a'*64,counters=dict(counters,tool_calls=1))
bounded=dict(retrieved=retrieved,prompt_handle='h',template_sha256='a'*64,input_tokens=10,max_output_tokens=20)
proposals=dict(prompt=bounded,proposal_handle='p',output_tokens=5,stop_reason='COMPLETE')
claim=dict(claim_id='c',kind='UNKNOWN',statement='unknown',evidence=[])
draft=dict(proposals=proposals,claims=[claim],review_required=True)
review=dict(draft=draft,status='REVIEW_REQUIRED',reason_code='UNKNOWN',cancelled=False,revocation_epoch=1,counters=dict(counters,tool_calls=1))
report=dict(run_id='run',config_sha256='a'*64,trace_id='trace',policy_revision='r',revocation_epoch=1,claims=[claim],status='REVIEW_REQUIRED',audit_id='a',tool_calls=1,retry_count=0)
class CMP10Contracts(unittest.TestCase):
 def test_registry(self):
  Draft202012Validator.check_schema(B)
  self.assertFalse(set(B['$defs']) & set(C['$defs']))
  self.assertEqual([x['id'] for x in R['blocks']],[f'10.{i:02}' for i in range(1,11)])
  for b in R['blocks']:
   for k in ('input','output','error'): self.assertIn(b[k],defs)
 def test_admit(self):
  self.assertTrue(valid('AuthorizedRun',auth))
  self.assertFalse(valid('AuthorizedRun',dict(auth,authorization_handle='')))
 def test_manifest(self):
  self.assertTrue(valid('PinnedRun',pinned))
  self.assertFalse(valid('ApprovedRunManifest',dict(manifest,status='CANDIDATE')))
  self.assertFalse(valid('ApprovedRunManifest',dict(manifest,rag_profile_version={k:v for k,v in rag.items() if k!='status'})))
 def test_memory(self):
  self.assertTrue(valid('ScopedMemory',memory))
  self.assertFalse(valid('ScopedMemory',dict(memory,memory_tokens=-1)))
 def test_run(self):
  self.assertTrue(valid('ExecutableRun',run))
  self.assertFalse(valid('RunCounters',dict(counters,tool_calls=11)))
  self.assertFalse(valid('RunCounters',dict(counters,retry_count=3)))
 def test_tools(self):
  self.assertTrue(valid('RetrievedContext',retrieved))
  self.assertFalse(valid('RetrievedContext',dict(retrieved,operation_key='')))
 def test_prompt(self):
  self.assertTrue(valid('BoundedPrompt',bounded))
  self.assertFalse(valid('BoundedPrompt',dict(bounded,max_output_tokens=0)))
 def test_inference(self):
  self.assertTrue(valid('DraftProposals',proposals))
  self.assertFalse(valid('DraftProposals',dict(proposals,stop_reason='PUBLISHED')))
 def test_draft(self):
  self.assertTrue(valid('ValidatedDraft',draft))
  self.assertFalse(valid('ValidatedDraft',dict(draft,claims=[dict(claim,kind='OBSERVATION')])))
 def test_review(self):
  self.assertTrue(valid('ReviewDisposition',review))
  self.assertFalse(valid('ReviewDisposition',dict(review,cancelled=True,status='READY_DRAFT')))
 def test_result(self):
  self.assertTrue(valid('CMP10Result',dict(ok=True,value=report)))
  self.assertFalse(valid('CMP10Result',dict(ok=True,value=dict(report,status='PUBLISHED'))))
