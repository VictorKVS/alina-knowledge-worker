"""Structural tests, not runtime source integrity or authorization."""
import unittest
import json
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker
P=Path(__file__).resolve().parents[2]/'docs/architecture/contracts'
B=json.loads((P/'cmp03-blocks.schema.json').read_text())
C=json.loads((P/'alina-core-draft.schema.json').read_text())
R=json.loads((P/'cmp03-block-ports.json').read_text())
defs={**C['$defs'],**json.loads(json.dumps(B['$defs']).replace('./alina-core-draft.schema.json#/$defs/','#/$defs/'))}
def valid(n,x): return Draft202012Validator({'$ref':'#/$defs/'+n,'$defs':defs},format_checker=FormatChecker()).is_valid(x)
ctx=dict(principal_id='p',tenant_id='t',purpose='research',policy_revision='r',revocation_epoch=1,trace_id='trace')
h=dict(authorized_handle='h',delivery_key='k',expected_sha256='a'*64,size_bytes=1,media_type='text/plain')
req=dict(ctx=ctx,handle=h)
auth=dict(request=req,authorization_handle='cap',expires_at='2026-12-09T15:00:00Z')
stage=dict(authorized=auth,stage_id='s',source_revision='r',size_bytes=1)
blob=dict(stage=stage,actual_sha256='a'*64)
classified=dict(blob=blob,media_observed='text/plain',classification='internal',license_ref=None,scan_result='PASS',scan_revision='r')
source=dict(source_id='s',edition_id='e',sha256='a'*64,classification='internal',policy_revision='r')
passport=dict(classified=classified,source=source,origin_ref='origin')
stored=dict(passport=passport,object_id='o',write_receipt='w',deduplicated=False)
receipt=dict(source=source,tenant_id='t',intake_id='i',delivery_key='k',audit_id='a')
commit=dict(receipt=receipt,outbox_event_id='event',commit_receipt='c',ctx=ctx)
class CMP03Contracts(unittest.TestCase):
 def test_registry(self):
  Draft202012Validator.check_schema(B)
  self.assertFalse(set(B['$defs']) & set(C['$defs']))
  self.assertEqual([x['id'] for x in R['blocks']],[f'03.{i:02}' for i in range(1,9)])
  for b in R['blocks']:
   for k in ('input','output','error'): self.assertIn(b[k],defs)
 def test_authorize(self):
  self.assertTrue(valid('AuthorizedHandle',auth))
  self.assertFalse(valid('AuthorizedHandle',dict(auth,expires_at='invalid')))
 def test_stage(self):
  self.assertTrue(valid('StagedBytes',stage))
  self.assertFalse(valid('StagedBytes',dict(stage,size_bytes=10485761)))
 def test_digest(self):
  self.assertTrue(valid('VerifiedBlob',blob))
  self.assertFalse(valid('VerifiedBlob',dict(blob,actual_sha256='bad')))
 def test_classification(self):
  self.assertTrue(valid('ClassifiedBlob',classified))
  self.assertFalse(valid('ClassifiedBlob',dict(classified,scan_result='UNKNOWN')))
  self.assertFalse(valid('ClassifiedBlob',dict(classified,media_observed='application/zip')))
 def test_passport(self):
  self.assertTrue(valid('SourcePassportCandidate',passport))
  self.assertFalse(valid('SourcePassportCandidate',dict(passport,origin_ref='')))
 def test_storage(self):
  self.assertTrue(valid('StoredObjectRef',stored))
  self.assertFalse(valid('StoredObjectRef',dict(stored,write_receipt='')))
 def test_commit(self):
  self.assertTrue(valid('IntakeCommitOutcome',commit))
  self.assertFalse(valid('IntakeCommitOutcome',dict(commit,outbox_event_id='')))
 def test_release(self):
  self.assertTrue(valid('IntakeReleaseInput',commit))
  fail=dict(error=dict(code='BLOCKED',trace_id='trace'),stage='03.04',cleanup_ref=None)
  self.assertTrue(valid('IntakeReleaseInput',fail))
  self.assertFalse(valid('IntakeReleaseInput',dict(fail,receipt=receipt)))
