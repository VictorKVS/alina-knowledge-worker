"""Structural tests, not actual independent qualification."""
import unittest
import json
from pathlib import Path
from jsonschema import Draft202012Validator
P=Path(__file__).resolve().parents[2]/'docs/architecture/contracts'
B=json.loads((P/'cmp13-blocks.schema.json').read_text())
C=json.loads((P/'alina-core-draft.schema.json').read_text())
R=json.loads((P/'cmp13-block-ports.json').read_text())
defs={**C['$defs'],**json.loads(json.dumps(B['$defs']).replace('./alina-core-draft.schema.json#/$defs/','#/$defs/'))}
def valid(n,x): return Draft202012Validator({'$ref':'#/$defs/'+n,'$defs':defs}).is_valid(x)
ctx=dict(principal_id='reviewer',tenant_id='t',purpose='research',policy_revision='r',revocation_epoch=1,trace_id='trace')
auth=dict(request=dict(ctx=ctx,candidate_sha256='a'*64,sealed_test_handle='h',criterion_sha256='b'*64),author_id='author',reviewer_id='reviewer',authorization_handle='cap')
candidate=dict(review=auth,candidate_handle='h',candidate_sha256='a'*64,dependency_digests=['b'*64],model_revision='m')
frozen=dict(candidate=candidate,test_handle='h',split_sha256='a'*64,criterion_sha256='b'*64,split_receipt='r',case_count=1)
case=dict(case_id='c',oracle_ref='o',outcome='PASS',artifact_digest='a'*64,duration_ms=1)
ledger=dict(frozen=frozen,cases=[case],ledger_digest='a'*64)
check=dict(claim_id='c',locator='p1',fragment_sha256='a'*64,support_label='SUPPORTED',gold_ref='g')
ground=dict(ledger=ledger,checks=[check])
metric=dict(metric_id='recall',value=1,sample_count=1,protocol_revision='r')
report=dict(ground=ground,metrics=[metric],judge_revision='r')
defects=dict(report=report,defects=[],critical_defects=0,security_complete=True)
decision=dict(ledger=defects,status='APPROVED',mandatory_pass=True,evidence_complete=True,critical_defects=0,reason_code='PASS',review_receipt='r')
receipt=dict(receipt_id='r',candidate_sha256='a'*64,author_id='author',reviewer_id='reviewer',split_sha256='a'*64,criterion_sha256='b'*64,policy_revision='r',status='APPROVED',critical_defects=0)
class CMP13Contracts(unittest.TestCase):
 def test_registry(self):
  Draft202012Validator.check_schema(B)
  self.assertFalse(set(B['$defs']) & set(C['$defs']))
  self.assertEqual([x['id'] for x in R['blocks']],[f'13.{i:02}' for i in range(1,10)])
  for b in R['blocks']:
   for k in ('input','output','error'): self.assertIn(b[k],defs)
 def test_admit(self):
  self.assertTrue(valid('AuthorizedReview',auth))
  self.assertFalse(valid('AuthorizedReview',dict(auth,reviewer_id='')))
 def test_candidate(self):
  self.assertTrue(valid('PinnedCandidate',candidate))
  self.assertFalse(valid('PinnedCandidate',dict(candidate,candidate_sha256='bad')))
 def test_test(self):
  self.assertTrue(valid('FrozenQualification',frozen))
  self.assertFalse(valid('FrozenQualification',dict(frozen,case_count=0)))
 def test_ledger(self):
  self.assertTrue(valid('TestLedger',ledger))
  self.assertFalse(valid('QualificationCase',dict(case,artifact_digest=None)))
 def test_ground(self):
  self.assertTrue(valid('GroundAssessment',ground))
  self.assertFalse(valid('GroundCheck',dict(check,support_label='VERIFIED')))
 def test_metric(self):
  self.assertTrue(valid('MetricReport',report))
  self.assertFalse(valid('QualificationMetric',dict(metric,sample_count=-1)))
 def test_defect(self):
  self.assertTrue(valid('DefectLedger',defects))
  self.assertFalse(valid('DefectLedger',dict(defects,critical_defects=-1)))
 def test_decision(self):
  self.assertTrue(valid('QualificationReviewDecision',decision))
  self.assertFalse(valid('QualificationReviewDecision',dict(decision,mandatory_pass=False)))
  self.assertFalse(valid('QualificationReviewDecision',dict(decision,ledger=dict(defects,security_complete=False))))
  self.assertFalse(valid('QualificationReviewDecision',dict(decision,critical_defects=1)))
 def test_result(self):
  self.assertTrue(valid('CMP13Result',dict(ok=True,value=receipt)))
  self.assertFalse(valid('CMP13Result',dict(ok=True,value=dict(receipt,critical_defects=1))))
