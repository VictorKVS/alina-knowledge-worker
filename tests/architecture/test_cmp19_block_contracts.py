"""Structural checks only, not competency qualification."""
import unittest,json
from pathlib import Path
from jsonschema import Draft202012Validator
P=Path(__file__).resolve().parents[2]/'docs/architecture/contracts'
B=json.loads((P/'cmp19-blocks.schema.json').read_text())
C=json.loads((P/'alina-core-draft.schema.json').read_text())
R=json.loads((P/'cmp19-block-ports.json').read_text())
defs={**C['$defs'],**json.loads(json.dumps(B['$defs']).replace('./alina-core-draft.schema.json#/$defs/','#/$defs/'))}
def valid(n,x): return Draft202012Validator({'$ref':'#/$defs/'+n,'$defs':defs}).is_valid(x)
ctx=dict(principal_id='p',tenant_id='t',purpose='profile',policy_revision='r',revocation_epoch=1,trace_id='trace')
source=dict(source_id='s',edition_id='e',sha256='a'*64,classification='internal',policy_revision='r')
method=dict(method_id='m',version='v',competency_id='c',source=dict(source=source,locator='p1',license_ref='l'),limitations='scope',method_sha256='a'*64)
auth=dict(request=dict(ctx=ctx,profile_id='p',version='v',role='analyst',required_competency_ids=['c'],methods=[method],author_id='a'),authorization_handle='h',catalog_revision='v')
matrix=dict(authorized=auth,levels=[dict(competency_id='c',level_id='l',observable_criteria='task')])
verified=dict(matrix=matrix,methods=[method],source_receipt='r')
body=dict(verified=verified,ordered_methods=[method])
coverage=dict(body=body,covered_ids=['c'],missing_ids=[])
task=dict(competency_id='c',training_task_ref='t',hidden_evaluation_ref='e',rubric_ref='r',evidence_spec_ref='s')
blueprint=dict(coverage=coverage,tasks=[task],split_sha256='b'*64)
review=dict(blueprint=blueprint,candidate_sha256='c'*64,review_receipt='r',review_status='ACCEPTED')
package=dict(profile_id='p',version='v',methods=[method],missing_competency_ids=[],candidate_sha256='c'*64,status='CANDIDATE')
class CMP19Contracts(unittest.TestCase):
 def test_registry(self):
  Draft202012Validator.check_schema(B)
  self.assertFalse(set(B['$defs']) & set(C['$defs']))
  self.assertEqual([x['id'] for x in R['blocks']],[f'19.{i:02}' for i in range(1,9)])
  for b in R['blocks']:
   for k in ('input','output','error'): self.assertIn(b[k],defs)
 def test_admit(self):
  self.assertTrue(valid('AuthorizedProfile',auth))
  self.assertFalse(valid('AuthorizedProfile',dict(auth,authorization_handle='')))
 def test_matrix(self):
  self.assertTrue(valid('FrozenCompetencyMatrix',matrix))
  self.assertFalse(valid('FrozenCompetencyMatrix',dict(matrix,levels=[])))
 def test_methods(self):
  self.assertTrue(valid('VerifiedMethods',verified))
  self.assertFalse(valid('VerifiedMethods',dict(verified,source_receipt='')))
 def test_body(self):
  self.assertTrue(valid('MethodCandidateBody',body))
  self.assertFalse(valid('MethodCandidateBody',dict(body,ordered_methods=[method,method])))
 def test_coverage(self):
  self.assertTrue(valid('ProfileCoverage',coverage))
  self.assertFalse(valid('ProfileCoverage',dict(coverage,covered_ids=['c','c'])))
 def test_blueprint(self):
  self.assertTrue(valid('ProfileEvaluationBlueprint',blueprint))
  self.assertFalse(valid('CompetencyTask',dict(task,hidden_evaluation_ref='')))
 def test_review(self):
  self.assertTrue(valid('ReviewedProfileCandidate',review))
  self.assertFalse(valid('ReviewedProfileCandidate',dict(review,review_status='QUALIFIED')))
 def test_release(self):
  self.assertTrue(valid('CMP19Result',dict(ok=True,value=package)))
  self.assertFalse(valid('CMP19Result',dict(ok=True,value=dict(package,status='QUALIFIED'))))
