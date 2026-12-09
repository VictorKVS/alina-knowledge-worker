"""Structural checks only, not export security or delivery qualification."""
import unittest,json
from pathlib import Path
from jsonschema import Draft202012Validator
P=Path(__file__).resolve().parents[2]/'docs/architecture/contracts'
B=json.loads((P/'cmp22-blocks.schema.json').read_text())
C=json.loads((P/'alina-core-draft.schema.json').read_text())
R=json.loads((P/'cmp22-block-ports.json').read_text())
defs={**C['$defs'],**json.loads(json.dumps(B['$defs']).replace('./alina-core-draft.schema.json#/$defs/','#/$defs/'))}
def valid(n,x): return Draft202012Validator({'$ref':'#/$defs/'+n,'$defs':defs},format_checker=Draft202012Validator.FORMAT_CHECKER).is_valid(x)
ctx=dict(principal_id='p',tenant_id='t',purpose='export',policy_revision='r',revocation_epoch=1,trace_id='trace')
member=dict(artifact_id='a',sha256='a'*64,relative_path='docs/a.txt',size_bytes=3,license_ref='l',scope=['s'])
req=dict(ctx=ctx,package_id='p',manifest_sha256='b'*64,review_receipt_id='r',recipient_id='recipient',export_scope=['s'],expires_at='2026-12-10T00:00:00Z',members=[member])
auth=dict(request=req,authorization_handle='h',recipient_handle='r')
frozen=dict(authorized=auth,members=[member],closure_receipt='r')
projection=dict(frozen=frozen,members=[member],license_receipt='r',projection_sha256='b'*64)
safe=dict(projection=projection,path_policy_revision='v',path_receipt='r')
sealed=dict(safe=safe,manifest_sha256='b'*64,payload_sha256='c'*64,payload_handle='h',size_bytes=10)
signed=dict(sealed=sealed,signature_ref='s',review_receipt='r',verification_receipt='r')
delivery=dict(signed=signed,delivery_intent_id='i',delivery_receipt_id='d',acknowledged_at='2026-12-09T12:00:00Z',state='DELIVERED')
audit=dict(event_id='e',audit_id='a',event_sha256='d'*64,recorded_at='2026-12-09T12:00:00Z',trace_id='trace')
result=dict(package_id='p',manifest_sha256='b'*64,payload_sha256='c'*64,signature_ref='s',delivery_receipt_id='d',recipient_id='recipient',expires_at=req['expires_at'],status='DELIVERED')
class CMP22Contracts(unittest.TestCase):
 def test_registry(self):
  Draft202012Validator.check_schema(B)
  self.assertFalse(set(B['$defs']) & set(C['$defs']))
  self.assertEqual([x['id'] for x in R['blocks']],[f'22.{i:02}' for i in range(1,9)])
  for b in R['blocks']:
   for k in ('input','output','error'): self.assertIn(b[k],defs)
 def test_admit(self):
  self.assertTrue(valid('AuthorizedExport',auth))
  self.assertFalse(valid('AuthorizedExport',dict(auth,recipient_handle='')))
 def test_closure(self):
  self.assertTrue(valid('FrozenExportSet',frozen))
  self.assertFalse(valid('FrozenExportSet',dict(frozen,members=[])))
 def test_projection(self):
  self.assertTrue(valid('PermittedExportProjection',projection))
  self.assertFalse(valid('PermittedExportProjection',dict(projection,license_receipt='')))
 def test_paths(self):
  self.assertTrue(valid('SafeExportPaths',safe))
  self.assertFalse(valid('SafeExportPaths',dict(safe,path_receipt='')))
 def test_seal(self):
  self.assertTrue(valid('SealedExportPayload',sealed))
  self.assertFalse(valid('SealedExportPayload',dict(sealed,payload_sha256='bad')))
 def test_sign(self):
  self.assertTrue(valid('SignedExportPayload',signed))
  self.assertFalse(valid('SignedExportPayload',dict(signed,private_key='secret')))
 def test_delivery(self):
  self.assertTrue(valid('ConfirmedExportDelivery',delivery))
  self.assertFalse(valid('ConfirmedExportDelivery',dict(delivery,state='UNKNOWN')))
 def test_release(self):
  self.assertTrue(valid('ExportDeliveryAudit',dict(delivery=delivery,audit=audit,commit_handle='h')))
  self.assertTrue(valid('CMP22Result',dict(ok=True,value=result)))
  self.assertFalse(valid('CMP22Result',dict(ok=True,value=dict(result,status='PENDING'))))
