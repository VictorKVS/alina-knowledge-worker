"""Structural tests, not actual RAG experiments or qualification."""
import unittest
import json
from pathlib import Path
from jsonschema import Draft202012Validator
P=Path(__file__).resolve().parents[2]/'docs/architecture/contracts'
B=json.loads((P/'cmp12-blocks.schema.json').read_text())
C=json.loads((P/'alina-core-draft.schema.json').read_text())
R=json.loads((P/'cmp12-block-ports.json').read_text())
defs={**C['$defs'],**json.loads(json.dumps(B['$defs']).replace('./alina-core-draft.schema.json#/$defs/','#/$defs/'))}
def valid(n,x): return Draft202012Validator({'$ref':'#/$defs/'+n,'$defs':defs}).is_valid(x)
ctx=dict(principal_id='p',tenant_id='t',purpose='research',policy_revision='r',revocation_epoch=1,trace_id='trace')
kb=dict(kb_id='k',tenant_id='t',version='v',manifest_sha256='a'*64,policy_revision='r',status='APPROVED',revocation_epoch=1)
auth=dict(request=dict(ctx=ctx,requirement_id='r',kb=kb,dev_split_sha256='a'*64),requirement_revision='r',authorization_handle='cap',profile_revision='r')
dev=dict(authorized=auth,dev_handle='h',dev_split_sha256='a'*64,criterion_sha256='a'*64,split_receipt='r')
variant=dict(candidate_id='c',chunk_policy='r',encoder_revision='m',metric='COSINE',index_algorithm='EXACT')
space=dict(dev=dev,variants=[variant],candidate_limit=1)
budget=dict(top_k=5,max_hops=0,max_context_tokens=100,timeout_ms=1000)
pipeline=dict(variant=variant,retrieval_mode='VECTOR',reranker_ref=None,fusion_policy='none',pipeline_digest='a'*64,budget=budget)
feasible=dict(space=space,pipelines=[pipeline])
experiment=dict(feasible=feasible,experiment_id='e',hardware_profile='h',trial_count=1,deadline_handle='d')
trial=dict(trial_id='t',candidate_digest='a'*64,case_id='c',result_handle='h',status='COMPLETE',latency_ms=1,resource_usage_handle='h')
ledger=dict(experiment=experiment,trials=[trial])
score=dict(candidate_digest='a'*64,recall=.5,ndcg=.5,p95_ms=1,cost_record_handle='h',hard_pass=True)
scores=dict(ledger=ledger,scores=[score],metric_revision='r')
profile=dict(profile_id='p',version='v',kb_id='k',kb_version='v',retrieval_mode='VECTOR',max_hops=0,top_k=5,max_context_tokens=100,policy_revision='r',status='CANDIDATE')
selected=dict(scores=scores,profile=profile,candidate_digest='a'*64,pareto_front=['c'],selection_receipt='r')
class CMP12Contracts(unittest.TestCase):
 def test_registry(self):
  Draft202012Validator.check_schema(B)
  self.assertFalse(set(B['$defs']) & set(C['$defs']))
  self.assertEqual([x['id'] for x in R['blocks']],[f'12.{i:02}' for i in range(1,10)])
  for b in R['blocks']:
   for k in ('input','output','error'): self.assertIn(b[k],defs)
 def test_admit(self):
  self.assertTrue(valid('AuthorizedRagTask',auth))
  self.assertFalse(valid('AuthorizedRagTask',dict(auth,authorization_handle='')))
 def test_dev(self):
  self.assertTrue(valid('FrozenDev',dev))
  self.assertFalse(valid('FrozenDev',dict(dev,test_handle='secret')))
 def test_space(self):
  self.assertTrue(valid('CandidateSpace',space))
  self.assertFalse(valid('CandidateSpace',dict(space,candidate_limit=0)))
 def test_pipeline(self):
  self.assertTrue(valid('FeasiblePipelines',feasible))
  self.assertFalse(valid('RagPipeline',dict(pipeline,budget=dict(budget,top_k=11))))
 def test_experiment(self):
  self.assertTrue(valid('FrozenExperiment',experiment))
  self.assertFalse(valid('FrozenExperiment',dict(experiment,trial_count=0)))
 def test_trials(self):
  self.assertTrue(valid('TrialLedger',ledger))
  self.assertFalse(valid('RagTrial',dict(trial,latency_ms=-1)))
 def test_scores(self):
  self.assertTrue(valid('CandidateScores',scores))
  self.assertFalse(valid('RagCandidateScore',dict(score,recall=1.1)))
 def test_selection(self):
  self.assertTrue(valid('SelectedRagProfile',selected))
  self.assertFalse(valid('SelectedRagProfile',dict(selected,pareto_front=[])))
 def test_result(self):
  self.assertTrue(valid('CandidateRagResult',dict(ok=True,value=profile)))
  self.assertFalse(valid('CandidateRagResult',dict(ok=True,value=dict(profile,status='APPROVED'))))
  self.assertFalse(valid('CandidateRagResult',dict(ok=True,value=dict(profile,top_k=11))))
