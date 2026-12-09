"""Structural tests, not actual prompt safety or evaluation."""
import unittest
import json
from pathlib import Path
from jsonschema import Draft202012Validator
P=Path(__file__).resolve().parents[2]/'docs/architecture/contracts'
B=json.loads((P/'cmp11-blocks.schema.json').read_text())
C=json.loads((P/'alina-core-draft.schema.json').read_text())
R=json.loads((P/'cmp11-block-ports.json').read_text())
defs={**C['$defs'],**json.loads(json.dumps(B['$defs']).replace('./alina-core-draft.schema.json#/$defs/','#/$defs/'))}
def valid(n,x): return Draft202012Validator({'$ref':'#/$defs/'+n,'$defs':defs}).is_valid(x)
ctx=dict(principal_id='p',tenant_id='t',purpose='research',policy_revision='r',revocation_epoch=1,trace_id='trace')
kb=dict(kb_id='k',tenant_id='t',version='v',manifest_sha256='a'*64,policy_revision='r',status='APPROVED',revocation_epoch=1)
auth=dict(request=dict(ctx=ctx,requirement_id='r',kb=kb),requirement_revision='r',requirement_digest='a'*64,authorization_handle='cap',profile_revision='r')
candidate=dict(authorized=auth,base_template_ref='b',template_ast_handle='h',template_digest='a'*64)
slot=dict(name='q',slot_type='STRING',source_role='TASK',max_length=100)
typed=dict(candidate=candidate,slots=[slot],grammar_revision='r')
bound=dict(typed=typed,output_schema_ref='s',tool_policy_ref='p',schema_digest='a'*64,policy_digest='b'*64,allowed_tools=['retrieval'])
checked=dict(bound=bound,security_profile_revision='r',fixture_ids=['f'],security_receipt='r',result='PASS')
budget=dict(checked=checked,model_revision='m',tokenizer_digest='a'*64,model_window=100,system_tokens=10,task_max=10,context_max=10,output_reserve=10,overhead_tokens=2)
selected=dict(budgeted=budget,candidate_id='c',dev_split_digest='a'*64,experiment_receipt='r',selection_rule_revision='r')
editor=dict(selected=selected,candidate_digest='a'*64,revision_token='r',preview_fixture_id='f',validation_errors=[])
prompt=dict(prompt_id='p',version='v',sha256='a'*64,status='CANDIDATE',output_schema_ref='s',tool_policy_ref='p')
class CMP11Contracts(unittest.TestCase):
 def test_registry(self):
  Draft202012Validator.check_schema(B)
  self.assertFalse(set(B['$defs']) & set(C['$defs']))
  self.assertEqual([x['id'] for x in R['blocks']],[f'11.{i:02}' for i in range(1,10)])
  for b in R['blocks']:
   for k in ('input','output','error'): self.assertIn(b[k],defs)
 def test_admit(self):
  self.assertTrue(valid('AuthorizedRequirement',auth))
  self.assertFalse(valid('AuthorizedRequirement',dict(auth,requirement_digest='bad')))
 def test_template(self):
  self.assertTrue(valid('TemplateCandidate',candidate))
  self.assertFalse(valid('TemplateCandidate',dict(candidate,template_ast_handle='')))
 def test_slots(self):
  self.assertTrue(valid('TypedTemplate',typed))
  self.assertFalse(valid('PromptSlot',dict(slot,source_role='SYSTEM')))
 def test_contract(self):
  self.assertTrue(valid('ContractBoundTemplate',bound))
  self.assertFalse(valid('ContractBoundTemplate',dict(bound,allowed_tools=['x','x'])))
 def test_security(self):
  self.assertTrue(valid('SecurityCheckedTemplate',checked))
  self.assertFalse(valid('SecurityCheckedTemplate',dict(checked,result='UNKNOWN')))
 def test_budget(self):
  self.assertTrue(valid('BudgetedTemplate',budget))
  self.assertFalse(valid('BudgetedTemplate',dict(budget,output_reserve=0)))
 def test_selection(self):
  self.assertTrue(valid('SelectedCandidate',selected))
  self.assertFalse(valid('SelectedCandidate',dict(selected,dev_split_digest='bad')))
 def test_editor(self):
  self.assertTrue(valid('EditorCheckedCandidate',editor))
  self.assertFalse(valid('EditorCheckedCandidate',dict(editor,validation_errors=['bad'])))
 def test_result(self):
  self.assertTrue(valid('CandidatePromptResult',dict(ok=True,value=prompt)))
  self.assertFalse(valid('CandidatePromptResult',dict(ok=True,value=dict(prompt,status='APPROVED'))))
