"""Structural checks only; independence and argument truth are not inferred."""
import unittest,json
from pathlib import Path
from jsonschema import Draft202012Validator
P=Path(__file__).resolve().parents[2]/'docs/architecture/contracts'
B=json.loads((P/'cmp20-blocks.schema.json').read_text())
C=json.loads((P/'alina-core-draft.schema.json').read_text())
R=json.loads((P/'cmp20-block-ports.json').read_text())
defs={**C['$defs'],**json.loads(json.dumps(B['$defs']).replace('./alina-core-draft.schema.json#/$defs/','#/$defs/'))}
def valid(n,x): return Draft202012Validator({'$ref':'#/$defs/'+n,'$defs':defs}).is_valid(x)
ctx=dict(principal_id='p',tenant_id='t',purpose='experiment',policy_revision='r',revocation_epoch=1,trace_id='trace')
ev=dict(claim_id='c',source_id='s',edition_id='e',locator='p1',fragment_sha256='a'*64)
mandate=dict(expert_id='x',mandate_id='m',independence_group='g',purpose='experiment',expires_at='2026-12-10T00:00:00Z',conflict_declared=False)
other=dict(mandate,expert_id='y',mandate_id='n',independence_group='h')
auth=dict(request=dict(ctx=ctx,experiment_id='ex',hypothesis_ids=['h'],context_sha256='a'*64,evidence=[ev],mandates=[mandate,other],author_id='p'),authorization_handle='h')
snapshot=dict(authorized=auth,hypotheses=[dict(hypothesis_id='h',revision='v',digest='a'*64)],context_sha256='a'*64,snapshot_handle='s')
assignment=dict(expert=mandate,hypothesis_id='h',assignment_handle='a',correlation_risk_ref='r')
assigned=dict(snapshot=snapshot,assignments=[assignment,dict(assignment,expert=other,assignment_handle='b')],independence_receipt='r')
op=dict(expert_id='x',hypothesis_id='h',stance='SUPPORT',evidence=[ev],opinion_sha256='b'*64,limitations='scope')
op2=dict(op,expert_id='y',stance='REFUTE')
sealed=dict(assigned=assigned,opinions=[op,op2],seal_receipt='r')
assessment=dict(opinion=op,warrant_ref='w',counterargument_ref='c',review_receipt='r')
verified=dict(sealed=sealed,assessments=[assessment,dict(assessment,opinion=op2)])
summary=dict(hypothesis_id='h',support=1,refute=1,unknown=0,missing=0,dissent_refs=['d'])
synthesis=dict(verified=verified,summaries=[summary])
review=dict(synthesis=synthesis,candidate_sha256='c'*64,review_receipt='r',review_status='ACCEPTED')
result=dict(experiment_id='ex',context_sha256='a'*64,opinions=[op,op2],candidate_sha256='c'*64,status='CANDIDATE')
class CMP20Contracts(unittest.TestCase):
 def test_registry(self):
  Draft202012Validator.check_schema(B)
  self.assertFalse(set(B['$defs']) & set(C['$defs']))
  self.assertEqual([x['id'] for x in R['blocks']],[f'20.{i:02}' for i in range(1,9)])
  for b in R['blocks']:
   for k in ('input','output','error'): self.assertIn(b[k],defs)
 def test_admit(self):
  self.assertTrue(valid('AuthorizedExperiment',auth))
  self.assertFalse(valid('AuthorizedExperiment',dict(auth,authorization_handle='')))
 def test_snapshot(self):
  self.assertTrue(valid('FrozenExperimentContext',snapshot))
  self.assertFalse(valid('FrozenExperimentContext',dict(snapshot,hypotheses=[])))
 def test_assignment(self):
  self.assertTrue(valid('IndependentAssignments',assigned))
  self.assertFalse(valid('IndependentAssignments',dict(assigned,assignments=[assignment])))
 def test_seal(self):
  self.assertTrue(valid('SealedExpertOpinions',sealed))
  self.assertFalse(valid('SealedExpertOpinions',dict(sealed,seal_receipt='')))
 def test_arguments(self):
  self.assertTrue(valid('VerifiedExpertOpinions',verified))
  self.assertFalse(valid('ArgumentAssessment',dict(assessment,warrant_ref='')))
 def test_synthesis(self):
  self.assertTrue(valid('ExpertSynthesis',synthesis))
  self.assertFalse(valid('HypothesisStanceSummary',dict(summary,unknown=-1)))
 def test_review(self):
  self.assertTrue(valid('ReviewedExpertCandidate',review))
  self.assertFalse(valid('ReviewedExpertCandidate',dict(review,candidate_sha256='bad')))
 def test_release(self):
  self.assertTrue(valid('CMP20Result',dict(ok=True,value=result)))
  self.assertFalse(valid('CMP20Result',dict(ok=True,value=dict(result,status='QUALIFIED'))))
