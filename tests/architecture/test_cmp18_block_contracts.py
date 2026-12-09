"""Structural provenance contracts; cryptographic and storage qualification excluded."""
import unittest,json
from pathlib import Path
from jsonschema import Draft202012Validator
P=Path(__file__).resolve().parents[2]/'docs/architecture/contracts'
B=json.loads((P/'cmp18-blocks.schema.json').read_text())
C=json.loads((P/'alina-core-draft.schema.json').read_text())
R=json.loads((P/'cmp18-block-ports.json').read_text())
defs={**C['$defs'],**json.loads(json.dumps(B['$defs']).replace('./alina-core-draft.schema.json#/$defs/','#/$defs/'))}
def valid(n,x): return Draft202012Validator({'$ref':'#/$defs/'+n,'$defs':defs}).is_valid(x)
ctx=dict(principal_id='p',tenant_id='t',purpose='attest',policy_revision='r',revocation_epoch=1,trace_id='trace')
auth=dict(request=dict(ctx=ctx,artifact_id='a',artifact_sha256='a'*64,build_revision='v'),authorization_handle='h')
artifact=dict(authorized=auth,artifact_version='v',object_handle='h',observed_sha256='a'*64,size_bytes=10)
dep=dict(entity_id='d',entity_revision='v',digest='b'*64)
edge=dict(derived_id='a',derived_revision='v',source_id='d',source_revision='v',activity_id='act',activity_revision='v',agent_id='ag',agent_revision='v')
graph=dict(artifact=artifact,dependencies=[dep],edges=[edge],graph_receipt='r')
verified=dict(graph=graph,sbom_sha256='c'*64,model_revision='m',license_ref='l',verification_receipt='r')
manifest=dict(artifact_id='a',artifact_sha256='a'*64,build_revision='v',dependencies_sha256='b'*64,sbom_sha256='c'*64,model_revision='m',license_ref='l',manifest_sha256='d'*64)
canonical=dict(verified=verified,manifest=manifest,canonical_handle='h',digest_profile='JCS')
signed=dict(canonical=canonical,signature_handle='s',key_id='k',algorithm='profile-defined',trust_profile='p',verification_receipt='r')
audit=dict(event_id='e',audit_id='a',event_sha256='d'*64,recorded_at='2026-12-09T12:00:00Z',trace_id='trace')
committed=dict(signed=signed,audit=audit,commit_handle='h',state='COMMITTED')
class CMP18Contracts(unittest.TestCase):
 def test_registry(self):
  Draft202012Validator.check_schema(B)
  self.assertFalse(set(B['$defs']) & set(C['$defs']))
  self.assertEqual([x['id'] for x in R['blocks']],[f'18.{i:02}' for i in range(1,9)])
  for b in R['blocks']:
   for k in ('input','output','error'): self.assertIn(b[k],defs)
 def test_mandate(self):
  self.assertTrue(valid('AuthorizedAttestation',auth))
  self.assertFalse(valid('AuthorizedAttestation',dict(auth,authorization_handle='')))
 def test_artifact(self):
  self.assertTrue(valid('PinnedArtifact',artifact))
  self.assertFalse(valid('PinnedArtifact',dict(artifact,size_bytes=-1)))
 def test_graph(self):
  self.assertTrue(valid('CompleteProvenanceGraph',graph))
  self.assertFalse(valid('CompleteProvenanceGraph',dict(graph,dependencies=[dep,dep])))
  self.assertFalse(valid('ProvenanceEdge',dict(edge,agent_revision='')))
 def test_dependencies(self):
  self.assertTrue(valid('VerifiedProvenanceInputs',verified))
  self.assertFalse(valid('VerifiedProvenanceInputs',dict(verified,license_ref='')))
 def test_canonical(self):
  self.assertTrue(valid('CanonicalProvenance',canonical))
  self.assertFalse(valid('CanonicalProvenance',dict(canonical,manifest=dict(manifest,manifest_sha256='bad'))))
 def test_signature(self):
  self.assertTrue(valid('VerifiedAttestationSignature',signed))
  self.assertFalse(valid('VerifiedAttestationSignature',dict(signed,private_key='secret')))
 def test_commit(self):
  self.assertTrue(valid('CommittedAttestation',committed))
  self.assertFalse(valid('CommittedAttestation',dict(committed,state='PENDING')))
 def test_release(self):
  self.assertTrue(valid('CMP18Result',dict(ok=True,value=manifest)))
  self.assertFalse(valid('CMP18Result',dict(ok=True,value=dict(manifest,signature_handle='s'))))
