"""Structural audit contract checks, not storage/security qualification."""
import unittest,json
from pathlib import Path
from jsonschema import Draft202012Validator
P=Path(__file__).resolve().parents[2]/'docs/architecture/contracts'
B=json.loads((P/'cmp17-blocks.schema.json').read_text())
C=json.loads((P/'alina-core-draft.schema.json').read_text())
R=json.loads((P/'cmp17-block-ports.json').read_text())
defs={**C['$defs'],**json.loads(json.dumps(B['$defs']).replace('./alina-core-draft.schema.json#/$defs/','#/$defs/'))}
def valid(n,x): return Draft202012Validator({'$ref':'#/$defs/'+n,'$defs':defs},format_checker=Draft202012Validator.FORMAT_CHECKER).is_valid(x)
ctx=dict(principal_id='p',tenant_id='t',purpose='audit',policy_revision='r',revocation_epoch=1,trace_id='trace')
event=dict(event_id='e',event_type='DECIDE',object_ref='opaque',trace_id='trace',tenant_id='t',outcome='DENY',policy_revision='r',revocation_epoch=1)
auth=dict(request=dict(ctx=ctx,event=event),producer_handle='p',authorization_handle='h')
san=dict(authorized=auth,event=event,metadata_profile='v')
uniq=dict(sanitized=san,event_digest='a'*64,partition='p',digest_profile='JCS')
receipt=dict(event_id='e',audit_id='a',event_sha256='a'*64,recorded_at='2026-12-09T12:00:00Z',trace_id='trace')
record=dict(unique=uniq,receipt=receipt,sequence=1,commit_handle='h')
checked=dict(record=record,previous_digest='0'*64,chain_digest='b'*64,checkpoint_ref='c',integrity_status='VERIFIED')
metrics=dict(event_type='DECIDE',outcome='DENY',duration_ms=10,projection_revision='v')
ret=dict(ctx=ctx,record=checked,retention_policy_ref='r',authorization_handle='h')
class CMP17Contracts(unittest.TestCase):
 def test_registry(self):
  Draft202012Validator.check_schema(B)
  self.assertFalse(set(B['$defs']) & set(C['$defs']))
  self.assertEqual([x['id'] for x in R['blocks']],[f'17.{i:02}' for i in range(1,9)])
  for b in R['blocks']:
   for k in ('input','output','error'): self.assertIn(b[k],defs)
 def test_admission(self):
  self.assertTrue(valid('AuthorizedAuditEvent',auth))
  self.assertFalse(valid('AuthorizedAuditEvent',dict(auth,producer_handle='')))
 def test_metadata(self):
  self.assertTrue(valid('SanitizedAuditEvent',san))
  self.assertFalse(valid('SanitizedAuditEvent',dict(san,event=dict(event,secret='x'))))
 def test_digest(self):
  self.assertTrue(valid('UniqueAuditEvent',uniq))
  self.assertFalse(valid('UniqueAuditEvent',dict(uniq,event_digest='bad')))
 def test_durable(self):
  self.assertTrue(valid('DurableAuditRecord',record))
  self.assertFalse(valid('DurableAuditRecord',dict(record,sequence=0)))
  self.assertFalse(valid('DurableAuditRecord',dict(record,receipt=dict(receipt,recorded_at='bad'))))
 def test_integrity(self):
  self.assertTrue(valid('IntegrityCheckedRecord',checked))
  self.assertFalse(valid('IntegrityCheckedRecord',dict(checked,checkpoint_ref='')))
 def test_telemetry(self):
  self.assertTrue(valid('TelemetryProjection',metrics))
  self.assertFalse(valid('TelemetryProjection',dict(metrics,trace_id='trace')))
 def test_retention(self):
  self.assertTrue(valid('AuditRetentionRequest',ret))
  result=dict(record=checked,retention_policy_ref='r',hold=True,access_receipt='a')
  self.assertTrue(valid('RetentionCheckedAudit',result))
  self.assertFalse(valid('RetentionCheckedAudit',dict(result,hold='true')))
 def test_release(self):
  self.assertTrue(valid('AuditReleaseInput',dict(record=record,authorization_handle='h')))
  self.assertTrue(valid('CMP17Result',dict(ok=True,value=receipt)))
  self.assertFalse(valid('CMP17Result',dict(ok=True,value=dict(receipt,event_sha256='bad'))))
