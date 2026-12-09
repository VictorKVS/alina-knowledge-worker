"""CMP-02 structural DTO tests; not authorization execution."""
import json
import unittest
from pathlib import Path
from jsonschema import Draft202012Validator
P=Path(__file__).resolve().parents[2]/'docs/architecture/contracts'
B=json.loads((P/'cmp02-blocks.schema.json').read_text())
C=json.loads((P/'alina-core-draft.schema.json').read_text())
R=json.loads((P/'cmp02-block-ports.json').read_text())
defs={**C['$defs'],**json.loads(json.dumps(B['$defs']).replace('./alina-core-draft.schema.json#/$defs/','#/$defs/'))}
def valid(n,x): return Draft202012Validator({'$ref':'#/$defs/'+n,'$defs':defs}).is_valid(x)
ctx=dict(principal_id='p',tenant_id='t',purpose='research',policy_revision='r',revocation_epoch=1,trace_id='trace')
req=dict(ctx=ctx,resource_id='x',action='QUERY')
identity=dict(request=req,session_id='s',identity_revision='i')
subject=dict(identity=identity,roles=['reader'],role_revision='r')
snapshot=dict(subject=subject,subject_attrs={},resource_attrs={},lineage_refs=['x'],snapshot_revision='r')
rule=dict(snapshot=snapshot,matched_rules=['r'],policy_revision='r',decision='ALLOW',effective_scope=['x'])
scoped=dict(rule=rule,source_versions=['x'],lineage_complete=True,decision='ALLOW',effective_scope=['x'])
fresh=dict(scoped=scoped,policy_revision='r',revocation_epoch=1,decision='ALLOW',effective_scope=['x'])
candidate=dict(fresh=fresh,reason_code='MATCH',decision='ALLOW',effective_scope=['x'])
class CMP02Contracts(unittest.TestCase):
 def test_registry(self):
  Draft202012Validator.check_schema(B)
  self.assertFalse(set(B['$defs']) & set(C['$defs']))
  self.assertEqual([x['id'] for x in R['blocks']],[f'02.{i:02}' for i in range(1,9)])
  for b in R['blocks']:
   for k in ('input','output','error'): self.assertIn(b[k],defs)
 def test_identity(self):
  self.assertTrue(valid('IdentityCheckInput',dict(request=req,credential_handle='h')))
  self.assertFalse(valid('VerifiedIdentity',dict(identity,credential='secret')))
 def test_roles(self):
  self.assertTrue(valid('SubjectScope',subject))
  self.assertFalse(valid('SubjectScope',dict(subject,roles=['r','r'])))
 def test_attributes(self):
  self.assertTrue(valid('AttributeSnapshot',snapshot))
  self.assertFalse(valid('AttributeSnapshot',dict(snapshot,subject_attrs={'role':{'raw':'secret'}})))
 def test_rules(self):
  self.assertTrue(valid('RuleOutcome',rule))
  self.assertFalse(valid('RuleOutcome',dict(rule,decision='DENY')))
  self.assertFalse(valid('RuleOutcome',dict(rule,effective_scope=[])))
 def test_lineage(self):
  self.assertTrue(valid('ScopedOutcome',scoped))
  self.assertFalse(valid('ScopedOutcome',dict(scoped,lineage_complete=False)))
 def test_epoch(self):
  self.assertTrue(valid('FreshOutcome',fresh))
  self.assertFalse(valid('FreshOutcome',dict(fresh,revocation_epoch=-1)))
 def test_candidate(self):
  self.assertTrue(valid('DecisionCandidate',candidate))
  self.assertFalse(valid('DecisionCandidate',dict(candidate,audit_id='fake')))
 def test_audit(self):
  self.assertTrue(valid('AuditDecisionInput',candidate))
  self.assertTrue(valid('AuditDecisionInput',dict(error=dict(code='DENIED',trace_id='trace'),stage='02.01')))
  self.assertFalse(valid('AuditDecisionInput',dict(error=dict(code='ALLOW',trace_id='trace'),stage='02.01')))
